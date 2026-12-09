# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""ECStat rev0.2 control-loop stability study (ngspice + TI PSpice models).

Run:
    ECSTAT_TI_MODELS=/path/to/models uv run sim/loop_sim.py [--macro] [--quick]

The TI models are NOT in this repository (TI licence).  Fetch them as described in
sim/README.md; the directory must contain OPAx192.LIB (SBOM862F) and
OPAx140.LIB (SBOM493D).  With --macro the script uses the self-made macromodels in
this file instead (single pole + output resistance + rail clamp) so the topology
can be checked without the vendor models and the two can be compared.

What is simulated: the complete analog signal chain of the schematic
(control amplifier OPA192 with switched compensation, 22 ohm + TMUX7219 + relay in
the CE path, cell model, electrometer OPA2140 with 1k/BAV199 input network,
difference amplifier, TIA OPA192 with Kelvin range switch, sense buffer and
inverter), with the TMUX on-resistances.  The main loop is broken at the control
amplifier output (after its local integrator capacitor) and measured with Tian's
method (two AC runs, voltage + current injection), which is exact for bilateral
break points.  The sign convention was validated on a single-pole follower.

Outputs (sim/results/):
    loop_summary.csv / loop_summary.md   phase margin, crossover, gain margin per case
    bode_*.svg                            representative Bode plots
    step_*.svg                            small-signal step responses
"""
from __future__ import annotations

import argparse
import csv
import itertools
import math
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"

# ---------------------------------------------------------------- design values
# keep in sync with scripts/design.py (checked by design_calc.py)
R_IN = 49.9e3        # R_A, R_P, R_G (summing resistors)
R_OFF = 93.1e3       # -2.5 V offset into SUM
R_B = 806e3          # fine DAC
R_LOC = 301e3        # LOCAL feedback (open in P/G)
R_CE = 22.0          # CE series resistor
RON_7219 = 2.1       # TMUX7219 on resistance
RON_7212 = 2.0       # TMUX7212 force switch
RON_6112 = 120.0     # TMUX6112 (feedback select, sense, comp select)
R_RELAY = 0.1
K_DIFF = 10e3 / 60.4e3
CC_BASE = 4.7e-12
CC_CAPS = {"S0": None, "S1": 100e-12, "S2": 1e-9, "S3": 10e-9, "S4": 100e-9}
R_Z = 1.5e6          # PI zero resistor, shorted by a TMUX6112 channel in "integrator" mode
# setting name -> (switched cap or None, PI on?)
CC_SW = {k: (v, False) for k, v in CC_CAPS.items()}
CC_SW.update({k + "pi": (v, True) for k, v in CC_CAPS.items() if v})
# switch capacitances at 25 degC, VS = 0 V (TMUX721x SCDS424 6.x, TMUX611x SCDS383 6.x, maximum where given)
C7212_SOFF, C7212_DOFF, C7212_ON = 28e-12, 45e-12, 145e-12
C6112_SOFF, C6112_DOFF, C6112_ON = 3.0e-12, 3.1e-12, 6.0e-12
RANGES = {  # name: (Rf, Cf)
    "R20mA": (49.9, 100e-9),
    "R2mA": (499.0, 10e-9),
    "R200uA": (4.99e3, 1e-9),
    "R20uA": (49.9e3, 100e-12),
}


@dataclass
class Cell:
    name: str
    rce: float
    ru: float
    rct: float
    cdl: float
    rre: float
    cre: float
    note: str


CELLS = [
    Cell("dummy", 1e3, 1e-3, 10e3, 1e-15, 1e-3, 20e-12, "on-board dummy cell 1k/10k"),
    Cell("liquid", 10, 10, 1e3, 10e-6, 1e3, 50e-12, "aqueous/organic lab cell"),
    Cell("ssb", 1e3, 1e3, 10e3, 1e-6, 100e3, 100e-12, "all-solid-state, pellet Li-In ref"),
    Cell("ssb_hiR", 10e3, 10e3, 100e3, 100e-9, 100e3, 100e-12, "solid electrolyte, cold / thin film"),
    Cell("bigC", 1, 0.5, 1e6, 1e-3, 10, 50e-12, "large capacitance (coin cell, EDLC)"),
    Cell("leadlag", 10e3, 10, 1e5, 10e-6, 10e3, 100e-12, "high Rce / low Ru (worst cell pole)"),
]


# ---------------------------------------------------------------- netlist parts
MACRO_LIB = """
* self-made macromodels: single pole, Zo, soft rail clamp (for comparison only)
.subckt MACRO_OPA in+ in- vcc vee out params: GBW=10e6 AOL=1e6 RO=30 IB=5e-12
Gin 0 n1 in+ in- {AOL/1e3}
R1 n1 0 1e3
C1 n1 0 {AOL/(2*3.14159265*GBW*1e3)}
E2 n2 0 n1 0 1
Ro n2 o1 {RO}
Bcl out 0 V = min(max(V(o1), V(vee)+0.3), V(vcc)-0.3)
Ibp in+ 0 {IB}
Ibn in- 0 {IB}
.ends
.subckt OPAx192 in+ in- vcc vee out
X1 in+ in- vcc vee out MACRO_OPA params: GBW=10e6 AOL=3e6 RO=40 IB=5e-12
.ends
.subckt OPAx140 in+ in- vcc vee out
X1 in+ in- vcc vee out MACRO_OPA params: GBW=11e6 AOL=1e6 RO=60 IB=0.5e-12
.ends
"""


def netlist(cell: Cell, mode: str, rng: str, comp: str, models: str, analysis: str) -> str:
    rf, cf = RANGES[rng]
    # DC operating point: DAC values that put the cell near 0 V / 0 A
    v_a = (2.5 / R_OFF - 1.25 / R_B) * R_IN
    lines = [f"* ECStat loop: cell={cell.name} mode={mode} range={rng} comp={comp}", models]
    lines += [
        ".param VI=0 II=0 VSTEP=0",
        "VP vp 0 13", "VN vn 0 -13",
        # setpoint network
        f"VDA dac_a 0 DC {v_a:.6f} PULSE(0 {{VSTEP}} 10u 1n 1n 10 20)",
        "VDB dac_b 0 1.25",
        "VRN vrefn 0 -2.5",
        f"RA dac_a sum {R_IN}", f"RB dac_b sum {R_B}", f"ROFF vrefn sum {R_OFF}",
        # control amplifier + compensation (base cap always, switched caps via TMUX6112)
        "XCA 0 sum vp vn ca_out OPAx192",
        f"CC0 ca_out sum {CC_BASE}",
    ]
    cap, pi = CC_SW[comp]
    # Rz between CA_OUT and PZ; TMUX6112 channel shorts it (integrator) unless PI is selected
    lines += [f"RZ ca_out pz {R_Z}", f"RZSW ca_out pz {1e12 if pi else RON_6112}", "CZOFF ca_out pz 4p"]
    if cap:
        lines += [f"CCS pz ccn {cap}", f"RCS ccn sum {RON_6112}"]
    # LOCAL path is open in P/G mode: switch off-leakage neglected, off-capacitance 4 pF
    lines += [f"RLOC ca_out locn {R_LOC}", "CLOCOFF locn sum 4p"]
    # CE monitor divider loads ca_out
    lines += ["RCM1 ca_out cemon 100k", "RCM2 cemon 0 9.09k"]
    # loop break (Tian): + at load side x, - at driver ca_out
    lines += ["Vi x ca_out DC 0 AC {VI}", "Ii 0 x DC 0 AC {II}"]
    # CE path
    lines += [f"RCE x ce_sw {R_CE}", f"RSWCE ce_sw ce_int {RON_7219}", "CSWCE ce_int 0 30p",
              f"RRLCE ce_int ce_t {R_RELAY}"]
    # cell
    lines += [f"RCELLCE ce_t n1 {cell.rce}", f"RRE n1 re_t {cell.rre}", f"CRE re_t 0 {cell.cre}",
              f"RU n1 n2 {cell.ru}", f"RCT n2 we_t {cell.rct}", f"CDL n2 we_t {cell.cdl}"]
    # WE force through relay to TIA summing node; WE sense taps the cell terminal
    lines += [f"RRLWE we_t we_sum {R_RELAY}", "CWE we_sum 0 20p"]
    # electrometer: 1k + BAV199 (2 pF) + OPA2140 followers
    lines += ["RREIN re_t re_p 1k", "CREIN re_p 0 3p", "XEMRE re_p re_buf vp vn re_buf OPAx140",
              "RWEIN we_t wes_p 1k", "CWEIN wes_p 0 3p", "XEMWE wes_p wes_buf vp vn wes_buf OPAx140"]
    # difference amplifier E_RE = k (RE - WES)
    lines += ["RD1 re_buf dap 60.4k", "RD2 dap 0 10k", "RD3 wes_buf dan 60.4k", "RD4 e_re dan 10k",
              "XDA dap dan vp vn e_re OPAx192"]
    # TIA with Kelvin range switch.  Every range branch is modelled: Rf || Cf from WE_SUM to its RFk
    # node, the TMUX7212 force switch (drain on RFk, source on TIA_OUT) and the TMUX6112 sense switch
    # (source on RFk, drain on I_SENSE).  An open switch leaves its off capacitances to ground on both
    # sides (S-D feedthrough neglected); the closed one its on resistance and on capacitance.
    lines += ["XTIA 0 we_sum vp vn tia_out OPAx192",
              "XSB isense iv_raw vp vn iv_raw OPAx192",
              "RI1 iv_raw invn 10k", "RI2 invn i_fb 10k", "XINV 0 invn vp vn i_fb OPAx192"]
    for k, (name, (rf_k, cf_k)) in enumerate(RANGES.items()):
        lines += [f"RF{k} we_sum f{k} {rf_k}", f"CF{k} we_sum f{k} {cf_k}"]
        if name == rng:
            lines += [f"RFRC{k} tia_out f{k} {RON_7212}", f"CFON{k} f{k} 0 {C7212_ON}",
                      f"RSNS{k} f{k} isense {RON_6112}", f"CSON{k} isense 0 {C6112_ON}"]
        else:
            lines += [f"CFOFF{k} f{k} 0 {C7212_DOFF + C6112_SOFF}", f"CFOFFS{k} tia_out 0 {C7212_SOFF}",
                      f"CSOFF{k} isense 0 {C6112_DOFF}", f"RLEAK{k} f{k} 0 1e12"]
    # feedback select
    if mode == "P":
        lines += [f"RP e_re fbp {R_IN}", f"RSWP fbp sum {RON_6112}"]
    else:
        lines += [f"RG i_fb fbg {R_IN}", f"RSWG fbg sum {RON_6112}"]
    lines.append(analysis)
    lines.append(".end")
    return "\n".join(lines)


TIAN_CTRL = """.control
set noaskquit
alterparam VI=1
alterparam II=0
reset
ac dec 40 1 100meg
let vx1 = v(x)
let ii1 = i(vi)
alterparam VI=0
alterparam II=1
reset
ac dec 40 1 100meg
let lg = -1/(1-1/(2*(ac1.ii1*v(x)-ac1.vx1*i(vi))+ac1.vx1+i(vi)))
let lgr = real(lg)
let lgi = imag(lg)
wrdata {out} lgr lgi
.endc"""

STEP_CTRL = """.control
set noaskquit
alterparam VSTEP={vstep}
reset
tran 20n {tstop} 0 {tmax}
let e = v(re_t) - v(we_t)
let iwe = (v(f{k}) - v(we_sum)) / {rf}
set wr_singlescale
let vca = v(ca_out)
wrdata {out} e iwe vca
.endc"""


def run_ngspice(text: str) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False) as fh:
        fh.write(text)
        path = fh.name
    try:
        res = subprocess.run(["ngspice", "-D", "ngbehavior=psa", "-b", path],
                             capture_output=True, text=True, timeout=600)
        if "rror" in res.stdout + res.stderr and "wrdata" not in res.stdout:
            pass
    finally:
        os.unlink(path)


def loop_gain(cell, mode, rng, comp, models):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "lg.txt"
        run_ngspice(netlist(cell, mode, rng, comp, models, TIAN_CTRL.format(out=out)))
        if not out.exists():
            return None
        d = np.loadtxt(out)
    f, re_, im = d[:, 0], d[:, 1], d[:, 3]
    t = re_ + 1j * im
    return f, t


def margins(f, t):
    mag = 20 * np.log10(np.abs(t) + 1e-30)
    ph = np.degrees(np.unwrap(np.angle(t)))
    # the low-frequency phase of a stable negative-feedback loop is ~0 or ~-90 deg; normalise
    ph -= 360 * np.round(ph[0] / 360)
    res = {"dc_db": mag[0]}
    idx = np.where((mag[:-1] >= 0) & (mag[1:] < 0))[0]
    if len(idx) == 0:
        res.update(fc=float("nan"), pm=float("nan"), gm=float("nan"))
        return res, mag, ph
    i = idx[-1]  # last crossing = loop crossover
    a = mag[i] / (mag[i] - mag[i + 1])
    fc = 10 ** (math.log10(f[i]) + a * (math.log10(f[i + 1]) - math.log10(f[i])))
    pc = ph[i] + a * (ph[i + 1] - ph[i])
    res["fc"] = fc
    res["pm"] = 180 + pc
    # minimum phase margin over all crossings (conditional stability check)
    pms = []
    for j in idx:
        aj = mag[j] / (mag[j] - mag[j + 1])
        pms.append(180 + ph[j] + aj * (ph[j + 1] - ph[j]))
    res["pm_min"] = min(pms)
    j180 = np.where((ph[:-1] > -180) & (ph[1:] <= -180))[0]
    j180 = [j for j in j180 if f[j] > fc]
    res["gm"] = -mag[j180[0]] if j180 else float("inf")
    return res, mag, ph


def step(cell, mode, rng, comp, models, vstep, tstop):
    rf = RANGES[rng][0]
    k = list(RANGES).index(rng)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "st.txt"
        ctrl = STEP_CTRL.format(out=out, vstep=vstep, tstop=tstop, tmax=tstop / 2000, rf=rf, k=k)
        run_ngspice(netlist(cell, mode, rng, comp, models, ctrl))
        if not out.exists():
            return None
        d = np.loadtxt(out)
    return d[:, 0], d[:, 1], d[:, 2], d[:, 3]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--macro", action="store_true", help="use self-made macromodels")
    ap.add_argument("--quick", action="store_true", help="P mode, two cells only")
    args = ap.parse_args()

    if args.macro:
        models, tag = MACRO_LIB, "macro"
    else:
        mdir = os.environ.get("ECSTAT_TI_MODELS")
        if not mdir or not (Path(mdir) / "OPAx192.LIB").exists() or not (Path(mdir) / "OPAx140.LIB").exists():
            sys.exit("set ECSTAT_TI_MODELS to the folder with OPAx192.LIB and OPAx140.LIB (see sim/README.md)")
        models = f'.include "{Path(mdir) / "OPAx192.LIB"}"\n.include "{Path(mdir) / "OPAx140.LIB"}"'
        tag = "ti"

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    RESULTS.mkdir(exist_ok=True)
    cells = CELLS[:2] if args.quick else CELLS
    modes = ["P"] if args.quick else ["P", "G"]
    rows = []
    curves = {}
    for cell, mode, comp in itertools.product(cells, modes, CC_SW):
        rngs = list(RANGES)
        for rng in rngs:
            r = loop_gain(cell, mode, rng, comp, models)
            if r is None:
                print(f"FAILED {cell.name} {mode} {rng} {comp}", flush=True)
                rows.append(dict(cell=cell.name, mode=mode, range=rng, comp=comp, fc="", pm="", pm_min="", gm="", ok="sim-fail"))
                continue
            m, mag, ph = margins(*r)
            ok = (not math.isnan(m["pm"])) and m["pm_min"] >= 45 and m["gm"] >= 6
            rows.append(dict(cell=cell.name, mode=mode, range=rng, comp=comp,
                             fc=f"{m['fc']:.4g}", pm=f"{m['pm']:.1f}", pm_min=f"{m.get('pm_min', float('nan')):.1f}",
                             gm=f"{m['gm']:.1f}", ok="OK" if ok else "marginal" if m.get("pm_min", 0) >= 30 else "UNSTABLE"))
            curves[(cell.name, mode, rng, comp)] = (r[0], mag, ph)
            print(f"{tag} {cell.name:8s} {mode} {rng:7s} {comp}: fc={m['fc']:.3g} Hz PM={m['pm']:.1f} "
                  f"PMmin={m.get('pm_min', float('nan')):.1f} GM={m['gm']:.1f} dB", flush=True)

    with open(RESULTS / f"loop_summary_{tag}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # recommended compensation per (cell, mode, range): fastest setting that is OK
    order = list(CC_SW)
    rec = {}
    for row in rows:
        key = (row["cell"], row["mode"], row["range"])
        if row["ok"] == "OK" and (key not in rec or float(row["fc"]) > float(rec[key]["fc"])):
            rec[key] = row
    with open(RESULTS / f"loop_summary_{tag}.md", "w") as fh:
        fh.write(f"# Loop stability ({'self-made macromodels' if args.macro else 'TI PSpice models'})\n\n")
        fh.write("Comp settings: S0 = 4.7 pF only; S1..S4 = +100 pF / 1 nF / 10 nF / 100 nF (TMUX6112 switched); "
                 "suffix pi = 1.5 MOhm PI zero resistor in series with the switched cap.\n")
        fh.write("Criterion: minimum phase margin over all 0 dB crossings >= 45 deg and gain margin >= 6 dB.\n\n")
        fh.write("| cell | mode | range | comp | f_c [Hz] | PM [deg] | PM_min [deg] | GM [dB] | verdict |\n")
        fh.write("|---|---|---|---|---|---|---|---|---|\n")
        for row in rows:
            fh.write(f"| {row['cell']} | {row['mode']} | {row['range']} | {row['comp']} | {row['fc']} | {row['pm']} | "
                     f"{row['pm_min']} | {row['gm']} | {row['ok']} |\n")
        fh.write("\n## Fastest stable setting per case (highest f_c with PM_min >= 45 deg, GM >= 6 dB)\n\n| cell | mode | range | comp | f_c [Hz] | PM |\n|---|---|---|---|---|---|\n")
        for key in sorted({(r['cell'], r['mode'], r['range']) for r in rows}):
            r = rec.get(key)
            fh.write(f"| {key[0]} | {key[1]} | {key[2]} | {r['comp'] if r else '**none**'} | {r['fc'] if r else '-'} | {r['pm'] if r else '-'} |\n")
        fh.write("\nCells: " + "; ".join(f"{c.name}: Rce={c.rce:g}, Ru={c.ru:g}, Rct={c.rct:g}, Cdl={c.cdl:g}, "
                                         f"Rre={c.rre:g}, Cre={c.cre:g} ({c.note})" for c in cells) + "\n")

    # Bode plots for a few representative cases
    for cell in cells:
        for mode in modes:
            rng = "R20mA" if mode == "P" else "R200uA"
            fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
            for comp in CC_SW:
                c = curves.get((cell.name, mode, rng, comp))
                if c is None:
                    continue
                a1.semilogx(c[0], c[1], label=comp)
                a2.semilogx(c[0], c[2], label=comp)
            a1.axhline(0, color="k", lw=0.5)
            a2.axhline(-180, color="k", lw=0.5)
            a1.set_ylabel("|T| [dB]")
            a2.set_ylabel("phase T [deg]")
            a2.set_xlabel("f [Hz]")
            a1.set_title(f"{tag}: cell={cell.name} mode={mode} range={rng}")
            a1.legend()
            a1.grid(True, which="both", lw=0.3)
            a2.grid(True, which="both", lw=0.3)
            fig.tight_layout()
            fig.savefig(RESULTS / f"bode_{tag}_{cell.name}_{mode}.svg")
            plt.close(fig)

    # step responses (P: 10 mV, G: 10 % of range) for the recommended comp setting
    if not args.quick:
        for cell in cells:
            for mode, rng in (("P", "R20mA"), ("G", "R200uA")):
                r = rec.get((cell.name, mode, rng))
                if r is None:
                    continue
                # DAC step that gives 10 mV (P) or 20 uA (G)
                vstep = 0.010 * K_DIFF if mode == "P" else 20e-6 * RANGES[rng][0]
                tstop = max(200e-6, 20 / float(r["fc"]))
                s = step(cell, mode, rng, r["comp"], models, vstep, tstop)
                if s is None:
                    continue
                t, e, iwe, ce = s
                fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
                a1.plot(t * 1e3, (e - e[0]) * 1e3)
                a1.set_ylabel("dE [mV]")
                a2.plot(t * 1e3, (iwe - iwe[0]) * 1e6)
                a2.set_ylabel("dI_WE [uA]")
                a2.set_xlabel("t [ms]")
                a1.set_title(f"{tag}: step {mode} cell={cell.name} {rng} {r['comp']}")
                a1.grid(True, lw=0.3)
                a2.grid(True, lw=0.3)
                fig.tight_layout()
                fig.savefig(RESULTS / f"step_{tag}_{cell.name}_{mode}.svg")
                plt.close(fig)
    bad = [r for r in rows if r["ok"] != "OK"]
    print(f"\n{len(rows)} cases, {len(rows) - len(bad)} OK, {len(bad)} not OK; see {RESULTS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

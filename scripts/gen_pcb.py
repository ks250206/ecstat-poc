#!/usr/bin/env python3
"""ECStat rev0.2 PCB plan: floorplan + automatic placement (EasyEDA Pro, 4 layers, single-sided).

    python3 scripts/gen_pcb.py            # needs build/pcb_geom.json (05_probe_pcb.js)

Reads  design.py (netlist) and build/pcb_geom.json (footprint geometry probed from the PCB)
Writes build/pcb_plan.json       placements, outline, isolation band, pours, test pads, holes
       build/pcb_place.svg       placement preview
       build/06_build_pcb.gen.js PLAN + scripts/js/06_build_pcb.js

Floorplan (board 100 x 100 mm, origin bottom-left, Y up, all parts on TOP):
  * USB corner (x < XB, y < YB) holds everything on the USB ground (GND_USB).  An L-shaped,
    2 mm copper-free band separates it from the isolated side; ADuM3160, A0515S and B0505S
    straddle the vertical leg of the band.
  * The large / orientation-critical parts are placed by hand (FIXED).  Everything else is
    placed greedily: each part goes to the free spot that minimises the distance from its
    pads to the pads it connects to (decoupling capacitors to the supply pin of the IC they
    were created for), with a soft pull towards the zone of its schematic sheet.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
JS = Path(__file__).resolve().parent / "js"

MM = 39.37007874          # mil per mm
W = H = 100.0             # board size (mm)
XB, YB = 21.0, 45.0       # isolation barrier: x = XB for y < YB, then y = YB for x < XB
BAND = 1.0                # half width of the copper-free isolation band
EDGE = 0.6                # parts keep this far from the board edge (connectors excepted)
CLR = 0.5                 # minimum gap between body boxes
HALO = 1.0                # extra room kept around multi-pin parts (escape routing)
HOLE_D = 3.2              # M3 mounting holes (NPTH)
HOLE_KEEP = 3.6           # keep-out radius around a mounting hole
HOLES = [(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]
TP_D = 1.6                # test pad diameter
W_ZONE = 0.6              # cost per mm outside the sheet zone

# (x, y, rotation) in mm / degrees (CCW).  Rotation conventions are checked by 06_build_pcb.js.
FIXED = {
    # USB corner and isolators (barrier x = XB)
    # J1 stays at 0 deg (opening flush with the bottom edge): the fast autorouter does not rotate
    # polygon pads with their part, so a rotated USB-C (merged VBUS/GND polygon pads) gets
    # tracks and vias too close to those pads (seen with J1 at 270 deg on the left edge).
    "J1": (12.3, 5.23, 0),
    "PS1": (XB + 1.27, 17.0, 0),       # A0515S: pins 1-2 | 4-6
    "PS2": (XB, 21.5, 0),              # B0505S: pins 1-2 | 3-4
    "U3": (XB, 33.0, 270),             # ADuM3160: side 1 (pins 1-8) left of the barrier
    "U31": (10.0, YB, None),           # ANA_EN optocoupler across the horizontal barrier; rotation
                                       # chosen so the LED pins (1-2) land on the isolated side
    # cell side (right edge)
    "J2": (91.9, 50.0, 90),            # 7-pin pluggable header, plug side at the right edge
    "J3": (91.9, 82.0, 90),
    "K1": (84.0, 44.0, 0),             # CE/RE disconnect, pins 4/5 face J2
    "K2": (84.0, 57.0, 0),             # WE/WE_S disconnect
    "K3": (84.0, 32.5, 0),             # CE_S disconnect, pole B (pins 5-7) faces J2 pin 2
    # analog core
    "U13": (74.0, 33.0, 0),            # CE switch
    "U10": (62.0, 22.0, 0),            # control amplifier
    "U11": (52.0, 28.0, 0),            # feedback select
    "U12": (62.0, 11.0, 0),            # compensation select
    "U14": (63.0, 42.0, 0),            # electrometer
    "U15": (52.0, 42.0, 0),            # difference / sense / inverting
    "U27": (70.5, 41.5, 0),            # CE_S buffer + E_CE difference amp
    "U16": (68.0, 63.0, 0),            # TIA
    "U17": (60.0, 70.0, 0),            # range force
    "U18": (60.0, 58.5, 0),            # range sense
    # converters
    "U19": (44.0, 58.0, 0),            # ADS131M04
    "U8": (37.0, 36.0, 0),             # REF5025
    "U9": (44.0, 44.0, 0),             # DAC8563
    # power
    "U4": (41.0, 6.0, 0),              # +13 V LDO
    "U5": (41.0, 16.0, 0),             # -13 V LDO
    "U6": (30.0, 29.0, 0),             # 3V3_D
    "U7": (30.0, 38.0, 0),             # 3V3_A
    # protection / status row (top edge)
    "U20": (56.0, 84.0, 0),
    "SW1": (66.0, 96.4, 0),
    "LED1": (38.0, 98.0, 0),
    "LED4": (43.0, 98.0, 0),
    "LED3": (48.0, 98.0, 0),
    "LED2": (53.0, 98.0, 0),
    # MCU
    "U25": (18.0, 72.0, 0),
    "J4": (16.5, 97.2, 0),
    "SW2": (3.8, 84.0, 90),
}
EDGE_PARTS = {"J1", "J2", "J3", "J4", "SW1", "SW2", "LED1", "LED2", "LED3", "LED4"}

ZONES = {  # soft placement zones per schematic sheet (x0, y0, x1, y1)
    "USB_ISO": (0, 0, 34, 44),
    "POWER": (22, 0, 50, 26),
    "REF_DAC": (32, 30, 50, 50),
    "ADC": (34, 50, 54, 66),
    "CONTROL": (46, 4, 80, 34),
    "ELECTROMETER": (46, 34, 70, 50),
    "TIA": (52, 52, 78, 78),
    "PROTECT": (36, 76, 82, 100),
    "FAULT": (36, 76, 82, 100),        # fault latch: same area as the comparators that drive it
    "RELAY_CELL": (66, 28, 100, 100),
    "MCU": (0, 46, 36, 100),
}

USB_SIDE = set(D.USB_SIDE_NETS)
ISOLATORS = {"U3", "PS1", "PS2", "U31"}
GROUNDS = set(D.GROUND_NETS)
RAILS = set(D.POWER_NETS) - GROUNDS


# ------------------------------------------------------------------ geometry
def rot(x: float, y: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    c, s = round(math.cos(a), 9), round(math.sin(a), 9)
    return x * c - y * s, x * s + y * c


def rot_box(b, deg):
    pts = [rot(x, y, deg) for x in (b[0], b[2]) for y in (b[1], b[3])]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


class Fp:
    """Footprint geometry relative to the component origin at rotation 0 (mm)."""

    def __init__(self, probe: dict):
        ox, oy, r = probe["x"], probe["y"], probe["rot"] or 0
        self.fp = probe["fp"]
        self.pads = []
        for p in probe["pads"]:
            x, y = rot(p["x"] - ox, p["y"] - oy, -r)
            self.pads.append((p["n"], x / MM, y / MM, p["net"] or ""))
        bb = probe["bb"]
        b = ((bb["minX"] - ox) / MM, (bb["minY"] - oy) / MM, (bb["maxX"] - ox) / MM, (bb["maxY"] - oy) / MM)
        self.box = rot_box(b, -r)


def load_geometry() -> dict[str, Fp]:
    probe = json.loads((BUILD / "pcb_geom.json").read_text())
    return {c["des"]: Fp(c) for c in probe["comps"]}


# ------------------------------------------------------------------ placer
class Placer:
    def __init__(self, geo: dict[str, Fp]):
        self.geo = geo
        self.comps = {c.ref: c for c in D.COMPS}
        self.order = [c.ref for c in D.COMPS]
        self.pos: dict[str, tuple[float, float, float]] = {}
        self.rects: dict[str, tuple[float, float, float, float]] = {}   # inflated boxes
        self.net_pads: dict[str, list[tuple[float, float, str]]] = {}  # net -> placed pad positions
        self.bucket: dict[tuple[int, int], set[str]] = {}
        self.owner = self._owners()
        self.claimed: set[tuple[str, str]] = set()
        self.log: list[str] = []

    # -- netlist helpers
    def multipin(self, ref: str) -> bool:
        return len([n for n in self.comps[ref].pins.values() if n]) > 3 if ref in self.comps else False

    def domain(self, ref: str) -> str:
        nets = {n for n in self.comps[ref].pins.values() if n}
        return "usb" if nets and nets <= USB_SIDE else "iso"

    def _owners(self) -> dict[str, dict[str, str]]:
        """Decoupling owner: last multi-pin part before the passive, same sheet, sharing the rail."""
        own: dict[str, dict[str, str]] = {}
        seen: list = []
        for c in D.COMPS:
            nets = [n for n in c.pins.values() if n]
            if len(nets) > 3:
                seen.append(c)
                continue
            for n in nets:
                if n in RAILS:
                    for ic in reversed(seen):
                        if ic.sheet == c.sheet and n in ic.pins.values():
                            own.setdefault(c.ref, {})[n] = ic.ref
                            break
        return own

    # -- geometry of a placed / candidate part
    def pads_at(self, ref, x, y, r):
        for n, px, py, net in self.geo[ref].pads:
            dx, dy = rot(px, py, r)
            yield n, x + dx, y + dy, net

    def box_at(self, ref, x, y, r, margin=0.0):
        b = rot_box(self.geo[ref].box, r)
        return (x + b[0] - margin, y + b[1] - margin, x + b[2] + margin, y + b[3] + margin)

    def margin(self, ref):
        return CLR / 2 + (HALO / 2 if self.multipin(ref) else 0.0)

    # -- occupancy
    def _keys(self, r):
        for i in range(int(r[0] // 5), int(r[2] // 5) + 1):
            for j in range(int(r[1] // 5), int(r[3] // 5) + 1):
                yield (i, j)

    def add_obstacle(self, name, rect):
        self.rects[name] = rect
        for k in self._keys(rect):
            self.bucket.setdefault(k, set()).add(name)

    def collides(self, rect, ignore=()):
        hit = set()
        for k in self._keys(rect):
            hit |= self.bucket.get(k, set())
        for name in hit:
            if name in ignore:
                continue
            o = self.rects[name]
            if rect[0] < o[2] and o[0] < rect[2] and rect[1] < o[3] and o[1] < rect[3]:
                return name
        return None

    def inside_domain(self, ref, body, dom):
        edge = -0.6 if ref in EDGE_PARTS else EDGE   # connectors may sit flush / overhang slightly
        if body[0] < edge or body[1] < edge or body[2] > W - edge or body[3] > H - edge:
            return False
        if dom == "usb":
            return body[2] <= XB - BAND - 0.2 and body[3] <= YB - BAND - 0.2
        # iso: stay out of the USB corner + band
        return not (body[0] < XB + BAND + 0.2 and body[1] < YB + BAND + 0.2)

    def barrier_errors(self, ref, x, y, r):
        """Pads of an isolator that sit on the wrong side of the barrier (by pad centre)."""
        bad = []
        pins = self.comps[ref].pins
        for n, px, py, _ in self.geo[ref].pads:
            net = pins.get(str(n), "")
            if not net:
                continue
            ax, ay = x + rot(px, py, r)[0], y + rot(px, py, r)[1]
            in_usb = ax < XB and ay < YB
            if in_usb != (net in USB_SIDE):
                bad.append(f"{n}:{net}")
        return bad

    def place(self, ref, x, y, r):
        self.pos[ref] = (x, y, r)
        self.add_obstacle(ref, self.box_at(ref, x, y, r, self.margin(ref)))
        for n, px, py, net in self.pads_at(ref, x, y, r):
            if net:
                self.net_pads.setdefault(net, []).append((px, py, ref))

    # -- cost
    def targets(self, ref, net):
        own = self.owner.get(ref, {}).get(net)
        if own and own in self.pos:
            pts = [(px, py) for px, py, rr in self.net_pads.get(net, []) if rr == own]
            free = [p for p in pts if (own, f"{p[0]:.3f},{p[1]:.3f}") not in self.claimed]
            return (free or pts), 3.0
        pts = [(px, py) for px, py, rr in self.net_pads.get(net, []) if rr != ref]
        if net in RAILS:
            return pts, 0.3
        return pts, (1.0 if len(pts) <= 6 else 0.5)

    def cost_fn(self, ref):
        terms = []
        for n, px, py, net in self.geo[ref].pads:
            if not net or net in GROUNDS:
                continue
            pts, w = self.targets(ref, net)
            if pts:
                terms.append((px, py, pts, w))
        zone = ZONES.get(self.comps[ref].sheet) if ref in self.comps else None
        return terms, zone

    def evaluate(self, ref, terms, zone, x, y, r):
        c = 0.0
        for px, py, pts, w in terms:
            dx, dy = rot(px, py, r)
            ax, ay = x + dx, y + dy
            c += w * min(math.hypot(ax - tx, ay - ty) for tx, ty in pts)
        if zone:
            ox = max(zone[0] - x, 0, x - zone[2])
            oy = max(zone[1] - y, 0, y - zone[3])
            c += W_ZONE * (ox + oy)
        return c + (0.02 if r in (180, 270) else 0.0)

    def auto_place(self, ref, dom=None):
        dom = dom or self.domain(ref)
        terms, zone = self.cost_fn(ref)
        if terms:
            sw = sum(t[3] * len(t[2]) for t in terms)
            cx = sum(t[3] * sum(p[0] for p in t[2]) for t in terms) / sw
            cy = sum(t[3] * sum(p[1] for p in t[2]) for t in terms) / sw
        elif zone:
            cx, cy = (zone[0] + zone[2]) / 2, (zone[1] + zone[3]) / 2
        else:
            cx, cy = W / 2, H / 2
        m = self.margin(ref)
        rots = (0, 90, 180, 270)
        for half, pitch in ((7.0, 0.25), (15.0, 0.5), (60.0, 1.0)):
            cands = []
            n = int(half / pitch)
            for i in range(-n, n + 1):
                x = round((cx + i * pitch) / 0.05) * 0.05
                for j in range(-n, n + 1):
                    y = round((cy + j * pitch) / 0.05) * 0.05
                    for r in rots:
                        cands.append((self.evaluate(ref, terms, zone, x, y, r), x, y, r))
            cands.sort()
            for c, x, y, r in cands:
                body = self.box_at(ref, x, y, r)
                if not self.inside_domain(ref, body, dom):
                    continue
                if self.collides(self.box_at(ref, x, y, r, m)):
                    continue
                self.place(ref, x, y, r)
                for n_, px, py, net in self.geo[ref].pads:
                    own = self.owner.get(ref, {}).get(net)
                    if own:
                        pts, _ = self.targets(ref, net)
                        ax, ay = (x + rot(px, py, r)[0], y + rot(px, py, r)[1])
                        best = min(pts, key=lambda p: math.hypot(p[0] - ax, p[1] - ay))
                        self.claimed.add((own, f"{best[0]:.3f},{best[1]:.3f}"))
                return c
        raise SystemExit(f"no room for {ref}")

    def run(self):
        # keep-outs: mounting holes
        for i, (hx, hy) in enumerate(HOLES):
            self.add_obstacle(f"HOLE{i + 1}", (hx - HOLE_KEEP, hy - HOLE_KEEP, hx + HOLE_KEEP, hy + HOLE_KEEP))
        # fixed parts
        for ref, (x, y, r) in FIXED.items():
            if r is None:
                r = next((rr for rr in (0, 90, 180, 270) if not self.barrier_errors(ref, x, y, rr)), None)
                if r is None:
                    raise SystemExit(f"no rotation puts {ref} across the isolation barrier")
            if ref in ISOLATORS and self.barrier_errors(ref, x, y, r):
                raise SystemExit(f"{ref}: pads on the wrong side of the barrier: {self.barrier_errors(ref, x, y, r)}")
            # hand-placed parts only need the plain clearance between each other
            hit = self.collides(self.box_at(ref, x, y, r, CLR / 2), ignore=set(FIXED))
            body = self.box_at(ref, x, y, r, CLR / 2)
            for other in FIXED:
                if other in self.pos and other != ref:
                    o = self.box_at(other, *self.pos[other], CLR / 2)
                    if body[0] < o[2] and o[0] < body[2] and body[1] < o[3] and o[1] < body[3]:
                        hit = other
            if hit:
                self.log.append(f"WARN fixed {ref} overlaps {hit}")
            dom = "fixed" if ref in ISOLATORS else self.domain(ref)
            if dom != "fixed" and not self.inside_domain(ref, self.box_at(ref, x, y, r), dom):
                self.log.append(f"WARN fixed {ref} outside its {dom} area")
            self.place(ref, x, y, r)
        # greedy: most-connected first
        todo = [r for r in self.order if r not in self.pos]
        while todo:
            def score(ref):
                s = 0
                for net in {n for n in self.comps[ref].pins.values() if n and n not in GROUNDS}:
                    if net in self.net_pads:
                        own = self.owner.get(ref, {}).get(net)
                        s += 3 if (own and own in self.pos) else (1 if net not in RAILS else 0.2)
                return s
            ref = max(todo, key=lambda r: (score(r), -self.order.index(r)))
            self.auto_place(ref)
            todo.remove(ref)

    # -- test pads (virtual one-pad parts)
    def place_test_pads(self):
        tps = []
        for i, net in enumerate(D.TEST_PADS):
            name = f"TP{i + 1}"
            self.geo[name] = type("TpFp", (), {})()
            self.geo[name].pads = [("1", 0.0, 0.0, net)]
            self.geo[name].box = (-TP_D / 2 - 0.2, -TP_D / 2 - 0.2, TP_D / 2 + 0.2, TP_D / 2 + 1.6)  # + label
            pts = [(px, py) for px, py, rr in self.net_pads.get(net, [])]
            terms = [(0.0, 0.0, pts, 1.0)] if net not in GROUNDS else []
            cx, cy = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) if pts else (W / 2, H / 2)
            if net == "GND":
                cx, cy = 58.0, 92.0
            best = None
            for half, pitch in ((10.0, 0.5), (40.0, 1.0)):
                n = int(half / pitch)
                cands = sorted(
                    (self.evaluate(name, terms, None, cx + i_ * pitch, cy + j_ * pitch, 0), cx + i_ * pitch, cy + j_ * pitch)
                    for i_ in range(-n, n + 1) for j_ in range(-n, n + 1))
                for c, x, y in cands:
                    if not self.inside_domain(name, self.box_at(name, x, y, 0), "iso"):
                        continue
                    if self.collides(self.box_at(name, x, y, 0, CLR / 2)):
                        continue
                    best = (x, y)
                    break
                if best:
                    break
            if not best:
                raise SystemExit(f"no room for test pad {net}")
            self.place(name, best[0], best[1], 0)
            tps.append({"name": name, "net": net, "x": best[0], "y": best[1]})
        return tps


# ------------------------------------------------------------------ outputs
def svg_poly(pts):
    """mm -> mil polygon source for pcb_MathPolygon.createPolygon.

    The API reference calls this an SVG (Y down) source, but in EasyEDA Pro 4.1.126 the
    created outline / pours / regions only line up with component coordinates (Y up) when
    Y is NOT negated (checked with pcb_Primitive.getPrimitivesBBox).  The polygon is closed
    explicitly: pours and regions reject an open point list."""
    src = []
    for i, (x, y) in enumerate(list(pts) + [pts[0]]):
        src += [round(x * MM, 3), round(y * MM, 3)]
        if i == 0:
            src.append("L")
    return src


def regions():
    e = 0.3  # pour inset from the board edge
    usb = [(e, e), (XB - BAND, e), (XB - BAND, YB - BAND), (e, YB - BAND)]
    iso = [(XB + BAND, e), (W - e, e), (W - e, H - e), (e, H - e), (e, YB + BAND), (XB + BAND, YB + BAND)]
    band = [(XB - BAND, -0.5), (XB + BAND, -0.5), (XB + BAND, YB + BAND), (-0.5, YB + BAND),
            (-0.5, YB - BAND), (XB - BAND, YB - BAND)]
    return usb, iso, band


# J1 (USB-C, TYPE-C-31-M-12) guard.  The fast autorouter does not treat the footprint's four merged
# power pads (A1B12 / A4B9 / B4A9 / B1A12: polygon pads with near-duplicate vertices) as obstacles
# for other nets -- CC1 was routed straight through them -- and gives the two NPTH locating holes
# zero clearance.  So: a short locked stub leads each power pad inward (away from the receptacle),
# a TOP keep-out comb fills the gaps around those pads, and a keep-out disc surrounds each NPTH hole
# on every layer.  The router then connects the power nets at the stub tips.
J1_PWR_PADS = ("A1B12", "A4B9", "B4A9", "B1A12")
J1_PAD_HW, J1_PAD_HH = 0.30, 0.65            # half size of those pads (0.6 x 1.3 mm)
J1_NPTH = ((-2.9, 1.2056), (2.9, 1.2056))    # NPTH centres, footprint-local mm (rot 0)
J1_NPTH_KEEP = 0.45                          # 0.30 mm hole radius + 0.15 mm
STUB_W = 16 / MM                             # 16 mil, the power / ground class width
NOTCH = 0.01                                 # pad-to-keep-out gap


def usb_guard(p) -> tuple[list, list]:
    x0, y0, r = p.pos["J1"]
    if r != 0:
        raise SystemExit("usb_guard assumes J1 at rotation 0 (see FIXED)")
    pads = {n: (px, py, net) for n, px, py, net in p.pads_at("J1", x0, y0, r)}
    lines, keep = [], []
    for n in J1_PWR_PADS:
        px, py, net = pads[n]
        lines.append({"net": net, "w": round(STUB_W * MM, 3),
                      "pts": [[round(px * MM, 3), round(py * MM, 3)],
                              [round(px * MM, 3), round((py + J1_PAD_HH + 0.7) * MM, 3)]]})
    for a, b in (("A1B12", "A4B9"), ("B4A9", "B1A12")):
        (lx, py, _), (rx, _, _) = sorted((pads[a], pads[b]))
        # outer tooth toward the shell-leg slot is wider; the one toward the signal pads is kept thin so a
        # 0.2 mm track leaving the neighbouring CC pad (B5) still clears it by the 0.165 mm rule
        t_l, t_r = (0.18, 0.06) if lx < x0 else (0.06, 0.18)
        hw, lo, hi = J1_PAD_HW + NOTCH, py - J1_PAD_HH - NOTCH, py + J1_PAD_HH + 0.40
        south = py - J1_PAD_HH - 0.25
        xa, xb, xc, xd, xe, xf = lx - hw - t_l, lx - hw, lx + hw, rx - hw, rx + hw, rx + hw + t_r
        comb = [(xa, south), (xf, south), (xf, hi), (xe, hi), (xe, lo), (xd, lo), (xd, hi),
                (xc, hi), (xc, lo), (xb, lo), (xb, hi), (xa, hi)]
        keep.append({"layer": 1, "rules": [5], "name": f"J1_GUARD_{a}", "poly": svg_poly(comb)})
    for i, (hx, hy) in enumerate(J1_NPTH):
        cx, cy = x0 + hx, y0 + hy
        disc = [(cx + J1_NPTH_KEEP * math.cos(k * math.pi / 8), cy + J1_NPTH_KEEP * math.sin(k * math.pi / 8))
                for k in range(16)]
        keep.append({"layer": 12, "rules": [5], "name": f"J1_NPTH_{i + 1}", "poly": svg_poly(disc)})
    return lines, keep


def route_config() -> dict:
    """Fast-engine autorouter settings (mil).  Inner1 is the split ground plane, reached by vias."""
    rails = sorted(RAILS)
    return {
        "rules": {"clearance": 6.5, "padClearance": 6.5, "edge": 12, "width": 8, "via": {"d": 24, "h": 12}},
        "layers": [
            {"id": 1, "use": "signal", "cost": 1.0},
            {"id": 15, "use": "plane", "nets": sorted(GROUNDS)},
            {"id": 16, "use": "signal", "cost": 1.2},
            {"id": 2, "use": "signal", "cost": 1.1},
        ],
        "classes": [
            {"name": "GND", "nets": sorted(GROUNDS), "width": 16, "neck": 8},
            {"name": "PWR", "nets": rails, "width": 16, "neck": 8, "priority": 5},
            {"name": "SIG", "nets": ["*"], "width": 8},
        ],
        "power": {"decouple": True},
    }


def write_svg(p: Placer, tps, path: Path):
    s = 8  # px per mm
    colors = {"USB_ISO": "#f4a", "POWER": "#e83", "REF_DAC": "#bb2", "CONTROL": "#4a4", "ELECTROMETER": "#2aa",
              "TIA": "#28c", "ADC": "#64c", "PROTECT": "#c44", "FAULT": "#c44", "RELAY_CELL": "#888", "MCU": "#a6a"}
    legend = {"USB_ISO": "01 USB・絶縁", "POWER": "02 電源", "REF_DAC": "03 基準電圧・DAC",
              "CONTROL": "04 制御アンプ", "ELECTROMETER": "05 電位計", "TIA": "06 電流計 (TIA)",
              "ADC": "07 ADC", "PROTECT": "08 保護回路", "FAULT": "09 フォルトラッチ",
              "RELAY_CELL": "10 リレー・セル端子", "MCU": "11 マイコン"}
    lw = 230  # legend column (px)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * s + 30 + lw}" height="{H * s + 20}" '
           f'viewBox="-10 -10 {W * s + 30 + lw} {H * s + 20}" '
           f'font-family="Hiragino Sans, Noto Sans JP, Yu Gothic, Helvetica, sans-serif" font-size="9">',
           f'<rect x="-10" y="-10" width="{W * s + 30 + lw}" height="{H * s + 20}" fill="#fff"/>']
    lx = W * s + 20
    out.append(f'<text x="{lx}" y="14" font-size="15" font-weight="700" fill="#222">回路ブロック（色）</text>')
    for i, (k, v) in enumerate(legend.items()):
        y = 40 + i * 24
        out.append(f'<rect x="{lx}" y="{y - 12}" width="18" height="14" fill="{colors[k]}" fill-opacity="0.7" stroke="{colors[k]}"/>'
                   f'<text x="{lx + 26}" y="{y}" font-size="13" fill="#222">{v}</text>')
    y = 40 + len(legend) * 24 + 16
    out.append(f'<rect x="{lx}" y="{y - 12}" width="18" height="14" fill="#9ab0a8" stroke="#666"/>'
               f'<text x="{lx + 26}" y="{y}" font-size="13" fill="#222">絶縁バリア（銅箔なし）</text>')
    out.append(f'<circle cx="{lx + 9}" cy="{y + 19}" r="7" fill="#fc3"/>'
               f'<text x="{lx + 26}" y="{y + 24}" font-size="13" fill="#222">テストパッド（測定用）</text>')
    out.append(f'<circle cx="{lx + 9}" cy="{y + 43}" r="7" fill="#000" stroke="#ccc"/>'
               f'<text x="{lx + 26}" y="{y + 48}" font-size="13" fill="#222">取付穴 (M3)</text>')
    out.append(f'<circle cx="{lx + 9}" cy="{y + 67}" r="3" fill="#fe6" stroke="#555"/>'
               f'<text x="{lx + 26}" y="{y + 72}" font-size="13" fill="#222">部品の端子（パッド）</text>')
    out.append(f'<text x="{lx}" y="{y + 104}" font-size="12" fill="#444">基板 100 × 100 mm, 4層</text>')
    out.append(f'<text x="{lx}" y="{y + 122}" font-size="12" fill="#444">部品はすべて表面 (TOP)</text>')
    out.append(f'<text x="{lx}" y="{y + 140}" font-size="12" fill="#444">点線の枠 = 各ブロックの配置範囲</text>')
    out += [
            f'<rect x="0" y="0" width="{W * s}" height="{H * s}" fill="#0b3d2e" stroke="#fd0"/>']
    _, _, band = regions()
    out.append('<polygon points="' + " ".join(f"{x * s},{(H - y) * s}" for x, y in band) + '" fill="#fff" opacity="0.35"/>')
    for name, (zx0, zy0, zx1, zy1) in ZONES.items():
        out.append(f'<rect x="{zx0 * s}" y="{(H - zy1) * s}" width="{(zx1 - zx0) * s}" height="{(zy1 - zy0) * s}" '
                   f'fill="none" stroke="{colors[name]}" stroke-dasharray="4 3" opacity="0.6"/>')
    for hx, hy in HOLES:
        out.append(f'<circle cx="{hx * s}" cy="{(H - hy) * s}" r="{HOLE_D / 2 * s}" fill="#000" stroke="#ccc"/>')
    for ref, (x, y, r) in p.pos.items():
        if ref.startswith("TP"):
            continue
        b = p.box_at(ref, x, y, r)
        col = colors.get(p.comps[ref].sheet, "#fff")
        out.append(f'<rect x="{b[0] * s}" y="{(H - b[3]) * s}" width="{(b[2] - b[0]) * s}" height="{(b[3] - b[1]) * s}" '
                   f'fill="{col}" fill-opacity="{0.55 if p.multipin(ref) else 0.35}" stroke="{col}"/>')
        for n, px, py, net in p.pads_at(ref, x, y, r):
            out.append(f'<circle cx="{px * s}" cy="{(H - py) * s}" r="2" fill="{"#999" if net in GROUNDS else "#fe6"}"/>')
        fs = 9 if p.multipin(ref) else 6
        out.append(f'<text x="{x * s}" y="{(H - y) * s + 3}" fill="#fff" font-size="{fs}" text-anchor="middle">{ref}</text>')
    for t in tps:
        out.append(f'<circle cx="{t["x"] * s}" cy="{(H - t["y"]) * s}" r="{TP_D / 2 * s}" fill="#fc3"/>'
                   f'<text x="{t["x"] * s}" y="{(H - t["y"]) * s - 8}" fill="#fc3" font-size="7" text-anchor="middle">{t["net"]}</text>')
    out.append("</svg>")
    path.write_text("\n".join(out))


def main() -> int:
    D.apply_passives()
    geo = load_geometry()
    missing = [c.ref for c in D.COMPS if c.ref not in geo]
    if missing:
        raise SystemExit(f"components missing on the PCB: {missing}")
    p = Placer(geo)
    p.run()
    tps = p.place_test_pads()
    usb, iso, band = regions()
    plan = {
        "units": "mil",
        "board": {"w": round(W * MM, 3), "h": round(H * MM, 3)},
        "outline": svg_poly([(0, 0), (W, 0), (W, H), (0, H)]),
        "placements": [
            {"ref": ref, "x": round(x * MM, 3), "y": round(y * MM, 3), "rot": r,
             "pads": [{"n": n, "x": round(px * MM, 2), "y": round(py * MM, 2)} for n, px, py, _ in p.pads_at(ref, x, y, r)]}
            for ref, (x, y, r) in p.pos.items() if not ref.startswith("TP")],
        "band": {"poly": svg_poly(band), "name": "ISOLATION_BAND"},
        "pours": [
            {"net": "GND_USB", "poly": svg_poly(usb), "name": "GND_USB"},
            {"net": "GND", "poly": svg_poly(iso), "name": "GND_ISO"},
        ],
        "testPads": [{"name": t["name"], "net": t["net"], "x": round(t["x"] * MM, 3), "y": round(t["y"] * MM, 3),
                      "d": round(TP_D * MM, 3)} for t in tps],
        "holes": [{"x": round(x * MM, 3), "y": round(y * MM, 3), "d": round(HOLE_D * MM, 3)} for x, y in HOLES],
        "texts": [
            {"text": "ECStat rev0.2", "x": round(40 * MM, 1), "y": round(93.5 * MM, 1), "size": round(1.6 * MM, 1)},
            {"text": "USB side", "x": round(2.0 * MM, 1), "y": round(41.5 * MM, 1), "size": round(1.0 * MM, 1)},
            {"text": "ISOLATION", "x": round((XB + 1.6) * MM, 1), "y": round(41.0 * MM, 1), "size": round(0.9 * MM, 1)},
        ],
    }
    stubs, keep = usb_guard(p)
    plan["preroutes"] = {"lines": stubs, "vias": []}   # locked, kept by the router
    plan["keepouts"] = keep
    plan["route"] = dict(route_config(), keepExisting=True)
    BUILD.mkdir(exist_ok=True)
    (BUILD / "pcb_plan.json").write_text(json.dumps(plan, indent=1))
    tmpl = (JS / "06_build_pcb.js").read_text() if (JS / "06_build_pcb.js").exists() else ""
    (BUILD / "06_build_pcb.gen.js").write_text(f"const PLAN = {json.dumps(plan)};\n" + tmpl)
    write_svg(p, tps, BUILD / "pcb_place.svg")
    for line in p.log:
        print(line)
    print(f"placed {len(p.pos) - len(tps)} parts + {len(tps)} test pads; wrote build/pcb_plan.json, build/pcb_place.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())

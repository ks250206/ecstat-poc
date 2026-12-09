#!/usr/bin/env python3
"""ECStat rev0.2 PCB plan: floorplan, hand-laid analog front end, automatic placement of the rest
and silkscreen layout (EasyEDA Pro, 4 layers, all parts on TOP).

    python3 scripts/gen_pcb.py            # needs build/pcb_geom.json (05_probe_pcb.js)
    python3 scripts/gen_pcb.py --silk build/board_vias.json
                                          # after routing: silkscreen again, clear of every via
                                          # on the board (eeda.py pcb-silk, js/13_silk_pcb.js)

Reads  design.py (netlist) and build/pcb_geom.json (footprint geometry probed from the PCB)
Writes build/pcb_plan.json       placements, hand-routed copper, outline, isolation band, pours,
                                 keep-outs, test pads, holes, silkscreen (designators, labels)
       build/pcb_place.svg       placement preview
       build/06_build_pcb.gen.js PLAN + scripts/js/06_build_pcb.js
       build/pcb_pads.json       geometry for check_pcb.py
With --silk only the silkscreen part of pcb_plan.json / pcb_pads.json and the preview change.

Floorplan (board 100 x 100 mm, origin bottom-left, Y up):
  * USB corner (x < XB, y < YB) holds everything on the USB ground (GND_USB).  An L-shaped,
    2 mm copper-free band separates it from the isolated side; ADuM3160, A0515S and B0505S
    straddle the vertical leg of the band.
  * Cell side (right edge): J2, the three cell relays stacked in J2's pin order (K1 CE / CE_S,
    K2 RE / WE_S, K3 WE) and the analog front end.  This is laid out by hand in frontend(), with
    every position computed from the op-amp pins:
      - each high-impedance buffer input (RE_P, WES_P, CES_P) sits inside a guard ring driven by
        its own buffer output; the 1 k protection resistor and the BAV199 clamp sit inside the
        ring, and the ring passes between the input pin and the supply pin next to it
      - the TIA summing node WE_SUM is a straight 10 mm spine from K3 to the OPA192 -IN, with the
        four R || C feedback pairs on both sides of it; the TOP ground pour around it is its guard
      - the cell lines (relay -> J2 and relay -> protection resistor) run on TOP only, without
        vias, through the channels between the relays
    The router may not use TOP inside the guard rings (no pour there either).
  * The other ICs are placed by hand (FIXED); their passives are placed greedily (shortest
    connections, decoupling capacitors at the supply pin of their IC, soft pull to the zone of
    their schematic sheet).  Parts of the other sheets may not enter the analog core.
  * Designators and labels are placed where they cover no pad, no part and no other text.
  * check_preroutes() checks the hand-routed copper against every pad and against each other
    (clearance, unintended contact, and that each hand-routed net is complete) before anything
    is sent to EasyEDA.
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

MIN_CLR = 6.5 / MM        # copper clearance rule (6.5 mil = 0.165 mm)
W_SENS = 0.25             # cell lines and high-impedance inputs
W_GUARD = 0.2             # guard rings
GUARD_OFF = 0.6           # guard track centre to cell line centre along RE_INT / WES_INT (gap 0.375 mm)
GUARD_PAD = 0.8           # ... beside the protection resistor's outer pad (pad half height 0.43 + 0.27 gap)
GUARD_END = 0.3           # the guard stops this far short of the relay contact pad
PAD_MOAT = 0.9            # no other track or pour within this of that relay pad (where the guards stop)
MOAT_GAP = 0.2            # that keep-out to the guard tracks
W_TERM = 0.3              # relay -> J2 (carries the CE current)
W_SPINE = 0.3             # WE_SUM spine
W_COIL = 0.3              # relay coil feed (84 mA pull-in for the three coils)
W_ADC = 0.2               # ADC inputs after the RC filter
VIA_D, VIA_H = 24 / MM, 12 / MM   # hand-placed vias: the router's size (0.61 / 0.30 mm)
L_TOP, L_IN2 = 1, 16      # copper layers used by the hand routing (Inner1 is the ground plane)

# cell side geometry (mm).  Relays: pins 4 / 5 (NO) face J2, COM pins 3 / 6 at x + 1.6, NC pins 2 / 7
# at x - 0.6, coil pins 1 / 8 at x - 3.8; rows at y -/+ 3.25.  12.5 mm pitch leaves 3.9 mm channels.
RELAY_X = 82.5
RELAY_Y = {"K1": 36.0, "K2": 48.5, "K3": 61.0}
TERM_X = 89.3             # vertical leg of the relay -> J2 lines (between the relays and J2's pads)
CH_CES = 41.3             # channel B (K1 / K2): CES_INT here (1 mm from the K1 coil pin), RE_INT at
                          # the RE island's level
SPINE_X = 84.6            # WE_SUM spine; K3 pin 6 (84.1) reaches it with its pad
# feedback pairs above K3, one row each side of the spine: (left, right), pin 1 (WE_SUM) inwards
FB_ROWS = (("R35", "R37"), ("C48", "C50"), ("R36", "R38"), ("C49", "C51"))
WES_LIFT = 0.5            # channel C: WES_INT rises this much before it passes the K2 coil pin
GAP_HAND = 0.1            # gap between the outlines of hand-placed parts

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
    # cell connector and relays (poles in J2 order, so no cell line crosses another)
    "J2": (91.9, 50.0, 90),            # 7-pin pluggable header, plug side at the right edge
    "J3": (91.9, 82.0, 90),
    "K1": (RELAY_X, RELAY_Y["K1"], 0),
    "K2": (RELAY_X, RELAY_Y["K2"], 0),
    "K3": (RELAY_X, RELAY_Y["K3"], 0),
    # analog front end (the passives around these are placed from their pins in frontend())
    "U14": (68.0, 47.9, 0),            # electrometer: RE_P (pin 3) below, WES_P (pin 5) above
    "U27": (71.5, 34.1, 0),            # CE_S buffer: CES_P (pin 5) on top, under channel B
    # U16 (TIA) and D3 go on top of the feedback block: frontend()
    "U17": (73.2, 75.6, 90),           # range force switch, next to the TIA output (pin 6)
    "U18": (72.9, 66.6, 90),           # range sense switch, next to the feedback block
    "U15": (58.5, 49.5, 0),            # difference / current sense / inverter amplifiers
    # control loop (below the relays)
    "U13": (83.13, 28.0, 180),         # CE switch: pin 1 (CE_INT) right under K1 pin 3
    "U10": (74.5, 21.0, 0),            # control amplifier
    "U11": (65.0, 23.0, 0),            # feedback select
    "U12": (65.0, 12.5, 0),            # compensation select
    # converters (between the analog side and the MCU)
    "U19": (38.0, 56.0, 90),           # ADS131M04: analog pins face right, SPI faces the MCU;
                                       # its input filters sit in a row to the right: adc_area()
    "U32": (60.0, 59.0, 0),            # ADC input buffers, beyond the filter row
    "U9": (37.0, 40.0, 0),             # DAC8563: SPI from the MCU arrives without passing the reference
    "U8": (45.0, 40.0, 0),             # REF5025
    # power
    "U4": (41.0, 6.0, 0),              # +13 V LDO
    "U5": (41.0, 16.0, 0),             # -13 V LDO
    "U6": (30.0, 29.0, 0),             # 3V3_D
    "U7": (30.0, 38.0, 0),             # 3V3_A
    # protection / status row (top edge)
    "U20": (52.0, 86.0, 0),
    "SW1": (66.0, 96.4, 0),
    "LED1": (38.0, 98.0, 0),
    "LED4": (43.0, 98.0, 0),
    "LED3": (48.0, 98.0, 0),
    "LED2": (53.0, 98.0, 0),
    # MCU
    "U25": (22.0, 66.0, 0),
    "J4": (16.5, 97.2, 0),
    "SW2": (3.8, 84.0, 90),
}
EDGE_PARTS = {"J1", "J2", "J3", "J4", "SW1", "SW2", "LED1", "LED2", "LED3", "LED4"}
# 3D models for parts whose library device has none (06_build_pcb.js links them to the project copy
# of the device; the 3D views and the STEP file otherwise show bare pads).  TI DGN = HVSSOP-8 with
# exposed pad, 3 x 3 mm body, 4.9 mm over the leads.
MODEL3D = {"U4": "HVSSOP-8_L3.0-W3.0-P0.65-LS4.9-BL-EP", "U5": "HVSSOP-8_L3.0-W3.0-P0.65-LS4.9-BL-EP"}

ZONES = {  # soft placement zones per schematic sheet (x0, y0, x1, y1)
    "USB_ISO": (0, 0, 34, 44),
    "POWER": (22, 0, 56, 30),
    "REF_DAC": (30, 30, 54, 48),
    "ADC": (34, 48, 60, 66),
    "CONTROL": (52, 2, 90, 32),
    "ELECTROMETER": (52, 28, 80, 58),
    "TIA": (62, 56, 90, 82),
    "PROTECT": (34, 74, 86, 100),
    "FAULT": (34, 74, 86, 100),        # fault latch: same area as the comparators that drive it
    "RELAY_CELL": (86, 2, 99, 31),     # coil driver and dummy cell: bottom-right corner
    "MCU": (0, 46, 36, 100),
}
# Hard limits for the greedy placement: only the front-end sheets may use the analog core, and
# nothing of the MCU sheet may come closer to it than x = 44.
ANALOG_CORE = (60.0, 32.0, 90.0, 84.0)
CORE_SHEETS = {"ELECTROMETER", "TIA"}
MCU_MAX_X = 44.0

SILK_SIZES = (1.0, 0.8)       # text height (mm): JLCPCB asks >= 0.8 mm, recommends 1.0 mm
SILK_LINE = {1.0: 0.18, 0.8: 0.15, 1.6: 0.25}   # stroke (mm), >= 0.15 mm
CHAR_W = 0.62                 # character advance / text height of EasyEDA's default font
TEXT_H = 1.1                  # text box height / text height (checked by check_pcb.py silk)
SILK_PAD_GAP = 0.15           # text keeps this far from pads (copper exposed)
SILK_EDGE = 0.4               # and from the board edge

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


def overlap(a, b, gap=0.0) -> bool:
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def pt_seg(px, py, ax, ay, bx, by) -> float:
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def seg_cross(a, b, c, d) -> bool:
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return (o1 * o2 < 0) and (o3 * o4 < 0)


def seg_seg(a, b, c, d) -> float:
    if seg_cross(a, b, c, d):
        return 0.0
    return min(pt_seg(*a, *c, *d), pt_seg(*b, *c, *d), pt_seg(*c, *a, *b), pt_seg(*d, *a, *b))


def seg_rect(a, b, r) -> float:
    """Distance between segment a-b and the axis-aligned rectangle r (0 when they touch)."""
    inside = lambda p: r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]  # noqa: E731
    if inside(a) or inside(b):
        return 0.0
    corners = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    edges = list(zip(corners, corners[1:] + corners[:1]))
    if any(seg_cross(a, b, c, d) for c, d in edges):
        return 0.0
    return min(seg_seg(a, b, c, d) for c, d in edges)


class Fp:
    """Footprint geometry relative to the component origin at rotation 0 (mm)."""

    def __init__(self, probe: dict):
        ox, oy, r = probe["x"], probe["y"], probe["rot"] or 0
        self.fp = probe["fp"]
        self.pads = []
        self.padsz = {}
        # drilled = a MULTI-layer pad with a hole.  An SMD pad can carry a hole size in the library
        # footprint (J1's power pads do) without being drilled: EasyEDA exports no drill for it.
        self.tht = {str(p["n"]) for p in probe["pads"] if p.get("hole") and p.get("layer", 12) == 12}
        for p in probe["pads"]:
            x, y = rot(p["x"] - ox, p["y"] - oy, -r)
            self.pads.append((p["n"], x / MM, y / MM, p["net"] or ""))
            shape = p.get("pad") or ["RECT", 0, 0]
            if shape[0] == "POLYGON":       # polygon source in mil: take its bounding box
                xs = [v for v in shape[1] if not isinstance(v, str)][0::2]
                ys = [v for v in shape[1] if not isinstance(v, str)][1::2]
                w, h = (max(xs) - min(xs)) / MM, (max(ys) - min(ys)) / MM
            else:
                w, h = float(shape[1]) / MM, float(shape[2]) / MM
            # pad sizes are given in the pad's own frame; turn them into the footprint frame
            if p.get("rot") is not None and round((p["rot"] - r) % 180) == 90:
                w, h = h, w
            self.padsz[str(p["n"])] = (w, h)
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
        # pad nets come from design.py, not from the probe (the PCB may still hold the old netlist)
        for ref, f in geo.items():
            if ref in self.comps:
                pins = self.comps[ref].pins
                f.pads = [(n, x, y, pins.get(str(n), "") or "") for n, x, y, _ in f.pads]
        self.pos: dict[str, tuple[float, float, float]] = {}
        self.rects: dict[str, tuple[float, float, float, float]] = {}   # inflated boxes
        self.net_pads: dict[str, list[tuple[float, float, str]]] = {}  # net -> placed pad positions
        self.bucket: dict[tuple[int, int], set[str]] = {}
        self.owner = self._owners()
        self.claimed: set[tuple[str, str]] = set()
        self.log: list[str] = []
        self.hand: list[str] = []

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

    def pad_rects(self, ref):
        """(pad number, net, rect) of a placed part; pads are rotated in 90 degree steps only."""
        x, y, r = self.pos[ref]
        for n, px, py, net in self.pads_at(ref, x, y, r):
            w, h = self.geo[ref].padsz.get(str(n), (0.0, 0.0))
            if round(r) % 180 == 90:
                w, h = h, w
            yield str(n), net, (px - w / 2, py - h / 2, px + w / 2, py + h / 2)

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

    def collides(self, rect, ignore=(), skip=None):
        """First obstacle overlapping rect.  skip=<ref>: a designator box, which may lie on copper
        (hand routing, guard rings) and next to its own part, but not on any part."""
        hit = set()
        for k in self._keys(rect):
            hit |= self.bucket.get(k, set())
        for name in sorted(hit):
            if name in ignore:
                continue
            if skip is not None and (name == skip or name.startswith(("PRE", "GUARD_"))):
                continue
            if overlap(rect, self.rects[name]):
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

    def forbidden(self, ref, body) -> bool:
        sheet = self.comps[ref].sheet if ref in self.comps else ""
        if sheet not in CORE_SHEETS and overlap(body, ANALOG_CORE):
            return True
        return sheet == "MCU" and body[2] > MCU_MAX_X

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
        if ref in self.pos:
            raise SystemExit(f"{ref} placed twice")
        self.pos[ref] = (x, y, r)
        self.add_obstacle(ref, self.box_at(ref, x, y, r, self.margin(ref)))
        for n, px, py, net in self.pads_at(ref, x, y, r):
            if net:
                self.net_pads.setdefault(net, []).append((px, py, ref))

    def pin(self, ref, n):
        for n_, x, y, _ in self.pads_at(ref, *self.pos[ref]):
            if str(n_) == str(n):
                return x, y
        raise SystemExit(f"{ref} has no pad {n}")

    def net_of(self, ref, n) -> str:
        return self.comps[ref].pins.get(str(n), "") or ""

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
                if not self.inside_domain(ref, body, dom) or self.forbidden(ref, body):
                    continue
                if self.collides(self.box_at(ref, x, y, r, m)):
                    continue
                label = self.label_room(ref, self.box_at(ref, x, y, r))
                if label is None:
                    continue
                self.place(ref, x, y, r)
                self.add_obstacle(f"LBL_{ref}", label)
                for n_, px, py, net in self.geo[ref].pads:
                    own = self.owner.get(ref, {}).get(net)
                    if own:
                        pts, _ = self.targets(ref, net)
                        ax, ay = (x + rot(px, py, r)[0], y + rot(px, py, r)[1])
                        best = min(pts, key=lambda p: math.hypot(p[0] - ax, p[1] - ay))
                        self.claimed.add((own, f"{best[0]:.3f},{best[1]:.3f}"))
                return c
        raise SystemExit(f"no room for {ref}")

    def label_room(self, ref, body):
        """Room for the designator next to a part (1.0 mm text, any side); None if there is none.
        Reserved when the part is placed, so the parts placed later leave it free."""
        cx, cy = (body[0] + body[2]) / 2, (body[1] + body[3]) / 2
        n = len(ref)
        for rr in (0, 90):
            w, h = CHAR_W * n + 0.15 + 0.1, TEXT_H + 0.1
            if rr:
                w, h = h, w
            for side in ("top", "bottom", "right", "left"):
                for sl in (0.0, -0.8, 0.8):
                    if side == "top":
                        x, y = cx + sl, body[3] + 0.15 + h / 2
                    elif side == "bottom":
                        x, y = cx + sl, body[1] - 0.15 - h / 2
                    elif side == "right":
                        x, y = body[2] + 0.15 + w / 2, cy + sl
                    else:
                        x, y = body[0] - 0.15 - w / 2, cy + sl
                    r = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                    if r[0] < SILK_EDGE or r[1] < SILK_EDGE or r[2] > W - SILK_EDGE or r[3] > H - SILK_EDGE:
                        continue
                    if not self.collides(r, skip=ref):
                        return r
        return None

    def place_fixed(self):
        for i, (hx, hy) in enumerate(HOLES):
            self.add_obstacle(f"HOLE{i + 1}", (hx - HOLE_KEEP, hy - HOLE_KEEP, hx + HOLE_KEEP, hy + HOLE_KEEP))
        for ref, (x, y, r) in FIXED.items():
            if r is None:
                r = next((rr for rr in (0, 90, 180, 270) if not self.barrier_errors(ref, x, y, rr)), None)
                if r is None:
                    raise SystemExit(f"no rotation puts {ref} across the isolation barrier")
            if ref in ISOLATORS and self.barrier_errors(ref, x, y, r):
                raise SystemExit(f"{ref}: pads on the wrong side of the barrier: {self.barrier_errors(ref, x, y, r)}")
            self.place_hand(ref, x, y, r)
            dom = "fixed" if ref in ISOLATORS else self.domain(ref)
            if dom != "fixed" and not self.inside_domain(ref, self.box_at(ref, x, y, r), dom):
                self.log.append(f"WARN fixed {ref} outside its {dom} area")

    def place_hand(self, ref, x, y, r):
        """Hand-placed parts: their outlines (footprint silk + pads) may not overlap, and no pad may
        come closer than the clearance rule to a pad of another net.  Either is a hard error."""
        self.place(ref, x, y, r)
        body = self.box_at(ref, x, y, r)
        mine = list(self.pad_rects(ref))
        for other in self.hand:
            ob = self.box_at(other, *self.pos[other])
            if overlap(body, ob, -0.02):
                raise SystemExit(f"hand-placed {ref} {tuple(round(v, 2) for v in body)} overlaps "
                                 f"{other} {tuple(round(v, 2) for v in ob)}")
            if not overlap(body, ob, 1.0):
                continue
            for n1, net1, r1 in mine:
                for n2, net2, r2 in self.pad_rects(other):
                    if overlap(r1, r2, MIN_CLR) and not (net1 and net1 == net2):
                        raise SystemExit(f"hand-placed {ref}.{n1} ({net1}) too close to {other}.{n2} ({net2})")
        self.hand.append(ref)

    def place_rest(self):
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
            self.geo[name].padsz = {"1": (TP_D, TP_D)}
            self.geo[name].tht = set()
            self.geo[name].box = (-TP_D / 2 - 0.2, -TP_D / 2 - 0.2, TP_D / 2 + 0.2, TP_D / 2 + 0.2)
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
                    body = self.box_at(name, x, y, 0)
                    if not self.inside_domain(name, body, "iso"):
                        continue
                    # keep test pads (probe contact, finger) out of the analog core
                    if overlap(body, ANALOG_CORE):
                        continue
                    # room for the net label above the pad
                    if self.collides(self.box_at(name, x, y, 0, CLR / 2)) or \
                            self.collides((x - 1.6, y + TP_D / 2, x + 1.6, y + TP_D / 2 + 1.4)):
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


# ------------------------------------------------------------------ hand-laid analog front end
class Pre:
    """Hand-routed copper (mm): locked tracks and vias the router keeps, and no-pour areas."""

    def __init__(self):
        self.lines: list[dict] = []
        self.vias: list[tuple[str, float, float]] = []
        self.nopour: list[list[tuple[float, float]]] = []
        self.complete: set[str] = set()     # cell lines: routed completely by hand, TOP only (checked)
        self.done: set[str] = set()         # other nets routed completely by hand (checked)
        self.guards: list[tuple[str, list[tuple[float, float]]]] = []   # (net, track): solder mask opened
        self.guarded: dict[str, str] = {}   # net -> its guard net (check_pcb: no other copper close by)
        self.nowires: list[list[tuple[float, float]]] = []   # TOP: no tracks (other nets) and no pour

    def via(self, net, x, y):
        self.vias.append((net, round(x, 4), round(y, 4)))

    def add(self, net, w, pts, layer=L_TOP):
        out = []
        for x, y in pts:      # EasyEDA refuses zero-length segments: drop repeated points
            q = (round(x, 4), round(y, 4))
            if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-3:
                out.append(q)
        if len(out) < 2:
            raise SystemExit(f"{net}: hand-routed track of zero length at {pts[0]}")
        self.lines.append({"net": net, "w": w, "pts": out, "layer": layer})

    def segments(self):
        for ln in self.lines:
            for a, b in zip(ln["pts"], ln["pts"][1:]):
                yield ln["net"], ln["w"], a, b, ln["layer"]


def guard_island(p: Placer, pre: Pre, ic: str, pin_in: str, out: int, h: float, diode: str, res: str):
    """Input protection of a unity-gain buffer, inside a guard ring driven by the buffer output.

    Local frame: u along the pin row (towards the relays = +x), v away from the package (out = +1
    for the top row, -1 for the bottom row), origin at the +IN pin.  The buffer's -IN and output
    are the next two pins at u = -1.27 / -2.54.  The node (+IN, clamp pin 3, resistor pin 2) runs
    straight out from the pin to v = h; the ring passes between the clamp's pin 3 and its supply
    pins, between the two resistor pads, between +IN and the pin at u = +1.27 (a supply pin on
    the OPA2140) and under the package back to -IN and the output.  All gaps >= 0.2 mm (rule 0.165).
    Returns (net, point) of the resistor's outer pad, where the cell line arrives, the guard net and
    the x of the ring's leg between the two resistor pads (guard_channel starts there)."""
    px, py = p.pin(ic, pin_in)
    B = lambda u, v: (px + u, py + out * v)  # noqa: E731
    n_in = p.net_of(ic, pin_in)
    row = {}
    for n_, x, y, _ in p.pads_at(ic, *p.pos[ic]):
        if abs(y - py) < 0.05:
            row[round((x - px) / 1.27)] = (str(n_), round(x - px, 3))
    buf_pin, out_pin = row.get(-1), row.get(-2)
    if not buf_pin or not out_pin or abs(buf_pin[1] + 1.27) > 0.03 or abs(out_pin[1] + 2.54) > 0.03:
        raise SystemExit(f"{ic}.{pin_in}: -IN / output pins are not where guard_island expects them")
    buf = p.net_of(ic, buf_pin[0])
    if p.net_of(ic, out_pin[0]) != buf or not buf:
        raise SystemExit(f"{ic}.{pin_in}: {buf_pin[0]} / {out_pin[0]} are not the buffer output")
    # h is a minimum: the clamp's outline must clear the op-amp's outline
    icb = p.box_at(ic, *p.pos[ic])
    edge = icb[3] - py if out > 0 else py - icb[1]
    hd = (p.geo[diode].box[3] - p.geo[diode].box[1]) / 2
    h = round(max(h, edge + GAP_HAND + hd), 2)
    p.place_hand(diode, *B(-1.52, h), 180)       # pin 3 towards the node, supply pins away from it
    p.place_hand(res, *B(1.76, h), 180)          # pin 2 on the node, pin 1 towards the relays
    for ref, n, want in ((diode, "3", B(-0.42, h)), (res, "2", B(1.01, h)), (res, "1", B(2.51, h))):
        got = p.pin(ref, n)
        if math.hypot(got[0] - want[0], got[1] - want[1]) > 0.02:
            raise SystemExit(f"{ref}.{n} at {got}, expected {want}")
    if p.net_of(diode, "3") != n_in or p.net_of(res, "2") != n_in:
        raise SystemExit(f"{diode} / {res} are not on {n_in}")
    pre.add(n_in, W_SENS, [B(0, 0), B(0, h), B(1.01, h)])
    ring = [B(-1.27, 0.5), B(-1.27, 1.7), B(-1.62, 1.7), B(-1.62, h + 0.8), B(1.76, h + 0.8), B(1.76, 1.7),
            B(0.635, 1.7), B(0.635, -1.2), B(-2.54, -1.2), B(-2.54, -0.5)]
    pre.add(buf, W_GUARD, ring)
    pre.guards.append((buf, pre.lines[-1]["pts"]))
    pre.add(buf, W_GUARD, [B(-1.27, -1.2), B(-1.27, -0.5)])
    pre.guards.append((buf, pre.lines[-1]["pts"]))
    pre.nopour.append([B(-1.62, 1.7), B(-1.62, h + 0.8), B(1.76, h + 0.8), B(1.76, 1.7), B(0.635, 1.7),
                       B(0.635, -1.2), B(-1.27, -1.2), B(-1.27, 1.7)])
    pre.complete.add(n_in)
    pre.guarded[n_in] = buf
    xs = [q[0] for q in ring]
    ys = [q[1] for q in ring]
    p.add_obstacle(f"GUARD_{n_in}", (min(xs) - 0.3, min(ys) - 0.3, max(xs) + 0.3, max(ys) + 0.3))
    if h - GUARD_PAD < 1.7:
        raise SystemExit(f"{ic}.{pin_in}: h = {h} leaves no room for the guard beside {res} pin 1")
    return p.net_of(res, "1"), B(2.51, h), buf, px + 1.76


def offset_path(pts, d):
    """The polyline pts moved d to the left of its direction of travel, corners mitred."""
    segs = []
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / L * d, (b[0] - a[0]) / L * d
        segs.append(((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)))
    out = [segs[0][0]]
    for (a1, b1), (a2, b2) in zip(segs, segs[1:]):
        d1 = (b1[0] - a1[0], b1[1] - a1[1])
        d2 = (b2[0] - a2[0], b2[1] - a2[1])
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-9:
            out.append(b1)
            continue
        t = ((a2[0] - a1[0]) * d2[1] - (a2[1] - a1[1]) * d2[0]) / den
        out.append((a1[0] + t * d1[0], a1[1] + t * d1[1]))
    out.append(segs[-1][1])
    return out


def guard_channel(p: Placer, pre: Pre, buf: str, ring_x: float, path, res: str, relay: str, pin: str):
    """Guard tracks (the buffer output, at the cell line's own potential) on both sides of a cell line,
    from the guard ring around the protection resistor's outer pad to just short of the relay contact.
    Leakage from the supplies, the ground pour or the other cell lines then ends in the guard instead
    of the electrode line.  path: the cell line from the resistor's outer pad (first leg along +x) to
    the relay pin (last leg vertical)."""
    (x0, y0), (x1, y1) = path[0], path[1]
    if abs(y1 - y0) > 1e-6 or x1 <= x0:
        raise SystemExit(f"guard_channel {buf}: the cell line must leave {res} along +x")
    (xa, ya), (xb, yb) = path[-2], path[-1]
    if abs(xb - xa) > 1e-6:
        raise SystemExit(f"guard_channel {buf}: the cell line must reach {relay}.{pin} vertically")
    pad = next(r for n, _, r in p.pad_rects(res) if str(n) == "1")
    kpad = next(r for n, _, r in p.pad_rects(relay) if str(n) == pin)
    up = yb > ya
    y_stop = kpad[1] - GUARD_END - W_GUARD / 2 if up else kpad[3] + GUARD_END + W_GUARD / 2
    x_arm = pad[2] + 0.35                     # the arms pass the pad, then step in to GUARD_OFF
    sides = []
    for s in (+1, -1):
        off = offset_path(path, s * GUARD_OFF)
        if off[1][0] < x_arm + 0.2 + 0.3:
            raise SystemExit(f"guard_channel {buf}: first leg too short for the arms")
        pts = [(ring_x, y0 + s * GUARD_PAD), (x_arm, y0 + s * GUARD_PAD), (x_arm + 0.2, y0 + s * GUARD_OFF)]
        pts += off[1:-1] + [(off[-1][0], y_stop)]
        if (y_stop - off[-2][1]) * (1 if up else -1) < 0.05:
            raise SystemExit(f"guard_channel {buf}: no room for the last leg at {relay}.{pin}")
        pre.add(buf, W_GUARD, pts)
        pre.guards.append((buf, pre.lines[-1]["pts"]))
        sides.append(pre.lines[-1]["pts"])
    left, right = sides
    for i in range(len(left) - 1):            # no pour between the guards
        pre.nopour.append([left[i], left[i + 1], right[i + 1], right[i]])
    # Around the relay pad, where the guards stop, a C-shaped keep-out (no tracks, no pour) keeps
    # other copper PAD_MOAT away from it; its opening is the channel the line and the guards come in by.
    # The keep-out stays MOAT_GAP clear of the guards (DRC spaces tracks from rule regions too): the
    # opening is that much wider than the two guards, and on the entry side the wings stop short of
    # a guard that turns in level with the pad (WE_S, lifted past the K2 coil pin, does).
    x0, y0, x1, y1 = kpad
    i, c = 0.15, GUARD_OFF + W_GUARD / 2 + MOAT_GAP
    cx = xb
    edge = y0 if up else y1
    o_in = PAD_MOAT
    for pts in sides:
        for a, b in zip(pts, pts[1:]):
            if abs(a[1] - b[1]) > 1e-6 or (a[1] - edge) * (1 if up else -1) > 0:
                continue
            lo, hi = min(a[0], b[0]), max(a[0], b[0])
            if hi > x0 - PAD_MOAT and lo < cx - c or hi > cx + c and lo < x1 + PAD_MOAT:
                o_in = min(o_in, abs(a[1] - edge) - W_GUARD / 2 - MOAT_GAP)
    if o_in < i + 0.1:
        raise SystemExit(f"guard_channel {buf}: a guard runs too close to {relay}.{pin} for the keep-out")
    o = PAD_MOAT
    if up:      # line arrives from below: the opening is in the bottom edge
        pre.nowires.append([(cx - c, y0 - o_in), (x0 - o, y0 - o_in), (x0 - o, y1 + o), (x1 + o, y1 + o),
                            (x1 + o, y0 - o_in), (cx + c, y0 - o_in), (cx + c, y0 - i), (x1 + i, y0 - i),
                            (x1 + i, y1 + i), (x0 - i, y1 + i), (x0 - i, y0 - i), (cx - c, y0 - i)])
    else:       # from above: the opening is in the top edge
        pre.nowires.append([(cx - c, y1 + o_in), (x0 - o, y1 + o_in), (x0 - o, y0 - o), (x1 + o, y0 - o),
                            (x1 + o, y1 + o_in), (cx + c, y1 + o_in), (cx + c, y1 + i), (x1 + i, y1 + i),
                            (x1 + i, y0 - i), (x0 - i, y0 - i), (x0 - i, y1 + i), (cx - c, y1 + i)])


def frontend(p: Placer, pre: Pre):
    """Hand placement and routing of everything between J2 and the first op-amp stage."""
    def check(ref, n, net):
        if p.net_of(ref, n) != net:
            raise SystemExit(f"{ref}.{n} is {p.net_of(ref, n)!r}, expected {net}")

    # relay contacts -> J2: out of the NO pin, along x = TERM_X, into the J2 pad
    for k, n, j in (("K1", "4", "1"), ("K1", "5", "2"), ("K2", "4", "3"), ("K2", "5", "4"), ("K3", "5", "5")):
        net = p.net_of(k, n)
        check("J2", j, net)
        a, b = p.pin(k, n), p.pin("J2", j)
        pre.add(net, W_TERM, [a, (TERM_X, a[1]), (TERM_X, b[1]), b])
        pre.complete.add(net)

    # electrometer U14: RE from channel B (below), WE_S from channel C (above)
    # RE and WE_S run between guard tracks all the way to the relay (guard_channel): a pA of leakage
    # into either line is a pA in the measured current
    net, end, buf, ring_x = guard_island(p, pre, "U14", "3", -1, 2.5, "D1", "R24")
    k = p.pin("K2", "3")
    check("K2", "3", net)
    path = [end, (k[0], end[1]), k]
    pre.add(net, W_SENS, path)
    guard_channel(p, pre, buf, ring_x, path, "R24", "K2", "3")
    pre.guarded[net] = buf
    pre.complete.add(net)
    net, end, buf, ring_x = guard_island(p, pre, "U14", "5", +1, 2.9, "D2", "R25")
    k = p.pin("K2", "6")
    check("K2", "6", net)
    # up by WES_LIFT before the relay, so the line passes the K2 coil pin (K1_DRV) 1 mm away
    xj = RELAY_X - 3.8 - 1.6
    path = [end, (xj, end[1]), (xj + WES_LIFT, end[1] + WES_LIFT), (k[0], end[1] + WES_LIFT), k]
    pre.add(net, W_SENS, path)
    guard_channel(p, pre, buf, ring_x, path, "R25", "K2", "6")
    pre.guarded[net] = buf
    pre.complete.add(net)

    # CE_S buffer U27: from channel B down to the island under it; the 10 M fallback to CE_INT
    # sits right below the protection resistor
    # CE_S: no guard along the line (leakage into it goes to the driven CE electrode, not into the
    # measured current), the guard ring at the buffer input is enough
    net, end, _, _ = guard_island(p, pre, "U27", "5", +1, 2.9, "D5", "R71")
    k = p.pin("K1", "6")
    check("K1", "6", net)
    pre.add(net, W_SENS, [k, (k[0], CH_CES), (end[0] + 0.7, CH_CES), (end[0], CH_CES - 0.7), end])
    p.place_hand("R72", end[0], end[1] - 3.0, 270)
    check("R72", "1", net)
    pre.add(net, W_SENS, [end, p.pin("R72", "1")])
    pre.complete.add(net)

    # TIA: WE_SUM spine from K3 pin 6 up to U16 pin 2, feedback pairs on both sides.  Each row
    # sits on the one below (outline to outline GAP_HAND), pin 1 of each part next to the spine.
    k = p.pin("K3", "6")
    check("K3", "6", "WE_SUM")
    sx = SPINE_X
    y = p.box_at("K3", *p.pos["K3"])[3] + GAP_HAND
    rf_pins = {}
    for left, right in FB_ROWS:
        hh = max((p.geo[r].box[3] - p.geo[r].box[1]) / 2 for r in (left, right))
        yc = y + hh
        for ref, side in ((left, -1), (right, +1)):
            f = p.geo[ref]
            cy = (f.box[1] + f.box[3]) / 2
            if side > 0:      # rot 0: pin 1 on the left
                cx = sx + GAP_HAND / 2 - f.box[0]
                p.place_hand(ref, cx, yc - cy, 0)
            else:             # rot 180: pin 1 on the right
                cx = sx - GAP_HAND / 2 + f.box[0]
                p.place_hand(ref, cx, yc + cy, 180)
            check(ref, "1", "WE_SUM")
            p1 = p.pin(ref, "1")
            pre.add("WE_SUM", W_SPINE, [(sx, p1[1]), p1])
            rf_pins.setdefault((side, p.net_of(ref, "2")), []).append(p.pin(ref, "2"))
        y = yc + hh + GAP_HAND
    for (side, rf), pts in rf_pins.items():      # R and C of one range: pin 2 to pin 2
        if len(pts) != 2:
            raise SystemExit(f"feedback {rf}: expected an R and a C on the same side, got {pts}")
        (xa, ya), (xb, yb) = pts
        xo = side * max(side * xa, side * xb)       # outer of the two pins
        pre.add(rf, W_SENS, [(xa, ya), (xo, ya), (xo, yb), (xb, yb)])
    # U16 and the clamp above the block: U16 pin 2 (-IN) pad ends 0.4 mm short of the spine
    u = p.geo["U16"]
    n2 = next((px, py) for n_, px, py, _ in u.pads if str(n_) == "2")
    # rot 90: (px, py) -> (-py, px); outline bottom = y_u + box[0]
    d3y = max(y - u.box[0] + n2[0], y - p.geo["D3"].box[1])
    w2 = u.padsz["2"][1]
    ux = sx - 0.4 - w2 / 2 + n2[1]           # pin 2 centre at x_u - py
    p.place_hand("U16", ux, d3y - n2[0], 90)
    check("U16", "2", "WE_SUM")
    p.place_hand("D3", sx + GAP_HAND / 2 - p.geo["D3"].box[0], d3y, 0)   # pin 3 on the spine
    check("D3", "3", "WE_SUM")
    u2, d3 = p.pin("U16", "2"), p.pin("D3", "3")
    if abs(u2[1] - d3y) > 0.01 or abs(d3[1] - d3y) > 0.01:
        raise SystemExit(f"U16 pin 2 {u2} / D3 pin 3 {d3} not on the spine top y = {d3y}")
    pre.add("WE_SUM", W_SPINE, [k, (sx, k[1]), (sx, d3y)])
    pre.add("WE_SUM", W_SPINE, [(u2[0], d3y), d3])
    pre.complete.add("WE_SUM")


def block_preroutes(p: Placer, pre: Pre):
    """Keep the auto-placed parts off the hand-routed copper on TOP and off the vias."""
    for i, (net, w, a, b, layer) in enumerate(pre.segments()):
        if layer != L_TOP:
            continue
        m = w / 2 + 0.3
        p.add_obstacle(f"PRE{i}", (min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m))
    for i, (net, x, y) in enumerate(pre.vias):
        m = VIA_D / 2 + 0.3
        p.add_obstacle(f"VIA{i}", (x - m, y - m, x + m, y + m))


def rot_for(p: Placer, ref, x, y, net, side, rots):
    """The rotation (from rots) that puts the pad of `net` on `side` (W / E / S / N) of the part."""
    for r in rots:
        pads = list(p.pads_at(ref, x, y, r))
        key = {"W": lambda t: t[1], "E": lambda t: -t[1], "S": lambda t: t[2], "N": lambda t: -t[2]}[side]
        if min(pads, key=key)[3] == net:
            return r
    raise SystemExit(f"{ref}: no rotation in {rots} puts {net} on the {side} side")


def relay_drive(p: Placer, pre: Pre):
    """Coil driver of K1-K3 in the corner below the relays, coil feed on Inner2.

    The coils are fed from their outer pins (x = RELAY_X - 3.8), which face the front end, and the
    cell lines cross that column between the relays on TOP.  So the coil current never runs on TOP
    there: each coil pin drops through a via under its relay, two parallel tracks on Inner2 (under
    the Inner1 ground plane) carry 5V_ISO_RAW and K1_DRV down to the driver, and K1_DRV is complete
    by hand.  The driver: D4 flyback, R104 33 R hold resistor between Q1 (hold) and Q2 (pull-in),
    with their gate networks next to them."""
    place = {
        "D4": (88.05, 23.85, 90), "R104": (91.45, 26.35, 90), "Q2": (95.10, 26.15, 0),
        "R103": (98.10, 25.90, 90), "D6": (95.45, 21.70, 270), "Q1": (91.45, 22.00, 270),
        "R63": (90.50, 18.60, 90), "R64": (92.20, 18.60, 270),
        "C98": (98.00, 20.60, 90), "R102": (98.00, 17.20, 90),
    }
    for ref, (x, y, r) in place.items():
        p.place_hand(ref, x, y, r)
    expect = {("Q1", "3"): "K1_HLD", ("R104", "1"): "K1_HLD", ("R104", "2"): "K1_DRV", ("D4", "2"): "K1_DRV",
              ("D4", "1"): "5V_ISO_RAW", ("Q2", "3"): "K1_DRV", ("Q1", "1"): "K1_G", ("R63", "2"): "K1_G",
              ("R64", "1"): "K1_G", ("C98", "2"): "K1P_G", ("C98", "1"): "K1P_C", ("R102", "2"): "K1P_C"}
    for (ref, n), net in expect.items():
        if p.net_of(ref, n) != net:
            raise SystemExit(f"{ref}.{n} is {p.net_of(ref, n)!r}, expected {net}")
    q1, r1, r2 = p.pin("Q1", "3"), p.pin("R104", "1"), p.pin("R104", "2")
    d1, d2, q2 = p.pin("D4", "1"), p.pin("D4", "2"), p.pin("Q2", "3")
    pre.add("K1_HLD", W_COIL, [q1, r1])
    pre.done.add("K1_HLD")
    # K1_DRV on TOP: D4 and Q2 into R104 pin 2, then down to Inner2 just above R104
    pre.add("K1_DRV", W_COIL, [d2, (d2[0], r2[1] - 0.93), (d2[0] + 0.93, r2[1]), r2])
    pre.add("K1_DRV", W_COIL, [q2, (q2[0] - 0.8, q2[1]), (q2[0] - 0.8, r2[1]), r2])
    v_drv = (r2[0], r2[1] + 1.87)
    pre.add("K1_DRV", W_COIL, [r2, v_drv])
    pre.via("K1_DRV", *v_drv)
    # 5V_ISO_RAW (the coil supply, ahead of FB3): D4 pin 1 down to Inner2 below D4
    v_5v = (d1[0], d1[1] - 1.82)
    pre.add("5V_ISO_RAW", W_COIL, [d1, v_5v])
    pre.via("5V_ISO_RAW", *v_5v)
    # coil pins: via under each relay body, 2 mm in from the pin (K1_DRV 0.5 mm right of the pin
    # column, 5V_ISO_RAW 0.5 mm left of it: the two Inner2 tracks run 1 mm apart)
    xd, xv = RELAY_X - 3.8 + 0.5, RELAY_X - 3.8 - 0.5
    top_drv = top_5v = None
    for k in ("K1", "K2", "K3"):
        for n, net, dx, dy in (("8", "K1_DRV", 0.5, -2.05), ("1", "5V_ISO_RAW", -0.5, 2.05)):
            if p.net_of(k, n) != net:
                raise SystemExit(f"{k}.{n} is {p.net_of(k, n)!r}, expected {net}")
            a = p.pin(k, n)
            v = (a[0] + dx, a[1] + dy)
            pre.add(net, W_COIL, [a, v])
            pre.via(net, *v)
        top_drv = (xd, p.pin(k, "8")[1] - 2.05)
        top_5v = (xv, p.pin(k, "1")[1] + 2.05)
    y_drv = v_drv[1]                         # K1_DRV runs west under the CE switch at this height
    pre.add("K1_DRV", W_COIL, [top_drv, (xd, y_drv + 0.8), (xd + 0.8, y_drv), v_drv], L_IN2)
    y_5v = y_drv - 1.1                       # 5V_ISO_RAW turns 1.1 mm below it, then down to D4
    pre.add("5V_ISO_RAW", W_COIL, [top_5v, (xv, y_5v), (xv + (y_5v - v_5v[1]), v_5v[1]), v_5v], L_IN2)
    pre.done.add("K1_DRV")


def adc_area(p: Placer, pre: Pre):
    """ADS131M04 inputs: the RC filters in line with their tracks, in a row beside the analog pins.

    The eight inputs (pins 3-10, 0.65 mm pitch) fan out upwards at 45 degrees, all bending at the
    same x, into pairs 1.4 mm apart (the pad pitch of the 0603 capacitor), 0.9 mm between pairs.
    Each differential capacitor stands across its pair, channels 0 / 2 in the first column and 1 / 3
    in the second, so the lines of the other channels pass between them.  Then each line ends on its
    1.5 k resistor: every other line in a third column, the rest in a fourth, so the resistors of
    neighbouring lines do not collide.  Nothing of the filter row goes below pin 3, so AVDD / AGND
    (pins 1-2) reach their capacitor directly.  On the other side, ADC_CAP (pin 18) has its
    capacitor at the pin and the clock and SPI pins face the MCU."""
    pins = ["3", "4", "5", "6", "7", "8", "9", "10"]
    nets = [p.net_of("U19", n) for n in pins]
    ys = [p.pin("U19", n)[1] for n in pins]
    east = max(r[2] for n, net, r in p.pad_rects("U19") if n in pins)
    X = east + 0.46
    L = [ys[0] + o for o in (0, 1.4, 2.3, 3.7, 4.6, 6.0, 6.9, 8.3)]
    xa = X + max(l_ - y for l_, y in zip(L, ys)) + 0.55
    xb = xa + 2.1
    xc = xb + 0.84 + 1.46 + 0.15
    xd = xc + 2.92 + 0.15
    caps = (("C59", 0, 1, xa), ("C60", 2, 3, xb), ("C61", 4, 5, xa), ("C62", 6, 7, xb))
    for ref, i, j, x in caps:
        y = (L[i] + L[j]) / 2
        p.place_hand(ref, x, y, rot_for(p, ref, x, y, nets[i], "S", (90, 270)))
        if {p.net_of(ref, "1"), p.net_of(ref, "2")} != {nets[i], nets[j]}:
            raise SystemExit(f"{ref} is not across {nets[i]} / {nets[j]}")
    ends = []
    for k, net in enumerate(nets):
        ref = next(c.ref for c in D.COMPS if c.ref.startswith("R") and net in c.pins.values())
        x = xc if k % 2 == 0 else xd
        p.place_hand(ref, x, L[k], rot_for(p, ref, x, L[k], net, "W", (0, 180)))
        end = min((q for q in p.pads_at(ref, *p.pos[ref]) if q[3] == net), key=lambda q: q[1])
        ends.append((end[1], end[2]))
    for k, net in enumerate(nets):
        pre.add(net, W_ADC, [(p.pin("U19", pins[k])), (X, ys[k]), (X + L[k] - ys[k], L[k]), ends[k]])
        pre.done.add(net)
    # AVDD / AGND (pins 1, 2): 100 nF straight beside them, below the filter row
    y1, y2 = p.pin("U19", "1")[1], p.pin("U19", "2")[1]
    cx = east + 1.16
    p.place_hand("C55", cx, y2 - 0.05 - 0.7, rot_for(p, "C55", cx, y2 - 0.75, "3V3_A", "S", (90, 270)))
    a1, g1 = p.pin("C55", "1"), p.pin("C55", "2")
    if p.net_of("C55", "1") != "3V3_A" or p.net_of("C55", "2") != "GND":
        raise SystemExit("C55 is expected on 3V3_A / GND")
    pre.add("GND", W_ADC, [p.pin("U19", "2"), (g1[0], y2)])
    pre.add("3V3_A", W_ADC, [p.pin("U19", "1"), (east + 0.26, y1), (a1[0] - 0.15, a1[1] + 0.05)])
    # ADC_CAP (pin 18) and its 220 nF; ground from pin 19
    c18, c19 = p.pin("U19", "18"), p.pin("U19", "19")
    w18 = min(r[0] for n, net, r in p.pad_rects("U19") if n == "18")
    cx = w18 - 0.51 - 0.45
    p.place_hand("C58", cx, c18[1] - 0.775, rot_for(p, "C58", cx, c18[1] - 0.775, "ADC_CAP", "N", (90, 270)))
    k1, k2 = p.pin("C58", "1"), p.pin("C58", "2")
    pre.add("ADC_CAP", W_ADC, [c18, (k1[0], c18[1])])
    pre.done.add("ADC_CAP")
    pre.add("GND", W_ADC, [c19, (w18 - 0.16, c19[1]), (k2[0] + 0.2, k2[1] + 0.225)])


def reference_caps(p: Placer, pre: Pre):
    """REF5025 output (10 uF) and noise-reduction (1 uF) capacitors at their pins, and the DAC8563
    reference bypass (100 nF) beside its VREF pin, outside the SPI pins."""
    v6, n5, d10 = p.pin("U8", "6"), p.pin("U8", "5"), p.pin("U9", "10")
    for ref, n, net in (("U8", "6", "VREF2V5"), ("U8", "5", "REF_NR"), ("U9", "10", "VREF2V5")):
        if p.net_of(ref, n) != net:
            raise SystemExit(f"{ref}.{n} is {p.net_of(ref, n)!r}, expected {net}")
    top8 = p.box_at("U8", *p.pos["U8"])[3]
    p.place_hand("C26", v6[0], top8 + 0.14 + 2.04, rot_for(p, "C26", v6[0], top8 + 2.18, "VREF2V5", "S", (90, 270)))
    pre.add("VREF2V5", W_SENS, [v6, p.pin("C26", "1")])
    right8 = p.box_at("U8", *p.pos["U8"])[2]
    x27 = right8 + 0.26 + 0.84
    p.place_hand("C27", x27, n5[1] + 0.7, rot_for(p, "C27", x27, n5[1] + 0.7, "REF_NR", "S", (90, 270)))
    pre.add("REF_NR", W_SENS, [n5, p.pin("C27", "1")])
    pre.done.add("REF_NR")
    left9 = p.box_at("U9", *p.pos["U9"])[0]
    x30 = left9 - 0.06 - 1.52
    p.place_hand("C30", x30, d10[1], rot_for(p, "C30", x30, d10[1], "VREF2V5", "E", (0, 180)))
    pre.add("VREF2V5", W_SENS, [d10, p.pin("C30", "1")])


def ref_inverter(p: Placer, pre: Pre):
    """-2.5 V reference inverter (U15 section D): the input resistor R33 (from VREF2V5) and the
    feedback resistor R34 stand right beside the inverting input, VRI_N pads to the north, so the
    summing node is a few mm of hand-routed copper instead of a trace across the reference area.
    VREF2V5 itself has 10 uF at the REF5025 and is left to the router."""
    for ref, n, net in (("U15", "13", "VRI_N"), ("U15", "14", "VREFN2V5"),
                        ("R33", "2", "VRI_N"), ("R34", "1", "VRI_N")):
        if p.net_of(ref, n) != net:
            raise SystemExit(f"{ref}.{n} is {p.net_of(ref, n)!r}, expected {net}")
    n13, n14 = p.pin("U15", "13"), p.pin("U15", "14")
    left, _, _, top = p.box_at("U15", *p.pos["U15"])        # top = end of the north pin row
    hw = p.box_at("R34", 0, 0, 90)[2]                         # half width of a standing 0805
    y = top - 1.44                                            # VRI_N pad 0.44 mm below the pin ends
    x34 = left - GAP_HAND - hw
    x33 = x34 - 2 * hw - GAP_HAND
    p.place_hand("R34", x34, y, rot_for(p, "R34", x34, y, "VRI_N", "N", (90, 270)))
    p.place_hand("R33", x33, y, rot_for(p, "R33", x33, y, "VRI_N", "N", (90, 270)))
    a34, a33 = p.pin("R34", "1"), p.pin("R33", "2")
    yr = top + 0.31                                           # over the pin row: 0.185 mm to pin 14
    pre.add("VRI_N", W_SENS, [n13, (n13[0], yr), (a34[0], yr), a34])
    pre.add("VRI_N", W_SENS, [a34, a33])
    pre.done.add("VRI_N")
    b34 = p.pin("R34", "2")
    yb = n14[1] - 0.52
    pre.add("VREFN2V5", W_SENS, [n14, (n14[0], yb), (b34[0] + (yb - b34[1]), yb), b34])


def check_preroutes(p: Placer, pre: Pre) -> list[str]:
    """Hand-routed copper vs every pad and vs each other: clearance >= MIN_CLR to anything of
    another net (pads without a net count as their own net) on the same layer (SMD pads are on TOP,
    through-hole pads and vias on every layer), and each net in pre.complete / pre.done must
    connect all of its pads into one piece.  Returns the problems found."""
    bad = []
    pads = []
    for ref in p.pos:
        tht = p.geo[ref].tht if ref in p.geo else set()
        for n, net, r in p.pad_rects(ref):
            pads.append((net or f"NC:{ref}.{n}", f"{ref}.{n}", r, n in tht))
    segs = list(pre.segments())
    rv = VIA_D / 2
    for net, w, a, b, layer in segs:
        box = (min(a[0], b[0]) - 2, min(a[1], b[1]) - 2, max(a[0], b[0]) + 2, max(a[1], b[1]) + 2)
        for pnet, name, r, tht in pads:
            if pnet == net or not overlap(box, r) or (layer != L_TOP and not tht):
                continue
            d = seg_rect(a, b, r) - w / 2
            if d < MIN_CLR - 1e-6:
                bad.append(f"{net} track {a}-{b} (layer {layer}) is {d:.3f} mm from {name} ({pnet})")
    for vnet, x, y in pre.vias:
        for pnet, name, r, tht in pads:
            if pnet == vnet or not overlap((x - 2, y - 2, x + 2, y + 2), r):
                continue
            d = seg_rect((x, y), (x, y), r) - rv
            if d < MIN_CLR - 1e-6:
                bad.append(f"{vnet} via ({x}, {y}) is {d:.3f} mm from {name} ({pnet})")
        for net, w, a, b, layer in segs:
            if net != vnet:
                d = pt_seg(x, y, *a, *b) - rv - w / 2
                if d < MIN_CLR - 1e-6:
                    bad.append(f"{vnet} via ({x}, {y}) is {d:.3f} mm from {net} {a}-{b}")
    for i, (n1, x1, y1) in enumerate(pre.vias):
        for n2, x2, y2 in pre.vias[i + 1:]:
            if math.hypot(x1 - x2, y1 - y2) - 2 * rv < (MIN_CLR if n1 != n2 else 0.2) - 1e-6:
                bad.append(f"vias {n1} ({x1}, {y1}) and {n2} ({x2}, {y2}) too close")
    for i, (n1, w1, a1, b1, l1) in enumerate(segs):
        for n2, w2, a2, b2, l2 in segs[i + 1:]:
            if n1 == n2 or l1 != l2:
                continue
            d = seg_seg(a1, b1, a2, b2) - w1 / 2 - w2 / 2
            if d < MIN_CLR - 1e-6:
                bad.append(f"{n1} {a1}-{b1} is {d:.3f} mm from {n2} {a2}-{b2} (layer {l1})")
    # completeness: union-find over the pads, segments and vias of each hand-routed net
    for net in sorted(pre.complete | pre.done):
        items = [("pad", name, (r, tht)) for pnet, name, r, tht in pads if pnet == net]
        items += [("seg", (a, b, w), l) for n, w, a, b, l in segs if n == net]
        items += [("via", (x, y), None) for n, x, y in pre.vias if n == net]
        parent = list(range(len(items)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        def touch(x, y):
            kinds = {x[0], y[0]}
            if kinds == {"pad"}:
                return False
            if kinds == {"seg"}:
                (a, b, w), (c, d, v) = x[1], y[1]
                return x[2] == y[2] and seg_seg(a, b, c, d) <= (w + v) / 2
            if kinds == {"via"}:
                return math.hypot(x[1][0] - y[1][0], x[1][1] - y[1][1]) <= 2 * rv
            if kinds == {"seg", "pad"}:
                s_, q = (x, y) if x[0] == "seg" else (y, x)
                (a, b, w), (r, tht) = s_[1], q[2]
                return (s_[2] == L_TOP or tht) and seg_rect(a, b, r) <= w / 2
            if kinds == {"seg", "via"}:
                s_, v = (x, y) if x[0] == "seg" else (y, x)
                a, b, w = s_[1]
                return pt_seg(*v[1], *a, *b) <= w / 2 + rv
            v, q = (x, y) if x[0] == "via" else (y, x)            # via and pad
            return seg_rect(v[1], v[1], q[2][0]) <= rv

        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if touch(items[i], items[j]):
                    parent[find(i)] = find(j)
        groups = {}
        for i, it in enumerate(items):
            groups.setdefault(find(i), []).append(it[1] if it[0] == "pad" else it[0])
        if len(groups) != 1:
            bad.append(f"{net}: hand routing is in {len(groups)} pieces: "
                       + " | ".join(",".join(str(x) for x in g if x not in ("seg", "via")) or "track"
                                    for g in groups.values()))
    return bad


# ------------------------------------------------------------------ silkscreen
def text_wh(text: str, s: float, r: int) -> tuple[float, float]:
    w, h = CHAR_W * s * len(text) + 0.15 * s, TEXT_H * s
    return (h, w) if r % 180 == 90 else (w, h)


def rect_dist(a, b) -> float:
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


class Grid:
    def __init__(self, cell=2.0):
        self.cell, self.items, self.idx = cell, [], {}

    def keys(self, r):
        c = self.cell
        for i in range(int(r[0] // c), int(r[2] // c) + 1):
            for j in range(int(r[1] // c), int(r[3] // c) + 1):
                yield i, j

    def add(self, r, tag):
        k = len(self.items)
        self.items.append((r, tag))
        for key in self.keys(r):
            self.idx.setdefault(key, []).append(k)

    def near(self, r):
        seen = set()
        for key in self.keys(r):
            for k in self.idx.get(key, ()):
                if k not in seen:
                    seen.add(k)
                    yield self.items[k]


# Fixed labels: J2 terminal names beside its pads (pin 1 at the bottom), the stop button.
J2_NAMES = ("CE", "CE_S", "RE", "WE_S", "WE", "GUARD", "GND")
LABEL_J2 = 0.8                # text height of the J2 names (the gap to the relays is 2.8 mm)


def board_labels(p: Placer) -> list[tuple]:
    """(text, x, y, size, search) for the fixed labels; search = list of (dx, dy) to try."""
    out = [("ECStat rev0.2", 40.0, 93.5, 1.6, None), ("USB side", 6.0, 42.0, 1.0, None),
           ("ISOLATION", XB + 5.0, 41.2, 0.9, None)]
    left = p.box_at("J2", *p.pos["J2"])[0]
    for n, name in enumerate(J2_NAMES, 1):
        net = p.net_of("J2", str(n))
        if not net.startswith(name.replace("_S", "S") if name in ("CE_S", "WE_S") else name):
            raise SystemExit(f"J2.{n} is {net}, labelled {name}")
        w, _ = text_wh(name, LABEL_J2, 0)
        y = p.pin("J2", str(n))[1]
        out.append((name, left - 0.12 - w / 2, y, LABEL_J2, [(-0.1 * i, 0) for i in range(8)]))
    sw = p.box_at("SW1", *p.pos["SW1"])
    w, h = text_wh("E-STOP", 1.0, 0)
    out.append(("E-STOP", (sw[0] + sw[2]) / 2, sw[1] - 0.15 - h / 2, 1.0,
                [(dx, -dy) for dy in (0, 0.3, 0.6) for dx in (0, -1, 1, -2, 2)]))
    return out


def place_silk(p: Placer, tps: list[dict], vias=()):
    """Designators and labels on TOP silk where they cover no pad, no via, no part body and no other
    text.  vias: (net, x, y) or (net, x, y, diameter), mm; before routing the hand-placed ones, after
    routing every via on the board (--silk).

    Each text tries positions on the four sides of its part (gap 0.1-1.2 mm, sliding along the
    side, horizontal or vertical, 1.0 mm then 0.8 mm high) and takes the cheapest free one, most
    constrained parts first.  A position closer to another part's body than to its own is not
    used (the label would name the wrong part).  A text without a free position tries a wider
    search; if that fails too, it takes the place that covers the fewest vias (vias are tented: the
    ink over the hole is lost, the rest of the text stays readable) and is marked "overVias".  Texts
    with no place at all are hidden (they stay on the assembly drawing)."""
    pads, bodies, vgrid = Grid(), Grid(), Grid()
    for ref in p.pos:
        for n, net, r in p.pad_rects(ref):
            pads.add((r[0] - SILK_PAD_GAP, r[1] - SILK_PAD_GAP, r[2] + SILK_PAD_GAP, r[3] + SILK_PAD_GAP), ref)
        if not ref.startswith("TP"):
            bodies.add(p.box_at(ref, *p.pos[ref]), ref)
    for hx, hy in HOLES:
        k = HOLE_D / 2 + 0.4
        pads.add((hx - k, hy - k, hx + k, hy + k), "HOLE")
    for v in vias:
        vx, vy = v[1], v[2]
        k = (v[3] if len(v) > 3 else VIA_D) / 2 + SILK_PAD_GAP
        vgrid.add((vx - k, vy - k, vx + k, vy + k), "VIA")
    texts = Grid()

    def free(r, own, via_ok=False):
        if r[0] < SILK_EDGE or r[1] < SILK_EDGE or r[2] > W - SILK_EDGE or r[3] > H - SILK_EDGE:
            return False
        if any(overlap(r, q) for q, _ in pads.near(r)):
            return False
        if not via_ok and any(overlap(r, q) for q, _ in vgrid.near(r)):
            return False
        if any(overlap(r, q) for q, _ in bodies.near(r)):
            return False
        if any(overlap(r, q, 0.15) for q, _ in texts.near(r)):
            return False
        if own is not None:
            d_own = rect_dist(r, own[0])
            probe = (r[0] - 1.5, r[1] - 1.5, r[2] + 1.5, r[3] + 1.5)
            for q, tag in bodies.near(probe):
                if tag != own[1] and rect_dist(r, q) + 0.2 < d_own:
                    return False
        return True

    def candidates(box, text, sizes, far=False):
        """far: the wider search for a text that found no place in the normal one."""
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        gaps = (0.1, 0.35, 0.7, 1.2, 1.8) + ((0.5, 1.0, 1.5, 2.2, 2.6) if far else ())
        slides = (0.0, -0.4, 0.4, -0.8, 0.8, -1.5, 1.5, -2.5, 2.5, -3.5, 3.5) + (
            (-0.2, 0.2, -0.6, 0.6, -1.1, 1.1, -2.0, 2.0, -3.0, 3.0, -4.5, 4.5) if far else ())
        out = []
        for si, s in enumerate(sizes):
            for rr in (0, 90):
                w, h = text_wh(text, s, rr)
                for gap in gaps:
                    for side, pen in (("top", 0.0), ("right", 0.15), ("bottom", 0.25), ("left", 0.35)):
                        for sl in slides:
                            if side == "top":
                                x, y = cx + sl, box[3] + gap + h / 2
                            elif side == "bottom":
                                x, y = cx + sl, box[1] - gap - h / 2
                            elif side == "right":
                                x, y = box[2] + gap + w / 2, cy + sl
                            else:
                                x, y = box[0] - gap - w / 2, cy + sl
                            cost = gap + 0.5 * abs(sl) + pen + 1.0 * si + (0.3 if rr else 0.0)
                            out.append((cost, round(x, 3), round(y, 3), s, rr, (x - w / 2, y - h / 2, x + w / 2, y + h / 2)))
        out.sort(key=lambda c: c[0])
        return out

    items = []   # (kind, key, text, anchor box, sizes)
    for t in tps:
        b = p.box_at(t["name"], t["x"], t["y"], 0)
        items.append(("label", t["name"], t["net"], b, (0.8,)))
    for ref in p.pos:
        if not ref.startswith("TP"):
            items.append(("des", ref, ref, p.box_at(ref, *p.pos[ref]), SILK_SIZES))
    cands = {it[1]: candidates(it[3], it[2], it[4]) for it in items}
    nfree = {it[1]: sum(1 for c in cands[it[1]][:600] if free(c[5], (it[3], it[1]))) for it in items}
    # board labels first (fixed wish positions), then the most constrained texts
    placed, hidden = [], []
    for text, x, y, s, search in board_labels(p):
        w, h = text_wh(text, s, 0)
        best = None
        for dx, dy in search or [(dx, dy) for dx in (0, -2, 2, -4, 4, -8, 8) for dy in (0, -1.5, 1.5, -3, 3)]:
            r = (x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2)
            if free(r, None):
                best = (x + dx, y + dy, r)
                break
        if best:
            texts.add(best[2], text)
            placed.append({"kind": "label", "key": text, "text": text, "x": best[0], "y": best[1], "rot": 0,
                           "size": s, "rect": best[2]})
        else:
            hidden.append(text)
    for kind, key, text, box, sizes in sorted(items, key=lambda it: (nfree[it[1]], it[1])):
        got = next((c for c in cands[key] if free(c[5], (box, key))), None)
        far = None if got else candidates(box, text, sizes, far=True)
        got = got or next((c for c in far if free(c[5], (box, key))), None)
        n_via = 0
        if not got:
            ok = [(sum(1 for q, _ in vgrid.near(c[5]) if overlap(c[5], q)), c[0], i)
                  for i, c in enumerate(far) if free(c[5], (box, key), via_ok=True)]
            if ok:
                n_via, _, i = min(ok)
                got = far[i]
        if not got:
            hidden.append(key)
            continue
        _, x, y, s, rr, r = got
        texts.add(r, key)
        placed.append({"kind": kind, "key": key, "text": text, "x": x, "y": y, "rot": rr, "size": s, "rect": r,
                       **({"overVias": n_via} if n_via else {})})
    return placed, hidden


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


# pads that cannot avoid the band: the B0505S has 2.54 mm between its input and output pins
BAND_PADS = {("PS2", "2"): "B0505S input pin", ("PS2", "3"): "B0505S output pin"}


# The keep-out sent to EasyEDA is wider than the band by BAND_ROUTE on each side: the autorouter
# keeps a via's centre out of the region but rounds its ring, and once put two 0.61 mm vias
# 0.005 mm into the band.  check_pcb checks the true band.
BAND_ROUTE = 0.05


def regions(m=0.0):
    """GND_USB pour, GND pour and the isolation band; m widens the band (and shrinks the pours)."""
    e = 0.3  # pour inset from the board edge
    b = BAND + m
    usb = [(e, e), (XB - b, e), (XB - b, YB - b), (e, YB - b)]
    iso = [(XB + b, e), (W - e, e), (W - e, H - e), (e, H - e), (e, YB + b), (XB + b, YB + b)]
    band = [(XB - b, -0.5), (XB + b, -0.5), (XB + b, YB + b), (-0.5, YB + b),
            (-0.5, YB - b), (XB - b, YB - b)]
    return usb, iso, band


# J1 (USB-C, TYPE-C-31-M-12) guard.  The fast autorouter does not treat the footprint's four merged
# power pads (A1B12 / A4B9 / B4A9 / B1A12: polygon pads with near-duplicate vertices) as obstacles
# for other nets -- CC1 was routed straight through them -- and gives the two NPTH locating holes
# zero clearance.  So: a short locked stub leads each power pad inward (away from the receptacle),
# a TOP keep-out comb fills the gaps around those pads, and a keep-out disc surrounds each NPTH hole
# on every layer.  The router then connects the power nets at the stub tips.
# The library gives those SMD pads a hole size (none is drilled): the router took them for
# through-hole pads and dropped its vias into them (via in pad, solder wicks down the via).  So each
# stub ends in a locked via of its own, staggered VBUS / GND so neighbours clear, and a no-wires
# keep-out on Inner2 and BOTTOM over the pads keeps the router's vias out of them.
J1_PWR_PADS = ("A1B12", "A4B9", "B4A9", "B1A12")
J1_PAD_HW, J1_PAD_HH = 0.30, 0.65            # half size of those pads (0.6 x 1.3 mm)
J1_NPTH = ((-2.9, 1.2056), (2.9, 1.2056))    # NPTH centres, footprint-local mm (rot 0)
J1_NPTH_KEEP = 0.45                          # 0.30 mm hole radius + 0.15 mm
STUB_W = 16 / MM                             # 16 mil, the power / ground class width
NOTCH = 0.01                                 # pad-to-keep-out gap
J1_VIA_DY = {"VBUS_USB": 0.8, "GND_USB": 1.25}   # via centre beyond the pad's inner end, per net
J1_PAD_KEEP = 0.35                           # Inner2 / BOTTOM keep-out margin around the power pads


def usb_guard(p, pre: Pre) -> list:
    """Stubs and vias go into pre (locked, checked by check_preroutes); returns the keep-outs."""
    x0, y0, r = p.pos["J1"]
    if r != 0:
        raise SystemExit("usb_guard assumes J1 at rotation 0 (see FIXED)")
    pads = {n: (px, py, net) for n, px, py, net in p.pads_at("J1", x0, y0, r)}
    keep = []
    for n in J1_PWR_PADS:
        px, py, net = pads[n]
        if net not in J1_VIA_DY:
            raise SystemExit(f"J1.{n} is on {net}, expected one of {sorted(J1_VIA_DY)}")
        tip = py + J1_PAD_HH + J1_VIA_DY[net]
        pre.add(net, STUB_W, [(px, py), (px, tip)])
        pre.via(net, px, tip)
        box = [(px - J1_PAD_HW - J1_PAD_KEEP, py - J1_PAD_HH - J1_PAD_KEEP),
               (px + J1_PAD_HW + J1_PAD_KEEP, py - J1_PAD_HH - J1_PAD_KEEP),
               (px + J1_PAD_HW + J1_PAD_KEEP, py + J1_PAD_HH + J1_PAD_KEEP),
               (px - J1_PAD_HW - J1_PAD_KEEP, py + J1_PAD_HH + J1_PAD_KEEP)]
        for layer in (L_IN2, 2):          # Inner2, BOTTOM
            keep.append({"layer": layer, "rules": [5], "name": f"J1_PAD_{n}_{layer}", "poly": svg_poly(box)})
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
    return keep


def route_config(sens: list[str]) -> dict:
    """Fast-engine autorouter settings (mil).  Inner1 is the split ground plane, reached by vias.
    The hand-routed cell lines and input nodes are complete, so the router leaves them alone; their
    class only allows TOP in case a pad of theirs was left unconnected (no vias on those nets)."""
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
            {"name": "SENS", "nets": sorted(sens), "width": round(W_SENS * MM, 1), "layers": [1], "priority": 9},
            {"name": "GND", "nets": sorted(GROUNDS), "width": 16, "neck": 8},
            {"name": "PWR", "nets": rails, "width": 16, "neck": 8, "priority": 5},
            {"name": "SIG", "nets": ["*"], "width": 8},
        ],
        "power": {"decouple": True},
    }


def write_svg(p: Placer, tps, pre: Pre, silk: list[dict], path: Path):
    s = 8  # px per mm
    colors = {"USB_ISO": "#f4a", "POWER": "#e83", "REF_DAC": "#bb2", "CONTROL": "#4a4", "ELECTROMETER": "#2aa",
              "TIA": "#28c", "ADC": "#64c", "PROTECT": "#c44", "FAULT": "#c44", "RELAY_CELL": "#888", "MCU": "#a6a"}
    legend = {"USB_ISO": "01 USB・絶縁", "POWER": "02 電源", "REF_DAC": "03 基準電圧・DAC",
              "CONTROL": "04 制御アンプ", "ELECTROMETER": "05 電位計", "TIA": "06 電流計 (TIA)",
              "ADC": "07 ADC", "PROTECT": "08 保護回路", "FAULT": "09 フォルトラッチ",
              "RELAY_CELL": "10 リレー・セル端子", "MCU": "11 マイコン"}
    lw = 230  # legend column (px)
    Y = lambda y: (H - y) * s  # noqa: E731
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
    rows = [
        f'<rect x="{lx}" y="{y - 12}" width="18" height="14" fill="#9ab0a8" stroke="#666"/>'
        f'<text x="{lx + 26}" y="{y}" font-size="13" fill="#222">絶縁バリア（銅箔なし）</text>',
        f'<line x1="{lx}" y1="{y + 19}" x2="{lx + 18}" y2="{y + 19}" stroke="#ffb000" stroke-width="3"/>'
        f'<text x="{lx + 26}" y="{y + 24}" font-size="13" fill="#222">手配線（セル線・入力）</text>',
        f'<line x1="{lx}" y1="{y + 43}" x2="{lx + 18}" y2="{y + 43}" stroke="#4df" stroke-width="2"/>'
        f'<text x="{lx + 26}" y="{y + 48}" font-size="13" fill="#222">ガードリング</text>',
        f'<circle cx="{lx + 9}" cy="{y + 67}" r="7" fill="#fc3"/>'
        f'<text x="{lx + 26}" y="{y + 72}" font-size="13" fill="#222">テストパッド（測定用）</text>',
        f'<circle cx="{lx + 9}" cy="{y + 91}" r="7" fill="#000" stroke="#ccc"/>'
        f'<text x="{lx + 26}" y="{y + 96}" font-size="13" fill="#222">取付穴 (M3)</text>',
        f'<rect x="{lx}" y="{y + 108}" width="18" height="10" fill="none" stroke="#fff" stroke-width="1"/>'
        f'<text x="{lx + 26}" y="{y + 120}" font-size="13" fill="#222">シルク文字の位置</text>',
    ]
    out += rows
    out.append(f'<text x="{lx}" y="{y + 152}" font-size="12" fill="#444">基板 100 × 100 mm, 4層</text>')
    out.append(f'<text x="{lx}" y="{y + 170}" font-size="12" fill="#444">部品はすべて表面 (TOP)</text>')
    out.append(f'<text x="{lx}" y="{y + 188}" font-size="12" fill="#444">点線の枠 = 各ブロックの配置範囲</text>')
    out.append(f'<rect x="0" y="0" width="{W * s}" height="{H * s}" fill="#0b3d2e" stroke="#fd0"/>')
    _, _, band = regions()
    out.append('<polygon points="' + " ".join(f"{x * s},{Y(y)}" for x, y in band) + '" fill="#fff" opacity="0.35"/>')
    for name, (zx0, zy0, zx1, zy1) in ZONES.items():
        out.append(f'<rect x="{zx0 * s}" y="{Y(zy1)}" width="{(zx1 - zx0) * s}" height="{(zy1 - zy0) * s}" '
                   f'fill="none" stroke="{colors[name]}" stroke-dasharray="4 3" opacity="0.6"/>')
    for hx, hy in HOLES:
        out.append(f'<circle cx="{hx * s}" cy="{Y(hy)}" r="{HOLE_D / 2 * s}" fill="#000" stroke="#ccc"/>')
    for ref, (x, y, r) in p.pos.items():
        if ref.startswith("TP"):
            continue
        b = p.box_at(ref, x, y, r)
        col = colors.get(p.comps[ref].sheet, "#fff")
        out.append(f'<rect x="{b[0] * s}" y="{Y(b[3])}" width="{(b[2] - b[0]) * s}" height="{(b[3] - b[1]) * s}" '
                   f'fill="{col}" fill-opacity="{0.55 if p.multipin(ref) else 0.35}" stroke="{col}"/>')
        for n, net, q in p.pad_rects(ref):
            out.append(f'<rect x="{q[0] * s}" y="{Y(q[3])}" width="{(q[2] - q[0]) * s}" height="{(q[3] - q[1]) * s}" '
                       f'fill="{"#999" if net in GROUNDS else "#fe6"}" fill-opacity="0.85"/>')
    for poly in pre.nopour:
        out.append('<polygon points="' + " ".join(f"{x * s},{Y(y)}" for x, y in poly)
                   + '" fill="#4df" fill-opacity="0.12" stroke="none"/>')
    for poly in pre.nowires:
        out.append('<polygon points="' + " ".join(f"{x * s},{Y(y)}" for x, y in poly)
                   + '" fill="#f44" fill-opacity="0.15" stroke="#f44" stroke-width="0.5"/>')
    guard_pts = {tuple(g) for _, g in pre.guards}
    for ln in pre.lines:
        col = "#4df" if tuple(ln["pts"]) in guard_pts else ("#ffb000" if ln["layer"] == L_TOP else "#d0f")
        dash = "" if ln["layer"] == L_TOP else ' stroke-dasharray="4 3"'
        out.append('<polyline points="' + " ".join(f"{x * s},{Y(y)}" for x, y in ln["pts"])
                   + f'" fill="none" stroke="{col}" stroke-width="{max(ln["w"] * s, 1.2)}" stroke-linecap="round"{dash}/>')
    for _, x, y in pre.vias:
        out.append(f'<circle cx="{x * s}" cy="{Y(y)}" r="{VIA_D / 2 * s}" fill="#d0f" stroke="#000" stroke-width="0.5"/>')
    for t in tps:
        out.append(f'<circle cx="{t["x"] * s}" cy="{Y(t["y"])}" r="{TP_D / 2 * s}" fill="#fc3"/>')
    for t in silk:
        r = t["rect"]
        out.append(f'<rect x="{r[0] * s}" y="{Y(r[3])}" width="{(r[2] - r[0]) * s}" height="{(r[3] - r[1]) * s}" '
                   f'fill="none" stroke="#fff" stroke-width="0.6" opacity="0.8"/>')
        fs = t["size"] * s * 0.9
        cx, cy = t["x"] * s, Y(t["y"])
        tr = f' transform="rotate(-90 {cx} {cy})"' if t["rot"] else ""
        out.append(f'<text x="{cx}" y="{cy + fs * 0.35}" fill="#fff" font-size="{fs:.1f}" text-anchor="middle"{tr}>{t["text"]}</text>')
    out.append("</svg>")
    path.write_text("\n".join(out))


def layout():
    """Placement, hand-routed copper and test pads (deterministic: --silk computes it again)."""
    D.apply_passives()
    geo = load_geometry()
    missing = [c.ref for c in D.COMPS if c.ref not in geo]
    if missing:
        raise SystemExit(f"components missing on the PCB: {missing}")
    p = Placer(geo)
    pre = Pre()
    p.place_fixed()
    frontend(p, pre)
    relay_drive(p, pre)
    adc_area(p, pre)
    reference_caps(p, pre)
    ref_inverter(p, pre)
    keep = usb_guard(p, pre)
    block_preroutes(p, pre)
    for ref in p.hand:          # keep room for the designators of the hand-placed parts too
        lab = p.label_room(ref, p.box_at(ref, *p.pos[ref]))
        if lab:
            p.add_obstacle(f"LBL_{ref}", lab)
    p.place_rest()
    tps = p.place_test_pads()
    bad = check_preroutes(p, pre)
    if bad:
        for b in bad:
            print("PREROUTE:", b)
        raise SystemExit(f"{len(bad)} problems in the hand-routed copper")
    return p, pre, tps, keep


def mil(v: float) -> float:
    return round(v * MM, 3)


def silk_fields(p: Placer, silk: list[dict], hidden: list[str]) -> dict:
    """The silkscreen part of pcb_plan.json (mil), as 06_build_pcb.js / 13_silk_pcb.js apply it."""
    lost = [t for t in hidden if t in J2_NAMES or t == "E-STOP"]
    if lost:
        raise SystemExit(f"no room for the labels {lost}")
    return {
        "designators": [{"ref": t["key"], "x": mil(t["x"]), "y": mil(t["y"]), "rot": t["rot"], "size": mil(t["size"]),
                         "line": mil(SILK_LINE.get(t["size"], 0.15))} for t in silk if t["kind"] == "des"],
        "hiddenDesignators": sorted(h for h in hidden if h in p.comps),
        "texts": [{"text": t["text"], "x": mil(t["x"]), "y": mil(t["y"]), "rot": t["rot"], "size": mil(t["size"]),
                   "line": mil(SILK_LINE.get(t["size"], 0.15))} for t in silk if t["kind"] == "label"],
    }


def silk_rects(silk: list[dict]) -> list[dict]:
    """The planned text boxes (mm) for check_pcb.py silk."""
    return [{"key": t["key"], "text": t["text"], "kind": t["kind"], "rect": [round(v, 4) for v in t["rect"]],
             **({"overVias": t["overVias"]} if t.get("overVias") else {})} for t in silk]


def silk_after_route(path: Path) -> int:
    """Silkscreen again once the board is routed: every designator / label clear of every via the
    router added (before routing only the hand-placed vias are known).  path: {"vias": [{x, y, d}]}
    in mil, from 13_silk_pcb.js.  The placement is computed again and must be the one the board was
    built from (build/pcb_plan.json); only the silkscreen fields of pcb_plan.json / pcb_pads.json and
    the preview are rewritten."""
    p, pre, tps, _ = layout()
    plan = json.loads((BUILD / "pcb_plan.json").read_text())
    built = {q["ref"]: (q["x"], q["y"], q["rot"]) for q in plan["placements"]}
    now = {ref: (mil(x), mil(y), r) for ref, (x, y, r) in p.pos.items() if not ref.startswith("TP")}
    if now != built:
        diff = sorted(k for k in set(now) | set(built) if now.get(k) != built.get(k))
        raise SystemExit(f"placement differs from build/pcb_plan.json (rebuild the board first): {diff[:10]}")
    board = json.loads(path.read_text())["vias"]
    vias = list(pre.vias) + [("", v["x"] / MM, v["y"] / MM, v["d"] / MM) for v in board]
    silk, hidden = place_silk(p, tps, vias)
    before = {d["ref"]: (d["x"], d["y"], d["rot"], d["size"]) for d in plan["designators"]}
    plan.update(silk_fields(p, silk, hidden))
    plan["silkVias"] = len(board)
    (BUILD / "pcb_plan.json").write_text(json.dumps(plan, indent=1))
    pads = json.loads((BUILD / "pcb_pads.json").read_text())
    pads["silkPlan"] = silk_rects(silk)
    pads["boardVias"] = [[round(v["x"] / MM, 4), round(v["y"] / MM, 4), round(v["d"] / MM, 4)] for v in board]
    (BUILD / "pcb_pads.json").write_text(json.dumps(pads, indent=0))
    write_svg(p, tps, pre, silk, BUILD / "pcb_place.svg")
    moved = sum(1 for d in plan["designators"] if before.get(d["ref"]) != (d["x"], d["y"], d["rot"], d["size"]))
    over = [f"{t['key']} ({t['overVias']})" for t in silk if t.get("overVias")]
    print(f"silkscreen after routing, {len(board)} vias on the board: {len(plan['designators'])} designators "
          f"({moved} moved), {len(plan['hiddenDesignators'])} hidden {plan['hiddenDesignators'][:12]}, "
          f"{len(over)} on vias for lack of room {over}, "
          f"{len(plan['texts'])} labels; wrote build/pcb_plan.json, build/pcb_pads.json, build/pcb_place.svg")
    return 0


def main() -> int:
    if sys.argv[1:2] == ["--silk"]:
        if len(sys.argv) != 3:
            raise SystemExit("--silk needs the via file (13_silk_pcb.js)")
        return silk_after_route(Path(sys.argv[2]))
    if sys.argv[1:]:
        raise SystemExit(f"unknown arguments {sys.argv[1:]}")
    p, pre, tps, keep = layout()
    silk, hidden = place_silk(p, tps, pre.vias)
    usb, iso, band = regions(BAND_ROUTE)
    band_true = regions()[2]
    plan = {
        "units": "mil",
        "board": {"w": mil(W), "h": mil(H)},
        "outline": svg_poly([(0, 0), (W, 0), (W, H), (0, H)]),
        "placements": [
            {"ref": ref, "x": mil(x), "y": mil(y), "rot": r,
             "pads": [{"n": n, "x": round(px * MM, 2), "y": round(py * MM, 2)} for n, px, py, _ in p.pads_at(ref, x, y, r)]}
            for ref, (x, y, r) in p.pos.items() if not ref.startswith("TP")],
        "band": {"poly": svg_poly(band), "name": "ISOLATION_BAND"},
        "pours": [
            {"net": "GND_USB", "poly": svg_poly(usb), "name": "GND_USB"},
            {"net": "GND", "poly": svg_poly(iso), "name": "GND_ISO"},
        ],
        "testPads": [{"name": t["name"], "net": t["net"], "x": mil(t["x"]), "y": mil(t["y"]), "d": mil(TP_D)} for t in tps],
        "holes": [{"x": mil(x), "y": mil(y), "d": mil(HOLE_D)} for x, y in HOLES],
        **silk_fields(p, silk, hidden),
        "silkModel": {"charW": CHAR_W, "textH": TEXT_H, "padGap": SILK_PAD_GAP},
        "model3D": MODEL3D,
    }
    lines = [{"net": ln["net"], "w": mil(ln["w"]), "layer": ln["layer"], "pts": [[mil(x), mil(y)] for x, y in ln["pts"]]}
             for ln in pre.lines]
    vias = [{"net": n, "x": mil(x), "y": mil(y), "d": mil(VIA_D), "h": mil(VIA_H)} for n, x, y in pre.vias]
    plan["preroutes"] = {"lines": lines, "vias": vias}   # locked, kept by the router
    # every SMD pad: 09_finish_pcb.js deletes a router via centred in one (the router takes a library
    # SMD pad that carries a hole size, like J1's power pads, for a through-hole pad and drops its
    # plane via in the middle of it; solder would wick down the via)
    plan["smdPads"] = [[mil(v) for v in r] for ref in p.pos if not ref.startswith("TP")
                       for n, _, r in p.pad_rects(ref) if n not in p.geo[ref].tht]
    # no pour on TOP inside the guard rings (a ground island there would undo the guard)
    keep += [{"layer": 1, "rules": [7], "name": f"GUARD_NOPOUR_{i + 1}", "poly": svg_poly(poly)}
             for i, poly in enumerate(pre.nopour)]
    keep += [{"layer": 1, "rules": [5, 7], "name": f"GUARD_MOAT_{i + 1}", "poly": svg_poly(poly)}
             for i, poly in enumerate(pre.nowires)]
    plan["keepouts"] = keep
    # solder mask opened over the guard rings (same width as the ring): the guard then also takes
    # the leakage across the board surface, which would otherwise flow over the mask to the input
    plan["maskOpenings"] = [{"layer": 5, "w": mil(W_GUARD), "pts": [[mil(x), mil(y)] for x, y in g]}
                            for _, g in pre.guards]
    plan["sensitive"] = sorted(pre.complete)
    plan["route"] = dict(route_config(sorted(pre.complete)), keepExisting=True)
    BUILD.mkdir(exist_ok=True)
    (BUILD / "pcb_plan.json").write_text(json.dumps(plan, indent=1))
    tmpl = (JS / "06_build_pcb.js").read_text() if (JS / "06_build_pcb.js").exists() else ""
    (BUILD / "06_build_pcb.gen.js").write_text(f"const PLAN = {json.dumps(plan)};\n" + tmpl)
    write_svg(p, tps, pre, silk, BUILD / "pcb_place.svg")
    # geometry for check_pcb.py (mm, board coordinates)
    r3 = lambda b: [round(v, 4) for v in b]  # noqa: E731
    (BUILD / "pcb_pads.json").write_text(json.dumps({
        "board": [W, H], "core": list(ANALOG_CORE), "band": band_true, "holes": HOLES, "holeD": HOLE_D,
        "bandPads": [{"ref": r, "n": n, "why": why} for (r, n), why in BAND_PADS.items()],
        "pads": [{"ref": ref, "n": n, "net": net, "rect": r3(r), "tht": n in p.geo[ref].tht}
                 for ref in p.pos for n, net, r in p.pad_rects(ref)],
        "bodies": {ref: r3(p.box_at(ref, *p.pos[ref])) for ref in p.pos if not ref.startswith("TP")},
        "silkPlan": silk_rects(silk),
        "sensitive": sorted(pre.complete),
        "guardRings": [{"net": n, "w": W_GUARD, "pts": [list(q) for q in g]} for n, g in pre.guards],
        "guardedLines": dict(sorted(pre.guarded.items())),
        "plannedVias": [{"net": n, "x": x, "y": y, "d": VIA_D, "h": VIA_H} for n, x, y in pre.vias],
        "relayDrive": ["K1_DRV", "K1_HLD", "K1_G", "K1P_G", "K1P_C"],
        "digital": sorted({n for n in p.comps["U25"].pins.values() if n and n not in RAILS and n not in GROUNDS}),
    }, indent=0))
    for line in p.log:
        print(line)
    nd = len(plan["designators"])
    print(f"placed {len(p.pos) - len(tps)} parts ({len(p.hand)} by hand) + {len(tps)} test pads; "
          f"{len(pre.lines)} hand-routed tracks and {len(pre.vias)} vias, complete on {len(pre.complete)} cell "
          f"nets + {len(pre.done)} others, clearance check OK; {len(pre.guards)} guard tracks with open mask; "
          f"designators {nd} placed, {len(plan['hiddenDesignators'])} hidden {plan['hiddenDesignators'][:12]}; "
          f"wrote build/pcb_plan.json, build/pcb_place.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())

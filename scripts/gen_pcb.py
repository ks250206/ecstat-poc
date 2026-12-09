#!/usr/bin/env python3
"""ECStat rev0.2 PCB plan: floorplan, hand-laid analog front end, automatic placement of the rest
and silkscreen layout (EasyEDA Pro, 4 layers, all parts on TOP).

    python3 scripts/gen_pcb.py            # needs build/pcb_geom.json (05_probe_pcb.js)

Reads  design.py (netlist) and build/pcb_geom.json (footprint geometry probed from the PCB)
Writes build/pcb_plan.json       placements, hand-routed copper, outline, isolation band, pours,
                                 keep-outs, test pads, holes, silkscreen (designators, labels)
       build/pcb_place.svg       placement preview
       build/06_build_pcb.gen.js PLAN + scripts/js/06_build_pcb.js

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
W_TERM = 0.3              # relay -> J2 (carries the CE current)
W_SPINE = 0.3             # WE_SUM spine

# cell side geometry (mm).  Relays: pins 4 / 5 (NO) face J2, COM pins 3 / 6 at x + 1.6, NC pins 2 / 7
# at x - 0.6, coil pins 1 / 8 at x - 3.8; rows at y -/+ 3.25.  12.5 mm pitch leaves 3.9 mm channels.
RELAY_X = 82.5
RELAY_Y = {"K1": 36.0, "K2": 48.5, "K3": 61.0}
TERM_X = 89.3             # vertical leg of the relay -> J2 lines (between the relays and J2's pads)
CH_CES = 41.0             # channel B (K1 / K2): CES_INT here, RE_INT at the RE island's level
SPINE_X = 84.6            # WE_SUM spine; K3 pin 6 (84.1) reaches it with its pad
# feedback pairs above K3, one row each side of the spine: (left, right), pin 1 (WE_SUM) inwards
FB_ROWS = (("R35", "R37"), ("C48", "C50"), ("R36", "R38"), ("C49", "C51"))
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
    "U15": (58.5, 52.0, 0),            # difference / current sense / inverter amplifiers
    # control loop (below the relays)
    "U13": (83.13, 28.0, 180),         # CE switch: pin 1 (CE_INT) right under K1 pin 3
    "U10": (74.5, 21.0, 0),            # control amplifier
    "U11": (65.0, 23.0, 0),            # feedback select
    "U12": (65.0, 12.5, 0),            # compensation select
    # converters (between the analog side and the MCU)
    "U19": (42.0, 56.0, 90),           # ADS131M04: analog pins face right, SPI faces the MCU
    "U32": (50.0, 56.0, 0),            # ADC input buffers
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
TEXT_H = 1.1                  # text box height / text height (checked by 13_check_silk.js)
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
        self.tht = {str(p["n"]) for p in probe["pads"] if p.get("hole")}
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
    """Hand-routed copper on TOP (mm): locked tracks the router keeps, and no-pour areas."""

    def __init__(self):
        self.lines: list[dict] = []
        self.nopour: list[list[tuple[float, float]]] = []
        self.complete: set[str] = set()     # nets routed completely by hand (checked)

    def add(self, net, w, pts):
        out = []
        for x, y in pts:      # EasyEDA refuses zero-length segments: drop repeated points
            q = (round(x, 4), round(y, 4))
            if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-3:
                out.append(q)
        if len(out) < 2:
            raise SystemExit(f"{net}: hand-routed track of zero length at {pts[0]}")
        self.lines.append({"net": net, "w": w, "pts": out})

    def segments(self):
        for ln in self.lines:
            for a, b in zip(ln["pts"], ln["pts"][1:]):
                yield ln["net"], ln["w"], a, b


def guard_island(p: Placer, pre: Pre, ic: str, pin_in: str, out: int, h: float, diode: str, res: str):
    """Input protection of a unity-gain buffer, inside a guard ring driven by the buffer output.

    Local frame: u along the pin row (towards the relays = +x), v away from the package (out = +1
    for the top row, -1 for the bottom row), origin at the +IN pin.  The buffer's -IN and output
    are the next two pins at u = -1.27 / -2.54.  The node (+IN, clamp pin 3, resistor pin 2) runs
    straight out from the pin to v = h; the ring passes between the clamp's pin 3 and its supply
    pins, between the two resistor pads, between +IN and the pin at u = +1.27 (a supply pin on
    the OPA2140) and under the package back to -IN and the output.  All gaps >= 0.2 mm (rule 0.165).
    Returns (net, point) of the resistor's outer pad, where the cell line arrives."""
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
    pre.add(buf, W_GUARD, [B(-1.27, -1.2), B(-1.27, -0.5)])
    pre.nopour.append([B(-1.62, 1.7), B(-1.62, h + 0.8), B(1.76, h + 0.8), B(1.76, 1.7), B(0.635, 1.7),
                       B(0.635, -1.2), B(-1.27, -1.2), B(-1.27, 1.7)])
    pre.complete.add(n_in)
    xs = [q[0] for q in ring]
    ys = [q[1] for q in ring]
    p.add_obstacle(f"GUARD_{n_in}", (min(xs) - 0.3, min(ys) - 0.3, max(xs) + 0.3, max(ys) + 0.3))
    return p.net_of(res, "1"), B(2.51, h)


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
    net, end = guard_island(p, pre, "U14", "3", -1, 2.5, "D1", "R24")
    k = p.pin("K2", "3")
    check("K2", "3", net)
    pre.add(net, W_SENS, [end, (k[0], end[1]), k])
    pre.complete.add(net)
    net, end = guard_island(p, pre, "U14", "5", +1, 2.9, "D2", "R25")
    k = p.pin("K2", "6")
    check("K2", "6", net)
    pre.add(net, W_SENS, [end, (k[0], end[1]), k])
    pre.complete.add(net)

    # CE_S buffer U27: from channel B down to the island under it; the 10 M fallback to CE_INT
    # sits right below the protection resistor
    net, end = guard_island(p, pre, "U27", "5", +1, 2.9, "D5", "R71")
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

    # keep the auto-placed parts off the hand-routed copper
    for i, (net, w, a, b) in enumerate(pre.segments()):
        m = w / 2 + 0.3
        p.add_obstacle(f"PRE{i}", (min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m))


def check_preroutes(p: Placer, pre: Pre) -> list[str]:
    """Hand-routed copper vs every pad and vs each other: clearance >= MIN_CLR to anything of
    another net (pads without a net count as their own net), and each net in pre.complete must
    connect all of its pads into one piece.  Returns the problems found."""
    bad = []
    pads = []
    for ref in p.pos:
        for n, net, r in p.pad_rects(ref):
            pads.append((net or f"NC:{ref}.{n}", f"{ref}.{n}", r))
    segs = list(pre.segments())
    for net, w, a, b in segs:
        box = (min(a[0], b[0]) - 2, min(a[1], b[1]) - 2, max(a[0], b[0]) + 2, max(a[1], b[1]) + 2)
        for pnet, name, r in pads:
            if pnet == net or not overlap(box, r):
                continue
            d = seg_rect(a, b, r) - w / 2
            if d < MIN_CLR - 1e-6:
                bad.append(f"{net} track {a}-{b} is {d:.3f} mm from {name} ({pnet})")
    for i, (n1, w1, a1, b1) in enumerate(segs):
        for n2, w2, a2, b2 in segs[i + 1:]:
            if n1 == n2:
                continue
            d = seg_seg(a1, b1, a2, b2) - w1 / 2 - w2 / 2
            if d < MIN_CLR - 1e-6:
                bad.append(f"{n1} {a1}-{b1} is {d:.3f} mm from {n2} {a2}-{b2}")
    # completeness: union-find over the pads and segments of each hand-routed net
    for net in sorted(pre.complete):
        items = [("pad", name, r) for pnet, name, r in pads if pnet == net]
        items += [("seg", (a, b, w), None) for n, w, a, b in segs if n == net]
        parent = list(range(len(items)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        def touch(x, y):
            if x[0] == "pad" and y[0] == "pad":
                return False
            if x[0] == "seg" and y[0] == "seg":
                (a, b, w), (c, d, v) = x[1], y[1]
                return seg_seg(a, b, c, d) <= (w + v) / 2
            s, q = (x, y) if x[0] == "seg" else (y, x)
            a, b, w = s[1]
            return seg_rect(a, b, q[2]) <= w / 2
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if touch(items[i], items[j]):
                    parent[find(i)] = find(j)
        groups = {}
        for i, it in enumerate(items):
            groups.setdefault(find(i), []).append(it[1] if it[0] == "pad" else "track")
        if len(groups) != 1:
            bad.append(f"{net}: hand routing is in {len(groups)} pieces: "
                       + " | ".join(",".join(str(x) for x in g if x != "track") or "track" for g in groups.values()))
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


def place_silk(p: Placer, tps: list[dict]):
    """Designators and labels on TOP silk where they cover no pad, no part body and no other text.

    Each text tries positions on the four sides of its part (gap 0.1-1.2 mm, sliding along the
    side, horizontal or vertical, 1.0 mm then 0.8 mm high) and takes the cheapest free one, most
    constrained parts first.  A position closer to another part's body than to its own is not
    used (the label would name the wrong part).  Texts without any free position are hidden
    (they stay on the assembly drawing)."""
    pads, bodies = Grid(), Grid()
    for ref in p.pos:
        for n, net, r in p.pad_rects(ref):
            pads.add((r[0] - SILK_PAD_GAP, r[1] - SILK_PAD_GAP, r[2] + SILK_PAD_GAP, r[3] + SILK_PAD_GAP), ref)
        if not ref.startswith("TP"):
            bodies.add(p.box_at(ref, *p.pos[ref]), ref)
    for hx, hy in HOLES:
        k = HOLE_D / 2 + 0.4
        pads.add((hx - k, hy - k, hx + k, hy + k), "HOLE")
    texts = Grid()

    def free(r, own):
        if r[0] < SILK_EDGE or r[1] < SILK_EDGE or r[2] > W - SILK_EDGE or r[3] > H - SILK_EDGE:
            return False
        if any(overlap(r, q) for q, _ in pads.near(r)):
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

    def candidates(box, text, sizes):
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        out = []
        for si, s in enumerate(sizes):
            for rr in (0, 90):
                w, h = text_wh(text, s, rr)
                for gap in (0.1, 0.35, 0.7, 1.2, 1.8):
                    for side, pen in (("top", 0.0), ("right", 0.15), ("bottom", 0.25), ("left", 0.35)):
                        for sl in (0.0, -0.4, 0.4, -0.8, 0.8, -1.5, 1.5, -2.5, 2.5, -3.5, 3.5):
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
    for text, x, y, s in (("ECStat rev0.2", 40.0, 93.5, 1.6), ("USB side", 6.0, 42.0, 1.0),
                          ("ISOLATION", XB + 5.0, 41.2, 0.9)):
        w, h = text_wh(text, s, 0)
        best = None
        for dx in (0, -2, 2, -4, 4, -8, 8):
            for dy in (0, -1.5, 1.5, -3, 3):
                r = (x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2)
                if free(r, None):
                    best = (x + dx, y + dy, r)
                    break
            if best:
                break
        if best:
            texts.add(best[2], text)
            placed.append({"kind": "label", "key": text, "text": text, "x": best[0], "y": best[1], "rot": 0,
                           "size": s, "rect": best[2]})
        else:
            hidden.append(text)
    for kind, key, text, box, sizes in sorted(items, key=lambda it: (nfree[it[1]], it[1])):
        got = next((c for c in cands[key] if free(c[5], (box, key))), None)
        if not got:
            hidden.append(key)
            continue
        _, x, y, s, rr, r = got
        texts.add(r, key)
        placed.append({"kind": kind, "key": key, "text": text, "x": x, "y": y, "rot": rr, "size": s, "rect": r})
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
    guard_nets = {ln["net"] for ln in pre.lines if ln["w"] == W_GUARD}
    for ln in pre.lines:
        col = "#4df" if ln["net"] in guard_nets else "#ffb000"
        out.append('<polyline points="' + " ".join(f"{x * s},{Y(y)}" for x, y in ln["pts"])
                   + f'" fill="none" stroke="{col}" stroke-width="{max(ln["w"] * s, 1.2)}" stroke-linecap="round"/>')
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


def main() -> int:
    D.apply_passives()
    geo = load_geometry()
    missing = [c.ref for c in D.COMPS if c.ref not in geo]
    if missing:
        raise SystemExit(f"components missing on the PCB: {missing}")
    p = Placer(geo)
    pre = Pre()
    p.place_fixed()
    frontend(p, pre)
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
    silk, hidden = place_silk(p, tps)
    usb, iso, band = regions()
    mil = lambda v: round(v * MM, 3)  # noqa: E731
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
        "designators": [{"ref": t["key"], "x": mil(t["x"]), "y": mil(t["y"]), "rot": t["rot"], "size": mil(t["size"]),
                         "line": mil(SILK_LINE.get(t["size"], 0.15))} for t in silk if t["kind"] == "des"],
        "hiddenDesignators": sorted(h for h in hidden if h in p.comps),
        "texts": [{"text": t["text"], "x": mil(t["x"]), "y": mil(t["y"]), "rot": t["rot"], "size": mil(t["size"]),
                   "line": mil(SILK_LINE.get(t["size"], 0.15))} for t in silk if t["kind"] == "label"],
        "silkModel": {"charW": CHAR_W, "textH": TEXT_H, "padGap": SILK_PAD_GAP},
        "model3D": MODEL3D,
    }
    stubs, keep = usb_guard(p)
    lines = [{"net": ln["net"], "w": mil(ln["w"]), "layer": 1, "pts": [[mil(x), mil(y)] for x, y in ln["pts"]]}
             for ln in pre.lines]
    plan["preroutes"] = {"lines": stubs + lines, "vias": []}   # locked, kept by the router
    # no pour on TOP inside the guard rings (a ground island there would undo the guard)
    keep += [{"layer": 1, "rules": [7], "name": f"GUARD_NOPOUR_{i + 1}", "poly": svg_poly(poly)}
             for i, poly in enumerate(pre.nopour)]
    plan["keepouts"] = keep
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
        "board": [W, H], "core": list(ANALOG_CORE), "band": band, "holes": HOLES, "holeD": HOLE_D,
        "bandPads": [{"ref": r, "n": n, "why": why} for (r, n), why in BAND_PADS.items()],
        "pads": [{"ref": ref, "n": n, "net": net, "rect": r3(r), "tht": n in p.geo[ref].tht}
                 for ref in p.pos for n, net, r in p.pad_rects(ref)],
        "bodies": {ref: r3(p.box_at(ref, *p.pos[ref])) for ref in p.pos if not ref.startswith("TP")},
        "silkPlan": [{"key": t["key"], "kind": t["kind"], "rect": r3(t["rect"])} for t in silk],
        "sensitive": sorted(pre.complete),
        "digital": sorted({n for n in p.comps["U25"].pins.values() if n and n not in RAILS and n not in GROUNDS}),
    }, indent=0))
    for line in p.log:
        print(line)
    nd = len(plan["designators"])
    print(f"placed {len(p.pos) - len(tps)} parts ({len(p.hand)} by hand) + {len(tps)} test pads; "
          f"{len(pre.lines)} hand-routed tracks on {len(pre.complete)} complete nets, clearance check OK; "
          f"designators {nd} placed, {len(plan['hiddenDesignators'])} hidden {plan['hiddenDesignators'][:12]}; "
          f"wrote build/pcb_plan.json, build/pcb_place.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())

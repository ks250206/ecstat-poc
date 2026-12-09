#!/usr/bin/env python3
"""Independent checks of the finished board, from the files that go to the factory.

    python3 scripts/check_pcb.py silk         # after 06_build_pcb.js (no extra packages)
    uv run --with shapely --with gerbonara python3 scripts/check_pcb.py copper
    uv run --with shapely --with gerbonara python3 scripts/check_pcb.py         # both
    ... check_pcb.py copper --gerber path/to/ecstat-ep_gerber.zip                # that archive only

silk    Designators and labels as EasyEDA really drew them (text boxes returned by
        06_build_pcb.js, build/pcb_build.json) against every pad, every part outline, every other
        text and the board edge.  A text on a part (or under it, once the part is mounted), on a
        pad or on another text is an error.
copper  Rebuilds the netlist from the Gerber copper layers and the plated drills, without using
        EasyEDA's own net data: every connected piece of copper (across layers through plated holes)
        must hold the pads of one net only (else: short), and every net must be one piece (else:
        open).  Pads come from gen_pcb.py (build/pcb_pads.json) at their planned positions, so a pad
        that is missing from the copper is found too.  Also checked:
          - the isolation band has no copper on any layer
          - the hand-routed sensitive nets (gen_pcb.frontend) are on TOP only, without plated holes
          - no MCU signal (digital) copper on TOP comes within 1 mm of a sensitive net's copper
            (on the inner and bottom layers the Inner1 ground plane lies between them), and how much
            MCU signal copper runs inside the analog core is listed
          - the relay coil drive (K1_DRV, K1_HLD and the driver's gate nodes) keeps 1 mm from the
            sensitive nets on TOP (the coil feed itself runs on Inner2, under the ground plane)
          - no solder-mask opening exposes copper of two nets (a solder bridge), and the guard rings
            (gen_pcb.guard_island) are open over their whole length
          - silkscreen over exposed copper (solder-mask openings), e.g. a footprint outline on a
            neighbouring pad
The Gerber archive: the one given with --gerber (eeda.py passes the file it has just exported),
else the export folder of the EasyEDA project (EASYEDA_PROJECT, as in eeda.py), else the committed
copy in output/.  The path checked is printed and written to the report.
Writes build/check_pcb.json; exit status 1 on any error.
"""
from __future__ import annotations

import io
import json
import math
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
MM = 39.37007874
# same project folder as eeda.py, then the committed copy
PROJECT = Path(os.environ.get("EASYEDA_PROJECT", Path.home() / "Documents/EasyEDA-Pro/projects/ecstat-ep"))
GERBER_ZIPS = [PROJECT / "export" / "ecstat-ep_gerber.zip", ROOT / "output" / "ecstat-ep_gerber.zip"]
COPPER = [("TOP", "Gerber_TopLayer.GTL"), ("IN1", "Gerber_InnerLayer1.G1"), ("IN2", "Gerber_InnerLayer2.G2"),
          ("BOT", "Gerber_BottomLayer.GBL")]
DIGITAL_GAP = 1.0     # mm, MCU signal copper to sensitive copper on TOP
RELAY_GAP = 1.0       # mm, relay coil drive copper to sensitive copper on TOP


def overlap(a, b, gap=0.0) -> bool:
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


# ------------------------------------------------------------------ silk
def check_silk(geo: dict) -> dict:
    build = json.loads((BUILD / "pcb_build.json").read_text())
    silk = build.get("silk") or {}
    W, H = geo["board"]
    texts = [("des", d["ref"], d["box"]) for d in silk.get("designators", [])]
    texts += [("label", t["text"], t["box"]) for t in silk.get("texts", [])]
    boxes = []
    errors, worst = [], 0.0
    plan = {}    # designator / label text -> planned rects (several labels share a text, e.g. "GND")
    for t in geo["silkPlan"]:
        plan.setdefault(t["key"] if t["kind"] == "des" else t.get("text", t["key"]), []).append(t["rect"])
    for kind, key, b in texts:
        if not b:
            errors.append(f"{key}: no text box returned")
            continue
        r = [b[0] / MM, b[1] / MM, b[2] / MM, b[3] / MM]
        boxes.append((kind, key, r))
        if r[0] < 0.2 or r[1] < 0.2 or r[2] > W - 0.2 or r[3] > H - 0.2:
            errors.append(f"{key}: text off the board edge {fmt(r)}")
        if plan.get(key):
            grow = min(max(pr[0] - r[0], pr[1] - r[1], r[2] - pr[2], r[3] - pr[3]) for pr in plan[key])
            worst = max(worst, grow)
    for p in geo["pads"]:
        for kind, key, r in boxes:
            if overlap(r, p["rect"], 0.05):
                errors.append(f"{key}: text on pad {p['ref']}.{p['n']}")
    for ref, body in geo["bodies"].items():
        for kind, key, r in boxes:
            if overlap(r, body, -0.02):
                where = "its own part" if key == ref else f"part {ref}"
                errors.append(f"{key}: text on {where} {fmt(body)}")
    for i, (_, k1, r1) in enumerate(boxes):
        for _, k2, r2 in boxes[i + 1:]:
            if overlap(r1, r2, 0.05):
                errors.append(f"{k1} / {k2}: texts overlap")
    for hx, hy in geo["holes"]:
        k = geo["holeD"] / 2 + 0.3
        for kind, key, r in boxes:
            if overlap(r, (hx - k, hy - k, hx + k, hy + k)):
                errors.append(f"{key}: text on mounting hole")
    return {"texts": len(boxes), "hidden": silk.get("hidden", []), "missing": silk.get("missing", []),
            "maxGrowthOverPlan_mm": round(worst, 3), "errors": errors}


def fmt(r):
    return "(" + ", ".join(f"{v:.2f}" for v in r) + ")"


# ------------------------------------------------------------------ copper
def load_gerbers(path: Path | None = None):
    """The archive given (no fallback: a missing file must not let an older one be checked instead),
    else the first of GERBER_ZIPS that exists."""
    if path is not None:
        if not path.exists():
            raise SystemExit(f"Gerber zip not found: {path}")
        return path, zipfile.ZipFile(path)
    for z in GERBER_ZIPS:
        if z.exists():
            return z, zipfile.ZipFile(z)
    raise SystemExit("no Gerber zip found: " + ", ".join(str(z) for z in GERBER_ZIPS))


def gerber_geometry(data: str, name: str):
    """Copper (or silk / mask) of one Gerber file as a shapely geometry, polarity applied in order."""
    from gerbonara import GerberFile
    from gerbonara.graphic_primitives import Arc, ArcPoly, Circle, Line, Rectangle
    from gerbonara.utils import MM as GMM
    from shapely import affinity
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.ops import unary_union

    gf = GerberFile.from_string(data, filename=name)

    def arc_pts(x1, y1, x2, y2, cx, cy, cw, n=12):
        a1, a2 = math.atan2(y1 - cy, x1 - cx), math.atan2(y2 - cy, x2 - cx)
        r = math.hypot(x1 - cx, y1 - cy)
        if cw:
            while a2 >= a1:
                a2 -= 2 * math.pi
        else:
            while a2 <= a1:
                a2 += 2 * math.pi
        if abs(a2 - a1) < 1e-9:
            a2 = a1 + (-2 * math.pi if cw else 2 * math.pi)
        return [(cx + r * math.cos(a1 + (a2 - a1) * i / n), cy + r * math.sin(a1 + (a2 - a1) * i / n)) for i in range(n + 1)]

    def shape(prim):
        if isinstance(prim, Circle):
            return Point(prim.x, prim.y).buffer(prim.r, 12)
        if isinstance(prim, Line):
            return LineString([(prim.x1, prim.y1), (prim.x2, prim.y2)]).buffer(max(prim.width, 1e-4) / 2, 8)
        if isinstance(prim, Arc):
            return LineString(arc_pts(prim.x1, prim.y1, prim.x2, prim.y2, prim.cx, prim.cy, prim.clockwise)).buffer(
                max(prim.width, 1e-4) / 2, 8)
        if isinstance(prim, Rectangle):
            g = box(prim.x - prim.w / 2, prim.y - prim.h / 2, prim.x + prim.w / 2, prim.y + prim.h / 2)
            return affinity.rotate(g, prim.rotation, origin=(prim.x, prim.y), use_radians=True) if prim.rotation else g
        if isinstance(prim, ArcPoly):
            pts = []
            outline = list(prim.outline)
            centers = list(prim.arc_centers or [])
            for i, (x, y) in enumerate(outline):
                nx, ny = outline[(i + 1) % len(outline)]
                c = centers[i] if i < len(centers) else None
                if c and c[1] is not None:
                    cw, (cx, cy) = c
                    pts += arc_pts(x, y, nx, ny, cx, cy, cw, 8)[:-1]
                else:
                    pts.append((x, y))
            if len(pts) < 3:
                return None
            g = Polygon(pts)
            return g if g.is_valid else g.buffer(0)
        raise TypeError(type(prim).__name__)

    acc, run, run_dark = None, [], True

    def flush():
        nonlocal acc, run
        if not run:
            return
        u = unary_union(run)
        acc = (u if acc is None else acc.union(u)) if run_dark else (acc.difference(u) if acc is not None else None)
        run = []

    for obj in gf.objects:
        for prim in obj.to_primitives(GMM):
            dark = getattr(prim, "polarity_dark", True)
            if dark != run_dark:
                flush()
                run_dark = dark
            g = shape(prim)
            if g is not None and not g.is_empty:
                run.append(g)
    flush()
    return acc


def drill_holes(data: str, name: str):
    from gerbonara import ExcellonFile
    from gerbonara.utils import MM as GMM
    ex = ExcellonFile.from_string(data, filename=name)
    out = []
    for obj in ex.objects:
        for prim in obj.to_primitives(GMM):
            if hasattr(prim, "x") and hasattr(prim, "r"):
                out.append((prim.x, prim.y, prim.r))
            elif hasattr(prim, "x1"):
                out.append(((prim.x1 + prim.x2) / 2, (prim.y1 + prim.y2) / 2, prim.width / 2))
    return out


def check_copper(geo: dict, gerber: Path | None = None) -> dict:
    from shapely import affinity
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.strtree import STRtree
    from shapely.ops import unary_union

    zpath, z = load_gerbers(gerber)
    names = set(z.namelist())
    read = lambda n: z.read(n).decode("utf-8", "replace")  # noqa: E731
    # the outline is a stroked line (0.254 mm): its centre line, half way between the outer and the
    # inner edge of the stroke, is the board edge.  (Taking the outer edge shifted everything by 0.127 mm.)
    outline = gerber_geometry(read("Gerber_BoardOutlineLayer.GKO"), "GKO")
    ring = max(getattr(outline, "geoms", [outline]), key=lambda g: g.area)
    ob = ring.exterior.bounds
    ib = max((Polygon(r) for r in ring.interiors), key=lambda g: g.area).bounds if ring.interiors else ob
    edge = [(o + i) / 2 for o, i in zip(ob, ib)]
    ox, oy = edge[0], edge[1]
    W, H = geo["board"]
    span = (edge[2] - ox, edge[3] - oy)
    if abs(span[0] - W) > 0.3 or abs(span[1] - H) > 0.3:
        raise SystemExit(f"board outline in the Gerber is {span}, expected {W} x {H}")
    shift = lambda g: affinity.translate(g, -ox, -oy)  # noqa: E731

    layers = {}
    for tag, fn in COPPER:
        if fn not in names:
            raise SystemExit(f"{fn} missing in {zpath}")
        g = shift(gerber_geometry(read(fn), fn))
        layers[tag] = [p for p in getattr(g, "geoms", [g]) if not p.is_empty]
    holes = []
    for fn in ("Drill_PTH_Through.DRL", "Drill_PTH_Through_Via.DRL"):
        if fn in names:
            holes += [(x - ox, y - oy, r) for x, y, r in drill_holes(read(fn), fn)]

    # union-find over (layer, piece)
    nodes = [(tag, i) for tag in layers for i in range(len(layers[tag]))]
    index = {n: k for k, n in enumerate(nodes)}
    parent = list(range(len(nodes)))

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    trees = {tag: STRtree(layers[tag]) for tag in layers}

    def pieces_at(tag, pt):
        return [int(i) for i in trees[tag].query(pt) if layers[tag][int(i)].intersects(pt)]

    hole_nodes = []
    for x, y, r in holes:
        ring = Point(x, y).buffer(r + 0.05, 8)
        hit = [index[(tag, i)] for tag in layers for i in pieces_at(tag, ring)]
        for a in hit[1:]:
            union(hit[0], a)
        hole_nodes.append(((x, y), hit))

    # pads -> copper pieces
    pad_node, errors = {}, []
    for p in geo["pads"]:
        x0, y0, x1, y1 = p["rect"]
        c = Point((x0 + x1) / 2, (y0 + y1) / 2)
        tags = list(layers) if p["tht"] else ["TOP"]
        hit = [index[(tag, i)] for tag in tags for i in pieces_at(tag, c)]
        name = f"{p['ref']}.{p['n']}"
        if not hit:
            errors.append(f"pad {name} ({p['net'] or 'no net'}): no copper at its position")
            continue
        for a in hit[1:]:
            union(hit[0], a)
        pad_node[name] = (hit[0], p["net"] or f"NC:{name}")

    groups: dict[int, dict[str, list[str]]] = {}
    for name, (k, net) in pad_node.items():
        groups.setdefault(find(k), {}).setdefault(net, []).append(name)
    shorts = []
    for root, nets in groups.items():
        real = {n: v for n, v in nets.items()}
        if len(real) > 1:
            shorts.append({n: v[:4] for n, v in real.items()})
    by_net: dict[str, set[int]] = {}
    for name, (k, net) in pad_node.items():
        if not net.startswith("NC:"):
            by_net.setdefault(net, set()).add(find(k))
    opens = {net: len(r) for net, r in by_net.items() if len(r) > 1}
    for s in shorts:
        errors.append("SHORT: " + " + ".join(f"{n} {v}" for n, v in s.items()))
    for net, n in sorted(opens.items()):
        pads = sorted(nm for nm, (k, nn) in pad_node.items() if nn == net)
        errors.append(f"OPEN: {net} is in {n} pieces ({', '.join(pads[:8])})")

    # isolation band
    # (only the pads listed in bandPads may reach into it: parts whose pin pitch is narrower
    # than the band, each with the reason; everything else - tracks, pours, other pads - is an error)
    band = Polygon(geo["band"])
    allowed = {(b["ref"], str(b["n"])) for b in geo.get("bandPads", [])}
    ok_pads = [box(*p["rect"]).buffer(0.05) for p in geo["pads"] if (p["ref"], str(p["n"])) in allowed]
    band_free = band.difference(unary_union(ok_pads)) if ok_pads else band
    for tag in layers:
        a = sum(p.intersection(band_free).area for p in layers[tag] if p.intersects(band_free))
        if a > 1e-4:
            where = [fmt(p.intersection(band_free).bounds) for p in layers[tag] if p.intersects(band_free)]
            errors.append(f"copper inside the isolation band on {tag}: {a:.3f} mm2 at {', '.join(where[:4])}")
    band_pads = [f"{b['ref']}.{b['n']} ({b['why']})" for b in geo.get("bandPads", [])]

    # nets -> geometry (via the pads' pieces)
    root_net = {}
    for root, nets in groups.items():
        if len(nets) == 1:
            root_net[root] = next(iter(nets))
    net_geom: dict[str, dict[str, list]] = {}
    for tag in layers:
        for i, g in enumerate(layers[tag]):
            net = root_net.get(find(index[(tag, i)]))
            if net:
                net_geom.setdefault(net, {}).setdefault(tag, []).append(g)
    holes_per_net: dict[str, int] = {}
    for (x, y), hit in hole_nodes:
        if hit:
            net = root_net.get(find(hit[0]))
            if net:
                holes_per_net[net] = holes_per_net.get(net, 0) + 1

    sens = {}
    for net in geo["sensitive"]:
        g = net_geom.get(net, {})
        lay = sorted(g)
        nh = holes_per_net.get(net, 0)
        tht = any(p["tht"] and p["net"] == net for p in geo["pads"])
        sens[net] = {"layers": lay, "platedHoles": nh, "area_mm2": round(sum(x.area for v in g.values() for x in v), 2)}
        if lay != ["TOP"] and not tht:
            errors.append(f"sensitive net {net} has copper on {lay} (TOP only expected)")
        if nh and not tht:
            errors.append(f"sensitive net {net} goes through {nh} plated holes")
    core = box(*geo["core"])
    sens_top = [x for net in geo["sensitive"] for x in net_geom.get(net, {}).get("TOP", [])]
    near, in_core = [], {}
    for net in geo["digital"]:
        g = net_geom.get(net, {})
        for tag, parts in g.items():
            a = sum(x.intersection(core).area for x in parts if x.intersects(core))
            if a > 1e-3:
                in_core[f"{net}@{tag}"] = round(a, 2)
        for x in g.get("TOP", []):
            d = min((x.distance(s) for s in sens_top), default=99)
            if d < DIGITAL_GAP:
                near.append(f"{net} {d:.2f} mm")
    for n in near:
        errors.append(f"MCU signal on TOP close to a sensitive net: {n}")
    relay = {}
    for net in geo.get("relayDrive", []):
        for x in net_geom.get(net, {}).get("TOP", []):
            d = min((x.distance(s) for s in sens_top), default=99.0)
            relay[net] = round(min(relay.get(net, 99.0), d), 2)
        if relay.get(net, 99.0) < RELAY_GAP:
            errors.append(f"relay drive {net} on TOP {relay[net]} mm from a sensitive net (>= {RELAY_GAP} wanted)")

    # solder mask: an opening may expose one net only, and the guard rings are open end to end
    mask_shared, guard_open = [], []
    if "Gerber_TopSolderMaskLayer.GTS" in names:
        mask_g = shift(gerber_geometry(read("Gerber_TopSolderMaskLayer.GTS"), "GTS"))
        for op in getattr(mask_g, "geoms", [mask_g]):
            if op.is_empty:
                continue
            seen = set()
            for i in trees["TOP"].query(op):
                g = layers["TOP"][int(i)]
                if g.intersects(op) and g.intersection(op).area > 1e-3:
                    seen.add(root_net.get(find(index[("TOP", int(i))]), f"unnamed piece {int(i)}"))
            if len(seen) > 1:
                mask_shared.append(f"{fmt(op.bounds)}: {', '.join(sorted(seen))}")
        for g in geo.get("guardRings", []):
            line = LineString(g["pts"])
            frac = line.intersection(mask_g.buffer(0.01)).length / line.length
            guard_open.append(round(frac, 3))
            if frac < 0.98:
                errors.append(f"guard ring at {fmt(line.bounds)}: mask open over {frac:.0%} of it only")
    for m in mask_shared:
        errors.append(f"solder-mask opening exposes copper of two nets: {m}")

    # silkscreen over exposed copper (mask openings), per pad
    silk_on_pads = []
    if "Gerber_TopSilkscreenLayer.GTO" in names and "Gerber_TopSolderMaskLayer.GTS" in names:
        silk = shift(gerber_geometry(read("Gerber_TopSilkscreenLayer.GTO"), "GTO"))
        mask = shift(gerber_geometry(read("Gerber_TopSolderMaskLayer.GTS"), "GTS"))
        hit = silk.intersection(mask)
        for part in getattr(hit, "geoms", [hit]):
            if part.is_empty or part.area < 0.005:
                continue
            c = part.centroid
            pad = min(geo["pads"], key=lambda p: Point((p["rect"][0] + p["rect"][2]) / 2,
                                                         (p["rect"][1] + p["rect"][3]) / 2).distance(c))
            silk_on_pads.append(f"{pad['ref']}.{pad['n']} ({c.x:.2f}, {c.y:.2f}) {part.area:.3f} mm2")
    return {"gerber": str(zpath), "pieces": {t: len(v) for t, v in layers.items()}, "platedHoles": len(holes),
            "pads": len(pad_node), "nets": len(by_net), "shorts": len(shorts), "opens": len(opens),
            "sensitive": sens, "relayDriveGap_mm": relay, "guardMaskOpen": guard_open, "maskShared": mask_shared,
            "bandPads": band_pads, "mcuSignalInAnalogCore_mm2": in_core, "silkOnExposedCopper": silk_on_pads,
            "errors": errors}


def main() -> int:
    args = sys.argv[1:]
    gerber = None
    if "--gerber" in args:
        i = args.index("--gerber")
        if i + 1 >= len(args):
            raise SystemExit("--gerber needs a path")
        gerber = Path(args[i + 1]).expanduser()
        del args[i:i + 2]
    bad_args = [a for a in args if a not in ("silk", "copper")]
    if bad_args:
        raise SystemExit(f"unknown argument {bad_args}; use silk, copper, --gerber PATH")
    what = args or ["silk", "copper"]
    geo = json.loads((BUILD / "pcb_pads.json").read_text())
    rep, bad = {}, 0
    if "silk" in what:
        rep["silk"] = check_silk(geo)
        r = rep["silk"]
        print(f"silk: {r['texts']} texts, hidden {r['hidden']}, text boxes up to {r['maxGrowthOverPlan_mm']} mm "
              f"larger than planned, {len(r['errors'])} problems")
        for e in r["errors"][:40]:
            print("  SILK:", e)
        bad += len(r["errors"])
    if "copper" in what:
        rep["copper"] = check_copper(geo, gerber)
        r = rep["copper"]
        print(f"copper ({r['gerber']}): {r['pads']} pads on {r['nets']} nets, {r['platedHoles']} plated holes, copper pieces "
              f"{r['pieces']}: {r['shorts']} shorts, {r['opens']} opens")
        for net, s in r["sensitive"].items():
            print(f"  {net:<8} layers {','.join(s['layers'])}  plated holes {s['platedHoles']}  copper {s['area_mm2']} mm2")
        if r["relayDriveGap_mm"]:
            print("  relay drive on TOP, closest gap to a sensitive net (mm):", r["relayDriveGap_mm"])
        if r["guardMaskOpen"]:
            print("  guard rings with open solder mask (fraction of length):", r["guardMaskOpen"])
        if r["mcuSignalInAnalogCore_mm2"]:
            print("  MCU signal copper inside the analog core (mm2):", r["mcuSignalInAnalogCore_mm2"])
        if r["bandPads"]:
            print("  pads allowed in the isolation band:", ", ".join(r["bandPads"]))
        by_part: dict[str, int] = {}
        for x in r["silkOnExposedCopper"]:
            by_part[x.split(".")[0]] = by_part.get(x.split(".")[0], 0) + 1
        print(f"  silk on exposed copper (the maker removes silk from pad openings): {len(r['silkOnExposedCopper'])}",
              by_part)
        for e in r["errors"][:60]:
            print("  COPPER:", e)
        bad += len(r["errors"])
    (BUILD / "check_pcb.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print("check_pcb:", "OK" if not bad else f"{bad} problems", "(build/check_pcb.json)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

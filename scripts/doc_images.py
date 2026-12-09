#!/usr/bin/env python3
"""Regenerate the images used by README.md (docs/img/).

    uv run --with pymupdf python3 scripts/doc_images.py

- block_diagram.svg   drawn here (plain SVG attributes, no CSS, so every viewer renders it)
- sch_XX_*.png        schematic PDF pages, cropped to the drawn area
- bode_*.png          two Bode plots from sim/results
- pcb_floorplan.svg   placement plan (build/pcb_place.svg from gen_pcb.py)
- pcb_*.png           top assembly drawing / top layer from the PCB PDF export
- pcb_3d_*.jpg        3D views exported by `eeda.py outputs` (js/12_pcb_3d_images.js)

Inputs are read from output/ (the synced exports), falling back to the EasyEDA project
export folder.  Needs PyMuPDF (`--with pymupdf`).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "docs" / "img"
PROJECT = Path(os.environ.get("EASYEDA_PROJECT", Path.home() / "Documents/EasyEDA-Pro/projects/ecstat-ep"))
SHEETS = ["01_usb_iso", "02_power", "03_ref_dac", "04_control", "05_electrometer", "06_tia", "07_adc",
          "08_protect", "09_fault", "10_relay_cell", "11_mcu"]
FONT = "Hiragino Sans, Hiragino Kaku Gothic ProN, Noto Sans JP, Yu Gothic, Meiryo, sans-serif"


def find(name: str) -> Path | None:
    for d in (ROOT / "output", PROJECT / "export"):
        if (d / name).exists():
            return d / name
    return None


# ------------------------------------------------------------------ block diagram
class Svg:
    def __init__(self, w: int, h: int):
        self.w, self.h, self.out = w, h, []

    def rect(self, x0, y0, x1, y1, fill="#fff", stroke="#555", rx=6, sw=1.2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.out.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{rx}" '
                        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=12, weight=400, fill="#222", anchor="start"):
        self.out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                        f'text-anchor="{anchor}">{s}</text>')

    def box(self, x0, y0, x1, y1, title, lines=(), fill="#fff", stroke="#555"):
        self.rect(x0, y0, x1, y1, fill, stroke)
        self.text(x0 + 10, y0 + 24, title, 14, 700)
        for i, s in enumerate(lines):
            self.text(x0 + 10, y0 + 44 + 18 * i, s, 11.5, fill="#333")

    def wire(self, pts, color="#444", width=1.6, dash=None, arrow=True, halo=False):
        p = " ".join(f"{x},{y}" for x, y in pts)
        if halo:
            self.out.append(f'<polyline points="{p}" fill="none" stroke="#eaf6ee" stroke-width="{width + 6}"/>')
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.out.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}"{d}/>')
        if arrow:
            (x0, y0), (x1, y1) = pts[-2], pts[-1]
            dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
            a, b = 9, 4.5   # arrow length / half width
            q = [(x1, y1), (x1 - a * dx - b * dy, y1 - a * dy + b * dx), (x1 - a * dx + b * dy, y1 - a * dy - b * dx)]
            self.out.append('<polygon points="' + " ".join(f"{x},{y}" for x, y in q) + f'" fill="{color}"/>')

    def dot(self, x, y, color):
        self.out.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="{color}"/>')

    def svg(self) -> str:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
                f'height="{self.h}" font-family="{FONT}">\n<rect width="{self.w}" height="{self.h}" fill="#fff"/>\n')
        return head + "\n".join(self.out) + "\n</svg>\n"


def block_diagram() -> str:
    g = Svg(1460, 650)
    DATA, PWR, FLT = "#444", "#e67e22", "#c0392b"
    BLUE, YEL, RED, GRAY, CELL = "#e8f0fb", "#fff8e1", "#fdecea", "#f4f4f4", "#fffbe6"
    # domains
    g.rect(130, 40, 430, 635, "#fdecef", "#e8a0ad", rx=0)
    g.rect(430, 40, 1450, 635, "#eaf6ee", "#9fd0ad", rx=0)
    g.text(145, 64, "USB側", 16, 700, "#b03050")
    g.text(145, 84, "PCとGNDがつながっている側", 12, fill="#555")
    g.text(450, 64, "絶縁側（測定回路）", 16, 700, "#22803f")
    g.text(450, 84, "PCのGNDから電気的に切り離した側。PCのノイズやグラウンドループが測定に入らない", 12, fill="#555")
    g.out.append('<line x1="430" y1="40" x2="430" y2="635" stroke="#333" stroke-width="3" stroke-dasharray="10 6"/>')
    g.text(440, 626, "絶縁バリア（銅箔のない 2 mm の帯）", 11, fill="#333")

    # wires first, boxes on top
    g.wire([(110, 335), (122, 335), (122, 165), (150, 165)], DATA)                       # PC -> J1
    g.wire([(330, 165), (360, 165)], DATA)                                                # J1 -> ADuM
    g.wire([(500, 165), (540, 165)], DATA); g.text(520, 157, "USB", 10, anchor="middle")
    g.wire([(240, 205), (240, 330)], PWR, 2.2); g.text(248, 272, "USB 5 V", 11, fill=PWR)
    g.wire([(330, 370), (360, 370)], PWR, 2.2)
    g.wire([(345, 370), (345, 490), (360, 490)], PWR, 2.2); g.dot(345, 370, PWR)
    g.wire([(500, 370), (520, 370), (520, 482), (540, 482)], PWR, 2.2); g.text(503, 362, "±15 V", 10, fill=PWR)
    g.wire([(500, 512), (540, 512)], PWR, 2.2); g.text(506, 528, "5 V", 10, fill=PWR)
    g.wire([(720, 165), (760, 165)], DATA); g.text(740, 157, "SPI", 10, anchor="middle")
    g.wire([(940, 165), (990, 165)], DATA); g.text(965, 157, "目標値", 10, anchor="middle")
    g.wire([(1150, 165), (1190, 165)], DATA); g.text(1170, 157, "CE", 10, anchor="middle")
    g.wire([(630, 125), (630, 108), (1230, 108), (1230, 125)], "#777", 1.2)
    g.text(930, 103, "マイコンからの切替信号（リレー・電流レンジ・応答速度）", 10.5, fill="#555", anchor="middle")
    g.wire([(1050, 275), (1050, 205)], DATA); g.text(1056, 246, "帰還 E（定電位）", 10.5)
    g.wire([(1130, 465), (1130, 435), (1172, 435), (1172, 190), (1150, 190)], DATA)
    g.text(1126, 429, "帰還 I（定電流）", 10.5, anchor="end")
    g.wire([(1190, 320), (1150, 320)], DATA, halo=True)                                  # RE, WE_S, CE_S
    g.wire([(1190, 510), (1150, 510)], DATA); g.text(1170, 502, "WE", 10, anchor="middle")
    g.wire([(1270, 335), (1300, 335)], DATA, 3, arrow=False); g.text(1285, 327, "7本", 10, anchor="middle")
    g.wire([(990, 330), (870, 330), (870, 465)], DATA); g.text(930, 322, "電位 E・Ece", 10.5, anchor="middle")
    g.wire([(990, 510), (940, 510)], DATA); g.text(965, 502, "電流 I", 10, anchor="middle")
    g.wire([(760, 490), (748, 490), (748, 230), (650, 230), (650, 205)], DATA)
    g.text(700, 224, "測定値（SPI）", 10.5, anchor="middle")
    g.wire([(720, 360), (730, 360), (730, 600), (1230, 600), (1230, 555)], FLT, 2, dash="6 4")
    g.text(980, 618, "異常時はリレーを強制的に OFF → セルを回路から切り離す", 11.5, 700, FLT, "middle")

    # boxes
    g.box(20, 300, 110, 370, "PC", ["USB 1本"])
    g.box(150, 125, 330, 205, "USB-C 端子 J1", ["静電気保護 U1"])
    g.box(150, 330, 330, 410, "電流制限 U2", ["約 0.5 A で遮断"])
    g.box(360, 125, 500, 205, "USB信号の絶縁", ["ADuM3160 (U3)"], YEL)
    g.box(360, 330, 500, 410, "±15 V 絶縁電源", ["A0515S (PS1)", "USB 認識後に ON (U30)"], YEL)
    g.box(360, 450, 500, 530, "5 V 絶縁電源", ["B0505S (PS2)"], YEL)
    g.box(540, 125, 720, 205, "マイコン U25", ["STM32G431", "PCと通信・測定手順を実行"])
    g.box(760, 125, 940, 205, "設定値 DAC U9", ["DAC8563 + 基準電圧 U8", "電位・電流の目標値"])
    g.box(990, 125, 1150, 205, "制御アンプ U10", ["CE に電流を流して", "目標値に合わせる"], BLUE)
    g.box(540, 275, 720, 385, "保護回路（独立）", ["マイコンと無関係に動作", "過電流・過電圧の検出 U20/U34",
                                                "ラッチ U22・非常停止 SW1", "見張りタイマ U26"], RED)
    g.box(990, 275, 1150, 365, "電位計 U14/U15/U27", ["RE と WE_S の差（E）", "RE と CE_S の差（Ece）"], BLUE)
    g.box(540, 465, 720, 575, "電源（LDO）", ["±13 V（U4, U5）", "3.3 V デジタル（U6）", "3.3 V アナログ（U7）",
                                           "→ 全回路へ"])
    g.box(760, 465, 940, 555, "24 bit ADC U19", ["ADS131M04 + 保護バッファ U32", "E・Ece・I・CE を同時測定"])
    g.box(990, 465, 1150, 555, "電流計 (TIA) U16", ["4 レンジ切替 U17/U18", "±20 mA 〜 ±20 µA"], BLUE)
    g.rect(1190, 125, 1270, 555, GRAY)
    for i, (s, w) in enumerate([("リレー", 700), ("", 0), ("K1: CE/CE_S", 400), ("K2: RE/WE_S", 400),
                                ("K3: WE", 400), ("", 0), ("セル切断", 400)]):
        if s:
            g.text(1230, 160 + 22 * i, s, 14 if w == 700 else 11, w, anchor="middle")
    g.rect(1300, 215, 1440, 455, CELL)
    g.text(1370, 243, "セル端子 J2", 14, 700, anchor="middle")
    for i, s in enumerate(["CE 対極", "CE_S 対極(検出)", "RE 参照極", "WE_S 作用極(検出)", "WE 作用極",
                           "GUARD シールド", "GND"]):
        g.text(1312, 272 + 26 * i, s, 11.5)
    return g.svg()


# ------------------------------------------------------------------ raster images
def schematic_pages(fitz) -> int:
    pdf = find("ecstat-ep_schematic.pdf")
    if not pdf:
        print("schematic PDF not found (run eeda.py sch-check / sync)")
        return 0
    doc = fitz.open(pdf)
    for i, page in enumerate(doc):
        W, H = page.rect.width, page.rect.height
        boxes = [w[:4] for w in page.get_text("words")
                 if not (w[0] < 22 or w[1] < 22 or w[2] > W - 22 or w[3] > H - 22)      # frame labels
                 and not (w[0] > 0.55 * W and w[1] > 0.80 * H)]                          # title block
        x0 = min(b[0] for b in boxes) - 14
        y0 = min(b[1] for b in boxes) - 14
        x1 = max(b[2] for b in boxes) + 14
        y1 = max(b[3] for b in boxes) + 14
        clip = fitz.Rect(max(x0, 0), max(y0, 0), min(x1, W), min(y1, H))
        zoom = min(1800 / clip.width, 3.0)
        page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip).save(IMG / f"sch_{SHEETS[i]}.png")
    return len(doc)


def svg_png(fitz, src: Path, dst: Path, dpi: int = 130) -> None:
    fitz.open(src)[0].get_pixmap(dpi=dpi).save(dst)


# pages of the EasyEDA "paged" PCB PDF (4.1.126): 1 top assembly, 2 bottom assembly (empty: single-sided),
# 3-7 BOM table, 8 top copper + silkscreen, 9 bottom copper (mirrored), 10 drill map
def pcb_pages(fitz) -> int:
    """The top assembly drawing and the top layer (copper + silk) from the PCB PDF export.

    The export is: board-shaped pages (the board is square) for the assembly drawings, then the BOM
    table on A4 pages, then board-shaped pages for the layers, top first.  The pages are found by
    that order and not by number: the BOM takes more pages as it grows (with 99 lines the top layer
    moved from page 8 to page 9, and page 8 was a BOM page)."""
    pdf = find("ecstat-ep_pcb.pdf")
    if not pdf:
        print("PCB PDF not found (run eeda.py outputs / sync)")
        return 0
    doc = fitz.open(pdf)
    board = [abs(p.rect.width - p.rect.height) < 1 for p in doc]
    table = [i for i, b in enumerate(board) if not b]
    if not board[0] or not table or not any(board[table[-1] + 1:]):
        raise SystemExit(f"{pdf}: unexpected page layout {['board' if b else 'table' for b in board]}")
    top = next(i for i in range(table[-1] + 1, len(doc)) if board[i])
    for i, name in ((0, "pcb_assembly_top.png"), (top, "pcb_top_layer.png")):
        page = doc[i]
        zoom = 1600 / page.rect.width
        page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(IMG / name)
    print(f"PCB PDF: assembly drawing = page 1, top layer = page {top + 1} of {len(doc)}")
    return 2


def pcb_3d(fitz) -> int:
    n = 0
    for view in ("top", "front", "corner"):
        src = find(f"ecstat-ep_3d_{view}.png")
        if src:
            pix = fitz.Pixmap(str(src))
            if pix.alpha:
                pix = fitz.Pixmap(pix, 0)   # drop alpha: JPEG has none
            pix.save(IMG / f"pcb_3d_{view}.jpg", jpg_quality=82)
            n += 1
    return n


def main() -> int:
    IMG.mkdir(parents=True, exist_ok=True)
    (IMG / "block_diagram.svg").write_text(block_diagram(), encoding="utf-8")
    try:
        import pymupdf as fitz
    except ImportError:
        print("PyMuPDF missing: run with `uv run --with pymupdf python3 ...`; only the SVG was written")
        return 1
    n = schematic_pages(fitz)
    for cell in ("ssb_P", "leadlag_P"):
        svg_png(fitz, ROOT / "sim" / "results" / f"bode_ti_{cell}.svg", IMG / f"bode_{cell}.png")
    if (ROOT / "build" / "pcb_place.svg").exists():
        (IMG / "pcb_floorplan.svg").write_text((ROOT / "build" / "pcb_place.svg").read_text(encoding="utf-8"),
                                               encoding="utf-8")
    m = pcb_pages(fitz)
    k = pcb_3d(fitz)
    print(f"wrote {IMG}: block diagram, {n} schematic pages, 2 Bode plots, floorplan, {m} PCB pages, {k} 3D views")
    return 0


if __name__ == "__main__":
    sys.exit(main())

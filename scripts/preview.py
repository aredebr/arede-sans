#!/usr/bin/env python3
"""Folha de contato dos SVGs R13: linhas = pesos, colunas = glifos.

Uso: preview.py --style redonda --glyphs 0061,0063 --weights 100,500,900 --out build/debug/folha.png
"""
import argparse, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.reference import ref_elements, raster

ROOT = Path(__file__).resolve().parent.parent


def render(svg, scale, box):
    A = None
    for polys, rule in ref_elements(svg):
        m = raster(polys, box, scale, rule)
        A = m if A is None else (A | m)
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default="redonda")
    ap.add_argument("--glyphs", required=True)
    ap.add_argument("--weights", default="100,500,900")
    ap.add_argument("--scale", type=float, default=0.3)
    ap.add_argument("--out", default="build/debug/folha.png")
    a = ap.parse_args()
    gl = [g.strip() for g in a.glyphs.split(",")]
    ws = [w.strip() for w in a.weights.split(",")]
    box = (-60, -260, 760, 840)
    s = a.scale
    cw, ch = int((box[2] - box[0]) * s) + 2, int((box[3] - box[1]) * s) + 2
    sheet = Image.new("L", (cw * len(gl), ch * len(ws)), 255)
    for r, w in enumerate(ws):
        for c, g in enumerate(gl):
            svg = ROOT / f"heritage/r13/vetores/{a.style}/{w}/U+{g.upper()}.svg"
            m = render(svg, s, box)
            im = Image.fromarray(np.where(m, 30, 255).astype(np.uint8))
            sheet.paste(im, (c * cw, r * ch))
    d = ImageDraw.Draw(sheet)
    for r in range(len(ws)):
        y = r * ch + int((box[3] - 0) * s)  # linha de base y=0 -> pixel
        d.line([(0, y), (sheet.width, y)], fill=200)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(a.out, sheet.size)


if __name__ == "__main__":
    main()

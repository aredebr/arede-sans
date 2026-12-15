#!/usr/bin/env python3
"""Sobrepõe o contorno desenhado (vermelho), o ajustado (azul) e o esqueleto (verde).

Uso: viz_fit.py --letters o,c --weights 100,500,900 --out build/debug/fit_o.png
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit_skeleton import VEC, OUT, T, F, outline_contours_font, svg_for, skey
from arede_sans.stroker import Seg, Sub
from arede_sans.reference import ref_elements
from arede_sans.geom import flatten_prims, cubic_pt

ROOT = Path(__file__).resolve().parent.parent


def load_subs(letter, weight):
    d = json.loads((OUT / f"roman_{skey(letter)}_{weight}.json").read_text())
    subs = [Sub([Seg(g["kind"], np.array(g["pts"])) for g in s["segs"]], s["closed"]) for s in d["subs"]]
    return subs, d["width"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--letters", required=True)
    ap.add_argument("--weights", default="100,500,900")
    ap.add_argument("--scale", type=float, default=0.8)
    ap.add_argument("--out", default="build/debug/fit.png")
    a = ap.parse_args()
    letters = a.letters.split(",")
    ws = [int(w) for w in a.weights.split(",")]
    s = a.scale
    box = (-30, -260, 700, 800)
    cw, ch = int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)
    sheet = Image.new("RGB", (cw * len(letters), ch * len(ws)), "white")
    d = ImageDraw.Draw(sheet)
    P = lambda x, y, ox, oy: ((x - box[0]) * s + ox, (box[3] - y) * s + oy)
    for r, w in enumerate(ws):
        for c, L in enumerate(letters):
            ox, oy = c * cw, r * ch
            for polys, _ in ref_elements(svg_for(L, w)):
                for p in polys:
                    d.line([P(x, y, ox, oy) for x, y in p] + [P(*p[0], ox, oy)], fill=(220, 40, 40), width=1)
            subs, t = load_subs(L, w)
            for lp in [np.array(flatten_prims(c, 24)) for c in outline_contours_font(subs, t / 2, None)]:
                d.line([P(x, y, ox, oy) for x, y in lp] + [P(*lp[0], ox, oy)], fill=(30, 80, 220), width=1)
            for sub in subs:
                for g in sub.segs:
                    pts = [g.pts[0], g.pts[1]] if g.kind == "L" else [cubic_pt(g.pts, u / 20) for u in range(21)]
                    d.line([P(p[0], -p[1], ox, oy) for p in pts], fill=(20, 150, 60), width=1)
                    for p in g.pts:
                        d.ellipse([*(np.array(P(p[0], -p[1], ox, oy)) - 2), *(np.array(P(p[0], -p[1], ox, oy)) + 2)], outline=(20, 150, 60))
            y0 = P(0, 0, ox, oy)[1]
            d.line([(ox, y0), (ox + cw, y0)], fill=(200, 200, 200))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(a.out, sheet.size)


if __name__ == "__main__":
    main()

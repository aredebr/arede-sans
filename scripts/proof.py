#!/usr/bin/env python3
"""Prova de renderização: HarfBuzz (kerning, ligaduras, marcas, features) + FreeType (rasterização).

Uso: proof.py FONTE.ttf SAIDA.png [--text "..."] [--weights 100,400,900] [--size 64] [--features liga,-kern] [--nokern]
"""
import argparse
import freetype
import numpy as np
import uharfbuzz as hb
from PIL import Image

TEXT = ["mais possibilidades para as pessoas", "Handgloves AVATAR Ta To Wa Yo ra re ro fi fl",
        "áéíóú àèìòù âêîôû ãõñ çÇ üÖ ğşı ơ ư ẹ ệ ấ ồ ẫ", "0123456789 € $ £ ¥ % & @ # ( ) [ ] { } ? ! . , : ;"]
W = 2000


def shape(font, text, feats):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, feats)
    return buf.glyph_infos, buf.glyph_positions


def render_line(path, hbfont, weight, text, size, feats, canvas, y_base, x0=20):
    face = freetype.Face(path)
    face.set_var_design_coords([weight])
    face.set_pixel_sizes(0, size)
    scale = size / 1000.0
    infos, poss = shape(hbfont, text, feats)
    x = 0.0
    for info, pos in zip(infos, poss):
        face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        g = face.glyph
        bm = g.bitmap
        if bm.width and bm.rows:
            arr = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width]
            gx = int(round(x0 + (x + pos.x_offset) * scale)) + g.bitmap_left
            gy = int(round(y_base - pos.y_offset * scale)) - g.bitmap_top
            h, w = arr.shape
            if 0 <= gy and gy + h <= canvas.shape[0] and 0 <= gx and gx + w <= canvas.shape[1]:
                reg = canvas[gy:gy + h, gx:gx + w]
                np.maximum(reg, arr, out=reg)
        x += pos.x_advance


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("font")
    ap.add_argument("out")
    ap.add_argument("--text", action="append")
    ap.add_argument("--weights", default="100,300,400,500,700,900")
    ap.add_argument("--size", type=int, default=64)
    ap.add_argument("--features", default="")
    ap.add_argument("--nokern", action="store_true")
    a = ap.parse_args()
    lines = a.text or TEXT
    ws = [int(x) for x in a.weights.split(",")]
    feats = {}
    for f in [f for f in a.features.split(",") if f]:
        feats[f.lstrip("-")] = not f.startswith("-")
    if a.nokern:
        feats["kern"] = False
    blob = hb.Blob.from_file_path(a.font)
    hbface = hb.Face(blob)
    step = int(a.size * 1.7)
    H = step * len(lines) * len(ws) + 40
    canvas = np.zeros((H, W), dtype=np.uint8)
    y = 20 + int(a.size * 1.1)
    for w in ws:
        hbfont = hb.Font(hbface)
        hbfont.set_variations({"wght": w})
        for t in lines:
            render_line(a.font, hbfont, w, t, a.size, feats, canvas, y)
            y += step
    Image.fromarray(255 - canvas).convert("RGB").save(a.out)


if __name__ == "__main__":
    main()

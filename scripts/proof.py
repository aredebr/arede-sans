#!/usr/bin/env python3
"""Prova rápida de renderização com FreeType (Pillow) a partir de uma fonte variável.

Uso: proof.py FONTE.ttf SAIDA.png [--text "..."] [--weights 100,400,900] [--size 64]
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEXT = ["mais possibilidades para as pessoas", "Handgloves AVATAR Ta To Wa Yo ra re ro fi fl",
        "áéíóú àèìòù âêîôû ãõñ çÇ üÖ ğşı ǫ ơ ư ẹ ệ ấ ồ ẫ", "0123456789 € $ £ ¥ % & @ # ( ) [ ] { } ? ! . , : ;"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("font")
    ap.add_argument("out")
    ap.add_argument("--text", action="append")
    ap.add_argument("--weights", default="100,300,400,500,700,900")
    ap.add_argument("--size", type=int, default=64)
    ap.add_argument("--features", default="")
    a = ap.parse_args()
    lines = a.text or TEXT
    ws = [int(x) for x in a.weights.split(",")]
    size = a.size
    H = int(size * 1.7) * len(lines) * len(ws) + 40
    img = Image.new("RGB", (2000, H), "white")
    d = ImageDraw.Draw(img)
    y = 20
    feats = [f for f in a.features.split(",") if f] or None
    for w in ws:
        font = ImageFont.truetype(a.font, size)
        font.set_variation_by_axes([w])
        for t in lines:
            d.text((20, y), t, font=font, fill="black", features=feats)
            y += int(size * 1.7)
    img.save(a.out)


if __name__ == "__main__":
    main()

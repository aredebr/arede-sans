#!/usr/bin/env python
"""Varre todos os pares de letras A–Z a–z (com o kerning do OpenType) e lista os de folga mínima menor que o limite.

A folga é a menor distância horizontal entre a tinta dos dois glifos, linha a linha, medida na rasterização
sem hinting (1 px = 1 unidade de 1000/em). Serve para pegar colisões e encontros, no romano e no itálico.

Uso: python scripts/varrer_pares.py [--limite 10] [--pesos 400 700]
"""
import argparse
import string
import sys
from pathlib import Path

import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LETRAS = string.ascii_letters


def avanco(font, upem, par):
    buf = hb.Buffer()
    buf.add_str(par)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": False})
    return buf.glyph_positions[0].x_advance * 1000.0 / upem


def folga(f, a, b, adv0, passo=6):
    ga, gb = f.g(a), f.g(b)
    lo = int(max(f.bottom(a), f.bottom(b)))      # só linhas em que os dois têm tinta
    hi = int(min(f.top(a), f.top(b)))
    melhor = (1e9, None)
    for y in range(lo, hi + 1, passo):
        ra, rb = f.row_runs(a, y), f.row_runs(b, y)
        if ra and rb:
            g = adv0 + rb[0][0] - ra[-1][1]
            if g < melhor[0]:
                melhor = (g, y)
    return melhor


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=float, default=10.0)
    ap.add_argument("--pesos", nargs="*", type=int, default=[400, 700])
    ap.add_argument("--dir", default=str(ROOT / "fonts/variable"))
    a = ap.parse_args()
    total = 0
    for estilo, nome in (("romano", "AredeSans[wght].ttf"), ("itálico", "AredeSans-Italic[wght].ttf")):
        for w in a.pesos:
            path = Path(a.dir) / nome
            blob = hb.Blob.from_file_path(str(path))
            face = hb.Face(blob)
            font = hb.Font(face)
            font.set_variations({"wght": w})
            f = medir.Fonte(str(path), w, {})
            ruins = []
            for c in LETRAS:
                for n in LETRAS:
                    g, y = folga(f, c, n, avanco(font, face.upem, c + n))
                    if g < a.limite:
                        ruins.append((round(g), c + n, y))
            ruins.sort()
            total += len(ruins)
            print("%s %d: %d pares com folga < %g" % (estilo, w, len(ruins), a.limite), " ".join("%s(%d@%s)" % (p, g, y) for g, p, y in ruins[:40]))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

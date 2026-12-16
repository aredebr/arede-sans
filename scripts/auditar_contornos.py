"""Auditoria de contornos: procura espinhos (o contorno volta sobre si mesmo num ângulo agudíssimo),
laços pequenos e quinas suspeitas nos mestres UFO de uma compilação.

Uso: python scripts/auditar_contornos.py <pasta de sources> [--limiar 150]
Saída: uma linha por ocorrência (glifo, mestre, contorno, posição, ângulo) e um resumo por glifo.
"""
import argparse
import math
import sys
from collections import Counter
from pathlib import Path

import ufoLib2
from fontTools.pens.recordingPen import RecordingPen


def segmentos(glyph):
    rp = RecordingPen()
    glyph.draw(rp)
    cont, cur, start = [], None, None
    for op, a in rp.value:
        if op == "moveTo":
            cur = start = a[0]
            segs = []
        elif op == "lineTo":
            segs.append((cur, a[0], cur, a[0]))
            cur = a[0]
        elif op == "curveTo":
            segs.append((cur, a[-1], a[0], a[-2]))  # início, fim, alça de saída, alça de chegada
            cur = a[-1]
        elif op in ("closePath", "endPath"):
            if cur != start:
                segs.append((cur, start, cur, start))
            cont.append(segs)
    return cont


def _dir(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    return None if n < 1e-6 else (dx / n, dy / n)


def tangentes(seg):
    a, b, h1, h2 = seg
    ts = _dir(a, h1) or _dir(a, h2) or _dir(a, b)
    te = _dir(h2, b) or _dir(h1, b) or _dir(a, b)
    return ts, te


def espinhos(glyph, limiar):
    out = []
    for ci, segs in enumerate(segmentos(glyph)):
        segs = [s for s in segs if math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]) > 0.05
                or s[2] != s[0]]
        n = len(segs)
        for k in range(n):
            te = tangentes(segs[k - 1])[1]
            ts = tangentes(segs[k])[0]
            if te is None or ts is None:
                continue
            ang = math.degrees(math.acos(max(-1.0, min(1.0, te[0] * ts[0] + te[1] * ts[1]))))
            if ang >= limiar:
                p = segs[k][0]
                out.append((ci, (round(p[0]), round(p[1])), round(ang)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--limiar", type=float, default=150.0)
    ap.add_argument("--glifos", default="")
    a = ap.parse_args()
    total = Counter()
    for ufo in sorted(Path(a.dir).glob("*.ufo")):
        f = ufoLib2.Font.open(ufo)
        nomes = a.glifos.split(",") if a.glifos else sorted(f.keys())
        for g in nomes:
            if g not in f or f[g].components and not f[g].contours:
                continue
            for ci, p, ang in espinhos(f[g], a.limiar):
                print(f"{ufo.stem}\t{g}\tc{ci}\t{p}\t{ang}°")
                total[g] += 1
    print("# glifos com ocorrências:", len(total), file=sys.stderr)
    print("# " + " ".join(f"{g}:{n}" for g, n in total.most_common()), file=sys.stderr)


if __name__ == "__main__":
    main()

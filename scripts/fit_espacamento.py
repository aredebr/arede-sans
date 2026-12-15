"""Calibra o modelo de espaçamento óptico (área de branco com profundidade limitada) contra as fontes de referência.

Para cada glifo e lado: W = média, nas linhas da zona (x-height ou altura das capitais), da distância da borda
extrema do glifo até a tinta, limitada à profundidade D (linhas sem tinta contam D). A margem prevista é
    sb = S - k * W
com S = margem de uma haste reta e k o fator de absorção. Aqui S e k são ajustados por fonte, para ver
quanto o modelo explica do espaçamento de fontes profissionais e quais categorias fogem dele.
Uso:  python scripts/fit_espacamento.py [--w 400] [--d 60 80 100 120 150]
"""
import argparse
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from medir import Fonte, FONTES, ROOT
import os

LOWER = "abcdefghijklmnopqrstuvwxyz"
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIG = "0123456789"


def white(f, ch, D, zone, step=5.0):
    """(W_esq, W_dir) em unidades, e (lsb, rsb)."""
    g = f.g(ch)
    arr = g["arr"]
    if arr.size == 0:
        return None
    ys = np.arange(zone[0] + step / 2, zone[1], step)
    xmin = g["left"]
    xmax = g["left"] + arr.shape[1] * f.k
    wl, wr = [], []
    for y in ys:
        runs = f.row_runs(ch, y)
        if runs:
            wl.append(min(runs[0][0] - xmin, D))
            wr.append(min(xmax - runs[-1][1], D))
        else:
            wl.append(D)
            wr.append(D)
    return float(np.mean(wl)), float(np.mean(wr)), f.lsb(ch), f.rsb(ch)


def dados(f, D):
    xh, cap = f.top("x"), f.top("H")
    rows = []
    for ch in LOWER:
        r = white(f, ch, D, (0, xh))
        if r:
            rows.append((ch,) + r)
    for ch in UPPER + DIG:
        r = white(f, ch, D, (0, cap))
        if r:
            rows.append((ch,) + r)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--w", type=int, default=400)
    ap.add_argument("--d", nargs="*", type=float, default=[60, 80, 100, 120, 150, 200])
    a = ap.parse_args()
    for nome in ("Source Sans 3", "Manrope", "Source Serif 4", "Arede 0.001"):
        rel, extra = FONTES[nome]
        f = Fonte(os.path.join(ROOT, rel), a.w, extra)
        print("==", nome)
        for D in a.d:
            rows = dados(f, D)
            W = np.array([r[1] for r in rows] + [r[2] for r in rows])
            Y = np.array([r[3] for r in rows] + [r[4] for r in rows])
            A = np.vstack([np.ones_like(W), -W]).T
            (S, k), *_ = np.linalg.lstsq(A, Y, rcond=None)
            res = Y - (S - k * W)
            print("  D=%4.0f  S=%6.1f  k=%5.2f  rms=%5.1f  max=%5.1f" % (D, S, k, np.sqrt(np.mean(res ** 2)), np.abs(res).max()))


if __name__ == "__main__":
    main()

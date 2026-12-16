"""Medição óptica comparável entre fontes variáveis (Arede Sans 0.001/0.002, Source Serif 4, Source Sans 3, Manrope).

Cada glifo é rasterizado sem hinting a 1 px = 1 unidade de em (tamanho em pixels = UPM), o que
permite medir margens, hastes e contraformas em unidades de 1000/em, igualmente para qualquer fonte.
Uso:  python scripts/medir.py [--json saida.json] [--w 400 700]
"""
import argparse
import json
import os
import sys

import numpy as np
import freetype
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS = os.path.join(ROOT, "build", "refs")
FONTES = {
    "Arede 0.001": ("build/baseline/v0.001/AredeSans[wght].ttf", {}),
    "Arede 0.002": ("fonts/historico/0.002/AredeSans[wght].ttf", {}),
    "Source Serif 4": ("build/refs/sourceserif4/SourceSerif4-VariableFont_opsz,wght.ttf", {"opsz": 14}),
    "Source Sans 3": ("build/refs/SourceSans3[wght].ttf", {}),
    "Manrope": ("build/refs/Manrope[wght].ttf", {}),
}


class Fonte:
    def __init__(self, caminho, wght, extra=None):
        self.path = caminho
        tt = TTFont(caminho, lazy=True)
        self.upm = tt["head"].unitsPerEm
        axes = [a for a in tt["fvar"].axes] if "fvar" in tt else []
        self.face = freetype.Face(caminho)
        coords = []
        vals = dict(extra or {})
        vals["wght"] = wght
        for a in axes:
            v = vals.get(a.axisTag, a.defaultValue)
            coords.append(min(max(v, a.minValue), a.maxValue))
        if coords:
            self.face.set_var_design_coords(tuple(int(round(c * 65536)) if False else c for c in coords))
        self.face.set_pixel_sizes(0, self.upm)
        self.k = 1000.0 / self.upm
        self.cache = {}

    def g(self, ch):
        if ch in self.cache:
            return self.cache[ch]
        f = self.face
        f.load_char(ch, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_BITMAP)
        bm = f.glyph.bitmap
        if bm.width and bm.rows:
            arr = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width] >= 128
        else:
            arr = np.zeros((0, 0), bool)
        d = dict(adv=f.glyph.linearHoriAdvance / 65536.0 * self.k, left=f.glyph.bitmap_left * self.k,
                 top=f.glyph.bitmap_top * self.k, arr=arr)
        self.cache[ch] = d
        return d

    # --- medidas básicas (em unidades de 1000/em)
    def lsb(self, ch):
        return self.g(ch)["left"]

    def rsb(self, ch):
        g = self.g(ch)
        return g["adv"] - (g["left"] + g["arr"].shape[1] * self.k)

    def top(self, ch):
        return self.g(ch)["top"]

    def bottom(self, ch):
        g = self.g(ch)
        return g["top"] - g["arr"].shape[0] * self.k

    def row_runs(self, ch, y):
        """Trechos de tinta (x0, x1) na altura y (unidades), em coordenadas do glifo."""
        g = self.g(ch)
        r = int(round((g["top"] - y) / self.k))
        if r < 0 or r >= g["arr"].shape[0]:
            return []
        row = g["arr"][r]
        runs, i, n = [], 0, len(row)
        while i < n:
            if row[i]:
                j = i
                while j < n and row[j]:
                    j += 1
                runs.append((g["left"] + i * self.k, g["left"] + j * self.k))
                i = j
            else:
                i += 1
        return runs


def resumo(f):
    xh, cap, asc = f.top("x"), f.top("H"), f.top("l")
    desc = f.bottom("p")
    l_runs = f.row_runs("l", xh * 0.5)
    stem = (l_runs[0][1] - l_runs[0][0]) if l_runs else float("nan")
    n_runs = f.row_runs("n", xh * 0.45)
    n_counter = (n_runs[1][0] - n_runs[0][1]) if len(n_runs) >= 2 else float("nan")
    m_runs = f.row_runs("m", xh * 0.45)
    m_counter = np.mean([m_runs[i + 1][0] - m_runs[i][1] for i in range(len(m_runs) - 1)]) if len(m_runs) >= 3 else float("nan")
    o_runs = f.row_runs("o", xh * 0.5)
    o_counter = (o_runs[1][0] - o_runs[0][1]) if len(o_runs) >= 2 else float("nan")
    h_runs = f.row_runs("h", xh * 0.45)
    h_counter = (h_runs[1][0] - h_runs[0][1]) if len(h_runs) >= 2 else float("nan")
    gap = lambda a, b: f.rsb(a) + f.lsb(b)
    alfa = "abcdefghijklmnopqrstuvwxyz"
    avg = float(np.mean([f.g(c)["adv"] for c in alfa]))
    r = dict(xh=xh, cap=cap, asc=asc, desc=desc, stem=stem,
             n_adv=f.g("n")["adv"], n_lsb=f.lsb("n"), n_rsb=f.rsb("n"), o_adv=f.g("o")["adv"], o_lsb=f.lsb("o"),
             o_rsb=f.rsb("o"), H_lsb=f.lsb("H"), H_adv=f.g("H")["adv"], O_lsb=f.lsb("O"), O_adv=f.g("O")["adv"],
             nn=gap("n", "n"), no=gap("n", "o"), oo=gap("o", "o"), HH=gap("H", "H"), HO=gap("H", "O"), OO=gap("O", "O"),
             n_counter=n_counter, m_counter=m_counter, h_counter=h_counter, o_counter=o_counter,
             space=f.g(" ")["adv"], avg=avg)
    S, X = stem, xh
    r["nn/stem"] = r["nn"] / S
    r["no/stem"] = r["no"] / S
    r["oo/stem"] = r["oo"] / S
    r["HH/stem"] = r["HH"] / S
    r["nn/xh"] = r["nn"] / X
    r["n_counter/xh"] = n_counter / X
    r["n_counter/nn"] = n_counter / r["nn"]
    r["n_adv/xh"] = r["n_adv"] / X
    r["space/xh"] = r["space"] / X
    r["avg/xh"] = r["avg"] / X
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--w", nargs="*", type=int, default=[400, 700])
    ap.add_argument("--json")
    ap.add_argument("--fontes", nargs="*", default=None)
    a = ap.parse_args()
    out = {}
    for nome, (rel, extra) in FONTES.items():
        if a.fontes and nome not in a.fontes:
            continue
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        for w in a.w:
            out[f"{nome} @{w}"] = resumo(Fonte(p, w, extra))
    cols = ["xh", "cap", "stem", "n_lsb", "n_rsb", "o_lsb", "H_lsb", "nn", "no", "oo", "HH", "n_counter", "m_counter",
            "h_counter", "o_counter", "space", "nn/stem", "no/stem", "oo/stem", "HH/stem", "nn/xh", "n_counter/xh",
            "n_adv/xh", "space/xh", "avg/xh"]
    print("%-24s" % "" + "".join("%11s" % c[:10] for c in cols))
    for k, r in out.items():
        print("%-24s" % k + "".join("%11.2f" % r[c] for c in cols))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()

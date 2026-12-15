#!/usr/bin/env python3
"""Erro de interpolação dos glifos compatíveis (convertidos direto dos SVG R13) com 3 ou 5 mestres.

Para cada glifo, gera os contornos dos 9 pesos, interpola linearmente entre os mestres e compara
com o contorno exato de cada peso intermediário (xor % e distância máxima de borda, unidades de 1000).

Uso: eval_masters_compat.py --style redonda|italico --jobs 10
"""
import argparse, csv, sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.svgglyph import glyph_family
from eval_masters import lerp, between

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "heritage/r13/vetores"
OUT = ROOT / "build/eval_masters"
PESOS = [str(w) for w in range(100, 1000, 100)]
SETS = {"M3": [0, 4, 8], "M5": [0, 2, 4, 6, 8], "B4": [0, 3, 6, 8], "E5": [0, 2, 3, 6, 8],
        "F5": [0, 2, 3, 5, 8], "G5": [0, 3, 4, 6, 8], "H5": [0, 1, 3, 6, 8]}


def work(args):
    style, name = args
    paths = [VEC / style / w / name for w in PESOS]
    rows = []
    try:
        fam = glyph_family(paths)
        for sname, idx in SETS.items():
            for i in range(9):
                if i in idx:
                    continue
                lo = max(k for k in idx if k < i)
                hi = min(k for k in idx if k > i)
                cs = lerp(fam[lo], fam[hi], (i - lo) / (hi - lo))
                xor, haus = between(cs, fam[i])
                rows.append(dict(style=style, arquivo=name, mestres=sname, peso=PESOS[i],
                                 xor_ajuste=round(xor, 3), haus=round(float(haus), 2)))
    except Exception as e:
        rows.append(dict(style=style, arquivo=name, mestres="ERRO", peso=f"{type(e).__name__}: {e}", xor_ajuste=0, haus=0))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default="redonda")
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    names = sorted(p.name for p in (VEC / a.style / "600").glob("*.svg"))
    if a.style == "redonda":
        bad = {r["arquivo"] for r in csv.DictReader(open(ROOT / "build/audit/compat.csv"))
               if r["style"] == a.style and r["status"] == "diferente"}
        names = [n for n in names if n not in bad]
    with Pool(a.jobs) as pool:
        res = pool.map(work, [(a.style, n) for n in names], chunksize=4)
    rows = [r for rs in res for r in rs]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"compat_{a.style}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    errs = [r for r in rows if r["mestres"] == "ERRO"]
    print(a.style, "glifos", len(names), "erros", len(errs))
    for r in errs[:8]:
        print("ERRO", r["arquivo"], r["peso"])
    for m in SETS:
        rs = [r for r in rows if r["mestres"] == m]
        h = np.array([float(r["haus"]) for r in rs]); x = np.array([float(r["xor_ajuste"]) for r in rs])
        print(f"{m}: haus mediana {np.median(h):.2f} p99 {np.percentile(h, 99):.2f} max {h.max():.2f} | xor mediana {np.median(x):.3f} p99 {np.percentile(x, 99):.2f} max {x.max():.2f}")
        for r in sorted(rs, key=lambda r: -float(r["haus"]))[:8]:
            print(f"    {r['arquivo']} @{r['peso']} haus={float(r['haus']):.1f} xor={float(r['xor_ajuste']):.2f}%")


if __name__ == "__main__":
    main()

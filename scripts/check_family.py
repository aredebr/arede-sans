#!/usr/bin/env python3
"""Converte esqueletos/contornos R13 em contornos e mede a fidelidade contra o SVG.

Uso: check_family.py [--style redonda|italico] [--glyphs U+0042,U+0043 ...] [--jobs N]
Saída: build/check/<style>.csv
"""
import argparse, csv, sys, traceback
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.svgglyph import glyph_family
from arede_sans.reference import fidelity_raster

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "heritage/r13/vetores"
OUT = ROOT / "build/check"
PESOS = [str(w) for w in range(100, 1000, 100)]


def signature(contours):
    return tuple((len(c), "".join(p[0] for p in c)) for c in contours)


def work(args):
    style, name = args
    paths = [VEC / style / w / name for w in PESOS]
    try:
        fam = glyph_family(paths)
    except Exception as e:  # estrutura incompatível etc.
        return [dict(style=style, arquivo=name, peso="*", erro=f"{type(e).__name__}: {e}")]
    sigs = {signature(c) for c in fam}
    rows = []
    for w, p, contours in zip(PESOS, paths, fam):
        try:
            f = fidelity_raster(p, contours)
        except Exception as e:
            f = dict(erro=f"{type(e).__name__}: {e}")
        rows.append(dict(style=style, arquivo=name, peso=w, compat=len(sigs) == 1,
                         ncontornos=len(contours), **f))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default="redonda")
    ap.add_argument("--glyphs", default="")
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--only-compat", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted(p.name for p in (VEC / a.style / "600").glob("*.svg"))
    if a.glyphs:
        want = {g.strip() + ".svg" for g in a.glyphs.split(",")}
        names = [n for n in names if n in want]
    if a.only_compat:
        bad = {r["arquivo"] for r in csv.DictReader(open(ROOT / "build/audit/compat.csv"))
               if r["style"] == a.style and r["status"] == "diferente"}
        names = [n for n in names if n not in bad]
    with Pool(a.jobs) as pool:
        res = pool.map(work, [(a.style, n) for n in names], chunksize=4)
    rows = [r for rs in res for r in rs]
    keys = sorted({k for r in rows for k in r})
    with open(OUT / f"{a.style}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    errs = [r for r in rows if "erro" in r]
    ok = [r for r in rows if "xor_pct" in r]
    print("glifos", len(names), "linhas", len(rows), "erros", len(errs))
    for r in errs[:10]:
        print("ERRO", r["arquivo"], r.get("peso"), r["erro"])
    ok.sort(key=lambda r: -float(r["xor_pct"]))
    print("piores xor%:")
    for r in ok[:15]:
        print(f"  {r['arquivo']} {r['peso']} xor={float(r['xor_pct']):.2f}% dbox={float(r['dbox']):.2f} compat={r['compat']}")
    import statistics
    print("mediana xor%", statistics.median(float(r["xor_pct"]) for r in ok), "incompat", sum(1 for r in ok if r["compat"] in (False, "False")))


if __name__ == "__main__":
    main()

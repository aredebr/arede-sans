#!/usr/bin/env python3
"""Etapa 1: contornos por elemento e por mestre de todos os glifos R13 (redonda, itálico, alternativos).

Saída: build/gen/<estilo>/<arquivo>.pkl  (lista de elementos; cada um é None ou lista de contornos por mestre)
Uso: gen_stage1.py --jobs 10
"""
import argparse, pickle, sys, traceback
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.glyphdata import load_glyph, VEC, MASTERS, ALL_WEIGHTS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/gen"


def work(args):
    style, name, todos = args
    try:
        elems = load_glyph(style, name, ALL_WEIGHTS) if todos else load_glyph(style, name)
        d = (OUT.parent / "gen9" if todos else OUT) / style
        d.mkdir(parents=True, exist_ok=True)
        (d / (name[:-4] + ".pkl")).write_bytes(pickle.dumps(elems))
        return (style, name, sum(e is None for e in elems), len(elems), "")
    except Exception as e:
        return (style, name, -1, 0, f"{type(e).__name__}: {e}\n{traceback.format_exc()[-300:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--todos", action="store_true")
    a = ap.parse_args()

    jobs = []
    for style in ("redonda", "italico"):
        jobs += [(style, p.name, a.todos) for p in sorted((VEC / style / "600").glob("*.svg"))]
    jobs += [("alternativos", p.name, a.todos) for p in sorted((VEC / "alternativos" / "600").glob("*.svg"))]
    with Pool(a.jobs) as pool:
        res = pool.map(work, jobs, chunksize=4)
    bad = [r for r in res if r[2] != 0]
    print("glifos", len(res), "com elemento nulo/erro", len(bad))
    for r in bad[:100]:
        print(r[0], r[1], f"nulos={r[2]}/{r[3]}", r[4][:200])


if __name__ == "__main__":
    main()

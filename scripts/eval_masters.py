#!/usr/bin/env python3
"""Compara estratégias de mestres para as 10 letras romanas ajustadas.

Para cada fonte de esqueletos (cadeia por peso, ou ajuste conjunto de grau 2/3/4) e cada conjunto de
mestres (3, 5 ou 9), gera os contornos dos mestres com plano de traço comum, interpola linearmente
os contornos em wght (como a fonte variável fará) e mede nos 9 pesos:
  - xor_desenho: diferença de área (%) contra o desenho R13;
  - xor_ajuste:  diferença de área (%) contra o contorno ajustado do mesmo peso (erro puro de interpolação);
  - haus_ajuste: distância máxima de borda (unidades de 1000) contra o contorno ajustado.

Uso: eval_masters.py --jobs 10
Saída: build/eval_masters/linhas.csv e resumo impresso.
"""
import argparse, csv, json, sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.stroker import Seg, Sub, plan_subpath, stroke_sub
from arede_sans.geom import flatten_prims
from arede_sans.reference import fidelity_raster, raster
from fit_skeleton import skey

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "heritage/r13/vetores/redonda"
OUT = ROOT / "build/eval_masters"
WEIGHTS = list(range(100, 1000, 100))
SOURCES = {"cadeia": ROOT / "build/fit", "d2": ROOT / "build/fit_joint_d2",
           "d3": ROOT / "build/fit_joint_d3", "d4": ROOT / "build/fit_joint_d4"}
MASTER_SETS = {"M3": [100, 500, 900], "M5": [100, 300, 500, 700, 900], "M9": WEIGHTS}


def load(src, letter, w):
    d = json.loads((Path(src) / f"roman_{skey(letter)}_{w}.json").read_text())
    subs = [Sub([Seg(g["kind"], np.array(g["pts"])) for g in s["segs"]], s["closed"]) for s in d["subs"]]
    return subs, d["width"] / 2


def master_contours(src, letter, masters):
    """{peso_mestre: [contorno (lista de primitivas, y para baixo)]} com plano comum por subcaminho."""
    data = {m: load(src, letter, m) for m in masters}
    nsub = len(data[masters[0]][0])
    out = {m: [] for m in masters}
    for si in range(nsub):
        subs = [data[m][0][si] for m in masters]
        hws = []
        for sub, m in zip(subs, masters):
            h = data[m][1]
            hws.append([h] * (len(sub.segs) if sub.closed else len(sub.segs) + 1))
        plan = plan_subpath(subs, hws)
        for sub, hw, m in zip(subs, hws, masters):
            out[m] += stroke_sub(sub, hw, plan)
    return out


def lerp(csA, csB, f):
    assert len(csA) == len(csB), "contagem de contornos difere"
    res = []
    for a, b in zip(csA, csB):
        assert len(a) == len(b), "contagem de primitivas difere"
        c = []
        for pa, pb in zip(a, b):
            assert pa[0] == pb[0]
            c.append((pa[0],) + tuple((1 - f) * np.asarray(x) + f * np.asarray(y) for x, y in zip(pa[1:], pb[1:])))
        res.append(c)
    return res


def to_font(cs):
    return [[(pr[0],) + tuple(np.array([p[0], -p[1]]) for p in pr[1:]) for pr in c] for c in cs]


def polys_of(cs):
    return [np.array(flatten_prims(c, 24)) for c in cs]


def between(csA, csB, scale=3):
    PA, PB = polys_of(csA), polys_of(csB)
    allp = np.vstack(PA + PB)
    box = (allp[:, 0].min() - 2, allp[:, 1].min() - 2, allp[:, 0].max() + 2, allp[:, 1].max() + 2)
    A, B = raster(PA, box, scale, "nonzero"), raster(PB, box, scale, "nonzero")
    a = A.sum() / scale ** 2
    xor = 100 * (A ^ B).sum() / scale ** 2 / max(a, 1e-9)
    sa, sb = np.vstack(PA), np.vstack(PB)
    ta, tb = cKDTree(sa), cKDTree(sb)
    haus = max(tb.query(sa)[0].max(), ta.query(sb)[0].max())
    return xor, haus


def at_weight(mc, masters, w):
    if w in mc:
        return mc[w]
    lo = max(m for m in masters if m < w)
    hi = min(m for m in masters if m > w)
    return lerp(mc[lo], mc[hi], (w - lo) / (hi - lo))


def job(args):
    letter, snames, sets = args
    rows = []
    try:
        for sname in snames:
            src = SOURCES[sname]
            fit9 = master_contours(src, letter, WEIGHTS)
            for mname, masters in sets.items():
                mc = fit9 if masters == WEIGHTS else master_contours(src, letter, masters)
                for w in WEIGHTS:
                    cs = at_weight(mc, masters, w)
                    fid = fidelity_raster(VEC / str(w) / f"U+{ord(letter):04X}.svg", to_font(cs))
                    if masters == WEIGHTS:
                        xa, ha = 0.0, 0.0
                    else:
                        xa, ha = between(to_font(cs), to_font(fit9[w]))
                    rows.append(dict(letra=letter, fonte=sname, mestres=mname, peso=w,
                                     xor_desenho=round(fid["xor_pct"], 2), xor_ajuste=round(xa, 2), haus_ajuste=round(float(ha), 2)))
    except Exception as e:
        import traceback
        rows.append(dict(letra=letter, fonte="ERRO", mestres=f"{type(e).__name__}: {e}", peso=0,
                         xor_desenho=0, xor_ajuste=0, haus_ajuste=0))
        print(traceback.format_exc()[-800:])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--letters", default="acegorsvxy")
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--sources", default="cadeia,d2,d3,d4")
    ap.add_argument("--sets", default="", help="nome=100,500,900;nome2=...")
    ap.add_argument("--out", default="linhas.csv")
    a = ap.parse_args()
    letters = list(a.letters.replace(",", ""))
    sets = dict(MASTER_SETS)
    if a.sets:
        sets = {n.split("=")[0]: [int(x) for x in n.split("=")[1].split(",")] for n in a.sets.split(";")}
    with Pool(min(a.jobs, len(letters))) as p:
        res = p.map(job, [(L, a.sources.split(","), sets) for L in letters], chunksize=1)
    rows = [r for rs in res for r in rs]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if r["fonte"] == "ERRO"]
    for r in bad:
        print("ERRO", r["letra"], r["mestres"])
    print(f"{'fonte':7} {'mest':4}  xor_desenho(med/max)   xor_ajuste(med/max)   haus_ajuste(med/max)")
    for s in a.sources.split(","):
        for m in sets:
            rs = [r for r in rows if r["fonte"] == s and r["mestres"] == m]
            if not rs:
                continue
            f = lambda k: (np.median([r[k] for r in rs]), max(r[k] for r in rs))
            print(f"{s:7} {m:4}  {f('xor_desenho')[0]:6.2f} /{f('xor_desenho')[1]:6.2f}     {f('xor_ajuste')[0]:6.2f} /{f('xor_ajuste')[1]:6.2f}     {f('haus_ajuste')[0]:6.2f} /{f('haus_ajuste')[1]:6.2f}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Ajuste conjunto dos 9 pesos: cada coordenada do esqueleto é um polinômio em s (espessura normalizada).

Parte das soluções por peso de fit_skeleton.py (build/fit) e otimiza os coeficientes de todos os
pesos ao mesmo tempo contra os desenhos R13. O resultado é suave por construção e é gravado em
build/fit_joint/roman_<letra>_<peso>.json (mesmo formato) e roman_<letra>_poly.json.

Uso: fit_joint.py --letters acegorsvxy --degree 2 --jobs 10
"""
import argparse, csv, json, math, sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit_skeleton as fs
skey = fs.skey
from arede_sans.stroker import Seg, Sub

ROOT = fs.ROOT
IN = fs.OUT
OUT = ROOT / "build/fit_joint_d2"   # redefinido em main() por --degree
WEIGHTS = fs.WEIGHTS


def s_of(w):
    return (fs.T[w // 100 - 1] - 73.0) / 48.0


def load_subs(letter, w):
    d = json.loads((IN / f"roman_{skey(letter)}_{w}.json").read_text())
    return [Sub([Seg(g["kind"], np.array(g["pts"])) for g in s["segs"]], s["closed"]) for s in d["subs"]]


def joint(letter, degree=2, out=None):
    out = Path(out) if out else OUT
    th, struct = [], None
    for w in WEIGHTS:
        t, st = fs.pack(load_subs(letter, w))
        th.append(t)
        struct = struct or st
    Th = np.array(th)                                   # 9 x K
    s = np.array([s_of(w) for w in WEIGHTS])
    V = np.vander(s, degree + 1, increasing=True)       # 9 x (d+1)
    C0 = np.linalg.lstsq(V, Th, rcond=None)[0]          # (d+1) x K
    K = Th.shape[1]
    tgts = {w: fs.Target(fs.svg_for(letter, w)) for w in WEIGHTS}
    hs = {w: fs.T[w // 100 - 1] * fs.F[letter] / 2 for w in WEIGHTS}
    sm = fs.smooth_nodes(fs.unpack(Th[4], struct))

    def residual(c):
        C = c.reshape(degree + 1, K)
        out = []
        for i, w in enumerate(WEIGHTS):
            theta = V[i] @ C
            subs = fs.g1_project(fs.unpack(theta, struct), sm)
            V_, prv, nxt = fs.skeleton_dense(subs)
            tree = cKDTree(V_)
            tgt, h = tgts[w], hs[w]
            r1 = (fs.dist_to_skeleton(tgt.B, V_, prv, nxt, tree) - h) / math.sqrt(len(tgt.B)) * 10
            S = np.vstack([fs.sample_seg(g, fs.SAMPLES) for sub in subs for g in sub.segs])
            d = tgt.sdf(S) - h
            r2 = np.where(d < 0, 3.0 * d, 0.25 * d) / math.sqrt(len(S)) * 10
            out += [r1, r2, fs.extra_residual(letter, subs)]
        out.append(0.01 * (c - C0.ravel()))
        return np.concatenate(out)

    res = least_squares(residual, C0.ravel(), method="trf", loss="soft_l1", f_scale=1.0,
                        diff_step=3e-4, max_nfev=40, x_scale=30.0)
    C = res.x.reshape(degree + 1, K)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, w in enumerate(WEIGHTS):
        subs = fs.g1_project(fs.unpack(V[i] @ C, struct), sm)
        t = fs.T[w // 100 - 1] * fs.F[letter]
        st = fs.stats_for(letter, w, subs, tgts[w], t, fs.svg_for(letter, w))
        st["nfev"] = int(res.nfev)
        rows.append(st)
        data = dict(letter=letter, weight=w, width=t, bbox=[tgts[w].bx0, tgts[w].bx1],
                    subs=[dict(closed=sb.closed, segs=[dict(kind=g.kind, pts=g.pts.round(4).tolist()) for g in sb.segs]) for sb in subs],
                    stats=st)
        (out / f"roman_{skey(letter)}_{w}.json").write_text(json.dumps(data))
    (out / f"roman_{skey(letter)}_poly.json").write_text(json.dumps(dict(letter=letter, degree=degree, K=K, coef=C.tolist(),
                                                                   s_of_T="(T-73)/48", struct=[[c, k, r] for c, k, r in struct])))
    return rows


def job(a):
    letter, degree, out = a
    try:
        return joint(letter, degree, out)
    except Exception as e:
        import traceback
        return [dict(letra=letter, peso=0, erro=f"{type(e).__name__}: {e}", tb=traceback.format_exc()[-600:])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--letters", default="acegorsvxy")
    ap.add_argument("--degree", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    out = ROOT / f"build/fit_joint_d{a.degree}"
    letters = list(a.letters.replace(",", ""))
    with Pool(min(a.jobs, len(letters))) as p:
        res = p.map(job, [(L, a.degree, str(out)) for L in letters], chunksize=1)
    rows = [r for rs in res for r in rs]
    for r in rows:
        if "erro" in r:
            print("ERRO", r["letra"], r["erro"], r.get("tb", ""))
    ok = [r for r in rows if "erro" not in r]
    if ok:
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "resumo.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(ok[0].keys()))
            w.writeheader(); w.writerows(ok)
        print("letra peso  borda_rms borda_max folga_min")
        for r in sorted(ok, key=lambda r: -r["borda_rms"])[:30]:
            print(f"{r['letra']} {r['peso']:>3}  {r['borda_rms']:>6.2f} {r['borda_max']:>7.2f} {r['folga_min']:>8.2f}")
        rm = sorted(r["borda_rms"] for r in ok)
        print(f"{len(ok)} pesos; borda_rms mediana {rm[len(rm)//2]:.2f} max {rm[-1]:.2f}")


if __name__ == "__main__":
    main()

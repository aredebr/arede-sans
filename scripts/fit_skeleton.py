#!/usr/bin/env python3
"""Ajuste de esqueletos para as 10 letras romanas que a R13 herdou de vetorização de raster.

Cada letra é um traço de largura constante T[peso]*F[letra] com terminais redondos. Um traço com
terminais e junções redondos é a vizinhança de raio h do esqueleto, então o ajuste mede direto:
  - r1: distância de cada ponto da borda desenhada ao esqueleto, menos h;
  - r2: folga do esqueleto em relação à borda (campo de distância assinado), ao menos h;
  - G1 nos nós lisos do modelo e uma regularização fraca em torno do ponto de partida.
O esqueleto parte do modelo R12 (caixa 0..1) e cada peso seguinte parte do vizinho já ajustado.

Uso: fit_skeleton.py --letters a,c,e --jobs 10
Saída: build/fit/roman_<letra>_<peso>.json e build/fit/resumo.csv
"""
import argparse, csv, json, sys, math
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from scipy.ndimage import map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.svgglyph import _subs_from_d
from arede_sans.stroker import Seg, Sub, SubPlan, stroke_sub, _turn, arcs_for, plan_subpath
from arede_sans.geom import flatten_prims
from arede_sans.reference import ref_elements, raster, fidelity_raster

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "heritage/r13/vetores/redonda"
OUT = ROOT / "build/fit"
WEIGHTS = list(range(100, 1000, 100))
T = [25, 35, 45, 57, 69, 81.4, 95, 108, 121]
F = {c: 1.0 for c in "acegor"}
F.update({c: .95 for c in "vxy"})
F.update({c: .98 for c in "sr"})
F["A"] = 1.0           # "A" = a.alt (a com haste ascendente), arquivo em vetores/alternativos
REG = 0.15            # ancoragem ao esqueleto do peso vizinho
SAMPLES = 16          # pontos do esqueleto por segmento nos resíduos
NB = 1400             # pontos da borda desenhada

# modelos R12 (normalizados, y para baixo). 'g': anel fechado + haste separada (sem retraçado)
MODEL = {
    'a': 'M .09 .18 C .30 -.035 .78 -.04 .92 .26 C .98 .37 .97 .58 .90 .75 C .78 1 .43 1.06 .17 .91 C -.04 .79 -.01 .58 .19 .50 C .39 .42 .68 .41 .92 .34',
    'c': 'M .94 .20 C .78 -.02 .55 -.02 .39 .02 C .14 .09 .025 .30 .025 .54 C .025 .83 .23 1 .49 1 C .68 1 .84 .92 .97 .78',
    'e': 'M .04 .55 C .24 .48 .67 .46 .92 .34 C .90 .15 .75 0 .51 0 C .23 0 .035 .24 .035 .52 C .035 .83 .24 1 .50 1 C .72 1 .86 .90 .96 .78',
    'g': 'M .95 .51 C .95 .18 .76 0 .49 0 C .21 0 .035 .24 .035 .51 C .035 .79 .24 1 .50 1 C .75 1 .95 .80 .95 .51 Z M .95 .51 L .95 1.00 C .95 1.27 .72 1.37 .47 1.37 Q .23 1.37 .07 1.23',
    'A': 'M .09 .18 C .30 -.035 .78 -.04 .92 .26 C .98 .37 .965 .60 .965 1.0 M .965 .72 C .95 .95 .43 1.06 .17 .91 C -.04 .79 -.01 .58 .19 .50 C .39 .42 .68 .41 .93 .34',
    'o': 'M .95 .48 C .95 .79 .75 1 .48 1 C .18 1 .035 .82 .035 .54 C .035 .24 .25 0 .52 0 C .79 0 .95 .19 .95 .48 Z',
    'r': 'M .035 1 V .46 C .035 .19 .27 0 .58 0 C .75 0 .88 .04 .98 .13',
    's': 'M .92 .16 C .76 .03 .60 0 .44 0 C .20 0 .04 .13 .04 .29 C .04 .43 .23 .48 .48 .53 C .74 .59 .96 .65 .96 .79 C .96 .92 .76 1 .49 1 C .29 1 .13 .94 .04 .83',
    'v': 'M .02 0 C .18 .36 .31 .77 .46 .97 Q .50 1.025 .54 .97 C .69 .77 .82 .36 .98 0',
    'x': 'M .02 0 C .28 .30 .68 .72 .98 1 M .98 0 C .71 .28 .28 .72 .02 1',
    'y': 'M .02 0 C .18 .36 .31 .72 .47 .90 Q .52 .98 .58 .86 M .98 0 L .44 1.17 C .35 1.36 .17 1.44 .02 1.29',
}


def skey(letter):
    """Chave de arquivo: a.alt ("A") não pode colidir com "a" em sistema de arquivos sem distinção de caixa."""
    return "aalt" if letter == "A" else letter


def svg_for(letter, w):
    if letter == "A":
        return VEC.parent / "alternativos" / str(w) / "a.alt.svg"
    return VEC / str(w) / f"U+{ord(letter):04X}.svg"


def coords(p, width, t):
    """Modelo (u,v) -> coordenadas SVG (y para baixo); topo do x-height em y=-500, base em y=0."""
    tok = p.split()
    out, i = [], 0
    while i < len(tok):
        cmd = tok[i]; i += 1
        out.append(cmd)
        if cmd == 'Z':
            continue
        n = {'M': 2, 'L': 2, 'C': 6, 'Q': 4, 'V': 1, 'H': 1}[cmd]
        for k in range(n):
            a = float(tok[i + k])
            isx = cmd == 'H' or (cmd != 'V' and k % 2 == 0)
            out.append(f"{(t / 2 + (width - t) * a if isx else -500 + t / 2 + (500 - t) * a):.4f}")
        i += n
    return ' '.join(out)


# ------------------------------------------------------------ parametrização
def pack(subs):
    """Vetor de parâmetros; nós consecutivos compartilham o mesmo parâmetro."""
    pts, struct = [], []
    for sub in subs:
        rows = []
        n = len(sub.segs)
        for i, g in enumerate(sub.segs):
            row = []
            for k, p in enumerate(g.pts):
                if k == 0 and i > 0:
                    row.append(rows[-1][-1])
                elif (k == len(g.pts) - 1 and sub.closed and i == n - 1
                      and np.allclose(p, sub.segs[0].pts[0])):
                    row.append(rows[0][0])
                else:
                    pts.append(np.array(p, float))
                    row.append(len(pts) - 1)
            rows.append(row)
        struct.append((sub.closed, [g.kind for g in sub.segs], rows))
    return np.array(pts, float).ravel(), struct


def unpack(theta, struct):
    P = theta.reshape(-1, 2)
    return [Sub([Seg(k, np.array([P[j] for j in row])) for k, row in zip(kinds, rows)], closed)
            for closed, kinds, rows in struct]


def smooth_nodes(subs, tol_deg=12.0):
    out = []
    for si, sub in enumerate(subs):
        n = len(sub.segs)
        for i in (range(n) if sub.closed else range(n - 1)):
            ta, tb = sub.segs[i].tangent(False), sub.segs[(i + 1) % n].tangent(True)
            ang = math.degrees(math.atan2(ta[0] * tb[1] - ta[1] * tb[0], float(ta @ tb)))
            if abs(ang) < tol_deg:
                out.append((si, i))
    return out


def g1_project(subs, sm):
    """Força continuidade G1 exata nos nós lisos do modelo (alinha as alças vizinhas).

    Um ângulo residual de sinal incerto num nó liso faria o traçador trocar de lado o arco da junção
    entre pesos e quebraria a compatibilidade dos mestres.
    """
    for si, i in sm:
        sub = subs[si]
        n = len(sub.segs)
        A, B = sub.segs[i], sub.segs[(i + 1) % n]
        if A.kind == 'L' and B.kind == 'L':
            continue
        dA, dB = A.pts[-1] - A.pts[-2], B.pts[1] - B.pts[0]
        la, lb = float(np.linalg.norm(dA)), float(np.linalg.norm(dB))
        if la < 1e-9 or lb < 1e-9:
            continue
        if A.kind == 'L':
            d = dA / la
        elif B.kind == 'L':
            d = dB / lb
        else:
            d = dA / la + dB / lb
            d = d / float(np.linalg.norm(d))
        if A.kind == 'C':
            A.pts[-2] = A.pts[-1] - la * d
        if B.kind == 'C':
            B.pts[1] = B.pts[0] + lb * d
    return subs


def extra_residual(letter, subs):
    """Vínculos de construção específicos: em a.alt ("A"), o traço do bojo nasce sobre o eixo da haste."""
    if letter != "A":
        return np.zeros(0)
    stem, bowl = subs[0], subs[1]
    g = stem.segs[-1]
    S = sample_seg(g, 200)
    p = bowl.segs[0].pts[0]
    x_axis = S[np.argmin(np.abs(S[:, 1] - p[1])), 0]
    return np.array([8.0 * (p[0] - x_axis)])


def model_plans(subs, fixn=4):
    plans = []
    for sub in subs:
        n = len(sub.segs)
        arcs = [arcs_for(_turn(sub.segs[k], sub.segs[(k + 1) % n])[0]) for k in range(n if sub.closed else n - 1)]
        plans.append(SubPlan(n=[fixn] * n, arcs=arcs))
    return plans


# --------------------------------------------------------------- geometria
def sample_seg(seg, n):
    """n pontos (t=0..1 inclusive) de um segmento, vetorizado."""
    t = np.linspace(0, 1, n)[:, None]
    P = seg.pts
    if seg.kind == 'L':
        return P[0] + (P[1] - P[0]) * t
    u = 1 - t
    return u ** 3 * P[0] + 3 * u ** 2 * t * P[1] + 3 * u * t ** 2 * P[2] + t ** 3 * P[3]


def skeleton_dense(subs, step=1.0):
    """Vértices densos do esqueleto com vizinhos (prev/next) respeitando pontas e fechamentos."""
    V, prv, nxt = [], [], []
    base = 0
    for sub in subs:
        pts = []
        for g in sub.segs:
            L = float(np.linalg.norm(g.pts[-1] - g.pts[0])) + float(np.linalg.norm(g.pts[1] - g.pts[0])) * (g.kind == 'C')
            m = max(8, int(L / step))
            pts.append(sample_seg(g, m)[:-1])
        pts.append(sub.segs[-1].pts[-1][None, :])
        P = np.vstack(pts)
        if sub.closed:
            P = P[:-1]
        n = len(P)
        idx = np.arange(n)
        if sub.closed:
            pv, nx = base + (idx - 1) % n, base + (idx + 1) % n
        else:
            pv, nx = base + np.maximum(idx - 1, 0), base + np.minimum(idx + 1, n - 1)
        V.append(P); prv.append(pv); nxt.append(nx)
        base += n
    return np.vstack(V), np.concatenate(prv), np.concatenate(nxt)


def dist_to_skeleton(Q, V, prv, nxt, tree):
    _, i = tree.query(Q)
    d = np.full(len(Q), np.inf)
    for j in (prv[i], nxt[i]):
        a, b = V[i], V[j]
        ab = b - a
        L2 = np.maximum((ab ** 2).sum(1), 1e-12)
        t = np.clip(((Q - a) * ab).sum(1) / L2, 0, 1)
        d = np.minimum(d, np.linalg.norm(Q - (a + t[:, None] * ab), axis=1))
    return d


def arclen_samples(loops, count):
    """count pontos distribuídos por comprimento de arco sobre todos os laços."""
    lens = [np.linalg.norm(np.diff(np.vstack([L, L[:1]]), axis=0), axis=1).sum() for L in loops]
    tot = sum(lens)
    out = []
    for L, ln in zip(loops, lens):
        m = max(8, int(round(count * ln / tot)))
        LL = np.vstack([L, L[:1]])
        c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LL, axis=0), axis=1))]
        q = np.linspace(0, c[-1], m, endpoint=False)
        out.append(np.column_stack([np.interp(q, c, LL[:, 0]), np.interp(q, c, LL[:, 1])]))
    return np.vstack(out)


class Target:
    """Desenho de referência no espaço do esqueleto (y para baixo)."""
    def __init__(self, svg, res=2.0):
        elems = ref_elements(svg)
        loops_font = [np.array(p, float) for polys, _ in elems for p in polys]
        allp = np.vstack(loops_font)
        self.bx0, self.by0, self.bx1, self.by1 = allp[:, 0].min(), allp[:, 1].min(), allp[:, 0].max(), allp[:, 1].max()
        self.res = res
        m = 6
        self.box = (self.bx0 - m, self.by0 - m, self.bx1 + m, self.by1 + m)
        mask = np.zeros((int((self.box[3] - self.box[1]) * res) + 2, int((self.box[2] - self.box[0]) * res) + 2), bool)
        for polys, rule in elems:
            mask |= raster(polys, self.box, res, rule)
        self.mask = mask
        din, dout = ndi.distance_transform_edt(mask), ndi.distance_transform_edt(~mask)
        self.sd = (np.where(mask, din - 0.5, -(dout - 0.5))) / res          # unidades; >0 dentro
        self.loops = [np.column_stack([L[:, 0], -L[:, 1]]) for L in loops_font]   # y-down
        self.B = arclen_samples(self.loops, NB)

    def sdf(self, P):
        """Distância assinada (positiva dentro) em pontos do espaço do esqueleto (y para baixo)."""
        col = (P[:, 0] - self.box[0]) * self.res
        row = (self.box[3] + P[:, 1]) * self.res        # y_font = -y_svg
        return map_coordinates(self.sd, [row, col], order=1, mode="nearest")


# -------------------------------------------------------------------- ajuste
def init_from_model(letter, tgt, t):
    subs = _subs_from_d(coords(MODEL[letter], tgt.bx1 - tgt.bx0, t), True)
    for sub in subs:
        for s in sub.segs:
            s.pts = s.pts + np.array([tgt.bx0, 0.0])
    return subs


def remap(prev_subs, prev_box, prev_t, tgt, t):
    """Leva o esqueleto de um peso para a caixa/espessura de outro (mapa linear por caixa)."""
    px0, px1 = prev_box
    sx = (tgt.bx1 - tgt.bx0 - t) / max(px1 - px0 - prev_t, 1e-6)
    sy = (500 - t) / (500 - prev_t)
    subs = []
    for sub in prev_subs:
        segs = []
        for g in sub.segs:
            P = g.pts.copy()
            P[:, 0] = tgt.bx0 + t / 2 + (P[:, 0] - px0 - prev_t / 2) * sx
            P[:, 1] = -500 + t / 2 + (P[:, 1] + 500 - prev_t / 2) * sy
            segs.append(Seg(g.kind, P))
        subs.append(Sub(segs, sub.closed))
    return subs


def fit_one(letter, weight, tgt, t, subs0, sm, plans):
    h = t / 2
    theta0, struct = pack(subs0)

    def residual(theta):
        subs = g1_project(unpack(theta, struct), sm)
        V, prv, nxt = skeleton_dense(subs)
        tree = cKDTree(V)
        r1 = (dist_to_skeleton(tgt.B, V, prv, nxt, tree) - h) / math.sqrt(len(tgt.B)) * 10
        S = np.vstack([sample_seg(g, SAMPLES) for sub in subs for g in sub.segs])
        s = tgt.sdf(S) - h
        r2 = np.where(s < 0, 3.0 * s, 0.25 * s) / math.sqrt(len(S)) * 10
        return np.concatenate([r1, r2, extra_residual(letter, subs), REG * (theta - theta0)])

    res = least_squares(residual, theta0, method="trf", loss="soft_l1", f_scale=1.0,
                        diff_step=3e-4, max_nfev=80, x_scale=50.0)
    return g1_project(unpack(res.x, struct), sm), res


def outline_contours_font(subs, h, plans_final):
    """Contornos do traço em coordenadas de fonte (y para cima), com plano próprio deste peso."""
    out = []
    for sub in subs:
        hw = [h] * (len(sub.segs) if sub.closed else len(sub.segs) + 1)
        plan = plan_subpath([sub], [hw])
        for c in stroke_sub(sub, hw, plan):
            out.append([(pr[0],) + tuple(np.array([p[0], -p[1]]) for p in pr[1:]) for pr in c])
    return out


def stats_for(letter, weight, subs, tgt, t, svg):
    V, prv, nxt = skeleton_dense(subs)
    tree = cKDTree(V)
    d = dist_to_skeleton(tgt.B, V, prv, nxt, tree) - t / 2
    S = np.vstack([sample_seg(g, 40) for sub in subs for g in sub.segs])
    clear = tgt.sdf(S) - t / 2
    fid = fidelity_raster(svg, outline_contours_font(subs, t / 2, None))
    return dict(letra=letter, peso=weight, largura=round(t, 2), borda_rms=round(float(np.sqrt(np.mean(d ** 2))), 2),
                borda_max=round(float(np.abs(d).max()), 2), folga_min=round(float(clear.min()), 2),
                xor_pct=round(float(fid["xor_pct"]), 2))


def fit_letter(letter, only=None):
    order = [500, 400, 300, 200, 100, 600, 700, 800, 900]
    solved = {}
    rows = []
    OUT.mkdir(parents=True, exist_ok=True)
    for w in order:
        t = T[w // 100 - 1] * F[letter]
        svg = svg_for(letter, w)
        tgt = Target(svg)
        if not solved:
            subs0 = init_from_model(letter, tgt, t)
            sm = smooth_nodes(subs0)
        else:
            nb = min(solved, key=lambda k: abs(k - w))
            ps, pbox, pt = solved[nb]
            subs0 = remap(ps, pbox, pt, tgt, t)
        plans = model_plans(subs0)
        subs, res = fit_one(letter, w, tgt, t, subs0, sm, plans)
        solved[w] = (subs, (tgt.bx0, tgt.bx1), t)
        st = stats_for(letter, w, subs, tgt, t, svg)
        st["nfev"] = int(res.nfev)
        rows.append(st)
        data = dict(letter=letter, weight=w, width=t, bbox=[tgt.bx0, tgt.bx1],
                    subs=[dict(closed=s.closed, segs=[dict(kind=g.kind, pts=g.pts.round(4).tolist()) for g in s.segs]) for s in subs],
                    stats=st)
        (OUT / f"roman_{skey(letter)}_{w}.json").write_text(json.dumps(data))
    return rows


def job(letter):
    try:
        return fit_letter(letter)
    except Exception as e:
        import traceback
        return [dict(letra=letter, peso=0, erro=f"{type(e).__name__}: {e}", tb=traceback.format_exc()[-600:])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--letters", default="acegorsvxy")
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    letters = list(a.letters.replace(",", ""))
    with Pool(min(a.jobs, len(letters))) as p:
        res = p.map(job, letters, chunksize=1)
    rows = [r for rs in res for r in rs]
    ok = [r for r in rows if "erro" not in r]
    for r in rows:
        if "erro" in r:
            print("ERRO", r["letra"], r["erro"], r.get("tb", ""))
    if ok:
        with open(OUT / "resumo.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(ok[0].keys()))
            w.writeheader(); w.writerows(ok)
    print("letra peso  borda_rms borda_max folga_min xor%")
    for r in sorted(ok, key=lambda r: -r["xor_pct"])[:45]:
        print(f"{r['letra']} {r['peso']:>3}  {r['borda_rms']:>6.2f} {r['borda_max']:>7.2f} {r['folga_min']:>8.2f} {r['xor_pct']:>6.2f}  nfev={r['nfev']}")
    if ok:
        xs = sorted(r["xor_pct"] for r in ok)
        print(f"{len(ok)} ajustes; xor% mediana {xs[len(xs)//2]:.2f} p90 {xs[int(len(xs)*.9)]:.2f} max {xs[-1]:.2f}")


if __name__ == "__main__":
    main()

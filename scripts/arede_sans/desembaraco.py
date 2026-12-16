"""Desembaraço de laços pequenos.

Alguns contornos traçados da R13 (t, f, j, y, g nos pesos fortes) se cruzam e formam um laço minúsculo
onde o gancho encontra a haste. Na tela isso aparece como um dente ou um furo. Aqui o laço é recolhido
no ponto de cruzamento sem mudar a quantidade de nós, de modo que os mestres continuam compatíveis:
o trecho antes do laço termina no cruzamento, os trechos de dentro viram nós no mesmo lugar e o trecho
depois começa no cruzamento.
"""
import math
import os

import numpy as np

from .geom import cubic_pt, sub_cubic

N = 16
LOG = []


def _samples(c):
    pts, ref = [], []
    for k, pr in enumerate(c):
        if pr[0] == 'L':
            a, b = np.asarray(pr[1], float), np.asarray(pr[2], float)
            for i in range(N):
                pts.append(a + (b - a) * i / N)
                ref.append((k, i / N))
        else:
            P = np.array([np.asarray(q, float) for q in pr[1:5]])
            for i in range(N):
                pts.append(cubic_pt(P, i / N))
                ref.append((k, i / N))
    return np.array(pts), ref


def _cross(a, b, c, d):
    r, s = b - a, d - c
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-12:
        return None
    q = c - a
    u = (q[0] * s[1] - q[1] * s[0]) / den
    v = (q[0] * r[1] - q[1] * r[0]) / den
    if 0 < u < 1 and 0 < v < 1:
        return u, v
    return None


def _param(ref, i, u):
    k, t0 = ref[i]
    return k, min(1.0, t0 + u / N)


def _sub(pr, t0, t1):
    if pr[0] == 'L':
        a, b = np.asarray(pr[1], float), np.asarray(pr[2], float)
        return ('L', a + (b - a) * t0, a + (b - a) * t1)
    P = np.array([np.asarray(q, float) for q in pr[1:5]])
    Q = sub_cubic(P, t0, t1)
    return ('C',) + tuple(np.asarray(q, float) for q in Q)


def _nulo(a, b, tol=1e-9):
    # o mesmo critério da escrita (build_sources.draw): diferença menor que tol nos dois eixos
    return abs(float(a[0]) - float(b[0])) < tol and abs(float(a[1]) - float(b[1])) < tol


def _with_end(pr, X):
    return pr[:-1] + (X.copy(),)


def _with_start(pr, X):
    return (pr[0], X.copy()) + pr[2:]


def _loop_once(c, T):
    pts, ref = _samples(c)
    n = len(pts)
    if n < 8:
        return None
    cands = []
    A0, B0 = pts, np.roll(pts, -1, axis=0)
    R = B0 - A0
    # todos os pares de segmentos de uma vez
    den = R[:, None, 0] * R[None, :, 1] - R[:, None, 1] * R[None, :, 0]
    Q = A0[None, :, :] - A0[:, None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        U = (Q[..., 0] * R[None, :, 1] - Q[..., 1] * R[None, :, 0]) / den
        V = (Q[..., 0] * R[:, None, 1] - Q[..., 1] * R[:, None, 0]) / den
    ok = (np.abs(den) > 1e-12) & (U > 0) & (U < 1) & (V > 0) & (V < 1)
    ok &= np.triu(np.ones((n, n), bool), 2)
    ok[0, n - 1] = False
    for i, j in zip(*np.nonzero(ok)):
        a, b = pts[i], pts[(i + 1) % n]
        if True:
            u, v = float(U[i, j]), float(V[i, j])
            # o laço é o lado mais curto entre os dois cruzamentos
            fwd = pts[i + 1:j + 1]
            bwd = np.concatenate([pts[j + 1:], pts[:i + 1]])
            per = float(np.sum(np.hypot(*np.diff(np.vstack([pts, pts[:1]]), axis=0).T)))
            for loop, a_, b_ in ((fwd, (i, u), (j, v)), (bwd, (j, v), (i, u))):
                X = a + (b - a) * u
                poly = np.vstack([X, loop, X])
                L = float(np.sum(np.hypot(*np.diff(poly, axis=0).T)))
                A = abs(float(np.sum(poly[:-1, 0] * poly[1:, 1] - poly[1:, 0] * poly[:-1, 1]))) / 2
                # nunca o contorno inteiro (uma contraforma pequena invertida não é um laço)
                if 1.0 < L < 4.0 * T and A < 0.3 * T * T and L < 0.4 * per:
                    cands.append((L, A, X, a_, b_))
    for cand in sorted(cands, key=lambda z: z[0]):
        r = _collapse(c, ref, *cand)
        if r is not None:
            return r
    return None


def _collapse(c, ref, L, A, X, a_, b_):
    (ia, ua), (ib, ub) = a_, b_
    pa, ta = _param(ref, ia, ua)
    pb, tb = _param(ref, ib, ub)
    m = len(c)
    out = list(c)
    if pa == pb:
        # laço dentro de um só trecho: encolhe o trecho entre os dois parâmetros
        lo, hi = sorted((ta, tb))
        pr = c[pa]
        if pr[0] == 'L':
            return None
        P = np.array([np.asarray(q, float) for q in pr[1:5]])
        # mantém as pontas, puxa as alças para o cruzamento
        out[pa] = ('C', P[0], X.copy(), X.copy(), P[3])
        return out, L, A
    out[pa] = _with_end(_sub(c[pa], 0.0, ta), X)
    k = (pa + 1) % m
    step = 0
    while k != pb:
        # nós de dentro do laço: no cruzamento, a um centésimo de unidade um do outro (trechos de
        # comprimento nulo seriam descartados na escrita e quebrariam a compatibilidade entre mestres)
        pr = c[k]
        if pr[0] == 'L' and _nulo(pr[1], pr[2]):
            prev = np.asarray(out[k - 1][-1], float)      # trecho já nulo em todos os mestres: continua nulo
            out[k] = ('L', prev.copy(), prev.copy())
        else:
            step += 1
            Xk = X + np.array([step * 1e-2, 0.0])
            prev = np.asarray(out[k - 1][-1], float)
            out[k] = (pr[0], prev.copy()) + tuple(Xk.copy() for _ in pr[2:])
        k = (k + 1) % m
    out[pb] = _with_start(_sub(c[pb], tb, 1.0), X)
    out[0] = _with_start(out[0], np.asarray(out[-1][-1], float))
    # a escrita descarta retas de comprimento nulo: nenhuma reta pode mudar de nula para não nula ou o contrário
    for k in range(m):
        if c[k][0] != 'L':
            continue
        z0 = _nulo(c[k][1], c[k][2])
        if z0 != _nulo(out[k][1], out[k][2]) or (not z0 and _nulo(out[k][1], out[k][2], 1e-4)):
            return None
    return out, L, A


def _tan_ini(pr):
    pts = [np.asarray(q, float) for q in pr[1:]]
    for q in pts[1:]:
        d = q - pts[0]
        n = math.hypot(*d)
        if n > 1e-6:
            return d / n
    return None


def _tan_fim(pr):
    pts = [np.asarray(q, float) for q in pr[1:]]
    for q in reversed(pts[:-1]):
        d = pts[-1] - q
        n = math.hypot(*d)
        if n > 1e-6:
            return d / n
    return None


def _area(c):
    from .geom import flatten_prims, signed_area
    return signed_area(flatten_prims(c, 8))


def _espinhos(c, T, tag, ci):
    """Espinho: o contorno entra e volta quase pelo mesmo caminho (ângulo de mais de 165 graus num nó),
    numa cunha fina e curta. A ponta vai para o meio da base da cunha e as alças vizinhas a acompanham."""
    if abs(_area(c)) < 0.5 * T * T:
        return c
    out = list(c)
    m = len(c)
    for k in range(m):
        pa, pb = out[k - 1], out[k]
        te, ts = _tan_fim(pa), _tan_ini(pb)
        if te is None or ts is None:
            continue
        if float(te @ ts) > math.cos(math.radians(165)):
            continue
        P = np.asarray(pb[1], float)
        A = np.asarray(pa[1], float)
        B = np.asarray(pb[-1], float)
        la, lb = math.hypot(*(P - A)), math.hypot(*(P - B))
        if min(la, lb) > 0.8 * T or math.hypot(*(A - B)) > 0.35 * min(la, lb):
            continue
        M = (A + B) / 2
        # a cunha: troca a ponta pelo meio da base; alças junto da ponta vão para o mesmo lugar
        if pa[0] == 'L':
            out[k - 1] = ('L', pa[1], M.copy())
        else:
            out[k - 1] = ('C', pa[1], pa[2], A + (M - A) * 2 / 3, M.copy())
        if pb[0] == 'L':
            out[k] = ('L', M.copy(), pb[2])
        else:
            out[k] = ('C', M.copy(), M + (B - M) / 3, pb[3], pb[4])
        if os.environ.get("ARDE_LOG_LACOS"):
            LOG.append(f"{tag} c{ci} espinho {tuple(np.round(P))} {la:.0f}/{lb:.0f}")
    return out


def apply(cs, T, tag=""):
    res = []
    for ci, c in enumerate(cs):
        c = _espinhos(c, T, tag, ci)
        for _ in range(6):
            r = _loop_once(c, T)
            if r is None:
                break
            c, L, A = r
            if os.environ.get("ARDE_LOG_LACOS"):
                LOG.append(f"{tag} c{ci} L={L:.1f} A={A:.1f}")
        res.append(c)
    return res

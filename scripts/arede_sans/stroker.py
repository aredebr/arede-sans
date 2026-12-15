"""Expansão analítica de traço central em contorno, com estrutura determinística.

O mesmo esqueleto (ou esqueletos de mesma estrutura) com larguras diferentes
produz sempre o mesmo número e tipo de segmentos, o que garante contornos
compatíveis para interpolação. Terminais e junções redondos, como nos SVGs R13.

Um 'Plan' fixa a estrutura (subdivisões por segmento, arcos por junção) a
partir da união dos pesos; ver plan_subpath().
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
import numpy as np
from .geom import (K, v, cubic_pt, cubic_d1, curvature, sub_cubic, unit, left_normal,
                   end_tangent, arc_cubics_n, reverse_prims)

SMOOTH_DEG = 0.6          # abaixo disto o nó é tratado como liso
TOL = 0.30                # erro máximo do offset (unidades)
N_CHOICES = (1, 2, 3, 4, 6, 8)


@dataclass
class Seg:
    kind: str             # 'L' ou 'C'
    pts: np.ndarray       # (2,2) ou (4,2)

    def start(self):
        return self.pts[0]

    def end(self):
        return self.pts[-1]

    def tangent(self, at_start):
        if self.kind == 'L':
            return unit(self.pts[1] - self.pts[0])
        return end_tangent(self.pts, at_start)


@dataclass
class Sub:
    segs: list
    closed: bool = False


@dataclass
class SubPlan:
    n: list = field(default_factory=list)       # subdivisões por segmento (só 'C')
    arcs: list = field(default_factory=list)    # por nó: 0 liso, 1 ou 2 arcos


# ---------------------------------------------------------------- offset
def _hermite(Q, d0, d1):
    """Cúbica de Hermite do offset de Q com distância sinalizada linear d0->d1."""
    T0 = end_tangent(Q, True)
    T1 = end_tangent(Q, False)
    N0, N1 = left_normal(T0), left_normal(T1)
    O0 = Q[0] + d0 * N0
    O3 = Q[3] + d1 * N1
    dd = d1 - d0
    D0 = cubic_d1(Q, 0.0)
    D1 = cubic_d1(Q, 1.0)
    k0 = curvature(Q, 0.0)
    k1 = curvature(Q, 1.0)
    Op0 = D0 * (1 - d0 * k0) + dd * N0
    Op1 = D1 * (1 - d1 * k1) + dd * N1
    return np.array([O0, O0 + Op0 / 3, O3 - Op1 / 3, O3])


def _true_offset(Q, d0, d1, t):
    T = unit(cubic_d1(Q, t))
    if np.linalg.norm(T) < 1e-9:
        T = end_tangent(Q, t < 0.5)
    return cubic_pt(Q, t) + (d0 + (d1 - d0) * t) * left_normal(T)


def _piece_error(Q, d0, d1):
    H = _hermite(Q, d0, d1)
    e = 0.0
    for t in (0.15, 0.3, 0.5, 0.7, 0.85):
        e = max(e, float(np.linalg.norm(cubic_pt(H, t) - _true_offset(Q, d0, d1, t))))
    return e


def required_n(P, h0, h1, tol=TOL):
    for n in N_CHOICES:
        ok = True
        for i in range(n):
            Q = sub_cubic(P, i / n, (i + 1) / n)
            a0 = h0 + (h1 - h0) * i / n
            a1 = h0 + (h1 - h0) * (i + 1) / n
            for s in (1, -1):
                if _piece_error(Q, s * a0, s * a1) > tol:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return n
    return N_CHOICES[-1]


def offset_seg(seg, h0, h1, s, n):
    """Primitivas do offset (lado s=±1) de um segmento, com n subdivisões."""
    if seg.kind == 'L':
        p0, p1 = seg.pts
        N = left_normal(unit(p1 - p0))
        return [('L', p0 + s * h0 * N, p1 + s * h1 * N)]
    out = []
    for i in range(n):
        Q = sub_cubic(seg.pts, i / n, (i + 1) / n)
        a0 = h0 + (h1 - h0) * i / n
        a1 = h0 + (h1 - h0) * (i + 1) / n
        H = _hermite(Q, s * a0, s * a1)
        out.append(('C', H[0], H[1], H[2], H[3]))
    return out


# ------------------------------------------------------------------ joins
def _turn(segA, segB):
    Ta = segA.tangent(False)
    Tb = segB.tangent(True)
    cross = Ta[0] * Tb[1] - Ta[1] * Tb[0]
    dot = float(np.dot(Ta, Tb))
    return math.atan2(cross, dot), Ta, Tb


def arcs_for(angle):
    deg = abs(math.degrees(angle))
    if deg < SMOOTH_DEG:
        return 0
    return 1 if deg <= 100 else 2


def join_prims(segA, segB, node, h, s, m):
    """Junção no nó entre segA e segB para o lado s. m = arcos (≥1)."""
    ang, Ta, Tb = _turn(segA, segB)
    Na, Nb = left_normal(Ta), left_normal(Tb)
    EA = node + s * h * Na
    SB = node + s * h * Nb
    cross_sign = 1 if ang > 0 else -1
    if s * cross_sign < 0 or abs(ang) < 1e-9:      # lado externo: arco
        a0 = math.atan2(s * Na[1], s * Na[0])
        prims = []
        cur = EA
        for c1, c2, p in arc_cubics_n(node, h, a0, a0 + ang, m):
            prims.append(('C', cur, c1, c2, p))
            cur = p
        prims[-1] = ('C', prims[-1][1], prims[-1][2], prims[-1][3], SB)
        return prims
    return [('L', EA, node), ('L', node, SB)]     # lado interno: via pivô


def _cap_prims(node, T, h, s_from, m=2):
    """Terminal redondo: semicírculo de node+s_from*h*N até node-s_from*h*N passando por +T."""
    N = left_normal(T)
    a0 = math.atan2(s_from * N[1], s_from * N[0])
    mid = math.atan2(T[1], T[0])
    # varredura de ±π que passa pela direção T
    def passes(sw):
        a = a0 + sw / 2
        return math.cos(a - mid)
    sw = math.pi if passes(math.pi) > passes(-math.pi) else -math.pi
    prims = []
    cur = node + s_from * h * N
    for c1, c2, p in arc_cubics_n(node, h, a0, a0 + sw, m):
        prims.append(('C', cur, c1, c2, p))
        cur = p
    return prims


# ------------------------------------------------------------------- plan
def plan_subpath(subs, hws):
    """subs: lista de Sub (um por peso, mesma estrutura); hws: lista de listas de
    meia-largura por nó. Retorna SubPlan comum."""
    nseg = len(subs[0].segs)
    closed = subs[0].closed
    nn = nseg if closed else nseg - 1
    plan = SubPlan(n=[1] * nseg, arcs=[0] * max(nn, 0))
    for sub, hw in zip(subs, hws):
        for i, seg in enumerate(sub.segs):
            if seg.kind == 'C':
                j = (i + 1) % len(hw)
                plan.n[i] = max(plan.n[i], required_n(seg.pts, hw[i], hw[j]))
        for k in range(nn):
            A = sub.segs[k]
            B = sub.segs[(k + 1) % nseg]
            ang, _, _ = _turn(A, B)
            plan.arcs[k] = max(plan.arcs[k], arcs_for(ang))
    return plan


# ----------------------------------------------------------------- stroke
def _side(sub, hw, s, plan):
    """Primitivas contínuas do lado s percorrendo o esqueleto em ordem."""
    segs = sub.segs
    nseg = len(segs)
    prims = []
    for i, seg in enumerate(segs):
        j = (i + 1) % len(hw)
        prims += offset_seg(seg, hw[i], hw[j], s, plan.n[i])
        has_join = i < nseg - 1 or sub.closed
        if has_join:
            B = segs[(i + 1) % nseg]
            m = plan.arcs[i]
            node = seg.end()
            if m == 0:   # nó liso: fecha a pequena folga movendo o início do próximo
                continue
            prims += join_prims(seg, B, node, hw[j], s, m)
    return prims


def _chain(prims):
    """Garante continuidade: cada primitiva começa onde a anterior terminou."""
    out = []
    for pr in prims:
        if out:
            last = out[-1][-1]
            if pr[0] == 'L':
                pr = ('L', last, pr[2])
            else:
                pr = ('C', last, pr[2], pr[3], pr[4])
        out.append(pr)
    return out


def stroke_sub(sub, hw, plan):
    """Contornos (listas de primitivas) do traço de um subpath."""
    segs = sub.segs
    total = sum(float(np.linalg.norm(s.pts[-1] - s.pts[0])) for s in segs)
    if total < 1e-6 and not sub.closed:
        c = segs[0].pts[0]
        h = hw[0]
        pr = []
        cur = c + v(h, 0)
        for c1, c2, p in arc_cubics_n(c, h, 0.0, 2 * math.pi, 4):
            pr.append(('C', cur, c1, c2, p))
            cur = p
        return [pr]
    A = _chain(_side(sub, hw, +1, plan))
    B = _chain(_side(sub, hw, -1, plan))
    if sub.closed:
        loopA = _close(A)
        loopB = _close(reverse_prims(B))
        return [loopA, loopB]
    last = segs[-1]
    first = segs[0]
    capE = _cap_prims(last.end(), last.tangent(False), hw[-1], +1)
    capS = _cap_prims(first.start(), -first.tangent(True), hw[0], +1)
    Brev = reverse_prims(B)
    contour = _chain(A + capE + Brev + capS)
    return [_close(contour)]


def _close(prims):
    prims = _chain(prims)
    start = prims[0][1]
    end = prims[-1][-1]
    if np.linalg.norm(start - end) > 1e-6:
        prims.append(('L', end, start))
    else:
        pr = prims[-1]
        prims[-1] = ('L', pr[1], start) if pr[0] == 'L' else ('C', pr[1], pr[2], pr[3], start)
    return prims

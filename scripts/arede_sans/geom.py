"""Geometria de Béziers usada pelo stroker e pelos ajustes (unidades de desenho)."""
from __future__ import annotations
import math
import numpy as np

K = 0.5522847498307936  # círculo por 4 cúbicas


def v(x, y):
    return np.array([x, y], dtype=float)


def cubic_pt(p, t):
    mt = 1 - t
    return mt**3 * p[0] + 3 * mt**2 * t * p[1] + 3 * mt * t**2 * p[2] + t**3 * p[3]


def cubic_d1(p, t):
    mt = 1 - t
    return 3 * (mt**2 * (p[1] - p[0]) + 2 * mt * t * (p[2] - p[1]) + t**2 * (p[3] - p[2]))


def cubic_d2(p, t):
    mt = 1 - t
    return 6 * (mt * (p[2] - 2 * p[1] + p[0]) + t * (p[3] - 2 * p[2] + p[1]))


def blossom(p, u, w, z):
    """Blossom de uma cúbica (de Casteljau com parâmetros distintos por nível)."""
    a = [(1 - u) * p[i] + u * p[i + 1] for i in range(3)]
    b = [(1 - w) * a[i] + w * a[i + 1] for i in range(2)]
    return (1 - z) * b[0] + z * b[1]


def sub_cubic(p, t0, t1):
    return np.array([blossom(p, t0, t0, t0), blossom(p, t0, t0, t1),
                     blossom(p, t0, t1, t1), blossom(p, t1, t1, t1)])


def unit(a):
    n = np.linalg.norm(a)
    return a / n if n > 1e-12 else a * 0


def left_normal(t):
    """Normal 'lado A': rotação de +90° do vetor tangente."""
    return np.array([-t[1], t[0]])


def end_tangent(p, at_start):
    """Tangente unitária no início/fim de uma cúbica, tolerante a alças nulas."""
    if at_start:
        for q in (p[1] - p[0], p[2] - p[0], p[3] - p[0]):
            if np.linalg.norm(q) > 1e-9:
                return unit(q)
    else:
        for q in (p[3] - p[2], p[3] - p[1], p[3] - p[0]):
            if np.linalg.norm(q) > 1e-9:
                return unit(q)
    return v(1, 0)


def curvature(p, t):
    d1 = cubic_d1(p, t)
    d2 = cubic_d2(p, t)
    s = np.linalg.norm(d1)
    if s < 1e-9:
        return 0.0
    return (d1[0] * d2[1] - d1[1] * d2[0]) / s**3


def arc_cubics_n(center, r, a0, a1, n):
    """Arco de círculo de a0 a a1 (radianos, com sinal) em n cúbicas.
    Retorna lista de (c1, c2, p) a partir do ponto em a0."""
    sweep = a1 - a0
    out = []
    for i in range(n):
        s = a0 + sweep * i / n
        e = a0 + sweep * (i + 1) / n
        k = 4 / 3 * math.tan((e - s) / 4)
        ps = center + r * v(math.cos(s), math.sin(s))
        pe = center + r * v(math.cos(e), math.sin(e))
        ts = r * v(-math.sin(s), math.cos(s))
        te = r * v(-math.sin(e), math.cos(e))
        out.append((ps + k * ts, pe - k * te, pe))
    return out


def signed_area(points):
    x = points[:, 0]
    y = points[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def flatten_prims(prims, n=12):
    """Lista de primitivas ('L',p0,p1) / ('C',p0,c1,c2,p1) para polilinha."""
    pts = []
    for pr in prims:
        if pr[0] == 'L':
            pts.append(pr[1])
        else:
            P = np.array(pr[1:5])
            for i in range(n):
                pts.append(cubic_pt(P, i / n))
    return np.array(pts)


def reverse_prims(prims):
    out = []
    for pr in reversed(prims):
        if pr[0] == 'L':
            out.append(('L', pr[2], pr[1]))
        else:
            out.append(('C', pr[4], pr[3], pr[2], pr[1]))
    return out

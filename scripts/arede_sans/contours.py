"""Operações sobre contornos em primitivas ('L', p0, p1) / ('C', p0, p1, p2, p3)."""
import numpy as np

from .geom import flatten_prims, K


def pts(contours, n=24):
    """Pontos densos (amostrados) de todos os contornos; vazio se não houver."""
    if not contours:
        return np.zeros((0, 2))
    return np.vstack([np.asarray(flatten_prims(c, n), float) for c in contours])


def bbox(contours, n=24):
    p = pts(contours, n)
    if len(p) == 0:
        return None
    return float(p[:, 0].min()), float(p[:, 1].min()), float(p[:, 0].max()), float(p[:, 1].max())


def translate(contours, dx=0.0, dy=0.0):
    t = np.array([dx, dy], float)
    return [[(p[0],) + tuple(np.asarray(q, float) + t for q in p[1:]) for p in c] for c in contours]


def ellipse(cx, cy, rx, ry, ccw=True):
    """Elipse em 4 arcos cúbicos; sentido anti-horário se ccw (contorno externo em y para cima)."""
    kx, ky = K * rx, K * ry
    P = [np.array([cx + rx, cy]), np.array([cx, cy + ry]), np.array([cx - rx, cy]), np.array([cx, cy - ry])]
    D = [np.array([0, ky]), np.array([-kx, 0]), np.array([0, -ky]), np.array([kx, 0])]
    segs = []
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        segs.append(("C", a, a + D[i], b - D[(i + 1) % 4], b))
    if ccw:
        return segs
    # horário: percurso inverso
    out = []
    for s in reversed(segs):
        out.append(("C", s[4], s[3], s[2], s[1]))
    return out


def rect(x0, y0, x1, y1, ccw=True):
    a, b, c, d = (np.array(p, float) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
    pts_ = [a, b, c, d] if ccw else [a, d, c, b]
    return [("L", pts_[i], pts_[(i + 1) % 4]) for i in range(4)]

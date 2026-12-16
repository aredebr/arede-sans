"""Encontros e contraformas (experimento 4), ativados por P["enc"] (dicionário):

  rel   alívio dos encontros: onde a tinta, medida pela normal, fica mais grossa que o traço (cunha da
        virilha do m, ramificação do h, ligação da barra do e e do ə, bojo do b/d/p/q na haste), o
        contorno recua uma fração do excesso. Pontas de haste (tinta longa pela normal) não mudam.
  m     acréscimo relativo de largura do m (contraformas mais próximas das do n), com o traço compensado.
  h     o arco do h passa a ter a largura do arco do n (1 = igual ao n).

As letras recebem o mesmo tratamento no romano e no itálico (no itálico, no desenho desinclinado).
"""
import math

import numpy as np

from . import optica


def params():
    return optica.P.get("enc") or {}


def thickness(contours, T, kmax=3.4, step=0.125):
    """Espessura da tinta pela normal em cada nó (em unidades de T; kmax se não sair da tinta)."""
    E = optica._edges(contours)
    ks = np.arange(step, kmax + 1e-9, step)
    out = []
    for c in contours:
        n = len(c)
        if not n:
            out.append(np.zeros(0))
            continue
        Q = []
        for i in range(n):
            tin, tout = optica._end_tan(c[i - 1]), optica._start_tan(c[i])
            nm = optica._unit(optica._left(tin) + optica._left(tout))
            if nm is None:
                nm = optica._left(tout)
            p = np.asarray(c[i][1], float)
            Q += [p + nm * k * T for k in ks]
        ins = optica.inside(E, np.array(Q)).reshape(n, len(ks))
        th = np.full(n, kmax)
        for i in range(n):
            o = np.nonzero(~ins[i])[0]
            if len(o):
                th[i] = ks[o[0]]
        out.append(th)
    return out


def relief(contours, T, rel, skip=()):
    """Recuo (positivo = para dentro da tinta) por nó nos encontros."""
    th = thickness(contours, T)
    R = []
    for ci, t_ in enumerate(th):
        if ci in skip or not len(t_):
            R.append(np.zeros(len(t_)))
            continue
        ex = np.clip(t_ - 1.2, 0.0, 1.4)                           # excesso sobre o traço (em T)
        fade = np.clip((3.1 - t_) / 0.6, 0.0, 1.0)                  # tinta longa (ponta de haste): nada
        r = rel * ex * fade * T
        r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4.0           # suaviza ao longo do contorno
        R.append(np.minimum(r, 0.45 * T))
    return R


def _xscale(cs, f, x0, t, T, only_right=False):
    """Escala horizontal (desinclinada) por f a partir de x0, com o traço compensado."""
    def F(A):
        B = A.copy()
        xd = B[:, 0] - t * B[:, 1]
        if only_right:
            m = xd > x0
            xd[m] = x0 + (xd[m] - x0) * f
        else:
            xd = x0 + (xd - x0) * f
        B[:, 0] = xd + t * B[:, 1]
        return B
    new = optica.map_contours(cs, F)

    def dfun(nx, ny, x, y, ci, pj):
        xd = x - t * y
        ff = f if (not only_right or xd > x0 + 0.5 * T) else 1.0
        return T * (math.hypot(ff * nx, ny) - 1.0) / 2.0
    return optica.offset(new, dfun)


def _xs(cs, t):
    return [float(q[0]) - t * float(q[1]) for c in cs for pr in c for q in pr[1:]]


def _stem_right(cs, t, y):
    """Borda direita (desinclinada) da primeira haste na altura y."""
    from .geom import flatten_prims
    xs = []
    for c in cs:
        P_ = np.asarray(flatten_prims(c, 24), float)
        a, b = P_[:-1], P_[1:]
        m = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (a[:, 1] != b[:, 1])
        tt = (y - a[m, 1]) / (b[m, 1] - a[m, 1])
        xs += list(a[m, 0] + tt * (b[m, 0] - a[m, 0]) - t * y)
    xs = sorted(xs)
    return xs[1] if len(xs) >= 2 else (xs[0] if xs else 0.0)


def prepare(rec, masters, style, t):
    """Relação de largura n/h por mestre, medida antes das transformações."""
    p = params()
    if not p or "n" not in rec or "h" not in rec:
        return
    ratio = p.setdefault("_nh", {})
    for mi, w in enumerate(masters):
        xn, xh_ = _xs(rec["n"]["contours"][mi], t), _xs(rec["h"]["contours"][mi], t)
        ratio[(style, w)] = (max(xn) - min(xn) - T_of(w)) / (max(xh_) - min(xh_) - T_of(w))


def T_of(w):
    return optica.T_STROKE[w]


def hook():
    p = params()
    if not p:
        return None

    def f(name, ch, style, w, cs, T, t):
        """Devolve (contornos, mapa de x para as marcas ou None)."""
        if name == "m" and p.get("m"):
            xs = _xs(cs, t)
            x0, fac = (min(xs) + max(xs)) / 2, 1.0 + p["m"]
            return _xscale(cs, fac, x0, t, T), (lambda x, y: x0 + t * y + (x - t * y - x0) * fac)
        if name in ("h", "hbar") and p.get("h") and (style, w) in p.get("_nh", {}):
            x0 = _stem_right(cs, t, 0.25 * optica.xh())
            fac = 1.0 + p["h"] * (p["_nh"][(style, w)] - 1.0)
            # a marca acompanha o centro do arco (o que fica à direita da haste)
            return (_xscale(cs, fac, x0, t, T, only_right=True),
                    lambda x, y: x if x - t * y <= x0 else x0 + t * y + (x - t * y - x0) * fac)
        return cs, None
    return f

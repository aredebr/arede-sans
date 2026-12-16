"""Operadores ópticos paramétricos da Arede Sans.

Sem ARDE_EXP o build usa a referência (REFERENCIA, hoje a 0.004, aprovada pelo Marcel em 2026-12-16). Com
ARDE_EXP=c0003 sai a 0.003 e com ARDE_EXP=v0002 nenhum operador age e a 0.002 sai idêntica bit a bit.

Parâmetros (dicionário; experimentos nomeados em EXPERIMENTS, combináveis com '+' em ARDE_EXP,
ou JSON livre em ARDE_EXP_JSON, que tem precedência):
  xh       altura-x alvo (0.002: 500). A minúscula cresce por k = xh/500 em altura; ascendentes
           e descendentes voltam ao comprimento original encurtando só o trecho reto da haste.
  wx       quanto da largura acompanha o crescimento (1 = largura cresce k, 0.5 = metade, 0 = mantém).
  sq       superelipse dos bojos (0 = círculo/elipse da R13; 0.03 = ombros 3% mais cheios na diagonal).
  ct       contraste: fração em que os traços horizontais afinam (0.08 = horizontais com 92% da haste).
  dens     acréscimo de haste no peso 400 (unidades); 100 e 900 ficam iguais, os demais mestres seguem
           uma curva suave (ver density_delta).
  enc      intervenções de encontros e contraformas (dicionário; ver encontros.py).

O traço é compensado por um deslocamento de contorno ao longo da normal (offset), calculado em cada
ponto pela direção do traço: escalas anisotrópicas, contraste e densidade viram um único offset.
"""
import json
import math
import os
import unicodedata

import numpy as np

from .geom import flatten_prims, signed_area

XH0 = 500.0
T_STROKE = dict(zip(range(100, 1000, 100), [25, 35, 45, 57, 69, 81.4, 95, 108, 121]))

# Referência (build padrão, sem ARDE_EXP): a 0.004, aprovada pelo Marcel em 2026-12-16.
# ARDE_EXP=c0003 reproduz a 0.003; ARDE_EXP=v0002 reproduz a 0.002 bit a bit (nenhum operador ativo).
REFERENCIA = "c0004"

EXPERIMENTS = {
    "v0002": {},
    # E1 altura-x (540) com as três relações de largura
    "xh540_w100": dict(xh=540, wx=1.0),
    "xh540_w50": dict(xh=540, wx=0.5),
    "xh540_w0": dict(xh=540, wx=0.0, sq_xh=0.04),
    "xh520_w50": dict(xh=520, wx=0.5), "xh560_w50": dict(xh=560, wx=0.5),
    "xh540_w0p": dict(xh=540, wx=0.0),
    # E2 geometria óptica
    "sq2": dict(sq=0.02), "sq4": dict(sq=0.04),
    "ov6": dict(ov=6.0), "ov9": dict(ov=9.0),
    # E4 encontros e contraformas
    "rel": dict(enc=dict(rel=0.25)), "rel40": dict(enc=dict(rel=0.4)),
    "mh": dict(enc=dict(m=0.06, h=1.0)),
    "enc": dict(enc=dict(rel=0.3, m=0.06, h=1.0)),
    # candidata 0.003: o que mostrou mérito, combinado
    "c0003": dict(xh=540, wx=0.5, dens=7.0, ov=6.0, enc=dict(m=0.06, h=1.0), version=3),
    # 0.004: pesos fortes (experimentos sobre a 0.003)
    "p_haste": dict(pesados=dict(T={700: 106, 900: 144})),
    "p_largura": dict(pesados=dict(T={700: 106, 900: 144}, wx={700: 0.02, 900: 0.04})),
    "p_terminal": dict(pesados=dict(cap=2.8)),
    "p_abertura": dict(pesados=dict(ap=0.22)),
    "p_r800": dict(pesados=dict(fonte={700: 800})),
    "p_r800x": dict(pesados=dict(fonte={700: 800, 900: ["ext", 900, 700, 0.6]})),
    "p_b1": dict(pesados=dict(fonte={700: 800, 900: ["ext", 900, 700, 0.6]}, cap=2.6, ap=0.2)),
    "p_b2": dict(pesados=dict(fonte={700: 800, 900: ["ext", 900, 700, 0.6]}, wx={900: 0.025}, cap=2.6, ap=0.2)),
    "p_b3": dict(pesados=dict(fonte={700: 800, 900: ["ext", 900, 700, 0.6]}, cap=2.6)),
    "laco": dict(laco=1),
    "alinha": dict(alinha=1),
    "barras": dict(barras=1),
    "extras": dict(extras=1),
    "matematica": dict(matematica=1),
    "numerais": dict(numerais=1),
    # candidata 0.004: a 0.003 + pesos fortes (700 <- R13 800, 900 extrapolado, pontas retas mais quadradas)
    # + correções (laços e espinhos, alinhamento vertical, barras do ħ/đ/₫/ð e do f itálico, ŀ Ŀ ⁰ ₀,
    # largura única dos sinais matemáticos, margens do 1 proporcional)
    "c0004": dict(xh=540, wx=0.5, dens=7.0, ov=6.0, enc=dict(m=0.06, h=1.0),
                  pesados=dict(fonte={700: 800, 900: ["ext", 900, 700, 0.6]}, cap=2.6),
                  laco=1, alinha=1, barras=1, extras=1, matematica=1, numerais=1, fillers_eixo=1, major=1, version=0),
    "p_todos": dict(pesados=dict(T={700: 106, 900: 144}, wx={700: 0.02, 900: 0.04}, cap=2.8, ap=0.22)),
    "ct6": dict(ct=0.06), "ct10": dict(ct=0.10),
    # E3 densidade
    "dens4": dict(dens=4.0), "dens7": dict(dens=7.0),
}

# letras com encontro de arco ou bojo com haste (alívio dos encontros); as de terminal livre (a, e, s, c, g)
# ficam de fora: nelas a medida pela normal confunde terminal com encontro
RELIEF_LETTERS = set("mnhrbdpqu")

# pontuação alinhada à altura-x: cada contorno sobe com o seu centro (y' = k*y_centro)
XH_PUNCT = {0x2D, 0xAD, 0x2010, 0x2011, 0x2013, 0x2014, 0xB7, 0x2022, 0xAB, 0xBB, 0x2039, 0x203A, 0x3A, 0x3B}


def load_params():
    js = os.environ.get("ARDE_EXP_JSON")
    if js:
        return json.loads(js)
    p = {}
    for n in filter(None, (os.environ.get("ARDE_EXP") or REFERENCIA).split("+")):
        p.update(EXPERIMENTS[n])
    return p


P = load_params()


def xh():
    return float(P.get("xh", XH0))


# ---------------------------------------------------------------- geometria básica
def _pts_of(prim):
    return list(prim[1:])


def map_contours(contours, fn):
    """Aplica fn (array Nx2 -> Nx2) a todos os pontos (on e off) de todas as primitivas."""
    out = []
    for c in contours:
        nc = []
        for p in c:
            q = fn(np.array([np.asarray(v, float) for v in p[1:]]))
            nc.append((p[0],) + tuple(q[i] for i in range(len(q))))
        out.append(nc)
    return out


def _unit(v):
    n = float(np.hypot(v[0], v[1]))
    return v / n if n > 1e-9 else None


def _start_tan(p):
    pts = p[1:]
    for q in pts[1:]:
        u = _unit(np.asarray(q, float) - np.asarray(pts[0], float))
        if u is not None:
            return u
    return np.array([1.0, 0.0])


def _end_tan(p):
    pts = p[1:]
    for q in reversed(pts[:-1]):
        u = _unit(np.asarray(pts[-1], float) - np.asarray(q, float))
        if u is not None:
            return u
    return np.array([1.0, 0.0])


def _left(t):
    return np.array([-t[1], t[0]])


def _curv(p, at_start):
    """Curvatura com sinal na ponta de uma cúbica (positiva quando vira à esquerda)."""
    P0, P1, P2, P3 = (np.asarray(v, float) for v in p[1:])
    if at_start:
        d1, d2 = 3 * (P1 - P0), 6 * (P2 - 2 * P1 + P0)
    else:
        d1, d2 = 3 * (P3 - P2), 6 * (P3 - 2 * P2 + P1)
    s = float(np.hypot(*d1))
    if s < 1e-6:
        return 0.0
    return float(d1[0] * d2[1] - d1[1] * d2[0]) / s**3


def offset(contours, dfun, skip=()):
    """Desloca cada contorno para dentro da tinta em d = dfun(nx, ny, x, y) (positivo afina, negativo engorda).

    A tinta fica à esquerda do percurso (externos anti-horários, contraformas horárias). Nós suaves andam
    pela normal média; cantos resolvem os dois lados (meia-esquadria). As alças acompanham o nó e são
    reescaladas pela curvatura (raio r vira r - d), o que mantém arcos como arcos.
    """
    out = []
    for ci, c in enumerate(contours):
        if ci in skip or not c:
            out.append(c)
            continue
        n = len(c)
        V, D = [], []
        for i in range(n):
            prev, cur = c[i - 1], c[i]
            p = np.asarray(cur[1], float)
            tin, tout = _end_tan(prev), _start_tan(cur)
            nin, nout = _left(tin), _left(tout)
            if float(np.dot(tin, tout)) > math.cos(math.radians(8)):
                nm = _unit(nin + nout)
                if nm is None:
                    nm = nout
                d = dfun(nm[0], nm[1], p[0], p[1], ci, i)
                v = d * nm
            else:
                din, dout = dfun(nin[0], nin[1], p[0], p[1], ci, i), dfun(nout[0], nout[1], p[0], p[1], ci, i)
                A = np.array([nin, nout])
                if abs(np.linalg.det(A)) > 0.05:
                    v = np.linalg.solve(A, np.array([din, dout]))
                    lim = 3.0 * max(abs(din), abs(dout))
                    nv = float(np.hypot(*v))
                    if nv > lim > 0:
                        v = v * lim / nv
                else:
                    v = 0.5 * (din * nin + dout * nout)
            V.append(v)
            D.append(v)
        # retas de comprimento zero (o desenho as pula) ficam com comprimento zero: as duas pontas andam juntas
        for i, pr in enumerate(c):
            if pr[0] == "L" and float(np.hypot(*(np.asarray(pr[2], float) - np.asarray(pr[1], float)))) < 1e-9:
                V[(i + 1) % n] = V[i]
        nc = []
        for i, pr in enumerate(c):
            v0, v1 = V[i], V[(i + 1) % n]
            if pr[0] == "L":
                nc.append(("L", np.asarray(pr[1], float) + v0, np.asarray(pr[2], float) + v1))
            else:
                P0, P1, P2, P3 = (np.asarray(q, float) for q in pr[1:])
                t0, t1 = _start_tan(pr), _end_tan(pr)
                d0 = float(np.dot(v0, _left(t0)))
                d1 = float(np.dot(v1, _left(t1)))
                s0 = min(1.5, max(0.5, 1.0 - d0 * _curv(pr, True)))
                s1 = min(1.5, max(0.5, 1.0 - d1 * _curv(pr, False)))
                Q0, Q3 = P0 + v0, P3 + v1
                nc.append(("C", Q0, Q0 + (P1 - P0) * s0, Q3 + (P2 - P3) * s1, Q3))
        out.append(nc)
    return out


def area(c):
    return signed_area(flatten_prims(c, 12))


def cbbox(c):
    P_ = np.asarray(flatten_prims(c, 12), float)
    return P_[:, 0].min(), P_[:, 1].min(), P_[:, 0].max(), P_[:, 1].max()


def _edges(contours):
    segs = []
    for c in contours:
        P_ = np.asarray(flatten_prims(c, 10), float)
        segs.append(np.stack([P_[:-1], P_[1:]], axis=1))
    return np.concatenate(segs) if segs else np.zeros((0, 2, 2))


def inside(E, Q):
    """Regra não-nula: Q (Mx2) dentro da tinta das arestas E (Nx2x2)?"""
    a, b = E[None, :, 0, :], E[None, :, 1, :]
    q = Q[:, None, :]
    up = (a[..., 1] <= q[..., 1]) & (b[..., 1] > q[..., 1])
    dn = (a[..., 1] > q[..., 1]) & (b[..., 1] <= q[..., 1])
    cross = (b[..., 0] - a[..., 0]) * (q[..., 1] - a[..., 1]) - (q[..., 0] - a[..., 0]) * (b[..., 1] - a[..., 1])
    wn = np.sum(up & (cross > 0), axis=1) - np.sum(dn & (cross < 0), axis=1)
    return wn != 0


def stroke_weight(contours, T):
    """Peso por nó (0..1) do contraste. 1 no lado de um traço horizontal: para dentro, pela normal, a tinta
    acaba em cerca de um traço, ou, ao longo da tangente, a tinta continua (canto de braço, como no E).
    0 na ponta arredondada de uma haste vertical (a tinta continua pela normal e não pela tangente).
    Os pesos são suavizados ao longo do contorno para não criar degraus."""
    E = _edges(contours)
    W = []
    for c in contours:
        n = len(c)
        if not n:
            W.append([])
            continue
        Q = []
        for i in range(n):
            tin, tout = _end_tan(c[i - 1]), _start_tan(c[i])
            nm = _unit(_left(tin) + _left(tout))
            if nm is None:
                nm = _left(tout)
            tg = np.array([nm[1], -nm[0]])
            p = np.asarray(c[i][1], float)
            q0 = p + nm * 0.3 * T
            Q += [p + nm * 1.35 * T, p + nm * 1.7 * T, q0 + tg * 1.6 * T, q0 - tg * 1.6 * T]
        ins = inside(E, np.array(Q)).reshape(n, 4)
        w = np.array([1.0 if not a else (0.5 if not b else 0.0) for a, b in ins[:, :2]])
        w = np.maximum(w, (ins[:, 2] | ins[:, 3]).astype(float))
        ws = (np.roll(w, 1) + 2 * w + np.roll(w, -1)) / 4.0
        W.append(list(ws))
    return W


def is_dot(c, T):
    x0, y0, x1, y1 = cbbox(c)
    w, h = x1 - x0, y1 - y0
    return w < 1.9 * T and h < 1.9 * T and abs(w - h) < 0.2 * max(w, h) and area(c) > 0


def is_filler(c, T):
    return abs(area(c)) < 0.05 * T * T


# ---------------------------------------------------------------- classes de glifo
def char_of(r, name_to_cp):
    if r.get("cp") is not None:
        return chr(r["cp"])
    base = r["name"].split(".")[0].split("_")[0]
    cp = name_to_cp.get(base)
    return chr(cp) if cp is not None else None


def is_lower(ch):
    return ch is not None and unicodedata.category(ch) == "Ll"


# ---------------------------------------------------------------- altura-x
def xh_params():
    k = xh() / XH0
    sx = 1.0 + P.get("wx", 1.0) * (k - 1.0)
    return k, sx


def spacing_factor():
    """Margens das minúsculas e entrepalavra: crescem com a escala horizontal e, um pouco, com a vertical."""
    if "xh" not in P:
        return float(P.get("sp", 1.0))
    k, sx = xh_params()
    return sx * (k / sx) ** 0.35 * float(P.get("sp", 1.0))


def _deslant(A, t):
    B = A.copy()
    B[:, 0] = A[:, 0] - t * A[:, 1]
    return B


def _reslant(A, t):
    B = A.copy()
    B[:, 0] = A[:, 0] + t * A[:, 1]
    return B


def _all_y(contours):
    return np.array([float(q[1]) for c in contours for p in c for q in p[1:]])


def _find_gap(contours, lo, hi, need):
    """Maior faixa (a, b) dentro de (lo, hi) sem nenhum ponto e atravessada só por retas (haste)."""
    ys = sorted(set(round(y, 3) for y in _all_y(contours) if lo < y < hi))
    edges = [lo] + ys + [hi]
    cands = []
    for a, b in zip(edges[:-1], edges[1:]):
        if b - a <= need:
            continue
        ok = True
        for c in contours:
            for p in c:
                yy = [float(q[1]) for q in p[1:]]
                if min(yy) < b - 0.5 and max(yy) > a + 0.5 and p[0] != "L":
                    ok = False
                    break
            if not ok:
                break
        if ok:
            cands.append((b - a, a, b))
    return max(cands) if cands else None


def _ink_center(contours, y, T):
    """Centro (x) da corrida de tinta de largura mais próxima de T na altura y (contornos desinclinados);
    None se houver mais de uma haste nessa altura (ligaduras: o gancho reduz só na vertical)."""
    xs = []
    for c in contours:
        P_ = np.asarray(flatten_prims(c, 24), float)
        a, b = P_[:-1], P_[1:]
        m = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (a[:, 1] != b[:, 1])
        tt = (y - a[m, 1]) / (b[m, 1] - a[m, 1])
        xs += list(a[m, 0] + tt * (b[m, 0] - a[m, 0]))
    xs = sorted(xs)
    runs = [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
    if len(runs) != 1:
        return None
    r = min(runs, key=lambda q: abs((q[1] - q[0]) - T))
    return (r[0] + r[1]) / 2


def _smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def xh_glyph(contours, T, t, asc, desc, log, name, force=None):
    """Minúscula: escala (sx, k) no desenho desinclinado; pingos sobem; ascendente e descendente voltam
    ao comprimento original, encurtando o trecho reto da haste ou, sem trecho reto, reduzindo o gancho
    (f, g, y, j...) a partir da altura-x ou da linha de base.

    Devolve (contornos, tipos por contorno, jacobianos por nó) para a compensação do traço."""
    k, sx = xh_params()
    dlt = xh() - XH0
    # a linha média do traço é que cresce: pivô em T/2, escala (xh - T) / (500 - T); assim, com o traço
    # devolvido à espessura T, a base fica em 0 e o topo em xh em todos os pesos
    piv = T / 2.0
    ky = (xh() - T) / (XH0 - T)
    D = [map_contours([c], lambda A: _deslant(A, t))[0] for c in contours]
    if force and force.get("kinds"):
        kinds = list(force["kinds"])
    else:
        kinds = []
        for c in contours:
            x0, y0, x1, y1 = cbbox(c)
            kinds.append("dot" if y0 >= XH0 + 30 else "body")

    def scale(A):
        B = A.copy()
        B[:, 0] *= sx
        B[:, 1] = piv + (B[:, 1] - piv) * ky
        return B
    S = [map_contours([c], scale)[0] for c, kd in zip(D, kinds) if kd == "body"]
    adj = []
    if S:
        ys0 = _all_y([c for c, kd in zip(D, kinds) if kd == "body"])
        top0, bot0 = ys0.max(), ys0.min()
        ys = _all_y(S)
        top, bot = ys.max(), ys.min()
        # alvos: ascendente cheia volta ao topo original; ascendente curta (t) sobe metade do ganho da
        # altura-x, para manter a proporção acima da barra; descendente volta ao comprimento original.
        # A compensação do traço (feita depois) recua as pontas em T(ky-1)/2: já descontada aqui.
        comp = T * (ky - 1.0) / 2.0
        short = force.get("short") if force and "short" in force else top0 < asc - 15
        tgt_up = top0 + 0.5 * dlt if short else top0
        if top0 > XH0 + 100 and top > tgt_up + 1:
            need = top - comp - tgt_up
            g = _find_gap(S, xh() + 20, top - 20, need + 6)
            if force and force.get("up") == "zone":
                g = None
            if g is not None:
                cut = (g[1] + g[2]) / 2
                adj.append(("shift_up", cut, need))
            else:
                # o gancho começa acima de tudo o que pertence à zona da altura-x (no ħ o arco passa da altura-x)
                tops = [max(float(q[1]) for p_ in c for q in p_[1:]) for c in S]
                yj = max([xh()] + [tp + 1.0 for tp in tops if tp < xh() + 100])
                xj = _ink_center(S, yj + 2, T)
                if force and not force.get("rup", True):
                    xj = None
                # no trecho reduzido a espessura também é compensada: a borda final cai no alvo
                s_ = (tgt_up - yj - T / 2) / (top - yj - T * ky / 2)
                adj.append(("zone_up", yj, xj, s_))
                log.append(f"xh: {name} sem trecho reto na ascendente: gancho reduzido a {s_:.2f}")
        if bot0 < -100:
            need = bot0 - comp - bot
            g = _find_gap(S, bot + 20, -20, need + 6)
            if force and force.get("dn") == "zone":
                g = None
            if g is not None:
                cut = (g[1] + g[2]) / 2
                adj.append(("shift_dn", cut, need))
            else:
                yj = 0.0
                xj = _ink_center(S, yj - 2, T)
                if force and not force.get("rdn", True):
                    xj = None
                s_ = (bot0 - yj + T / 2) / (bot - yj + T * ky / 2)
                adj.append(("zone_dn", yj, xj, s_))
                log.append(f"xh: {name} sem trecho reto na descendente: gancho reduzido a {s_:.2f}")

    def F_body(A):
        B = scale(_deslant(A, t))
        for a_ in adj:
            if a_[0] == "shift_up":
                m = B[:, 1] > a_[1]
                B[m, 1] -= a_[2]
            elif a_[0] == "shift_dn":
                m = B[:, 1] < a_[1]
                B[m, 1] += a_[2]
            else:
                kind, yj, xj, s_ = a_
                up = kind == "zone_up"
                m = B[:, 1] > yj if up else B[:, 1] < yj
                if xj is not None:
                    h = np.abs(B[m, 1] - yj)
                    ramp = _smooth01(h / (1.5 * T))
                    B[m, 0] = xj + (B[m, 0] - xj) * (1.0 - (1.0 - s_) * ramp)
                B[m, 1] = yj + (B[m, 1] - yj) * s_
        return _reslant(B, t)

    def F_dot_for(c):
        x0, y0, x1, y1 = cbbox(c)
        cx = (x0 + x1) / 2 - t * (y0 + y1) / 2
        dx, dy = (sx - 1.0) * cx, 0.75 * dlt

        def F(A):
            B = A.copy()
            B[:, 0] += dx + t * dy
            B[:, 1] += dy
            return B
        return F

    out, jac = [], []
    h = 0.25
    for c, kd in zip(contours, kinds):
        F = F_body if kd == "body" else F_dot_for(c)
        out += map_contours([c], F)
        nodes = np.array([np.asarray(p[1], float) for p in c])
        ex, ey = np.array([h, 0.0]), np.array([0.0, h])
        Jx = (F(nodes + ex) - F(nodes - ex)) / (2 * h)
        Jy = (F(nodes + ey) - F(nodes - ey)) / (2 * h)
        jac.append([np.array([[Jx[i, 0], Jy[i, 0]], [Jx[i, 1], Jy[i, 1]]]) for i in range(len(nodes))])
    info = {"F": F_body, "top0": XH0, "dtop": dlt}
    if S:
        info["top0"] = float(top0)
        info["dtop"] = float(tgt_up - top0) if top0 > XH0 + 100 else dlt
    for a_ in adj:
        side = "up" if a_[0].endswith("_up") else "dn"
        info[side] = "zone" if a_[0].startswith("zone") else "shift"
        if a_[0].startswith("zone"):
            info["r" + side] = a_[2] is not None
    return out, kinds, jac, info


def mark_map(t, info):
    """Posição nova de um ponto de encaixe de marca sobre a minúscula transformada (info de xh_glyph).

    Abaixo da base: igual. Até a altura-x: as bordas externas vão de 0..500 para 0..xh. Entre a altura-x e o
    topo de uma ascendente (caron do ď, ponto do ŀ): a própria transformação do corpo. Acima do topo: a folga
    até a marca se mantém, e a marca anda o que o topo andou (xh - 500 nas minúsculas da altura-x; zero nas
    ascendentes cheias, como no ĺ e no ĥ; metade do ganho no t)."""
    k, sx = xh_params()
    top0, dtop, F = info["top0"], info["dtop"], info["F"]

    def f(x, y):
        if XH0 < y <= top0:
            q = F(np.array([[x, y]], float))[0]
            return float(q[0]), float(q[1])
        xd = (x - t * y) * sx
        if y <= 0:
            y2 = y
        elif y <= XH0:
            y2 = y * xh() / XH0
        else:
            y2 = y + dtop
        return xd + t * y2, y2
    return f


# ---------------------------------------------------------------- densidade
def T_master(w):
    """Traço do mestre w: o da R13 ou, nos pesos fortes remapeados, o do desenho que o substitui."""
    src = ((P.get("pesados") or {}).get("fonte") or {}).get(w)
    if src is None:
        return T_STROKE[w]
    if isinstance(src, (int, float)):
        return T_STROKE[int(src)]
    _, b, r_, k = src
    return T_STROKE[b] + k * (T_STROKE[b] - T_STROKE[r_])


def peso_fonte(w):
    """Peso da R13 mais próximo do desenho do mestre w (para o que vem de raster, como o anel do №)."""
    src = ((P.get("pesados") or {}).get("fonte") or {}).get(w)
    if src is None:
        return w
    return int(src) if isinstance(src, (int, float)) else src[1]


def remap(style, fname, E, masters):
    """Pesos fortes: o mestre w pode vir de outro peso da R13 (ex.: 700 <- 800) ou de uma extrapolação
    linear entre dois pesos (900 + k (900 - 700)), sempre ponto a ponto (estrutura idêntica entre pesos)."""
    src = (P.get("pesados") or {}).get("fonte")
    if not src or not any(w in src for w in masters):
        return E
    import pickle
    from pathlib import Path
    g9 = Path(__file__).resolve().parent.parent.parent / "build/gen9" / style / fname
    if not g9.exists():
        raise SystemExit(f"faltam os 9 pesos da R13 ({g9}); rode: python scripts/gen_stage1.py --todos")
    E9 = pickle.loads(g9.read_bytes())
    ALL = list(range(100, 1000, 100))
    out = []
    for el, el9 in zip(E, E9):
        if el is None or el9 is None:
            out.append(el)
            continue
        new = list(el)
        for mi, w in enumerate(masters):
            s = src.get(w)
            if s is None:
                continue
            if isinstance(s, (int, float)):
                new[mi] = el9[ALL.index(int(s))]
            else:
                _, b, r_, k = s
                A, B = el9[ALL.index(b)], el9[ALL.index(r_)]
                new[mi] = _extrapola(A, B, k, T_STROKE[b], f"{style}/{fname}@{w}")
        out.append(new)
    return out


EXTRAP_LOG = []
ALINHA_LOG = []
LINHAS_BASE = (-190.0, 0.0)
LINHAS_TOPO = (500.0, 700.0)
ALINHA_CATS = {"Lu", "Ll", "Lt", "Lo", "Nd", "Sc", "Po"}


def alinha(style, tag, per, masters, t, cat=None):
    """Alinhamento vertical dos glifos que a R13 desenhou com o traço centrado nas linhas.

    Na R13, letras como ħ, đ, ð, ß, æ, ł, Ø, Þ, π e boa parte dos sinais (#, %, &, @, §, moedas, ?, !)
    crescem para fora das linhas de alinhamento conforme o peso: no Thin ficam alguns pontos para dentro
    e no Black passam 30 a 45 unidades abaixo da linha de base e acima da altura das maiúsculas.
    Aqui a borda de baixo e a de cima ficam, em todos os pesos, onde estão na Regular (ou na linha, se a
    Regular passa a até 8 unidades dela), como nas outras letras da R13; a faixa de cada
    borda (1,2 traço) se desloca inteira, de modo que a espessura dos traços horizontais não muda, e o
    meio acompanha com uma transição suave. No itálico o deslocamento segue a inclinação.
    """
    def bbox(mi):
        ys = [float(q[1]) for c in per[mi] for pr in c for q in pr[1:]]
        return (min(ys), max(ys)) if ys else None

    b0, b1 = bbox(0), bbox(len(masters) - 1)
    m4 = masters.index(400) if 400 in masters else len(masters) // 2
    b4 = bbox(m4)
    if b0 is None or b1 is None or b4 is None:
        return per
    alvo_b = alvo_t = None
    db, dt = b1[0] - b0[0], b1[1] - b0[1]
    # a borda fica onde está na Regular (o desenho aprovado); se a Regular passa a até 8 unidades da
    # linha, vai para a linha
    if db < -15:
        for L in LINHAS_BASE:
            if L - 30 <= b4[0] <= L + 16:
                alvo_b = L if abs(b4[0] - L) <= 8 else b4[0]
    if dt > 15:
        for L in LINHAS_TOPO:
            if L - 16 <= b4[1] <= L + 30:
                alvo_t = L if abs(b4[1] - L) <= 8 else b4[1]
    # só uma borda alinhável: vale apenas se a outra não cresce (senão o glifo seria achatado)
    if alvo_b is None and alvo_t is not None and db < -8:
        alvo_t = None
    if alvo_t is None and alvo_b is not None and dt > 8:
        alvo_b = None
    if cat == "Sm" and (alvo_b is None or alvo_t is None):
        return per
    if alvo_b is None and alvo_t is None:
        return per
    out = list(per)
    for mi, w in enumerate(masters):
        yb, yt = bbox(mi)
        T = T_master(w)
        sb = (alvo_b - yb) if alvo_b is not None else 0.0
        st = (alvo_t - yt) if alvo_t is not None else 0.0
        lo, hi = yb + 1.2 * T, yt - 1.2 * T
        if hi <= lo:
            lo = hi = (yb + yt) / 2

        def sh(y, sb=sb, st=st, lo=lo, hi=hi):
            if y <= lo:
                return sb
            if y >= hi:
                return st
            u = (y - lo) / (hi - lo)
            u = u * u * (3 - 2 * u)
            return sb + (st - sb) * u

        def mv(q):
            q = np.asarray(q, float)
            d = sh(float(q[1]))
            return np.array([q[0] + t * d, q[1] + d])

        out[mi] = [[(pr[0],) + tuple(mv(q) for q in pr[1:]) for pr in c] for c in per[mi]]
        if mi == len(masters) - 1:
            ALINHA_LOG.append(f"{style}/{tag} base->{alvo_b} topo->{alvo_t} ({sb:+.0f},{st:+.0f} no {w})")
    return out


def _extrapola(A, B, k, T, tag=""):
    """A + k (A - B), com uma salvaguarda: nenhuma contraforma pode se inverter nem encolher demais
    (para menos de 80% nos sinais pequenos, de 50% nos demais), senão o grau, os triângulos vazados e os
    enchimentos de canto fechariam. Se isso acontece, o glifo usa um k menor (até 0, o próprio peso da R13)."""
    def ext(kk):
        return [[(pa[0],) + tuple(np.asarray(qa, float) + kk * (np.asarray(qa, float) - np.asarray(qb, float))
                                  for qa, qb in zip(pa[1:], pb[1:])) for pa, pb in zip(ca, cb)]
                for ca, cb in zip(A, B)]

    def area(c):
        return signed_area(flatten_prims(c, 8)) if c else 0.0

    a0 = [area(c) for c in A]
    big = max([abs(a) for a in a0] or [0.0])
    lim = 0.8 if big < 100000 else 0.5      # sinais pequenos (grau, triângulos) toleram menos
    for kk in (k, k * 0.75, k * 0.5, k * 0.25, 0.0):
        cs = ext(kk)
        ok = True
        for c, a in zip(cs, a0):
            a1 = area(c)
            if a == 0:
                continue
            if a1 * a <= 0:
                ok = False
            elif abs(a) < big * 0.6 and abs(a1) < lim * abs(a) and abs(a) > 0.3 * T * T:
                ok = False
        if ok:
            if kk != k:
                EXTRAP_LOG.append(f"{tag} k={kk:.2f}")
            return cs
    return ext(0.0)


def density_delta(w):
    """Acréscimo de haste no mestre w: dens em 400, zero em 100 e 900, curva suave entre eles. Nos pesos
    fortes (P["pesados"]["T"]) a haste alvo do mestre substitui a curva."""
    tg = (P.get("pesados") or {}).get("T", {})
    if w in ((P.get("pesados") or {}).get("fonte") or {}):
        return 0.0                                   # o desenho remapeado já tem o traço do peso
    if w in tg:
        return float(tg[w]) - T_STROKE[w]
    d = float(P.get("dens", 0.0))
    if not d:
        return 0.0
    if w <= 400:
        return d * math.sin(math.pi / 2 * (w - 100) / 300)
    return d * math.cos(math.pi / 2 * (w - 400) / 500)


# ---------------------------------------------------------------- aplicação
def active():
    return bool(P)


def apply(style, rec, masters, slant, name_to_cp, log, extra=None):
    """Transforma os glifos planos de rec (antes das métricas). extra: hooks por letra (encontros)."""
    if not P:
        return
    t = slant
    asc = 700.0 if style == "redonda" else 678.0
    from . import superelipse, encontros
    if P.get("alinha"):
        for name, r in rec.items():
            ch_ = char_of(r, name_to_cp)
            cat_ = unicodedata.category(ch_) if ch_ else None
            if r["kind"] == "flat" and cat_ in ALINHA_CATS | {"Sm"}:
                r["contours"] = alinha(style, name, r["contours"], masters, t, cat_)
    encontros.prepare(rec, masters, style, t)
    enc = P.get("enc") or {}
    for name, r in rec.items():
        if r["kind"] not in ("flat", "mark"):
            continue
        ch = char_of(r, name_to_cp)
        cps = r.get("cp")
        new = []
        r.setdefault("optica", {})
        for mi, w in enumerate(masters):
            T = T_master(w)
            cs = r["contours"][mi]
            sx_l, k_l = 1.0, 1.0
            kinds, jac = None, None
            if "xh" in P and r["kind"] == "flat" and is_lower(ch):
                if mi == 0:
                    # o mesmo método (encurtar a haste ou reduzir o gancho) em todos os mestres
                    # pingos e sinais soltos: decididos no mestre mais leve (o mesmo contorno em todos os pesos)
                    kinds0 = [("dot" if cbbox(c)[1] >= XH0 + 30 else "body") for c in r["contours"][0]]
                    infos = [xh_glyph(r["contours"][j], T_master(ww), t, asc, -190.0, [], name, {"kinds": kinds0})[3]
                             for j, ww in enumerate(masters)]
                    # ascendente curta (t) ou cheia: decidido no mestre 400
                    c4 = r["contours"][masters.index(400) if 400 in masters else 0]
                    top4 = max([cbbox(c)[3] for c, kd in zip(c4, kinds0) if kd == "body"] or [0.0])
                    force = {"kinds": kinds0, "short": bool(top4 < asc - 15)}
                    for side in ("up", "dn"):
                        if any(i_.get(side) == "zone" for i_ in infos):
                            force[side] = "zone"
                            force["r" + side] = all(i_.get("r" + side, False) for i_ in infos if i_.get(side) == "zone") and \
                                all(i_.get(side) == "zone" for i_ in infos)
                cs, kinds, jac, xinfo = xh_glyph(cs, T, t, asc, -190.0, log if mi == 0 else [], f"{style}/{name}", force)
                k_l, sx_l = xh_params()
                r["optica"].setdefault("mark_maps", [None] * len(masters))[mi] = mark_map(t, xinfo)
            elif "xh" in P and cps in XH_PUNCT:
                k = xh() / XH0
                nc = []
                for c in cs:
                    x0, y0, x1, y1 = cbbox(c)
                    dy = (k - 1.0) * max(0.0, (y0 + y1) / 2)
                    nc.append([(p[0],) + tuple(np.asarray(q, float) + np.array([t * dy, dy]) for q in p[1:]) for p in c])
                cs = nc
            # superelipse dos bojos (sq global; sq_xh só nas minúsculas da altura-x preservada)
            sq = float(P.get("sq", 0.0)) + (float(P.get("sq_xh", 0.0)) * (k_l - 1.0) / 0.08 if k_l != 1.0 else 0.0)
            if sq and r["kind"] == "flat":
                cs = superelipse.apply(cs, sq, T, t)
            ov = float(P.get("ov", 0.0))
            if ov and r["kind"] == "flat" and ch is not None:
                from . import overshoot
                if is_lower(ch):
                    ys_ = _all_y(cs)
                    # antes da compensação do traço, as bordas da minúscula escalada passam das linhas em T(ky-1)/2
                    ex_ = T * ((xh() - T) / (XH0 - T) - 1.0) / 2.0 if "xh" in P else 0.0
                    lines = [(xh() + ex_, 1), (-ex_, -1)]
                    if ys_.max() > xh() + 100:
                        lines.append((float(ys_.max()), 1))      # gancho da ascendente (f)
                    if ys_.min() < -100:
                        lines.append((float(ys_.min()), -1))     # gancho da descendente (g, j, y)
                    cs = overshoot.apply(cs, ov, T, t, lines)
                elif unicodedata.category(ch) == "Lu" or ch.isdigit():
                    cs = overshoot.apply(cs, ov * 1.3, T, t, [(700.0, 1), (0.0, -1)])
            if extra is not None and r["kind"] == "flat":
                cs, xmap = extra(name, ch, style, w, cs, T, t)
                if xmap is not None:
                    xmaps = r["optica"].setdefault("xmaps", [None] * len(masters))
                    xmaps[mi] = xmap
            # pesos fortes: a linha média alarga (contraformas mais abertas), o traço é compensado
            pes = P.get("pesados") or {}
            fw = 1.0 + float(pes.get("wx", {}).get(w, 0.0)) if r["kind"] == "flat" else 1.0
            if fw != 1.0:
                def Fx(A, fw=fw):
                    B = A.copy()
                    xd = B[:, 0] - t * B[:, 1]
                    B[:, 0] = xd * fw + t * B[:, 1]
                    return B
                cs = map_contours(cs, Fx)
                Jw = np.array([[fw, t * (1.0 - fw)], [0.0, 1.0]])
                jac = [[Jw.copy() for _ in c] for c in cs] if jac is None else [[Jw @ J for J in row] for row in jac]
                xmaps = r["optica"].setdefault("xmaps", [None] * len(masters))
                prev = xmaps[mi]
                xmaps[mi] = (lambda x, y, prev=prev, fw=fw: ((prev(x, y) if prev else x) - t * y) * fw + t * y)
            # um só offset: compensação da escala + contraste + densidade
            ct = float(P.get("ct", 0.0)) * max(0.0, (w - 100) / 800.0) ** P.get("ct_exp", 1.0)
            dd = density_delta(w)
            Teff = T + dd
            dots = {i for i, c in enumerate(cs) if is_dot(c, T)}
            fill = {i for i, c in enumerate(cs) if is_filler(c, T)}
            if kinds is not None:
                dots |= {i for i, kd in enumerate(kinds) if kd == "dot"}

            def dfun_dot(nx, ny, x, y, ci, pj, dd=dd):
                return -dd / 2.0

            # peso de "lado de traço": contraste e densidade não mexem nas pontas das hastes, que ficam nas
            # linhas de alinhamento (como nos mestres da R13, em que a ponta engrossa para dentro)
            sw = stroke_weight(cs, T) if (ct or dd) else None
            rl = None
            if enc.get("rel") and r["kind"] == "flat" and ch is not None and ch in RELIEF_LETTERS:
                rl = encontros.relief(cs, T, float(enc["rel"]), skip=dots | fill)

            # linhas de alinhamento: perto delas a densidade cresce só para dentro (a borda externa fica na
            # linha, como nos mestres da R13); no resto, metade para cada lado
            tops, bots = [], []
            if dd and ch is not None and r["kind"] == "flat":
                if is_lower(ch):
                    ys_ = _all_y(cs)
                    tops, bots = [xh(), asc], [0.0] + ([float(ys_.min())] if ys_.min() < -100 else [])
                elif unicodedata.category(ch) == "Lu" or ch.isdigit():
                    tops, bots = [700.0], [0.0]

            def dens_factor(ny, y, T=T, tops=tops, bots=bots):
                for L in tops:
                    if L - 1.6 * T <= y <= L + 12:
                        return 1.0 + ((-1.0 if ny < 0 else 1.0)) * ny * ny
                for L in bots:
                    if L - 12 <= y <= L + 1.6 * T:
                        return 1.0 + ((-1.0 if ny > 0 else 1.0)) * ny * ny
                return 1.0

            def dfun(nx, ny, x, y, ci, pj, jac=jac, T=T, ct=ct, dd=dd, Teff=Teff, sw=sw, rl=rl):
                d = float(rl[ci][pj]) if rl is not None else 0.0
                if jac is not None:
                    J = jac[ci][pj]
                    v = J.T @ np.array([nx, ny])     # espessura nova = T * |J^T n|
                    d += T * (math.hypot(v[0], v[1]) - 1.0) / 2.0
                if ct:                               # só nos lados de traço (não nas pontas das hastes)
                    d += ct * Teff / 2.0 * ny * ny * sw[ci][pj]
                if dd:
                    d -= dd / 2.0 * (sw[ci][pj] if sw is not None else 1.0) * dens_factor(ny, y)
                return d

            if any((jac is not None, ct, dd, rl is not None)):
                body = offset(cs, dfun, skip=dots | fill)
                body = offset(body, dfun_dot, skip=set(range(len(cs))) - dots)
                # enchimentos (cantos internos) seguem o deslocamento do ponto mais próximo do resto
                if fill:
                    body = (_follow_fillers_eixo if P.get("fillers_eixo") else _follow_fillers)(cs, body, fill)
                cs = body
            if pes and r["kind"] == "flat" and (pes.get("cap") or pes.get("ap")):
                from . import pesados
                cs = pesados.apply(cs, T + dd, w, t, ch, pes)
            if P.get("laco") and r["kind"] == "flat":
                from . import desembaraco
                cs = desembaraco.apply(cs, T + dd, f"{style}/{name}@{w}")
            new.append([_close(c) for c in cs])
        r["contours"] = new
    if P.get("barras"):
        barras(style, rec, masters, t)
        if style == "italico":
            barra_f_italica(rec, masters, t)
    if os.environ.get("ARDE_LOG_LACOS"):
        from . import desembaraco
        with open(os.environ["ARDE_LOG_LACOS"], "a") as fh:
            fh.write("\n".join(desembaraco.LOG + EXTRAP_LOG + ALINHA_LOG + BARRAS_LOG) + "\n")
        desembaraco.LOG.clear()
        EXTRAP_LOG.clear()
        ALINHA_LOG.clear()
        BARRAS_LOG.clear()


# barra -> glifo cuja parte de cima a barra não pode encostar (arco do n, bojo do o)
BARRAS = {"hbar": "n", "dcroat": "o", "dong": "o", "eth": "o"}
BARRAS_LOG = []


def barras(style, rec, masters, t):
    """Barras do ħ, đ, ₫ e ð: nos pesos fortes a barra encostava no arco (ou no bojo) e deixava um
    furinho entre os dois, que vira mancha. A barra sobe até ficar a 0,35 traço do arco e, se não couber
    abaixo do topo da haste, afina (até 62% da espessura); as pontas redondas acompanham. Nos pesos em que
    já há folga, nada muda."""
    for name, refn in BARRAS.items():
        r, ref = rec.get(name), rec.get(refn)
        if r is None or ref is None:
            continue
        for mi, w in enumerate(masters):
            if w <= 400:
                continue                     # leves e centrais: como estão
            cs = r["contours"][mi]
            Te = T_master(w) + density_delta(w)

            def dsl(c):
                return np.array([[float(q[0]) - t * float(q[1]), float(q[1])] for pr in c for q in pr[1:]])

            cand = []
            for ci, c in enumerate(cs):
                A = dsl(c)
                h = A[:, 1].max() - A[:, 1].min()
                if len(c) <= 10 and A[:, 1].min() > 300 and h < 2.2 * Te:
                    cand.append((A[:, 1].mean(), ci))
            if not cand:
                continue
            ci = max(cand)[1]
            bar = dsl(cs[ci])
            outros = np.vstack([dsl(c) for k, c in enumerate(cs) if k != ci])
            ya = max(float(np.max(dsl(c)[:, 1])) for c in ref["contours"][mi])
            yb, yt = float(bar[:, 1].min()), float(bar[:, 1].max())
            tb = yt - yb
            clr = 0.35 * Te
            if yb >= ya + clr:
                continue
            lim = float(outros[:, 1].max()) - 0.3 * Te
            nb = ya + clr
            tb2 = max(min(tb, lim - nb), 0.62 * tb)
            nb = min(nb, lim - tb2)
            if nb <= yb:
                continue
            s = tb2 / tb
            xl, xr = float(bar[:, 0].min()) + tb / 2, float(bar[:, 0].max()) - tb / 2

            def mv(q, nb=nb, yb=yb, s=s, xl=xl, xr=xr):
                x, y = float(q[0]) - t * float(q[1]), float(q[1])
                y2 = nb + (y - yb) * s
                if x < xl:
                    x = xl - (xl - x) * s
                elif x > xr:
                    x = xr + (x - xr) * s
                return np.array([x + t * y2, y2])

            cs = list(cs)
            cs[ci] = [(pr[0],) + tuple(mv(q) for q in pr[1:]) for pr in cs[ci]]
            r["contours"][mi] = cs
            BARRAS_LOG.append(f"{style}/{name}@{w} barra {yb:.0f}-{yt:.0f} -> {nb:.0f}-{nb + tb2:.0f} (arco {ya:.0f})")



def barra_f_italica(rec, masters, t):
    """f itálico nos pesos fortes: a ponta do gancho descia até encostar no fim da barra e fechava um
    furinho. A parte da barra à direita da haste encurta (até 35%) até a ponta ficar a 0,3 traço dela."""
    from .geom import flatten_prims
    for name in ("f",):
        r = rec.get(name)
        if r is None:
            continue
        for mi, w in enumerate(masters):
            if w <= 400:
                continue
            cs = r["contours"][mi]
            if len(cs) < 2:
                continue
            Te = T_master(w) + density_delta(w)

            def dsl(P):
                P = np.asarray(P, float).copy()
                P[:, 0] = P[:, 0] - t * P[:, 1]
                return P

            corpo = dsl(flatten_prims(cs[0], 16))
            barra = dsl(flatten_prims(cs[1], 16))
            bt, bb_ = float(barra[:, 1].max()), float(barra[:, 1].min())
            abaixo = corpo[(corpo[:, 1] < bb_ - 5) & (corpo[:, 1] > bb_ - 200)]
            if not len(abaixo):
                continue
            haste_d = float(abaixo[:, 0].max())          # borda direita da haste logo abaixo da barra
            gancho = corpo[(corpo[:, 1] > bb_) & (corpo[:, 0] > haste_d + 0.3 * Te)]
            if not len(gancho):
                continue
            clr = 0.3 * Te
            esc = None
            for k in np.linspace(1.0, 0.65, 15):
                B = barra.copy()
                m_ = B[:, 0] > haste_d
                B[m_, 0] = haste_d + (B[m_, 0] - haste_d) * k
                d = np.min(np.hypot(*(B[:, None, :] - gancho[None, :, :]).transpose(2, 0, 1)))
                if d >= clr:
                    esc = k
                    break
            if esc is None:
                esc = 0.65
            if esc >= 0.999:
                continue

            def mv(q, k=esc, hd=haste_d):
                x, y = float(q[0]), float(q[1])
                xd = x - t * y
                if xd > hd:
                    xd = hd + (xd - hd) * k
                return np.array([xd + t * y, y])

            cs = list(cs)
            cs[1] = [(pr[0],) + tuple(mv(q) for q in pr[1:]) for pr in cs[1]]
            r["contours"][mi] = cs
            BARRAS_LOG.append(f"italico/{name}@{w} barra encurtada à direita: {esc:.2f}")




def _close(c):
    """Fecha o contorno exatamente quando a ponta final cai a menos de 0,05 un do início."""
    if not c:
        return c
    a, b = np.asarray(c[0][1], float), np.asarray(c[-1][-1], float)
    if 0 < float(np.hypot(*(a - b))) < 0.05:
        last = c[-1]
        c = c[:-1] + [last[:-1] + (a.copy(),)]
    return c


def _follow_fillers_eixo(old, new, fill):
    """Enchimentos de canto interno (filetes) acompanham os dois traços que os formam: o deslocamento em x
    vem do nó mais próximo cuja normal é horizontal (haste) e o em y do mais próximo de normal vertical (braço)."""
    on, nn, hor = [], [], []
    for i, (co, cn) in enumerate(zip(old, new)):
        if i in fill:
            continue
        for j, (po, pn) in enumerate(zip(co, cn)):
            on.append(np.asarray(po[1], float))
            nn.append(np.asarray(pn[1], float))
            tg = _start_tan(po) + _end_tan(co[j - 1])
            hor.append(abs(tg[1]) > abs(tg[0]))      # tangente vertical => normal horizontal
    on, nn, hor = np.array(on), np.array(nn), np.array(hor)
    out = list(new)
    for i in fill:
        c = old[i]
        cen = np.mean([np.asarray(p[1], float) for p in c], axis=0)
        d = np.hypot(*(on - cen).T)
        v = np.zeros(2)
        for mask, axis in ((hor, 0), (~hor, 1)):
            if mask.any():
                j = np.nonzero(mask)[0][int(np.argmin(d[mask]))]
                v[axis] = nn[j][axis] - on[j][axis]
        out[i] = [(p[0],) + tuple(np.asarray(q, float) + v for q in p[1:]) for p in c]
    return out


def _follow_fillers(old, new, fill):
    """Enchimentos acompanham o nó mais próximo do resto do contorno (o comportamento da 0.003; a 0.004 usa
    _follow_fillers_eixo, que separa os dois eixos)."""
    ref_old = np.array([np.asarray(p[1], float) for i, c in enumerate(old) if i not in fill for p in c])
    ref_new = np.array([np.asarray(p[1], float) for i, c in enumerate(new) if i not in fill for p in c])
    out = list(new)
    for i in fill:
        c = old[i]
        cen = np.mean([np.asarray(p[1], float) for p in c], axis=0)
        j = int(np.argmin(np.hypot(*(ref_old - cen).T)))
        v = ref_new[j] - ref_old[j]
        out[i] = [(p[0],) + tuple(np.asarray(q, float) + v for q in p[1:]) for p in c]
    return out

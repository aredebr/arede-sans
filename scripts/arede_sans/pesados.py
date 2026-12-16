"""Pesos fortes (0.004): terminais menos arredondados e contraformas mais abertas nos pesos pesados.

Os terminais da R13 são arredondados (semicírculo; nos pesos pesados, meia elipse achatada). Aqui:

- terminal: cada ponta de haste reta visível (arco de raio próximo de meio traço, virando cerca de 180°,
  entre dois lados retos) vira uma superelipse no seu próprio eixo: o ápice e os lados ficam onde estão,
  os ombros enchem. Expoente 2 = R13; cresce de 500 (nada) até o 900. Pontas de curva (c, e, s, ə) ficam
  como na R13: a deformação nelas cria degraus.
- abertura: pontas diagonais (as dos terminais de c, e, s, ə, g, r, f, j, t, y, C, G, S, J, 2, 3, 5, 6, 9)
  recuam ao longo do próprio traço, abrindo a contraforma; também a partir de 500.

Pontas escondidas sob outro traço (braços do E sob a haste, por exemplo) não mudam. Tudo é feito no
desenho desinclinado e as cúbicas são refeitas com a tangente preservada (superelipse.deform).
"""
import math

import numpy as np

from . import optica, superelipse


def _samples(c):
    out = []
    for k, p in enumerate(c):
        if p[0] != "C":
            continue
        P0, P1, P2, P3 = (np.asarray(q, float) for q in p[1:])
        for s in np.linspace(0.1, 0.9, 5):
            u = 1 - s
            pt = u**3 * P0 + 3 * u * u * s * P1 + 3 * u * s * s * P2 + s**3 * P3
            d1 = 3 * u * u * (P1 - P0) + 6 * u * s * (P2 - P1) + 3 * s * s * (P3 - P2)
            d2 = 6 * u * (P2 - 2 * P1 + P0) + 6 * s * (P3 - 2 * P2 + P1)
            sp = math.hypot(*d1)
            if sp < 1e-6:
                continue
            kv = (d1[0] * d2[1] - d1[1] * d2[0]) / sp**3
            out.append((k, pt, d1 / sp, kv))
    return out


def caps(contours, T):
    """Pontas de traço: [(centro, eixo, raio, contorno, visível)] no desenho (já desinclinado)."""
    found = []
    for ci, c in enumerate(contours):
        n = len(c)
        if n < 3:
            continue
        S = _samples(c)
        isarc = {}
        for k in range(n):
            ks = [s for s in S if s[0] == k]
            if not ks:
                isarc[k] = False
                continue
            kv = np.array([s[3] for s in ks])
            if np.any(kv <= 0):
                isarc[k] = False
                continue
            r = 1.0 / np.median(kv)
            isarc[k] = 0.15 * T <= r <= 0.8 * T
        # grupos cíclicos de arcos consecutivos
        if all(isarc.values()):
            continue
        start = next(k for k in range(n) if not isarc[k])
        group = []
        groups = []
        for j in range(1, n + 1):
            k = (start + j) % n
            if isarc[k]:
                group.append(k)
            elif group:
                groups.append(group)
                group = []
        if group:
            groups.append(group)
        for g in groups:
            pts = [s for s in S if s[0] in g]
            if len(pts) < 4:
                continue
            t0 = optica._start_tan(c[g[0]])
            t1 = optica._end_tan(c[g[-1]])
            turn = math.degrees(math.atan2(t0[0] * t1[1] - t0[1] * t1[0], t0[0] * t1[0] + t0[1] * t1[1]))
            # a soma das viradas (pode passar de 180): integra pelos arcos
            tot = 0.0
            for k in g:
                a, b = optica._start_tan(c[k]), optica._end_tan(c[k])
                tot += math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))
            if not (130 <= tot <= 230):
                continue
            # uma ponta liga os dois lados do traço: as extremidades do grupo distam cerca de um traço
            a0, a1 = np.asarray(c[g[0]][1], float), np.asarray(c[g[-1]][-1], float)
            if not (0.6 * T <= float(np.hypot(*(a1 - a0))) <= 1.35 * T):
                continue
            P_ = np.array([s[1] for s in pts])
            cen = np.mean([s[1] + np.array([-s[2][1], s[2][0]]) / s[3] for s in pts], axis=0)
            ax = optica._unit(P_.mean(axis=0) - cen)
            if ax is None:
                continue
            r = float(np.median(np.hypot(*(P_ - cen).T)))
            # ponta de haste reta: o traço chega à ponta por retas dos dois lados
            reta = c[(g[0] - 1) % n][0] == "L" and c[(g[-1] + 1) % n][0] == "L"
            found.append(dict(c=cen, ax=ax, r=r, ci=ci, prims=set(g), reta=reta))
    # visível: o ápice não pode estar dentro de outro contorno
    for f in found:
        others = [c for i, c in enumerate(contours) if i != f["ci"]]
        if others:
            E = optica._edges(others)
            apex = f["c"] + f["ax"] * f["r"] * 0.8
            f["vis"] = not bool(optica.inside(E, apex[None, :])[0])
        else:
            f["vis"] = True
    return found


def _s(phi, nexp):
    c, s = abs(math.cos(phi)), abs(math.sin(phi))
    return (c**nexp + s**nexp) ** (-1.0 / nexp)


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def apply(contours, T, w, t, ch, par):
    """Depois do offset do traço (a ponta já tem a espessura final)."""
    f_w = max(0.0, (w - 500) / 400.0)
    if f_w <= 0 or not contours:
        return contours
    nexp = 2.0 + (float(par.get("cap", 2.0)) - 2.0) * f_w
    ap = float(par.get("ap", 0.0)) * f_w
    D = [[(p[0],) + tuple(np.array([q[0] - t * q[1], q[1]]) for q in p[1:]) for p in c] for c in contours]
    cp = [c_ for c_ in caps(D, T) if c_["vis"]]
    if not cp:
        return contours
    abertas = ch is not None and ch in APERTURA

    def field(q):
        d = np.zeros(2)
        for c_ in cp:
            v = q - c_["c"]
            ax = c_["ax"]
            pe = np.array([-ax[1], ax[0]])
            u, vv = float(v @ ax), float(v @ pe)
            dist = math.hypot(u, vv)
            # terminal menos redondo: ombros cheios (só no próprio arco da ponta)
            if nexp != 2.0 and c_["reta"] and dist <= 1.08 * c_["r"] * 1.4 and u >= -0.02 * c_["r"]:
                phi = math.atan2(vv, u)
                d += (_s(phi, nexp) - 1.0) * (u * ax + vv * pe) * _smooth((1.4 * c_["r"] * 1.08 - dist) / (0.2 * c_["r"]))
            # abertura: pontas diagonais recuam ao longo do traço
            if abertas and ap and abs(ax[0]) > 0.25 and abs(ax[1]) > 0.25:
                if u > -2.4 * T and abs(vv) < 1.3 * c_["r"]:
                    wgt = 1.0 if u >= 0 else _smooth(1.0 + u / (2.4 * T))
                    d += -ap * T * wgt * ax
        return d
    return superelipse.deform(contours, field, t)


APERTURA = set("ceasgrfjty") | set("CGSJ") | set("235692") | {"ə", "ç", "ş", "ș", "ğ", "ğ"}

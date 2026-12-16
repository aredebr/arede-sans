"""Overshoot óptico: bojos arredondados passam levemente das linhas de alinhamento.

A R13 alinha tudo na matemática: o O e o H medem exatamente 0..700, o o e o x 0..500. Um bojo que só
toca a linha parece menor que uma forma plana. Aqui cada extremo superior ou inferior de raio grande
(bojo, não a ponta arredondada de uma haste) é empurrado para fora em `ov` unidades. O campo age na
metade do bojo voltada para a linha (profundidade = raio), com queda suave para os lados, de modo que
a espessura no extremo quase não muda e hastes vizinhas não se movem.

No itálico a medida e o campo usam o desenho desinclinado.
"""
import math
import numpy as np


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _samples(contours):
    out = []
    for c in contours:
        for p in c:
            if p[0] != "C":
                continue
            P0, P1, P2, P3 = (np.asarray(q, float) for q in p[1:])
            for s in np.linspace(0.0, 1.0, 13):
                u = 1 - s
                pt = u**3 * P0 + 3 * u * u * s * P1 + 3 * u * s * s * P2 + s**3 * P3
                d1 = 3 * u * u * (P1 - P0) + 6 * u * s * (P2 - P1) + 3 * s * s * (P3 - P2)
                d2 = 6 * u * (P2 - 2 * P1 + P0) + 6 * s * (P3 - 2 * P2 + P1)
                sp = math.hypot(*d1)
                if sp < 1e-6:
                    continue
                k = (d1[0] * d2[1] - d1[1] * d2[0]) / sp**3
                out.append((pt[0], pt[1], d1[1] / sp, abs(k)))
    return np.array(out) if out else np.zeros((0, 4))


def extremes(contours, lines, T, tol=4.0):
    """Extremos de bojo: amostras de curva com tangente horizontal, raio > 1.6 T e a menos de `tol`
    de uma linha (topo ou base). Devolve [(x, y, raio, sinal)] com sinal +1 topo, -1 base."""
    S = _samples(contours)
    if not len(S):
        return []
    found = []
    for ln, sg in lines:
        m = (np.abs(S[:, 1] - ln) < tol) & (np.abs(S[:, 2]) < 0.08) & (S[:, 3] > 0) & (1 / np.maximum(S[:, 3], 1e-9) > 1.6 * T)
        for x, y, _, k in S[m]:
            r = 1.0 / k
            if all(abs(x - f[0]) > 0.6 * max(r, f[2]) or f[3] != sg for f in found):
                found.append((x, y, r, sg))
    return found


def apply(contours, ov, T, t, lines):
    if not ov or not contours:
        return contours
    D = [[(p[0],) + tuple(np.array([q[0] - t * q[1], q[1]]) for q in p[1:]) for p in c] for c in contours]
    ex = extremes(D, lines, T)
    if not ex:
        return contours

    def dy(q):
        v = 0.0
        for x, y, r, sg in ex:
            rr = min(r, 260.0)
            d = sg * (q[1] - y)                                 # distância além da linha (positiva = fora)
            g = _smooth((d + rr) / rr) * _smooth(1.0 - (d - T) / T)   # 0 no centro do bojo, 1 na linha, 0 bem além
            h = _smooth(1.0 - (abs(q[0] - x) - 0.35 * rr) / (0.9 * rr))
            v += sg * ov * g * h
        return v
    out = []
    for c in D:
        nc = []
        for p in c:
            nc.append((p[0],) + tuple(np.array([q[0] + t * (q[1] + dy(q)), q[1] + dy(q)]) for q in p[1:]))
        out.append(nc)
    return out

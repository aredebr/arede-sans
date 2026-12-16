"""Bojos menos matemáticos: o círculo/elipse do traço vira superelipse suave.

Os bojos são achados pela curvatura: cada amostra de curva com raio grande (> 90 un) aponta para o seu
centro de curvatura; centros próximos formam um bojo (contorno externo e contraforma do mesmo arco caem
juntos). Para cada bojo estima-se o centro C e os semieixos (a, b) da linha média do traço. O campo de
deslocamento empurra radialmente, de forma rígida (mesmo deslocamento por dentro e por fora, então a
espessura não muda), por (s(φ) - 1)·(a cos φ, b sin φ), com s(45°) = 1 + sq e s = 1 nos eixos: os pontos
de tangência e as alturas (overshoot) ficam onde estão. Terminais e hastes que encostam no bojo
acompanham pela faixa radial e pela margem angular, com transição suave.

No itálico tudo é feito no desenho desinclinado.
"""
import math
import numpy as np

RMIN = 90.0


def _deslant(A, t):
    B = np.array(A, float)
    B[..., 0] = B[..., 0] - t * B[..., 1]
    return B


def _samples(contours):
    out = []
    for c in contours:
        for p in c:
            if p[0] != "C":
                continue
            P0, P1, P2, P3 = (np.asarray(q, float) for q in p[1:])
            for s in np.linspace(0.08, 0.92, 7):
                u = 1 - s
                pt = u**3 * P0 + 3 * u * u * s * P1 + 3 * u * s * s * P2 + s**3 * P3
                d1 = 3 * u * u * (P1 - P0) + 6 * u * s * (P2 - P1) + 3 * s * s * (P3 - P2)
                d2 = 6 * u * (P2 - 2 * P1 + P0) + 6 * s * (P3 - 2 * P2 + P1)
                sp = math.hypot(*d1)
                if sp < 1e-6:
                    continue
                k = (d1[0] * d2[1] - d1[1] * d2[0]) / sp**3
                if abs(k) < 1e-6 or 1 / abs(k) < RMIN or 1 / abs(k) > 700:
                    continue
                tn = d1 / sp
                nl = np.array([-tn[1], tn[0]])
                out.append((pt, pt + nl / k))
    return out


def bowls(contours, T):
    S = _samples(contours)
    if not S:
        return []
    P_ = np.array([s[0] for s in S])
    C = np.array([s[1] for s in S])
    n = len(C)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    R = 50.0
    for i in range(n):
        d = np.hypot(*(C[i + 1:] - C[i]).T) if i + 1 < n else np.array([])
        for j in np.nonzero(d < R)[0]:
            a, b = find(i), find(i + 1 + j)
            if a != b:
                parent[a] = b
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    out = []
    for g in groups.values():
        if len(g) < 5:
            continue
        cen = np.median(C[g], axis=0)
        V = P_[g] - cen
        r = np.hypot(*V.T)
        ph = np.arctan2(V[:, 1], V[:, 0])
        cx = np.abs(np.cos(ph)) > 0.8
        sy = np.abs(np.sin(ph)) > 0.8
        rm = float(np.mean(r))
        a = float(np.mean(np.abs(V[cx, 0]))) if cx.sum() >= 2 else rm
        b = float(np.mean(np.abs(V[sy, 1]))) if sy.sum() >= 2 else rm
        rin, rout = float(r.min()), float(r.max())
        # cobertura angular contínua: o complemento da maior lacuna (se ela passar de 40°)
        u = np.array([v[0] / a, v[1] / b] for v in V) if False else np.column_stack([V[:, 0] / a, V[:, 1] / b])
        ang = np.sort(np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360)
        gaps = np.diff(np.concatenate([ang, [ang[0] + 360]]))
        j = int(np.argmax(gaps))
        if gaps[j] > 40:
            start, span = float(ang[(j + 1) % len(ang)]), 360.0 - float(gaps[j])
        else:
            start, span = 0.0, 360.0
        out.append(dict(c=cen, a=a, b=b, rin=rin, rout=rout, start=start, span=span, n=len(g)))
    return out


def _s(phi, nexp):
    c, s = abs(math.cos(phi)), abs(math.sin(phi))
    return (c**nexp + s**nexp) ** (-1.0 / nexp)


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def field(bw, sq, T):
    inv = 0.5 - math.log(1 + sq) / math.log(2)
    nexp = 1.0 / inv

    def disp(q):
        parts, bw_c = [], []
        for b in bw:
            v = q - b["c"]
            r = math.hypot(*v)
            if r < 1e-6:
                continue
            # faixa radial com margem de um traço
            lo, hi = b["rin"] - T, b["rout"] + T
            wr = _smooth((r - (lo - T)) / T) * _smooth(((hi + T) - r) / T)
            if wr <= 0:
                continue
            u = np.array([v[0] / b["a"], v[1] / b["b"]])
            phi = math.atan2(u[1], u[0])
            deg = math.degrees(phi) % 360
            rel = (deg - b["start"]) % 360
            if b["span"] >= 360 or rel <= b["span"]:
                dist = 0.0
            else:
                dist = min(rel - b["span"], 360 - rel)
            # margem angular de 25° além da cobertura, com queda suave
            wa = _smooth(1.0 - dist / 25.0)
            w = wr * wa
            if w > 0:
                s = _s(phi, nexp)
                bw_c.append(b["c"])
                parts.append((w, (s - 1.0) * np.array([b["a"] * math.cos(phi), b["b"] * math.sin(phi)])))
        # onde dois bojos se encontram (espinha do s, cintura do 8) o deslocamento some suavemente:
        # cada bojo só age na medida em que o ponto não pertence aos outros
        acc = np.zeros(2)
        for i, (w, d) in enumerate(parts):
            ex = 1.0
            for j, (w2, _) in enumerate(parts):
                if j != i and np.linalg.norm(bw_c[j] - bw_c[i]) > 30:
                    ex *= (1.0 - w2)
            acc += w * ex * d
        return acc
    return disp


def apply(contours, sq, T, t):
    if not sq or not contours:
        return contours
    D = [[(p[0],) + tuple(_deslant(q, t) for q in p[1:]) for p in c] for c in contours]
    bw = bowls(D, T)
    if not bw:
        return contours
    return deform(contours, field(bw, sq, T), t)


def deform(contours, f, t):
    """Aplica o campo de deslocamento f (no desenho desinclinado) aos contornos, refazendo as cúbicas."""
    D = [[(p[0],) + tuple(_deslant(q, t) for q in p[1:]) for p in c] for c in contours]
    # curvas: as pontas seguem o campo; as alças mantêm a direção da tangente (transportada pelo campo)
    # e só o comprimento é ajustado (mínimos quadrados) para a cúbica passar pelos pontos deslocados.
    # Assim os pontos de tangência nos eixos continuam verticais/horizontais, sem dobras.
    def jdir(q, u):
        h = 0.5
        v = (q + h * u + f(q + h * u)) - (q - h * u + f(q - h * u))
        n = float(np.hypot(*v))
        return v / n if n > 1e-9 else u

    def re(q):
        return np.array([q[0] + t * q[1], q[1]])
    S_ = [1 / 4, 1 / 2, 3 / 4]
    out = []
    for c in D:
        nc = []
        for p in c:
            P = [np.asarray(q, float) for q in p[1:]]
            if p[0] == "L":
                nc.append(("L",) + tuple(re(q + f(q)) for q in P))
                continue
            P0, P1, P2, P3 = P
            Bs = [(1 - u) ** 3 * P0 + 3 * (1 - u) ** 2 * u * P1 + 3 * (1 - u) * u * u * P2 + u ** 3 * P3 for u in S_]
            d0, d3 = f(P0), f(P3)
            dB = [f(q) for q in Bs]
            if max(float(np.hypot(*d)) for d in [d0, d3] + dB) < 1e-3:
                nc.append(("C",) + tuple(re(q) for q in P))
                continue
            Q0, Q3 = P0 + d0, P3 + d3
            h0, h3 = P1 - P0, P2 - P3
            l0, l3 = float(np.hypot(*h0)), float(np.hypot(*h3))
            if l0 < 1e-6 or l3 < 1e-6:
                nc.append(("C", re(Q0), re(P1 + d0), re(P2 + d3), re(Q3)))
                continue
            u0, u3 = jdir(P0, h0 / l0), jdir(P3, h3 / l3)
            A, y = [], []
            for u, Bq, dq in zip(S_, Bs, dB):
                c1, c2 = 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u
                base = (1 - u) ** 3 * Q0 + c1 * Q0 + c2 * Q3 + u ** 3 * Q3
                tgt = Bq + dq - base
                A += [[c1 * u0[0], c2 * u3[0]], [c1 * u0[1], c2 * u3[1]]]
                y += [tgt[0], tgt[1]]
            al, be = np.linalg.lstsq(np.array(A), np.array(y), rcond=None)[0]
            al = min(max(al, 0.3 * l0), 2.0 * l0)
            be = min(max(be, 0.3 * l3), 2.0 * l3)
            nc.append(("C", re(Q0), re(Q0 + al * u0), re(Q3 + be * u3), re(Q3)))
        out.append(nc)
    return out

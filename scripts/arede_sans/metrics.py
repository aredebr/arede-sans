"""Margens laterais (sidebearings) da Arede Sans.

Base: a régua da R13 (heritage/r13/refinar.py, função `sb`), que dá margens por tipo de forma
para as 62 letras e algarismos de referência, com fator por peso e por estilo. Para os demais
glifos, a mesma régua é estendida por (a) letra análoga declarada, (b) decomposição, ou
(c) classificação da forma dos perfis laterais, calibrada contra as 62 referências.
Tudo em unidades de 1000/em.
"""
import unicodedata
import numpy as np

from .geom import flatten_prims

ROUND = set("aocdegpqbsOQCGD0")
STRAIGHT = set("nhmuilkHIMN")
OPEN = set("rftjJLTFEPR")
DIAG = set("vwxyzAVWXYZK")


from .optica import xh as _xh, spacing_factor as _spf
_XH = _xh()

def weight_factor(w, style):
    fac = 1.08 if w <= 200 else 1.0 - .12 * max(0, w - 500) / 400
    if style == "italico":
        fac *= .94
    return fac


def sb62(c, w, style):
    """Régua R13, idêntica a refinar.py::sb, para uma letra/algarismo."""
    if c in ROUND:
        l, r = 23, 23
    elif c in STRAIGHT:
        l, r = 29, 29
    elif c in OPEN:
        l, r = 26, 19
    elif c in DIAG:
        l, r = 18, 18
    elif c.isdigit():
        l, r = 26, 26
    else:
        l, r = 25, 25
    if c == "i":
        l = r = 26
    if c == "l":
        l, r = 28, 20
    if c in "nmh":
        l, r = 26, 26
    if c in "bpdq":
        l, r = (28, 22) if c in "bp" else (22, 28)
    if c in "aer":
        l, r = (21, 22) if c != "r" else (27, 16)
    if c in "fjt":
        l, r = 18, 21
    if c in ".,:;!?":
        l, r = 18, 20
    fac = weight_factor(w, style)
    return l * fac, r * fac


REF62 = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")

# letra análoga (esquerda, direita) para glifos sem decomposição que a régua não cobre
ANALOG = {
    "ı": ("i", "i"), "ȷ": ("j", "j"), "æ": ("a", "e"), "œ": ("o", "e"), "ß": ("n", "s"), "ð": ("o", "n"),
    "þ": ("b", "p"), "ł": ("l", "l"), "ø": ("o", "o"), "đ": ("d", "d"), "ħ": ("h", "h"), "ŧ": ("t", "t"),
    "ĸ": ("k", "k"), "ŋ": ("n", "n"), "ſ": ("f", "l"), "ǝ": ("e", "e"), "ə": ("e", "e"), "ɑ": ("a", "a"),
    "Æ": ("A", "E"), "Œ": ("O", "E"), "Ð": ("H", "D"), "Þ": ("H", "P"), "Ł": ("L", "L"), "Ø": ("O", "O"),
    "Đ": ("H", "D"), "Ħ": ("H", "H"), "Ŧ": ("T", "T"), "Ŋ": ("N", "N"), "ẞ": ("H", "S"), "Ə": ("O", "O"),
    "Ǝ": ("E", "E"), "Ƒ": ("F", "F"), "ƒ": ("f", "f"), "Ɲ": ("N", "N"), "ɲ": ("n", "n"),
}


def analog_of(ch):
    """(letra-esquerda, letra-direita) cuja régua o glifo `ch` herda, ou None."""
    if ch in ANALOG:
        return ANALOG[ch]
    if ch in REF62:
        return ch, ch
    d = unicodedata.normalize("NFD", ch)
    if d[0] in REF62 and all(0x300 <= ord(x) < 0x370 for x in d[1:]):
        return d[0], d[0]
    k = unicodedata.normalize("NFKD", ch)
    if k != ch and len(k) > 1 and k[0] != " ":
        a, b = analog_of(k[0]), analog_of(k[-1])
        if a and b:
            return a[0], b[1]
    return None


# ---------------------------------------------------------------- forma dos perfis

def profiles(contours, step=10.0):
    """Perfis esquerdo/direito por linha: ymin..ymax, xmin(y), xmax(y) (NaN onde não há tinta)."""
    segs = []
    for c in contours:
        pts = flatten_prims(c, 16)
        pts = np.asarray(pts, float)
        segs.append(np.vstack([pts, pts[:1]]))
    allp = np.vstack(segs)
    y0, y1 = allp[:, 1].min(), allp[:, 1].max()
    ys = np.arange(np.ceil(y0 / step) * step, y1 + 1e-6, step)
    lo = np.full(len(ys), np.nan)
    hi = np.full(len(ys), np.nan)
    for P in segs:
        a, b = P[:-1], P[1:]
        for k, y in enumerate(ys):
            m = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (a[:, 1] != b[:, 1])
            if not m.any():
                continue
            t = (y - a[m, 1]) / (b[m, 1] - a[m, 1])
            x = a[m, 0] + t * (b[m, 0] - a[m, 0])
            lo[k] = np.nanmin([lo[k], x.min()])
            hi[k] = np.nanmax([hi[k], x.max()])
    return ys, lo, hi


def zone_for(ymin, ymax):
    """Faixa vertical em que a forma pesa no espaçamento."""
    if ymax <= _XH + 60:
        return 0.0, _XH
    if ymax <= 760 and ymin >= -60:
        return 0.0, 700.0
    top = min(ymax, 700.0)
    bot = max(ymin, 0.0) if ymin > -100 else 0.0
    return bot, max(top, bot + 100)


def shape_sb(contours, cap=120.0):
    """Margens (esq, dir) por forma: reta 28, redonda 23, diagonal 18, aberta 22 (régua R13)."""
    ys, lo, hi = profiles(contours)
    if len(ys) == 0:
        return 25.0, 25.0
    z0, z1 = zone_for(ys[0], ys[-1])
    m = (ys >= z0) & (ys <= z1)
    if not m.any():
        m = np.ones_like(ys, bool)
    lo_z, hi_z = lo[m], hi[m]
    ink = ~np.isnan(lo_z)
    cover = ink.mean()
    xmin, xmax = np.nanmin(lo), np.nanmax(hi)
    dl = np.where(ink, lo_z - xmin, cap)
    dr = np.where(ink, xmax - hi_z, cap)
    out = []
    for d in (np.minimum(dl, cap).mean(), np.minimum(dr, cap).mean()):
        if cover < 0.55:
            out.append(22.0)
        elif d < 10:
            out.append(28.0)
        elif d < 70:
            out.append(23.0)
        else:
            out.append(18.0)
    return out[0], out[1]


def category_sb(ch):
    """Margens por categoria Unicode para o que a régua da R13 não cobre (símbolos, pontuação, números)."""
    cat = unicodedata.category(ch)
    cp = ord(ch)
    if cat in ("Nd", "No", "Nl") or cp in (0x2070, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079):
        return 26.0, 26.0
    if cat == "Sc":
        return 26.0, 26.0
    if cat == "Sm":
        return 70.0, 70.0
    if cat == "Pd":
        return (25.0, 25.0) if cp in (0x2013, 0x2014, 0x2015) else (38.0, 38.0)
    if cp in (0x2e, 0x2c, 0x3a, 0x3b, 0x21, 0x3f, 0xa1, 0xbf, 0x2026):
        return 18.0, 20.0
    return None


def sidebearings(ch, contours, w, style):
    """(lsb, rsb) do glifo `ch` (caractere ou None) com contornos planos no peso w."""
    f = weight_factor(w, style)
    if ch is not None:
        if ch in REF62:
            return sb62(ch, w, style)
        a = analog_of(ch)
        if a is not None:
            return sb62(a[0], w, style)[0], sb62(a[1], w, style)[1]
        c = category_sb(ch)
        if c is not None:
            return c[0] * f, c[1] * f
    l, r = shape_sb(contours)
    return l * f, r * f


# ================================================================ espaçamento óptico (0.002)
# A 0.001 usava margens por tipo de forma, quase constantes (n 26, o 21, A 16, H 29): não levavam em conta o
# branco que cada letra já traz consigo. Em fontes profissionais (Source Sans 3, Manrope) a margem cai a quase
# zero em A/V e passa de 80 em n/H. O modelo abaixo reproduz isso: a margem de cada lado é
#       sb = S(w) - K * W
# com S a margem de uma haste reta no peso w e W o branco do lado, médio na zona do tipo (x-height ou capitais),
# com cada linha limitada à profundidade D (linhas sem tinta contam D). K e D foram calibrados nas fontes de
# referência por scripts/fit_espacamento.py; S é a escolha de design (ritmo da Arede Sans).
# No itálico a medida é feita no desenho desinclinado, de modo que o ritmo é o do romano.
import math
import os

OPT = dict(
    S=float(os.environ.get("ARDE_S", 60.0)),       # margem de haste reta no peso 400 (0.001: 26)
    K=float(os.environ.get("ARDE_K", 0.75)),       # fração do branco que a margem absorve
    D=float(os.environ.get("ARDE_D", 100.0)),      # profundidade máxima considerada
    FLOOR=0.13,                                    # piso da margem, em fração de S(w)
    ITALIC=float(os.environ.get("ARDE_IT", 0.96)),  # o itálico é espaçado um pouco mais cerrado
)
S_OLD = 26.0                                       # margem de haste reta da 0.001 (para escalar o que não é letra)
LOWER_ZONE = (0.0, _XH)
UPPER_ZONE = (0.0, 700.0)
ZONE_STEP = 10.0


def opt_weight_factor(w, style):
    fac = 1.08 if w <= 200 else 1.0 - .12 * max(0, w - 500) / 400
    return fac * (OPT["ITALIC"] if style == "italico" else 1.0)


def stem_margin(w, style):
    """S(w): margem de uma haste reta (n, H) no peso w."""
    return OPT["S"] * opt_weight_factor(w, style)


def _class_char(ch):
    """Letra de referência cuja caixa (minúscula/maiúscula/algarismo) define a zona, ou None."""
    if ch is None:
        return None
    a = analog_of(ch)
    if a is not None:
        return a[0]
    if ch.isdigit():
        return ch
    return None


def deslant_extent(contours, t):
    """(xmin, xmax) do desenho desinclinado (x - t*y)."""
    from .contours import pts
    P = pts(contours, 24)
    xs = P[:, 0] - t * P[:, 1]
    return float(xs.min()), float(xs.max())


def zone_white(contours, t, zone, D, step=ZONE_STEP):
    """(W esquerdo, W direito, xmin, xmax) no desenho desinclinado; ver o comentário do módulo."""
    ys, lo, hi = profiles(contours, step)
    lo_u, hi_u = lo - t * ys, hi - t * ys
    xmin, xmax = deslant_extent(contours, t)
    rows = np.arange(zone[0] + step, zone[1] - step / 2 + 1e-6, step)
    wl, wr = [], []
    for y in rows:
        k = int(round((y - ys[0]) / step))
        if 0 <= k < len(ys) and not np.isnan(lo[k]):
            wl.append(min(lo_u[k] - xmin, D))
            wr.append(min(xmax - hi_u[k], D))
        else:
            wl.append(D)
            wr.append(D)
    return float(np.mean(wl)), float(np.mean(wr)), xmin, xmax


def optical_margins(ch, contours, w, style, t=0.0):
    """(l, r, u0, u1) do glifo de letra ou algarismo: margens ópticas e extremos desinclinados; None se não se aplica."""
    base = _class_char(ch)
    if base is None:
        return None
    zone = LOWER_ZONE if base.islower() else UPPER_ZONE
    Wl, Wr, u0, u1 = zone_white(contours, t, zone, OPT["D"])
    S = stem_margin(w, style)
    if base.islower():
        S *= _spf()                  # investigação 0.003: margem acompanha a escala da minúscula
    lo = OPT["FLOOR"] * S
    return max(lo, S - OPT["K"] * Wl), max(lo, S - OPT["K"] * Wr), u0, u1


# quanto da escala S(0.002)/S(0.001) cada classe de glifo que não é letra acompanha (0 = mantém a margem da 0.001)
GROWTH = dict(math=0.0, dash=0.5, other=0.8, punct=1.0)


def growth_class(ch):
    if ch is None:
        return "other"
    cat = unicodedata.category(ch)
    if cat == "Sm":
        return "math"
    if cat == "Pd":
        return "dash"
    if cat.startswith("P") or cat == "Sc":
        return "punct"
    return "other"


def legacy_margins(ch, contours, w, style):
    """Margens da 0.001 para glifos que não são letra nem algarismo, escaladas por classe."""
    l, r = sidebearings(ch, contours, w, style)
    scale = OPT["S"] / S_OLD
    g = GROWTH[growth_class(ch)]
    f = 1.0 + g * (scale - 1.0)
    return l * f, r * f

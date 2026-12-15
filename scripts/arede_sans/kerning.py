"""Kerning de classes da Arede Sans.

1. Valores explícitos da R13 (refinar.py::PAIR, 40 pares) e a folga mínima entre perfis
   (minimo = max(12, .12 * T(peso))): idênticos ao R13.
2. Extensão óptica para os demais pares (letras e pontuação): mede-se a distância média entre os
   perfis (profundidade limitada a 120) nas linhas em que ambos os glifos existem; o excesso em
   relação à mediana do tipo de par vira kerning com o mesmo fator que reproduz, por regressão,
   os 40 pares da R13 (~ -0,11), com zona morta e sem nunca ficar abaixo da folga mínima.
As classes são as letras base: `public.kern1.X` (lado direito) e `public.kern2.X` (lado esquerdo)
reúnem a letra e seus acentuados; a pontuação entra como classes unitárias.
"""
import numpy as np

from .metrics import profiles

PAIR = {'AV': -22, 'VA': -22, 'AW': -18, 'WA': -18, 'Ta': -18, 'Te': -16, 'To': -20, 'Yo': -17, 'Vo': -13, 'Wa': -15,
        'ra': -12, 're': -10, 'ro': -11, 'rv': -10, 'fa': -10, 'fe': -8, 'fl': -12, 'fi': -12, 'va': -9, 've': -8,
        'vo': -9, 'ya': -10, 'yo': -9, 'pa': -5, 'pe': -5, 'oa': -3, 'ao': -3, 'll': -5, 'il': -3, 'li': -3,
        'ti': -5, 'tt': -5, 'zz': -5, 'by': -4, 'ty': -8, 'ou': -3, 'qu': -4, 'do': -3, 'di': -3, 'de': -3}
T_STROKE = dict(zip(range(100, 1000, 100), [25, 35, 45, 57, 69, 81.4, 95, 108, 121]))
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
PUNCT = ["period", "comma", "colon", "semicolon", "hyphen", "endash", "emdash", "quotesingle", "quotedbl", "quoteleft",
         "quoteright", "quotedblleft", "quotedblright", "quotesinglbase", "quotedblbase"]
PAIR_LOWER = set("abcdefghijklmnopqrstuvwxyz")
PAIR_UPPER = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
STEP = 10.0
CAP = 120.0
DEAD = 25.0
J_HOOK = 0.52   # fração do recuo da haste do j (em relação à borda esquerda) absorvida pelo kerning


def kind(g):
    if g in PAIR_LOWER:
        return "l"
    if g in PAIR_UPPER:
        return "u"
    return "p"


def side_profiles(contours):
    """(ys, folga direita por linha, folga esquerda por linha, xmin, xmax) ; NaN onde não há tinta."""
    ys, lo, hi = profiles(contours, STEP)
    xmin, xmax = np.nanmin(lo), np.nanmax(hi)
    return ys, xmax - hi, lo - xmin, xmin, xmax


def class_name(side, g):
    return f"public.kern{side}.{g}"


def _optical(pc, pn, rsb, lsb):
    ysc, rgc, _, _, _ = pc
    ysn, _, lln, _, _ = pn
    z1 = min(ysc[-1], ysn[-1], 700.0)
    rows = np.arange(0.0, z1 + 1e-6, STEP)
    ic = np.round((rows - ysc[0]) / STEP).astype(int)
    jn = np.round((rows - ysn[0]) / STEP).astype(int)
    r = np.array([rgc[i] if 0 <= i < len(rgc) and not np.isnan(rgc[i]) else CAP for i in ic])
    l = np.array([lln[j] if 0 <= j < len(lln) and not np.isnan(lln[j]) else CAP for j in jn])
    return float(np.mean(np.minimum(r, CAP) + np.minimum(l, CAP))) + rsb + lsb


def _required_gap(pc, pn, minimum):
    ysc, rgc, _, _, _ = pc
    ysn, _, lln, _, _ = pn
    lo_y, hi_y = max(ysc[0], ysn[0]), min(ysc[-1], ysn[-1])
    if hi_y < lo_y:
        return -1e9
    rows = np.arange(lo_y, hi_y + 1e-6, STEP)
    ic = np.round((rows - ysc[0]) / STEP).astype(int)
    jn = np.round((rows - ysn[0]) / STEP).astype(int)
    rg, ll = rgc[ic], lln[jn]
    ok = ~np.isnan(rg) & ~np.isnan(ll)
    return float(np.max(minimum - rg[ok] - ll[ok])) if ok.any() else -1e9


def make_kern(rec, masters, group_of, min_abs=1.5, like=None):
    """rec: nome -> registro (contours/adv/bbox por mestre); group_of: nome do glifo -> letra base (ou None)."""
    nm = len(masters)
    glyphs = [g for g in LETTERS] + [p for p in PUNCT if p in rec]
    prof = {g: [side_profiles(rec[g]["contours"][mi]) for mi in range(nm)] for g in glyphs}

    def rl(g, mi):
        _, _, _, x0, x1 = prof[g][mi]
        return rec[g]["adv"][mi] - x1, x0

    O, base, fac = {}, {}, None
    if like is None:
        for mi in range(nm):
            for c in glyphs:
                for n in glyphs:
                    O[(c, n, mi)] = _optical(prof[c][mi], prof[n][mi], rl(c, mi)[0], rl(n, mi)[1])
        for mi in range(nm):
            for tc in "lup":
                for tn in "lup":
                    v = [O[(c, n, mi)] for c in glyphs for n in glyphs if kind(c) == tc and kind(n) == tn]
                    base[(tc, tn, mi)] = float(np.median(v)) if v else 0.0
        m4 = masters.index(400) if 400 in masters else 0
        dev = np.array([O[(p[0], p[1], m4)] - base[(kind(p[0]), kind(p[1]), m4)] for p in PAIR])
        val = np.array([float(PAIR[p]) for p in PAIR])
        fac = float(np.clip(-(dev * val).sum() / (dev * dev).sum(), 0.08, 0.2))

    pairs = {}
    for c in glyphs:
        for n in glyphs:
            vals = []
            for mi, w in enumerate(masters):
                rsb, lsb = rl(c, mi)[0], rl(n, mi)[1]
                minimum = max(12.0, .12 * T_STROKE[w])
                f = 1.0 if w <= 600 else .8
                if like is not None and not (n == "j" and c in LETTERS):
                    # itálico: mesma tabela do romano (a R13 também usa os mesmos PAIR nos dois estilos);
                    # só a folga mínima é reverificada na geometria do itálico. Exceção: letra+j, porque o gancho
                    # do j itálico é bem mais curto que o do romano (recuo ~130 contra ~270) e herdar o kerning
                    # do romano fechava o j contra a letra anterior; ali vale a regra do gancho, no próprio itálico.
                    k = float(like["pairs"].get((class_name(1, c), class_name(2, n)), [0] * nm)[mi])
                elif c + n in PAIR:
                    k = PAIR[c + n] * f
                elif n == "j" and c in LETTERS:
                    # o gancho do j se projeta bem à esquerda da haste e fica abaixo da linha de base, onde a letra
                    # anterior não tem tinta. A medida óptica limitada a CAP não enxerga isso (letra+j abria quase
                    # um espaço de palavra). A haste entra por uma fração do recuo; as folgas mínimas continuam valendo.
                    ysj, _, llj, _, _ = prof[n][mi]
                    sel = llj[(ysj >= 100) & (ysj <= 400) & ~np.isnan(llj)]
                    k = -J_HOOK * float(np.mean(sel)) * f if sel.size else 0.0
                else:
                    kc, kn = kind(c), kind(n)
                    if kc == "p" and kn == "p":
                        b = O[(c, n, mi)]                               # pontuação com pontuação: sem kerning
                    elif kc == "p" or kn == "p":
                        # contra uma haste reta do mesmo caixa: n (minúscula) ou H (maiúscula)
                        ref = {"l": "n", "u": "H"}[kn if kc == "p" else kc]
                        b = O[(ref, n, mi)] if kn == "p" else O[(c, ref, mi)]
                    else:
                        b = base[(kc, kn, mi)]
                    d = O[(c, n, mi)] - b - DEAD
                    k = -fac * d if d > 0 else 0.0
                req = _required_gap(prof[c][mi], prof[n][mi], minimum)
                k = max(k, req - (rsb + lsb))          # nunca abaixo da folga mínima entre perfis
                vals.append(k)
            r = [round(v) for v in vals]
            if any(r) and max(abs(v) for v in vals) >= min_abs:
                pairs[(class_name(1, c), class_name(2, n))] = r
    groups = {}
    for name, L in group_of.items():
        if L is None:
            continue
        groups.setdefault(class_name(1, L), []).append(name)
        groups.setdefault(class_name(2, L), []).append(name)
    used = {k for pr in pairs for k in pr}
    groups = {k: v for k, v in groups.items() if k in used}
    return dict(groups=groups, pairs=pairs, factor=fac)

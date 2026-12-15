"""Leitura por elemento dos glifos R13 nos mestres escolhidos.

Cada glifo vira uma lista de elementos; cada elemento, uma lista de contornos por mestre
(coordenadas de fonte, y para cima, primitivas ('L', p0, p1) e ('C', p0, p1, p2, p3)).
As 10 letras redondas vindas de raster são refeitas dos esqueletos de sources/skeletons.
"""
import json
from pathlib import Path
import numpy as np

from .svgglyph import read_svg, elem_contours
from .stroker import Seg, Sub, plan_subpath, stroke_sub
from .geom import signed_area, flatten_prims, reverse_prims

ROOT = Path(__file__).resolve().parent.parent.parent
VEC = ROOT / "heritage/r13/vetores"
SKEL = ROOT / "sources/skeletons"
ALL_WEIGHTS = list(range(100, 1000, 100))
MASTERS = [100, 300, 400, 700, 900]     # 400 = Regular padrão do eixo wght (GF); decisão 2026-12-15 (E5)
SKELETON_LETTERS = "acegorsvxy"


def _area(prims):
    return signed_area(flatten_prims(prims, 16))


def _flip(prims):
    return [(p[0],) + tuple(np.array([q[0], -q[1]]) for q in p[1:]) for p in prims]


def skey(letter):
    return "aalt" if letter == "A" else letter


def skeleton_elements(letter, masters=MASTERS):
    """Contornos da letra redonda a partir do esqueleto ajustado (um elemento)."""
    data = {}
    for m in masters:
        d = json.loads((SKEL / f"roman_{skey(letter)}_{m}.json").read_text())
        data[m] = ([Sub([Seg(g["kind"], np.array(g["pts"])) for g in s["segs"]], s["closed"]) for s in d["subs"]],
                   d["width"] / 2)
    nsub = len(data[masters[0]][0])
    out = {m: [] for m in masters}
    for si in range(nsub):
        subs = [data[m][0][si] for m in masters]
        hws = [[data[m][1]] * (len(s.segs) if s.closed else len(s.segs) + 1) for s, m in zip(subs, masters)]
        plan = plan_subpath(subs, hws)
        for s, hw, m in zip(subs, hws, masters):
            cs = [_flip(c) for c in stroke_sub(s, hw, plan)]
            if sum(_area(c) for c in cs) < 0:
                cs = [reverse_prims(c) for c in cs]
            out[m] += cs
    return [[out[m] for m in masters]]


def svg_elements(style, name, masters=MASTERS):
    """Elementos do glifo (arquivo `name`, ex. 'U+0061.svg') em todos os pesos; devolve só os mestres."""
    if style == "alternativos":
        paths = [VEC / "alternativos" / str(w) / name for w in ALL_WEIGHTS]
    else:
        paths = [VEC / style / str(w) / name for w in ALL_WEIGHTS]
    elems = [read_svg(p) for p in paths]
    n = len(elems[0])
    if any(len(e) != n for e in elems):
        raise ValueError("estrutura de elementos difere entre pesos")
    res = []
    for i in range(n):
        try:
            per_w = elem_contours(elems, i, None)
            sigs = {tuple((len(c), "".join(p[0] for p in c)) for c in cs) for cs in per_w}
            res.append([per_w[ALL_WEIGHTS.index(m)] for m in masters] if len(sigs) == 1 else None)
        except Exception:
            res.append(None)     # elemento incompatível entre pesos: precisa ser refeito
    return res


def load_glyph(style, name, masters=MASTERS):
    """name: 'U+0061.svg' ou 'a.alt.svg'. Roman a c e g o r s v x y vêm do esqueleto."""
    if style == "alternativos" and name == "a.alt.svg":
        return skeleton_elements("A", masters)
    if style == "redonda" and name.startswith("U+") and len(name) == 10:
        ch = chr(int(name[2:6], 16))
        if ch in SKELETON_LETTERS:
            return skeleton_elements(ch, masters)
    return svg_elements(style, name, masters)

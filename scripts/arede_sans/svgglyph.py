"""Leitura dos SVGs de referência R13 e conversão para contornos de glifo.

Cada SVG é um conjunto de elementos: traço central com extremidades redondas
(path com stroke), contorno preenchido (path com fill, regra evenodd) e círculos.
As transformações aninhadas são resolvidas; o resultado fica em coordenadas de
fonte (y para cima, linha de base em 0).
"""
from __future__ import annotations
import math
import re
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path

from .geom import K, v, flatten_prims, signed_area, reverse_prims
from .stroker import Seg, Sub, plan_subpath, stroke_sub

NS = "{http://www.w3.org/2000/svg}"
_NUM = r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[Ee][-+]?\d+)?"


def parse_transform(s):
    t = Transform()
    for name, args in re.findall(r"([A-Za-z]+)\(([^)]*)\)", s or ""):
        a = [float(x) for x in re.findall(_NUM, args)]
        if name == "matrix":
            u = Transform(*a)
        elif name == "translate":
            u = Transform().translate(a[0], a[1] if len(a) > 1 else 0)
        elif name == "scale":
            u = Transform().scale(a[0], a[1] if len(a) > 1 else a[0])
        elif name == "rotate":
            u = Transform().rotate(math.radians(a[0]))
            if len(a) > 2:
                u = Transform().translate(a[1], a[2]).transform(u).translate(-a[1], -a[2])
        else:
            raise ValueError(name)
        t = t.transform(u)
    return t


@dataclass
class Elem:
    kind: str              # 'stroke' | 'fill'
    subs: list             # lista de Sub em coordenadas locais (y para baixo)
    width: float           # largura local do traço (0 para fill)
    ctm: Transform


def _subs_from_d(d, for_stroke):
    pen = RecordingPen()
    parse_path(d, pen)
    subs, segs, cur, start = [], [], None, None

    def flush(closed):
        nonlocal segs
        if segs:
            if closed and np.linalg.norm(segs[-1].end() - segs[0].start()) > 1e-6:
                segs.append(Seg('L', np.array([segs[-1].end(), segs[0].start()])))
            subs.append(Sub(segs, closed))
        segs = []

    for op, args in pen.value:
        if op == "moveTo":
            flush(False)
            cur = start = v(*args[0])
        elif op == "lineTo":
            p = v(*args[0])
            if np.linalg.norm(p - cur) > 1e-9:
                segs.append(Seg('L', np.array([cur, p])))
            cur = p
        elif op == "curveTo":
            p1, p2, p3 = (v(*a) for a in args)
            segs.append(Seg('C', np.array([cur, p1, p2, p3])))
            cur = p3
        elif op == "qCurveTo":
            c, p = v(*args[0]), v(*args[1])
            segs.append(Seg('C', np.array([cur, cur + 2 / 3 * (c - cur), p + 2 / 3 * (c - p), p])))
            cur = p
        elif op == "closePath":
            flush(True)
            cur = start
        elif op == "endPath":
            flush(False)
    flush(False)
    return subs


def _circle_sub(cx, cy, r):
    k = K * r
    P = [v(cx + r, cy), v(cx, cy + r), v(cx - r, cy), v(cx, cy - r)]
    D = [v(0, k), v(-k, 0), v(0, -k), v(k, 0)]
    segs = []
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        segs.append(Seg('C', np.array([a, a + D[i], b - D[(i + 1) % 4], b])))
    return Sub(segs, True)


def read_svg(path):
    root = ET.parse(path).getroot()
    out = []

    def rec(el, ctm):
        ctm = ctm.transform(parse_transform(el.get("transform", "")))
        tag = el.tag.replace(NS, "")
        stroke = el.get("stroke")
        stroked = stroke not in (None, "none")
        filled = el.get("fill") not in (None, "none")
        if tag == "path":
            d = el.get("d", "")
            if stroked:
                out.append(Elem("stroke", _subs_from_d(d, True), float(el.get("stroke-width", "1")), ctm))
            if filled:
                out.append(Elem("fill", _subs_from_d(d, False), 0.0, ctm))
        elif tag == "circle":
            cx, cy, r = (float(el.get(k, "0")) for k in ("cx", "cy", "r"))
            if stroked:
                out.append(Elem("stroke", [_circle_sub(cx, cy, r)], float(el.get("stroke-width", "1")), ctm))
            if filled:
                out.append(Elem("fill", [_circle_sub(cx, cy, r)], 0.0, ctm))
        for c in el:
            rec(c, ctm)

    rec(root, Transform())
    return out


# ---------------------------------------------------------------- contornos
FLIP = Transform(1, 0, 0, -1, 0, 0)


def _apply(prims, ctm):
    """Aplica ctm e inverte y (SVG -> fonte)."""
    t = FLIP.transform(ctm)
    f = lambda p: np.array(t.transformPoint((float(p[0]), float(p[1]))))
    out = []
    for pr in prims:
        out.append((pr[0],) + tuple(f(p) for p in pr[1:]))
    return out


def sub_prims(sub):
    pr = []
    for s in sub.segs:
        if s.kind == 'L':
            pr.append(('L', s.pts[0], s.pts[1]))
        else:
            pr.append(('C',) + tuple(s.pts))
    return pr


def _area(prims):
    return signed_area(flatten_prims(prims, 16))


def _inside(pt, poly):
    x, y = pt
    c = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-18) + xi:
            c = not c
        j = i
    return c


def orient_fill(contours):
    """Converte evenodd em orientação nonzero: profundidade par = anti-horário."""
    polys = [flatten_prims(c, 10) for c in contours]
    out = []
    for i, c in enumerate(contours):
        # ponto de teste: ponto médio da primeira primitiva deslocado ao longo da curva
        probe = polys[i][len(polys[i]) // 3]
        depth = sum(1 for j, p in enumerate(polys) if j != i and _inside(probe, p))
        want_ccw = depth % 2 == 0
        a = _area(c)
        out.append(c if (a > 0) == want_ccw else reverse_prims(c))
    return out


def elem_contours(elems_by_weight, idx, planbook):
    """Contornos (em coords de fonte) do elemento idx de cada peso. Retorna lista por peso."""
    ref = elems_by_weight[0][idx]
    nweights = len(elems_by_weight)
    results = [[] for _ in range(nweights)]
    if ref.kind == "fill":
        for w in range(nweights):
            e = elems_by_weight[w][idx]
            cs = [_apply(sub_prims(s), e.ctm) for s in e.subs]
            results[w] = orient_fill(cs)
        return results
    for si in range(len(ref.subs)):
        subs = [elems_by_weight[w][idx].subs[si] for w in range(nweights)]
        hws = []
        for w in range(nweights):
            n = len(subs[w].segs)
            hws.append([elems_by_weight[w][idx].width / 2] * (n if subs[w].closed else n + 1))
        plan = plan_subpath(subs, hws)
        for w in range(nweights):
            e = elems_by_weight[w][idx]
            cs = [_apply(c, e.ctm) for c in stroke_sub(subs[w], hws[w], plan)]
            # orientação natural do traço: o sinal total decide, nunca o de cada contorno
            # (anéis cujo interior inverte e figuras que se cruzam dependem disso)
            total = sum(_area(c) for c in cs)
            if total < 0:
                cs = [reverse_prims(c) for c in cs]
            results[w] += cs
    return results


def glyph_family(paths):
    """paths: lista de SVG (um por peso, mesma estrutura). Retorna [contornos por peso]."""
    elems = [read_svg(p) for p in paths]
    n = len(elems[0])
    if any(len(e) != n for e in elems):
        raise ValueError("estrutura de elementos difere entre pesos")
    per_weight = [[] for _ in paths]
    for i in range(n):
        res = elem_contours(elems, i, None)
        for w in range(len(paths)):
            per_weight[w] += res[w]
    return per_weight

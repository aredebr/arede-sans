"""Forma de referência (Skia) e métricas de fidelidade contra os contornos construídos.

A comparação é feita por rasterização com regra nonzero (traços) ou even-odd
(preenchimentos), elemento por elemento, sem depender da união booleana do
pathops, que falha com arcos exatamente coincidentes (caps e junções).
"""
from __future__ import annotations
import numpy as np
from pathops import Path, LineCap, LineJoin, FillType
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

from .geom import flatten_prims
from .svgglyph import read_svg, FLIP


def _skeleton_path(subs):
    p = Path()
    pen = p.getPen()
    for sub in subs:
        pen.moveTo(tuple(sub.segs[0].start()))
        for s in sub.segs:
            if s.kind == 'L':
                pen.lineTo(tuple(s.pts[1]))
            else:
                pen.curveTo(tuple(s.pts[1]), tuple(s.pts[2]), tuple(s.pts[3]))
        if sub.closed:
            pen.closePath()
        else:
            pen.endPath()
    return p


def _polys(path, n=24):
    """Contornos achatados (listas de pontos) de um pathops.Path."""
    pen = RecordingPen()
    path.draw(pen)
    out, cur, last = [], [], None
    for op, args in pen.value:
        if op == "moveTo":
            cur = [args[0]]
            last = args[0]
        elif op == "lineTo":
            cur.append(args[0])
            last = args[0]
        elif op == "qCurveTo" and args[-1] is None:
            # contorno quadrático fechado só com pontos fora da curva
            pts = list(args[:-1])
            m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            cur = [m(pts[-1], pts[0])]
            last = cur[0]
            for i, c in enumerate(pts):
                p = m(c, pts[(i + 1) % len(pts)])
                for k in range(1, n + 1):
                    t = k / n
                    cur.append(((1 - t) ** 2 * last[0] + 2 * (1 - t) * t * c[0] + t * t * p[0],
                                (1 - t) ** 2 * last[1] + 2 * (1 - t) * t * c[1] + t * t * p[1]))
                last = p
            out.append(cur)
            cur = []
        elif op == "qCurveTo":
            for c, p in decomposeQuadraticSegment(args):
                for i in range(1, n + 1):
                    t = i / n
                    cur.append(((1 - t) ** 2 * last[0] + 2 * (1 - t) * t * c[0] + t * t * p[0],
                                (1 - t) ** 2 * last[1] + 2 * (1 - t) * t * c[1] + t * t * p[1]))
                last = p
        elif op == "curveTo":
            c1, c2, p = args
            for i in range(1, n + 1):
                t = i / n
                a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
                cur.append((a * last[0] + b * c1[0] + c * c2[0] + d * p[0],
                            a * last[1] + b * c1[1] + c * c2[1] + d * p[1]))
            last = p
        elif op in ("closePath", "endPath"):
            if len(cur) > 2:
                out.append(cur)
            cur = []
    return out


def ref_elements(svg_path):
    """[(polígonos em coords de fonte, regra)] do que o SVG desenha, sem unir elementos."""
    res = []
    for e in read_svg(svg_path):
        t = FLIP.transform(e.ctm)
        local = _skeleton_path(e.subs)
        if e.kind == "stroke":
            local.stroke(e.width, LineCap.ROUND_CAP, LineJoin.ROUND_JOIN, 4.0)
            local.convertConicsToQuads(0.02)
            rule = "nonzero"
        else:
            local.fillType = FillType.EVEN_ODD
            rule = "evenodd"
        out = Path()
        local.draw(TransformPen(out.getPen(), t))
        res.append((_polys(out), rule))
    return res


def _flat(c, n=24):
    return [tuple(p) for p in flatten_prims(c, n)]


def raster(polys, box, scale, rule):
    """Máscara booleana do conjunto de polígonos no retângulo box=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    W, H = int((x1 - x0) * scale) + 2, int((y1 - y0) * scale) + 2
    X1, Y1, X2, Y2 = [], [], [], []
    for poly in polys:
        P = np.array(poly, float)
        P = np.vstack([P, P[:1]])
        X1.append(P[:-1, 0]); Y1.append(P[:-1, 1]); X2.append(P[1:, 0]); Y2.append(P[1:, 1])
    mask = np.zeros((H, W), bool)
    if not X1:
        return mask
    X1, X2 = (np.concatenate(X1) - x0) * scale, (np.concatenate(X2) - x0) * scale
    Y1, Y2 = (y1 - np.concatenate(Y1)) * scale, (y1 - np.concatenate(Y2)) * scale
    dirn = np.where(Y2 > Y1, 1, -1)
    ylo, yhi = np.minimum(Y1, Y2), np.maximum(Y1, Y2)
    j0 = np.clip(np.ceil(ylo - 0.5).astype(int), 0, H)
    j1 = np.clip(np.ceil(yhi - 0.5).astype(int), 0, H)
    cnt = np.maximum(j1 - j0, 0)
    tot = int(cnt.sum())
    if tot == 0:
        return mask
    edge = np.repeat(np.arange(len(cnt)), cnt)
    start = np.cumsum(cnt) - cnt
    row = j0[edge] + (np.arange(tot) - start[edge])
    dy = (Y2 - Y1)[edge]
    x = X1[edge] + (row + 0.5 - Y1[edge]) * (X2 - X1)[edge] / dy
    d = dirn[edge]
    order = np.lexsort((x, row))
    row, x, d = row[order], x[order], d[order]
    w = np.cumsum(d)
    first = np.searchsorted(row, row, side="left")
    rank = np.arange(tot) - first
    filled = (w != 0) if rule == "nonzero" else (rank % 2 == 0)
    same = np.zeros(tot, bool)
    same[:-1] = row[:-1] == row[1:]
    sel = np.nonzero(filled & same)[0]
    c0 = np.clip(np.ceil(x[sel] - 0.5).astype(int), 0, W)
    c1 = np.clip(np.ceil(x[sel + 1] - 0.5).astype(int), 0, W)
    D = np.zeros((H, W + 1), np.int32)
    np.add.at(D, (row[sel], c0), 1)
    np.add.at(D, (row[sel], c1), -1)
    return np.cumsum(D, axis=1)[:, :W] > 0


def _bounds(polylists):
    pts = [np.array(p, float) for pl in polylists for p in pl]
    a = np.vstack(pts)
    return a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()


def fidelity_raster(svg_path, contours, scale=3):
    """Compara o SVG (referência Skia) com os contornos construídos, por rasterização."""
    ref = ref_elements(svg_path)
    mine = [_flat(c) for c in contours]
    rb = _bounds([p for p, _ in ref])
    mb = _bounds([mine])
    box = (min(rb[0], mb[0]) - 2, min(rb[1], mb[1]) - 2, max(rb[2], mb[2]) + 2, max(rb[3], mb[3]) + 2)
    A = np.zeros((int((box[3] - box[1]) * scale) + 2, int((box[2] - box[0]) * scale) + 2), bool)
    for polys, rule in ref:
        A |= raster(polys, box, scale, rule)
    B = raster(mine, box, scale, "nonzero")
    a = A.sum() / scale ** 2
    x = (A ^ B).sum() / scale ** 2
    dbox = max(abs(u - v) for u, v in zip(rb, mb))
    return dict(area=a, xor=x, xor_pct=100 * x / a if a else 0.0, dbox=dbox)

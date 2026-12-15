#!/usr/bin/env python3
"""Etapa 2: monta os UFOs (5 mestres x 2 estilos) a partir dos contornos da etapa 1.

Para cada estilo: glifos planos (margens pela régua R13 estendida), acentuados como componentes
(base + marcas, com as compensações medidas no próprio R13), âncoras derivadas dessas compensações,
features OpenType manuais (ccmp, liga, dlig, ss01, zero, locl), kerning (quando disponível)
e o designspace. Não toca em `heritage/` nem em `vetores/`.

Uso: python scripts/build_sources.py [--styles redonda,italico]
"""
import argparse, json, math, pickle, sys, unicodedata
from pathlib import Path
import numpy as np
import ufoLib2
from fontTools.designspaceLib import (DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor,
                                      AxisLabelDescriptor)
from fontTools.misc.transform import Transform

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.glyphdata import MASTERS
from arede_sans.inventory import cp_to_name, gf_names, ALTERNATES
from arede_sans.contours import bbox, translate, ellipse, rect
from arede_sans import metrics
from arede_sans.reference import ref_elements
from arede_sans.geom import flatten_prims
from arede_sans import kerning

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "build/gen"
SRC = ROOT / "sources"
VEC = ROOT / "heritage/r13/vetores"
UPM = 1000
WNAME = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold",
         700: "Bold", 800: "ExtraBold", 900: "Black"}
T_STROKE = dict(zip(range(100, 1000, 100), [25, 35, 45, 57, 69, 81.4, 95, 108, 121]))
SPACE_ADV = 180.0           # largura da entrepalavra (R13: 200 entre tintas, aqui 180 + margens)
ASC, DESC = 900, -280       # hhea/typo (comprimento de linha ~1,18 em); win calculado dos contornos
LIKE = {}
STYLES = {"redonda": dict(suffix="", fam="Roman", italic=False), "italico": dict(suffix="Italic", fam="Italic", italic=True)}

SPACING_ACCENT_SB = 40.0


def style_name(w, italic):
    if not italic:
        return WNAME[w]
    return "Italic" if w == 400 else f"{WNAME[w]} Italic"


def ps_style(w, italic):
    return ("Italic" if w == 400 else f"{WNAME[w]}Italic") if italic else WNAME[w]


def ufo_name(w, italic):
    return f"AredeSans-{ps_style(w, italic)}.ufo"
LIG_SB = {"f_i": ("f", "i"), "f_l": ("f", "l"), "f_f": ("f", "f"), "f_f_i": ("f", "i"), "f_f_l": ("f", "l"),
          "r_e.dlig": ("r", "e"), "a.alt": ("a", "a"), "zero.slash": ("0", "0")}

# em que âncora cada marca combinante encaixa; (nome da âncora na base, nome na marca, ponto de referência da marca)
TOP = set(range(0x300, 0x310)) | {0x311, 0x30F}
MARK_ANCHOR = {cp: "top" for cp in (0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x309, 0x30A, 0x30B, 0x30C)}
MARK_ANCHOR.update({0x323: "bottom", 0x326: "bottom", 0x327: "bottom", 0x328: "ogonek", 0x31B: "horn"})


def mark_ref(anchor, bb):
    """Ponto da própria marca (ancoragem `_nome`) em relação ao qual a posição é medida."""
    x0, y0, x1, y1 = bb
    cx = (x0 + x1) / 2
    if anchor == "top":
        return (cx, y0)
    if anchor in ("bottom", "ogonek"):
        return (cx, y1)
    return (0.0, 0.0)          # horn


def load_elems(style, cp=None, alt=None):
    f = (GEN / style / f"U+{cp:04X}.pkl") if cp is not None else (GEN / "alternativos" / f"{alt}.pkl")
    return pickle.loads(f.read_bytes())


def ring_numero(masters):
    """Anel do № romano (veio de raster): elipses concêntricas medidas no próprio R13, por mestre."""
    out = []
    for w in masters:
        polys, _ = ref_elements(VEC / "redonda" / str(w) / "U+2116.svg")[1]
        bbs = [(min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly))
               for poly in polys]
        bbs.sort(key=lambda b: (b[2] - b[0]) * (b[3] - b[1]), reverse=True)
        o, i = bbs[0], bbs[1]
        cx, cy = (o[0] + o[2]) / 2, (o[1] + o[3]) / 2
        out.append([ellipse(cx, cy, (o[2] - o[0]) / 2, (o[3] - o[1]) / 2, True),
                    ellipse((i[0] + i[2]) / 2, (i[1] + i[3]) / 2, (i[2] - i[0]) / 2, (i[3] - i[1]) / 2, False)])
    return out


def notdef(w):
    t = T_STROKE[w]
    return [rect(60, 0, 500, 700, True), rect(60 + t, t, 500 - t, 700 - t, False)]


def italic_angle(rec):
    """Ângulo do itálico (graus, negativo = inclinado à direita) pela borda esquerda de 'I' no mestre 400."""
    from arede_sans.metrics import profiles
    cs = rec["I"]["contours"][MASTERS.index(400)]
    ys, lo, hi = profiles(cs)
    m = (ys >= 120) & (ys <= 580) & ~np.isnan(lo)
    slope = np.polyfit(ys[m], lo[m], 1)[0]
    return -math.degrees(math.atan(slope))


def build_style(style, log):
    names = cp_to_name()
    comps = json.loads((ROOT / f"build/composites_{style}.json").read_text())
    nm = len(MASTERS)
    rec = {}                       # nome -> registro
    warn = []

    # ---------------------------------------------------------------- glifos planos
    def flat_of(E, ring=None):
        per = []
        for mi in range(nm):
            cs = []
            for k, el in enumerate(E):
                if el is None:
                    if ring is not None and k == 1:
                        cs += ring[mi]
                    continue
                cs += el[mi]
            per.append(cs)
        return per

    for cp, name in names.items():
        if cp in (0x20, 0xA0):
            continue
        E = load_elems(style, cp)
        c = comps.get(str(cp))
        if c and c["status"] == "ok":
            continue                                # componente: depois
        ring = ring_numero(MASTERS) if (style == "redonda" and cp == 0x2116) else None
        if any(e is None for e in E) and ring is None:
            warn.append(f"{name}: elemento nulo")
        rec[name] = dict(name=name, cp=cp, kind="mark" if 0x300 <= cp < 0x370 else "flat", contours=flat_of(E, ring))
    if style == "redonda":
        for fn, gname in ALTERNATES.items():
            E = load_elems(style, alt=fn[:-4])
            rec[gname] = dict(name=gname, cp=None, kind="flat", contours=flat_of(E))

    # ---------------------------------------------------------------- métricas dos glifos planos
    for r in rec.values():
        r["adv"], r["dx"], r["bbox"] = [], [], []
        for mi, w in enumerate(MASTERS):
            cs = r["contours"][mi]
            bb = bbox(cs)
            if bb is None:
                r["adv"].append(0.0); r["dx"].append(0.0); r["bbox"].append((0, 0, 0, 0)); continue
            if r["kind"] == "mark":
                r["adv"].append(0.0); r["dx"].append(0.0); r["bbox"].append(bb); continue
            nameg = r["name"]
            if nameg in LIG_SB:
                a, b = LIG_SB[nameg]
                l = metrics.sb62(a, w, style)[0]; rr = metrics.sb62(b, w, style)[1]
            elif r["cp"] is not None and unicodedata.category(chr(r["cp"])) == "Sk":
                f = metrics.weight_factor(w, style)
                l = rr = SPACING_ACCENT_SB * f
            else:
                ch = chr(r["cp"]) if r["cp"] is not None else None
                l, rr = metrics.sidebearings(ch, cs, w, style)
            dx = l - bb[0]
            r["dx"].append(dx)
            r["bbox"].append((bb[0] + dx, bb[1], bb[2] + dx, bb[3]))
            r["adv"].append(l + (bb[2] - bb[0]) + rr)
        r["contours"] = [translate(cs, r["dx"][mi]) for mi, cs in enumerate(r["contours"])]

    # ---------------------------------------------------------------- acentuados como componentes
    for cp, name in names.items():
        c = comps.get(str(cp))
        if not (c and c["status"] == "ok") or name in rec:
            continue
        base = names[c["base"]]
        marks = [(names[m["cp"]], m["cp"], m["off"]) for m in c["marks"]]
        b = rec[base]
        rec[name] = dict(name=name, cp=cp, kind="comp", base=base, adv=list(b["adv"]), bbox=None,
                         comps=[(mn, [(o[mi][0] + b["dx"][mi], o[mi][1]) for mi in range(nm)]) for mn, mcp, o in marks],
                         nfd=[c["base"]] + [m[1] for m in marks])
        # caixa: base + marcas deslocadas
        bbs = []
        for mi in range(nm):
            bb = [b["bbox"][mi]]
            for mn, offs in rec[name]["comps"]:
                x0, y0, x1, y1 = rec[mn]["bbox"][mi]
                bb.append((x0 + offs[mi][0], y0 + offs[mi][1], x1 + offs[mi][0], y1 + offs[mi][1]))
            bbs.append((min(q[0] for q in bb), min(q[1] for q in bb), max(q[2] for q in bb), max(q[3] for q in bb)))
        rec[name]["bbox"] = bbs

    # ---------------------------------------------------------------- âncoras (das compensações medidas)
    anchors = {n: {} for n in rec}               # nome -> {âncora: [(x,y) por mestre]}
    for mk, r in rec.items():
        if r["kind"] == "mark":
            a = MARK_ANCHOR.get(r["cp"])
            if a:
                anchors[mk]["_" + a] = [mark_ref(a, r["bbox"][mi]) for mi in range(nm)]
    # marcas do mesmo tipo (ex.: ponto abaixo, cedilha, vírgula) podem ter encaixes próprios no R13:
    # a âncora `_tipo` de cada marca é ajustada para que todas caiam na mesma âncora da base
    first = {}                                   # (base, cp_da_marca) -> posição absoluta com o ref atual
    for name, r in rec.items():
        if r["kind"] != "comp" or not r["comps"]:
            continue
        mn, offs = r["comps"][0]
        mcp = rec[mn]["cp"]
        a = MARK_ANCHOR.get(mcp)
        if a and "_" + a in anchors[mn] and len(r["comps"]) == 1:
            ref = anchors[mn]["_" + a]
            first[(r["base"], mcp)] = [(offs[mi][0] + ref[mi][0], offs[mi][1] + ref[mi][1]) for mi in range(nm)]
    by_type = {}
    for mcp, a in MARK_ANCHOR.items():
        by_type.setdefault(a, []).append(mcp)
    for a, cps in by_type.items():
        cps = sorted(c for c in cps if c in {r["cp"] for r in rec.values() if r["kind"] == "mark"})
        if len(cps) < 2:
            continue
        count = {c: sum(1 for (_, mc) in first if mc == c) for c in cps}
        bases = {c: {b for (b, mc) in first if mc == c} for c in cps}
        comps_ = []
        left = set(cps)
        while left:
            seed = min(left)
            cc = {seed}
            grew = True
            while grew:
                grew = False
                for c in list(left):
                    if c not in cc and any(bases[c] & bases[q] for q in cc):
                        cc.add(c)
                        grew = True
            comps_.append(sorted(cc))
            left -= cc
        for cc in comps_:
            if len(cc) < 2:
                continue
            start = max(cc, key=lambda c: count[c])
            settled = {start}
            todo = [c for c in cc if c != start]
            progress = True
            while todo and progress:
                progress = False
                for m in list(todo):
                    refm = next((q for q in sorted(settled) if any(mc == m and (bb, q) in first for (bb, mc) in first)), None)
                    if refm is None:
                        continue
                    dl = [[], []]
                    for (b, mc), pos in first.items():
                        if mc == m and (b, refm) in first:
                            q = first[(b, refm)]
                            dl[0].append([pos[mi][0] - q[mi][0] for mi in range(nm)])
                            dl[1].append([pos[mi][1] - q[mi][1] for mi in range(nm)])
                    med = [(float(np.median(np.array(dl[0])[:, mi])), float(np.median(np.array(dl[1])[:, mi]))) for mi in range(nm)]
                    if max(abs(x) + abs(y) for x, y in med) > 1.0:
                        mname = cp_to_name()[m]
                        anchors[mname]["_" + a] = [(anchors[mname]["_" + a][mi][0] - med[mi][0], anchors[mname]["_" + a][mi][1] - med[mi][1])
                                                   for mi in range(nm)]
                        i4 = MASTERS.index(400)
                        log.append(f"{style}: âncora _{a} de {mname} ajustada em ({med[i4][0]:.1f}, {med[i4][1]:.1f}) @400 para casar com a de {cp_to_name()[refm]}")
                        # as posições de `first` dessa marca passam a refletir o novo encaixe
                        for (b, mc) in list(first):
                            if mc == m:
                                first[(b, mc)] = [(first[(b, mc)][mi][0] - med[mi][0], first[(b, mc)][mi][1] - med[mi][1]) for mi in range(nm)]
                    settled.add(m)
                    todo.remove(m)
                    progress = True
    incons = []

    def put(target, anchor, pos, who):
        d = anchors.setdefault(target, {})
        prev = d.get(anchor)
        if prev is None:
            d[anchor] = pos
        else:
            err = max(abs(prev[mi][0] - pos[mi][0]) + abs(prev[mi][1] - pos[mi][1]) for mi in range(nm))
            if err > 1.0:
                incons.append((who, target, anchor, round(err, 2)))

    for name, r in rec.items():
        if r["kind"] != "comp":
            continue
        seq = [rec[mn]["cp"] for mn, _ in r["comps"]]
        kinds = [MARK_ANCHOR.get(c) for c in seq]
        for k, (mn, offs) in enumerate(r["comps"]):
            a = kinds[k]
            if not a:
                continue
            ref = anchors[mn]["_" + a]
            pos = [(offs[mi][0] + ref[mi][0], offs[mi][1] + ref[mi][1]) for mi in range(nm)]
            j = next((q for q in range(k - 1, -1, -1) if kinds[q] == a), None)
            if j is not None:                                   # empilhada sobre uma marca anterior do mesmo tipo
                pmn, poffs = r["comps"][j]
                put(pmn, a, [(pos[mi][0] - poffs[mi][0], pos[mi][1] - poffs[mi][1]) for mi in range(nm)], name)
            else:                                               # sobre a base (ou base já composta com marcas de outro tipo)
                carrier = r["base"] if k == 0 else names.get(
                    ord(unicodedata.normalize("NFC", "".join(chr(x) for x in r["nfd"][:k + 1]))[0])
                    if len(unicodedata.normalize("NFC", "".join(chr(x) for x in r["nfd"][:k + 1]))) == 1 else -1)
                if carrier in rec:
                    put(carrier, a, pos, name)
    if incons:
        log.append(f"{style}: {len(incons)} âncoras inconsistentes entre composições (>1 un): {incons[:12]}")
    log += [f"{style}: {w}" for w in warn]
    return rec, anchors


def ufo_for(style, rec, anchors, mi, order, features, kern):
    w = MASTERS[mi]
    st = STYLES[style]
    f = ufoLib2.Font()
    info = f.info
    fam = "Arede Sans"
    info.familyName = fam
    info.styleName = style_name(w, st["italic"])
    info.styleMapFamilyName = fam if w in (400, 700) else f"{fam} {WNAME[w]}"
    info.styleMapStyleName = ("bold " if w == 700 else "") + ("italic" if st["italic"] else "")
    info.styleMapStyleName = info.styleMapStyleName.strip() or "regular"
    info.unitsPerEm = UPM
    info.xHeight = 500
    info.capHeight = 700
    info.ascender = 800
    info.descender = -190
    info.versionMajor = 0
    info.versionMinor = 1
    info.copyright = "Copyright 2026 The Arede Sans Project Authors"
    info.openTypeNameDesigner = "Arede"
    info.openTypeOS2WeightClass = w
    info.openTypeOS2WidthClass = 5
    info.openTypeOS2Type = [3] if False else []
    info.openTypeOS2Selection = [7]                    # USE_TYPO_METRICS
    info.openTypeOS2TypoAscender = ASC
    info.openTypeOS2TypoDescender = DESC
    info.openTypeOS2TypoLineGap = 0
    info.openTypeHheaAscender = ASC
    info.openTypeHheaDescender = DESC
    info.openTypeHheaLineGap = 0
    ymax = max(r["bbox"][mi][3] for r in rec.values() if r["bbox"])
    ymin = min(r["bbox"][mi][1] for r in rec.values() if r["bbox"])
    info.openTypeOS2WinAscent = int(math.ceil(max(ymax, ASC)))
    info.openTypeOS2WinDescent = int(math.ceil(max(-ymin, -DESC)))
    info.postscriptFontName = f"AredeSans-{ps_style(w, st['italic'])}"
    if st["italic"]:
        info.italicAngle = st["angle"]
    info.postscriptUnderlinePosition = -100
    info.postscriptUnderlineThickness = 50

    # glifos
    nd = f.newGlyph(".notdef")
    nd.width = 560
    pen = nd.getPen()
    for c in notdef(w):
        draw(pen, c)
    for name in order:
        if name == ".notdef":
            continue
        if name in ("space", "nbspace"):
            g = f.newGlyph(name)
            g.width = SPACE_ADV
            g.unicodes = [0x20] if name == "space" else [0xA0]
            continue
        r = rec[name]
        g = f.newGlyph(name)
        g.width = round(r["adv"][mi])
        if r["cp"] is not None:
            g.unicodes = [r["cp"]]
        if r["kind"] == "comp":
            g.components.append(ufoLib2.objects.Component(r["base"]))
            for mn, offs in r["comps"]:
                g.components.append(ufoLib2.objects.Component(mn, transformation=Transform(1, 0, 0, 1, offs[mi][0], offs[mi][1])))
        else:
            pen = g.getPen()
            for c in r["contours"][mi]:
                draw(pen, c)
        for an, ps in anchors.get(name, {}).items():
            g.appendAnchor({"name": an, "x": ps[mi][0], "y": ps[mi][1]})
    f.lib["public.glyphOrder"] = order
    cats = {}
    for name in order:
        if name in rec and rec[name]["kind"] == "mark":
            cats[name] = "mark"
        elif name in ("f_i", "f_l", "f_f", "f_f_i", "f_f_l", "r_e.dlig"):
            cats[name] = "ligature"
        elif name != ".notdef":
            cats[name] = "base"
    f.lib["public.openTypeCategories"] = cats
    f.features.text = features
    if kern:
        f.groups.update(kern["groups"])
        f.kerning.update({tuple(k): v[mi] for k, v in kern["pairs"].items()})
    return f


def draw(pen, contour):
    p0 = contour[0][1]
    pen.moveTo((float(p0[0]), float(p0[1])))
    for prim in contour:
        if prim[0] == "L":
            e = prim[2]
            if abs(e[0] - prim[1][0]) < 1e-9 and abs(e[1] - prim[1][1]) < 1e-9:
                continue
            pen.lineTo((float(e[0]), float(e[1])))
        else:
            pen.curveTo(*[(float(q[0]), float(q[1])) for q in prim[2:]])
    pen.closePath()


def make_features(style, rec):
    marks_top = [n for n, r in rec.items() if r["kind"] == "mark" and MARK_ANCHOR.get(r["cp"]) == "top"]
    marks_all = [n for n, r in rec.items() if r["kind"] == "mark"]
    out = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "languagesystem latn ROM;", "languagesystem latn MOL;", ""]
    out += [f"@TopMarks = [{' '.join(sorted(marks_top))}];", f"@AllMarks = [{' '.join(sorted(marks_all))}];", ""]
    out += ["feature ccmp {",
            "    lookup ccmp_dotless {",
            "        sub i' @TopMarks by idotless;",
            "        sub i' @AllMarks @TopMarks by idotless;",
            "        sub j' @TopMarks by jdotless;",
            "        sub j' @AllMarks @TopMarks by jdotless;",
            "    } ccmp_dotless;",
            "} ccmp;", ""]
    out += ["feature locl {",
            "    script latn;",
            "    language ROM exclude_dflt;",
            "    sub scedilla by scommaaccent;",
            "    sub Scedilla by Scommaaccent;",
            "    language MOL exclude_dflt;",
            "    sub scedilla by scommaaccent;",
            "    sub Scedilla by Scommaaccent;",
            "} locl;", ""]
    if style == "redonda":
        out += ["feature liga {",
                "    sub f f i by f_f_i;", "    sub f f l by f_f_l;", "    sub f f by f_f;",
                "    sub f i by f_i;", "    sub f l by f_l;",
                "} liga;", "",
                "feature dlig {", "    sub r e by r_e.dlig;", "} dlig;", "",
                "feature ss01 {",
                "    featureNames {",
                '        name "a with foot";',
                "    };",
                "    sub a by a.alt;",
                "} ss01;", "",
                "feature zero {", "    sub zero by zero.slash;", "} zero;", ""]
    return "\n".join(out)


def write_designspace(style, order):
    st = STYLES[style]
    ds = DesignSpaceDocument()
    ax = AxisDescriptor()
    ax.name, ax.tag = "Weight", "wght"
    ax.minimum, ax.default, ax.maximum = 100, 400, 900
    ax.labelNames = {"en": "Weight"}
    ax.axisLabels = [AxisLabelDescriptor(name=WNAME[w], userValue=w, elidable=(w == 400),
                                         linkedUserValue=700 if w == 400 else None) for w in sorted(WNAME)]
    ds.addAxis(ax)
    base = "AredeSans" + ("-Italic" if st["italic"] else "")
    for w in MASTERS:
        s = SourceDescriptor()
        s.filename = ufo_name(w, st["italic"])
        s.name = f"master_{w}"
        s.familyName = "Arede Sans"
        s.styleName = style_name(w, st["italic"])
        s.location = {"Weight": w}
        ds.addSource(s)
    for w in sorted(WNAME):
        i = InstanceDescriptor()
        i.familyName = "Arede Sans"
        i.styleName = style_name(w, st["italic"])
        i.name = f"instance_{w}"
        i.location = {"Weight": w}
        i.styleMapFamilyName = "Arede Sans" if w in (400, 700) else f"Arede Sans {WNAME[w]}"
        i.styleMapStyleName = ("bold " if w == 700 else "") + ("italic" if st["italic"] else "")
        i.styleMapStyleName = i.styleMapStyleName.strip() or "regular"
        ds.addInstance(i)
    path = SRC / f"{base}.designspace"
    ds.write(path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--styles", default="redonda,italico")
    ap.add_argument("--no-kern", action="store_true")
    a = ap.parse_args()
    SRC.mkdir(exist_ok=True)
    log = []
    gnames = gf_names()
    for style in a.styles.split(","):
        rec, anchors = build_style(style, log)
        st = STYLES[style]
        if st["italic"]:
            st["angle"] = round(italic_angle(rec), 2)
            log.append(f"italico: ângulo medido {st['angle']}°")
        order = [".notdef"] + [n for n, cp in gnames.items() if cp is not None and (n in rec or n in ("space", "nbspace"))]
        if style == "redonda":
            order += [g for g in ALTERNATES.values()]
        kern = None
        if not a.no_kern:
            group_of = {}
            for n, r in rec.items():
                base = n if r["kind"] != "comp" else r["base"]
                base = {"idotless": "i", "jdotless": "j"}.get(base, base)
                group_of[n] = base if base in kerning.LETTERS and (r["kind"] == "comp" or n == base) else None
                if n in kerning.PUNCT:
                    group_of[n] = n
            kern = kerning.make_kern(rec, MASTERS, group_of, like=LIKE.get("redonda") if style != "redonda" else None)
            LIKE[style] = dict(kern)
            nz = [(k, v) for k, v in kern["pairs"].items() if any(v)]
            kern["pairs"] = dict(nz)
            log.append(f"{style}: {len(kern['pairs'])} pares de classes de kerning, {len(kern['groups'])} classes, fator óptico {kern['factor'] if kern['factor'] is not None else 'herdado do romano'}")
        features = make_features(style, rec)
        for mi, w in enumerate(MASTERS):
            f = ufo_for(style, rec, anchors, mi, order, features, kern)
            fn = SRC / ufo_name(w, st["italic"])
            if fn.exists():
                import shutil
                shutil.rmtree(fn)
            f.save(fn)
        write_designspace(style, order)
        log.append(f"{style}: {len(order)} glifos, {sum(1 for r in rec.values() if r['kind']=='comp')} componentes, "
                   f"{sum(len(v) for v in anchors.values())} âncoras")
    print("\n".join(log))


if __name__ == "__main__":
    main()

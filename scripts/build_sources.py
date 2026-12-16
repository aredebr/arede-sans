#!/usr/bin/env python3
"""Etapa 2: monta os UFOs (5 mestres x 2 estilos) a partir dos contornos da etapa 1.

Para cada estilo: glifos planos (margens pela régua R13 estendida), acentuados como componentes
(base + marcas, com as compensações medidas no próprio R13), âncoras derivadas dessas compensações,
features OpenType manuais (ccmp, liga, dlig, ss01, zero, locl), kerning (quando disponível)
e o designspace. Não toca em `heritage/` nem em `vetores/`.

Uso: python scripts/build_sources.py [--styles redonda,italico]
"""
import argparse, json, math, os, pickle, sys, unicodedata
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
from arede_sans import optica

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "build/gen"
SRC = Path(os.environ["ARDE_SRC"]) if os.environ.get("ARDE_SRC") else ROOT / "sources"
VEC = ROOT / "heritage/r13/vetores"
UPM = 1000
WNAME = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold",
         700: "Bold", 800: "ExtraBold", 900: "Black"}
T_STROKE = dict(zip(range(100, 1000, 100), [25, 35, 45, 57, 69, 81.4, 95, 108, 121]))
SPACE_ADV = float(os.environ.get("ARDE_SPACE", 200.0))   # largura da entrepalavra (R13: 200 entre tintas, aqui 180 + margens)
ASC, DESC = 910, -290       # hhea/typo (soma 1,2 em, mínimo do Google Fonts; typoAscender acima de Agrave); win calculado dos contornos
WIN = (0, 0)               # (winAscent, winDescent) da família inteira, calculado em main
LIKE = {}
STYLES = {"redonda": dict(suffix="", fam="Roman", italic=False), "italico": dict(suffix="Italic", fam="Italic", italic=True)}

SPACING_ACCENT_SB = 40.0
DIGITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "zero.slash"]
CASE_GLYPHS = ["hyphen", "endash", "emdash", "periodcentered", "bullet", "guillemotleft", "guillemotright",
               "guilsinglleft", "guilsinglright"]
MATH_AXIS = 330.0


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
MARK_ANCHOR.update({0x323: "bottom", 0x326: "cedilla", 0x327: "cedilla", 0x328: "ogonek", 0x31B: "horn"})


def mark_ref(anchor, bb):
    """Ponto da própria marca (ancoragem `_nome`) em relação ao qual a posição é medida."""
    x0, y0, x1, y1 = bb
    cx = (x0 + x1) / 2
    if anchor == "top":
        return (cx, y0)
    if anchor in ("bottom", "ogonek", "cedilla"):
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
        E = optica.remap(style, f"U+{cp:04X}.pkl", load_elems(style, cp), MASTERS)
        c = comps.get(str(cp))
        if c and c["status"] == "ok":
            continue                                # componente: depois
        ring = ring_numero([optica.peso_fonte(w) for w in MASTERS]) if (style == "redonda" and cp == 0x2116) else None
        if any(e is None for e in E) and ring is None:
            warn.append(f"{name}: elemento nulo")
        rec[name] = dict(name=name, cp=cp, kind="mark" if 0x300 <= cp < 0x370 else "flat", contours=flat_of(E, ring))
    if style == "redonda":
        for fn, gname in ALTERNATES.items():
            E = optica.remap("alternativos", f"{fn[:-4]}.pkl", load_elems(style, alt=fn[:-4]), MASTERS)
            rec[gname] = dict(name=gname, cp=None, kind="flat", contours=flat_of(E))

    if optica.P.get("extras"):
        extras_planos(rec, names)

    # ---------------------------------------------------------------- investigação óptica (0.003; inativa sem ARDE_EXP)
    if optica.active():
        slant0 = math.tan(math.radians(-italic_angle(rec))) if STYLES[style]["italic"] else 0.0
        n2c = {v: k for k, v in names.items()}
        from arede_sans import encontros
        optica.apply(style, rec, MASTERS, slant0, n2c, log, extra=encontros.hook())

    # ---------------------------------------------------------------- métricas dos glifos planos
    # espaçamento óptico (metrics.optical_margins): no itálico a medida é feita no desenho desinclinado
    slant = math.tan(math.radians(-italic_angle(rec))) if STYLES[style]["italic"] else 0.0
    for r in rec.values():
        r["adv"], r["dx"], r["bbox"], r["sbl"], r["sbr"] = [], [], [], [], []
    todo = [r for r in rec.values() if r["name"] not in LIG_SB]
    for r in todo + [r for r in rec.values() if r["name"] in LIG_SB]:
        for mi, w in enumerate(MASTERS):
            cs = r["contours"][mi]
            bb = bbox(cs)
            if bb is None:
                r["adv"].append(0.0); r["dx"].append(0.0); r["bbox"].append((0, 0, 0, 0)); r["sbl"].append(0.0); r["sbr"].append(0.0); continue
            if r["kind"] == "mark":
                r["adv"].append(0.0); r["dx"].append(0.0); r["bbox"].append(bb); r["sbl"].append(0.0); r["sbr"].append(0.0); continue
            nameg = r["name"]
            u0, u1 = bb[0], bb[2]
            if nameg in LIG_SB:
                a_, b_ = LIG_SB[nameg]
                l, rr = rec[names[ord(a_)]]["sbl"][mi], rec[names[ord(b_)]]["sbr"][mi]
            elif r["cp"] is not None and unicodedata.category(chr(r["cp"])) == "Sk":
                f = metrics.weight_factor(w, style)
                l = rr = SPACING_ACCENT_SB * f
            else:
                ch = chr(r["cp"]) if r["cp"] is not None else None
                om = metrics.optical_margins(ch, cs, w, style, slant)
                if om is not None:
                    l, rr, u0, u1 = om
                else:
                    l, rr = metrics.legacy_margins(ch, cs, w, style)
                    if slant:
                        u0, u1 = metrics.deslant_extent(cs, slant)
            dx = l - u0
            r["dx"].append(dx)
            r["bbox"].append((bb[0] + dx, bb[1], bb[2] + dx, bb[3]))
            r["adv"].append(l + (u1 - u0) + rr)
            r["sbl"].append(l)
            r["sbr"].append(rr)
        r["contours"] = [translate(cs, r["dx"][mi]) for mi, cs in enumerate(r["contours"])]

    if optica.P.get("matematica"):
        largura_matematica(rec, slant)
    if optica.P.get("numerais"):
        margens_um(rec)

    # ---------------------------------------------------------------- acentuados como componentes
    for cp, name in names.items():
        c = comps.get(str(cp))
        if not (c and c["status"] == "ok") or name in rec:
            continue
        base = names[c["base"]]
        marks = [(names[m["cp"]], m["cp"], m["off"]) for m in c["marks"]]
        b = rec[base]
        mms = b.get("optica", {}).get("mark_maps")
        xms = b.get("optica", {}).get("xmaps")
        if mms is not None or xms is not None:    # base transformada (0.003): a marca acompanha o encaixe
            moved = []
            for mn_, mcp_, o_ in marks:
                o2 = []
                for mi in range(nm):
                    a_ = MARK_ANCHOR.get(mcp_)
                    bbm = rec[mn_]["bbox"][mi]
                    rx, ry = mark_ref(a_, bbm) if a_ and a_ != "horn" else ((bbm[0] + bbm[2]) / 2, (bbm[1] + bbm[3]) / 2)
                    px, py = o_[mi][0] + rx, o_[mi][1] + ry
                    qx, qy = mms[mi](px, py) if mms is not None and mms[mi] is not None else (px, py)
                    if xms is not None and xms[mi] is not None:
                        qx = xms[mi](qx, qy)
                    o2.append((o_[mi][0] + qx - px, o_[mi][1] + qy - py))
                moved.append((mn_, mcp_, o2))
            marks = moved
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

    if optica.P.get("extras"):
        extras_componentes(rec, names, slant)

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

    # ---------------------------------------------------------------- âncoras para todas as letras base
    # O R13 só fixa a posição das marcas nas combinações precompostas. Para que qualquer letra receba qualquer
    # marca combinante (sequências decompostas), as âncoras das demais letras seguem as relações medidas no R13:
    # top = centro da região superior + folga acima do topo; bottom (ponto abaixo) = abaixo da base;
    # cedilla (cedilha e vírgula) = dentro da base, levemente à esquerda do centro.
    from arede_sans.metrics import profiles

    def region_center(cs, y_lo, y_hi):
        ys_, lo_, hi_ = profiles(cs, 10.0)
        m = (ys_ >= y_lo) & (ys_ <= y_hi) & ~np.isnan(lo_)
        return float((lo_[m].min() + hi_[m].max()) / 2) if m.any() else None

    def latin_flat(n):
        r = rec[n]
        return (r["kind"] == "flat" and r["cp"] is not None and unicodedata.category(chr(r["cp"])) in ("Lu", "Ll")
                and unicodedata.name(chr(r["cp"]), "").startswith("LATIN"))

    carriers = [n for n in rec if latin_flat(n)]
    med = {}
    for mi in range(nm):
        gt, gb, gc, dc_ = [], [], [], []
        for n in carriers:
            bb = rec[n]["bbox"][mi]
            ctr = (bb[0] + bb[2]) / 2
            a = anchors.get(n, {})
            if "top" in a:
                gt.append(a["top"][mi][1] - bb[3])
            if "bottom" in a:
                gb.append(bb[1] - a["bottom"][mi][1])
            if "cedilla" in a:
                gc.append(a["cedilla"][mi][1] - bb[1])
                dc_.append(a["cedilla"][mi][0] - ctr)
        med[mi] = dict(top=float(np.median(gt)), bottom=float(np.median(gb)), ced=float(np.median(gc)), ced_dx=float(np.median(dc_)))
    added = 0
    for n in carriers + ["idotless", "jdotless"]:
        if n not in rec or n in ("i", "j") and False:
            continue
        a = anchors.setdefault(n, {})
        want = {"top": n not in ("i", "j"), "bottom": True, "cedilla": True}
        for key, need in want.items():
            if not need or key in a:
                continue
            pos = []
            for mi in range(nm):
                cs = rec[n]["contours"][mi]
                bb = rec[n]["bbox"][mi]
                if key == "top":
                    x = region_center(cs, bb[3] - 80, bb[3])
                    pos.append((x if x is not None else (bb[0] + bb[2]) / 2, bb[3] + med[mi]["top"]))
                else:
                    x = region_center(cs, bb[1], bb[1] + 80)
                    x = x if x is not None else (bb[0] + bb[2]) / 2
                    if key == "bottom":
                        pos.append((x, bb[1] - med[mi]["bottom"]))
                    else:
                        pos.append((x + med[mi]["ced_dx"], bb[1] + med[mi]["ced"]))
            a[key] = pos
            added += 1
    log.append(f"{style}: {added} âncoras geradas para letras sem composição (top/bottom/cedilla)")
    # marcas superiores empilháveis: toda marca `top` ganha também a âncora `top` (mkmk), com a folga das já medidas
    tops = [n for n, r in rec.items() if r["kind"] == "mark" and MARK_ANCHOR.get(r["cp"]) == "top"]
    mark_gap = [float(np.median([anchors[n]["top"][mi][1] - rec[n]["bbox"][mi][3] for n in tops if "top" in anchors.get(n, {})]))
                for mi in range(nm)]
    stacked = 0
    for n in tops:
        if "top" not in anchors[n]:
            anchors[n]["top"] = [(anchors[n]["_top"][mi][0], rec[n]["bbox"][mi][3] + mark_gap[mi]) for mi in range(nm)]
            stacked += 1
    log.append(f"{style}: {stacked} marcas superiores ganharam âncora de empilhamento")

    # ---------------------------------------------------------------- auxiliares do Google Fonts
    # caroncomb.alt: forma do caron para l, d, t, L; a R13 usa o caron comum, então a forma é a mesma
    # (o glifo existe para o encaixe dos casos e para uma eventual forma apostrofada futura)
    import copy
    alt = copy.deepcopy(rec["caroncomb"])
    alt["name"], alt["cp"] = "caroncomb.alt", None
    rec["caroncomb.alt"] = alt
    anchors["caroncomb.alt"] = copy.deepcopy(anchors["caroncomb"])
    for gname in ("Lcaron", "dcaron", "lcaron", "tcaron"):
        rec[gname]["comps"] = [("caroncomb.alt" if mn == "caroncomb" else mn, offs) for mn, offs in rec[gname]["comps"]]

    # círculo pontilhado (U+25CC): 12 pontos do próprio ponto da família num anel
    Rc, NDOT = 265.0, 12
    dc = dict(name="dottedcircle", cp=0x25CC, kind="flat", contours=[], adv=[], dx=[0.0] * nm, bbox=[])
    for mi, w in enumerate(MASTERS):
        pb = rec["period"]["bbox"][mi]
        pcx, pcy = (pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2
        rmax = max(pb[2] - pb[0], pb[3] - pb[1]) / 2
        sbw = SPACING_ACCENT_SB * metrics.weight_factor(w, style)
        adv = 2 * (Rc + rmax + sbw)
        cx, cy = adv / 2, 350.0
        cs = []
        for k in range(NDOT):
            th = math.pi / 2 + 2 * math.pi * k / NDOT
            cs += translate(rec["period"]["contours"][mi], cx + Rc * math.cos(th) - pcx, cy + Rc * math.sin(th) - pcy)
        dc["contours"].append(cs)
        dc["adv"].append(adv)
        dc["bbox"].append(bbox(cs))
    rec["dottedcircle"] = dc
    anchors["dottedcircle"] = {}
    for an in ("top", "bottom", "cedilla"):
        if an in anchors.get("O", {}):
            anchors["dottedcircle"][an] = [(anchors["O"][an][mi][0] - rec["O"]["adv"][mi] / 2 + dc["adv"][mi] / 2, anchors["O"][an][mi][1])
                                           for mi in range(nm)]
    # ogonek e corno no círculo pontilhado: mesma relação com a borda e o topo/base que numa letra que já os tem
    for an, ref, edge in (("ogonek", "U", 1), ("horn", "O", 3)):
        if an in anchors.get(ref, {}):
            anchors["dottedcircle"][an] = [(dc["bbox"][mi][2] - (rec[ref]["bbox"][mi][2] - anchors[ref][an][mi][0]),
                                            anchors[ref][an][mi][1] - rec[ref]["bbox"][mi][edge] + dc["bbox"][mi][edge])
                                           for mi in range(nm)]
    # figuras tabulares (tnum) e sinais para versais (case): derivados por deslocamento horizontal/vertical dos
    # próprios glifos, sem desenho novo. Figuras tabulares: largura única (a maior) com a figura centralizada.
    digs = [d for d in DIGITS if d in rec]
    tf_adv = [max(rec[d]["adv"][mi] for d in DIGITS[:10]) for mi in range(nm)]
    for d in digs:
        s = rec[d]
        dxs = [(tf_adv[mi] - s["adv"][mi]) / 2 for mi in range(nm)]
        rec[d + ".tf"] = dict(name=d + ".tf", cp=None, kind="flat", dx=[0.0] * nm, adv=list(tf_adv),
                              contours=[translate(s["contours"][mi], dxs[mi]) for mi in range(nm)],
                              bbox=[(q[0] + dxs[mi], q[1], q[2] + dxs[mi], q[3]) for mi, q in enumerate(s["bbox"])])
    # case: sinais centrados na altura das minúsculas passam ao eixo dos sinais matemáticos (330), onde ficam entre versais
    for c in CASE_GLYPHS:
        if c in rec:
            s = rec[c]
            dys = [MATH_AXIS - (q[1] + q[3]) / 2 for q in s["bbox"]]
            rec[c + ".case"] = dict(name=c + ".case", cp=None, kind="flat", dx=[0.0] * nm, adv=list(s["adv"]),
                                    contours=[translate(s["contours"][mi], 0.0, dys[mi]) for mi in range(nm)],
                                    bbox=[(q[0], q[1] + dys[mi], q[2], q[3] + dys[mi]) for mi, q in enumerate(s["bbox"])])
    # pontos de divisão das ligaduras (caret_N) para seleção e cursor de texto
    for lg in [n for n in rec if n.split(".")[0].count("_")]:
        parts = lg.split(".")[0].split("_")
        for k in range(1, len(parts)):
            anchors.setdefault(lg, {})[f"caret_{k}"] = [
                (rec[lg]["adv"][mi] * sum(rec[q]["adv"][mi] for q in parts[:k]) / sum(rec[q]["adv"][mi] for q in parts), 0.0)
                for mi in range(nm)]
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
    info.xHeight = int(round(optica.xh()))
    info.capHeight = 700
    info.ascender = 800
    info.descender = -190
    info.versionMajor = int(optica.P.get("major", 0))
    info.versionMinor = int(optica.P.get("version", 2))
    info.copyright = "Copyright 2026 The Arede Sans Project Authors (https://github.com/aredebr/arede-sans)"
    info.openTypeNameLicense = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                                "This license is available with a FAQ at: https://openfontlicense.org")
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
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
    info.openTypeOS2WinAscent, info.openTypeOS2WinDescent = WIN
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
            g.width = round(SPACE_ADV * optica.spacing_factor())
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


def margens_um(rec):
    """O 1 proporcional da R13 tem pé largo e margens de 7 a 8 unidades: em 111 ou 11:11 os pés se
    encostavam (no Black viravam uma barra só). As margens passam a 70% das do H, de cada lado."""
    for n in ("one",):
        r = rec.get(n)
        if r is None:
            continue
        for mi in range(len(MASTERS)):
            alvo = 0.7 * rec["H"]["sbl"][mi]
            d = alvo - r["sbl"][mi]
            if d <= 0:
                continue
            r["contours"][mi] = translate(r["contours"][mi], d)
            r["dx"][mi] += d
            x0, y0, x1, y1 = r["bbox"][mi]
            r["bbox"][mi] = (x0 + d, y0, x1 + d, y1)
            r["sbl"][mi] += d
            r["sbr"][mi] += d
            r["adv"][mi] += 2 * d


MATEMATICA = ("plus", "minus", "multiply", "divide", "equal", "notequal", "less", "greater", "lessequal",
              "greaterequal", "plusminus", "logicalnot", "approxequal")


def largura_matematica(rec, slant):
    """Sinais matemáticos com a mesma largura (a do +), centrados: em planilhas e tabelas eles se alinham
    entre si como os numerais tabulares. O ≈ e o ¬, mais largos que o +, estreitam o mínimo necessário
    (até ~6%) para manter respiro dos lados."""
    pl = rec["plus"]
    for mi in range(len(MASTERS)):
        W, sbp = pl["adv"][mi], pl["sbl"][mi]
        for n in MATEMATICA:
            r = rec.get(n)
            if r is None or n == "plus":
                continue
            cs = r["contours"][mi]
            u0, u1 = metrics.deslant_extent(cs, slant) if slant else (bbox(cs)[0], bbox(cs)[2])
            ink = u1 - u0
            alvo = min(ink, W - 1.1 * sbp)
            k = alvo / ink
            c = (u0 + u1) / 2
            nl = (W - alvo) / 2

            def mv(q, k=k, c=c, nl=nl, alvo=alvo):
                x, y = float(q[0]), float(q[1])
                xd = x - slant * y
                xd = nl + alvo / 2 + (xd - c) * k
                return np.array([xd + slant * y, y])

            cs = [[(pr[0],) + tuple(mv(q) for q in pr[1:]) for pr in cc] for cc in cs]
            r["contours"][mi] = cs
            b = bbox(cs)
            r["adv"][mi] = W
            r["sbl"][mi] = nl
            r["sbr"][mi] = W - nl - alvo
            r["bbox"][mi] = b


# ---------------------------------------------------------------- glifos acrescentados à R13 (0.004)
EXTRAS = ("ldot", "Ldot", "zerosuperior", "zeroinferior")
def _corridas(cs, y):
    xs = []
    for c in cs:
        P = flatten_prims(c, 24)
        Q = np.roll(P, -1, axis=0)
        for p, q in zip(P, Q):
            if (p[1] - y) * (q[1] - y) < 0:
                xs.append(p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
    xs.sort()
    return [xs[i + 1] - xs[i] for i in range(0, len(xs) - 1, 2)]


def extras_planos(rec, names):
    """⁰ e ₀, que faltavam entre os numerais superiores e inferiores da R13: o 0 reduzido à altura do ¹
    e com o traço engrossado até o do ¹ (a medida é feita no próprio ¹, mestre a mestre)."""
    from arede_sans.optica import offset
    z, one, sup, inf = rec["zero"], rec["one"], rec["onesuperior"], rec["oneinferior"]
    cs_sup, cs_inf = [], []
    for mi in range(len(MASTERS)):
        b1, bs, bi = bbox(one["contours"][mi]), bbox(sup["contours"][mi]), bbox(inf["contours"][mi])
        s_ = (bs[3] - bs[1]) / (b1[3] - b1[1])
        t1 = _corridas(one["contours"][mi], (b1[1] + b1[3]) / 2)
        ts = _corridas(sup["contours"][mi], (bs[1] + bs[3]) / 2)
        T1, Ts = (min(t1) if t1 else 0.0), (min(ts) if ts else 0.0)
        bz = bbox(z["contours"][mi])
        cs = [[(pr[0],) + tuple(np.array([float(q[0]) * s_, (float(q[1]) - bz[1]) * s_ + bs[1]]) for q in pr[1:])
               for pr in c] for c in z["contours"][mi]]
        extra = (Ts - s_ * T1) / 2.0
        if abs(extra) > 0.2:
            cs = offset(cs, lambda nx, ny, x, y, ci, pj, e=extra: -e, skip=set())
        b2 = bbox(cs)
        dy = bs[1] - b2[1]                  # a mesma linha de base do ¹ (o engrossamento passa um pouco)
        cs = [[(pr[0],) + tuple(np.asarray(q, float) + np.array([0.0, dy]) for q in pr[1:]) for pr in c] for c in cs]
        cs_sup.append(cs)
        dyi = bi[1] - bs[1]
        cs_inf.append([[(pr[0],) + tuple(np.asarray(q, float) + np.array([0.0, dyi]) for q in pr[1:]) for pr in c]
                       for c in cs])
    rec["zerosuperior"] = dict(name="zerosuperior", cp=0x2070, kind="flat", contours=cs_sup)
    rec["zeroinferior"] = dict(name="zeroinferior", cp=0x2080, kind="flat", contours=cs_inf)


def extras_componentes(rec, names, slant):
    """ŀ e Ŀ (l e L com ponto central), que faltavam na R13."""
    nm = len(MASTERS)
    pc = rec["periodcentered"]
    for nome, cp, base, alto in (("ldot", 0x140, "l", False), ("Ldot", 0x13F, "L", True)):
        b = rec[base]
        offs, adv, bbs = [], [], []
        for mi, w in enumerate(MASTERS):
            T = optica.T_master(w)
            x0, y0, x1, y1 = b["bbox"][mi]
            px0, py0, px1, py1 = pc["bbox"][mi]
            dy = (350.0 - (py0 + py1) / 2) if alto else 0.0
            cy = (py0 + py1) / 2 + dy
            if alto:
                # dentro do L, logo depois da haste (na altura do meio das maiúsculas)
                xh0 = x0 + slant * cy
                dx = xh0 + T + 0.9 * T - (px0 + slant * cy)
                a_ = b["adv"][mi]
            else:
                # à direita do l, com o espaço de uma contraforma estreita
                xh1 = x1 - slant * (y1 - cy)
                dx = xh1 + 0.75 * T + 35 - (px0)
                a_ = px1 + dx + b["sbr"][mi]
            offs.append((dx, dy))
            adv.append(a_)
            bbs.append((min(x0, px0 + dx), min(y0, py0 + dy), max(x1, px1 + dx), max(y1, py1 + dy)))
        rec[nome] = dict(name=nome, cp=cp, kind="comp", base=base, adv=adv, bbox=bbs,
                         comps=[("periodcentered", offs)], nfd=[ord(base)])


def make_features(style, rec):
    marks_top = [n for n, r in rec.items() if r["kind"] == "mark" and MARK_ANCHOR.get(r["cp"]) == "top"]
    marks_all = [n for n, r in rec.items() if r["kind"] == "mark"]
    out = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "languagesystem latn ROM;", "languagesystem latn MOL;", ""]
    marks_top.append("caroncomb.alt")
    out += [f"@TopMarks = [{' '.join(sorted(marks_top))}];", f"@AllMarks = [{' '.join(sorted(marks_all))}];", ""]
    out += ["feature ccmp {",
            "    lookup ccmp_dotless {",
            "        sub i' @TopMarks by idotless;",
            "        sub i' @AllMarks @TopMarks by idotless;",
            "        sub j' @TopMarks by jdotless;",
            "        sub j' @AllMarks @TopMarks by jdotless;",
            "    } ccmp_dotless;",
            "    lookup ccmp_alt_caron {",
            "        sub [l d t L] caroncomb' by caroncomb.alt;",
            "    } ccmp_alt_caron;",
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
    tf = [d for d in DIGITS if d + ".tf" in rec]
    out += ["feature tnum {"] + [f"    sub {d} by {d}.tf;" for d in tf] + ["} tnum;", ""]
    cs = [c for c in CASE_GLYPHS if c + ".case" in rec]
    out += ["feature case {"] + [f"    sub {c} by {c}.case;" for c in cs] + ["} case;", ""]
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
                "feature zero {", "    sub zero by zero.slash;", "    sub zero.tf by zero.slash.tf;", "} zero;", ""]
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
    built = []
    for style in a.styles.split(","):
        rec, anchors = build_style(style, log)
        st = STYLES[style]
        if st["italic"]:
            st["angle"] = round(italic_angle(rec), 2)
            log.append(f"italico: ângulo medido {st['angle']}°")
        order = [".notdef"] + [n for n, cp in gnames.items() if cp is not None and (n in rec or n in ("space", "nbspace"))]
        if style == "redonda":
            order += [g for g in ALTERNATES.values()]
        order += ["caroncomb.alt", "dottedcircle"]
        order += [n for n in EXTRAS if n in rec]
        order += [n for n in rec if n.endswith(".tf")] + [n for n in rec if n.endswith(".case")]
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
        built.append((style, rec, anchors, order, kern, features))
    global WIN
    ext = [(r["bbox"][mi][1], r["bbox"][mi][3]) for _, rec_, _, _, _, _ in built for r in rec_.values() if r.get("bbox") for mi in range(len(MASTERS))]
    WIN = (int(math.ceil(max(max(e[1] for e in ext), ASC))) + 6, int(math.ceil(max(-min(e[0] for e in ext), -DESC))) + 6)
    log.append(f"win da família: {WIN}")
    for style, rec, anchors, order, kern, features in built:
        st = STYLES[style]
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

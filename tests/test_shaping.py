#!/usr/bin/env python3
"""Testes de modelagem (HarfBuzz) das fontes variáveis da Arede Sans: ccmp, liga, locl, ss01, zero, dlig,
posicionamento de marcas (mark/mkmk), caron alternativo, círculo pontilhado e kerning.

Uso: python tests/test_shaping.py   (ou pytest tests/)
"""
import os
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = Path(os.environ["ARDE_FONTS_DIR"]) if os.environ.get("ARDE_FONTS_DIR") else ROOT / "fonts/variable"
FONTS = {"roman": FONTS_DIR / "AredeSans[wght].ttf", "italic": FONTS_DIR / "AredeSans-Italic[wght].ttf"}
ACUTE, CIRC, CARON, DOTBELOW, DOTTED = chr(0x301), chr(0x302), chr(0x30C), chr(0x323), chr(0x25CC)
SCEDILLA, SCEDILLA_UP = chr(0x15F), chr(0x15E)


def shape(style, text, features=None, wght=400, lang=None):
    face = hb.Face(hb.Blob.from_file_path(str(FONTS[style])))
    font = hb.Font(face)
    font.set_variations({"wght": wght})
    buf = hb.Buffer()
    buf.add_str(text)
    buf.script = "Latn"
    if lang:
        buf.language = lang
    buf.direction = "ltr"
    hb.shape(font, buf, features or {})
    return [(font.glyph_to_string(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def names(style, text, features=None, **kw):
    return [g[0] for g in shape(style, text, features, **kw)]


def test_ccmp_dotless():
    for s in FONTS:
        assert names(s, "i" + ACUTE)[0] in ("idotless", "iacute"), s
        assert names(s, "j" + CIRC)[0] in ("jdotless", "jcircumflex"), s
        assert names(s, "i")[0] == "i"
    # marca abaixo não troca o i; o glifo composto usa o i sem ponto
    glyf = TTFont(str(FONTS["roman"]))["glyf"]
    assert glyf["iacute"].components[0].glyphName == "idotless"
    assert glyf["idotbelow"].components[0].glyphName == "i"


def test_alt_caron():
    for s in FONTS:
        # HarfBuzz compõe l + U+030C em lcaron antes do ccmp; o glifo composto usa o caron alternativo
        for ch, pre in (("l", "lcaron"), ("d", "dcaron"), ("t", "tcaron"), ("L", "Lcaron")):
            assert names(s, ch + CARON) == [pre], (s, ch)
        glyf = TTFont(str(FONTS[s]))["glyf"]
        for pre in ("lcaron", "dcaron", "tcaron", "Lcaron"):
            assert [c.glyphName for c in glyf[pre].components][1] == "caroncomb.alt", (s, pre)
        assert [c.glyphName for c in glyf["ccaron"].components][1] == "caroncomb"


def test_ligatures_roman():
    assert names("roman", "fi") == ["f_i"]
    assert names("roman", "ffi") == ["f_f_i"]
    assert names("roman", "ffl") == ["f_f_l"]
    assert names("roman", "ff") == ["f_f"]
    assert names("roman", "fl") == ["f_l"]
    assert names("roman", "fi", {"liga": False}) == ["f", "i"]
    assert names("roman", "re", {"dlig": True}) == ["r_e.dlig"]
    assert names("roman", "re") == ["r", "e"]


def test_stylistic_alternates():
    assert names("roman", "a", {"ss01": True}) == ["a.alt"]
    assert names("roman", "0", {"zero": True}) == ["zero.slash"]
    assert names("roman", "0") == ["zero"]


def test_locl_romanian_moldovan():
    assert names("roman", SCEDILLA, lang="ro") == ["scommaaccent"]
    assert names("roman", SCEDILLA_UP, lang="ro") == ["Scommaaccent"]
    assert names("roman", SCEDILLA, lang="mo") == ["scommaaccent"]
    assert names("roman", SCEDILLA) == ["scedilla"]
    assert names("roman", SCEDILLA, lang="tr") == ["scedilla"]


def test_mark_positioning():
    for s in FONTS:
        # sequências sem precomposto: A + acento agudo existe como Á, então usa-se uma combinação inexistente
        out = shape(s, "k" + ACUTE)                             # k + agudo não tem precomposto Unicode
        assert [g[0] for g in out] == ["k", "acutecomb"], out
        assert out[1][3] > 400, (s, out)                         # marca elevada acima da base
        out2 = shape(s, "k" + CIRC + ACUTE)                      # empilhadas: mkmk sobe a segunda
        assert out2[2][3] > out2[1][3], (s, out2)
        out3 = shape(s, "k" + DOTBELOW)                          # marca abaixo
        assert out3[1][3] <= 0, (s, out3)


def test_tabular_figures_and_case():
    for s in FONTS:
        tab = shape(s, "1234567890", {"tnum": True})
        assert len({g[1] for g in tab}) == 1, (s, tab)
        prop = shape(s, "1234567890")
        assert len({g[1] for g in prop}) > 1
        assert names(s, "A-B", {"case": True}) == ["A", "hyphen.case", "B"]
        assert names(s, "A-B") == ["A", "hyphen", "B"]
        assert names(s, "<<", {"case": True}) in (["guillemotleft", "guillemotleft"], ["less", "less"])
    assert names("roman", "0", {"tnum": True, "zero": True}) == ["zero.slash.tf"]


def test_dotted_circle_hosts_marks():
    for s in FONTS:
        out = shape(s, DOTTED + ACUTE)
        assert out[0][0] == "dottedcircle"
        assert out[1][3] > 300, (s, out)


def test_kerning_applied():
    for s in FONTS:
        kerned = sum(g[1] for g in shape(s, "AVATAR To"))
        plain = sum(g[1] for g in shape(s, "AVATAR To", {"kern": False}))
        assert kerned < plain - 40, (s, kerned, plain)


def test_weight_axis_interpolates():
    for s in FONTS:
        a = shape(s, "n", wght=100)[0][1]
        b = shape(s, "n", wght=900)[0][1]
        assert a != b


def _fonte(style, wght):
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import medir
    return medir.Fonte(str(FONTS[style]), wght, {})


def _folga_linha(f, a, b, y):
    """Distância horizontal entre a tinta de a e a de b (lado a lado, sem kerning) na linha y."""
    ra, rb = f.row_runs(a, y), f.row_runs(b, y)
    return f.g(a)["adv"] + rb[0][0] - ra[-1][1]


def test_espacamento_otico():
    # 0.002: a folga entre hastes (nn) deixou de ser 0,9 da haste e ficou na faixa das referências profissionais;
    # romano e itálico têm o mesmo ritmo (a medida do itálico é feita no desenho desinclinado)
    fr, fi = _fonte("roman", 400), _fonte("italic", 400)
    stem = fr.row_runs("l", 250)[0]
    haste = stem[1] - stem[0]
    nn = _folga_linha(fr, "n", "n", 250)
    assert 1.2 <= nn / haste <= 2.1, (nn, haste)
    for par, y in (("nn", 250), ("oo", 250), ("no", 250), ("HH", 350)):
        gr, gi = _folga_linha(fr, par[0], par[1], y), _folga_linha(fi, par[0], par[1], y)
        assert 0.85 <= gi / gr <= 1.15, (par, gr, gi)


def test_folga_minima_letra_mais_j():
    # o gancho do j itálico é mais curto que o do romano; o kerning herdado do romano fechava o j contra a letra
    # anterior (oj, aj, ej, rj com folga ~20). Mínimo exigido na linha de maior proximidade: 30 unidades.
    for s in FONTS:
        f = _fonte(s, 400)
        for c in "oaerinugy":
            face = hb.Face(hb.Blob.from_file_path(str(FONTS[s])))
            font = hb.Font(face)
            font.set_variations({"wght": 400})
            buf = hb.Buffer()
            buf.add_str(c + "j")
            buf.guess_segment_properties()
            hb.shape(font, buf, {"kern": True, "liga": False})
            adv0 = buf.glyph_positions[0].x_advance * 1000.0 / face.upem
            lo, hi = int(max(f.bottom(c), f.bottom("j"))), int(min(f.top(c), f.top("j")))
            gaps = [adv0 + f.row_runs("j", y)[0][0] - f.row_runs(c, y)[-1][1] for y in range(lo, hi + 1, 6)
                    if f.row_runs(c, y) and f.row_runs("j", y)]
            assert min(gaps) >= 30 or c == "g" and min(gaps) >= 10, (s, c, min(gaps))


if __name__ == "__main__":
    ok = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_") and callable(f):
            f()
            ok += 1
            print("ok", n)
    print(f"{ok} testes passaram")

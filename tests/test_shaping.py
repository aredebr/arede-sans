#!/usr/bin/env python3
"""Testes de modelagem (HarfBuzz) das fontes variáveis da Arede Sans: ccmp, liga, locl, ss01, zero, dlig,
posicionamento de marcas (mark/mkmk), caron alternativo, círculo pontilhado e kerning.

Uso: python tests/test_shaping.py   (ou pytest tests/)
"""
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {"roman": ROOT / "fonts/variable/AredeSans[wght].ttf", "italic": ROOT / "fonts/variable/AredeSans-Italic[wght].ttf"}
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


if __name__ == "__main__":
    ok = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_") and callable(f):
            f()
            ok += 1
            print("ok", n)
    print(f"{ok} testes passaram")

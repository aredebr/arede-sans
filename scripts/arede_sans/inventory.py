"""Inventário do conjunto de glifos: codepoint <-> nome GF (glyphsets 1.1.3).

O inventário R13 (526 SVGs + espaço + NBSP = 528 posições) é exatamente a união de
GF_Latin_Kernel + GF_Latin_Core + GF_Latin_Plus + GF_Latin_Vietnamese. Os nomes seguem
os "nice names" dos glyphsets, que é o que o Google Fonts espera nas fontes de origem.
"""
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
VEC = ROOT / "heritage/r13/vetores"
GLYPHSETS = ["GF_Latin_Kernel", "GF_Latin_Core", "GF_Latin_Plus", "GF_Latin_Vietnamese"]

# alternativos R13 -> nome de glifo em UFO
ALTERNATES = {
    "a.alt.svg": "a.alt",
    "zero.slash.svg": "zero.slash",
    "fi.svg": "f_i",
    "fl.svg": "f_l",
    "ff.svg": "f_f",
    "ffi.svg": "f_f_i",
    "ffl.svg": "f_f_l",
    "re.dlig.svg": "r_e.dlig",
}
LIGATURE_COMPONENTS = {"f_i": "fi", "f_l": "fl", "f_f": "ff", "f_f_i": "ffi", "f_f_l": "ffl", "r_e.dlig": "re"}


@lru_cache(maxsize=1)
def gf_names():
    """{nome GF: codepoint ou None} para a união dos quatro glyphsets."""
    import glyphsets
    from glyphsLib import glyphdata
    names = []
    for gs in GLYPHSETS:
        for n in glyphsets.glyphs_in_glyphset(gs):
            if n not in names:
                names.append(n)
    out = {}
    for n in names:
        info = glyphdata.get_glyph(n)
        cp = int(info.unicode, 16) if info and info.unicode else None
        if "-" in n:                        # nomes GF como leftanglebracket-math não são válidos (fontbakery valid_glyphnames)
            n = f"uni{cp:04X}" if cp else n.replace("-", "_")
        out[n] = cp
    return out


@lru_cache(maxsize=1)
def cp_to_name():
    m = {}
    for n, cp in gf_names().items():
        if cp is not None:
            if cp in m:
                raise ValueError(f"codepoint duplicado U+{cp:04X}: {m[cp]} e {n}")
            m[cp] = n
    return m


def svg_codepoints(style="redonda"):
    return sorted(int(p.stem[2:], 16) for p in (VEC / style / "600").glob("U+*.svg"))


def check():
    names = cp_to_name()
    cps = set(svg_codepoints()) | {0x20, 0xA0}
    assert cps == set(names), (sorted(cps - set(names)), sorted(set(names) - cps))
    assert set(svg_codepoints("italico")) == set(svg_codepoints())
    return len(cps)


if __name__ == "__main__":
    print(check(), "posições conferidas;", sum(1 for v in gf_names().values() if v is None), "nomes auxiliares sem codepoint")

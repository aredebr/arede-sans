#!/usr/bin/env python
"""Gera o espécime navegável: um HTML único, com as duas fontes variáveis embutidas (WOFF2 em base64).

Saída: documentation/especime/index.html
O espécime é para apreciação privada. O layout dele é provisório e não define a marca.
"""
import base64
import csv
import html
import io
import json
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {
    "roman": ROOT / "fonts/variable/AredeSans[wght].ttf",
    "italic": ROOT / "fonts/variable/AredeSans-Italic[wght].ttf",
}
OUT = ROOT / "documentation/especime/index.html"
TEMPLATE = ROOT / "documentation/especime/template.html"

BLOCKS = [
    (0x0020, 0x007F, "Latim básico"),
    (0x00A0, 0x00FF, "Latim-1, suplemento"),
    (0x0100, 0x017F, "Latim estendido A"),
    (0x0180, 0x024F, "Latim estendido B"),
    (0x0250, 0x02FF, "Modificadores e fonética básica"),
    (0x0300, 0x036F, "Marcas combinantes"),
    (0x1E00, 0x1EFF, "Latim estendido adicional (vietnamita)"),
    (0x2000, 0x206F, "Pontuação geral"),
    (0x2070, 0x209F, "Sobrescritos e subscritos"),
    (0x20A0, 0x20CF, "Moedas"),
    (0x2100, 0x214F, "Símbolos de letras"),
    (0x2150, 0x218F, "Formas numéricas"),
    (0x2190, 0x21FF, "Setas"),
    (0x2200, 0x22FF, "Operadores matemáticos"),
    (0x2500, 0x27BF, "Formas e símbolos"),
]

LANGS = [  # (lang, nome, frase). Pangramas e frases curtas de domínio comum.
    ("pt", "Português", "Luís argüia à Júlia que «brações, fé, chá, óxido, pôr, zângão» eram palavras do português."),
    ("es", "Espanhol", "El veloz murciélago hindú comía feliz cardillo y kiwi. La cigüeña tocaba el saxofón."),
    ("fr", "Francês", "Portez ce vieux whisky au juge blond qui fume, à côté de l'alcôve ovoïde, où les bûches se consument."),
    ("de", "Alemão", "Zwölf Boxkämpfer jagen Viktor quer über den großen Sylter Deich."),
    ("it", "Italiano", "Quel fez sghembo copre davanti."),
    ("pl", "Polonês", "Pchnąć w tę łódź jeża lub ośm skrzyń fig."),
    ("cs", "Tcheco", "Příliš žluťoučký kůň úpěl ďábelské ódy."),
    ("hu", "Húngaro", "Árvíztűrő tükörfúrógép."),
    ("tr", "Turco", "Pijamalı hasta yağız şoföre çabucak güvendi."),
    ("ro", "Romeno", "Muzicologă în bej vând whisky și tequila, preț fix."),
    ("vi", "Vietnamita", "Tôi có thể ăn thủy tinh mà không hại gì. Hươu cao cổ ăn lá cây ở Việt Nam."),
    ("is", "Islandês", "Kæmi ný öxi hér ykist þjófum nú bæði víl og ádrepa."),
    ("sv", "Sueco", "Flygande bäckasiner söka hwila på mjuka tuvor."),
    ("fi", "Finlandês", "Törkylempijävongahdus."),
]


def fvar_range(font):
    ax = font["fvar"].axes[0]
    return int(ax.minValue), int(ax.defaultValue), int(ax.maxValue)


def woff2_b64(path):
    f = TTFont(path)
    f.flavor = "woff2"
    buf = io.BytesIO()
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode("ascii"), len(buf.getvalue())


def glyph_sections(cmap):
    out = []
    used = set()
    for lo, hi, name in BLOCKS:
        cps = [c for c in sorted(cmap) if lo <= c <= hi]
        cells = []
        for c in cps:
            cat = unicodedata.category(chr(c))
            if cat[0] in "CZ" and c != 0x20:
                continue
            if c == 0x20:
                continue
            used.add(c)
            ch = chr(c)
            shown = "◌" + ch if cat[0] == "M" else ch
            cells.append(
                f'<button class="g" data-cp="{c:04X}" title="U+{c:04X} {html.escape(unicodedata.name(ch, ""))}" '
                f'aria-label="U+{c:04X}">{html.escape(shown)}</button>'
            )
        if cells:
            out.append(f'<h3>{html.escape(name)} <small>{len(cells)}</small></h3><div class="grid">{"".join(cells)}</div>')
    rest = [c for c in sorted(cmap) if c not in used and c != 0x20 and unicodedata.category(chr(c))[0] not in "CZ"]
    if rest:
        cells = "".join(
            f'<button class="g" data-cp="{c:04X}" title="U+{c:04X}">{html.escape(chr(c))}</button>' for c in rest
        )
        out.append(f'<h3>Outros <small>{len(rest)}</small></h3><div class="grid">{cells}</div>')
    return "\n".join(out)


def coverage():
    exe = shutil.which("shaperglot") or str(Path(sys.executable).parent / "shaperglot")
    try:
        res = subprocess.run([exe, "report", "--csv", str(FONTS["roman"])], capture_output=True, text=True, timeout=300)
    except Exception:
        return None
    rows = list(csv.DictReader(io.StringIO(res.stdout)))
    if not rows:
        return None
    lat = [r for r in rows if r["Language"].endswith("_Latn")]
    ok = [r for r in lat if not r["Bases Missing"] and not r["Marks Missing"] and not r["Orphaned Marks"]]
    return dict(total=len(lat), ok=len(ok), names=sorted(r["Name"] for r in ok))


def qa_summary():
    p = ROOT / "build/qa/fontbakery.json"
    if not p.exists():
        return "Fontbakery ainda não executado nesta cópia."
    try:
        r = json.loads(p.read_text())["result"]
    except Exception:
        return "Relatório do Fontbakery ilegível."
    parts = [f"{k} {r.get(k, 0)}" for k in ("FATAL", "ERROR", "FAIL", "WARN", "INFO", "SKIP", "PASS")]
    return "Fontbakery, perfil Google Fonts (duas checagens de publicação excluídas): " + ", ".join(parts)


def main():
    fonts = {k: TTFont(v) for k, v in FONTS.items()}
    mn, df, mx = fvar_range(fonts["roman"])
    faces = []
    sizes = {}
    for key, style in (("roman", "normal"), ("italic", "italic")):
        b64, n = woff2_b64(FONTS[key])
        sizes[key] = n
        faces.append(
            "@font-face{font-family:'Arede Sans';font-style:%s;font-weight:%d %d;font-display:block;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}" % (style, mn, mx, b64)
        )
    cmap = fonts["roman"].getBestCmap()
    gsub = sorted({r.FeatureTag for r in fonts["roman"]["GSUB"].table.FeatureList.FeatureRecord})
    gpos = sorted({r.FeatureTag for r in fonts["roman"]["GPOS"].table.FeatureList.FeatureRecord})
    cov = coverage()
    langs = "".join(
        f'<div class="lang"><span class="tag">{html.escape(name)} · {code}</span>'
        f'<p lang="{code}" contenteditable="true" spellcheck="false">{html.escape(text)}</p></div>'
        for code, name, text in LANGS
    )
    if cov:
        cov_html = (
            f'<p>{cov["ok"]} das {cov["total"]} línguas de escrita latina do banco do shaperglot têm a ortografia primária '
            "completa (todas as letras e marcas). As que ficam de fora precisam de letras fora do escopo "
            "(africanas e fonéticas: ɔ, ɛ, ŋ, ɓ, ɗ, ə) ou de pares de marcas específicos. Português, espanhol, francês, alemão, "
            "italiano, inglês, polonês, tcheco, húngaro, turco, romeno, vietnamita, holandês e os nórdicos estão completos.</p>"
            f'<details><summary>Lista das {cov["ok"]} línguas</summary><p class="small">{html.escape(", ".join(cov["names"]))}</p></details>'
        )
    else:
        cov_html = "<p>Cobertura por língua não medida nesta cópia (shaperglot ausente).</p>"
    page = TEMPLATE.read_text(encoding="utf-8")
    subs = {
        "@@FACES@@": "\n".join(faces),
        "@@GLYPHS@@": glyph_sections(cmap),
        "@@LANGS@@": langs,
        "@@COVERAGE@@": cov_html,
        "@@QA@@": html.escape(qa_summary()),
        "@@NGLYPHS@@": str(len(fonts["roman"].getGlyphOrder())),
        "@@NCMAP@@": str(len(cmap)),
        "@@WMIN@@": str(mn),
        "@@WDEF@@": str(df),
        "@@WMAX@@": str(mx),
        "@@FEATS@@": html.escape(", ".join(gsub + gpos)),
        "@@WOFF@@": f"{sizes['roman'] // 1024} e {sizes['italic'] // 1024} KB",
    }
    for k, v in subs.items():
        page = page.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"espécime: {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

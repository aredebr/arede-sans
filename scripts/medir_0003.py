#!/usr/bin/env python3
"""Medidas técnicas da investigação 0.003 (variantes de build/exp e referências de build/refs).

Para cada fonte, no peso pedido: altura-x e capitular, haste do n, largura do n e do o, relação
altura/largura do o, comprimento de um parágrafo padrão (em ems, com kerning) e cinza da mancha a
16 px (tinta média sobre a área da linha, entrelinha 1,5). Saída: tabela markdown.

    python scripts/medir_0003.py 0.002 xh540_w50 ... [--wght 400] [--refs]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bancada import linha  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXTO = ("A cultura amazônica se faz em rede: produtoras, artistas e comunidades que trocam saberes, "
         "organizam festivais, gravam discos e mantêm viva a memória de Belém do Pará.")
REFS = {"Source Sans 3": "build/refs/SourceSans3[wght].ttf", "Manrope": "build/refs/Manrope[wght].ttf",
        "Source Serif 4": "build/refs/sourceserif4/SourceSerif4-VariableFont_opsz,wght.ttf"}


def caminho(nome):
    if nome in REFS:
        return ROOT / REFS[nome]
    if nome == "0.002":
        return ROOT / "fonts/historico/0.002/AredeSans[wght].ttf"
    if nome == "0.003":
        return ROOT / "fonts/historico/0.003/AredeSans[wght].ttf"
    if nome in ("0.004", "referencia"):
        return ROOT / "fonts/variable/AredeSans[wght].ttf"
    p = Path(nome)
    if p.exists():
        return p
    return ROOT / f"build/exp/{nome}/fonts/variable/AredeSans[wght].ttf"


def medir(nome, wght):
    path = caminho(nome)
    f = TTFont(str(path))
    upm = f["head"].unitsPerEm
    loc = {"wght": wght}
    if "fvar" in f and any(a.axisTag == "opsz" for a in f["fvar"].axes):
        loc["opsz"] = 16
    gs = f.getGlyphSet(location=loc)
    cmap = f.getBestCmap()

    def bb(ch):
        p = BoundsPen(gs)
        gs[cmap[ord(ch)]].draw(p)
        return p.bounds

    def adv(ch):
        return gs[cmap[ord(ch)]].width

    xh = bb("x")[3]
    cap = bb("H")[3]
    o = bb("o")
    # haste do n: corte horizontal na metade da altura-x
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.basePen import BasePen
    pts = []

    class Flat(BasePen):
        def _moveTo(self, p):
            self.cur = p
            self.start = p
        def _lineTo(self, p):
            pts.append((self.cur, p))
            self.cur = p
        def _curveToOne(self, a, b, c):
            import numpy as np_
            P0 = np_.array(self.cur); A = np_.array(a); B = np_.array(b); C = np_.array(c)
            prev = P0
            for t in np_.linspace(0, 1, 17)[1:]:
                q = (1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * A + 3 * (1 - t) * t * t * B + t ** 3 * C
                pts.append((tuple(prev), tuple(q)))
                prev = q
            self.cur = tuple(C)
        def _closePath(self):
            if self.cur != self.start:
                pts.append((self.cur, self.start))
    gs[cmap[ord("n")]].draw(Flat(gs))
    y = xh * 0.3
    xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in pts if (a[1] - y) * (b[1] - y) < 0)
    stem = xs[1] - xs[0] if len(xs) >= 2 else float("nan")
    # comprimento do parágrafo (ems), com kerning, pela modelagem do HarfBuzz
    import uharfbuzz as hb
    face = hb.Face(hb.Blob.from_file_path(str(path)))
    font = hb.Font(face)
    font.set_variations(loc)
    buf = hb.Buffer()
    buf.add_str(TEXTO)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True})
    length = sum(p.x_advance for p in buf.glyph_positions) / upm
    # cinza da mancha a 16 px
    img = linha(path, TEXTO, 16, wght, pad=0.0, height=24)
    gray = float((255 - img.astype(float)).mean() / 255.0)
    return dict(nome=nome, xh=xh / upm * 1000, cap=cap / upm * 1000, stem=stem / upm * 1000,
                n=adv("n") / upm * 1000, o_hw=(o[3] - o[1]) / (o[2] - o[0]), length=length, gray=gray,
                stem16=stem / upm * 16)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nomes", nargs="+")
    ap.add_argument("--wght", type=int, default=400)
    ap.add_argument("--refs", action="store_true")
    a = ap.parse_args()
    nomes = a.nomes + (list(REFS) if a.refs else [])
    rows = [medir(n, a.wght) for n in nomes]
    base = rows[0]
    print(f"| fonte ({a.wght}) | altura-x | x/cap | haste | haste 16 px | haste/x | avanço n | o alt/larg | parágrafo (em) | vs {base['nome']} | cinza 16 px |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['nome']} | {r['xh']:.0f} | {r['xh'] / r['cap']:.3f} | {r['stem']:.1f} | {r['stem16']:.2f} | "
              f"{r['stem'] / r['xh']:.3f} | {r['n']:.0f} | {r['o_hw']:.3f} | {r['length']:.1f} | "
              f"{100 * (r['length'] / base['length'] - 1):+.1f}% | {r['gray']:.3f} |")


if __name__ == "__main__":
    main()

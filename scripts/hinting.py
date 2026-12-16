#!/usr/bin/env python3
"""Avaliação do hinting (simulações com FreeType): compara a fonte variável sem hinting com a mesma
fonte passada pelo ttfautohint, em vários pesos e corpos pequenos.

Modos de rasterização (todos simulações; as provas nativas saem do fluxo `provas-nativas` do GitHub Actions):
  sem       FreeType sem hinting algum (o que o macOS faz: o Core Text ignora instruções)
  tt        instruções TrueType da fonte, interpretador v40 (só eixo vertical, como o DirectWrite/ClearType)
  auto      autohinter leve do FreeType (o padrão do Chrome e do GNOME no Linux, hintslight)

Medidas por peso e corpo:
  cinza     fração das linhas de pixels da altura-x e da linha de base que ficam meio-tom (menor = mais nítido)
  xh_px     altura-x efetiva em pixels (soma, linha a linha, da tinta máxima do x)
  tinta     tinta total de uma linha de teste (deve crescer com o peso: a variação continua íntegra)

Uso: python scripts/hinting.py <sem_hinting.ttf> <com_hinting.ttf> <saida_dir>
"""
import json
import sys
from pathlib import Path

import freetype
import numpy as np
import uharfbuzz as hb
from PIL import Image, ImageDraw

PESOS = [100, 300, 400, 500, 600, 700, 800, 900]
CORPOS = [10, 11, 12, 13, 14, 16, 18, 20, 24]
TEXTO = "Mais possibilidades para as pessoas 0123456789"

FLAGS = {
    "sem": freetype.FT_LOAD_NO_HINTING,
    "tt": freetype.FT_LOAD_NO_AUTOHINT | freetype.FT_LOAD_TARGET_LCD,
    "auto": freetype.FT_LOAD_FORCE_AUTOHINT | freetype.FT_LOAD_TARGET_LIGHT,
}


def _rasteriza(path, text, px, w, modo):
    blob = hb.Blob.from_file_path(str(path))
    face = hb.Face(blob)
    font = hb.Font(face)
    font.set_variations({"wght": w})
    font.scale = (int(px * 64), int(px * 64))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True})
    ft = freetype.Face(str(path))
    ft.set_char_size(int(px * 64))
    ft.set_var_design_coords((w,))
    H = int(px * 1.6)
    W = int(sum(p.x_advance for p in buf.glyph_positions) / 64 + px) + 4
    img = np.zeros((H, W), np.float32)
    base = int(H * 0.72)
    x = px / 2
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, FLAGS[modo] | freetype.FT_LOAD_RENDER)
        b = ft.glyph.bitmap
        if b.rows and b.width:
            a = np.array(b.buffer, np.uint8).reshape(b.rows, b.pitch)[:, :b.width].astype(np.float32) / 255
            if modo == "tt":
                # LCD: três subpixels por pixel; para a medida vertical basta a média
                a = a[:, : (a.shape[1] // 3) * 3].reshape(a.shape[0], -1, 3).mean(axis=2)
            gx = int(round(x)) + ft.glyph.bitmap_left
            gy = base - ft.glyph.bitmap_top
            y0, x0 = max(gy, 0), max(gx, 0)
            y1, x1 = min(gy + a.shape[0], H), min(gx + a.shape[1], W)
            if y1 > y0 and x1 > x0:
                img[y0:y1, x0:x1] = np.maximum(img[y0:y1, x0:x1], a[y0 - gy:y1 - gy, x0 - gx:x1 - gx])
        x += pos.x_advance / 64
    return img, base


def medidas(path, modo, w, px):
    img, base = _rasteriza(path, "xnuvz", px, w, modo)
    prof = img.max(axis=1)
    ink_rows = np.nonzero(prof > 0.02)[0]
    if not len(ink_rows):
        return dict(cinza=1.0, xh_px=0.0, tinta=0.0)
    borda = [ink_rows.min(), ink_rows.max()]
    cinza = float(np.mean([(0.15 < prof[r] < 0.85) for r in borda]))
    x_img, _ = _rasteriza(path, "x", px, w, modo)
    xh = float(x_img.max(axis=1).sum())                  # altura-x efetiva (linhas ponderadas pela tinta)
    t_img, _ = _rasteriza(path, TEXTO, px, w, modo)
    return dict(cinza=cinza, xh_px=xh, tinta=float(t_img.sum()))


def prancha(fontes, out):
    linhas = []
    for rot, path, modo in fontes:
        for w in (400, 700, 900):
            for px in (11, 13, 16):
                img, _ = _rasteriza(path, TEXTO, px, w, modo)
                a = (255 - img * 255).astype(np.uint8)
                a = np.kron(a, np.ones((3, 3), np.uint8))
                linhas.append((f"{rot} {w} {px}px", a))
    larg = max(a.shape[1] for _, a in linhas) + 260
    alt = sum(a.shape[0] + 6 for _, a in linhas) + 10
    im = Image.new("L", (larg, alt), 255)
    d = ImageDraw.Draw(im)
    y = 5
    for rot, a in linhas:
        d.text((6, y + a.shape[0] // 2 - 6), rot, fill=90)
        im.paste(Image.fromarray(a), (250, y))
        y += a.shape[0] + 6
    im.save(out)


def main():
    sem, com, outd = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    outd.mkdir(parents=True, exist_ok=True)
    res = {}
    for rot, path, modo in (("sem hinting / sem", sem, "sem"), ("sem hinting / auto", sem, "auto"),
                            ("ttfautohint / tt", com, "tt"), ("sem hinting / tt", sem, "tt")):
        res[rot] = {w: {px: medidas(path, modo, w, px) for px in CORPOS} for w in PESOS}
    (outd / "hinting.json").write_text(json.dumps(res, indent=1))
    print("modo".ljust(22), "".join(f"{w:>9}" for w in PESOS), "   (cinza médio nas bordas; menor = mais nítido)")
    for rot, r in res.items():
        print(rot.ljust(22), "".join(f"{np.mean([r[w][px]['cinza'] for px in CORPOS]):9.2f}" for w in PESOS))
    print()
    print("altura-x em px (peso 400):", " ".join(f"{px}:" for px in CORPOS))
    for rot, r in res.items():
        print(rot.ljust(22), " ".join(f"{r[400][px]['xh_px']:.2f}" for px in CORPOS))
    print()
    print("tinta cresce com o peso? (12 e 16 px)")
    for rot, r in res.items():
        ok = all(all(r[a][px]["tinta"] < r[b][px]["tinta"] for a, b in zip(PESOS, PESOS[1:])) for px in (12, 16))
        print(rot.ljust(22), "sim" if ok else "NÃO")
    prancha([("sem", sem, "sem"), ("tt", com, "tt"), ("auto", sem, "auto")], outd / "hinting.png")


if __name__ == "__main__":
    main()

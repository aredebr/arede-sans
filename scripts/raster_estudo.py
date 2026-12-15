#!/usr/bin/env python
"""Estudo de rasterização em corpo pequeno (12–24 px).

Compara três regimes de renderização sobre instâncias estáticas da Arede Sans:
  sem   : FreeType sem hinting (o que macOS/Chrome faz)
  leve  : autohinter leve do FreeType, só vertical (Linux/Android)
  v40   : bytecode TrueType (ttfautohint) com o interpretador v40 (Windows/DirectWrite-like)
Mede altura de x e de caixa-alta em pixels, nitidez das bordas horizontais e densidade da haste,
e gera uma prancha ampliada. Não altera a fonte.

Uso: python scripts/raster_estudo.py [--fonte fonts/variable/AredeSans[wght].ttf] [--saida build/provas]
"""
import argparse
import json
from pathlib import Path

import freetype as ft
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TAMANHOS = (12, 14, 16, 18, 24)
FLAGS = {
    "sem": ft.FT_LOAD_NO_HINTING,
    "leve": ft.FT_LOAD_TARGET_LIGHT | ft.FT_LOAD_FORCE_AUTOHINT,
    "v40": ft.FT_LOAD_DEFAULT | ft.FT_LOAD_TARGET_NORMAL,
}


def instancia(vf, wght, destino):
    f = TTFont(vf)
    inst = instancer.instantiateVariableFont(f, {"wght": wght}, inplace=False)
    destino.parent.mkdir(parents=True, exist_ok=True)
    inst.save(destino)
    return destino


def hintar(src, dst):
    import ttfautohint
    ttfautohint.ttfautohint(in_file=str(src), out_file=str(dst), hinting_range_min=8, hinting_range_max=50,
                            windows_compatibility=True, default_script="latn",
                            fallback_script="none", no_info=True)
    return dst


def glifo(face, ch, px, flags):
    face.set_pixel_sizes(0, px)
    face.load_char(ch, flags | ft.FT_LOAD_RENDER)
    g = face.glyph
    bm = g.bitmap
    a = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width] if bm.rows else np.zeros((0, 0), np.uint8)
    return a / 255.0, g.bitmap_left, g.bitmap_top, g.advance.x / 64.0


def altura(face, ch, px, flags):
    """Altura (px) e nitidez do topo de uma haste vertical de `ch` (ı sem pingo para altura de x, H para capitais).

    Na coluna mais cheia da haste, a soma da cobertura dividida pela cobertura típica (mediana) é a altura da
    haste em pixels (a haste pode cobrir só parte do pixel na horizontal, e o fator se cancela). A nitidez do topo é a
    cobertura da linha de cima relativa ao interior: 1 = borda alinhada à grade, perto de 0 = borda borrada.
    """
    a, _, top, _ = glifo(face, ch, px, flags)
    if a.size == 0:
        return 0.0, 0.0, 0
    col = a[:, int(np.argmax(a.sum(axis=0)))]
    interior = float(np.median(col[col > 0]))     # mediana: as linhas da travessa ou do arco somam cobertura e inflariam o máximo
    return float(col.sum() / interior), float(col[col > 0][0] / interior), top


def haste(face, px, flags, ch="l"):
    a, *_ = glifo(face, ch, px, flags)
    r = a[a.shape[0] // 2]
    return r.sum(), r.max()


def medir(ttf, flags):
    face = ft.Face(str(ttf))
    out = {}
    for px in TAMANHOS:
        hx = altura(face, "\u0131", px, flags)
        hh = altura(face, "H", px, flags)
        hs = haste(face, px, flags)
        out[px] = {"xh_px": round(float(hx[0]), 2), "xh_nitidez": round(float(hx[1]), 2),
                   "cap_px": round(float(hh[0]), 2), "cap_nitidez": round(float(hh[1]), 2),
                   "haste_px": round(float(hs[0]), 2), "haste_pico": round(float(hs[1]), 2)}
    return out


def prancha(ttfs, texto, saida, zoom=4):
    """Uma linha por (modo, tamanho), com a mesma frase e posições inteiras de pixel."""
    linhas = []
    for modo, ttf in ttfs.items():
        face = ft.Face(str(ttf))
        for px in TAMANHOS:
            face.set_pixel_sizes(0, px)
            largura = int(px * len(texto) * 0.75) + 8
            tela = np.zeros((px * 2, largura), dtype=float)
            x = 4
            base = int(px * 1.45)
            for ch in texto:
                a, left, top, adv = glifo(face, ch, px, FLAGS[modo] if modo in FLAGS else FLAGS["sem"])
                if a.size:
                    y0 = base - top
                    x0 = x + left
                    h, w = a.shape
                    if 0 <= y0 and y0 + h <= tela.shape[0] and x0 + w <= tela.shape[1]:
                        tela[y0:y0 + h, x0:x0 + w] = np.maximum(tela[y0:y0 + h, x0:x0 + w], a)
                x += int(round(adv))
            linhas.append((modo, px, 255 - (tela[:, :x + 8] * 255).astype(np.uint8)))
    W = max(l[2].shape[1] for l in linhas)
    H = sum(l[2].shape[0] + 2 for l in linhas)
    img = np.full((H, W), 255, np.uint8)
    y = 0
    for _, _, a in linhas:
        img[y:y + a.shape[0], :a.shape[1]] = a
        y += a.shape[0] + 2
    im = Image.fromarray(img).resize((W * zoom, H * zoom), Image.NEAREST)
    im.save(saida)
    return saida


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonte", default=str(ROOT / "fonts/variable/AredeSans[wght].ttf"))
    ap.add_argument("--saida", default=str(ROOT / "build/provas"))
    ap.add_argument("--pesos", nargs="*", type=int, default=[400, 700])
    a = ap.parse_args()
    Path(a.saida).mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "build/raster"
    resultado = {}
    for w in a.pesos:
        st = instancia(a.fonte, w, tmp / f"static{w}.ttf")
        hint = hintar(st, tmp / f"static{w}-hint.ttf")
        resultado[w] = {"sem": medir(st, FLAGS["sem"]), "leve": medir(st, FLAGS["leve"]), "v40": medir(hint, FLAGS["v40"])}
        prancha({"sem": st, "leve": st, "v40": hint}, "minimum nunc Hoje, em Belém do Pará 0123456789",
                Path(a.saida) / f"raster_{w}.png")
    Path(a.saida, "raster.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False))
    print("modo   px   alt.x (nitidez)  alt.cap (nitidez)  haste(px) pico")
    for w, modos in resultado.items():
        print(f"-- peso {w}")
        for m, tams in modos.items():
            for px, v in tams.items():
                print(f"{m:5} {px:3}  {v['xh_px']:5.2f} {v['xh_nitidez']:5.2f}  {v['cap_px']:5.2f} {v['cap_nitidez']:5.2f}   {v['haste_px']:5.2f}  {v['haste_pico']:5.2f}")


if __name__ == "__main__":
    main()

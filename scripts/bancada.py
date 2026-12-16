#!/usr/bin/env python3
"""Bancada rápida de comparação (HarfBuzz + FreeType, sem hinting): linhas de texto de várias fontes
variáveis lado a lado, com rótulo. Para iterar nos experimentos; as provas finais saem do Chrome.

    from bancada import linha, prancha
    prancha([("rótulo", fonte, texto, px, wght), ...], "saida.png")
"""
import sys
from pathlib import Path

import freetype
import numpy as np
import uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
_cache = {}


def _faces(path):
    if path not in _cache:
        blob = hb.Blob.from_file_path(str(path))
        _cache[path] = (hb.Face(blob), freetype.Face(str(path)))
    return _cache[path]


def linha(path, text, px, wght=400, feats=None, pad=0.25, height=None):
    face, ft = _faces(path)
    font = hb.Font(face)
    font.set_variations({"wght": wght})
    font.scale = (int(px * 64), int(px * 64))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, feats or {"kern": True})
    ft.set_char_size(int(px * 64))
    try:
        ft.set_var_design_coords((wght,))
    except Exception:
        pass
    W = int(sum(p.x_advance for p in buf.glyph_positions) / 64 + px * 2 * pad) + 2
    H = height or int(px * 1.45)
    img = np.zeros((H, W), np.float32)
    x = px * pad
    base = int(H * 0.74)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_RENDER)
        b = ft.glyph.bitmap
        if b.rows:
            a = np.array(b.buffer, np.uint8).reshape(b.rows, b.pitch)[:, :b.width].astype(np.float32)
            gx = int(round(x + pos.x_offset / 64)) + ft.glyph.bitmap_left
            gy = base - int(round(pos.y_offset / 64)) - ft.glyph.bitmap_top
            y0, x0 = max(gy, 0), max(gx, 0)
            y1, x1 = min(gy + b.rows, H), min(gx + b.width, W)
            if y1 > y0 and x1 > x0:
                img[y0:y1, x0:x1] = np.maximum(img[y0:y1, x0:x1], a[y0 - gy:y1 - gy, x0 - gx:x1 - gx])
        x += pos.x_advance / 64
    return (255 - img).astype(np.uint8)


def _label_font(size):
    for f in (ROOT / "build/refs/SourceSans3-Regular.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(str(f), size)
        except Exception:
            continue
    return ImageFont.load_default()


def prancha(rows, out, label_w=210, gap=6):
    imgs = []
    lf = _label_font(15)
    for row in rows:
        if row is None:
            imgs.append(np.full((14, 10), 255, np.uint8))
            continue
        lab, path, text, px, wght = row[:5]
        feats = row[5] if len(row) > 5 else None
        a = linha(path, text, px, wght, feats)
        im = Image.new("L", (label_w + a.shape[1], a.shape[0] + gap), 255)
        im.paste(Image.fromarray(a), (label_w, 0))
        ImageDraw.Draw(im).text((8, max(0, a.shape[0] // 2 - 9)), lab, fill=110, font=lf)
        imgs.append(np.array(im))
    W = max(i.shape[1] for i in imgs)
    sheet = np.vstack([np.pad(i, ((0, 0), (0, W - i.shape[1])), constant_values=255) for i in imgs])
    Image.fromarray(sheet).save(out)
    return out


if __name__ == "__main__":
    sys.exit(0)

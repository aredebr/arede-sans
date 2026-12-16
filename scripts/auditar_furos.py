"""Auditoria de furos: rasteriza cada glifo (FreeType, regra não nula, como nas telas) em várias
instâncias da fonte variável e procura buracos brancos pequenos ou finos dentro da tinta, que não são
contraformas do desenho (laços, espinhos e emendas abertas do contorno).

Uso: python scripts/auditar_furos.py <fonte.ttf> [--pesos 100,200,...] [--ppem 600] [--area 0.004]
Saída: glifo, peso, área do furo (fração do em²), espessura máxima (fração do em).
"""
import argparse
import sys

import freetype
import numpy as np
from scipy import ndimage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("font")
    ap.add_argument("--pesos", default="100,200,300,400,500,600,700,800,900")
    ap.add_argument("--ppem", type=int, default=600)
    ap.add_argument("--area", type=float, default=0.004)
    ap.add_argument("--glifos", default="")
    a = ap.parse_args()
    face = freetype.Face(a.font)
    face.set_pixel_sizes(0, a.ppem)
    cmap = {gid: ch for ch, gid in face.get_chars()}
    names = {}
    for gid in range(face.num_glyphs):
        try:
            names[gid] = face.get_glyph_name(gid).decode()
        except Exception:
            names[gid] = str(gid)
    alvo = set(a.glifos.split(",")) if a.glifos else None
    em2 = a.ppem * a.ppem
    total = 0
    for w in [int(x) for x in a.pesos.split(",")]:
        face.set_var_design_coords((w,))
        for gid in range(1, face.num_glyphs):
            if alvo and names[gid] not in alvo:
                continue
            face.load_glyph(gid, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_RENDER)
            bm = face.glyph.bitmap
            if bm.width == 0 or bm.rows == 0:
                continue
            img = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width]
            ink = np.pad(img > 96, 2)
            lab, n = ndimage.label(~ink)
            if n <= 1:
                continue
            fora = lab[0, 0]
            for k in range(1, n + 1):
                if k == fora:
                    continue
                m = lab == k
                ar = int(m.sum())
                if ar / em2 >= a.area:
                    continue
                # espessura: o maior raio inscrito no furo
                esp = float(ndimage.distance_transform_edt(m).max()) * 2 / a.ppem
                ys, xs = np.nonzero(m)
                print(f"{names[gid]}\t{w}\t{ar / em2:.5f}\t{esp:.4f}\t"
                      f"({int(xs.mean())},{int(ys.mean())})\tU+{cmap.get(gid, 0):04X}")
                total += 1
    print(f"# furos pequenos: {total}", file=sys.stderr)


if __name__ == "__main__":
    main()

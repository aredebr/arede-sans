#!/usr/bin/env python3
"""Hinting das fontes variáveis com o ttfautohint (via ttfautohint-py) e conferência do que não pode mudar.

O ttfautohint acrescenta instruções TrueType (glyf, fpgm, prep, cvt, gasp); todo o resto tem de sair
idêntico: contornos e variações (glyf/gvar/HVAR/fvar/STAT), métricas (hmtx/hhea/OS/2) e recursos
OpenType (GSUB/GPOS/GDEF/cmap). As zonas de alinhamento da Arede Sans (linha de base, altura-x, versais,
ascendentes) são as mesmas em todos os pesos, o que permite instruções calculadas no mestre padrão
valerem para toda a variação.

Uso: python scripts/autohint.py <entrada.ttf> <saída.ttf>
Sai com erro se alguma tabela protegida mudar.
"""
import sys
from pathlib import Path

import ttfautohint
from fontTools.ttLib import TTFont

PROTEGIDAS = ["GSUB", "GPOS", "GDEF", "cmap", "hmtx", "hhea", "OS/2", "fvar", "STAT", "HVAR", "gvar", "meta", "post"]


def contornos(f):
    g = f["glyf"]
    out = {}
    for n in f.getGlyphOrder():
        gl = g[n]
        if gl.isComposite():
            out[n] = [(c.glyphName, c.x, c.y) for c in gl.components]
        elif gl.numberOfContours:
            co, ends, flags = gl.getCoordinates(g)
            out[n] = (list(co), list(ends), [int(x) & 1 for x in flags])
        else:
            out[n] = None
    return out


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.parent.mkdir(parents=True, exist_ok=True)
    ttfautohint.ttfautohint(in_file=str(src), out_file=str(dst), no_info=True)
    b = TTFont(dst)
    b["head"].flags |= 1 << 3          # fonte com instruções: ppem inteiro (o Fontbakery exige)
    b.save(dst)
    a, b = TTFont(src), TTFont(dst)
    erros = []
    for t in PROTEGIDAS:
        if (t in a) != (t in b):
            erros.append(f"{t}: presença diferente")
        elif t in a and a.getTableData(t) != b.getTableData(t):
            erros.append(f"{t}: conteúdo diferente")
    if contornos(a) != contornos(b):
        erros.append("glyf: contornos diferentes")
    if a.getGlyphOrder() != b.getGlyphOrder():
        erros.append("ordem dos glifos diferente")
    for t in ("name",):
        na = {(r.nameID, r.platformID, r.langID): r.toUnicode() for r in a[t].names}
        nb = {(r.nameID, r.platformID, r.langID): r.toUnicode() for r in b[t].names}
        if na != nb:
            erros.append("name: registros diferentes")
    novas = sorted(set(b.keys()) - set(a.keys()))
    print(f"{dst.name}: instruções acrescentadas ({', '.join(novas) or 'nenhuma tabela nova'}); "
          f"{src.stat().st_size // 1024} KB -> {dst.stat().st_size // 1024} KB")
    if erros:
        print("ERRO: o hinting mexeu no que não podia:", "; ".join(erros))
        return 1
    print("  contornos, variações, métricas e recursos OpenType idênticos")
    return 0


if __name__ == "__main__":
    sys.exit(main())

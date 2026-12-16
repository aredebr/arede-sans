#!/usr/bin/env python3
"""Distribuição da Arede Sans para uso institucional privado, a partir da fonte variável.

Não desenha nada: só empacota o que já existe, para os lugares onde a fonte variável não funciona bem.

  fonts/ttf/        18 instâncias TTF (9 pesos x romano e itálico), com hinting, para Word, PowerPoint,
                    Keynote, Pages, Canva, impressão e qualquer aplicativo sem suporte a eixos.
  fonts/webfonts/   as duas variáveis em WOFF2 e o arquivo arede-sans.css.

As instâncias saem da variável sem hinting (fonts/variable) por fontTools.varLib.instancer e depois
passam pelo ttfautohint (scripts/autohint.py), que confere contornos, métricas e recursos OpenType.
O WOFF2 sai da variável com hinting (fonts/com-hinting).

Uso: python scripts/distribuicao.py
"""
import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
SEM = ROOT / "fonts" / "variable"
VAR = ROOT / "fonts" / "com-hinting"
EST = ROOT / "fonts" / "ttf"
WEB = ROOT / "fonts" / "webfonts"
TMP = ROOT / "build" / "dist"

PESOS = [(100, "Thin"), (200, "ExtraLight"), (300, "Light"), (400, "Regular"), (500, "Medium"),
         (600, "SemiBold"), (700, "Bold"), (800, "ExtraBold"), (900, "Black")]
ESTILOS = [("AredeSans[wght].ttf", ""), ("AredeSans-Italic[wght].ttf", "Italic")]


def nome_arquivo(peso, italico):
    if not italico:
        return f"AredeSans-{peso}.ttf"
    return "AredeSans-Italic.ttf" if peso == "Regular" else f"AredeSans-{peso}Italic.ttf"


def instancia(origem, wght, peso, italico):
    f = TTFont(origem)
    i = instancer.instantiateVariableFont(f, {"wght": wght}, updateFontNames=True, inplace=False)
    # nomes: o instancer usa a STAT; garantimos o formato que Windows e macOS esperam (RIBBI + família tipográfica)
    ps = nome_arquivo(peso, italico)[:-4]
    nm = i["name"]
    rotulo = f"{peso} Italic" if italico and peso != "Regular" else ("Italic" if italico else peso)
    ribbi = (peso in ("Regular", "Bold"))
    fam1 = "Arede Sans" if ribbi else f"Arede Sans {peso}"
    sub2 = ("Bold Italic" if peso == "Bold" else "Italic") if italico and ribbi else ("Bold" if peso == "Bold" else "Regular")
    if italico and not ribbi:
        sub2 = "Italic"
    nm.names = [n for n in nm.names if n.platformID != 1]   # só nomes Windows, como na variável
    for pid, eid, lid in ((3, 1, 0x409),):
        nm.setName(fam1, 1, pid, eid, lid)
        nm.setName(sub2, 2, pid, eid, lid)
        nm.setName(f"Arede Sans {rotulo}" if not (peso == "Regular" and not italico) else "Arede Sans Regular", 4, pid, eid, lid)
        nm.setName(ps, 6, pid, eid, lid)
        ver = f["head"].fontRevision
        nm.setName(f"{ver:.3f};    ;{ps}", 3, pid, eid, lid)
        if ribbi:
            nm.removeNames(nameID=16, platformID=pid)
            nm.removeNames(nameID=17, platformID=pid)
        else:
            nm.setName("Arede Sans", 16, pid, eid, lid)
            nm.setName(f"{peso} Italic" if italico else peso, 17, pid, eid, lid)
    os2 = i["OS/2"]
    sel = os2.fsSelection & ~0b1100001  # limpa italic(0), bold(5), regular(6)
    mac = 0
    if italico:
        sel |= 1
        mac |= 2
    if peso == "Bold":
        sel |= 1 << 5
        mac |= 1
    if sub2 == "Regular":
        sel |= 1 << 6
    os2.fsSelection = sel | (1 << 7)  # USE_TYPO_METRICS, como na variável
    i["head"].macStyle = mac
    os2.usWeightClass = wght
    return i


def main():
    for d in (SEM, VAR):
        if not d.exists():
            sys.exit(f"falta {d}: rode ./scripts/build.sh antes")
    TMP.mkdir(parents=True, exist_ok=True)
    EST.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    for arq in EST.glob("*.ttf"):
        arq.unlink()
    for arq, it in ESTILOS:
        for wght, peso in PESOS:
            i = instancia(SEM / arq, wght, peso, bool(it))
            nome = nome_arquivo(peso, bool(it))
            tmp = TMP / nome
            i.save(tmp)
            subprocess.run([sys.executable, str(ROOT / "scripts" / "autohint.py"), str(tmp), str(EST / nome)],
                           check=True, stdout=subprocess.DEVNULL)
            print("estática:", nome)
    for arq, _ in ESTILOS:
        f = TTFont(VAR / arq)
        f.flavor = "woff2"
        saida = WEB / (arq[:-4] + ".woff2")
        f.save(saida)
        print("web:", saida.name, saida.stat().st_size // 1024, "KB")
    (WEB / "arede-sans.css").write_text(CSS, encoding="utf-8")
    print("css: fonts/webfonts/arede-sans.css")


CSS = """/* Arede Sans 1.000. SIL Open Font License 1.1.
   Variáveis (eixo wght 100 a 900). Para usar:  font-family: "Arede Sans", system-ui, sans-serif; */
@font-face {
  font-family: "Arede Sans";
  src: url("AredeSans[wght].woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Arede Sans";
  src: url("AredeSans-Italic[wght].woff2") format("woff2");
  font-weight: 100 900;
  font-style: italic;
  font-display: swap;
}
/* Recursos OpenType: numerais tabulares (tabular-nums), zero cortado (slashed-zero), ss01. */
"""

if __name__ == "__main__":
    main()

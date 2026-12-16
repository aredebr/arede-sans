#!/usr/bin/env python3
"""Provas compiladas da investigação 0.003 (Chrome headless, fontes embutidas).

Parte A, experimentos separados contra a 0.002 (variantes compiladas em build/exp, ver scripts/exp.sh):
  A1 altura-x e relações de largura · A2 geometria óptica · A3 densidade · A4 encontros e contraformas
Parte B, candidata 0.003 em aplicações reais (scripts/aplicacoes_0003.py), contra a 0.002 no mesmo corpo,
e contra Source Sans 3, Manrope e Source Serif 4 no mesmo corpo e com a altura-x igualada (entrelinha
na mesma proporção, para densidades comparáveis).

Requer: build/exp/<variante> compiladas, build/refs (fontes de referência e marca, fora do Git).
Uso: python scripts/provas_0003.py [--so A|B] [--saida provas/0.003]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prova_lib import Face, page, shot, esc  # noqa: E402
import aplicacoes_0003 as ap  # noqa: E402
from provas_0002 import recortar  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "build/refs"
CAND = ROOT / "fonts/historico/0.003"   # a 0.003 (hoje arquivada; foi a referência até a 0.004)


def arede(key, label, d):
    d = Path(d)
    return Face(key, label, d / "AredeSans[wght].ttf", d / "AredeSans-Italic[wght].ttf")


def exp(nome, label=None):
    return arede("x_" + nome.replace(".", "_"), label or nome, ROOT / f"build/exp/{nome}/fonts/variable")


A2 = arede("a2", "Arede Sans 0.002", ROOT / "fonts/historico/0.002")
A3 = arede("a3", "Arede Sans 0.003 (candidata)", CAND)
SS3 = Face("ss3", "Source Sans 3", REFS / "SourceSans3[wght].ttf", REFS / "SourceSans3-Italic[wght].ttf", wght_range=(200, 900))
MR = Face("mr", "Manrope", REFS / "Manrope[wght].ttf", None, wght_range=(200, 800))
SS4 = Face("ss4", "Source Serif 4", REFS / "sourceserif4/SourceSerif4-VariableFont_opsz,wght.ttf",
           REFS / "sourceserif4/SourceSerif4-Italic-VariableFont_opsz,wght.ttf", wght_range=(200, 900))
# altura-x em em (medida em scripts/medir_0003.py, peso 400)
XH = {"a2": .499, "a3": .541, "ss3": .486, "mr": .540, "ss4": .486}

TXT = ("A cultura amazônica se faz em rede: produtoras, artistas e comunidades que trocam saberes, organizam "
       "festivais, gravam discos e mantêm viva a memória de Belém do Pará. Em 2026, 1.284 pessoas participaram "
       "das oficinas; 37% vieram do interior do estado.")
PAL = "manuseamos as mensagens · minimum unanimes · hoje · Quíntuplo Ávila ŠŽ 0123456789 R$ 1.284,90"


def _rot(t):
    return f'<div class="lab" style="margin:16px 0 6px">{esc(t)}</div>'


def _linha(face, px, w=400, it=False, txt=TXT, lh=1.5, extra=""):
    return f'<div style="{face.style(px, w, it)}line-height:{lh};{extra}">{esc(txt)}</div>'


def folha(nome, faces, corpo, largura=1240, alt=3200, saida=None, dprs=(1, 2)):
    html = page(faces, f'<div style="padding:28px 36px">{corpo}</div>', width=largura, extra_css=ap.CSS)
    outs = []
    for d in dprs:
        png = saida / f"{nome}-dpr{d}.png"
        shot(html, png, width=largura, height=alt, dpr=d, name=nome)
        outs.append(recortar(png))
    return outs


def tamanhos(faces, xigual=False, pesos=(400,), it=False, txt=TXT, sizes=(12, 14, 16, 18, 24)):
    out = ""
    for w in pesos:
        for px in sizes:
            for f in faces:
                k = (XH["a3"] / XH.get(f.key, XH["a3"])) if xigual else 1.0
                lab = f"{f.label} · {px} px{' · altura-x igual' if xigual else ''} · {w}{' itálico' if it else ''}"
                out += _rot(lab) + _linha(f, round(px * k, 2), w, it, txt, extra="max-width:1150px")
    return out


def parte_a(saida):
    saida.mkdir(parents=True, exist_ok=True)
    # A1 altura-x: três relações de largura em 540, depois 520 e 560 na relação escolhida
    V = [A2, exp("xh540_w100", "540 · largura integral"), exp("xh540_w50", "540 · metade da largura"),
         exp("xh540_w0p", "540 · largura preservada")]
    corpo = "".join(_rot(f"{f.label} · 72 px") + _linha(f, 72, 400, txt="Bom dia, cooperação amazônica", lh=1.15) for f in V)
    corpo += tamanhos(V, sizes=(12, 14, 16))
    corpo += tamanhos(V, xigual=False, it=True, sizes=(14,))
    folha("A1-altura-x-540-larguras", V, corpo, saida=saida)
    H = [A2, exp("xh520_w50", "520 · metade"), exp("xh540_w50", "540 · metade"), exp("xh560_w50", "560 · metade")]
    corpo = "".join(_rot(f"{f.label} · 72 px") + _linha(f, 72, 400, txt="Hamburgo nas Águas", lh=1.15) for f in H)
    corpo += tamanhos(H, sizes=(12, 16))
    folha("A1-altura-x-520-540-560", H, corpo, saida=saida)
    # A2 geometria óptica
    G = [A2, exp("ov6", "overshoot 6"), exp("sq2", "superelipse 2%"), exp("sq4", "superelipse 4%"),
         exp("ct6", "contraste 6%"), exp("ct10", "contraste 10%")]
    corpo = ""
    for w in (400, 900):
        corpo += "".join(_rot(f"{f.label} · 96 px · {w}") + _linha(f, 96, w, txt="HOxo sgS8 nbE", lh=1.1) for f in G)
    corpo += tamanhos(G, sizes=(16,))
    folha("A2-geometria-optica", G, corpo, saida=saida, dprs=(1,))
    # A3 densidade
    D = [A2, exp("dens4", "Regular haste 61"), exp("dens7", "Regular haste 64")]
    corpo = tamanhos(D, sizes=(12, 13, 14, 16, 18))
    corpo += "".join(_rot(f"{f.label} · 64 px") + _linha(f, 64, 400, txt="Presença sem peso demais", lh=1.15) for f in D)
    folha("A3-densidade", D, corpo, saida=saida)
    # A4 encontros e contraformas
    E = [A2, exp("mh", "m +6% e h com o arco do n"), exp("rel", "alívio dos encontros (rejeitado)")]
    corpo = ""
    for w, it in ((400, False), (900, False), (400, True)):
        corpo += "".join(_rot(f"{f.label} · 80 px · {w}{' itálico' if it else ''}") + _linha(f, 80, w, it, txt="nmhuaes minimum rhumb", lh=1.15) for f in E)
    corpo += tamanhos(E, sizes=(14, 16), txt=PAL)
    folha("A4-encontros-contraformas", E, corpo, saida=saida, dprs=(1,))


def parte_b(saida):
    saida.mkdir(parents=True, exist_ok=True)
    # candidata sozinha, retina, todas as aplicações
    for nome, fn, w in ap.APPS:
        corpo = f'<div style="--f:{A3.key};--k:1">{fn(w)}</div>'
        folha(f"B-{nome}", [A3], corpo, largura=w + 80, alt=2400, saida=saida, dprs=(2,))
    # 0.002 contra 0.003, mesmo corpo
    for nome, fn, w in ap.APPS:
        lado = w <= 760
        cols = "".join(f'<div style="--f:{f.key};--k:1;{"display:inline-block;vertical-align:top;margin-right:20px" if lado else "margin-bottom:24px"}">'
                       f'<div class="lab">{esc(f.label)}</div>{fn(w)}</div>' for f in (A2, A3))
        folha(f"B-{nome}-0002-vs-0003", [A2, A3], cols, largura=(2 * w + 130) if lado else w + 80, alt=4200, saida=saida, dprs=(1,))
    # referências: mesmo corpo e altura-x igualada
    refs = [A3, SS3, MR, SS4]
    for nome in ("livro", "documento", "interface", "planilha", "site"):
        fn, w = next((f, ww) for n, f, ww in ap.APPS if n == nome)
        for modo in ("corpo", "xigual"):
            cols = ""
            for f in refs:
                k = (XH["a3"] / XH[f.key]) if modo == "xigual" else 1.0
                cab = f"{f.label} · {'altura-x igualada à 0.003' if modo == 'xigual' else 'mesmo corpo nominal'}"
                lado = w <= 760
                cols += (f'<div style="--f:{f.key};--k:{k:.4f};{"display:inline-block;vertical-align:top;margin:0 20px 24px 0" if lado else "margin-bottom:24px"}">'
                         f'<div class="lab">{esc(cab)}</div>{fn(w)}</div>')
            folha(f"B-referencias-{nome}-{modo}", refs, cols, largura=(2 * w + 130) if w <= 760 else w + 80, alt=6000, saida=saida, dprs=(1,))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", choices=["A", "B"])
    a.add_argument("--saida", default=str(ROOT / "provas/0.003"))
    o = a.parse_args()
    s = Path(o.saida)
    if o.so in (None, "A"):
        parte_a(s / "experimentos")
    if o.so in (None, "B"):
        parte_b(s / "aplicacoes")


if __name__ == "__main__":
    main()

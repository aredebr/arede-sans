#!/usr/bin/env python3
"""Provas compiladas da candidata 0.004 (Chrome headless, fontes embutidas).

Parte A, o que mudou em relação à 0.003 (fonts/variable, a referência):
  A1 escala de pesos · A2 correções de glifos · A3 numerais, moedas, pontuação e sinais de trabalho
Parte B, a candidata em aplicações reais (scripts/aplicacoes_0004.py: só a logomarca original e a
comunicação aprovada): sozinha em retina, contra a 0.003 no mesmo corpo e contra Source Sans 3, Manrope e
Source Serif 4 no mesmo corpo e com a altura-x igualada.

As provas de hinting saem de scripts/hinting.py (simulações FreeType) e do fluxo provas-nativas do
GitHub Actions (Chrome no Windows, no macOS e no Linux).

Requer: build/refs (fontes de referência e marca, fora do Git).
Uso: python scripts/provas_0004.py [--so A|B] [--saida provas/0.004]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prova_lib import Face, esc  # noqa: E402
import aplicacoes_0004 as ap  # noqa: E402
from provas_0003 import folha, _rot, _linha, TXT  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "build/refs"


def arede(key, label, d):
    d = Path(d)
    return Face(key, label, d / "AredeSans[wght].ttf", d / "AredeSans-Italic[wght].ttf")


A3 = arede("a3", "Arede Sans 0.003 (referência)", ROOT / "fonts/variable")
A4 = arede("a4", "Arede Sans 0.004 (candidata)", ROOT / "fonts/candidata/0.004")
SS3 = Face("ss3", "Source Sans 3", REFS / "SourceSans3[wght].ttf", REFS / "SourceSans3-Italic[wght].ttf", wght_range=(200, 900))
MR = Face("mr", "Manrope", REFS / "Manrope[wght].ttf", None, wght_range=(200, 800))
SS4 = Face("ss4", "Source Serif 4", REFS / "sourceserif4/SourceSerif4-VariableFont_opsz,wght.ttf",
           REFS / "sourceserif4/SourceSerif4-Italic-VariableFont_opsz,wght.ttf", wght_range=(200, 900))
XH = {"a3": .541, "a4": .541, "ss3": .486, "mr": .540, "ss4": .486}
NOMES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold",
         700: "Bold", 800: "ExtraBold", 900: "Black"}

GLIFOS = "ħ đ ₫ ð · ŀ Ŀ ⁰ ₀ · ß ẞ æ Æ œ Œ Đ Ð Ł ł Þ þ π ∂ ∑ ı · € £ # % ¥ · z s a e ° ▿"
NUMS = "0123456789 · ⁰¹²³⁴ ₀₁₂₃₄ ½ ¼ ¾ · R$ 1.284,90 US$ 37,5 € 99 £ 12 ¥ 300 ₿ 0,5 · 12% 3‰ nº 27"
SINAIS = "+ − × ÷ = ≠ < > ≤ ≥ ± ¬ ≈ · ( ) [ ] { } / \\ | @ # & * · “aspas” ‘simples’ «angulares» — – - … ¿? ¡! ; :"


def _tab(face, w, it=False):
    linhas = [("Receita bruta", "1.284.930,00"), ("Despesas", "−912.408,15"), ("Margem", "372.521,85"),
              ("Variação", "+12,4%"), ("Impostos", "111.111,11")]
    tr = "".join(f'<tr><td style="padding:2px 14px 2px 0">{esc(a)}</td>'
                 f'<td style="text-align:right;font-variant-numeric:tabular-nums">{esc(b)}</td>'
                 f'<td style="text-align:right;padding-left:18px">{esc(b)}</td></tr>' for a, b in linhas)
    return (f'<table style="{face.style(16, w, it)}border-collapse:collapse;margin:4px 0 10px">'
            f'<tr style="color:#777;font-size:11px"><td></td><td style="text-align:right">tabulares</td>'
            f'<td style="text-align:right">proporcionais</td></tr>{tr}</table>')


def parte_a(saida):
    saida.mkdir(parents=True, exist_ok=True)
    faces = [A3, A4]
    # A1 escala de pesos: a mesma frase de 100 a 900, grande e em texto
    corpo = ""
    for f in faces:
        corpo += _rot(f"{f.label} · 54 px")
        for w in range(100, 1000, 100):
            corpo += _linha(f, 54, w, txt=f"Mais possibilidades {NOMES[w]}", lh=1.12)
    for f in faces:
        corpo += _rot(f"{f.label} · 16 px · 500 a 900")
        for w in range(500, 1000, 100):
            corpo += _linha(f, 16, w, txt=f"{NOMES[w]} {w} · Tecnologia para pessoas e organizações. Mais possibilidades para as pessoas. 0123456789", lh=1.5)
    for f in faces:
        corpo += _rot(f"{f.label} · itálico · 54 px · 500 a 900")
        for w in range(500, 1000, 100):
            corpo += _linha(f, 54, w, True, txt=f"Mais possibilidades {NOMES[w]}", lh=1.12)
    folha("A1-escala-de-pesos", faces, corpo, alt=4600, saida=saida, dprs=(1, 2))
    # A2 correções de glifos
    corpo = ""
    for w in (400, 700, 900):
        for it in (False, True):
            for f in faces:
                corpo += _rot(f"{f.label} · 64 px · {w}{' itálico' if it else ''}") + _linha(f, 64, w, it, txt=GLIFOS, lh=1.2)
    folha("A2-correcoes", faces, corpo, largura=1500, alt=4800, saida=saida, dprs=(1, 2))
    # A3 numerais, moedas, pontuação e sinais
    corpo = ""
    for w in (400, 700, 900):
        for f in faces:
            corpo += _rot(f"{f.label} · 30 px · {w}") + _linha(f, 30, w, txt=NUMS, lh=1.3)
            corpo += _linha(f, 30, w, txt=SINAIS, lh=1.3)
    for f in faces:
        for w in (400, 700):
            corpo += _rot(f"{f.label} · tabela 16 px · {w}") + _tab(f, w)
    folha("A3-numerais-moedas-sinais", faces, corpo, largura=1500, alt=3600, saida=saida, dprs=(1, 2))


def parte_b(saida):
    saida.mkdir(parents=True, exist_ok=True)
    for nome, fn, w in ap.APPS:
        corpo = f'<div style="--f:{A4.key};--k:1">{fn(w)}</div>'
        folha(f"B-{nome}", [A4], corpo, largura=w + 80, alt=2400, saida=saida, dprs=(2,))
    for nome, fn, w in ap.APPS:
        lado = w <= 760
        cols = "".join(f'<div style="--f:{f.key};--k:1;{"display:inline-block;vertical-align:top;margin-right:20px" if lado else "margin-bottom:24px"}">'
                       f'<div class="lab">{esc(f.label)}</div>{fn(w)}</div>' for f in (A3, A4))
        folha(f"B-{nome}-0003-vs-0004", [A3, A4], cols, largura=(2 * w + 130) if lado else w + 80, alt=4200, saida=saida, dprs=(1,))
    refs = [A4, SS3, MR, SS4]
    for nome in ("livro", "documento", "interface", "planilha", "site"):
        fn, w = next((f, ww) for n, f, ww in ap.APPS if n == nome)
        for modo in ("corpo", "xigual"):
            cols = ""
            for f in refs:
                k = (XH["a4"] / XH[f.key]) if modo == "xigual" else 1.0
                cab = f"{f.label} · {'altura-x igualada à 0.004' if modo == 'xigual' else 'mesmo corpo nominal'}"
                lado = w <= 760
                cols += (f'<div style="--f:{f.key};--k:{k:.4f};{"display:inline-block;vertical-align:top;margin:0 20px 24px 0" if lado else "margin-bottom:24px"}">'
                         f'<div class="lab">{esc(cab)}</div>{fn(w)}</div>')
            folha(f"B-referencias-{nome}-{modo}", refs, cols, largura=(2 * w + 130) if w <= 760 else w + 80, alt=6000, saida=saida, dprs=(1,))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", choices=["A", "B"])
    a.add_argument("--saida", default=str(ROOT / "provas/0.004"))
    o = a.parse_args()
    s = Path(o.saida)
    if o.so in (None, "A"):
        parte_a(s / "pesos-e-correcoes")
    if o.so in (None, "B"):
        parte_b(s / "aplicacoes")


if __name__ == "__main__":
    main()

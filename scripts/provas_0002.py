#!/usr/bin/env python
"""Provas comparativas da Arede Sans 0.002 (mesmos textos, tamanhos, pesos e renderização).

Gera PNGs em provas/0.002/:
  01  espaçamento: 0.001 x 0.002, 12/14/16/18/24 px, romano e itálico, pesos 400 e 700, DPR 1 e 2
  02  cenários reais: Arede 0.002 x Source Serif 4 x Source Sans 3 x Manrope
      (comunicação institucional, interface, documento, instrumento de trabalho)

As referências ficam fora do Git, em build/refs; a 0.001 é extraída do commit 6f67161 se faltar.
Uso: python scripts/provas_0002.py [01|02]
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prova_lib import ROOT, Face, esc, page, shot  # noqa: E402

OUT = ROOT / "provas" / "0.002"
BASE = ROOT / "build" / "baseline" / "v0.001"
REFS = ROOT / "build" / "refs"
FONTES001 = ("AredeSans[wght].ttf", "AredeSans-Italic[wght].ttf")


def recortar(png, margem=18):
    """Tira o branco que sobra embaixo (a janela do Chrome é mais alta que o conteúdo)."""
    from PIL import Image, ImageChops
    im = Image.open(png).convert("RGB")
    caixa = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    if caixa:
        im.crop((0, 0, im.width, min(im.height, caixa[3] + margem * (im.width // 1240 or 1)))).save(png)
    return png


def garantir_baseline():
    BASE.mkdir(parents=True, exist_ok=True)
    for n in FONTES001:
        if not (BASE / n).exists():
            dados = subprocess.run(["git", "show", "6f67161:fonts/variable/" + n], cwd=ROOT, capture_output=True, check=True).stdout
            (BASE / n).write_bytes(dados)


def faces():
    garantir_baseline()
    faltam = [n for n in ("sourceserif4/SourceSerif4-VariableFont_opsz,wght.ttf", "SourceSans3[wght].ttf", "Manrope[wght].ttf") if not (REFS / n).exists()]
    if faltam:
        raise SystemExit("faltam as fontes de referência em %s (fora do Git): %s" % (REFS, ", ".join(faltam)))
    return {
        "a1": Face("A1", "Arede Sans 0.001", BASE / FONTES001[0], BASE / FONTES001[1]),
        "a2": Face("A2", "Arede Sans 0.002", ROOT / "fonts/historico/0.002" / FONTES001[0], ROOT / "fonts/historico/0.002" / FONTES001[1]),
        "ss4": Face("S4", "Source Serif 4", REFS / "sourceserif4/SourceSerif4-VariableFont_opsz,wght.ttf",
                    REFS / "sourceserif4/SourceSerif4-Italic-VariableFont_opsz,wght.ttf", wght_range=(200, 900)),
        "ss3": Face("S3", "Source Sans 3", REFS / "SourceSans3[wght].ttf", REFS / "SourceSans3-Italic[wght].ttf", wght_range=(200, 900)),
        "mr": Face("MR", "Manrope", REFS / "Manrope[wght].ttf", None, wght_range=(200, 800)),
    }


TXT = ("A leitura prolongada pede ritmo estável: cada palavra nasce de espaços que o olho aprende a ignorar. "
       "Hoje, em Belém do Pará, a chuva das três horas organizou a tarde e a rede se encontrou no mesmo ponto.")
LINHA = "minimum nunc illum hinnh mmm ounou ooo oxo nvn AVA TOYOTA HOHO 0123456789 R$ 1.234,56 (50%) “aspas”, a/b e-mail"


def prova_espacamento(F, dpr, peso):
    cw = 620
    corpo = "<div style='display:flex;width:%dpx'>" % (2 * cw)
    for k in ("a1", "a2"):
        f = F[k]
        corpo += "<div style='width:%dpx;padding:14px 18px;border-right:1px solid #ddd'><div class=lab>%s · peso %d</div>" % (cw, f.label, peso)
        for px in (12, 14, 16, 18, 24):
            corpo += "<div style='%smargin:7px 0;line-height:1.45'>%s</div>" % (f.style(px, peso), esc(TXT if px < 24 else TXT[:70]))
        corpo += "<div style='%smargin:9px 0;line-height:1.45'>%s</div>" % (f.style(16, peso), esc(LINHA))
        corpo += "<div style='%smargin:9px 0;line-height:1.45'>%s</div>" % (f.style(14, peso, True), esc(TXT))
        corpo += "<div style='%smargin:9px 0;line-height:1.45'>%s</div>" % (f.style(18, peso, True), esc(TXT[:110]))
        corpo += "</div>"
    corpo += "</div>"
    nome = "01-espacamento-%d-dpr%d" % (peso, dpr)
    return recortar(shot(page([F["a1"], F["a2"]], corpo, width=2 * cw), OUT / (nome + ".png"), width=2 * cw, height=700, dpr=dpr, name=nome))


def cenarios(f):
    """Quatro cenários, escritos com a mesma marcação para qualquer família."""
    s = f.style
    tab = "font-variant-numeric:tabular-nums;"
    inst = ("<div class=lab>comunicação institucional</div>"
            "<div style='%smargin:8px 0 4px;line-height:1.15'>Rede de produtores amplia o circuito de música autoral da Amazônia</div>"
            "<div style='%smargin:6px 0;line-height:1.4;color:#4a3d62'>Oficinas, ensaios abertos e uma agenda compartilhada reúnem 40 artistas em Belém.</div>"
            "<div style='%sline-height:1.5'>%s</div>"
            "<div style='%smargin-top:6px;color:#777'>Foto: arquivo da produção. Texto de prova.</div>") % (
        s(28, 700), s(18, 400), s(16, 400), esc(TXT), s(12, 400))
    ui = ("<div class=lab>interface</div>"
          "<div style='display:flex;gap:18px;margin:8px 0;border-bottom:1px solid #ddd;padding-bottom:6px;%s'><b style='font-weight:600'>Projetos</b><span>Agenda</span><span>Contratos</span><span>Relatórios</span></div>"
          "<div style='%scolor:#555'>Nome do projeto</div>"
          "<div style='%smargin:3px 0 9px;border:1px solid #bbb;border-radius:6px;padding:7px 9px'>Festival Ver-o-Peso, edição 2027</div>"
          "<div style='display:inline-block;%sbackground:#2b1650;color:#fff;border-radius:6px;padding:7px 14px'>Salvar alterações</div>"
          "<div style='%smargin-top:10px;line-height:1.9'>"
          "<div style='display:flex;justify-content:space-between'><span>Cachê da banda</span><span style='%s'>R$ 12.400,00</span></div>"
          "<div style='display:flex;justify-content:space-between'><span>Som e luz</span><span style='%s'>R$ 8.950,50</span></div>"
          "<div style='display:flex;justify-content:space-between'><span>Hospedagem (3 diárias)</span><span style='%s'>R$ 1.760,00</span></div></div>"
          "<div style='%smargin-top:8px;color:#555'>Última edição há 3 minutos · 2 pendências · prazo 15/03/2027</div>") % (
        s(14, 400), s(12, 500), s(14, 400), s(14, 600), s(14, 400), tab, tab, tab, s(12, 400))
    doc = ("<div class=lab>documento</div>"
           "<div style='%smargin:8px 0 6px'>Contrato de prestação de serviços artísticos</div>"
           "<div style='%sline-height:1.5;margin:4px 0'><b style='font-weight:700'>Cláusula 1ª.</b> O contratado apresentará o espetáculo na data e no local ajustados, com duração mínima de 60 (sessenta) minutos, observadas as condições técnicas do anexo.</div>"
           "<div style='%sline-height:1.5;margin:4px 0'><b style='font-weight:700'>Cláusula 2ª.</b> O valor total é de R$ 12.400,00 (doze mil e quatrocentos reais), pago em duas parcelas iguais, a primeira até o dia 10/02/2027.</div>"
           "<div style='%sline-height:1.45;margin:6px 0;color:#555'>§ 1º Em caso de cancelamento, aplica-se o disposto no art. 7º, inciso II. 1 Veja o anexo A, p. 3.</div>") % (
        s(20, 700), s(12, 400), s(12, 400), s(11, 400))
    work = ("<div class=lab>instrumento de trabalho</div>"
            "<table style='%sborder-collapse:collapse;margin-top:8px;width:100%%'>"
            "<tr style='%s'><th align=left>Item</th><th align=right>Qtd</th><th align=right>Unit. (R$)</th><th align=right>Total (R$)</th></tr>"
            "<tr><td>Camarim com climatização</td><td align=right style='%s'>2</td><td align=right style='%s'>1.250,00</td><td align=right style='%s'>2.500,00</td></tr>"
            "<tr><td>Técnico de som</td><td align=right style='%s'>1</td><td align=right style='%s'>980,00</td><td align=right style='%s'>980,00</td></tr>"
            "<tr><td>Transporte de equipamento</td><td align=right style='%s'>3</td><td align=right style='%s'>410,75</td><td align=right style='%s'>1.232,25</td></tr>"
            "<tr style='%s'><td colspan=3 align=right>Total geral</td><td align=right style='%s'>4.712,25</td></tr></table>"
            "<div style='%smargin-top:10px;line-height:1.6'>Checklist: contrato assinado · rider recebido · hospedagem confirmada · passagem emitida · nota fiscal 0123456789</div>") % (
        s(13, 400), s(12, 600) + "border-bottom:1px solid #999;", tab, tab, tab, tab, tab, tab, tab, tab, tab, s(13, 700) + "border-top:1px solid #999;", tab, s(12, 400))
    return [inst, ui, doc, work]


def prova_cenarios(F, dpr=1):
    chaves = ("a2", "ss4", "ss3", "mr")
    cw = 520
    corpo = "<div style='display:flex;flex-wrap:wrap;width:%dpx'>" % (2 * cw)
    for k in chaves:
        f = F[k]
        corpo += "<div style='width:%dpx;padding:12px 16px;border:1px solid #e3e3e3'><div class=lab style='font-weight:700;color:#222'>%s</div>%s</div>" % (
            cw, f.label, "".join("<div style='margin:6px 0 14px'>%s</div>" % b for b in cenarios(f)))
    corpo += "</div>"
    nome = "02-referencias-dpr%d" % dpr
    return recortar(shot(page([F[k] for k in chaves], corpo, width=2 * cw), OUT / (nome + ".png"), width=2 * cw, height=2000, dpr=dpr, name=nome))


def main():
    which = sys.argv[1:] or ["01", "02"]
    F = faces()
    if "01" in which:
        for peso in (400, 700):
            for dpr in (1, 2):
                print(prova_espacamento(F, dpr, peso))
    if "02" in which:
        for dpr in (1, 2):
            print(prova_cenarios(F, dpr))


if __name__ == "__main__":
    main()

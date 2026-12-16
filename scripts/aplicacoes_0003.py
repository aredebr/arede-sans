"""Aplicações reais para as provas 0.003: cada função devolve um fragmento HTML que usa só variáveis CSS
(--f família, --k escala do corpo, --lh entrelinha) para poder ser composto com qualquer fonte, no mesmo
corpo nominal (--k: 1) ou com altura-x igualada (--k: x_ref / x_fonte, entrelinha na mesma proporção).

Cores da a.rede (Sistema de Design): berinjela da marca #1A0B2E, petróleo #183B42, menta #B8D0BC,
fundo #F7F5F2, destaque #732266. Textos de exemplo; números e nomes são ilustrativos.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARCA = ROOT / "build/refs/marca"

CSS = """
.app{font-family:var(--f);color:#1A0B2E;font-feature-settings:"kern" 1;font-optical-sizing:auto}
.app *{font-family:inherit}
.sz{font-size:calc(var(--k)*var(--px)*1px);line-height:calc(var(--lh)*1)}
.muted{color:#5b5163}
.tnum{font-variant-numeric:tabular-nums}
.logo svg{display:block;height:100%;width:auto}
.lab2{font:600 11px/1.3 -apple-system,Helvetica,Arial,sans-serif;color:#8a8190;letter-spacing:.04em;text-transform:uppercase;margin:0 0 8px}
"""


def svg(nome, fill=None):
    s = (MARCA / nome).read_text(encoding="utf-8")
    s = s[s.index("<svg"):]
    if fill:
        s = s.replace('fill="#1a0b2e"', f'fill="{fill}"').replace('fill="#1A0B2E"', f'fill="{fill}"')
    return s


def _p(px, lh, body, extra=""):
    return f'<div class="sz" style="--px:{px};--lh:{lh};{extra}">{body}</div>'


LIVRO = ("Belém amanhece devagar sobre a baía. Antes das seis, os barcos já encostaram na pedra do Ver-o-Peso "
         "e o cheiro de açaí, de peixe e de chuva recente toma conta da beira. Quem chega de fora estranha o "
         "barulho, mas logo entende o ritmo: cada banca conversa com a outra, cada freguês tem nome, cada "
         "preço é uma pequena negociação de afeto. É desse lugar que nasce a música que a cidade exporta sem "
         "perceber, uma mistura de guitarrada, carimbó e eletrônico que não cabe em nenhum rótulo.")
LIVRO2 = ("Durante anos, a produção cultural da Amazônia foi contada por quem estava longe dela. Os discos eram "
          "gravados aqui e explicados lá; os festivais aconteciam aqui e eram noticiados como curiosidade. "
          "Mudar isso exige método: arquivos organizados, contratos claros, direitos respeitados e uma rede "
          "de pessoas que confiam umas nas outras o bastante para trabalhar juntas por muito tempo.")


def livro(w):
    return f"""<div class="app" style="width:{w}px;padding:56px 64px;background:#fffdf9">
{_p(11, 1.4, '<span class="muted" style="letter-spacing:.12em;text-transform:uppercase">Capítulo 3</span>')}
{_p(34, 1.12, '<div style="font-weight:600;margin:10px 0 6px">A beira da cidade</div>')}
{_p(15, 1.4, '<div class="muted" style="font-style:italic;margin-bottom:22px">Notas sobre música, trabalho e memória em Belém do Pará</div>')}
{_p(16, 1.55, f'<p style="margin:0 0 .8em;text-indent:0">{LIVRO}</p><p style="margin:0 0 .8em;text-indent:1.4em">{LIVRO2}</p>'
    f'<p style="margin:0;text-indent:1.4em">Este livro reúne <i>relatos, documentos e entrevistas</i> feitos entre 2019 e 2026, '
    f'com produtoras, artistas e técnicos que construíram, quase sempre sem nenhum apoio, a infraestrutura de uma cena inteira.<sup>1</sup></p>')}
<hr style="border:0;border-top:1px solid #d9d2c8;margin:22px 0 10px;width:30%">
{_p(12, 1.45, '<span class="muted"><sup>1</sup> As entrevistas foram transcritas e revisadas pelas pessoas entrevistadas, que autorizaram a publicação.</span>')}
{_p(11, 1.2, '<div class="muted tnum" style="text-align:center;margin-top:26px">47</div>')}
</div>"""


def manifesto(w):
    return f"""<div class="app" style="width:{w}px;padding:56px 64px;background:#1A0B2E;color:#F7F5F2">
{_p(13, 1.3, '<div style="letter-spacing:.14em;text-transform:uppercase;color:#B8D0BC">Manifesto</div>')}
{_p(52, 1.02, '<div style="font-weight:700;margin:14px 0 22px;letter-spacing:-.01em">Tecnologia se faz com as pessoas, não para elas.</div>')}
{_p(19, 1.45, '<p style="margin:0 0 .7em">Acreditamos em sistemas que respeitam o tempo de quem trabalha, que guardam a memória das organizações e que devolvem às pessoas o controle sobre o que é delas.</p>'
    '<p style="margin:0">Trabalhamos a partir da Amazônia, com o mundo. <b>Rede é o nosso método:</b> cada decisão registrada, cada acesso explicado, cada entrega verificável.</p>')}
<div class="logo" style="height:40px;margin-top:36px">{svg('arede-institucional.svg', '#F7F5F2')}</div>
</div>"""


def cartaz(w):
    return f"""<div class="app" style="width:{w}px;height:{int(w * 1.414)}px;padding:48px;background:#B8D0BC;color:#183B42;position:relative;overflow:hidden">
<div style="position:absolute;right:-120px;top:-120px;width:520px;height:520px;border-radius:50%;border:48px solid #183B42;opacity:.12"></div>
{_p(14, 1.3, '<div style="letter-spacing:.16em;text-transform:uppercase;font-weight:600">Belém · 12 a 15 de março</div>')}
{_p(118, .9, '<div style="font-weight:900;margin:24px 0 18px;letter-spacing:-.02em">Som da beira</div>')}
{_p(26, 1.15, '<div style="font-weight:400;max-width:85%">Festival de música amazônica contemporânea, com guitarrada, carimbó, aparelhagem e eletrônico.</div>')}
{_p(17, 1.5, '<div class="tnum" style="position:absolute;left:48px;bottom:110px;font-weight:500">Qui 12 · Sex 13 · Sáb 14 · Dom 15<br>Entrada gratuita · Classificação livre</div>')}
<div class="logo" style="position:absolute;left:48px;bottom:44px;height:42px">{svg('arede-institucional.svg', '#183B42')}</div>
</div>"""


def site(w):
    nav = "".join(f'<span style="margin-left:26px">{t}</span>' for t in ("Soluções", "Organizações", "Conteúdos", "Sobre"))
    cards = "".join(f"""<div style="flex:1;background:#fff;border-radius:14px;padding:22px;border:1px solid #e6e0e8">
{_p(19, 1.2, f'<div style="font-weight:600;margin-bottom:8px">{t}</div>')}{_p(15, 1.5, f'<div class="muted">{d}</div>')}</div>"""
        for t, d in (("Relacionamentos", "Pessoas, organizações e vínculos num só lugar, com histórico de cada decisão."),
                     ("Projetos", "Etapas, ações e prazos, do edital à prestação de contas."),
                     ("Arquivos", "Documentos organizados e ligados ao trabalho que os produziu.")))
    return f"""<div class="app" style="width:{w}px;background:#F7F5F2">
<div style="display:flex;align-items:center;padding:20px 40px;background:#fff;border-bottom:1px solid #e6e0e8">
<div class="logo" style="height:26px">{svg('arede-institucional.svg')}</div>
{_p(15, 1, f'<div style="margin-left:auto;color:#183B42">{nav}<span style="margin-left:26px;background:#183B42;color:#fff;padding:9px 16px;border-radius:999px;font-weight:600">Fale conosco</span></div>')}
</div>
<div style="padding:56px 40px 36px">
{_p(46, 1.08, '<div style="font-weight:700;max-width:760px;letter-spacing:-.01em">Sistemas para organizações que trabalham em rede</div>')}
{_p(19, 1.5, '<div class="muted" style="max-width:640px;margin-top:16px">Da produção cultural à gestão de projetos: ferramentas simples, com a marca de cada organização e o cuidado de quem conhece o trabalho por dentro.</div>')}
</div>
<div style="display:flex;gap:18px;padding:0 40px 48px">{cards}</div>
</div>"""


def menus(w):
    itens = [("Início", False), ("Meu trabalho", True), ("Relacionamentos", False), ("Conversas", False),
             ("Agenda", False), ("Projetos", False), ("Arquivos", False), ("Organização", False)]
    side = "".join(f'<div style="padding:8px 12px;border-radius:8px;{"background:#E5EFEA;color:#183B42;font-weight:600" if a else ""}">{t}</div>' for t, a in itens)
    drop = "".join(f'<div style="padding:7px 14px;display:flex"><span>{t}</span><span class="muted" style="margin-left:auto">{k}</span></div>'
                   for t, k in (("Editar ficha", "E"), ("Duplicar", "⌘D"), ("Mover para…", "M"), ("Arquivar", "⌘⌫")))
    prato = "".join(f'<div style="display:flex;align-items:baseline;margin:0 0 10px"><span style="font-weight:600">{p}</span>'
                    f'<span style="flex:1;border-bottom:1px dotted #9b8fa3;margin:0 8px"></span><span class="tnum">{v}</span></div>'
                    f'<div class="muted" style="margin:-6px 0 14px">{d}</div>'
                    for p, v, d in (("Pato no tucupi", "R$ 78,00", "jambu, arroz de jambu e farinha d'água"),
                                    ("Filhote na brasa", "R$ 92,00", "vinagrete de cupuaçu e baião"),
                                    ("Tacacá", "R$ 32,00", "camarão seco, goma e jambu"),
                                    ("Açaí com peixe frito", "R$ 54,00", "farinha de tapioca")))
    return f"""<div class="app" style="width:{w}px;display:flex;gap:28px;padding:32px;background:#F7F5F2">
<div style="width:230px;background:#fff;border-radius:14px;padding:14px;border:1px solid #e6e0e8">{_p(14, 1.25, side)}
<div style="border-top:1px solid #eee;margin-top:14px;padding-top:12px;display:flex;align-items:center;gap:8px">
<div class="logo" style="height:16px">{svg('arede-symbol.svg', '#8a8190')}</div>{_p(11, 1.2, '<span class="muted">tecido pela arede</span>')}</div></div>
<div style="width:230px">{_p(14, 1.25, f'<div style="background:#fff;border-radius:12px;border:1px solid #e6e0e8;box-shadow:0 8px 24px rgba(26,11,46,.08);padding:6px 0">{drop}</div>')}</div>
<div style="flex:1;background:#fffdf9;border-radius:14px;padding:26px 30px;border:1px solid #e6e0e8">
{_p(12, 1.3, '<div style="letter-spacing:.14em;text-transform:uppercase;color:#732266;font-weight:600">Festival da beira · Cardápio</div>')}
{_p(30, 1.1, '<div style="font-weight:700;margin:8px 0 18px">Cozinha paraense</div>')}{_p(15, 1.35, prato)}</div>
</div>"""


def formulario(w):
    def campo(rot, val, dica="", erro=False):
        borda = "#B3261E" if erro else "#cfc7d3"
        return (f'<div style="margin-bottom:16px">{_p(13, 1.3, '<div style="font-weight:600;margin-bottom:6px">' + rot + '</div>')}'
                f'<div style="border:1px solid {borda};border-radius:10px;padding:10px 12px;background:#fff">{_p(15, 1.3, val)}</div>'
                + (_p(12, 1.35, f'<div style="color:{"#B3261E" if erro else "#5b5163"};margin-top:5px">{dica}</div>') if dica else "") + '</div>')
    return f"""<div class="app" style="width:{w}px;padding:36px 40px;background:#F7F5F2">
{_p(24, 1.15, '<div style="font-weight:700;margin-bottom:4px">Nova organização</div>')}
{_p(14, 1.45, '<div class="muted" style="margin-bottom:22px">Os dados ficam visíveis só para quem administra o sistema.</div>')}
<div style="display:grid;grid-template-columns:1fr 1fr;gap:0 18px">
<div>{campo("Razão social", "Amazônia Co.Lab Assessoria Ltda.")}</div>
<div>{campo("CNPJ", '<span class="tnum">00.000.000/0001-00</span>', "Somente números ou com pontuação.")}</div>
<div>{campo("E-mail para cobrança", "financeiro@exemplo.org", "Formato de e-mail inválido.", True)}</div>
<div>{campo("Município", "Belém (PA)")}</div></div>
{campo("Observações (opcional)", '<span class="muted">Ex.: contrato vinculado ao projeto de circulação.</span>')}
<div style="display:flex;gap:10px;margin-top:6px">{_p(15, 1, '<span style="background:#183B42;color:#fff;padding:11px 18px;border-radius:999px;font-weight:600">Salvar organização</span>')}
{_p(15, 1, '<span style="padding:11px 18px;border-radius:999px;border:1px solid #cfc7d3">Cancelar</span>')}</div>
</div>"""


def documento(w):
    return f"""<div class="app" style="width:{w}px;padding:56px 64px;background:#fff">
<div style="display:flex;align-items:flex-start"><div class="logo" style="height:30px">{svg('arede-institucional.svg')}</div>
{_p(11, 1.45, '<div class="muted" style="margin-left:auto;text-align:right">Belém (PA), 16 de dezembro de 2026<br>Ofício nº 027/2026</div>')}</div>
{_p(13, 1.5, '<div style="margin:34px 0 22px">À<br>Secretaria de Cultura<br><b>Assunto:</b> prestação de contas parcial do projeto</div>')}
{_p(13, 1.6, '<p style="margin:0 0 .9em">Senhora Secretária,</p><p style="margin:0 0 .9em">Encaminhamos a prestação de contas parcial referente à execução das etapas 1 a 3, conforme cláusula quinta do termo de fomento. Os comprovantes estão organizados por natureza de despesa e numerados na ordem do relatório financeiro.</p>'
    '<p style="margin:0 0 .9em">Ressaltamos que as metas de público e de formação foram cumpridas integralmente, e que a única alteração de cronograma decorreu da mudança de data do evento de encerramento, previamente comunicada.</p><p style="margin:0">Atenciosamente,</p>')}
{_p(13, 1.4, '<div style="margin-top:34px"><b>Marcel</b><br><span class="muted">Sócio administrador</span></div>')}
<div style="border-top:1px solid #e6e0e8;margin-top:40px;padding-top:10px">{_p(10, 1.4, '<span class="muted">Avenida Generalíssimo Deodoro, 1893 · Nazaré · Belém (PA) · CEP 66040-140</span>')}</div>
</div>"""


def planilha(w):
    cab = ("Projeto", "Etapa", "Orçado", "Executado", "%", "Situação")
    lin = [("Disco ao vivo", "Gravações", "48.500,00", "41.230,90", "85", "Em andamento"),
           ("Som da beira", "Produção", "126.000,00", "126.000,00", "100", "Concluída"),
           ("Exposição itinerante", "Montagem", "212.300,00", "38.114,55", "18", "Aguardando retorno"),
           ("Oficinas de áudio", "Formação", "19.800,00", "11.880,00", "60", "Em andamento"),
           ("Acervo digital", "Catalogação", "64.750,00", "0,00", "0", "A fazer"),
           ("Circulação 2027", "Planejamento", "88.000,00", "4.400,00", "5", "Em andamento")]
    th = "".join(f'<th style="text-align:{"right" if i in (2, 3, 4) else "left"};padding:7px 10px;border-bottom:2px solid #183B42">{c}</th>' for i, c in enumerate(cab))
    tr = "".join("<tr>" + "".join(f'<td class="{"tnum" if i in (2, 3, 4) else ""}" style="text-align:{"right" if i in (2, 3, 4) else "left"};padding:6px 10px;border-bottom:1px solid #ece6ee">{v}</td>' for i, v in enumerate(l)) + "</tr>" for l in lin)
    tot = '<tr style="font-weight:700"><td style="padding:8px 10px">Total</td><td></td><td class="tnum" style="text-align:right;padding:8px 10px">559.350,00</td><td class="tnum" style="text-align:right;padding:8px 10px">221.625,45</td><td class="tnum" style="text-align:right;padding:8px 10px">40</td><td></td></tr>'
    return f"""<div class="app" style="width:{w}px;padding:28px;background:#fff">
{_p(13, 1.35, f'<table style="border-collapse:collapse;width:100%"><thead><tr>{th}</tr></thead><tbody>{tr}{tot}</tbody></table>')}
</div>"""


def indicadores(w):
    kpis = [("Receita do trimestre", "R$ 1.284.930", "+12,4%", True), ("Despesas", "R$ 912.408", "−3,1%", True),
            ("Margem", "28,99%", "+4,2 p.p.", True), ("A receber em 30 dias", "R$ 318.775", "−8,0%", False)]
    cards = "".join(f"""<div style="background:#fff;border-radius:14px;padding:18px 20px;border:1px solid #e6e0e8">
{_p(12, 1.3, f'<div class="muted">{t}</div>')}{_p(30, 1.1, f'<div class="tnum" style="font-weight:700;margin:8px 0 6px">{v}</div>')}
{_p(13, 1.2, f'<div class="tnum" style="color:{"#1E6B52" if ok else "#B3261E"};font-weight:600">{d} <span class="muted" style="font-weight:400">vs. trimestre anterior</span></div>')}</div>""" for t, v, d, ok in kpis)
    linhas = "".join(f'<div style="display:flex;padding:7px 0;border-bottom:1px solid #ece6ee"><span>{a}</span><span class="tnum" style="margin-left:auto;width:120px;text-align:right">{b}</span><span class="tnum muted" style="width:90px;text-align:right">{c}</span></div>'
                     for a, b, c in (("Patrocínios", "R$ 640.000,00", "49,8%"), ("Bilheteria", "R$ 211.380,50", "16,5%"),
                                     ("Editais", "R$ 389.000,00", "30,3%"), ("Outras receitas", "R$ 44.549,50", "3,4%")))
    return f"""<div class="app" style="width:{w}px;padding:28px;background:#F7F5F2">
{_p(20, 1.2, '<div style="font-weight:700;margin-bottom:16px">Indicadores financeiros · 4º trimestre</div>')}
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px">{cards}</div>
<div style="background:#fff;border-radius:14px;padding:16px 20px;margin-top:14px;border:1px solid #e6e0e8">{_p(14, 1.3, linhas)}</div>
</div>"""


def interface(w):
    est = {"Em andamento": ("#183B42", "#E5EFEA"), "Aguardando retorno": ("#8A5A00", "#F7E9C8"),
           "Bloqueada": ("#B3261E", "#FBE9EB"), "Concluída": ("#245C9A", "#DCE9F8"), "A fazer": ("#5b5163", "#EFE4EF")}
    rows = [("Contrato de gravação · disco ao vivo", "Relacionamentos", "Hoje", "Em andamento", "MV"),
            ("Prestação de contas parcial", "Disco ao vivo", "18/12", "Aguardando retorno", "EM"),
            ("Mapa de palco revisado", "Som da beira", "19/12", "Bloqueada", "VI"),
            ("Ficha técnica do disco", "Acervo digital", "20/12", "A fazer", "MV"),
            ("Release para imprensa", "Som da beira", "12/12", "Concluída", "VI"),
            ("Orçamento de transporte fluvial", "Circulação 2027", "06/01", "Em andamento", "EM"),
            ("Autorização de uso de imagem", "Exposição itinerante", "09/01", "A fazer", "MV")]
    tr = "".join(f"""<div style="display:grid;grid-template-columns:1fr 170px 70px 180px 34px;align-items:center;padding:8px 14px;border-bottom:1px solid #ece6ee">
<span style="font-weight:500">{a}</span><span class="muted">{b}</span><span class="tnum muted">{c}</span>
<span><span style="background:{est[d][1]};color:{est[d][0]};padding:3px 9px;border-radius:999px;font-weight:600">{d}</span></span>
<span style="width:24px;height:24px;border-radius:50%;background:#EFE4EF;color:#481143;display:inline-flex;align-items:center;justify-content:center;font-weight:600">{e}</span></div>""" for a, b, c, d, e in rows)
    return f"""<div class="app" style="width:{w}px;display:flex;background:#F7F5F2">
<div style="width:200px;background:#183B42;color:#E5EFEA;padding:18px 14px">
<div style="display:flex;align-items:baseline;gap:4px;margin-bottom:22px"><div class="logo" style="height:20px">{svg('arede-institucional.svg', '#F7F5F2')}</div>{_p(13, 1, '<span style="color:#B8D0BC;font-weight:600">.me</span>')}</div>
{_p(13, 1.3, "".join(f'<div style="padding:7px 10px;border-radius:8px;{"background:rgba(184,208,188,.18);color:#fff;font-weight:600" if t == "Meu trabalho" else ""}">{t}</div>' for t in ("Início", "Meu trabalho", "Relacionamentos", "Conversas", "Agenda", "Projetos", "Arquivos", "Organização")))}</div>
<div style="flex:1;padding:20px 22px">
<div style="display:flex;align-items:center;margin-bottom:14px">{_p(20, 1.2, '<span style="font-weight:700">Meu trabalho</span>')}
{_p(13, 1, '<span style="margin-left:14px;margin-right:16px" class="muted">7 ações · 2 aguardando retorno</span>')}
{_p(13, 1, '<span style="margin-left:auto;border:1px solid #cfc7d3;background:#fff;border-radius:8px;padding:7px 12px;width:240px;display:inline-block" class="muted">Pesquisar ações, pessoas…</span>')}</div>
<div style="background:#fff;border-radius:12px;border:1px solid #e6e0e8">{_p(13, 1.3, f'<div style="display:grid;grid-template-columns:1fr 170px 70px 180px 34px;padding:9px 14px;border-bottom:1px solid #e6e0e8;font-weight:600;color:#5b5163"><span>Ação</span><span>Projeto</span><span>Prazo</span><span>Estado</span><span></span></div>{tr}')}</div>
</div></div>"""


def institucional(w):
    sig = f"""<div style="display:flex;align-items:center;gap:18px;padding:22px;background:#fff;border-radius:14px;border:1px solid #e6e0e8">
<div class="logo" style="height:46px">{svg('arede-symbol.svg')}</div><div style="border-left:1px solid #e6e0e8;padding-left:18px">
{_p(16, 1.25, '<div style="font-weight:700">Marcel</div>')}{_p(13, 1.4, '<div class="muted">Sócio administrador · Arede</div><div class="tnum">+55 91 0000-0000 · arede.me</div>')}</div></div>"""
    cartao = f"""<div style="width:340px;height:200px;background:#1A0B2E;border-radius:14px;padding:24px;color:#F7F5F2;position:relative">
<div class="logo" style="height:30px">{svg('arede-institucional.svg', '#F7F5F2')}</div>
{_p(14, 1.35, '<div style="position:absolute;left:24px;bottom:22px"><div style="font-weight:600">Tecnologia para organizações</div><div style="color:#B8D0BC">Belém · Amazônia · Brasil</div></div>')}</div>"""
    capa = f"""<div style="flex:1;min-width:420px;height:236px;background:#183B42;border-radius:14px;padding:28px;color:#F7F5F2;position:relative;overflow:hidden">
<div style="position:absolute;right:-60px;bottom:-90px;width:300px;height:300px;border-radius:50%;background:#B8D0BC;opacity:.18"></div>
{_p(12, 1.3, '<div style="letter-spacing:.14em;text-transform:uppercase;color:#B8D0BC">Apresentação institucional · 2027</div>')}
{_p(38, 1.05, '<div style="font-weight:700;margin-top:14px;max-width:420px">Sistemas que trabalham em rede com você</div>')}
<div class="logo" style="position:absolute;left:28px;bottom:24px;height:24px">{svg('arede-institucional.svg', '#F7F5F2')}</div></div>"""
    return f"""<div class="app" style="width:{w}px;padding:28px;background:#F7F5F2">
<div style="display:flex;gap:18px;align-items:stretch">{cartao}{capa}</div>
<div style="display:flex;gap:18px;margin-top:18px;align-items:flex-start">{sig}
<div style="flex:1;background:#fff;border-radius:14px;padding:20px 24px;border:1px solid #e6e0e8">
<div style="display:flex;align-items:baseline;gap:5px"><div class="logo" style="height:28px">{svg('arede-institucional.svg')}</div>{_p(18, 1, '<span style="color:#7aa58a;font-weight:600">.dev</span>')}
<span style="width:18px"></span><div class="logo" style="height:28px">{svg('arede-institucional.svg')}</div>{_p(18, 1, '<span style="color:#7aa58a;font-weight:600">.me</span>')}</div>
{_p(14, 1.45, '<div class="muted" style="margin-top:10px">Logomarca única com os selos de contexto em texto (.dev, .me), compostos na própria família.</div>')}</div></div>
</div>"""


APPS = [("livro", livro, 680), ("manifesto", manifesto, 680), ("cartaz", cartaz, 560), ("site", site, 1180),
        ("menus", menus, 1180), ("formulario", formulario, 760), ("documento", documento, 680),
        ("planilha", planilha, 900), ("indicadores", indicadores, 1180), ("interface", interface, 1180),
        ("institucional", institucional, 1180)]

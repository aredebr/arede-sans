# Changelog

## 1.000 (2026-12-16; publicação pública sob a OFL 1.1)

Marcel autorizou a publicação pública e a submissão ao Google Fonts. Desenho idêntico ao da 0.004 aprovada: só mudam `name` (versão, copyright com a URL do repositório) e `head`; todas as demais tabelas das variáveis são idênticas.

- Versão 1.000 (`head.fontRevision`, nameID 5).
- Copyright com a URL do repositório nas fontes (nameID 0) e na primeira linha de `OFL.txt`.
- Pastas no formato do Google Fonts: `fonts/variable` passa a ser a variável **sem hinting** (o que o Google Fonts recebe para famílias novas), `fonts/com-hinting` guarda a variável com ttfautohint, `fonts/ttf` (antes `fonts/estaticas`, 18 estáticas com hinting) e `fonts/webfonts` (antes `fonts/web`). `fonts/sem-hinting` deixa de existir.
- `CONTRIBUTORS.txt`; README público em inglês, com imagem, instruções de construção e declaração do uso de IA; as notas técnicas em português vão para `documentation/notas-de-desenvolvimento.md`.
- `scripts/qa.sh` sem nenhuma exclusão: Fontbakery 0 FAIL e 0 ERROR, 12 avisos revisados.

## Licença (2026-12-16)

SIL Open Font License 1.1 sem Reserved Font Name, decidida pelo Marcel; titulares Marcel Arêde e Márcio Arêde. Acrescenta `OFL.txt`, `AUTHORS.txt` e as strings de licença nas tabelas `name` (IDs 13 e 14). Desenho idêntico ao da 0.004: só `name` e `head.modified` mudam. A versão da fonte segue 0.004. `scripts/qa.sh` passa a excluir também `googlefonts/license/OFL_copyright`, que só fecha com a URL do repositório público.

## 0.004 (referência desde 2026-12-16; uso institucional privado, não publicada)

Aprovada artisticamente pelo Marcel em 2026-12-16, com o nome **Arede Sans** definitivo e a investigação artística encerrada. `fonts/variable` e `sources/` passam a ser a 0.004 (build padrão); a 0.003 fica em `fonts/historico/0.003` (reproduzível com `ARDE_EXP=c0003`) e a 0.002 em `fonts/historico/0.002`, ambas verificadas bit a bit na CI. Relatório: `documentation/investigacao-0.004.md`.

Integração para uso institucional privado, sem mudança de desenho:

- `fonts/variable` com hinting; as mesmas variáveis sem hinting em `fonts/sem-hinting`.
- `fonts/estaticas`: 18 instâncias TTF (9 pesos, romano e itálico), com hinting, geradas por `scripts/distribuicao.py` com nomes RIBBI e família tipográfica; conferidas contra a variável (avanços e recursos OpenType) e no Fontbakery (perfil universal, sem falhas).
- `fonts/web`: WOFF2 das variáveis e `arede-sans.css`.
- `scripts/build.sh` passa a gerar tudo; a CI reconstrói e exige igualdade com os arquivos versionados.
- Guia de uso (`documentation/uso-institucional.md`) e condições de licenciamento para decisão (`documentation/licenciamento.md`). Nenhuma licença adicionada; nada publicado.

Conteúdo da 0.004, como aprovado (antes candidata):

- Pesos fortes: mestre 700 a partir do desenho 800 da R13, mestre 900 extrapolado (900 + 0,6 × (900 − 700)) com salvaguarda de contraformas, pontas retas mais quadradas. Haste do l no Black: 112 → 128; passos iguais de 400 a 900. Leves e centrais inalterados.
- Correções: laços e espinhos dos contornos traçados (furos e fendas nos pesos fortes de t, f, z, Z, M, W, 4, s, a, ç, §); alinhamento vertical de ħ đ ð ß ẞ æ œ ł Ð Þ π ∂ ∑ Ω, moedas, # % ¶ ! ? (desciam até 46 unidades abaixo da linha de base no Black); barras de ħ đ ₫ ð e do f itálico sem furo; margens do 1 proporcional.
- Novos: ŀ Ŀ ⁰ ₀. Sinais matemáticos com largura única.
- Hinting: ttfautohint na fonte variável (`scripts/autohint.py`), com tudo o mais idêntico; prova nativa no Windows, macOS e Linux (`.github/workflows/provas-nativas.yml`).
- Auditorias: `scripts/auditar_furos.py`, `scripts/auditar_contornos.py`; simulação de hinting `scripts/hinting.py`.
- Provas em `provas/0.004/` com a logomarca original aprovada e a comunicação aprovada.
- 12 testes passam; Fontbakery 0 FAIL, 0 ERROR, 12 avisos (eram 13). A CI reproduz a candidata (com e sem hinting).
- Versão 0.004 (`head.fontRevision`, nameID 5).

## 0.003 (investigação óptica; referência de desenvolvimento até a 0.004, privada, não publicada)

Adotada pelo Marcel em 2026-12-16 como referência de desenvolvimento: `fonts/variable` e `sources/` passam a ser a 0.003 (build padrão). A 0.002 fica em `fonts/historico/0.002/`, na tag `v0.002` e reproduzível bit a bit com `ARDE_EXP=v0002` (verificado na CI). Relatório: `documentation/investigacao-0.003.md`.

- Quatro experimentos compilados separadamente (romano e itálico, 100 a 900), por operadores paramétricos do build, inativos por padrão: `scripts/arede_sans/optica.py`, `overshoot.py`, `superelipse.py`, `encontros.py`; `scripts/exp.sh` compila variantes em `build/exp/`. Sem `ARDE_EXP` a 0.002 sai idêntica bit a bit.
- Adotado na candidata: altura-x 540 com metade do crescimento na largura; Regular com haste 64 (100 e 900 iguais); overshoot de 6 (minúsculas) e 8 (capitulares e algarismos); h com o arco do n; m 6% mais largo. Ascendentes em 700, t sobe 20, ganchos de f, g, j, y reduzidos, pingos, acentos e pontuação da zona da altura-x acompanham.
- Testado e não adotado: superelipse (2% e 4%), contraste mínimo (6% e 10%), alívio genérico dos encontros. Eixo opsz avaliado e não necessário agora.
- Provas compiladas no Chrome em `provas/0.003/` (experimentos e aplicações reais com a logomarca, contra a 0.002, Source Sans 3, Manrope e Source Serif 4, no mesmo corpo e com altura-x igualada); medidas em `scripts/medir_0003.py`.
- Candidata: 12 testes passam; Fontbakery 0 FAIL / 0 ERROR; nenhum par A–Z a–z com folga menor que 10 em 400, 700 e 900. A CI compila e verifica a candidata. `scripts/qa.sh` aceita a pasta das fontes.
- Versão 0.003 na candidata (`head.fontRevision`, nameID 5).

## 0.002 (refinamento óptico, privado, não publicado)

Preserva os desenhos e a direção artística da R13: nenhum contorno foi alterado. Mudam só espaçamento, kerning e métricas.

- Espaçamento óptico dos glifos: a margem de cada lado deixou de ser quase constante por tipo de forma (n 26, o 21, A 16, H 29) e passou a depender do branco que a letra já traz (`metrics.optical_margins`). Calibrado em Source Sans 3 e Manrope. Folga entre hastes em n–n: 0,91 da haste (0.001) para 1,51 (referências: 1,76 a 1,91). H–H: 1,02 para 2,11.
- Itálico espaçado no desenho desinclinado: n–n 99 → 90 (romano 86); H–H 165 → 115 (romano 120). Romano e itálico têm o mesmo ritmo.
- Espaço entre palavras 180 → 200.
- Kerning de letra+j recalculado na geometria do próprio itálico (o gancho do j itálico é mais curto; a herança do romano fechava o j contra a letra anterior).
- Varredura de todos os pares A–Z a–z (romano e itálico, 400 e 700): nenhum par com folga menor que 10 unidades (`scripts/varrer_pares.py`).
- Rasterização estudada (`scripts/raster_estudo.py`): fontes seguem sem instruções TrueType; `gasp` 0xFFFF já presente. O ttfautohint não melhora hastes nem altura de x; altura de x = 500 cai em pixel inteiro em 12, 14, 16, 18 e 24 px.
- Ferramentas de medida e de prova: `scripts/medir.py`, `fit_espacamento.py`, `prova_lib.py`, `provas_0002.py`; provas em `provas/0.002/`.
- Testes: `test_espacamento_otico` e `test_folga_minima_letra_mais_j` (12 no total).
- Versão 0.002 (`head.fontRevision`, nameID 5). Abaixo de 1.000 de propósito.

## 0.001 e anteriores (não publicado)

- Fundação do repositório privado `aredebr/arede-sans` (nome de trabalho).
- Patrimônio R13 copiado para `heritage/r13` com manifesto de checksums. O zip base R12 não é versionado; só o hash.
- Auditoria dos 9.540 SVGs: itálico 526/526 glifos compatíveis entre os 9 pesos; romano 439 compatíveis e 87 incompatíveis (10 letras base `a c e g o r s v x y` e seus compostos), que vêm de vetorização de raster e foram redesenhadas.
- Conversor analítico de traço em contorno (`scripts/arede_sans`): estrutura idêntica entre pesos, terminais e junções redondos. Validado contra o Skia em 8.685 contornos (romano compatível e itálico): sem erros, mediana de divergência 0,05% a 0,08%, máximo 1,25% (anéis finos do peso 100).
- Fontes de origem: UFOs dos 5 mestres (100, 300, 400, 700, 900) de romano e itálico, designspaces e `config.yaml` do gftools builder. Inventário GF (Kernel, Core, Plus, Vietnamese), composição por componentes.
- Kerning óptico calibrado nos 40 pares da R13.
- Marcas: âncoras sintetizadas, empilhamento, `caroncomb.alt`, círculo pontilhado, pontos de divisão das ligaduras.
- Recursos OpenType: `kern`, `mark`, `mkmk`, `ccmp`, `locl`, `liga`, `dlig`, `ss01`, `zero`, `tnum`, `case`.
- Fontes variáveis compiladas (`AredeSans[wght].ttf` e `AredeSans-Italic[wght].ttf`) com STAT, fvar e 9 instâncias nomeadas. Tabela `meta`.
- Métricas verticais da família (hhea 910/-290, win calculado).
- Testes de modelagem com HarfBuzz (10) e `scripts/qa.sh` com Fontbakery.
- CI (`.github/workflows/build.yml`) e Dependabot só para atualizações de segurança, no padrão da Arede Display.
- Kerning de letra+j: o gancho do j abria quase um espaço de palavra; agora a haste entra por uma fração do recuo (folgas mínimas mantidas).
- Espécime navegável em HTML único (`documentation/especime/index.html`) com pesos, itálico, recursos OpenType, glifos, idiomas e cobertura medida pelo shaperglot.

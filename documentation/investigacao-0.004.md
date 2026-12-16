# Candidata 0.004: pesos fortes, correções e hinting

> **Estado (2026-12-16):** a 0.004 foi aprovada artisticamente pelo Marcel e passou a ser a referência. O texto abaixo é o relatório da candidata, preservado como foi entregue; os arquivos hoje estão em `fonts/variable` (com hinting) e `fonts/sem-hinting`, e a 0.003 em `fonts/historico/0.003`.


Último passe de maturidade artística e técnica pedido pelo Marcel em 2026-12-16, sobre a 0.003 (referência de desenvolvimento). A candidata fica em `fonts/candidata/0.004/` (com hinting) e `fonts/candidata/0.004/sem-hinting/`, separada da referência (`fonts/variable`, que segue sendo a 0.003, idêntica). Compila com `./scripts/candidata.sh 0.004 c0004`; a CI reproduz os dois pares de arquivos e roda os testes e o Fontbakery neles.

Continuam reservados ao Marcel: nome definitivo, licença, publicação e adoção institucional.

## 1. Pesos fortes

Na 0.003 a progressão comprimia no fim: a haste do `l` crescia 11 unidades por passo até 700 e só 7 e 8 depois. Testei engrossar o traço por deslocamento (rejeitado: caroços nos glifos traçados, como ə, e, s, t, f, j) e passei a buscar os mestres fortes no próprio desenho da R13:

- o mestre 700 vem do desenho 800 da R13;
- o mestre 900 é uma extrapolação ponto a ponto, 900 + 0,6 × (900 − 700), com uma salvaguarda: se alguma contraforma se inverte ou encolhe demais (menos de 80% nos sinais pequenos, 50% nos demais), o glifo usa um fator menor. Isso só aconteceu no °, no № itálico, em ⁸ e ₈ e no ▫;
- pontas retas das hastes um pouco mais quadradas nos pesos fortes (superelipse 2,6 a partir de 500), o que dá mais autoridade sem perder a fluidez. As pontas das curvas e dos ganchos não mudam.

Testados e não adotados: alargar a linha média dos pesos fortes (2% a 4%), puxar a abertura das pontas diagonais (caroços) e traço-alvo por deslocamento.

Haste do `l` (unidades, romano):

| peso | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.003 | 25 | 38 | 51 | 64 | 75 | 86 | 97 | 104 | 112 |
| 0.004 | 25 | 38 | 51 | 64 | 77 | 90 | 104 | 116 | 128 |

De 400 a 900 os passos ficam iguais (13, 13, 14, 12, 12). 100, 200, 300 e 400 não mudam; Medium e SemiBold mudam pouco. A largura acompanha (n: 699 no Bold, 731 no Black). Prova: `provas/0.004/pesos-e-correcoes/A1-escala-de-pesos-*.png`.

## 2. Correções

Uma auditoria de rasterização (`scripts/auditar_furos.py`: cada glifo, nove pesos, procura de furos brancos que não são contraformas) e uma de contornos (`scripts/auditar_contornos.py`) acharam defeitos que já existiam na 0.003, além dos que o Marcel apontou.

- **Laços e espinhos** (`scripts/arede_sans/desembaraco.py`): os contornos traçados da R13 cruzam a si mesmos em laços minúsculos ou voltam sobre si num espinho. Nos pesos fortes isso aparecia como furos e fendas brancas: no `t` e no `f`, nas quinas internas do `z`, `Z`, `M`, `W`, `4`, e em fendas no `s`, `a` itálico, `ç`, `§`. Os laços são recolhidos no ponto de cruzamento e os espinhos vão para a base da cunha, sem mudar a quantidade de nós (os mestres continuam compatíveis).
- **Alinhamento vertical** (`optica.alinha`): parte da R13 foi desenhada com o traço centrado nas linhas, e esses glifos cresciam para fora conforme o peso. No Black o ħ descia 46 unidades abaixo da linha de base e passava 41 da altura das maiúsculas; o mesmo com đ, ð, ß, ẞ, æ, Æ, œ, Œ, ł, Ł, Ð, Đ, Ħ, Þ, þ, ı, π, ∂, ∏, ∑, ∆, Ω, µ, ‰, ¶, #, %, ¥, €, £, ₩ e outras moedas, ! e ?. Agora cada borda fica, em todos os pesos, onde está na Regular (ou na linha, quando a Regular passa a até 8 unidades dela). A Regular muda no máximo 8 unidades.
- **ħ, đ, ₫ e ð**: a barra encostava no arco (ou no bojo) e fechava um furinho que virava mancha. Nos pesos acima de 400 ela sobe até ficar a 0,35 traço do arco e, se não couber, afina até 62%. O ð melhorou, mas o cruzamento do traço com a haste continua denso no Black: é desenho da R13.
- **f itálico**: a ponta do gancho encostava no fim da barra e fechava um furo. A parte da barra à direita da haste encurta nos pesos fortes.
- **ŀ e Ŀ** acrescentados (l e L com ponto central, compostos). **⁰ e ₀** acrescentados (o 0 reduzido à altura do ¹, com o traço igual ao do ¹).
- **E**: o braço do meio é inclinado de propósito (7%, igual em todos os pesos) e não passa da haste na 0.004; não mudei o desenho.
- **ḿ**: verifiquei; o acento cai no centro do m (pela âncora do m, que a modelagem usa ao decompor o ḿ). Não houve o que corrigir.

Prova: `A2-correcoes-*.png`.

## 3. Numerais, moedas, pontuação e sinais de trabalho

- **1 proporcional**: tinha pé largo e margens de 7 a 8 unidades. Em `111.111,11` ou `11:11` os pés se encostavam e no Black viravam uma barra. As margens passam a 70% das do H (41 na Regular, 36 no Black).
- **Sinais matemáticos** (+ − × ÷ = ≠ < > ≤ ≥ ± ¬ ≈): mesma largura, a do +, centrados, para alinharem em tabelas. O ≈ e o ¬ estreitam até 6% para manter respiro.
- Tabulares conferidos (largura única em cada mestre, romano e itálico); moedas e pontuação alinhadas pelo item 2.

Prova: `A3-numerais-moedas-sinais-*.png` (com tabela tabular e proporcional lado a lado).

Ficam como estão, para apreciação: os superiores e inferiores (⁴ e ¼) fecham a contraforma pequena a partir de 800, e os triângulos vazados pequenos (▹ ▿) quase fecham no Black. São desenhos da R13 em escala reduzida; refazê-los com compensação de traço é trabalho de desenho, não de correção.

## 4. Hinting

O ttfautohint (1.8.4, pelo `ttfautohint-py`) aceita a fonte variável. `scripts/autohint.py` aplica e confere: contornos, `gvar`, `HVAR`, `fvar`, `STAT`, métricas, `GSUB`, `GPOS`, `GDEF`, `cmap`, `name`, `meta` e `post` saem idênticos; entram só as instruções (`fpgm`, `prep`, `cvt`, `gasp`). As zonas de alinhamento da Arede Sans são as mesmas em todos os pesos, o que permite instruções calculadas no mestre padrão valerem para a variação inteira. Custo: +23 KB por arquivo (285 → 308 KB).

Simulação (FreeType, `scripts/hinting.py`, `provas/0.004/hinting/`): fração de linhas de borda em meio-tom, menor é mais nítido.

| modo | 100 | 300 | 400 | 500 | 600 a 900 |
| --- | --- | --- | --- | --- | --- |
| sem hinting (o que o macOS faz) | 0,50 | 0,44 | 0,39 | 0,33 | 0,28 |
| instruções TrueType, só vertical (como o DirectWrite) | 0,44 | 0,33 | 0,17 | 0,11 | 0,00 |
| mesma rasterização sem instruções | 0,50 | 0,44 | 0,44 | 0,33 | 0,28 |
| autohinter leve (Linux) | 0,78 | 0,44 | 0,22 | 0,06 | 0,00 |

A tinta continua crescendo com o peso em todos os modos (a variação fica íntegra). O que esperar em cada sistema:

- **Windows**: é onde o hinting atua (DirectWrite usa as instruções no eixo vertical). Linha de base e altura-x mais firmes nos corpos de 10 a 16 px.
- **macOS**: o Core Text ignora instruções. Nada muda.
- **Linux**: o Chrome e o GNOME usam o autohinter leve do FreeType por padrão, que também ignora as instruções. Nada muda.

Provas nativas: `.github/workflows/provas-nativas.yml` abre `tests/nativas/index.html` no Chrome do Windows, do macOS e do Linux (runners do GitHub), com as duas versões lado a lado em 9 a 18 px, pesos 300, 400, 700 e 900, romano e itálico (64 pares de linhas). Capturas em `provas/0.004/nativas/`. Resultado:

- **macOS e Linux**: os 64 pares saem idênticos pixel a pixel. Confirma que ali o hinting não muda nada, nem para melhor nem para pior.
- **Windows**: os 64 pares diferem. Medida de nitidez (fração de linhas de pixels da frase em que a tinta mais escura fica em meio-tom, menor é mais nítido):

| corpo | 9 | 10 | 11 | 12 | 13 | 14 | 16 | 18 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sem hinting | 0,42 | 0,29 | 0,19 | 0,20 | 0,19 | 0,17 | 0,08 | 0,08 |
| com ttfautohint | 0,35 | 0,18 | 0,15 | 0,09 | 0,09 | 0,13 | 0,05 | 0,08 |

A partir de 18 px não há diferença. Nos corpos de interface (12 a 14 px) as bordas horizontais ficam de duas a três vezes mais firmes. Em 9 e 10 px o desenho de algumas letras fica um pouco menos regular, o normal do autohint em corpos muito pequenos. Por isso a candidata sai com hinting; a versão sem hinting fica ao lado para a apreciação.

## 5. Fontbakery

0 FAIL, 0 ERROR, 12 avisos (eram 13). O aviso das larguras dos sinais matemáticos acabou. Os restantes:

- pontos de partida diferentes entre mestres no ø e no ∅: falso positivo, a estrutura é a mesma e a interpolação foi conferida em 200;
- ausência de `avar`: a progressão já é linear;
- segmentos sobrepostos em B, D, Ď, Æ, ¶, M, v, Ⓓ: haste e bojo dividem o mesmo segmento; não há falha de rasterização nas provas;
- `article`, `unreachable_subsetting` (dependem do METADATA.pb) e `vendor_id`: publicação, reservado ao Marcel.

## 6. Aplicações

Refeitas com a logomarca original aprovada (vetor mestre R, Ajuste Final, conferido pelo arquivo no Arede Drive) e o símbolo, sem os sufixos .me e .dev, e com a comunicação aprovada no Arede Docs (Marca e sistema visual): «Mais possibilidades para as pessoas.», «Tecnologia para pessoas e organizações», «Nada está escrito em pedra.» e os parágrafos das seções 2 e 7. Formulário, documento, planilha, indicadores e cardápio são instrumentos de trabalho com dados ilustrativos.

`provas/0.004/aplicacoes/`: a candidata sozinha em retina, contra a 0.003 no mesmo corpo, e contra Source Sans 3, Manrope e Source Serif 4 no mesmo corpo e com altura-x igualada.

## 7. Verificações

12 testes de modelagem passam; Fontbakery como acima; nenhum par A–Z a–z com folga menor que 10 em 400, 700 e 900, romano e itálico; a referência 0.003 sai idêntica do build padrão e a 0.002 continua reproduzível bit a bit.

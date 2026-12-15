# Arede Sans 0.002: refinamento óptico

Relatório técnico. Privado, nome de trabalho. A direção artística da R13 foi preservada: **nenhum contorno foi alterado**. A 0.002 muda espaçamento, kerning e métricas. Licença, publicação, nome definitivo e adoção continuam reservados ao Marcel.

Unidades: 1000/em, medidas sobre as fontes compiladas com FreeType sem hinting (1 px = 1 unidade). Referências: Source Serif 4 (opsz 14), Source Sans 3 e Manrope, que ficam fora do Git, em `build/refs`.

## 1. O que mudou e o que não mudou

| | 0.001 | 0.002 |
| --- | --- | --- |
| Contornos dos glifos | R13 | iguais |
| Margem lateral | quase constante por forma (n 26, o 21, A 16, H 29) | óptica: depende do branco de cada letra (n 43, o 26, H 60) |
| Folga n–n (haste 57, peso 400) | 52 (0,91 da haste) | 86 (1,51 da haste) |
| Folga H–H | 58 (1,02) | 120 (2,11) |
| Espaço entre palavras | 180 | 200 |
| Itálico (n–n / H–H) | 99 / 165 (muito mais solto que o romano) | 90 / 115 (romano 86 / 120) |
| Kerning letra+j no itálico | herdado do romano (folga ~20 após a mudança de margens) | calculado no itálico |
| Versão | 0.001 | 0.002 |

## 2. Diagnóstico da 0.001

A 0.001 tinha margens quase iguais para todas as letras. Fontes profissionais fazem o contrário: a margem absorve de 60% a 130% do branco que a letra já traz (calibração em `scripts/fit_espacamento.py`, sb = S − k·W, k entre 0,65 e 0,84). A 0.001 absorvia 5% a 12%. Efeito: pares de hastes (nn, mm, hh) ficavam apertados, redondas (oo) e diagonais (AV) soltas, e o ritmo da palavra irregular. No itálico, as margens eram medidas na caixa do glifo inclinado, que inclui o excesso da inclinação, e o itálico ficava duas vezes mais solto que o romano.

## 3. Espaçamento óptico

Margem de cada lado = S(peso) − K · W, onde W é o branco médio do lado na zona da letra (altura de x para minúsculas, capitais e algarismos para o resto), com cada linha limitada a D = 100 e linhas sem tinta contando D. S = 60 no peso 400, K = 0,75, piso de 13% de S. S diminui com o peso (fator 1 − 0,12·(w − 500)/400 acima de 500). No itálico a medida é feita no desenho desinclinado (x − tan·y), por isso o ritmo é o do romano, com fator 0,96.

Escolha de S por prova (`provas/0.002/`, `scripts/provas_0002.py`): 48 ficou apertado, perto da 0.001; 54 e 60 deram ritmo parelho; 66 abre demais e muda o caráter compacto da R13. Espaço entre palavras 200 separa melhor "o olho", "a ignorar" em 12 e 13 px que 180.

Medidas no peso 400 (unidades; entre parênteses, múltiplos da haste):

| | haste | n–n | n–o | o–o | H–H | espaço | avanço médio / altura de x |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Arede 0.001 | 57 | 52 (0,91) | 47 (0,82) | 43 (0,75) | 58 (1,02) | 180 | 1,01 |
| **Arede 0.002** | 57 | **86 (1,51)** | **69 (1,21)** | **53 (0,93)** | **120 (2,11)** | 200 | 1,04 |
| Source Sans 3 | 82 | 157 (1,91) | 120 (1,46) | 90 (1,10) | 178 (2,17) | 200 | 0,98 |
| Manrope | 73,5 | 129,5 (1,76) | 100 (1,36) | 79,5 (1,08) | 139,5 (1,90) | 200 | 0,97 |
| Source Serif 4 | 91 | 66 (0,73) | 75 (0,82) | 93 (1,02) | 76 (0,84) | 237 | 1,12 |

No peso 700: n–n 76 (0,82 da haste de 93), H–H 112, o–o 47. Proporção equivalente à de Source Sans 3 (0,84) e Manrope (1,07).

A Arede fica um pouco mais justa que as sans de referência em relação à haste, o que é coerente com letras largas e contraformas grandes. S é um único parâmetro (`ARDE_S`) se o Marcel quiser mais ar.

## 4. Kerning e itálico

- Valores dos 40 pares da R13 mantidos. Kerning puramente óptico foi testado (`ARDE_PAIR=0`) e fechou o j contra o o no itálico; não adotado.
- O itálico herda a tabela do romano, com folga mínima reverificada na geometria do itálico. **Exceção corrigida** (`provas/0.002/06-j-italico.png`): letra+j. O gancho do j itálico recua cerca de 130 unidades, o do romano cerca de 270. Herdar o kerning do romano deixava o itálico com folga de 22 unidades em oj, 21 em aj, 11 em ej e rj (antes 77 a 105). Agora o kerning de letra+j é calculado no itálico: folgas de 45 a 99 (pesos 400 e 700).
- Varredura de todos os 2.704 pares A–Z a–z em romano e itálico, pesos 400 e 700, com o kerning aplicado: **nenhum par com folga menor que 10 unidades** (`python scripts/varrer_pares.py`).
- Equilíbrio romano/itálico na linha do meio (400): n–n 86 / 90, o–o 56 / 61, n–o 71 / 76, H–H 120 / 115.

## 5. Contraformas, aberturas e intervalos (n, m, h)

Os desenhos não mudaram, então as contraformas são as da R13: n 409, m 316 (por vão), h 364, o 371, contra n 225 em Source Sans 3 e 316 em Manrope. A razão contraforma/altura de x é 0,82, a mais aberta das quatro. Isso é identidade da R13 e ajuda em corpo pequeno; o que faltava era o espaço de fora, que o refinamento corrige (razão contraforma/folga externa de n–n: de 7,9 para 4,8; Manrope 2,4, Source Serif 4 3,5). Aberturas de a, e, s, g permanecem abertas em 900 (`provas/0.002/05-pesos-700-900.png`, 54 px e 14 px). Nenhuma alteração de desenho proposta.

## 6. Pesos 700 a 900

A escala de hastes medida é 57, 69, 81, 93, 104, 113 para 400 a 900, com passo cada vez menor perto do Black (a tabela de referência do build prevê 95, 108, 121 em 700, 800, 900). A geometria se mantém precisa, sem cantos arredondados além dos terminais redondos da R13, e as contraformas não fecham. Não há como re-traçar contornos de SVG da R13 para pesos arbitrários; qualquer mudança de calibração dos pesos é decisão artística (ver seção 10). O espaçamento dos pesos pesados segue o fator de peso acima.

## 7. Caracteres parecidos, numerais, sinais, acentos e recursos OpenType

- I l 1 |, O 0, g q 9: distintos em 14 e 24 px sem alteração. O I tem serifas, o l é haste lisa, o 0 é mais estreito que o O, o 9 não confunde com g ou q (`provas/0.002/03-caracteres-parecidos.png`).
- Numerais: proporcionais irregulares por natureza (o 1 mede 388 e os demais 554 a 598). `tnum` iguala todos ao maior (598 romano, 546 itálico, no peso 400), acompanhando as novas margens automaticamente. Tabelas alinham na prova.
- Sinais financeiros: R$, %, €, US$ com o espaçamento por classe da 0.001 escalado pela fração de crescimento da classe (pontuação e moeda 100%, outros 80%, travessões 50%, matemáticos 0%).
- Acentos e marcas: âncoras e `mkmk` inalterados; testes de marcas passam.
- Coerência romano/itálico: ambos têm `kern`, `mark`, `mkmk`, `ccmp`, `locl`, `case`, `tnum`. O itálico não tem `liga`, `dlig`, `ss01`, `zero`, porque a R13 não desenhou ligaduras nem alternados em itálico (README: 72 alternados só romano). Criá-los é desenho novo.

## 8. Rasterização em corpo pequeno

Instâncias estáticas (400 e 700) renderizadas em três regimes: sem hinting (macOS/Chrome), autohinter leve do FreeType (Linux/Android) e bytecode TrueType com interpretador v40 (ttfautohint, estilo Windows). `python scripts/raster_estudo.py`; pranchas ampliadas em `provas/0.002/04-rasterizacao-*.png` (linhas: sem hinting, autohint leve, v40; cada bloco de cima para baixo 12, 14, 16, 18, 24 px).

| px | haste 400 (px) | pico de cobertura | haste 700 (px) |
| --- | --- | --- | --- |
| 12 | 0,69 | 0,38 | 1,11 |
| 14 | 0,80 | 0,60 | 1,30 |
| 16 | 0,93 | 0,83 | 1,49 |
| 18 | 1,02 | 0,97 | 1,67 |
| 24 | 1,36 | 0,74 | 2,24 |

Achados:

1. Os três regimes dão a mesma haste e a mesma cobertura nas hastes verticais (hinting só age na vertical). O ttfautohint não melhora o que é o problema real, a haste do Regular abaixo de 1 px até 16 px.
2. Altura de x = 500 cai em pixel inteiro em 12, 14, 16, 18 e 24 px: medida sem hinting 6,10; 7,04; 8,01; 9,01; 12,02 px, com a borda de cima alinhada à grade. Boa escolha da R13: as minúsculas ficam nítidas sem hinting. A altura de caixa-alta 700 não cai em pixel inteiro (8,4; 9,8; 11,2; 12,6; 16,8): sem hinting o topo das capitais sai borrado em 12, 16 e 18 px (cobertura da linha de cima 0,35; 0,11; 0,49 do interior da haste, contra 0,90 a 0,94 com autohint leve ou v40). Mudar a altura de caixa-alta seria alterar o desenho, então não foi feito.
3. Fontes mantidas sem instruções TrueType. `gasp` já é 0xFFFF (grayscale e suavização simétrica em todos os tamanhos), prática do Google Fonts para variáveis.

Conclusão: a limitação em corpo pequeno é o peso, não o alinhamento. Hinting não resolve; um eixo óptico resolve.

## 9. Avaliação do eixo de tamanho óptico (opsz)

**Evidência de que é a ferramenta certa.** Em corpo nominal igual, a Arede lê mais leve e menor que as referências (`provas/0.002/02-referencias-dpr*.png`). Regular: haste 57, contra 73,5 em Manrope e 82 em Source Sans 3 (−22% a −30%). Em 14 px é 0,8 px de haste. Source Serif 4, que tem opsz, mostra o que fontes profissionais fazem entre o menor e o maior tamanho (peso 400):

| opsz | altura de x | haste | n–n | avanço de n | espaço |
| --- | --- | --- | --- | --- | --- |
| 8 | 508 | 96 | 68 | 680 | 240 |
| 14 | 492 | 91 | 66 | 643 | 237 |
| 36 | 466 | 77 | 61 | 587 | 221 |
| 60 | 452 | 67 | 58 | 558 | 204 |

De 60 para 8: haste +43%, avanço +22%, espaço +18%.

**Viabilidade técnica no pipeline atual: viável, sem redesenho.**

- Todos os mestres são compatíveis. Um conjunto de mestres de texto sai de interpolar os existentes em um peso deslocado (w' = w + Δ, com w' limitado a 900 no extremo pesado) e de espaçamento e kerning de texto (S maior, espaço 210 a 220). O conjunto de display mantém a 0.002 como está.
- Estrutura: designspace de 2 eixos com 10 mestres por estilo (20 UFOs), STAT de 2 eixos, instâncias nomeadas, kerning variável em 2D. Custo de construção e de arquivo da ordem de 1,6 a 2 vezes o atual (build rápido passaria de 20 s para cerca de 40 s).
- Limites: o x-height e as contraformas continuam os da R13 (não há como re-traçar contornos de SVG), então o texto fica mais pesado e um pouco mais fechado, mas não mais "alto". Em 900 o efeito some (não há mestre mais pesado), igual ao que Source Serif 4 faz.
- Suporte: `font-optical-sizing: auto` liga o eixo ao tamanho em CSS no Chrome, Firefox e Safari. Aplicativos sem suporte ao eixo mostram o valor padrão, e escolher o padrão (texto ou display) é decisão de produto.

**Recomendação**: construir o eixo como protótipo experimental, separado da linha principal, para apreciação com provas lado a lado. Só entra na linha principal com aprovação, porque muda a leitura do Regular no padrão e é decisão artística estrutural. Não implementado na 0.002.

## 10. Itens para o Marcel decidir (nada disso foi imposto)

1. **Eixo opsz**: construir protótipo (recomendado), manter só `wght` e aceitar a leveza em corpo pequeno, ou reforçar a escala de pesos (mudança artística).
2. **Padrão do opsz**, se houver protótipo: texto ou display.
3. **S = 60** (escolhido por prova) ou mais aberto (66).
4. **Ligaduras e alternados em itálico**: dependem de desenho novo.
5. **Altura de caixa-alta 700**: não cai em pixel inteiro em 12, 16 e 18 px. Mudar é decisão de desenho.
6. Reservados desde o início: licença, publicação, nome definitivo, URL de copyright e vendor ID, versão 1.000 ou maior, adoção institucional.

## 11. Reproduzir

```
./scripts/build.sh          # fontes (0.002)
./scripts/qa.sh             # 12 testes de modelagem e Fontbakery (0 FAIL)
python scripts/varrer_pares.py          # folga mínima em todos os pares A–Z a–z
python scripts/medir.py --w 400 700 --fontes "Arede 0.001" "Arede 0.002" "Source Sans 3" "Manrope"
python scripts/raster_estudo.py         # rasterização: sem hinting, autohint leve, v40
python scripts/provas_0002.py           # provas em provas/0.002/
```

A 0.001 é extraída do commit `6f67161` quando falta em `build/baseline`. As fontes de referência não entram no Git.

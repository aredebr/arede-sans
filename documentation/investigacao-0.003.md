# Arede Sans: investigação óptica e candidata 0.003

Privado. A 0.002 foi a referência desta investigação (tag `v0.002`). Em 2026-12-16 o Marcel aprovou a candidata (altura-x 540, crescimento parcial da largura, Regular 64, overshoot, h e m) e a adotou como referência de desenvolvimento: ela passou a `fonts/variable/`; a 0.002 está em `fonts/historico/0.002/`. R13, 0.001 e `heritage/` não foram tocados. Nada aqui é decisão institucional registrada (nome, licença, publicação e adoção institucional seguem reservados).

## 1. Como a investigação foi feita

Os quatro experimentos foram feitos separadamente, cada um como família completa compilada (romano e itálico, 100 a 900, todos os glifos), e só depois combinados.

- Operadores paramétricos no próprio build: `scripts/arede_sans/optica.py` (altura-x, densidade, compensação do traço), `overshoot.py`, `superelipse.py`, `encontros.py`. Ficam inativos sem `ARDE_EXP`: com o build padrão a 0.002 sai idêntica bit a bit (glyf, gvar, hmtx, GPOS, GSUB, GDEF, OS/2, name, fvar, STAT, cmap, hhea, post conferidos).
- `scripts/exp.sh <nome>` compila uma variante em `build/exp/<nome>/` sem tocar em `sources/` nem em `fonts/`. `scripts/candidata.sh` compila a candidata e a guarda em `fonts/candidata/0.003/`.
- O traço é compensado por deslocamento de contorno ao longo da normal. Depois de qualquer deformação, a espessura nova num ponto é T·|Jᵀn| (J é a jacobiana da deformação, n a normal). O contorno recua a diferença, e a haste e a curva voltam à espessura do mestre.
- Provas compiladas no Chrome (`scripts/provas_0003.py`), medidas com `scripts/medir_0003.py`, rasterização com `scripts/raster_estudo.py`, colisões com `scripts/varrer_pares.py`.

## 2. Altura-x (experimento 1)

Ascendentes ficam em 700, como pedido. Na R13 a ascendente tem a mesma altura da capitular.

**Mecânica.** Quem cresce é a linha média do traço, com pivô em T/2 e escala (xh − T)/(500 − T). Assim, devolvida a espessura, a base fica em 0 e o topo em xh em todos os pesos.

- **Ascendente e descendente com trecho reto** (b, d, h, k, l, p, q): encurta só a haste. **Sem trecho reto** (f, g, j, y, ß, ð): o gancho é reduzido a partir da altura-x ou da linha de base. O método é o mesmo nos cinco mestres de cada glifo.
- **Ascendente curta** (t): sobe metade do ganho da altura-x, para manter a proporção acima da barra.
- **Pingos** de i e j sobem 3/4 do ganho. **Acentos** acompanham o encaixe e mantêm a folga até a letra.
- **Pontuação da zona da altura-x** (hífen, travessões, ponto médio, marcador, aspas angulares, dois-pontos, ponto e vírgula): sobe com o próprio centro.
- **Margens das minúsculas e entrepalavra** crescem com a escala horizontal e um pouco com a vertical.

**Três relações de largura em 540** (prova `A1-altura-x-540-larguras`):

| variante | altura-x | o alt/larg | parágrafo vs 0.002 | leitura |
|---|---|---|---|---|
| largura integral | 539 | 1,04 | +7,0% | o círculo da R13 intacto; texto bem mais largo |
| metade da largura | 540 | 1,07 | +3,7% | ainda lido como círculo; melhor equilíbrio |
| largura preservada | 541 | 1,11 | +0,4% | econômica; redondas ovaladas, perto de Manrope (1,11) e Source Sans 3 (1,13) |

Escolha: **metade da largura**. Mantém a leitura geométrica (o oval de 7% não se percebe como oval em texto), ganha legibilidade e custa metade do espaço da versão integral. A largura preservada é uma alternativa honesta para quem prioriza economia: ela é que mais se afasta do círculo.

**Alturas 520, 540 e 560** (prova `A1-altura-x-520-540-560`): 520 melhora pouco; 560 deixa a capitular pequena (x/cap 0,80, contra 0,74 a 0,75 das referências). Escolha: **540** (x/cap 0,77).

**Consequência funcional.** Com 500, a altura-x caía em pixel inteiro em 12, 14, 16, 18 e 24 px (sobra de 0,01 a 0,10 px). Com 540 isso se perde: sem hinting a altura-x fica de 0,2 a 0,5 px fora da grade em 12 a 18 px, e a borda de cima das minúsculas fica meio pixel borrada (tabela da seção 7). Com autohint (ttfautohint, leve ou v40) ela volta à grade. No macOS e em telas retina isso quase não aparece. No Windows, aparece. Ver decisões, seção 9.

## 3. Geometria óptica (experimento 2)

Prova `A2-geometria-optica`.

- **Overshoot: adotado.** A R13 alinha tudo na matemática: O e H medem exatamente 0..700, o e x 0..500, e o bojo que só toca a linha parece menor. Os extremos de bojo (raio grande, não as pontas das hastes) passam da linha em 6 unidades nas minúsculas e 8 nas capitulares e algarismos. Medido igual em todos os pesos e no itálico (n 546, o −4/545, u −6, O −8/708).
- **Superelipse 2% e 4%: rejeitada.** Nos bojos simples (o, c, n, b) o resultado é limpo e mais cheio. Nos encontros de dois bojos (s, S, 8, g) a deformação cria degraus que só um redesenho resolve. Aplicada só onde é limpa, deixaria o o mais quadrado que o s. Nos tamanhos de texto a diferença fica abaixo de 0,2 px. E o círculo da R13 é identidade: o ganho não paga o risco.
- **Contraste 6% e 10%** (horizontais mais finas, menos nas pontas das hastes): **não adotado agora.** Em 400 é invisível. Entre 700 e 900 refina e, a,s,e. Mas a construção da R13 (filetes nos cantos internos, cantos arredondados, contornos sobrepostos) produz rebarbas no E, no t e no f. Vale como passe de desenho dos pesos pesados, não como parâmetro.

## 4. Densidade (experimento 3)

Prova `A3-densidade`.

- **Duas Regulares testadas**: haste 57 → 61 e 57 → 64. Os pesos 100 e 900 ficam iguais; 300 e 700 seguem uma curva suave (incrementos por 100 de peso entre 11,7 e 13,0).
- **Densidade cresce para dentro nas linhas de alinhamento**: a borda externa fica na linha, como nos mestres da R13. Nas pontas das hastes nada muda.
- **Escolha: 64** (+12%). Dá corpo em 12 a 16 px e, em 64 px, ainda tem a leveza da família.
- **Comparação com as referências.** A candidata segue mais clara que elas: cinza da mancha em 16 px de 0,104, contra 0,117 (Source Sans 3), 0,123 (Manrope) e 0,116 (Source Serif 4). A Bold (700) também é bem mais leve que as Bold das referências (haste/x 0,178 contra 0,226 a 0,333). Recalibrar a escala de pesos é decisão artística (seção 9).

## 5. Encontros e contraformas (experimento 4)

Prova `A4-encontros-contraformas`.

- **h com o arco do n: adotado.** Na R13 o h era mais estreito que o n (contraforma 364 contra 409), o que quebrava o ritmo de "nh", "hum". Agora o arco do h tem a largura do arco do n, com o traço compensado. Vale no romano e no itálico, e também no ħ. Os acentos acompanham.
- **m 6% mais largo: adotado.** As contraformas do m (316) eram 77% das do n. Agora chegam a cerca de 83%, sem perder o desenho de dois arcos estreitos, que é característico.
- **Alívio genérico dos encontros: rejeitado.** A R13 já tem os entalhes de junção desenhados (virilha do m, ramificação do h, b/d/p/q). O alívio medido pela normal quase não muda essas letras e deforma terminais (r, ə, e, s).
- **a (ə), e, s mantidos.** O ə é identidade. A abertura do e e do s nos pesos 800 e 900 fica para o passe de desenho dos pesos pesados.

## 6. Eixo de tamanho óptico (opsz)

**Não é necessário agora.** O objetivo do eixo seria dar presença ao texto pequeno sem pesar nos títulos. A solução mais simples alcançou isso: altura-x 540 com Regular 64. A Regular 64 em 64 px continua leve. Os títulos usam 700 a 900, que não mudaram de peso.

O eixo volta à mesa só se a apreciação pedir títulos mais leves e apertados que a Regular atual, ou versões de texto da Bold e da Black. O desenho do protótipo está no relatório 0.002, seção 9.

## 7. Candidata 0.003

Parâmetros (experimento `c0003` em `optica.py`): altura-x 540, metade da largura, Regular 64, overshoot 6/8, h com o arco do n, m +6%. Versão 0.003 na fonte.

| peso 400 | altura-x | x/cap | haste | haste 16 px | parágrafo (em) | vs 0.002 | cinza 16 px |
|---|---|---|---|---|---|---|---|
| 0.002 | 499 | 0,713 | 57 | 0,91 | 75,2 | 0 | 0,093 |
| **candidata 0.003** | **541** | **0,773** | **63** | **1,01** | **79,4** | **+5,7%** | **0,104** |
| Source Sans 3 | 486 | 0,741 | 82 | 1,32 | 71,7 | −4,6% | 0,117 |
| Manrope | 540 | 0,750 | 74 | 1,18 | 78,8 | +4,8% | 0,123 |
| Source Serif 4 | 486 | 0,725 | 89 | 1,43 | 80,1 | +6,6% | 0,116 |

Rasterização (peso 400, FreeType; altura-x medida numa haste, em px; "fora da grade" é a distância ao pixel inteiro mais próximo):

| corpo | 0.002 altura-x | fora da grade | 0.003 altura-x | fora da grade | 0.003 com autohint | haste 0.002 → 0.003 |
|---|---|---|---|---|---|---|
| 12 | 6,10 | 0,10 | 6,51 | 0,49 | 6,89 (nítida 0,94) | 0,69 → 0,77 |
| 14 | 7,04 | 0,04 | 7,61 | 0,39 | 7,86 (0,93) | 0,80 → 0,89 |
| 16 | 8,01 | 0,01 | 8,64 | 0,36 | 8,80 (0,90) | 0,93 → 1,04 |
| 18 | 9,01 | 0,01 | 9,78 | 0,22 | 9,85 (0,92) | 1,02 → 1,16 |
| 24 | 12,02 | 0,02 | 13,03 | 0,03 | 12,78 (0,89) | 1,36 → 1,52 |

Verificações da candidata:

- **Testes de modelagem:** 12 de 12 passam.
- **Fontbakery** (perfil Google Fonts, com as mesmas exclusões reservadas ao Marcel): 0 FAIL, 0 ERROR, 13 WARN, 235 PASS.
- **Varredura dos 2.704 pares A–Z a–z** (romano e itálico, 400, 700 e 900): nenhum par com folga menor que 10.
- **Alinhamentos medidos** em 100, 400, 700 e 900, romano e itálico: consistentes entre pesos (base, altura-x, ascendentes, descendentes e overshoot).
- **CI:** compila e verifica a candidata ao lado da referência.

## 8. Provas

`provas/0.003/experimentos/` (cada experimento contra a 0.002, tela comum e retina):

- `A1-altura-x-540-larguras-dpr{1,2}.png`
- `A1-altura-x-520-540-560-dpr{1,2}.png`
- `A2-geometria-optica-dpr1.png`
- `A3-densidade-dpr{1,2}.png`
- `A4-encontros-contraformas-dpr1.png`

`provas/0.003/aplicacoes/`:

- **Candidata sozinha, em retina** (`B-<aplicação>-dpr2.png`): livro, manifesto, cartaz, site institucional, menus e cardápio, formulário, documento, planilha, indicadores financeiros, interface densa e composições institucionais com a logomarca.
- **0.002 contra 0.003 no mesmo corpo** (`B-<aplicação>-0002-vs-0003-dpr1.png`).
- **Contra Source Sans 3, Manrope e Source Serif 4** (`B-referencias-<aplicação>-{corpo,xigual}-dpr1.png`): no mesmo corpo nominal e com a altura-x igualada, entrelinha na mesma proporção. Aplicações: livro, documento, interface, planilha, site. O Manrope não tem itálico: nas provas o itálico dele é inclinado pelo navegador.

Fontes de referência e marca ficam fora do Git (`build/refs`). A marca vem do patrimônio da pesquisa de marca (`arede-institucional.svg`, `arede-symbol.svg`).

## 9. Para apreciação do Marcel

1. **Adotar a 0.003 como nova referência.** Hoje ela fica em `fonts/candidata/0.003`. Adotar quer dizer passá-la para `fonts/variable` e `sources/`. Mudam altura-x, proporções, densidade da Regular, h e m: são mudanças significativas e por isso dependem dele.
2. **Relação de largura.** A candidata usa metade da largura. As alternativas são a largura integral (círculos perfeitos, +7% de texto) e a largura preservada (+0,4%, redondas ovais).
3. **Hinting.** A altura-x 540 sai da grade de pixels sem hinting. As opções são autohint (ttfautohint) nas fontes, que deixa a borda nítida no Windows, ou manter sem instruções, como no Google Fonts sem hinting. Recomendação: autohint para uso em Windows.
4. **Escala de pesos.** A Bold e a Black são bem mais leves que as referências. Recalibrar mexe na personalidade aprovada.
5. **Passe de desenho dos pesos pesados.** Contraste mínimo, abertura do e e do s em 800 e 900, e problemas que já vinham da R13:
   - braço do meio do E sobrando à esquerda da haste em 900;
   - fio branco na junção do t em 900;
   - arco do ħ em 900;
   - agudo do ḿ deslocado;
   - ŀ ausente.

Seguem reservados: licença, publicação, nome definitivo, URL de copyright, vendor ID, versão 1.000 ou maior, adoção institucional.

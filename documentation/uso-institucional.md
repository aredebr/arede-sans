# Arede Sans: guia de uso institucional privado

A Arede Sans 1.000 é a versão publicada da família: o desenho da 0.004 foi aprovado artisticamente e o nome é definitivo (decisões do Marcel em 2026-12-16). Este guia serve a Marca, Comunicação, Experience e Sistema de Design. A licença é a SIL Open Font License 1.1, sem Reserved Font Name (`OFL.txt`), e a publicação pública foi autorizada em 2026-12-16. Detalhes em `documentation/licenciamento.md`.

## Qual arquivo usar

| Onde | Arquivo | Pasta |
| --- | --- | --- |
| Figma, navegadores e aplicativos de design com suporte a eixos de fonte variável | `AredeSans[wght].ttf` e `AredeSans-Italic[wght].ttf` (sem hinting) | `fonts/variable/` |
| Word, PowerPoint, Excel, Keynote, Pages, InDesign, Illustrator, impressão e qualquer aplicativo sem suporte a eixos | 18 estáticas, ex.: `AredeSans-Regular.ttf`, `AredeSans-BoldItalic.ttf` | `fonts/ttf/` |
| Sites e produtos web | `AredeSans[wght].woff2`, `AredeSans-Italic[wght].woff2` e `arede-sans.css` | `fonts/webfonts/` |
| Variáveis com hinting (ttfautohint), para comparação técnica | as mesmas variáveis | `fonts/com-hinting/` |

Todas têm o mesmo desenho. As estáticas saem da variável (mesmos contornos, mesmas métricas, mesmos recursos OpenType) e foram conferidas contra ela. Instalar as estáticas e a variável ao mesmo tempo no mesmo computador causa duplicidade de nomes: instale uma ou outra.

## Instalação

macOS: abrir os `.ttf` e clicar em Instalar fonte. Windows: selecionar os `.ttf`, botão direito, Instalar. Depois de instalar, reiniciar o aplicativo.

## Pesos e nomes

Nove pesos, romano e itálico: Thin 100, ExtraLight 200, Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700, ExtraBold 800, Black 900.

Nas estáticas, o Word e o PowerPoint mostram `Arede Sans` com Regular, Italic, Bold e Bold Italic, e cada outro peso como família própria (`Arede Sans Light`, `Arede Sans SemiBold`, `Arede Sans Black` e assim por diante). É o comportamento normal dessas aplicações e não é falha da fonte.

## Web

```css
@import "arede-sans.css";
body { font-family: "Arede Sans", system-ui, sans-serif; font-weight: 400; }
h1   { font-weight: 800; }
.tabela { font-variant-numeric: tabular-nums; }
```

O `arede-sans.css` declara as duas variáveis com `font-weight: 100 900`. O WOFF2 tem cerca de 135 KB por estilo. Servir a fonte em site ou produto é entregá-la a quem visita; com a OFL isso é permitido.

## Recursos OpenType

`kern`, `mark`, `mkmk`, `ccmp`, `locl` (romeno e moldavo), `liga` (fi fl ff ffi ffl), `dlig`, `ss01`, `zero` (zero cortado), `tnum` (numerais tabulares), `case` (formas para caixa alta). Os numerais são proporcionais por padrão. Cobertura: latim estendido, 533 caracteres (Google Fonts Kernel, Core, Plus e Vietnamese). Não há grego nem cirílico.

## Pontos de atenção reais

- O espaçamento vem da R13, justo, de display. Em texto corrido pequeno, usar tamanho de 12 px ou mais e entrelinha generosa.
- Hinting: afeta só o Windows (macOS e Linux saem idênticos, sem e com). No Windows melhora a nitidez de 12 a 14 px; a partir de 18 px não há diferença. Todos os arquivos já saem com hinting.
- Três detalhes de desenho nos pesos mais fortes, registrados e deixados como estão: o `ð` denso no Black, as contraformas pequenas de `⁴` e `¼` a partir do ExtraBold e os triângulos vazados pequenos no Black. Evitar esses sinais nesses pesos em peças de destaque.
- Não existe eixo `opsz`. Uma versão de texto mais aberta ficou fora desta etapa.
- Use a logomarca somente a original aprovada. A fonte não contém a logomarca.

## Reconstrução reproduzível

```
uv venv --python 3.12 .venv && uv pip install -r requirements.txt && source .venv/bin/activate
./scripts/build.sh      # variáveis com e sem hinting, instâncias estáticas, WOFF2 e CSS, a partir da R13
./scripts/qa.sh         # 12 testes de modelagem e Fontbakery
```

A integração contínua reconstrói tudo e exige que o resultado seja igual aos arquivos versionados. As versões anteriores seguem reproduzíveis: `ARDE_EXP=c0003` (0.003) e `ARDE_EXP=v0002` (0.002), com os arquivos em `fonts/historico/`. Nunca rodar `heritage/r13/refinar.py` sobre as masters profissionais.

## Regras em vigor

Sem publicação externa e sem adoção em produto fora do que a a.rede decidir. A Arede Display não muda. Mudanças de desenho não entram mais; só correção de funcionamento, legibilidade, integridade ou compatibilidade, que voltam ao Marcel se tocarem a personalidade.

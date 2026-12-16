# Arede Sans

Família tipográfica autoral da a.rede, derivada da assinatura. **Arede Sans é o nome definitivo da família** (aprovado pelo Marcel em 2026-12-16).

Repositório privado. A concepção R13 é a referência artística oficial e a versão **0.004 foi aprovada artisticamente em 2026-12-16**, com o que a investigação artística da família está encerrada. A família entra em uso institucional privado nas aplicações da a.rede. Licença decidida em 2026-12-16: **SIL Open Font License 1.1, sem Reserved Font Name** (`OFL.txt`), titulares Marcel Arêde e Márcio Arêde (`AUTHORS.txt`). A publicação externa, inclusive no Google Fonts, continua reservada ao Marcel e **não está decidida**. Guia de uso: `documentation/uso-institucional.md`.

## Estado

| Marco | Situação |
| --- | --- |
| Concepção R13 | aprovada como referência artística |
| Fontes editáveis (UFO + designspace) | geradas por script a partir da R13 |
| Fontes compiladas (VF romano e itálico, eixo `wght` 100 a 900) | 0.004 em `fonts/variable` (com hinting), aprovada artisticamente em 2026-12-16; relatório `documentation/investigacao-0.004.md` |
| Distribuição interna | 18 instâncias estáticas em `fonts/estaticas`, WOFF2 e CSS em `fonts/web`, variáveis sem hinting em `fonts/sem-hinting` |
| Versões anteriores | 0.003 em `fonts/historico/0.003` e 0.002 em `fonts/historico/0.002`, reproduzíveis com `ARDE_EXP=c0003` e `ARDE_EXP=v0002`; tags `v0.002`, `v0.003` |
| Uso | institucional privado, nas aplicações da a.rede |
| Licença | SIL OFL 1.1, sem Reserved Font Name (decidida em 2026-12-16); `OFL.txt` e `AUTHORS.txt` na raiz |
| Publicação externa, Google Fonts, adoção institucional formal | não decididas (reservadas ao Marcel) |

## Estrutura

```
heritage/           patrimônio preservado, somente leitura
  r13/              pacote R13 (vetores SVG, medições, espaçamento, refinar.py)
  MANIFEST-R13.sha256, BASE-R12.sha256
scripts/
  arede_sans/       geom, svgglyph, stroker, reference, inventory, kerning
  build_sources.py  R13 -> UFOs + designspaces (5 mestres por estilo)
  build.sh          UFOs -> VFs (gftools builder) -> meta
  qa.sh             testes de modelagem + Fontbakery
  build_specimen.py gera documentation/especime/index.html (HTML único, fontes embutidas)
  postprocess.py    tabela meta
  proof.py          provas visuais (HarfBuzz + FreeType)
  audit_svg.py, audit_compat.py, check_family.py
sources/            fontes editáveis (UFO, designspace, config.yaml do gftools)
fonts/variable/     AredeSans[wght].ttf, AredeSans-Italic[wght].ttf (referência, 0.004, com hinting)
fonts/sem-hinting/  as mesmas variáveis sem hinting
fonts/estaticas/    18 instâncias TTF (9 pesos, romano e itálico), com hinting
fonts/web/          WOFF2 das variáveis e arede-sans.css
fonts/historico/    versões anteriores compiladas (0.002, 0.003)
documentation/      guia de uso, licenciamento, relatórios e espécime tipográfico navegável (especime/template.html + index.html gerado)
tests/              testes de modelagem (HarfBuzz)
build/              saídas locais (fora do Git)
```

## Como a família é construída

- A R13 e as versões anteriores ficam intactas em `heritage/`.
- Os contornos nascem dos esqueletos de traço da R13 por um conversor analítico próprio. Os pesos têm estrutura idêntica, o que dá compatibilidade de interpolação por construção.
- Cinco mestres por estilo: 100, 300, 400 (padrão), 700 e 900. A interpolação linear entre eles reproduz a R13 dentro de cerca de 1 unidade (UPM 1000), por isso não há tabela `avar`.
- O itálico não é cisalhamento do romano. Tem glifos mais estreitos e posicionamento próprio. Ângulo -9,65°.
- Cobertura: Google Fonts Kernel + Core + Plus + Vietnamese (glyphsets 1.1.3), 528 posições, mais 72 alternados (só romano).
- Espaçamento óptico (0.002): a margem de cada lado vale S(peso) menos K vezes o branco do lado, medido na zona do tipo (altura de x ou capitais) e calibrado em Source Sans 3 e Manrope (`scripts/fit_espacamento.py`). No itálico a medida é feita no desenho desinclinado, então o ritmo é o do romano. Espaço entre palavras 200.
- Kerning óptico calibrado nos 40 pares da R13 (1.753 pares de classes, 120 classes). O itálico herda a tabela do romano com folga mínima reverificada na geometria do itálico; letra+j é calculado no próprio itálico.
- Provas e medidas: `scripts/medir.py`, `scripts/provas_0002.py`, `scripts/raster_estudo.py`, `scripts/varrer_pares.py`; relatório em `documentation/refinamento-0.002.md`.
- 0.003 (anterior, `ARDE_EXP=c0003`): altura-x 540 com metade do crescimento na largura, Regular com haste 64, overshoot, h com o arco do n e m 6% mais largo, aplicados no build pelos operadores de `scripts/arede_sans/optica.py` (`REFERENCIA`). `ARDE_EXP=v0002` desliga tudo e reproduz a 0.002 bit a bit. Variantes experimentais: `./scripts/exp.sh <nome>` em `build/exp/`. Provas em `provas/0.003/`, medidas em `scripts/medir_0003.py`, relatório em `documentation/investigacao-0.003.md`.
- 0.004 (referência, `c0004`, build padrão): a 0.003 mais pesos fortes remapeados da R13 (requer `python scripts/gen_stage1.py --todos`), correções de contorno e alinhamento, ŀ Ŀ ⁰ ₀, sinais matemáticos com largura única e hinting (`scripts/autohint.py`). Provas em `provas/0.004/`.
- Marcas: âncoras sintetizadas para todas as letras latinas a partir das medianas medidas na R13, empilhamento (`mkmk`), `ccmp` com i/j sem pingo, círculo pontilhado para marcas soltas.
- Recursos OpenType: `kern`, `mark`, `mkmk`, `ccmp`, `locl` (romeno/moldavo), `liga` (fi fl ff ffi ffl), `dlig`, `ss01`, `zero`, `tnum`, `case`.
- Verticais: ascender 910, descender -290 (hhea 1200); win calculado para a família inteira.

## Ambiente

```
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
source .venv/bin/activate
./scripts/build.sh      # fontes editáveis, VFs com e sem hinting, estáticas, WOFF2 e CSS
./scripts/qa.sh         # testes de modelagem e Fontbakery (perfil Google Fonts)
python scripts/build_specimen.py   # espécime navegável; abrir documentation/especime/index.html
```

Os UFOs são gerados por script. Edição manual neles é sobrescrita no próximo `build_sources.py`.

**Nunca rodar `heritage/r13/refinar.py` sobre as masters profissionais:** ele regenera `vetores/`.

## Verificações

```
python tests/test_shaping.py       # 12 testes de modelagem com HarfBuzz (ARDE_FONTS_DIR troca a pasta das fontes)
python scripts/audit_svg.py        # estrutura dos 9.540 SVGs
python scripts/audit_compat.py     # compatibilidade entre os 9 pesos
python scripts/check_family.py --style redonda --only-compat
python scripts/check_family.py --style italico
```

`check_family.py` converte cada glifo nos 9 pesos e compara o resultado com o desenho de referência (Skia), por rasterização.

## Fontbakery

Resultado atual do perfil Google Fonts (`--skip-network`): 0 ERROR e 0 FAIL, fora de duas checagens que dependem de decisão do Marcel e por isso `qa.sh` as exclui. Há ainda um aviso da mesma natureza.

- `googlefonts/font_copyright` (FAIL): exige URL pública do repositório. O repositório é privado.
- `googlefonts/name/version_format` (FAIL): exige versão 1.000 ou maior. A versão atual é 0.004.
- `googlefonts/vendor_id` (aviso): o ID de fabricante depende da publicação.

Avisos conhecidos e aceitos por ora: ausência de `avar` (progressão já linear), sobreposições nos contornos de traço (normais em VF), pontos de partida diferentes entre mestres em alguns glifos (a interpolação foi verificada visualmente), `article` e `unreachable_subsetting` (dependem de METADATA.pb).

## Alertas do Dependabot

Os alertas abertos vêm todos de `heritage/r13/requirements.txt`, arquivo do patrimônio preservado que fixa uma versão antiga de Pillow. Esse arquivo não é usado na construção; o ambiente de trabalho usa o `requirements.txt` da raiz. Não alterei o patrimônio. Cabe ao Marcel decidir se os alertas são dispensados como não aplicáveis.

## Registro de pontos de desenho deixados como estão

A investigação artística está encerrada (2026-12-16). Estes itens ficam registrados, não são pendência de desenvolvimento, e qualquer mudança neles é decisão do Marcel:

- Espaçamento da R13 é muito justo, de display. Para texto corrido talvez valha um eixo `opsz` ou uma versão de texto mais aberta.
- Espaço entre palavras: proposta de 180 (a R13 usa 200 entre tintas).
- Irregularidades de largura da R13 suavizadas pela interpolação (por exemplo `u` no peso 800).
- Raio do ponto com inflexão no peso 200.
- Conjunto de mestres mudou para incluir 400 como padrão.
- Kerning do itálico ainda sem ajuste individual: pares T/V/A ficam um pouco mais soltos que no romano.
- `caroncomb.alt` (caron em L, d, t) está igual ao caron comum. Um caron em forma de apóstrofo seria uma opção artística.
- Superiores, inferiores e frações vêm da R13 em escala reduzida; ⁴ e ¼ fecham a contraforma a partir de 800. Refazê-los com compensação de traço é decisão de desenho.
- Âncoras de ogonek e corno só existem nas bases pré-compostas.
- O gancho do j é longo. O kerning de letra+j foi corrigido, mas palavras que começam com j ainda abrem um vão. Encurtar o gancho seria decisão artística. O j sem pingo (ĵ, ǰ) vem da R13 mais estreito (255) que o j comum (373).

## Fora do escopo desta fase

Publicação externa, submissão ao Google Fonts, URL de copyright (só com o repositório público), versão 1.000, vendor ID, renomear a Arede Display.

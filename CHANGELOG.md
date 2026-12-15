# Changelog

## Não publicado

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

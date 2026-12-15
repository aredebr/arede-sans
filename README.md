# Arede Sans

Família tipográfica autoral da a.rede, derivada da assinatura. **Arede Sans é nome de trabalho.**

Repositório privado. Estado atual: em construção. A concepção R13 foi aprovada como referência artística oficial para a realização. Isso não é homologação da fonte compilada. Licença, publicação, nome definitivo e adoção institucional continuam reservados à aprovação do Marcel e **não estão decididos**.

## Estrutura

```
heritage/           patrimônio preservado, somente leitura
  r13/              pacote R13 (vetores SVG, medições, espaçamento, refinar.py)
  MANIFEST-R13.sha256, BASE-R12.sha256
scripts/            construção e verificação
  arede_sans/       geom, svgglyph, stroker, reference
  audit_svg.py, audit_compat.py, check_family.py
sources/            fontes editáveis (UFO e designspace)
fonts/              fontes compiladas (geradas)
documentation/      espécime tipográfico
tests/
build/              saídas locais (fora do Git)
```

## Princípios

- A R13 e as versões anteriores ficam intactas em `heritage/`.
- Os contornos profissionais nascem dos esqueletos de traço da R13 por um conversor analítico próprio. Os pesos têm estrutura idêntica, o que dá compatibilidade de interpolação por construção.
- Nunca rodar `heritage/r13/refinar.py` sobre as masters profissionais: ele regenera `vetores/`.
- O build é reproduzível e verificável por script.

## Ambiente

```
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
```

## Verificações já disponíveis

```
python scripts/audit_svg.py        # estrutura dos 9.540 SVGs
python scripts/audit_compat.py     # compatibilidade entre os 9 pesos
python scripts/check_family.py --style redonda --only-compat
python scripts/check_family.py --style italico
```

`check_family.py` converte cada glifo nos 9 pesos e compara o resultado com o desenho de referência (Skia), por rasterização.

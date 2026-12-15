#!/usr/bin/env bash
# Verificações da família: testes de modelagem (HarfBuzz) e Fontbakery, perfil Google Fonts.
#
# Três checagens dependem de decisões reservadas ao Marcel e por isso ficam de fora enquanto a
# publicação não for decidida: URL de copyright (o repositório é privado), versão >= 1.000 e vendor ID.
# Quando houver decisão, remover as exclusões abaixo.
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p build/qa
python tests/test_shaping.py

fontbakery check-googlefonts --skip-network -l FAIL --succinct \
  -x googlefonts/font_copyright \
  -x googlefonts/name/version_format \
  --json build/qa/fontbakery.json --html build/qa/fontbakery.html \
  "fonts/variable/AredeSans[wght].ttf" "fonts/variable/AredeSans-Italic[wght].ttf"

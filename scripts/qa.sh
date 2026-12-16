#!/usr/bin/env bash
# Verificações da família: testes de modelagem (HarfBuzz) e Fontbakery, perfil Google Fonts.
#
# Três checagens dependem de decisões reservadas ao Marcel e por isso ficam de fora enquanto a
# publicação não for decidida: URL de copyright (o repositório é privado), versão >= 1.000 e vendor ID.
# Quando houver decisão, remover as exclusões abaixo.
#
# Uso: ./scripts/qa.sh [pasta das fontes]   (padrão: fonts/variable; a candidata: fonts/candidata/0.003)
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="${1:-fonts/variable}"
NAME="fontbakery"
[[ "$DIR" != "fonts/variable" ]] && NAME="fontbakery-$(basename "$DIR")"

mkdir -p build/qa
ARDE_FONTS_DIR="$DIR" python tests/test_shaping.py

fontbakery check-googlefonts --skip-network -l FAIL --succinct \
  -x googlefonts/font_copyright \
  -x googlefonts/name/version_format \
  --json "build/qa/$NAME.json" --html "build/qa/$NAME.html" \
  "$DIR/AredeSans[wght].ttf" "$DIR/AredeSans-Italic[wght].ttf"

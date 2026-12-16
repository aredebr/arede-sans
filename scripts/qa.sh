#!/usr/bin/env bash
# Verificações da família: testes de modelagem (HarfBuzz) e Fontbakery, perfil Google Fonts.
#
#
# Uso: ./scripts/qa.sh [pasta das fontes]   (padrão: fonts/variable)
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="${1:-fonts/variable}"
NAME="fontbakery"
[[ "$DIR" != "fonts/variable" ]] && NAME="fontbakery-$(basename "$DIR")"

mkdir -p build/qa
ARDE_FONTS_DIR="$DIR" python tests/test_shaping.py

fontbakery check-googlefonts --skip-network -l FAIL --succinct \
  --json "build/qa/$NAME.json" --html "build/qa/$NAME.html" \
  "$DIR/AredeSans[wght].ttf" "$DIR/AredeSans-Italic[wght].ttf"

#!/usr/bin/env bash
# Verificações da família: testes de modelagem (HarfBuzz) e Fontbakery, perfil Google Fonts.
#
# Três checagens dependem do ato de publicação, ainda reservado ao Marcel, e por isso ficam de fora:
# URL de copyright (o repositório é privado; font_copyright e license/OFL_copyright exigem a URL do
# repositório público) e versão >= 1.000. Licença decidida em 2026-12-16: OFL 1.1, sem Reserved Font Name.
# Na publicação, pôr a URL em info.copyright (build_sources.py) e na primeira linha de OFL.txt e remover
# as exclusões abaixo.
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
  -x googlefonts/font_copyright \
  -x googlefonts/license/OFL_copyright \
  -x googlefonts/name/version_format \
  --json "build/qa/$NAME.json" --html "build/qa/$NAME.html" \
  "$DIR/AredeSans[wght].ttf" "$DIR/AredeSans-Italic[wght].ttf"

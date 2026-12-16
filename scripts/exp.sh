#!/usr/bin/env bash
# Compila uma variante experimental em build/exp/<nome>/ (fora do Git), sem tocar em sources/ nem em
# fonts/ (a versão de referência). Os experimentos ficam em scripts/arede_sans/optica.py (EXPERIMENTS).
#
# Uso: ./scripts/exp.sh <nome> [experimentos]
#   experimentos: nomes de scripts/arede_sans/optica.py EXPERIMENTS unidos por '+' (padrão: <nome>)
#   ARDE_EXP_JSON='{"xh":540,...}' ./scripts/exp.sh <nome>   parâmetros livres
# Requer build/gen e build/composites_*.json (rodar ./scripts/build.sh uma vez antes).
set -euo pipefail
cd "$(dirname "$0")/.."
NAME="$1"
EXP="${2:-$1}"
OUT="build/exp/$NAME"
rm -rf "$OUT"
mkdir -p "$OUT/sources"
cp sources/config.yaml "$OUT/sources/"
export ARDE_EXP="$EXP"   # v0002 reproduz a 0.002; ARDE_EXP_JSON, se houver, tem precedência
ARDE_SRC="$OUT/sources" python scripts/build_sources.py > "$OUT/build.log"
(cd "$OUT/sources" && gftools builder config.yaml > ../gftools.log 2>&1)
python scripts/postprocess.py "$OUT/fonts/variable"
echo "$NAME: $(ls "$OUT/fonts/variable")"

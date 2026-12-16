#!/usr/bin/env bash
# Compila uma variante experimental da investigação 0.003 em build/exp/<nome>/ (fora do Git),
# sem tocar em sources/ nem em fonts/ (a versão de referência).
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
if [[ -z "${ARDE_EXP_JSON:-}" && "$EXP" != "ref" ]]; then export ARDE_EXP="$EXP"; else export ARDE_EXP="${ARDE_EXP:-}"; fi
ARDE_SRC="$OUT/sources" python scripts/build_sources.py > "$OUT/build.log"
(cd "$OUT/sources" && gftools builder config.yaml > ../gftools.log 2>&1)
python scripts/postprocess.py "$OUT/fonts/variable"
echo "$NAME: $(ls "$OUT/fonts/variable")"

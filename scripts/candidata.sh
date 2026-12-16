#!/usr/bin/env bash
# Compila uma candidata a partir de um experimento de scripts/arede_sans/optica.py e a guarda em
# fonts/candidata/<versão>/, separada da versão de referência (fonts/variable).
# Requer build/gen e build/composites_*.json (./scripts/build.sh uma vez antes).
#
# Uso: ./scripts/candidata.sh <versão> <experimento>     ex.: ./scripts/candidata.sh 0.004 c0004
set -euo pipefail
cd "$(dirname "$0")/.."
VER="$1"
EXP="$2"
./scripts/exp.sh "$EXP" "$EXP"
mkdir -p "fonts/candidata/$VER"
cp "build/exp/$EXP/fonts/variable/"*.ttf "fonts/candidata/$VER/"
ls -l "fonts/candidata/$VER/"

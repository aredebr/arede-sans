#!/usr/bin/env bash
# Compila a candidata 0.003 (experimento c0003 de scripts/arede_sans/optica.py) e a guarda em
# fonts/candidata/0.003/, separada da versão de referência (fonts/variable, 0.002).
# Requer build/gen e build/composites_*.json (./scripts/build.sh uma vez antes).
set -euo pipefail
cd "$(dirname "$0")/.."
./scripts/exp.sh c0003
mkdir -p fonts/candidata/0.003
cp build/exp/c0003/fonts/variable/*.ttf fonts/candidata/0.003/
ls -l fonts/candidata/0.003/

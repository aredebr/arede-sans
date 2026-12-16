#!/usr/bin/env bash
# Compila uma candidata a partir de um experimento de scripts/arede_sans/optica.py e a guarda em
# fonts/candidata/<versão>/, separada da versão de referência (fonts/variable). A candidata sai com hinting
# (ttfautohint, conferido por scripts/autohint.py); a mesma fonte sem hinting fica em sem-hinting/, para
# as provas comparativas.
# Requer build/gen e build/composites_*.json (./scripts/build.sh uma vez antes).
#
# Uso: ./scripts/candidata.sh <versão> <experimento>     ex.: ./scripts/candidata.sh 0.004 c0004
set -euo pipefail
cd "$(dirname "$0")/.."
VER="$1"
EXP="$2"
[[ -d build/gen9 ]] || python scripts/gen_stage1.py --todos   # os 9 pesos da R13 (pesos fortes remapeados)
./scripts/exp.sh "$EXP" "$EXP"
D="fonts/candidata/$VER"
rm -rf "$D"
mkdir -p "$D/sem-hinting"
cp "build/exp/$EXP/fonts/variable/"*.ttf "$D/sem-hinting/"
for f in "$D/sem-hinting/"*.ttf; do
  python scripts/autohint.py "$f" "$D/$(basename "$f")"
done
ls -lR "$D"

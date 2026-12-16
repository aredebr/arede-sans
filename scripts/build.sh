#!/usr/bin/env bash
# Reconstrói a Arede Sans do zero, a partir do que está no Git:
#   1. contornos por mestre de todos os glifos R13 (heritage + sources/skeletons)  -> build/gen
#   2. composição dos acentuados medida na R13                                      -> build/composites_*.json
#   3. fontes de origem (UFO + designspace)                                         -> sources/
#   4. fontes variáveis (gftools builder)                                           -> fonts/variable/
#   5. pós-processamento (tabela meta)
#   6. hinting (ttfautohint, conferido): a variável sem hinting fica em fonts/sem-hinting/, a com hinting
#      em fonts/variable/
#   7. distribuição: instâncias estáticas (fonts/estaticas/) e WOFF2 + CSS (fonts/web/)
# Requer o ambiente virtual (.venv) com as dependências de requirements.txt.
# Não roda refinar.py (heritage/r13): ele regenera vetores e não deve tocar as masters profissionais.
#
# Uso: ./scripts/build.sh           reconstrução completa (é o que a CI roda)
#      ./scripts/build.sh --quick   pula as etapas 1 e 2 se build/gen e build/composites_*.json já existem
set -euo pipefail
cd "$(dirname "$0")/.."

JOBS="${JOBS:-$(python -c 'import os; print(os.cpu_count() or 2)')}"

if [[ "${1:-}" == "--quick" && -d build/gen9 && -d build/gen/redonda && -f build/composites_redonda.json && -f build/composites_italico.json ]]; then
  echo "build: etapas 1 e 2 reaproveitadas (--quick)"
else
  python scripts/gen_stage1.py --jobs "$JOBS"
  python scripts/gen_stage1.py --jobs "$JOBS" --todos   # os 9 pesos da R13 (pesos fortes da 0.004)
  python scripts/analyze_composites.py
fi
python scripts/build_sources.py
(cd sources && gftools builder config.yaml)
python scripts/postprocess.py
mkdir -p fonts/sem-hinting
for f in fonts/variable/*.ttf; do
  cp "$f" "fonts/sem-hinting/$(basename "$f")"
  python scripts/autohint.py "fonts/sem-hinting/$(basename "$f")" "$f"
done
python scripts/distribuicao.py

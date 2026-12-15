#!/usr/bin/env bash
# Reconstrói a Arede Sans do zero, a partir do que está no Git:
#   1. contornos por mestre de todos os glifos R13 (heritage + sources/skeletons)  -> build/gen
#   2. composição dos acentuados medida na R13                                      -> build/composites_*.json
#   3. fontes de origem (UFO + designspace)                                         -> sources/
#   4. fontes variáveis (gftools builder)                                           -> fonts/variable/
#   5. pós-processamento (tabela meta)
# Requer o ambiente virtual (.venv) com as dependências de requirements.txt.
# Não roda refinar.py (heritage/r13): ele regenera vetores e não deve tocar as masters profissionais.
#
# Uso: ./scripts/build.sh           reconstrução completa (é o que a CI roda)
#      ./scripts/build.sh --quick   pula as etapas 1 e 2 se build/gen e build/composites_*.json já existem
set -euo pipefail
cd "$(dirname "$0")/.."

JOBS="${JOBS:-$(python -c 'import os; print(os.cpu_count() or 2)')}"

if [[ "${1:-}" == "--quick" && -d build/gen/redonda && -f build/composites_redonda.json && -f build/composites_italico.json ]]; then
  echo "build: etapas 1 e 2 reaproveitadas (--quick)"
else
  python scripts/gen_stage1.py --jobs "$JOBS"
  python scripts/analyze_composites.py
fi
python scripts/build_sources.py
(cd sources && gftools builder config.yaml)
python scripts/postprocess.py

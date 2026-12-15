#!/usr/bin/env bash
# Reconstrói a Arede Sans do zero: fontes de origem (UFO) -> variáveis -> pós-processamento.
# Requer o ambiente virtual (.venv) com as dependências de requirements.txt.
# Não roda refinar.py (heritage/r13): ele regenera vetores e não deve tocar as masters profissionais.
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/build_sources.py
(cd sources && gftools builder config.yaml)
python scripts/postprocess.py

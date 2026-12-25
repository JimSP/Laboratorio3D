#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV UV_PROJECT_ENVIRONMENT UV_PYTHON
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export XDG_CACHE_HOME="$PWD/.cache"
export NUMBA_CACHE_DIR="$PWD/.cache/numba"
source "$PWD/ferramentas/ambiente.sh"
caminhos_lab "$PWD"
uv --no-config sync --locked --inexact --offline --check
versao=$(docker run --rm --network none --pull=never laboratorio3d-openfoam:bookworm dpkg-query -W openfoam)
if [[ "$versao" != $'openfoam\t1912.200626-1+b1' ]]; then
    echo "Versão OpenFOAM divergente. Imagem preservada." >&2
    exit 1
fi
mkdir -p .cache
xml=$(mktemp "$PWD/.cache/controle.XXXXXXXX")
trap 'rm -f -- "$xml"' EXIT
status_testes=0
.venv/bin/python -I -m pytest -q tests --junitxml="$xml" || status_testes=$?
if [[ -s "$xml" ]]; then .venv/bin/python -I ferramentas/avaliar.py "$xml"; fi
exit "$status_testes"

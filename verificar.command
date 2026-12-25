#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV UV_PROJECT_ENVIRONMENT UV_PYTHON
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export XDG_CACHE_HOME="$PWD/.cache"
export NUMBA_CACHE_DIR="$PWD/.cache/numba"
export PATH="$PWD/.cache/bin:$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin:/Applications/Docker.app/Contents/Resources/bin"
uv --no-config sync --locked --inexact --offline --check
versao=$(docker run --rm --network none --pull=never laboratorio3d-openfoam:bookworm dpkg-query -W openfoam)
if [[ "$versao" != $'openfoam\t1912.200626-1+b1' ]]; then
    echo "Versão OpenFOAM divergente. Imagem preservada." >&2
    exit 1
fi
.venv/bin/python -I -m pytest -q tests

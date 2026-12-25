#!/usr/bin/env bash
# Instala só pré-requisitos ausentes. Não altera perfis, contas ou permissões do Docker.
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$PWD/.cache/bin:$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin:/Applications/Docker.app/Contents/Resources/bin"
unset VIRTUAL_ENV PYTHONPATH PYTHONHOME UV_PROJECT_ENVIRONMENT UV_PYTHON
falha() { echo "$*" >&2; exit 1; }
tem() { command -v "$1" >/dev/null 2>&1; }
plugin=0
if [[ "${1:-}" == --plugin ]]; then plugin=1; shift; fi
[[ $# -le 1 ]] || falha "Uso: ./setup.sh [--plugin] [nome-do-projeto]"
if [[ $# == 1 ]]; then
    [[ "$1" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || falha "Nome de projeto inválido."
fi
if [[ -n "${BAMBU_ROOT:-}" ]]; then
    export BAMBU_ROOT=$(cd "$BAMBU_ROOT" && pwd -P)
fi
so=$(uname -s)
case "$so-$(uname -m)" in
    Darwin-arm64)
        [[ $(sw_vers -productVersion | cut -d. -f1) -ge 15 ]] || falha "OpenSees requer macOS 15 ou superior."
        uv_alvo=aarch64-apple-darwin
        uv_sha=2b9e582af54f84fa50c115427451a6c13e80f43b52f8282b8af5791077317bbf
        codex_alvo=aarch64-apple-darwin
        codex_sha=831d567bcae971710c6f8ea876dc25c386d25b1f4c9149fad421e506ab5ade8a
        ;;
    Linux-x86_64)
        uv_alvo=x86_64-unknown-linux-gnu
        uv_sha=eaf842262aa1c418d8ecc5605f02ee1ebfd369124fa48548e85f9481a47831a9
        codex_alvo=x86_64-unknown-linux-musl
        codex_sha=5e71d014a798f154f0bf569f7b3b580b6506ddc3981fadbe8c7947c9bb8ea008
        ;;
    *) falha "Plataformas previstas: macOS 15+ Apple Silicon ou Ubuntu 24.04 x86-64." ;;
esac
mkdir -p .cache/bin
tmp=$(mktemp -d "$PWD/.cache/setup.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
baixar() {
    curl --proto '=https' --proto-redir '=https' --retry 2 -fsSL "$1" -o "$3"
    if tem sha256sum; then
        echo "$2  $3" | sha256sum -c -
    else
        echo "$2  $3" | shasum -a 256 -c -
    fi
}
if [[ "$so" == Linux ]]; then
    tem dpkg-query || falha "Use Ubuntu 24.04 x86-64."
    faltam=()
    for pkg in curl ca-certificates libgl1 libgomp1 libwebkit2gtk-4.1-0; do
        if [[ "$(dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null || true)" != "install ok installed" ]]; then
            faltam+=("$pkg")
        fi
    done
    if [[ -z "${BAMBU_ROOT:-}" ]] && tem bambu-studio; then
        caminho=$(readlink -f "$(command -v bambu-studio)")
        base=$(dirname "$(dirname "$caminho")")
        [[ -d "$base/resources/profiles/BBL" ]] || falha "Bambu Studio detectado fora do padrão. Indique BAMBU_ROOT para reaproveitá-lo."
        export BAMBU_ROOT="$base"
    fi
    if ! tem unsquashfs && [[ -z "${BAMBU_ROOT:-}" && ! -x .cache/bambu/bin/bambu-studio && ! -x /opt/BambuStudio/bin/bambu-studio && ! -x "$HOME/Applications/BambuStudio/bin/bambu-studio" ]]; then
        faltam+=(squashfs-tools)
    fi
    if ! tem docker; then faltam+=(docker.io); fi
    if (( ${#faltam[@]} )); then
        echo "Pacotes ausentes: ${faltam[*]}"
        admin() { if [[ "$EUID" == 0 ]]; then "$@"; else sudo "$@"; fi; }
        admin apt-get update
        admin apt-get install -y --no-upgrade --no-remove --no-install-recommends "${faltam[@]}"
    fi
elif ! tem docker; then
    if [[ -d /Applications/Docker.app ]]; then falha "Docker Desktop presente sem CLI acessível."; fi
    tem brew || falha "Instale o Docker ou disponibilize o Homebrew para instalar o Docker Desktop."
    HOMEBREW_NO_AUTO_UPDATE=1 brew install --cask docker-desktop
fi

if ! docker info >/dev/null 2>&1; then
    if [[ "$so" == Darwin && -d /Applications/Docker.app ]]; then
        open -a Docker
        for tentativa in {1..60}; do
            if docker info >/dev/null 2>&1; then break; fi
            sleep 2
        done
    fi
    docker info >/dev/null 2>&1 || falha "Docker instalado, mas indisponível. Verifique o serviço, a licença e o acesso do usuário."
fi
if ! tem uv; then
    baixar "https://github.com/astral-sh/uv/releases/download/0.12.0/uv-$uv_alvo.tar.gz" "$uv_sha" "$tmp/uv.tgz"
    tar -xzf "$tmp/uv.tgz" -C "$tmp" "uv-$uv_alvo/uv"
    mv -n "$tmp/uv-$uv_alvo/uv" .cache/bin/uv
fi
if ! tem codex; then
    baixar "https://github.com/openai/codex/releases/download/rust-v0.180.0/codex-$codex_alvo.tar.gz" "$codex_sha" "$tmp/codex.tgz"
    tar -xzf "$tmp/codex.tgz" -C "$tmp" "codex-$codex_alvo"
    mv -n "$tmp/codex-$codex_alvo" .cache/bin/codex
fi
if ! tem gh; then
    if [[ "$so" == Darwin ]]; then
        pacote=gh_2.97.0_macOS_arm64
        baixar "https://github.com/cli/cli/releases/download/v2.97.0/$pacote.zip" a58b8fd77b417a38f47a0b54d1370c59b0fcdb324ccc9ca002b0998f7c4c999e "$tmp/gh.zip"
        unzip -q "$tmp/gh.zip" "$pacote/bin/gh" -d "$tmp"
    else
        pacote=gh_2.97.0_linux_amd64
        baixar "https://github.com/cli/cli/releases/download/v2.97.0/$pacote.tar.gz" a2c9b8497e1f85b1ad0dfcb78b5a622e098801b8e461e459e88e1ee12f018112 "$tmp/gh.tar.gz"
        tar -xzf "$tmp/gh.tar.gz" -C "$tmp" "$pacote/bin/gh"
    fi
    mv -n "$tmp/$pacote/bin/gh" .cache/bin/gh
fi
gh project --help >/dev/null || falha "A CLI gh precisa oferecer Projects. Instalação existente preservada."
uv --version
codex --version
source ferramentas/bambu.sh
bambu
# O binário de OpenSees 0.2.0 requer Tcl 8. Verificar o runtime de fato.
compativel() {
    "$1" -I -B -c 'import sys, tkinter
sys.exit(0 if sys.version_info[:2] == (3, 13) and sys.implementation.name == "cpython" and tkinter.Tcl().eval("info patchlevel").startswith("8.") else 1)' 2>/dev/null
}
if [[ -e .venv || -L .venv ]]; then
    [[ ! -L .venv && -x .venv/bin/python && -f .venv/pyvenv.cfg ]] || falha ".venv inválida ou vinculada. Ambiente preservado."
    compativel .venv/bin/python || falha "A .venv requer CPython 3.13 com Tcl 8. Ambiente preservado."
else
    python_lab=$(uv --no-config python find --no-project 3.13 2>/dev/null || true)
    if ! compativel "$python_lab"; then
        python_lab=$(uv --no-config python find --no-project 3.13.4 2>/dev/null || true)
        if ! compativel "$python_lab"; then
            python_lab=$(uv --no-config python find --no-project --managed-python 3.13.4 2>/dev/null || true)
            if [[ -z "$python_lab" ]]; then
                uv --no-config python install --no-bin 3.13.4
                python_lab=$(uv --no-config python find --no-project --managed-python 3.13.4)
            fi
        fi
    fi
    compativel "$python_lab" || falha "CPython 3.13 com Tcl 8 indisponível. Instalações preservadas."
    export UV_PYTHON="$python_lab"
fi
if [[ -d .venv ]] && uv --no-config sync --locked --inexact --check --offline; then
    echo "Ambiente Python já sincronizado."
else
    uv --no-config sync --locked --inexact --dry-run >"$tmp/plano" 2>&1 || { cat "$tmp/plano"; exit 1; }
    if grep -Eq '^[[:space:]]+[-~] |Would uninstall|Would replace' "$tmp/plano"; then
        cat "$tmp/plano"
        falha "A sincronização substituiria pacotes existentes. Ambiente preservado."
    fi
    uv --no-config sync --locked --inexact
fi
source ferramentas/scad.sh
preparar_scad
imagem=laboratorio3d-openfoam:bookworm
if docker image inspect "$imagem" >/dev/null 2>&1; then
    echo "Imagem existente: $imagem"
else
    docker build -t "$imagem" ferramentas
fi
./verificar.command
if [[ $# == 1 ]]; then .venv/bin/python -I ferramentas/projeto.py "$1"; fi
if [[ "$plugin" == 1 ]]; then .venv/bin/python -I ferramentas/integracao_codex.py; fi

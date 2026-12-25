# Executado pela instalação com plugin. Binários ausentes ficam no clone.
preparar_contexto() {
    local soma_rg soma_rtk pacote
    if [[ "$so" == Darwin ]]; then
        soma_rg=5a145656d5067144001bfce6648767fd3254599aa736f1ffdb7fb907760b8ca1
        soma_rtk=fe54761a9950266e3a78ddb66a8af5e067251169da306a288e0751de63d836fe
    else
        soma_rg=54268ab4643c00a290a29b0086066d64b3f56236dd805ec64629a86f9bd29fd0
        soma_rtk=bc2b8902b0d9c796c82ef45f16ae2307e17757afeca5ee156235a3dc7bda5f89
    fi
    if ! tem rg; then
        pacote="ripgrep-16.0.0-$codex_alvo"
        baixar "https://github.com/BurntSushi/ripgrep/releases/download/16.0.0/$pacote.tar.gz" "$soma_rg" "$tmp/rg.tar.gz"
        tar -xzf "$tmp/rg.tar.gz" -C "$tmp" "$pacote/rg"
        mv -n "$tmp/$pacote/rg" .cache/bin/rg
    fi
    if ! tem rtk; then
        baixar "https://github.com/rtk-ai/rtk/releases/download/v0.50.0/rtk-$codex_alvo.tar.gz" "$soma_rtk" "$tmp/rtk.tar.gz"
        tar -xzf "$tmp/rtk.tar.gz" -C "$tmp" rtk
        mv -n "$tmp/rtk" .cache/bin/rtk
    fi
    if ! tem graphify; then
        UV_TOOL_DIR="$PWD/.cache/ferramentas" UV_TOOL_BIN_DIR="$PWD/.cache/bin" \
            uv --no-config tool install --python "$PWD/.venv/bin/python" graphifyy==0.9.32
    fi
    rg --version | head -n 1
    rtk --version
    graphify --version
}

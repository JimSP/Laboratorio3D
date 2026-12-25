# Mesma busca no instalador, na verificação e nas sessões de trabalho.
caminhos_lab() {
    export PATH="$1/.cache/bin:$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
    local pasta
    for pasta in /Applications "$HOME/Applications"; do
        export PATH="$PATH:$pasta/ChatGPT.app/Contents/Resources/codex-cli/bin:$pasta/Docker.app/Contents/Resources/bin"
    done
}

# Usado pelo setup após a validação da plataforma.
admin_lab() {
    if [[ "$EUID" == 0 ]]; then "$@"; else sudo "$@"; fi
}

instalar_docker_mac() (
    # Instalador da Docker Inc. A aceitação dos termos fica com o usuário.
    baixar 'https://desktop.docker.com/mac/main/arm64/247973/Docker.dmg' \
        c9a34fff8702323ded38d525421d4f3e95530413f7ce540f975d1713193f4567 "$tmp/docker.dmg"
    mkdir "$tmp/docker"
    hdiutil attach -readonly -nobrowse -mountpoint "$tmp/docker" "$tmp/docker.dmg"
    trap 'hdiutil detach "$tmp/docker"' EXIT
    admin_lab "$tmp/docker/Docker.app/Contents/MacOS/install"
)

aplicativo_docker() {
    if [[ -d /Applications/Docker.app ]]; then
        echo /Applications/Docker.app
    elif [[ -d "$HOME/Applications/Docker.app" ]]; then
        echo "$HOME/Applications/Docker.app"
    fi
}

preparar_mac() {
    if ! xcrun --find swift >/dev/null 2>&1 || ! xcrun --find git >/dev/null 2>&1; then
        echo "Confirme a instalação das ferramentas da Apple na janela do sistema."
        xcode-select --install
        for tentativa in {1..180}; do
            if xcrun --find swift >/dev/null 2>&1 && xcrun --find git >/dev/null 2>&1; then break; fi
            sleep 5
        done
        xcrun --find swift >/dev/null 2>&1 && xcrun --find git >/dev/null 2>&1 ||
            falha "Conclua a instalação das ferramentas da Apple e repita o comando."
    fi
    if tem docker && docker info >/dev/null 2>&1; then return; fi
    local app
    app=$(aplicativo_docker)
    if [[ -z "$app" ]]; then
        if [[ -n "${DOCKER_HOST:-}${DOCKER_CONTEXT:-}" ]]; then
            falha "Conexão Docker personalizada indisponível. Confira o servidor indicado."
        fi
        instalar_docker_mac
        app=/Applications/Docker.app
    fi
    echo "Abrindo o Docker Desktop. Confira eventuais pedidos de permissão e os termos na janela do aplicativo."
    open "$app"
    for tentativa in {1..120}; do
        if docker info >/dev/null 2>&1; then return; fi
        sleep 2
    done
    falha "Conclua a abertura do Docker Desktop e repita o comando."
}

iniciar_docker_linux() {
    if docker info >/dev/null 2>&1; then return; fi
    if [[ -n "${DOCKER_HOST:-}${DOCKER_CONTEXT:-}" ]] || [[ "$(docker context show)" != default ]]; then
        falha "Verifique o servidor do contexto Docker selecionado."
    fi
    if ! systemctl is-active --quiet docker; then admin_lab systemctl start docker; fi
    if docker info >/dev/null 2>&1; then return; fi
    local usuario resposta comando
    usuario=$(id -un)
    if ! id -nG "$usuario" | tr ' ' '\n' | grep -qx docker; then
        echo "O grupo docker concede privilégios equivalentes a root a todos os processos deste usuário."
        if [[ ! -t 0 ]]; then falha "Abra o terminal e repita o comando para decidir sobre o acesso ao Docker."; fi
        read -r -p "Adicionar $usuario ao grupo docker? Digite SIM para autorizar: " resposta
        [[ "$resposta" == SIM ]] || falha "Permissões preservadas. O laboratório precisa de acesso ao Docker."
        admin_lab usermod -aG docker "$usuario"
    fi
    if id -nG | tr ' ' '\n' | grep -qx docker; then
        falha "Docker inacessível mesmo com o grupo ativo. Verifique o serviço local."
    fi
    echo "Ativando o grupo nesta instalação. Entre novamente na conta antes de abrir o Codex."
    comando="exec bash ./setup.sh"
    if [[ "$plugin" == 1 ]]; then comando="$comando --plugin"; fi
    if [[ "$jj_local" == 1 ]]; then comando="$comando --jj"; fi
    # O setup aceita somente nomes de projeto já validados.
    if [[ $# == 1 ]]; then comando="$comando $1"; fi
    sg docker -c "$comando"
    exit 0
}

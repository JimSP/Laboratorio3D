# Chamado pelo setup. Prioriza a instalação existente, inclusive uma raiz indicada pelo usuário.
bambu() {
    if [[ -n "${BAMBU_ROOT:-}" ]]; then
        [[ -d "$BAMBU_ROOT" ]] || falha "BAMBU_ROOT inválido."
        return
    fi
    if [[ "$so" == Darwin ]]; then
        for dir in /Applications "$HOME/Applications" "$PWD/.cache"; do
            if [[ -x "$dir/BambuStudio.app/Contents/MacOS/BambuStudio" ]]; then
                echo "Bambu Studio existente em $dir"
                return
            fi
        done
        baixar 'https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/Bambu_Studio_v02.09.02.65-20261207204539.dmg' 9e7b79a3f78fa1513fc9521db5f8d38b8d96140660b318cdfe978df53e02f1c8 "$tmp/bambu.dmg"
        (
            mkdir "$tmp/montagem"
            hdiutil attach -readonly -nobrowse -mountpoint "$tmp/montagem" "$tmp/bambu.dmg"
            trap 'hdiutil detach "$tmp/montagem"' EXIT
            [[ ! -e .cache/BambuStudio.app ]] || falha "Aplicativo incompleto no cache."
            ditto "$tmp/montagem/BambuStudio.app" .cache/BambuStudio.app
        )
    else
        for dir in /opt/BambuStudio "$HOME/Applications/BambuStudio" "$PWD/.cache/bambu"; do
            if [[ -x "$dir/bin/bambu-studio" ]]; then
                echo "Bambu Studio existente em $dir"
                return
            fi
        done
        local pacote="${BAMBU_APPIMAGE:-$HOME/Applications/BambuStudio.AppImage}"
        if [[ ! -f "$pacote" ]]; then
            [[ -z "${BAMBU_APPIMAGE:-}" ]] || falha "BAMBU_APPIMAGE não encontrado."
            pacote="$tmp/bambu.AppImage"
            baixar 'https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/BambuStudio_ubuntu24.04-v02.09.02.65-20261208142859.AppImage' 7a94fed5e851157dd6ec18877a7657dd6d6407284c592736d3144555ed5bc04c "$pacote"
            chmod +x "$pacote"
        fi
        [[ ! -e .cache/bambu ]] || falha "Instalação incompleta em .cache/bambu."
        local offset
        pacote=$(readlink -f "$pacote")
        if [[ "$pacote" == "$tmp/bambu.AppImage" ]]; then
            # Offset SquashFS do binário fixado acima e validado por SHA-256.
            offset=944632
        else
            offset=$("$pacote" --appimage-offset)
        fi
        (cd "$tmp" && unsquashfs -o "$offset" -no-progress -no-xattrs "$pacote" >/dev/null)
        mv "$tmp/squashfs-root" .cache/bambu
    fi
}

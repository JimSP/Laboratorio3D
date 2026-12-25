# Chamado pelo setup.sh depois de preparar o Python. Sem instalação global.
preparar_scad() {
    local binario fonte plataforma soma versao
    binario="${OPENSCAD_BIN:-$(command -v openscad || true)}"
    if [[ -z "$binario" && -x /Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD ]]; then
        binario=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
    fi
    if [[ -z "$binario" && -x "$HOME/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD" ]]; then
        binario="$HOME/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
    fi
    if [[ -n "$binario" ]]; then
        [[ -x "$binario" ]] || falha "OPENSCAD_BIN deve apontar para o executável."
        echo "OpenSCAD existente em $binario"
    else
        if ! tem node || ! node -e 'if (Number(process.versions.node.split(".")[0]) < 18) process.exit(1)'; then
            if [[ "$so" == Darwin ]]; then
                plataforma=darwin-arm64
                soma=5ed4db0fcf1eaf84d91ad12462631d73bf4576c1377e192d222e48026a902640
            else
                plataforma=linux-x64
                soma=c33c39ed9c80deddde77c960d00119918b9e352426fd604ba41638d6526a4744
            fi
            versao="node-v22.22.0-$plataforma"
            baixar "https://nodejs.org/dist/v22.22.0/$versao.tar.gz" "$soma" "$tmp/node.tar.gz"
            tar -xzf "$tmp/node.tar.gz" -C "$tmp" "$versao/bin/node"
            mv -n "$tmp/$versao/bin/node" .cache/bin/node
        fi
        node -e 'if (Number(process.versions.node.split(".")[0]) < 18) process.exit(1)' || falha "Use Node 18 ou superior. Instalação preservada."
        if [[ -n "${OPENSCAD_WASM:-}" ]]; then
            [[ -f "$OPENSCAD_WASM" ]] || falha "OPENSCAD_WASM inválido."
        elif [[ ! -f .cache/openscad-wasm/openscad.js ]]; then
            [[ ! -e .cache/openscad-wasm ]] || falha "Cache OpenSCAD incompleto. Diretório preservado."
            baixar 'https://registry.npmjs.org/openscad-wasm/-/openscad-wasm-0.0.4.tgz' 45cabca9d75401928fa1b5ab16332b784e33d9697e8111239791fd3590e97207 "$tmp/scad.tgz"
            tar -xzf "$tmp/scad.tgz" -C "$tmp" package/openscad.js package/package.json
            mv "$tmp/package" .cache/openscad-wasm
        fi
    fi
    if [[ -n "${BOSL2_DIR:-}" ]]; then
        [[ -f "$BOSL2_DIR/std.scad" ]] || falha "BOSL2_DIR não contém std.scad."
        return
    fi
    for fonte in "$HOME/Documents/OpenSCAD/libraries/BOSL2" "$HOME/.local/share/OpenSCAD/libraries/BOSL2" .cache/BOSL2; do
        if [[ -f "$fonte/std.scad" ]]; then echo "BOSL2 existente em $fonte"; return; fi
    done
    [[ ! -e .cache/BOSL2 ]] || falha "Cache BOSL2 incompleto. Diretório preservado."
    versao=e3d33174a6c971cccd78fd3d7913c18387b89a43
    baixar "https://codeload.github.com/BelfrySCAD/BOSL2/zip/$versao" 69d0e622f9ee7930cd1a5138e39750767dc15e0c7dcf2feabd37eb2191b7c02e "$tmp/bosl.zip"
    .venv/bin/python -I -m zipfile -e "$tmp/bosl.zip" "$tmp"
    mv "$tmp/BOSL2-$versao" .cache/BOSL2
}

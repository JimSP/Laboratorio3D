"""Configuração de projeto e instalação opcional no perfil escolhido pelo usuário."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

LAB = Path(__file__).resolve().parents[1]
NOME = "laboratorio3d-local"
PLUGIN = "laboratorio3d@" + NOME


def configurar(raiz, projeto):
    servidor = raiz/"plugins/laboratorio3d/laboratorio.py"
    if not servidor.is_file():
        return
    pasta = projeto/".codex"
    if pasta.is_symlink():
        raise ValueError("Configuração externa ao projeto")
    pasta.mkdir(exist_ok=True)
    arquivo = pasta/"config.toml"
    args = json.dumps(["-I", "-B", str(servidor), "mcp"], ensure_ascii=False)
    python = json.dumps(str(raiz/".venv/bin/python"), ensure_ascii=False)
    corpo = f'[mcp_servers.laboratorio3d]\ncommand = {python}\nargs = {args}\n'
    cab = "# Laboratorio3D "
    def marcado(texto):
        return cab + sha256(texto.encode()).hexdigest() + "\n" + texto
    conteudo = marcado(corpo)
    if arquivo.is_symlink():
        raise ValueError("Configuração vinculada")
    if not arquivo.exists():
        with arquivo.open("x") as f:
            f.write(conteudo)
        return
    anterior = arquivo.read_text()
    if anterior == conteudo:
        return
    if marcado(anterior.partition("\n")[2]) != anterior:
        print("Configuração personalizada preservada. Confira a integração MCP no projeto.", file=sys.stderr)
        return
    with tempfile.TemporaryDirectory(dir=pasta) as tmp:
        novo = Path(tmp)/arquivo.name
        novo.write_text(conteudo)
        if not arquivo.is_symlink() and arquivo.read_text() == anterior:
            novo.replace(arquivo)


def codex(*args):
    return json.loads(subprocess.check_output(["codex", "plugin", *args, "--json"], cwd=LAB))


def instalar():
    catalogos = {r["name"]: r["root"] for r in codex("marketplace", "list")["marketplaces"]}
    if NOME in catalogos and Path(catalogos[NOME]).resolve() != LAB:
        raise SystemExit("Catálogo já associado a outra instalação. Origem preservada.")
    if NOME not in catalogos:
        subprocess.run(["codex", "plugin", "marketplace", "add", str(LAB)], check=True)
    versao = json.loads((LAB/"plugins/laboratorio3d/.codex-plugin/plugin.json").read_text())["version"]
    for item in codex("list", "--marketplace", NOME)["installed"]:
        if item["pluginId"] == PLUGIN:
            if not item["enabled"]:
                raise SystemExit("Plugin desativado pelo usuário. Preferência preservada.")
            if item["version"] == versao:
                print("Plugin já instalado", versao)
                return
    resultado = codex("add", PLUGIN)
    if resultado["version"] != versao:
        raise SystemExit("Confira a versão instalada do plugin.")
    print("Plugin instalado", versao, "· confira o hook em /hooks no Codex.")


if __name__ == "__main__":
    instalar()

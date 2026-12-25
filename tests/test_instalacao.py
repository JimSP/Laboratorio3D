"""Os substitutos de comandos exercitam decisões de instalação sem alterar o sistema."""
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def simular(tmp_path, trecho):
    return subprocess.check_output(["bash", "-euc", """
        source "$LAB/ferramentas/sistema.sh"
        falha() { echo "$*" >&2; exit 1; }
        tmp=$PWD
        admin_lab() { echo "admin $*"; }
        baixar() { echo "download $1"; }
        hdiutil() { echo "imagem $1"; }
        open() { echo "abrir $1"; touch pronto; }
        xcrun() { return 0; }
        tem() { command -v "$1" >/dev/null; }
        docker() { if [[ "$1" == context ]]; then echo default; else test -f pronto; fi; }
        sleep() { exit 2; }
    """ + trecho], text=True, cwd=tmp_path, timeout=8,
        env=dict(HOME=str(tmp_path), LAB=str(ROOT), PATH="/usr/bin:/bin"))


def test_mac_sem_docker(tmp_path):
    saida = simular(tmp_path, """
        aplicativo_docker() { :; }
        preparar_mac
        preparar_mac
    """)
    assert saida.count("download https://desktop.docker.com/") == 1
    assert saida.count("/Contents/MacOS/install") == 1
    assert "imagem detach" in saida and "abrir /Applications/Docker.app" in saida


def test_mac_docker_fechado(tmp_path):
    saida = simular(tmp_path, """
        aplicativo_docker() { echo "$HOME/Applications/Docker.app"; }
        preparar_mac
        preparar_mac
    """)
    assert saida.count("abrir ") == 1 and "download" not in saida and "admin " not in saida


def test_linux_servico(tmp_path):
    saida = simular(tmp_path, """
        systemctl() { return 1; }
        admin_lab() { echo "$*"; touch pronto; }
        iniciar_docker_linux
        iniciar_docker_linux
    """)
    assert saida.strip() == "systemctl start docker"


def test_entrada_codex(tmp_path):
    pasta = tmp_path/"com espaço"
    for nome in ("ferramentas", ".cache/bin", "projetos/amostra"):
        (pasta/nome).mkdir(parents=True)
    shutil.copy2(ROOT/"codex-lab", pasta)
    shutil.copy2(ROOT/"ferramentas/ambiente.sh", pasta/"ferramentas")
    for arquivo in (".cache/bin/codex", "projetos/amostra/python-lab"):
        alvo = pasta/arquivo
        alvo.write_text("#!/bin/sh\npwd -P\n")
        alvo.chmod(0o755)
    entrada = str(pasta/"codex-lab")
    assert Path(subprocess.check_output([entrada, "amostra"], text=True).strip()) == pasta/"projetos/amostra"
    assert subprocess.run([entrada, "../fora"], capture_output=True).returncode != 0

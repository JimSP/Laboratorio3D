"""Confere isolamento e preservação em repositórios locais reais."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


@pytest.mark.parametrize("jj", [False, True])
def test_versoes(tmp_path, jj, monkeypatch):
    if jj and not shutil.which("jj"):
        pytest.skip("Jujutsu opcional")
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "JJ_REPO"):
        monkeypatch.delenv(var, raising=False)
    raiz = Path(__file__).resolve().parents[1]
    shutil.copytree(raiz/"ferramentas", tmp_path/"ferramentas")
    (tmp_path/"materiais").mkdir()
    cmd = [sys.executable, "-I", tmp_path/"ferramentas/projeto.py", "peca"]
    pasta = tmp_path/"projetos/peca"
    def ler(*args):
        return subprocess.check_output(args, cwd=pasta, text=True)
    subprocess.run(cmd + (["--jj"] if jj else []), check=True)
    assert (pasta/".git").exists() and (pasta/".jj").exists() == jj
    (pasta/"modelos/a.scad").write_text("cube(2);")
    for arquivo in ("dados/brutos/foto", ".env", "resultados/privado", "local.key"):
        (pasta/arquivo).touch()
    estado = ["jj", "status"] if jj else ["git", "status", "--short", "-uall"]
    antes = ler(*estado)
    assert "modelos/a.scad" in antes
    for dado in ("foto", ".env", "privado", "local.key", "python-lab", "materiais"):
        assert dado not in antes
    subprocess.run(cmd + ([] if jj else ["--jj"]), check=True)
    assert (pasta/".jj").exists() == jj and ler(*estado) == antes
    if not jj:
        assert not ler("git", "remote") and not ler("git", "rev-list", "--all")
    legado = tmp_path/"projetos/legado"
    legado.mkdir()
    (legado/"meu").touch()
    subprocess.run(cmd[:-1] + ["legado"], check=True)
    assert (legado/"meu").exists() and not (legado/".git").exists()

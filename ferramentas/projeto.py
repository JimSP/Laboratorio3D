"""Prepara somente o projeto indicado. Preserva instruções e arquivos locais."""
import argparse
from hashlib import sha256
import tempfile
import runpy
import os
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


# Modelos oficiais até e2ea455. Qualquer edição local preserva o arquivo inteiro.
MODELOS = {
    "c24b9af70131602d83671d23a30d11d860724fae7b7a9b690d2374c7de4a7f83",
    "8f0994f2c31b5d5629339ce6efb93134cd534ee2f42558634195a87f904b4c69",
    "1f0ec53acd97681bf847e677d883ff71febd63bac959d934bb55abaa3882fffc",
    "4907c7a5f4180028da4a1ad0784cadba5174689e1e0499aa1055d74898a857bb",
    "c548d32d6e794672c3f7d2b4c5a1e7626747a8b902be9e67c6c2872c835565c3",
    "e4319bbc767f638084a7eab180b690ab490d80c4707086e812c17d3c90ece508",
    "901587348242ae3f366757405319b19e6d22e86ac73e1b1e5bb4767536cff880",
}


def preparar(raiz, nome):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", nome):
        raise ValueError("Use letras minúsculas, números e hífens entre palavras.")
    projeto = raiz / "projetos" / nome
    locais = [projeto.parent, projeto, projeto/".agents", projeto/".agents/skills",
              projeto/"dados", projeto/"dados/brutos", projeto/"modelos",
              projeto/"ensaios", projeto/"resultados"]
    for pasta in locais:
        if pasta.is_symlink() or (pasta.exists() and not pasta.is_dir()):
            raise ValueError(f"Diretório inválido em {pasta}")
    links = {projeto/"python-lab": raiz/"ferramentas/python-lab",
             projeto/"materiais": raiz/"materiais"}
    for skill in (raiz/".agents/skills").glob("*/SKILL.md"):
        links[projeto/".agents/skills"/skill.parent.name] = skill.parent
    for local, origem in links.items():
        if not origem.exists() or (os.path.lexists(local) and
                                    (not local.is_symlink() or local.resolve() != origem.resolve())):
            raise ValueError(f"Conflito em {local}. Nenhum arquivo substituído.")
    for pasta in locais:
        pasta.mkdir(exist_ok=True)
    for local, origem in links.items():
        if not local.is_symlink():
            local.symlink_to(os.path.relpath(origem, local.parent))
    for arquivo, modelo in [("AGENTS.md", "projeto.md"), (".gitignore", "projeto.ignore")]:
        destino = projeto/arquivo
        if not os.path.lexists(destino):
            with destino.open("x") as f:
                f.write((raiz/"ferramentas"/modelo).read_text())
        elif arquivo == "AGENTS.md" and not destino.is_symlink() and destino.is_file():
            anterior = destino.read_bytes()
            if sha256(anterior).hexdigest() in MODELOS:
                with tempfile.TemporaryDirectory(dir=projeto) as tmp:
                    novo = Path(tmp)/arquivo
                    novo.write_bytes((raiz/"ferramentas"/modelo).read_bytes())
                    novo.chmod(destino.stat().st_mode & 0o777)
                    if not destino.is_symlink() and destino.read_bytes() == anterior:
                        novo.replace(destino)
    runpy.run_path(str(Path(__file__).with_name("integracao_codex.py")))["configurar"](raiz, projeto)
    return projeto


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nome")
    print(preparar(LAB, parser.parse_args().nome))

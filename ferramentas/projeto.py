"""Prepara somente o projeto indicado. Preserva instruções e arquivos locais."""
import argparse
import os
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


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
    return projeto


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nome")
    print(preparar(LAB, parser.parse_args().nome))

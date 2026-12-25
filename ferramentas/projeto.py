"""Prepara somente o projeto indicado. Preserva instruções e arquivos locais."""
import argparse
from hashlib import sha256
import tempfile
import runpy
import subprocess
import os
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


# Modelos oficiais anteriores. Qualquer edição local preserva o arquivo inteiro.
MODELOS = {
    "421f9f41593fbe51a3fa63b3ca9ed3989baa621568ff2c39caaf82b2c90f491c",
    "16ada4afceba44cf65dabfb03e9f789de03da64b6a7c3a053285d8be1a7e8d75",
    "de4a3621e21a47aa81c536b98fc118d8e2864f7b04043bd9fff7de4c9f3c38e2",
    "f53b0182bbb84b948285447b2aa28027ad1af4618be31ce5e6cbc20f36faebff",
    "fbb49aa899347bdddbaf439c839fd20cb37007a23740b9e8655dee71188a7192",
    "65f641c8ddaa7f2376e3b242bba2e276b1fcbd551a4e0215675371824ef409f9",
    "ab65d5a7800db86b98a7090c6b37e39912373e4d07cca671bd135b0d2b907aa1",
    "c24b9af70131602d83671d23a30d11d860724fae7b7a9b690d2374c7de4a7f83",
    "8f0994f2c31b5d5629339ce6efb93134cd534ee2f42558634195a87f904b4c69",
    "1f0ec53acd97681bf847e677d883ff71febd63bac959d934bb55abaa3882fffc",
    "4907c7a5f4180028da4a1ad0784cadba5174689e1e0499aa1055d74898a857bb",
    "c548d32d6e794672c3f7d2b4c5a1e7626747a8b902be9e67c6c2872c835565c3",
    "e4319bbc767f638084a7eab180b690ab490d80c4707086e812c17d3c90ece508",
    "901587348242ae3f366757405319b19e6d22e86ac73e1b1e5bb4767536cff880",
}


def preparar(raiz, nome, *, jj=False):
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
    novo = not projeto.exists() or not any(projeto.iterdir())
    if novo:
        if any(os.environ.get(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "JJ_REPO")):
            raise ValueError("Seleção externa de repositório ativa. Preserve o escopo da peça.")
        projeto.mkdir(parents=True, exist_ok=True)
        comando = ["jj", "git", "init", "--colocate"] if jj else ["git", "init", "-q", "-b", "main"]
        subprocess.run(comando, cwd=projeto, check=True)
    elif jj and not (projeto/".jj").is_dir():
        print("Pasta existente preservada. A opção --jj se aplica a projetos novos.")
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
    parser.add_argument("--jj", action="store_true", help="Usar Jujutsu em um projeto novo")
    args = parser.parse_args()
    print(preparar(LAB, args.nome, jj=args.jj))

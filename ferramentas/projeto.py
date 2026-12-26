"""Prepara somente o projeto indicado. Preserva instruções e arquivos locais."""
import argparse
import sys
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
    "236fa5e3a335fd7e0444eebe4f5bf13ca26e6242174a544659fefa8657b54c3e",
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


def preparar(raiz, nome, *, jj=False, objetivo=None, criterio=None, proxima=None, apenas_local=False):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", nome):
        raise ValueError("Use letras minúsculas, números e hífens entre palavras.")
    if bool(objetivo) != bool(criterio) or (proxima and not objetivo):
        raise ValueError("Informe o objetivo e o critério juntos.")
    for campo in (objetivo, criterio, proxima):
        if campo is not None and (not campo.strip() or len(campo)>500 or "<!--" in campo):
            raise ValueError("Use um resumo de até 500 caracteres por campo.")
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
                    atualizado = Path(tmp)/arquivo
                    atualizado.write_bytes((raiz/"ferramentas"/modelo).read_bytes())
                    atualizado.chmod(destino.stat().st_mode & 0o777)
                    if not destino.is_symlink() and destino.read_bytes() == anterior:
                        atualizado.replace(destino)
    runpy.run_path(str(Path(__file__).with_name("integracao_codex.py")))["configurar"](raiz, projeto)
    padrao = raiz/"resultados/gestao/novos-projetos.json"
    registro = projeto/"resultados/gestao/estado.json"
    if apenas_local and registro.exists():
        raise ValueError("Para pausar uma entrega existente use a ação local da gestão.")
    if objetivo or registro.exists() or (novo and padrao.exists() and not apenas_local):
        comando = [sys.executable,"-I",str(raiz/".agents/skills/gerir-projetos/scripts/gerir.py"),"iniciar"]
        if novo and not apenas_local:
            comando.append("--novo")
        if objetivo:
            comando.extend(["--objetivo="+objetivo,"--criterio="+criterio])
            if proxima:
                comando.append("--proxima="+proxima)
        r = subprocess.run(comando,cwd=projeto)
        if r.returncode==2:
            print("Gestão salva localmente. A próxima operação de gestão tentará sincronizar.")
        elif r.returncode:
            raise ValueError("Confira o registro de gestão acima antes de prosseguir.")
    return projeto


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nome")
    parser.add_argument("--jj", action="store_true", help="Usar Jujutsu em um projeto novo")
    parser.add_argument("--objetivo",help="Título da entrega inicial")
    parser.add_argument("--criterio",help="Resultado verificável solicitado")
    parser.add_argument("--proxima",help="Primeira ação concreta")
    parser.add_argument("--local",action="store_true",help="Criar projeto local sem herdar o quadro")
    args = parser.parse_args()
    pasta = preparar(LAB, args.nome, jj=args.jj, objetivo=args.objetivo, criterio=args.criterio,
                     proxima=args.proxima, apenas_local=args.local)
    print(f"Projeto pronto. Abra [{pasta.name}]({pasta}) em uma nova sessão do Codex para carregar "
          "as instruções e consultas desta peça. Se já estiver trabalhando nela, continue a sessão atual.")
    print(pasta)

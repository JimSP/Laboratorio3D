"""Empacota só a infraestrutura versionável. Não percorre projetos nem diretórios de usuário."""
from pathlib import Path
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NOMES = ("ferramentas/avaliar.py", "ferramentas/contexto.sh", "plugins/laboratorio3d/.mcp.json",
         "plugins/laboratorio3d/skills/contexto-tecnico/SKILL.md",
         "plugins/laboratorio3d/skills/contexto-tecnico/agents/openai.yaml",
         "codex-lab", "ferramentas/ambiente.sh", "ferramentas/sistema.sh",
         "ferramentas/integracao_codex.py", ".agents/plugins/marketplace.json", "docs/codex.md",
         "plugins/laboratorio3d/.codex-plugin/plugin.json", "plugins/laboratorio3d/hooks/hooks.json",
         "plugins/laboratorio3d/laboratorio.py", "plugins/laboratorio3d/skills/conduzir-laboratorio/SKILL.md",
         "plugins/laboratorio3d/skills/conduzir-laboratorio/agents/openai.yaml",
         ".agents/skills/geometria-3d/assets/secoes.png",
         ".agents/skills/geometria-3d/assets/formas.svg", ".github/workflows/ubuntu.yml", ".gitignore", ".graphifyignore", ".python-version", "pyproject.toml",
         "uv.lock", "README.md", "docs/guia-tecnico.md",
         "docs/varredura.png", "docs/ensaios.md", "docs/organizador.md", "docs/organizador.scad", "docs/parede.py", "docs/uso.py", "docs/conjunto.png",
         "docs/suporte-96.stl", "docs/suporte-medidas.jpg", "docs/paredes-e-consumo.png", "docs/preco-organizador.png",
         "docs/gaveta.jpg", "docs/camada.png", "docs/parede.png", "docs/trava.png", "docs/divisoria.png", "docs/suporte.png", "docs/encaixe.png", "docs/giro-porta.png", "docs/controles.png", "docs/atendimento.md", "docs/cobertura.md",
         "exemplo", "ferramentas/exemplo.py", "AGENTS.md", "setup.sh", "verificar.command",
         "ferramentas/links.swift", "ferramentas/Dockerfile", "ferramentas/bambu.sh", "ferramentas/scad.sh", "ferramentas/python-lab",
         "ferramentas/projeto.ignore", "ferramentas/projeto.md", "ferramentas/projeto.py",
         "ferramentas/empacotar.py", "ferramentas/cenarios_autonomia.py", "materiais/bambu-pla-basic-v3.json")
PADROES = (".agents/skills/validar-engenharia/references/artigos/*.xml",
           ".agents/skills/*/SKILL.md", ".agents/skills/*/agents/openai.yaml",
           ".agents/skills/*/references/*.md", ".agents/skills/*/scripts/*.py",
           ".agents/skills/*/scripts/*.mjs", ".agents/skills/*/assets/*.scad",
           ".agents/skills/*/assets/*.json", "src/laboratorio3d/*.py", "tests/test_*.py")


def neutro(item):
    item.uid = item.gid = item.mtime = 0
    item.uname = item.gname = ""
    return item


def empacotar():
    diretorio = ROOT/"dist"
    if diretorio.is_symlink():
        raise ValueError("Destino vinculado")
    diretorio.mkdir(exist_ok=True)
    destino = diretorio/"Laboratorio3D.tar.gz"
    arquivos = {ROOT/n for n in NOMES}
    for padrao in PADROES:
        arquivos.update(ROOT.glob(padrao))
    with tempfile.TemporaryDirectory(dir=diretorio) as tmp:
        pacote = Path(tmp)/destino.name
        with tarfile.open(pacote, "w:gz") as tar:
            for p in sorted(arquivos):
                if p.resolve() != p or not p.is_file():
                    raise ValueError(f"Entrada inválida em {p}")
                caminho = p.relative_to(ROOT)
                print(caminho)
                tar.add(p, arcname=str(Path("Laboratorio3D")/caminho), filter=neutro)
        with tarfile.open(pacote) as tar:
            for p in arquivos:
                item = tar.getmember(str(Path("Laboratorio3D")/p.relative_to(ROOT)))
                if not item.isfile() or tar.extractfile(item).read() != p.read_bytes():
                    raise ValueError(f"Erro na conferência de {p}")
        pacote.replace(destino)
    print(f"{len(arquivos)} arquivos em {destino}")


if __name__ == "__main__":
    empacotar()

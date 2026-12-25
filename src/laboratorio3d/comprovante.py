"""Rastreia a versão do relatório, dos modelos, dos requisitos e das evidências."""
from hashlib import file_digest
import json
from pathlib import Path


def local(nome):
    p = Path(nome)
    if (p.is_absolute() or not p.parts or p.parts[0] not in ("modelos","resultados","ensaios","dados")
            or p.resolve() != Path.cwd()/p or not p.is_file()):
        raise ValueError("Use um arquivo local do projeto ativo.")
    return p


def assinatura(nome):
    with local(nome).open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def modelos():
    return sorted(str(p) for p in Path("modelos").rglob("*") if p.is_file() and
                  p.suffix.lower() in {".stl",".3mf",".scad",".step",".stp",".obj",".blend",".fcstd"})


def verificar(fabricar=None):
    try:
        dados = json.loads(local("resultados/entrega/controle.json").read_text())
        arquivos = dados["arquivos"]
        if not {"resultados/entrega/relatorio.html","resultados/entrega/painel.png",
                dados["config"]}.issubset(arquivos) or not set(dados["modelos"]).issubset(arquivos):
            return "Restaure os arquivos da entrega visual."
        if dados["modelos"] != modelos():
            return "Revise a seleção de modelos após a mudança na pasta."
        for p,s in dados["arquivos"].items():
            if assinatura(p)!=s:
                return f"Regenere a comparação após a alteração de {p}."
        if fabricar is not None:
            if not dados["candidato"] or fabricar != dados["candidato"]:
                return "Selecione a revisão exata conferida para fabricação."
            if dados["pendencias"]:
                return "Resolva antes de fabricar — " + " · ".join(dados["pendencias"])
    except (ValueError,KeyError,TypeError,OSError):
        return "Gere novamente o relatório visual com os arquivos do projeto."
    return ""

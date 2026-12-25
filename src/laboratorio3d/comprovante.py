"""Rastreia a versão do relatório, dos modelos, dos requisitos e das evidências."""
from hashlib import file_digest, sha256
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


def fontes_uso():
    """Inventário local das entradas do projeto, inclusive inclusões e remoções."""
    raiz = Path("dados")
    if raiz.is_symlink():
        raise ValueError("Use dados locais do projeto.")
    fontes = {}
    for p in sorted(raiz.rglob("*")):
        if any(parte.startswith(".") for parte in p.parts):
            continue
        if p.is_symlink():
            raise ValueError("Use arquivos locais em dados.")
        if p.is_file():
            fontes[str(p)] = assinatura(p)
    return fontes


def resumo_uso(fontes):
    return sha256(json.dumps(fontes,sort_keys=True).encode()).hexdigest()


def verificar(fabricar=None, *, final=False):
    try:
        dados = json.loads(local("resultados/entrega/controle.json").read_text())
        if dados.get("uso_sha256") != resumo_uso(fontes_uso()):
            return "Confira os dados de uso e gere novamente o relatório da montagem."
        arquivos = dados["arquivos"]
        fase = "resultados/fluxo/estado.json"
        if {fase,"resultados/fluxo/plano.json"}-arquivos.keys():
            return "Gere a entrega pelo fluxo automático do Laboratório."
        fluxo = json.loads(local(fase).read_text())
        bateria = fluxo.get("solidos",{})
        if (not bateria or "resultados/fluxo/solidos/plano.json" not in arquivos or
                bateria["erros"] or bateria["concluidos"]!=bateria["previstos"] or
                set(bateria["pecas"])!=set(bateria["plano"]["modelos"])):
            return "Gere novamente a bateria completa por sólido."
        plano = bateria["plano"]
        if (json.loads(local("resultados/fluxo/solidos/plano.json").read_text())!=plano or
                any(arquivos.get(p)!=h for p,h in plano["modelos"].items())):
            return "Atualize a caracterização dos sólidos e suas condições de uso."
        if (fluxo["etapa"]!="concluída" or fluxo["erros"] or
                fluxo["previstos"]!=fluxo["concluidos"] or
                fluxo["previstos"] and not {"resultados/fluxo/limites.json",
                    "resultados/fluxo/paredes/resumo.json"}<=arquivos.keys()):
            return "Retome a grade de testes antes de concluir."
        if not {"resultados/entrega/relatorio.html","resultados/entrega/painel.png",
                dados["config"]}.issubset(arquivos) or not set(dados["modelos"]).issubset(arquivos):
            return "Restaure os arquivos da entrega visual."
        if dados["modelos"] != modelos():
            return "Revise a seleção de modelos após a mudança na pasta."
        for p,s in dados["arquivos"].items():
            if assinatura(p)!=s:
                return f"Regenere a comparação após a alteração de {p}."
        if final and dados.get("lacunas"):
            return "Complete a comparação antes de encerrar — " + " · ".join(dados["lacunas"])
        if fabricar is not None:
            if dados["pendencias"]:
                return "Resolva antes de fabricar — " + " · ".join(dados["pendencias"])
            if not dados["candidato"] or fabricar != dados["candidato"]:
                return "Selecione a revisão exata conferida para fabricação."
    except (ValueError,KeyError,TypeError,OSError):
        return "Gere novamente o relatório visual com os arquivos do projeto."
    return ""

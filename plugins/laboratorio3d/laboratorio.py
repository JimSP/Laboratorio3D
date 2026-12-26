"""Consultas locais do plugin e contexto para o Codex. Só biblioteca padrão."""
import fcntl
import json
from pathlib import Path
import re
import sys

ERROS = (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError)
NOME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def localizar(cwd):
    pasta = Path(cwd).resolve(strict=True)
    for p in (pasta, *pasta.parents):
        if (p.parent.name == "projetos" and NOME.fullmatch(p.name)
                and (p/"python-lab").is_symlink()
                and (p/"python-lab").resolve(strict=True) == p.parents[1]/"ferramentas/python-lab"
                and (p/"resultados").is_dir() and not (p/"resultados").is_symlink()):
            return p
    raise ValueError("Abra a sessão no projeto do Laboratorio3D.")


def ler(arquivo):
    if arquivo.resolve(strict=True) != arquivo or not arquivo.is_file():
        raise ValueError("Arquivo local inválido.")
    with arquivo.open("rb") as f:
        dados = f.read(4_000_001)
    if len(dados) > 4_000_000:
        raise ValueError("Consulte o relatório completo pelo fluxo local.")
    obj = json.loads(dados)
    if not isinstance(obj, dict):
        raise ValueError("Registro inválido.")
    return obj


def pasta_local(base, nome):
    p = base/nome
    if (not nome or Path(nome).is_absolute() or ".." in Path(nome).parts
            or p.resolve(strict=True) != p or not p.is_dir()):
        raise ValueError("Use o caminho relativo do resultado no projeto ativo.")
    return p


def travada(chave):
    if chave.resolve() != chave or not chave.is_file():
        return False
    with chave.open("rb") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def tarefas(projeto):
    base = projeto/"resultados/tarefas"
    if not base.exists():
        return []
    pasta_local(projeto/"resultados", "tarefas")
    lista = []
    for arq in sorted(base.rglob("estado.json")):
        nome = arq.parent.relative_to(base).as_posix()
        try:
            dados = ler(arq)
            estado = dados["estado"]
            if estado == "ativa" and not travada(arq.parent/"ativa"):
                estado = "interrompida"
            if estado not in ("ativa", "finalizada", "interrompida"):
                raise ValueError()
            lista.append(dict(ensaio=nome, estado=estado, codigo=dados.get("codigo")))
        except ERROS:
            lista.append(dict(ensaio=nome, estado="registro inválido"))
    return lista


TOOLS = {
    "consultar_material": "Ficha do PLA Basic com orientação, unidades e fonte no laboratório.",
    "consultar_tarefas": "Estado observado dos ensaios do projeto, inclusive interrupção do supervisor.",
    "consultar_fatiamento": "Objetivo, limites, casos, tempos, consumo, melhores e falhas do comparativo.",
    "consultar_campanha": "Respostas, inversões e contrastes entre fatores observados, progresso e decisão por cenário.",
}


def esquema(nome):
    props = {}
    if nome in ("consultar_campanha", "consultar_fatiamento"):
        props["pasta"] = dict(type="string", minLength=1, maxLength=512,
                              description="Pasta relativa a resultados, por exemplo lote.")
    return dict(type="object", properties=props, required=list(props), additionalProperties=False)


def consultar(projeto, nome, args):
    if (nome not in TOOLS or not isinstance(args, dict) or set(args) != set(esquema(nome)["required"])
            or not all(isinstance(v, str) and 0 < len(v) <= 512 for v in args.values())):
        raise ValueError("Confira a operação e os parâmetros.")
    if nome == "consultar_material":
        return ler(projeto.parents[1]/"materiais/bambu-pla-basic-v3.json")
    if nome == "consultar_tarefas":
        resposta = dict(tarefas=tarefas(projeto))
        dados = gestao(projeto)
        if dados:
            resposta["entrega"] = dados
        return resposta
    base = pasta_local(projeto/"resultados", args["pasta"])
    if nome == "consultar_fatiamento":
        r = ler(base/"comparacao.json")
        campos = ("processo", "tempo_estimado_s", "consumo_estimado_g", "aviso",
                  "excluido_por", "tempos_por_funcao_s", "suporte", "reutilizado")
        return dict(objetivo=r["objetivo"], limites=r["limites"], falhas=r["falhas"],
                    melhores=r["melhores"], casos=[{k: c[k] for k in campos if k in c} for c in r["casos"]])
    resumo = ler(base/"resumo.json")
    saida = dict(referencia=resumo["referencia"], cenarios={})
    for c, linha in resumo["cenarios"].items():
        dados = {k: linha[k] for k in ("previstos", "concluidos", "diferencas")}
        dados["casos"] = {nome: {k: caso[k] for k in ("estado", "valor", "motivo", "reutilizado") if k in caso}
                          for nome, caso in linha.get("casos", {}).items()}
        saida["cenarios"][c] = dados
    if "descobertas" in resumo:
        saida["descobertas"] = resumo["descobertas"]
    if (base/"decisao.json").exists():
        decisao = ler(base/"decisao.json")
        if decisao["estado"] == "executando" and not travada(base/".execucao"):
            decisao = dict(estado="interrompido")
        if "execucao" in resumo and decisao.get("execucao") != resumo["execucao"] and decisao.get("estado") in ("concluido","parcial"):
            decisao = dict(estado="desatualizada")
        saida["decisao"] = decisao
    return saida


def responder(req):
    metodo, p = req["method"], req.get("params", {})
    if metodo == "initialize":
        version = p.get("protocolVersion")
        if version not in ("2025-06-18", "2025-11-25"):
            version = "2025-06-18"
        return dict(protocolVersion=version, capabilities={"tools": {}},
                    serverInfo=dict(name="laboratorio3d", version="1.5.1"))
    if metodo == "ping":
        return {}
    if metodo == "tools/list":
        return dict(tools=[dict(name=k, description=v, inputSchema=esquema(k),
                                annotations=dict(readOnlyHint=True, openWorldHint=False))
                           for k, v in TOOLS.items()])
    if metodo == "tools/call":
        try:
            r = consultar(localizar(Path.cwd()), p["name"], p.get("arguments", {}))
            texto = json.dumps(r, ensure_ascii=False, allow_nan=False)
            if len(texto) > 100_000:
                raise ValueError()
            return dict(content=[dict(type="text", text=texto)], structuredContent=r)
        except ERROS:
            return dict(isError=True, content=[dict(type="text", text=(
                "Confira a pasta do projeto, o caminho relativo e o relatório pelo fluxo local."))])
    return None


def servidor():
    for linha in sys.stdin:
        out = {"jsonrpc": "2.0", "id": None}
        try:
            req = json.loads(linha)
            if (not isinstance(req, dict) or req.get("jsonrpc") != "2.0"
                    or not isinstance(req.get("params", {}), dict)):
                raise ValueError()
            if "id" not in req:
                continue
            out["id"] = req["id"]
            resposta = responder(req)
            if resposta is None:
                out["error"] = dict(code=-32601, message="Método desconhecido")
            else:
                out["result"] = resposta
        except json.JSONDecodeError:
            out["error"] = dict(code=-32700, message="JSON inválido")
        except ERROS:
            out["error"] = dict(code=-32600, message="Requisição inválida")
        print(json.dumps(out, allow_nan=False), flush=True)


def gestao(projeto):
    arquivo = projeto/"resultados/gestao/estado.json"
    if not arquivo.exists():
        return {}
    registro = ler(arquivo)
    itens = registro["itens"]
    return dict(ativa=[k for k,t in itens.items() if t["estado"]=="ativa"],
                abertas=sum(t["estado"] in ("fila","bloqueada","sem-acesso","sem-status") for t in itens.values()),
                depois=sum(t["estado"]=="depois" for t in itens.values()),
                sincronizar=bool(registro.get("aviso") or (registro.get("quadro") and
                    any(t["pendente"] for t in itens.values()))),
                revisar=registro.get("revisar", False))


def contexto():
    try:
        evento = json.load(sys.stdin)
        tipo = evento["hook_event_name"]
        cwd = Path(evento["cwd"]).resolve()
        raiz = (cwd/"ferramentas/projeto.py").is_file() and (cwd/".agents/skills/gerir-projetos/SKILL.md").is_file()
        if raiz:
            projeto = cwd
            lista = []
        else:
            projeto = localizar(cwd)
            lista = tarefas(projeto) if tipo == "SessionStart" else []
        dados = gestao(projeto)
    except ERROS:
        return
    if tipo == "Stop":
        pasta = projeto/"resultados/entrega"
        painel = pasta/"painel.png"
        relatorio = pasta/"relatorio.html"
        modelos = projeto/"modelos"
        falta_visual = (modelos.is_dir() and not modelos.is_symlink() and any(
            not painel.is_file() or not relatorio.is_file() or
            arq.stat().st_mtime_ns > min(painel.stat().st_mtime_ns,relatorio.stat().st_mtime_ns)
            for arq in modelos.rglob("*") if arq.is_file() and not arq.is_symlink()
            and arq.suffix.lower() in (".stl",".3mf",".scad",".step",".stp",".obj",".blend",".fcstd")))
        falta_fluxo = False
        if (pasta/"controle.json").exists() or (projeto/"resultados/fluxo").exists():
            try:
                controle = ler(pasta/"controle.json")
                estado = projeto/"resultados/fluxo/estado.json"
                import hashlib
                if estado.resolve()!=estado or not estado.is_file():
                    raise ValueError("Confira o fluxo local.")
                with estado.open("rb") as f:
                    digest = hashlib.sha256()
                    for bloco in iter(lambda:f.read(1024*1024),b""):
                        digest.update(bloco)
                    falta_fluxo = (controle.get("fluxo")!="concluída" or
                        digest.hexdigest()!=
                        controle["arquivos"]["resultados/fluxo/estado.json"])
            except ERROS:
                falta_fluxo = True
        if (dados.get("revisar") or falta_visual or falta_fluxo) and not evento.get("stop_hook_active"):
            visual = ("Retome o fluxo automático com relatorio.py --gerar e mostre o painel e o relatório com planejar-ensaios. "
                      if falta_visual or falta_fluxo else "")
            print(json.dumps(dict(decision="block", reason=visual+(
                "Confira o registro desta entrega com a skill gerir-projetos. Execute revisar --final "
                "para conclusão ou revisar para uma pausa. Retome o critério pendente que pertence ao pedido."))))
        else:
            print("{}")
        return
    if tipo in ("UserPromptSubmit", "SessionStart"):
        if raiz:
            print("Para um projeto novo, execute ferramentas/projeto.py com nome, --objetivo, --criterio e --proxima. "
                  "Mostre o link absoluto da pasta e o estado real do cartão. Oriente abrir a pasta em nova sessão "
                  "do Codex. Se a pessoa continuar aqui, trabalhe dentro da pasta criada e preserve a execução.")
        elif dados:
            print("Retome o cartão deste projeto e confira os processos e resultados já existentes antes de iniciar trabalho.")
    if tipo == "UserPromptSubmit":
        print("Em investigações, use planejar-ensaios para explorar os resultados antes de formular causas. "
              "Recupere os dados, compare alternativas em condições comuns e varie condições incertas. "
              "Reserve perguntas para fatos indispensáveis exclusivos do usuário. Relate avanços pelo efeito no produto. "
              "Consulte descobertas da campanha e teste as explicações que possam mudar a decisão. "
              "Para entregas em etapas use gerir-projetos, registre antes da execução, "
              "retome a prioridade após dúvidas e confira a cobertura ao concluir. "
              "Ao entregar uma peça ou ensaio use o guia visual de planejar-ensaios, "
              "confira as interfaces e apresente painel, curvas, tabela e relatório. "
              "Para recomendar impressão execute a revisão de fabricação da variante.")
    if dados:
        print(f"Ativas: {len(dados['ativa'])}. Abertas: {dados['abertas']}. Para depois: {dados['depois']}. "
              "Consulte retomar no escopo ativo." +
              (" Há sincronização pendente." if dados["sincronizar"] else ""))
    if lista:
        print("Ensaios no projeto ativo. " + ", ".join(
            f"{estado}: {sum(t['estado'] == estado for t in lista)}"
            for estado in sorted(set(t["estado"] for t in lista))) +
            ". Consulte consultar_tarefas e confira a evidência ligada à entrega antes de retomar.")


if __name__ == "__main__":
    if sys.argv[1:] == ["mcp"]:
        servidor()
    elif sys.argv[1:] == ["contexto"]:
        contexto()
    else:
        sys.exit("Use mcp ou contexto.")

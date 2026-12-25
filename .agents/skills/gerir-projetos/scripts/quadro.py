"""Espelho do GitHub Projects V2. Escrita só em rascunhos vinculados ao escopo."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

LAB = Path(__file__).resolve().parents[4]
TITULO = "Laboratório 3D"


class Pendencia(Exception):
    """A fila permanece no disco para a próxima sincronização."""


def gh(*args, dados=None):
    local = LAB/".cache/bin/gh"
    cli = local if local.is_file() else shutil.which("gh")
    if not cli:
        raise Pendencia("Execute o setup para disponibilizar gh.")
    try:
        r = subprocess.run([cli, *args], input=dados, capture_output=True, text=True, timeout=25,
                           env=dict(os.environ, GH_PROMPT_DISABLED="1", GH_HOST="github.com",
                                    GH_NO_UPDATE_NOTIFIER="1", GH_DEBUG=""))
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Pendencia("GitHub indisponível. Retome a fila quando houver conexão.") from exc
    if r.returncode:
        erro = r.stderr.lower()
        if "gh auth login" in erro or "401" in erro or "not logged" in erro:
            raise Pendencia("Autentique a conta com gh auth login --hostname github.com --scopes project.")
        if any(t in erro for t in ("scope", "permission", "forbidden", "403", "accessible by")):
            raise Pendencia("Confira acesso de escrita com gh auth refresh -h github.com -s project.")
        raise Pendencia("Falha ao consultar o GitHub. Confira conexão, conta e permissões.")
    return r.stdout


def api(query, **params):
    raw = gh("api", "graphql", "--input", "-", dados=json.dumps(dict(query=query, variables=params)))
    r = json.loads(raw)
    if r.get("errors") or not r.get("data"):
        raise Pendencia("O GitHub recusou a operação. Confira a conta e o acesso ao quadro.")
    return r["data"]


def conta():
    resposta = gh("api", "--include", "user", "--jq", ".login")
    scopes = next((v.partition(":")[2].strip() for v in resposta.splitlines()
                   if v.lower().startswith("x-oauth-scopes:")), "")
    if scopes and "project" not in {s.strip() for s in scopes.split(",")}:
        raise Pendencia("Autorize a escrita com gh auth refresh -h github.com -s project.")
    return api("query { viewer { login id } }")["viewer"]


def paginas(consulta):
    cursor = None
    while True:
        pagina = consulta(cursor)
        yield from pagina["nodes"]
        if not pagina["pageInfo"]["hasNextPage"]:
            break
        proximo = pagina["pageInfo"]["endCursor"]
        if not proximo or cursor == proximo:
            raise Pendencia("Paginação incompleta. Confira a resposta do GitHub.")
        cursor = proximo


PAGINA = "pageInfo{hasNextPage endCursor}"
DADOS = """id title number url public closed viewerCanUpdate owner{... on User{login}}
field(name:"Status"){... on ProjectV2SingleSelectField{id options{id name}}}"""


def verificar(q, login):
    if (not q or q["owner"].get("login") != login or q["public"] or q["closed"]
            or not q["viewerCanUpdate"]):
        raise Pendencia("Confirme um quadro pessoal privado, aberto e editável da conta autorizada.")
    campo = q.get("field") or {}
    opcoes = {v["name"].strip().casefold(): v["id"] for v in campo.get("options", [])}
    nomes = {"fila": ("todo", "to do", "a fazer"), "ativa": ("in progress", "em andamento"),
             "concluida": ("done", "concluído", "concluída")}
    ids = {k: next((opcoes[n] for n in lista if n in opcoes), None) for k, lista in nomes.items()}
    if not all(ids.values()):
        raise Pendencia("Confira o campo Status e suas opções de fila, andamento e conclusão.")
    ids["bloqueada"] = opcoes.get("blocked", ids["ativa"])
    ids["depois"] = ids["fila"]
    return dict(conta=login, id=q["id"], numero=q["number"], url=q["url"], campo=campo["id"], status=ids)


def preparar(numero=None, repo=None):
    dono = conta()
    login = dono["login"]
    if numero:
        q = api("query($n:Int!){viewer{projectV2(number:$n){"+DADOS+"}}}", n=numero)["viewer"]["projectV2"]
    else:
        def listar(cursor):
            return api("query($c:String){viewer{projectsV2(first:50,after:$c){nodes{id title number closed}"
                       + PAGINA + "}}}", c=cursor)["viewer"]["projectsV2"]
        encontrados = [x for x in paginas(listar) if x["title"] == TITULO and not x["closed"]]
        if len(encontrados) > 1:
            raise Pendencia("Há mais de um quadro com esse título. Identifique o número do quadro autorizado.")
        if encontrados:
            q = api("query($id:ID!){node(id:$id){...on ProjectV2{"+DADOS+"}}}", id=encontrados[0]["id"])["node"]
        else:
            q = api("mutation($d:ID!,$t:String!){createProjectV2(input:{ownerId:$d,title:$t}){projectV2{"
                    + DADOS + "}}}", d=dono["id"], t=TITULO)["createProjectV2"]["projectV2"]
    alvo = verificar(q, login)
    if repo:
        r = api("""query($o:String!,$r:String!){repository(owner:$o,name:$r){id viewerPermission}}""",
                o=login, r=repo)["repository"]
        if not r or r["viewerPermission"] != "ADMIN":
            raise Pendencia("Confira o repositório próprio autorizado para o vínculo.")
        def repos(c):
            return api("query($q:ID!,$c:String){node(id:$q){...on ProjectV2{repositories(first:50,after:$c)"
                       "{nodes{id}"+PAGINA+"}}}}", q=alvo["id"], c=c)["node"]["repositories"]
        if not any(i["id"] == r["id"] for i in paginas(repos)):
            api("""mutation($q:ID!,$r:ID!){linkProjectV2ToRepository(input:{projectId:$q,repositoryId:$r}){
                    repository{id}}}""", q=alvo["id"], r=r["id"])
            if not any(i["id"] == r["id"] for i in paginas(repos)):
                raise Pendencia("Vínculo com o repositório ainda sem confirmação.")
    return alvo


def cartoes(alvo):
    def pagina(c):
        r = api("""query($q:ID!,$c:String){viewer{login} node(id:$q){...on ProjectV2{""" + DADOS + """
            items(first:100,after:$c){nodes{id fullDatabaseId isArchived
              content{__typename ...on DraftIssue{id title body} ...on Issue{id title} ...on PullRequest{id title}}
              status:fieldValueByName(name:"Status"){...on ProjectV2ItemFieldSingleSelectValue{optionId}}}
            pageInfo{hasNextPage endCursor}}}}}""", q=alvo["id"], c=c)
        if r["viewer"]["login"] != alvo["conta"]:
            raise Pendencia("A conta ativa mudou. Retome com a conta vinculada.")
        alvo.update(verificar(r["node"], alvo["conta"]))
        return r["node"]["items"]
    return list(paginas(pagina))


def criar(q, titulo, corpo):
    return api("""mutation($q:ID!,$t:String!,$b:String!){
        addProjectV2DraftIssue(input:{projectId:$q,title:$t,body:$b}){
        projectItem{id fullDatabaseId content{...on DraftIssue{id title body}}}}}""",
        q=q["id"], t=titulo, b=corpo)["addProjectV2DraftIssue"]["projectItem"]


def atualizar(item, corpo):
    api("""mutation($i:ID!,$b:String!){updateProjectV2DraftIssue(input:{draftIssueId:$i,body:$b}){
         draftIssue{id}}}""", i=item["content"]["id"], b=corpo)


def mover(q, item, status):
    api("""mutation($q:ID!,$i:ID!,$f:ID!,$s:String!){updateProjectV2ItemFieldValue(
         input:{projectId:$q,itemId:$i,fieldId:$f,value:{singleSelectOptionId:$s}}){
         projectV2Item{id}}}""", q=q["id"], i=item["id"], f=q["campo"], s=status)


def espelhar(q, escopo, tarefas, itens):
    """A raiz acompanha o quadro inteiro. Na peça ficam só os próprios cartões."""
    geridas = {k: v for k, v in tarefas.items() if not v.get("externa")}
    donos = {v["item"]: k for k, v in geridas.items() if v.get("item")}
    externos = {}
    estados = {q["status"][k]:k for k in ("depois", "bloqueada", "fila", "ativa", "concluida")}
    for i in itens:
        conteudo = i.get("content") or {}
        corpo = conteudo.get("body") or ""
        atual = (i.get("status") or {}).get("optionId")
        titulo = conteudo.get("title") or "Cartão sem conteúdo acessível"
        if i["id"] in donos:
            t = geridas[donos[i["id"]]]
            t["observado"] = dict(titulo=titulo, status=atual, arquivado=i["isArchived"])
            continue
        if escopo != "infraestrutura" and f"<!-- laboratorio3d:{escopo}:" not in corpo:
            continue
        numero = str(i["fullDatabaseId"])
        chave = "gh-"+numero
        if chave in geridas or chave in externos:
            raise Pendencia("Identificador duplicado no espelho do quadro: "+chave)
        estado = "arquivada" if i["isArchived"] else estados.get(atual,"sem-status")
        if not conteudo.get("id") and not i["isArchived"]:
            estado = "sem-acesso"
        url = q["url"]+"?pane=issue&itemId="+numero
        externos[chave] = dict(externa=True, item=i["id"], titulo=titulo, estado=estado,
            proxima="Consultar o cartão no quadro", url=url, status=atual,
            pendente=False, depende=[], historico=[],
            vinculavel=conteudo.get("__typename")=="DraftIssue" and "<!-- laboratorio3d:" not in corpo
                       and estado in ("fila","ativa","bloqueada"))
    for chave in list(tarefas):
        if tarefas[chave].get("externa"):
            del tarefas[chave]
    tarefas.update(externos)


def conciliar(q, escopo, tarefas, salvar):
    """Releitura por marcador recupera criação e edição com resposta perdida."""
    itens = cartoes(q)
    espelhar(q, escopo, tarefas, itens)
    confirmacoes = {}
    conflitos = []
    for chave, t in tarefas.items():
        if t.get("externa"):
            continue
        marca = f"<!-- laboratorio3d:{escopo}:{chave} -->"
        fim = "<!-- fim laboratorio3d -->"
        encontrados = [i for i in itens if marca in ((i.get("content") or {}).get("body") or "")]
        if t.get("vinculando") and not encontrados:
            candidatos = [i for i in itens if i["id"] == t["item"]]
            if len(candidatos) == 1:
                item = candidatos[0]
                c = item.get("content") or {}
                if (c.get("__typename") == "DraftIssue" and c.get("title") == t["titulo"]
                        and "<!-- laboratorio3d:" not in (c.get("body") or "")):
                    encontrados = [item]
        if (len(encontrados) > 1 or (t.get("item") and not encontrados)
                or (encontrados and (encontrados[0]["isArchived"] or
                    t.get("item", encontrados[0]["id"]) != encontrados[0]["id"]))):
            conflitos.append(chave)
            continue
        if encontrados:
            # O título é editável no Projects. O ID e o marcador identificam a tarefa.
            titulo = encontrados[0]["content"].get("title")
            if not titulo or "<!--" in titulo or len(titulo.splitlines()) != 1:
                conflitos.append(chave)
                continue
            t["titulo"] = titulo
        deps = ", ".join(t["depende"]) or "independente"
        historico = "\n".join("- "+x for x in t["historico"])
        alvo = (f"{marca}\n**{t['titulo']}** · {t['estado']}\n\n"
                f"**Critério** {t['criterio']}\n\n**Dependências** {deps}\n\n"
                f"**Próxima ação** {t['proxima']}\n\n**Histórico e evidências**\n{historico}\n{fim}")
        status = q["status"][t["estado"]]
        if encontrados:
            item = encontrados[0]
            original = item["content"]["body"] or ""
            antes, _, resto = original.partition(marca)
            novo_vinculo = t.get("vinculando") and marca not in original
            if novo_vinculo:
                antes = original + "\n\n"
            bloco, separador, depois = resto.partition(fim)
            atual = marca + bloco + separador
            if ((not novo_vinculo and original.count(marca) != 1) or (not separador and bloco.strip())
                    or atual not in (marca, alvo, t.get("bloco"), t.get("enviando"))
                    or (atual == marca and t.get("bloco"))):
                conflitos.append(chave)
                continue
            corpo = antes + alvo + depois
            anterior = (item.get("status") or {}).get("optionId")
            if "status" in t and anterior not in (t["status"], status, t.get("movendo", t["status"])):
                conflitos.append(chave)
                continue
            if original != corpo:
                t["enviando"] = alvo
                salvar()
                atualizar(item, corpo)
        else:
            corpo = alvo
            t["enviando"] = alvo
            salvar()
            item = criar(q, t["titulo"], corpo)
            anterior = None
        t.update(item=item["id"], enviando=alvo, movendo=status)
        salvar()
        if anterior != status:
            mover(q, item, status)
        confirmacoes[item["id"]] = chave, corpo, status

    # A listagem pode demorar a incluir um cartão recém-gravado. Repita só a leitura.
    for espera in (0, 0.5, 1.5):
        if not confirmacoes:
            break
        if espera:
            time.sleep(espera)
        itens = cartoes(q)
        for item in itens:
            if item["id"] not in confirmacoes:
                continue
            chave, corpo, status = confirmacoes[item["id"]]
            if ((item.get("content") or {}).get("body") != corpo or item["isArchived"]
                    or item["content"].get("title") != tarefas[chave]["titulo"]
                    or (item.get("status") or {}).get("optionId") != status):
                continue
            del confirmacoes[item["id"]]
            t = tarefas[chave]
            t.pop("vinculando",None)
            t.update(bloco=t.pop("enviando"), status=t.pop("movendo"), pendente=False,
                     url=q["url"]+"?pane=issue&itemId="+str(item["fullDatabaseId"]))
    espelhar(q, escopo, tarefas, itens)
    conflitos += [v[0] for v in confirmacoes.values()]
    for chave in conflitos:
        tarefas[chave]["pendente"] = True
    salvar()
    if conflitos:
        raise Pendencia("Confira alterações remotas ou cartões ausentes/duplicados em " + ", ".join(conflitos))

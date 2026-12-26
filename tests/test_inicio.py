"""Abertura e retomada pelo preparador real, com Projects de controle sem rede."""
import json
from pathlib import Path
import subprocess
import sys

from test_codex import lab
from test_gestao import dados

GESTAO = ".agents/skills/gerir-projetos/scripts/gerir.py"
CRIAR = "ferramentas/projeto.py"
OBJETIVO = ["--objetivo","Reduzir massa","--criterio","Montagem preservada","--proxima","Conferir apoios"]


def executar(raiz, *args, codigo=0):
    r = subprocess.run([sys.executable, "-I", *args], cwd=raiz, capture_output=True, text=True)
    assert r.returncode==codigo, r.stdout+r.stderr
    return r.stdout


def estado(raiz):
    return json.loads((raiz/"resultados/gestao/estado.json").read_text())


def configurar(lab):
    cli = lab/".cache/bin/gh"
    cli.parent.mkdir(parents=True,exist_ok=True)
    cli.write_text(f"#!{sys.executable}\n" + """
import sys, json
from pathlib import Path
d = Path(__file__).parent
if (d/"offline").exists():
    sys.exit(1)
if "--include" in sys.argv:
    print("X-OAuth-Scopes: project")
    sys.exit()
s = json.load(sys.stdin)
query, v = s["query"], s["variables"]
q = json.loads((d/"quadro").read_text())
p = d/"cartoes"
itens = json.loads(p.read_text()) if p.exists() else []
if "projectV2(number" in query:
    r = dict(viewer=dict(projectV2=q))
elif "items(first" in query:
    q["items"] = dict(nodes=itens,pageInfo=dict(hasNextPage=False))
    r = dict(viewer=dict(login="pessoa"),node=q)
elif "addProjectV2DraftIssue" in query:
    n = len(itens)+1
    item = dict(id=str(n),fullDatabaseId=n,isArchived=False, status=None,
                content=dict(id="d"+str(n),__typename="DraftIssue",title=v["t"],body=v["b"]))
    itens.append(item)
    r = dict(addProjectV2DraftIssue=dict(projectItem=item))
elif "updateProjectV2ItemFieldValue" in query:
    itens[int(v["i"])-1]["status"] = dict(optionId=v["s"])
    r = dict(ok=True)
elif "viewer { login id" in query:
    r = dict(viewer=dict(login="pessoa",id="p"))
else:
    raise ValueError(query)
p.write_text(json.dumps(itens))
print(json.dumps(dict(data=r)))
""")
    cli.chmod(0o700)
    (cli.parent/"quadro").write_text(json.dumps(dados()))
    executar(lab,GESTAO,"conectar","--numero","4","--novos-projetos")
    return cli.parent


def test_inicio_automatico(lab):
    api = configurar(lab)
    saida = executar(lab,CRIAR,"base",*OBJETIVO)
    p = lab/"projetos/base"
    assert (p/".git").is_dir() and "itemId=1" in saida
    a = estado(p)
    assert a["itens"]["entrega"]["estado"]=="ativa" and not a["itens"]["entrega"]["pendente"]
    assert a["itens"]["entrega"]["proxima"]=="Conferir apoios"
    assert a["quadro"]==estado(lab)["quadro"]
    executar(lab,CRIAR,"base",*OBJETIVO)
    assert estado(p)==a
    retomada = executar(p,GESTAO,"retomar")
    assert "Montagem preservada" in retomada and "Conferir apoios" in retomada
    executar(lab,CRIAR,"outra",*OBJETIVO)
    outra = estado(lab/"projetos/outra")
    assert outra["escopo"]!=a["escopo"] and len(outra["itens"])==1
    assert "itemId=2" in outra["itens"]["entrega"]["url"]
    executar(lab,CRIAR,"isolada","--local",*OBJETIVO)
    assert "quadro" not in estado(lab/"projetos/isolada")
    executar(lab,GESTAO,"desativar-padrao")
    executar(lab,CRIAR,"nova",*OBJETIVO)
    assert "quadro" not in estado(lab/"projetos/nova")
    assert len(json.loads((api/"cartoes").read_text()))==2


def test_continuidade_do_projeto(lab):
    executar(lab,CRIAR,"anterior",*OBJETIVO)
    api = configurar(lab)
    executar(lab,CRIAR,"anterior")
    assert "quadro" not in estado(lab/"projetos/anterior")
    (api/"offline").touch()
    assert "salva localmente" in executar(lab,CRIAR,"encaixe",*OBJETIVO)
    p = lab/"projetos/encaixe"
    assert estado(p)["aviso"] and estado(p)["itens"]["entrega"]["pendente"]
    (api/"offline").unlink()
    (api/"quadro").write_text(json.dumps(dict(dados(),public=True)))
    executar(p,GESTAO,"retomar",codigo=2)
    assert not json.loads((api/"cartoes").read_text())
    (api/"quadro").write_text(json.dumps(dados()))
    executar(p,GESTAO,"retomar")
    assert "aviso" not in estado(p) and len(json.loads((api/"cartoes").read_text()))==1
    executar(p,GESTAO,"local")
    executar(lab,CRIAR,"encaixe",*OBJETIVO)
    assert estado(p)["pausado"]
    executar(lab,CRIAR,"vazia")
    assert estado(lab/"projetos/vazia")["quadro"]["numero"]==4
    assert len(json.loads((api/"cartoes").read_text()))==1


def test_abertura_no_codex(lab):
    out = executar(lab,CRIAR,"suporte",*OBJETIVO)
    p = lab/"projetos/suporte"
    assert f"[suporte]({p})" in out and "nova sessão" in out
    def evento(pasta,tipo):
        return subprocess.check_output([sys.executable,"-I",lab/"plugins/laboratorio3d/laboratorio.py",
            "contexto"],input=json.dumps(dict(cwd=str(pasta),hook_event_name=tipo)),text=True)
    raiz = evento(lab,"UserPromptSubmit")
    assert "--criterio" in raiz and "nova sessão" in raiz
    assert "condições comuns" in raiz
    assert "Retome o cartão" in evento(p,"SessionStart")
    assert "nova sessão" not in evento(p,"UserPromptSubmit")
    pausa = json.loads(evento(p,"Stop"))
    assert pausa["decision"]=="block" and "relatorio.py" not in pausa["reason"]

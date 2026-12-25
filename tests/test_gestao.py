"""Projetos isolados, API substituída e falhas recuperáveis."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT/".agents/skills/gerir-projetos/scripts"
sys.path.insert(0, str(SCRIPTS))
import gerir
import quadro


@pytest.fixture
def projeto(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(gerir, "LAB", tmp_path)
    def rodar(*args):
        monkeypatch.setattr(sys, "argv", ["gerir", *args])
        return gerir.executar(gerir.argumentos())
    return rodar


def test_permissoes(monkeypatch):
    monkeypatch.setattr(quadro, "gh", lambda *args: "X-OAuth-Scopes: read:project, repo\n")
    with pytest.raises(quadro.Pendencia, match="auth refresh"):
        quadro.conta()
    for invalido in ({"public":True}, {"viewerCanUpdate":False}, {"closed":True},
                     {"owner":{"login":"outra"}}):
        with pytest.raises(quadro.Pendencia):
            quadro.verificar(dict(dados(), **invalido), "pessoa")


def dados():
    opcoes = [dict(id=str(i), name=n) for i,n in enumerate(("Todo", "In Progress", "Done"))]
    return dict(owner=dict(login="pessoa"), number=4, id="q", url="https://github.com/users/pessoa/projects/4",
                public=False, closed=False, viewerCanUpdate=True, field=dict(id="s", options=opcoes))


def test_criacao_e_reuso(monkeypatch):
    eventos, quadros, repos = [], [], []
    def pagina(registros):
        return dict(nodes=list(registros), pageInfo=dict(hasNextPage=False))
    def api(query, **kw):
        if "projectsV2(" in query:
            return dict(viewer=dict(projectsV2=pagina(quadros)))
        if "createProjectV2" in query:
            eventos.append("criar")
            quadros.append(dict(dados(), title=kw["t"]))
            return dict(createProjectV2=dict(projectV2=quadros[0]))
        if "linkProjectV2ToRepository" in query:
            eventos.append("vincular")
            repos.append(dict(id="r"))
            return {}
        if "repository(owner" in query:
            assert kw["o"] == "pessoa"
            return dict(repository=dict(id="r", viewerPermission="ADMIN"))
        if "repositories(" in query:
            return dict(node=dict(repositories=pagina(repos)))
        assert kw["id"] == "q"
        return dict(node=quadros[0])
    monkeypatch.setattr(quadro, "api", api)
    monkeypatch.setattr(quadro, "conta", lambda: dict(login="pessoa", id="p"))
    a = quadro.preparar(repo="laboratorio")
    assert a == quadro.preparar(repo="laboratorio") and eventos == ["criar","vincular"]
    quadros.append(quadros[0])
    with pytest.raises(quadro.Pendencia, match="mais de um"):
        quadro.preparar()


def test_sincronizacao(projeto, monkeypatch):
    itens = []
    def criar(q, titulo, corpo):
        i = dict(id="id", fullDatabaseId=12, isArchived=False, status=None,
                 content=dict(id="rascunho", title=titulo, body=corpo))
        itens.append(i)
        raise quadro.Pendencia("Conexão interrompida depois da criação")
    monkeypatch.setattr(quadro,"preparar", lambda *args: quadro.verificar(dados(), "pessoa"))
    monkeypatch.setattr(quadro,"cartoes",lambda q:list(itens))
    monkeypatch.setattr(quadro,"criar", criar)
    monkeypatch.setattr(quadro,"mover", lambda q,i,s:i.update(status=dict(optionId=s)))
    monkeypatch.setattr(quadro,"atualizar",lambda i,b:i["content"].update(body=b))
    assert projeto("registrar","asa","Asa","--criterio","Massa menor","--proxima","Comparar") == 0
    assert projeto("conectar") == 2
    assert projeto("retomar") == 0
    item, = itens
    assert item["status"]["optionId"] == "0"
    item["content"]["body"] += "\nNota humana"
    assert projeto("avancar","asa","Fatiada","--proxima","Medir") == 0
    assert item["status"]["optionId"] == "1"
    assert item["content"]["body"].endswith("Nota humana")
    Path("ensaio.txt").write_text("redução de 1 g")
    assert projeto("concluir","asa","Redução medida","--evidencia","ensaio.txt") == 0
    assert item["status"]["optionId"] == "2"
    assert "ensaio.txt" not in item["content"]["body"]
    assert projeto("revisar","--final") == 0
    item["status"]["optionId"] = "1"
    assert projeto("retomar") == 2 and item["status"]["optionId"] == "1"
    item["status"]["optionId"] = "2"
    item["content"]["body"] = item["content"]["body"].replace("Fatiada","Revisão humana")
    assert projeto("sincronizar") == 2 and "Revisão humana" in item["content"]["body"]


def test_criterios_e_dependencias(projeto):
    assert projeto("revisar","--final") == 1
    projeto("registrar","base","Base","--criterio","Montagem","--proxima","Calcular")
    projeto("registrar","guia","Guia","--criterio","Encaixe","--proxima","Ajustar","--depende","base")
    with pytest.raises(ValueError, match="dependências"):
        projeto("avancar","guia","Teste","--proxima","Ajustar")
    projeto("avancar","base","Geometria","--proxima","Medir")
    with pytest.raises(ValueError, match="arquivo"):
        projeto("concluir","base","ok","--evidencia","inexistente")
    Path("local").write_text("evidência")
    projeto("concluir","base","Verificada","--evidencia","local")
    assert projeto("revisar","--final") == 1
    projeto("avancar","guia","Ajuste","--proxima","Conferir")
    projeto("concluir","guia","Ajustada","--evidencia","local")
    assert projeto("revisar","--final") == 0
    Path("local").write_text("dado alterado")
    assert projeto("revisar","--final") == 1
    projeto("reabrir","base","Mudou","--proxima","Recalcular")
    assert "guia (dependência reaberta)" in gerir.revisar(json.loads(gerir.ARQUIVO.read_text()))


def test_paginacao_e_conta(monkeypatch):
    def api(query, **kw):
        pagina = 1 if kw["c"] is None else 2
        itens = dict(nodes=[dict(content=dict(id=pagina))],
                     pageInfo=dict(hasNextPage=pagina == 1, endCursor="fim"))
        return dict(viewer=dict(login="pessoa"), node=dict(dados(), items=itens))
    monkeypatch.setattr(quadro,"api",api)
    q = quadro.verificar(dados(),"pessoa")
    assert len(quadro.cartoes(q)) == 2
    with pytest.raises(quadro.Pendencia, match="conta ativa"):
        quadro.cartoes(dict(q,conta="outra"))

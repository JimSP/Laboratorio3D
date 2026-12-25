"""Inventário completo, vínculo e isolamento do Projects."""
from test_gestao import dados, projeto, gerir, quadro
import json
import pytest


def test_quadro_inteiro(projeto, monkeypatch):
    def item(num, tipo, estado):
        return dict(id=str(num),fullDatabaseId=num,isArchived=False,
                    content=dict(__typename=tipo,id="c"+str(num),title="Título",body="Nota inicial"),
                    status=dict(optionId=estado))
    itens = [item(11,"DraftIssue","0"),item(12,"Issue","1"),item(13,"PullRequest","2")]
    monkeypatch.setattr(quadro,"preparar",lambda *args:quadro.verificar(dados(),"pessoa"))
    monkeypatch.setattr(quadro,"cartoes",lambda q:list(itens))
    monkeypatch.setattr(quadro,"criar",lambda *args:pytest.fail("Criou duplicata"))
    monkeypatch.setattr(quadro,"atualizar",lambda i,b:i["content"].update(body=b))
    monkeypatch.setattr(quadro,"mover",lambda q,i,s:i.update(status=dict(optionId=s)))
    estado = lambda: json.loads(gerir.ARQUIVO.read_text())["itens"]
    assert projeto("conectar")==0
    assert len(estado())==3 and projeto("revisar","--final")==1
    assert all(i["content"]["body"]=="Nota inicial" for i in itens)
    with pytest.raises(ValueError):
        projeto("vincular","gh-12","--criterio","conferir","--proxima","medir")
    assert projeto("vincular","gh-11","--criterio","conferir","--proxima","medir")==0
    assert projeto("avancar","gh-11","medição","--proxima","concluir")==0
    assert projeto("concluir","gh-11","feito","--evidencia","https://example.org/prova")==0
    assert projeto("revisar","--final")==1
    itens[0]["content"]["title"]="Gestão 1/6 · Título"
    assert projeto("retomar")==0
    assert estado()["gh-11"]["titulo"]==itens[0]["content"]["title"]
    assert "**Gestão 1/6 · Título**" in itens[0]["content"]["body"]
    itens[1]["status"]["optionId"]="2"
    itens[1]["content"]["title"]="Revisado"
    assert projeto("revisar","--final")==0
    assert estado()["gh-12"]["titulo"]=="Revisado"
    assert len(estado())==3 and itens[0]["content"]["body"].startswith("Nota inicial")
    assert itens[0]["content"]["body"].count("<!-- laboratorio3d:")==1
    itens[2]["status"]=None
    assert projeto("revisar","--final")==1
    itens[2]["isArchived"]=True
    assert projeto("revisar","--final")==0
    itens.pop()
    assert projeto("retomar")==0 and len(estado())==2
    itens.append(dict(id="14",fullDatabaseId=14,isArchived=False,content=None,status=None))
    assert projeto("revisar","--final")==1
    assert estado()["gh-14"]["estado"]=="sem-acesso"
    def offline(q):
        raise quadro.Pendencia("offline")
    monkeypatch.setattr(quadro,"cartoes",offline)
    assert projeto("retomar")==2 and len(estado())==3


def test_isolamento_do_espelho():
    q=quadro.verificar(dados(),"pessoa")
    itens={}
    def cartao(n, escopo):
        return dict(id=n,fullDatabaseId=n,content=dict(id=n,title=n,
                    body=f"<!-- laboratorio3d:{escopo}:verificar -->"),isArchived=False)
    quadro.espelhar(q,"peca-a",itens,[cartao("1","peca-a"),cartao("2","peca-b")])
    assert list(itens)==["gh-1"]
    assert not itens["gh-1"]["vinculavel"]

from datetime import date
import json
from pathlib import Path
from urllib.error import HTTPError

import numpy as np
import pytest

from laboratorio3d import campanha, kit, perfil
from laboratorio3d.estrutura import tracao

SKILLS = Path(__file__).resolve().parents[1]/".agents/skills"


@pytest.fixture(autouse=True)
def local(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    for nome in ("precificacao-3d","fatiamento-fdm","projetos-3mf"):
        monkeypatch.syspath_prepend(str(SKILLS/nome/"scripts"))


def test_retomada_restricoes_e_empates():
    eventos=[]
    def motor(c,v,p):
        eventos.append(v)
        if len(eventos)==2:
            raise KeyboardInterrupt
        return dict(alcance=v,estabilidade=c-v)
    def rodar(limite):
        return campanha.decidir("resultados/lote",{"a":3,"b":1},{"x":1,"y":1,"z":2},"x","v1",
                                 motor,"alcance",{"estabilidade":(limite,None)})
    with pytest.raises(KeyboardInterrupt):
        rodar(0)
    r=rodar(0)["cenarios"]
    assert len(eventos)==7
    assert r["a"]["vencedores"]==["z"] and r["b"]["vencedores"]==["x","y"]
    assert rodar(5)["cenarios"]["a"]["vencedores"]==[] and len(eventos)==7


def test_kit(tmp_path):
    a=dict(pos=[0,0,0],tam=[32,20,3],texto="X",profundidade=.4)
    b=dict(pos=[0,0,3],tam=[20,10,2])
    assert kit.conferir([a,b])==[(1,2)]
    gravada=kit.modelo(a)
    assert gravada.is_volume and gravada.volume<32*20*3
    assert kit.modelo(dict(b,tam=[15,10,2])).volume==300
    with pytest.raises(ValueError):
        kit.exportar([a,b],tmp_path/"sobreposto",[[0,0],[0,0]])


def test_cascas_com_rotacao():
    from deposito import Trecho
    ts=[Trecho([10-i-.5,20,1],[10-i-.5,40,1],1,"Wall",1,1,1) for i in range(4)]
    r=tracao(ts,[10,20],(10,2),2,2000,.0,2,90)
    assert np.allclose(r["espessura_mm"],1)
    assert r["fem_mm"]==pytest.approx(r["barra_mm"],rel=.01)


def test_secao():
    assert perfil.vortices(0,.31)==[0,0,0]
    assert perfil.vortices(4,.31)[0]==pytest.approx(2*np.pi*np.sin(np.radians(4)))
    perfil.gerar("caso",1000,4,.31)
    assert "CofR (0.31" in Path("caso/system/controlDict").read_text()


def test_tarifas_renovacao_e_repasse():
    import vendas
    conta=dict(client_id="teste",client_secret="local",access_token="inativo",expires=0,
               refresh_token="r0",user_id="123")
    renovacoes=[]
    def enviar(url,campos=None,token=None):
        if url.endswith("oauth/token"):
            assert campos["refresh_token"]=="r"+str(len(renovacoes))
            renovacoes.append(1)
            return json.dumps(dict(user_id=123,expires_in=3600,access_token=str(len(renovacoes)),
                                   refresh_token="r"+str(len(renovacoes))))
        if token=="1":
            raise HTTPError(url,401,"",{},None)
        if "shipping_options" in url:
            return json.dumps(dict(coverage=dict(all_country=dict(currency_id="BRL",list_cost=12,billable_weight=500))))
        assert "billable_weight=500" in url
        return json.dumps(dict(listing_type_id="gold_special",currency_id="BRL",
                               sale_fee_amount=18,listing_fee_amount=0))
    s=vendas.Sessao(conta.copy,conta.update,enviar)
    pedido=dict(origem="12345678",categoria="MLB1",plano="gold_special",logistica="drop_off",
                altura=10,largura=10,comprimento=20,gramas=400,preco=150)
    c=vendas.cotar(s,pedido)
    assert conta["access_token"]=="2" and c["frete"]==1200
    dados=json.loads((SKILLS/"precificacao-3d/assets/exemplo.json").read_text())
    dados["canais"]["MLB"]=dados["canais"].pop("exemplo")
    ext=dict(c,recebido=11700,retido=200,ajustes=0,moeda="BRL")
    assert vendas.conciliar(dados,None,"MLB",c,ext)["diferenca"]==-100
    with pytest.raises(ValueError):
        vendas.conciliar(dados,None,"MLB",c,ext,data_venda=date(2020,1,1))

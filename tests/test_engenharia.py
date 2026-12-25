"""Controles geométricos, mecânicos e de recuperação de campanhas."""
import importlib.metadata
import json
import math
from pathlib import Path

import numpy as np
import pytest

SKILLS = Path(__file__).resolve().parents[1]/".agents/skills"


@pytest.fixture(autouse=True)
def projeto(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    for nome in ("validar-engenharia","planejar-ensaios","fatiamento-fdm"):
        monkeypatch.syspath_prepend(str(SKILLS/nome/"scripts"))


def test_deposito_e_inercia():
    from deposito import ler, propriedades
    g = """G90
M83
G1 X5 Y8 Z1
; CHANGE_LAYER
; LAYER_HEIGHT: 1
; LINE_WIDTH: 1
; FEATURE: Support
G1 X7 E8
; FEATURE: Prime tower
G1 X8 E8
; FEATURE: Inner wall
G1 E-2
G1 X12 E4
G1 X20 E8
M82
G92 E0
G1 X30 E10
; FEATURE: Custom
G1 X100 E100"""
    linhas = ler(g.splitlines())
    # Dois primeiros milímetros após retração só recuperam o filamento.
    matriz = [[0,-1,0,8],[1,0,0,-10],[0,0,1,0],[0,0,0,1]]
    r = propriedades(linhas,2,1,matriz)
    m = 20*math.pi/1000
    assert r["trechos_excluidos"] == 2
    assert r["massa_g"] == pytest.approx(m)
    assert r["cg_mm"] == pytest.approx([0,10,.5])
    np.testing.assert_allclose(r["inercia_cg_g_mm2"],np.diag([1,0,1])*m*20**2/12,atol=1e-10)
    with pytest.raises(ValueError):
        propriedades(linhas,2,1,2*np.eye(4))
    arco = ler("M83\nG1 X5 Z1\n; CHANGE_LAYER\n; LAYER_HEIGHT: 1\n; FEATURE: Outer wall\nG3 I-5 E10".splitlines())
    anel = propriedades(arco,2,1)
    assert anel["cg_mm"] == pytest.approx([0,0,.5])
    assert anel["inercia_cg_g_mm2"][2][2] == pytest.approx(10*math.pi*25/1000,rel=.0003)


@pytest.mark.parametrize("apoio_esq,apoio_dir", [(1,1),(1,0),(0,1),(0,0)])
def test_pontas(apoio_esq,apoio_dir):
    from deposito import ler,pontes
    g = "M83\n; CHANGE_LAYER\n; LINE_WIDTH: 1\n; LAYER_HEIGHT: 1\n; FEATURE: Inner wall\n"
    for x,existe in [(0,apoio_esq),(10,apoio_dir)]:
        if existe:
            g += f"G1 X{x} Y0 Z1\nG1 Y4 E1\n"
    g += "; CHANGE_LAYER\n; FEATURE: Bridge\nG1 X0 Y2 Z2\nG1 X10 E2"
    trecho, = pontes(ler(g.splitlines()))
    assert (trecho["apoio_inicio"],trecho["apoio_fim"]) == (apoio_esq,apoio_dir)
    assert trecho["maior_vao_mm"] == pytest.approx(10-.5*(apoio_esq+apoio_dir))


def test_canais():
    from deposito import Trecho, passagem
    # Duto X, área de 4 mm². Barreira em x=3, longe das duas bocas.
    limites = (0,0,0,10,2,2)
    linhas = [Trecho([0,-1,1],[10,-1,1],1,"Wall",1,1,1)]
    assert passagem(linhas,"X",limites)["sem_intrusao"]
    for z in (1,2):
        linhas.append(Trecho([3,-1,z],[3,3,z],1,"Support",z,1,1))
        assert passagem(linhas,"X",limites)["livre_reta_mm2"] == pytest.approx(4-2*z)
    assert passagem(linhas,"Z",limites)["livre_reta_mm2"] == pytest.approx(18)
    assert passagem(linhas,"Y",limites)["livre_reta_mm2"] == pytest.approx(18)


def test_retomada_real(tmp_path):
    from laboratorio3d.campanha import executar
    from convergencia import barra
    chamadas = []
    def simular(q,E,pasta):
        chamadas.append((q,E))
        if len(chamadas)==2:
            raise KeyboardInterrupt
        if len(chamadas)==3:
            raise ValueError("Falha controlada")
        resultado = barra(8,q,E)
        (pasta/"saida").write_text(str(resultado))
        return resultado
    base = tmp_path/"resultados/controle"
    versao = ["barra-v1",importlib.metadata.version("opensees"),"mm",8]
    def rodar():
        return executar(base, {"leve":2,"pesada":4}, {"xy":2580,"z":2060},"xy",versao,simular)["cenarios"]
    with pytest.raises(KeyboardInterrupt):
        rodar()
    assert json.loads((base/"resumo.json").read_text())["cenarios"]["leve"]["concluidos"]==1
    parcial = rodar()
    assert parcial["leve"]["casos"]["xy"]["reutilizado"]
    assert parcial["leve"]["casos"]["z"]["estado"] == "falha" and not parcial["leve"]["diferencas"]
    completo = rodar()
    assert len(chamadas)==6
    assert completo["pesada"]["diferencas"]["z"] == pytest.approx(2*completo["leve"]["diferencas"]["z"])
    reg = completo["leve"]["casos"]["xy"]
    (base/reg["id"]/reg["pasta"]/"saida").write_text("corrompido")
    assert not rodar()["leve"]["casos"]["xy"]["reutilizado"] and len(chamadas)==7
    versao[0]="barra-v2"
    rodar()
    assert len(chamadas)==11


def test_ordens_e_referencia():
    from convergencia import barra,ordem
    r = ordem([barra(n) for n in (4,8,16)],10*100**2/(3*2580*10))
    assert r["ordem"] == pytest.approx(2)
    with pytest.raises(ValueError):
        ordem([1,2,1],1.5)


def test_metodos_compartilhados():
    from laboratorio3d.estrutura import cascas
    from laboratorio3d.geometria import compor, interferencia, haste
    from laboratorio3d.fluidos import integrar
    from laboratorio3d.voo import polar,simular
    import trimesh
    nos = [[0,0,0],[20,0,0],[20,10,0],[0,10,0]]
    r = cascas(nos,[([0,1,2,3],2,"chapa")],{0:[1]*6,3:[1]*6},
               {1:[0,0,-.1],2:[0,0,-.1]},{"chapa":(2600.,.3)})
    assert r['deslocamentos_mm'][1][2]<0
    assert np.linalg.norm(r['saldo_N'])<1e-6
    b = trimesh.creation.box([10,10,10])
    d = haste([0,0,-8],[0,0,8],2,2)
    assert compor(b,retirar=[d]).volume==pytest.approx(960)
    pose=np.eye(4)
    pose[0,3]=20
    assert interferencia(d,b,[pose,np.eye(4)])==pytest.approx([0,40])
    cargas=integrar([[1,0,0]],[[0,2,0]],[5],[0,0,0])
    assert cargas["forca_N"]==[0,-10,0] and cargas["momento_Nm"]==[0,0,-10]
    tabela=polar([1,30],[-90,90],np.zeros((2,2,3)))
    voo=simular(tabela,massa_kg=.1,inercia_kg_m2=.01,area_m2=.1,corda_m=.1,velocidade_ms=5,
                altura_m=1,trajetoria_graus=0,atitude_graus=0,ar_kg_m3=1.225,cmq=0,clq=0,
                passo_s=.01,limite_s=1)
    assert voo["alcance_m"]==pytest.approx(5*math.sqrt(2/9.80665))
    with pytest.raises(ValueError):
        tabela([[31,0]])


def test_ponte_espessa_e_separacao_vertical():
    from deposito import Trecho, pontes
    parede = Trecho([0,0,7],[0,4,7],1,"Wall",35,.4,.2)
    for z, apoiada in [(7.2, True), (7.6, False)]:
        t = Trecho([0,2,z],[10,2,z],1,"Bridge",36,.4,.4)
        assert pontes([parede,t])[0]["apoio_inicio"] == apoiada

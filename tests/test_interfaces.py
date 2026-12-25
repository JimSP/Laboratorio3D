from types import SimpleNamespace
import numpy as np
import pytest
import trimesh as t

from laboratorio3d.interfaces import conferir

F = dict(nome="Fixação",tipo="furos",centros=[[-10,0],[10,0]],z=0,diametro=6,tolerancia=.02)


def base(dist=20):
    b = t.creation.box([40,20,4])
    fs = [t.creation.cylinder(radius=3,height=6,sections=64).apply_translation([x,0,0])
          for x in [-dist/2,dist/2]]
    return t.boolean.difference([b,*fs],engine="manifold")


def test_montagem():
    m = base()
    regras = [F,dict(nome="largura",tipo="dimensao",eixo="X",intervalo=[39,41]),
              dict(nome="canal",tipo="livre",caixa=[[9,-1,-3],[11,1,3]]),
              dict(nome="parede",tipo="material",caixa=[[-1,-1,-1],[1,1,1]])]
    assert all(r["ok"] for r in conferir(m,regras))
    movido = base(10)
    assert movido.is_volume
    f, _, canal, _ = conferir(movido,regras)
    assert not f["ok"] and f["desvio_mm"] == pytest.approx(5)
    assert not canal["ok"]
    assert not conferir(m,[dict(F,diametro=5)])[0]["ok"]
    assert not conferir(t.creation.box([40,20,4]),[F])[0]["ok"]
    assert not conferir(m,[dict(regras[2],tipo="material")])[0]["ok"]
    with pytest.raises(ValueError):
        conferir(m,[dict(F,tolerancia=np.nan)])


def test_passagem_por_camada():
    m = base()
    r = dict(F,passagem=5,intervalo_z=[-2,2],translacao_xy=[0,0])
    def linha(x,y,X,Y,z,aux=False):
        return SimpleNamespace(a=[x,y,z],b=[X,Y,z],altura=1,largura=.4,auxiliar=lambda:aux)
    t = [linha(-19.8,y,19.8,y,z) for y in (-9.8,9.8) for z in range(1,5)]
    assert not conferir(m,[r])[1]["ok"]
    assert conferir(m,[r],t)[1]["ok"]
    t.append(linha(10,-8,10,8,3,True))
    dados = conferir(m,[r],t)[1]
    assert not dados["ok"] and dados["serie"][2][1] == 0
    with pytest.raises(ValueError):
        conferir(m,[dict(r,translacao_xy=[2,0])],t)
    with pytest.raises(ValueError):
        conferir(m,[r],t[:2]+t[4:6])

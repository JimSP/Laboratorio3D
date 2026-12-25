"""Controles analíticos e de cobertura da varredura de sólidos."""
import json
from pathlib import Path
import numpy as np
import pytest
from scipy import sparse
import trimesh

from laboratorio3d import bateria, fluxo, solido
from laboratorio3d.comprovante import local


def test_barra_tridimensional():
    m = trimesh.creation.box([100,10,10])
    p,e = solido.malha(m,8)
    K = solido.elementos(p,e,2000,0,1.24)
    assert K[2].sum()==pytest.approx(.0124/1000)
    r = solido.resolver(p,e,K,"X-",bateria.cargas("X-",[]),32)
    assert r["tracao"]["max_mm"]==pytest.approx(100/(2000*100))
    assert r["tracao"]["normal_MPa"]==pytest.approx(.01)
    assert r["compressao"]["media_face_mm"][0]==pytest.approx(-r["tracao"]["max_mm"])
    assert r["pressao"]["max_mm"]==pytest.approx(.1*r["tracao"]["max_mm"])
    # Viga esbelta. A solução 3D inclui também deformação de cisalhamento.
    assert r["flexao_1"]["max_mm"]==pytest.approx(100**3/(3*2000*10**4/12),rel=.02)
    assert r["flexao_1"]["cisalhamento_MPa"]>0
    assert r["torcao"]["max_mm"]>0 and abs(r["torcao"]["media_face_mm"][0])<1e-9
    assert r["conducao"]["condutancia_referencia_W_K"]==pytest.approx(.0001/.1)
    assert np.allclose(r["combinada"]["media_face_mm"],np.sum([
        r[k]["media_face_mm"] for k in ("flexao_1","flexao_2","torcao","pressao")],axis=0))
    # Oscilador de massa unitária, força senoidal antes do corte.
    omega = np.pi/2
    curva = solido.pulso(sparse.eye(3,format="csc")*omega**2,np.ones(3),np.array([1.,0.,0.]),1/128,128)
    assert curva[128]==pytest.approx(abs((0-2)/(omega**2-np.pi**2)),rel=.001)


def test_bateria_exaustiva(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    for d in ("dados","modelos","resultados"):
        Path(d).mkdir()
    p = "modelos/barra.stl"
    m = trimesh.creation.box([100,10,10])
    m.export(p)
    c = dict(stl=p,m=m)
    def executar():
        return fluxo.executar([c],local)
    a = executar()
    assert a["etapa"]=="concluída" and a["solidos"]["concluidos"]==120
    perfil = dict(nome="Ponta",forca_N=[0,0,1],limite_mm=.05,apoio="X-",fonte="exemplo")
    def uso(linhas):
        bateria.USO.write_text(json.dumps(linhas))
    uso([perfil,dict(perfil,nome="Topo",apoio="Z-")])
    a = executar()["solidos"]
    assert a["concluidos"]==a["previstos"]==124
    for n in a["pecas"][p]["niveis"].values():
        faces = n["respostas"]
        assert set(faces)==set(bateria.FACES)
        assert all(set(bateria.FAMILIAS)<=set(l) for l in faces.values())
        assert faces["X-"]["Ponta"]["folga_mm"]<0<faces["Z-"]["Topo"]["folga_mm"]
        assert 0<faces["X-"]["Ponta"]["fracao_no_limite"]<1
    def falha(*args):
        raise ValueError("falha induzida")
    monkeypatch.setattr(solido,"resolver",falha)
    assert executar()["solidos"]["concluidos"]==124
    uso([dict(perfil,limite_mm=.1)])
    assert executar()["etapa"]=="retomar"
    uso([dict(perfil,forca_N=[0,float("nan"),1])])
    with pytest.raises(ValueError):
        executar()
    uso([perfil,perfil])
    with pytest.raises(ValueError):
        executar()


def test_limite_refinado(tmp_path,monkeypatch):
    from laboratorio3d import formas
    monkeypatch.chdir(tmp_path)
    for d in ("dados","modelos","resultados"):
        Path(d).mkdir()
    p = "modelos/tubo.stl"
    m = formas.modelo(formas.secao("G05",parede=2.),100.)
    m.export(p)
    condicao = dict(nome="Ponta",forca_N=[0,0,-10],limite_mm=.15,apoio="X-",fonte="ensaio")
    bateria.USO.write_text(json.dumps([condicao]))
    r = fluxo.executar([dict(stl=p,m=m)],local)["solidos"]
    rev = r["pecas"][p]["revisoes"]["Ponta"]
    assert max(rev["valores"][:2])<.15<rev["valores"][-1]
    assert not rev["atende"] and r["refinos"]==3 and not r["erros"]
    m = m+trimesh.creation.box([1,1,1]).apply_translation([200,0,0])
    m.export(p)
    falha = fluxo.executar([dict(stl=p,m=m)],local)
    assert falha["etapa"]=="retomar" and falha["totais"]["concluidos"]==0
    assert falha["solidos"]["erros"]

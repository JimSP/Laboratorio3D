from pathlib import Path
import json
import numpy as np
import pytest
from laboratorio3d import aeronave, planeio, estrutura, campanha


def test_cargas_e_respostas():
    x = np.array([[0.0, 0, 0], [10.0, 0, 0], [10.0, 2.0, 0], [0.0, 2.0, 0]])
    paineis = [([0, 1, 2, 3], 1.0, "a")]
    f, m = estrutura.distribuir(x, paineis, pressao_MPa=0.1, densidade_g_cm3=1.24)
    assert sum(m.values()) == pytest.approx(0.0248)
    assert sum(f.values())[2] == pytest.approx(2 - 0.0248 * 0.00980665)
    tau = estrutura.binario(x, range(4), [5, 0, 0])
    assert np.allclose(sum(tau.values()), 0)
    assert np.allclose(np.cross(x, list(tau.values())).sum(0), [5, 0, 0])
    args = (
        x,
        paineis,
        {0: [1] * 6, 3: [1] * 6},
        {1: [1.0, 0, 0], 2: [1.0, 0, 0]},
        {"a": (1000.0, 0.0)},
    )
    r = estrutura.cascas(*args)
    assert r["tracao_MPa"] == pytest.approx(1, rel=1e-4)
    assert r["cisalhamento_MPa"] < 1e-6
    hist = estrutura.cascas(*args, pulso=(1e-6, [0.0, 1.0, 0.0, 0.0], m))["historico"]
    assert np.allclose([h["fator"] for h in hist], [1, 0, 0], atol=1e-10)
    assert hist[-1]["max_mm"] > 0 and hist[0]["tracao_MPa"] > 0
    t = estrutura.conducao([(1, 0.2), (2, 0.4)], 100, 20)
    assert t["resistencia_K_W"] == pytest.approx(100)
    assert t["fluxo_W"] == pytest.approx(0.2)


def test_efeitos(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    vs = {
        "a": dict(forma=1, perfil=1),
        "b": dict(forma=1, perfil=2),
        "c": dict(forma=2, perfil=2),
    }

    def motor(c, v, p):
        return dict(tempo=10 - v["perfil"], flecha=v["forma"] * v["perfil"])

    r = campanha.decidir(
        "resultados/c",
        {"uso": 1},
        vs,
        "a",
        "v",
        motor,
        "tempo",
        {"flecha": (0, 1)},
        False,
    )["cenarios"]["uso"]
    assert set(r["respostas"]) == set(vs)
    assert r["efeitos"]["variacao"]["c"] == dict(tempo=-1, flecha=3)
    assert [p["fator"] for p in r["efeitos"]["pares"]] == ["perfil", "forma"]


def test_grade_e_retomada(monkeypatch, tmp_path):
    import trimesh, subprocess

    monkeypatch.chdir(tmp_path)
    solido = trimesh.creation.box([10, 8, 4])
    grades = {k: aeronave.grade(solido, h, 20) for k, h in (("m", 2), ("f", 1))}
    for k, (p, s) in grades.items():
        assert s.sum() == (20 if k == "m" else 160)
        assert (p[:, 0, :, 1] == 0).all()
    eventos = []

    def motor(destino, *args, velocidade, alfa, **kw):
        eventos.append(1)
        destino.mkdir()
        r = dict(
            imagem="teste",
            V=velocidade,
            alpha=alfa,
            CL=0.05 * alfa,
            CD=0.08,
            Cm=0.06 - 0.01 * alfa,
            drift_CL=0.0,
            drift_CD=0.0,
            drift_Cm=0.0,
        )
        (destino / "coeficientes.json").write_text(json.dumps(r))
        return r

    monkeypatch.setattr(subprocess, "check_output", lambda *a, **k: "teste")
    monkeypatch.setattr(aeronave, "calcular", motor)
    params = dict(referencia=(0.04, 0.0), area=0.005, corda=0.032)
    for i in range(2):
        rows = planeio.obter_polar("resultados/serie", grades, **params)
        if i == 0:
            next(Path("resultados/serie").rglob("coeficientes.json")).write_text(
                "incompleto"
            )
    assert len(eventos) == 23
    p = dict(id="neutro", xc=0.04, zc=0.0, m=0.01, I=0.00003)
    assert np.allclose(
        planeio.curva(rows, "m", p, (0.04, 0), 0.032)(10, 6), [0.3, 0.08, 0]
    )
    with pytest.raises(ValueError):
        planeio.curva(rows[:-1], "m", p, (0.04, 0), 0.032)
    voos, eq = planeio.campanha(
        p, rows, **params, derivadas=(0.1, -0.3), velocidades=[8]
    )
    assert len(voos) == 24 and len(eq) >= 16 and all(v["tempo"] > 0 for v in voos)


def test_limites_sem_extrapolar():
    f = campanha.localizar_limites
    r = f(
        {0: 0, 2: 4, 4: 0},
        lambda x: 4 - (x - 2) ** 2,
        criterio=2,
        resolucao=0.1,
        orcamento=12,
    )
    assert len(r["transicoes"]) == 2
    for v, raiz in zip(r["transicoes"], [2 - 2**0.5, 2 + 2**0.5]):
        assert v["resolvida"] and v["inicio"] < raiz < v["fim"]
    z = f(
        {0: 0, 1: 1}, lambda x: float("nan"), criterio=0.5, resolucao=0.1, orcamento=3
    )
    assert z["falhas"] and not z["transicoes"]
    assert not f({0: 0, 1: 1}, lambda x: 1 / 0, criterio=2, resolucao=0.1, orcamento=2)[
        "falhas"
    ]


def test_decompor_arrasto_e_regime(tmp_path):
    p = tmp_path / "postProcessing/loads/0"
    p.mkdir(parents=True)
    (tmp_path / "controle.json").write_text(
        json.dumps(
            dict(
                velocidade=10.0,
                rho=1.0,
                area=2.0,
                corda=0.1,
                alfa=0.0,
                nu=1e-5,
                janela=2,
                iteracoes=4,
            )
        )
    )
    (tmp_path / "00-checkMesh.log").write_text("Mesh OK.")
    (tmp_path / "01-simpleFoam.log").write_text(
        "imagem\n"
        + "".join(
            f"Solving for {k}, Initial residual = 0.0001,\n"
            for k in ("Ux", "Uy", "Uz", "p")
        )
        + "sum local = 0,\nEnd"
    )
    for nome in ("force", "moment"):
        (p / (nome + ".dat")).write_text(
            "".join(f"{i} (5 1 3) (4 1 3) (1 0 0)\n" for i in range(1, 5))
        )
    r = aeronave.ler(tmp_path)
    assert r["Re"] == pytest.approx(100000)
    assert r["CDpressao"] == pytest.approx(0.08)
    assert r["CDfriction"] == pytest.approx(0.02)
    assert r["Cm"] == pytest.approx(0.2)


def test_distribuicao_da_secao():
    r = estrutura.secoes_projetadas([[1, 2, 0], [1, 0, 0]], 2)
    assert r["x_mm"] == [1, 3, 5]
    assert r["area_mm2"] == [4, 4, 0]
    assert r["I_y_mm4"] == pytest.approx([1 / 3, 4 / 3, 0])


def test_biblioteca_formas():
    from laboratorio3d.formas import FORMAS, secao, modelo, propriedades

    assert len(FORMAS) == 12
    for k in FORMAS:
        p = secao(k)
        mesh = modelo(p, 60)
        r = propriedades(p)
        assert mesh.is_watertight and mesh.is_volume
        assert mesh.volume == pytest.approx(60 * r["area_mm2"], rel=1e-5)
        assert np.allclose(mesh.center_mass[1:], r["centro_yz_mm"])
        assert mesh.moment_inertia[0, 0] == pytest.approx(
            60 * (r["I_y_mm4"] + r["I_z_mm4"]), rel=1e-5
        )
    assert propriedades(secao("G01", 20, 4))["I_y_mm4"] == pytest.approx(20 * 4**3 / 12)
    assert propriedades(secao("G05"))["I_y_mm4"] == pytest.approx(
        (30 * 20**3 - 26 * 16**3) / 12
    )
    with pytest.raises(ValueError):
        secao("G11", largura=5, parede=2)


def test_varredura_cruzada():
    grade = {"modelo":["A","B"],"apoio":[1,2],"x":[0,1,2]}
    def executar(f,**kw):
        return campanha.varrer_limites(grade,f,eixo="x",criterio=0,
            resolucao=.05,orcamento=kw.get("orcamento",20),sentido=kw.get("sentido","minimo"))
    def curva(p):
        if p["modelo"]=="A":
            return (p["x"]-1)**2-.6 if p["apoio"]==1 else 1
        return -1 if p["apoio"]==1 else p["x"]
    r = executar(curva)
    assert r["pontos_grade"]==12
    assert [l["estado"] for l in r["linhas"]]==[
        "transicao","sem_falha_observada","fora_em_toda_grade","atingiu_criterio"]
    assert len(r["linhas"][0]["transicoes"])==2
    assert executar(curva,orcamento=0)["linhas"][0]["estado"]=="refino_pendente"
    assert executar(curva,sentido="maximo")["linhas"][1]["estado"]=="fora_em_toda_grade"
    erros = executar(lambda p:1/(p["x"]-1))
    assert all(l["estado"]=="incompleta" and not l["transicoes"] for l in erros["linhas"])
    assert executar(lambda p:float("nan"))["linhas"][0]["estado"]=="incompleta"
    with pytest.raises(ValueError):
        campanha.varrer_limites({"x":[1,1]},curva,eixo="x",criterio=0,
                                 resolucao=.1,orcamento=3,sentido="maximo")


def test_contrastes_locais(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    vs = {"A":dict(t=1,material="PLA"),"B":dict(t=2,material="PLA"),
          "C":dict(t=3,material="PETG")}
    def rodar(cenarios):
        def motor(c,v,p):
            if c=="erro" and v["t"]==2:
                raise ValueError("cálculo incompleto")
            return dict(mm=(v["t"]-1)*{"piso":1,"livre":-2,"zero":0}.get(c,0))
        return campanha.decidir("resultados/medidas",cenarios,vs,"A","1",motor,"mm",{})
    r = rodar({"a":"piso","duplicado":"piso"})
    [g] = r["contrastes"]
    assert g["padrao"]["mm"]["estado"]=="observacao_local"
    assert g["observacoes"][0]["par"]==["A","B"]
    r = rodar({"a":"piso","b":"livre","c":"zero"})
    m = r["contrastes"][0]["padrao"]["mm"]
    assert m["sinais_opostos"] and m["minimo"]==-2 and m["maximo"]==1 and m["zeros"]==1
    r = rodar({"a":"piso","b":"erro"})
    assert r["estado"]=="parcial" and not r["cenarios"]["b"]["vencedores"]
    assert r["contrastes"][0]["padrao"]["mm"]["estado"]=="incompleto"
    assert "incompleto" in r["cenarios"]["b"]["motivos"]["B"]


def test_fluxo_automatico(tmp_path,monkeypatch):
    import trimesh
    from laboratorio3d import fluxo,bandeja
    from laboratorio3d.comprovante import local
    monkeypatch.chdir(tmp_path)
    Path("modelos").mkdir()
    Path("resultados").mkdir()
    m = trimesh.creation.box([90,100,30])
    assert bandeja.reconhecer(m) is None
    assert np.allclose(fluxo.secoes(m)["Z"],9000)
    m = m.difference(trimesh.creation.box([86,96,30]).apply_translation([0,0,2]))
    p = "modelos/bandeja.stl"
    m.export(p)
    assert bandeja.reconhecer(m)["lado"]==2
    chamadas = []
    def simular(forma,lateral,frente,contato,ex,ez):
        chamadas.append((lateral,frente,contato))
        if len(chamadas)==3:
            raise ValueError("falha")
        return dict(abre=lateral/10,lateral=lateral/10,frente=frente/10,sobe=0.,tracao=0.)
    monkeypatch.setattr(bandeja,"simular",simular)
    def executar():
        return fluxo.executar([dict(stl=p,m=m)],local)
    r = executar()
    assert r["etapa"]=="retomar" and r["concluidos"]==27 and len(set(chamadas))==28
    r = executar()
    assert r["etapa"]=="concluída" and len(chamadas)==29 and chamadas[-1]==chamadas[2]
    assert executar()["concluidos"]==28 and len(chamadas)==29
    limites = json.loads((fluxo.RAIZ/"limites.json").read_text())
    assert limites["guia"]["pontos_grade"]==140 and limites["retencao"]["pontos_grade"]==360
    next((fluxo.RAIZ/"paredes").glob("*/*/campos.json")).write_text("{}")
    assert executar()["concluidos"]==28 and len(chamadas)==30

from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import pytest
import trimesh
from PIL import Image

from laboratorio3d.comprovante import verificar

ROOT = Path(__file__).resolve().parents[1]


def test_entrega(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys,"path",sys.path.copy())
    for pasta in ("modelos","ensaios","resultados/a/saida"):
        Path(pasta).mkdir(parents=True)
    alvo = Path("modelos/cubo.stl")
    trimesh.creation.box([2,2,2]).export(alvo)
    mod = runpy.run_path(str(ROOT/".agents/skills/planejar-ensaios/scripts/relatorio.py"))
    import renderizar
    import io
    im = io.BytesIO()
    Image.new("RGB",(20,20)).save(im,"PNG")
    monkeypatch.setattr(renderizar,"renderizar",lambda *args: im.getvalue())
    g = Path("resultados/a/saida/plate_1.gcode")
    g.write_text("controle")
    soma = sha256(alvo.read_bytes()).hexdigest()
    e = dict(sha256=soma,gcode_sha256={g.name:sha256(g.read_bytes()).hexdigest()},
             perfis={"modelo":"simulado"},mesa="teste",versao="1",tempo_estimado_s=30,consumo_estimado_g=2)
    est = Path("resultados/a/estimativa.json")
    est.write_text(json.dumps(e))
    arquivo = Path("ensaios/entrega.json")
    cfg = dict(titulo="Teste",objetivo="Montar",origem="Controle",conclusao="A < B",acao="Conferir",
               pendencias=[],candidato=str(alvo),variantes=[dict(stl=str(alvo),nome="Cubo",estimativa=str(est))],
               criterios=[dict(nome="largura",tipo="dimensao",eixo="X",intervalo=[1,3])])
    def gerar():
        arquivo.write_text(json.dumps(cfg))
        return mod["gerar"](str(arquivo))
    assert verificar()
    assert not gerar()["pendencias"] and not verificar(str(alvo))
    assert verificar("modelos/outra.stl")
    entrega = Path("resultados/entrega/controle.json")
    original = entrega.read_bytes()
    assert mod["varrer"]([str(alvo)])["candidato"] is None
    assert entrega.read_bytes()==original and not verificar(str(alvo))
    evidencia = next(Path("resultados/cache-fisica").glob("*.json"))
    evidencia.write_text("{}")
    assert verificar(str(alvo)) and verificar(final=True)
    assert not gerar()["pendencias"] and not verificar(str(alvo))
    pagina = Path("resultados/entrega/relatorio.html")
    assert "A &lt; B" in pagina.read_text() and "data:image/png;base64" in pagina.read_text()
    Path("resultados/ensaio.png").write_bytes(im.getvalue())
    Path("resultados/pontos.json").write_text(json.dumps(dict(stl_sha256=soma,pontos=[[0,0],[1,5]])))
    cfg["ensaios"]=[dict(nome="Força",metodo="Controle",efeito="Verificar",stl=str(alvo),
            dados="resultados/pontos.json",ilustracao="resultados/ensaio.png",x="Tempo (s)",y="Carga (N)",limites=[0,4])]
    assert gerar()["pendencias"] and verificar(str(alvo)) and not verificar()
    assert "Carga (N)" in pagina.read_text()
    assert "Rever" in pagina.read_text()
    assert json.loads(Path("resultados/entrega/controle.json").read_text())["candidato"] is None

    Path("dados").mkdir()
    ficha = Path("dados/montagem.txt")
    ficha.write_text("Curso de 2 s")
    assert "dados de uso" in verificar()
    ensaios = cfg.pop("ensaios")
    assert gerar()["pendencias"] and verificar(str(alvo))
    assert "Função na montagem" in pagina.read_text()
    assert "Função na montagem" in verificar(str(alvo))
    cfg["ensaios"] = ensaios
    ensaios[0].update(limites=[0,5],dominio=[0,2])
    assert gerar()["pendencias"] and "faltam extremos" in pagina.read_text()
    def pontos(serie):
        Path("resultados/pontos.json").write_text(json.dumps(dict(stl_sha256=soma,pontos=serie)))
    pontos([[0,0],[2,0]])
    assert gerar()["pendencias"]
    pontos([[0,0],[1,6],[2,0]])
    assert gerar()["candidato"] is None and "Tempo (s) = 1" in pagina.read_text()
    pontos([[0,0],[1,5],[2,0]])
    assert not gerar()["pendencias"] and not verificar(str(alvo))
    outro = Path("modelos/menor.stl")
    trimesh.creation.box([1.5,2,2]).export(outro)
    cfg["variantes"].append(dict(stl=str(outro),nome="Menor"))
    Path("resultados/outro.json").write_text(json.dumps(dict(
        stl_sha256=sha256(outro.read_bytes()).hexdigest(),pontos=[[0,0],[1,6],[2,0]])))
    ensaios.append(dict(ensaios[0],stl=str(outro),dados="resultados/outro.json"))
    assert not gerar()["pendencias"] and not verificar(str(alvo))
    assert "Tempo (s) = 1" in pagina.read_text()
    assert "<td>Rever</td>" in pagina.read_text() and verificar(str(outro))
    ficha.write_text("Curso de 3 s")
    assert verificar(str(alvo)) and verificar()
    ficha.unlink()
    assert verificar(str(alvo))
    ficha.write_text("Curso de 2 s")
    assert not verificar(str(alvo))
    Path("dados/nova.txt").write_text("Adendo")
    assert verificar(str(alvo))
    # Uma redução estrutural pode passar na montagem.
    # O ensaio de passagem não cobre a resposta da parede sob esforço.
    base = Path("modelos/base.stl")
    trimesh.creation.box([3,3,3]).export(base)
    cfg["variantes"] = [cfg["variantes"][0],dict(stl=str(base),nome="Base")]
    ensaios.pop()
    cfg["referencia_estrutural"] = str(base)
    cfg["criterios"].append(dict(nome="Livre",tipo="livre",caixa=[[4,4,4],[5,5,5]]))
    assert gerar()["candidato"] is None and "Efeito mecânico" in verificar(str(alvo))
    dados_base = Path("resultados/base.json")
    def controle(serie):
        dados_base.write_text(json.dumps(dict(stl_sha256=sha256(base.read_bytes()).hexdigest(),
                                             pontos=serie)))
    controle([[0,0],[1,1],[2,2]])
    ensaios[0].update(tipo="mecanico",x="Força (N)",y="Abertura (mm)")
    ensaios.append(dict(ensaios[0],nome="Esforço de referência",stl=str(base),dados=str(dados_base)))
    assert gerar()["candidato"] is None and "Funções do conjunto" in verificar(str(alvo))
    assert verificar(final=True) and not verificar()
    cfg["funcoes"]=[dict(nome="Reter o conjunto",ensaios=["Força"])]
    assert gerar()["candidato"] is None and "Complete a comparação" in verificar(str(alvo))
    cfg["funcoes"][0]["ensaios"].append("Esforço de referência")
    assert not gerar()["pendencias"] and not verificar(str(alvo))
    assert not verificar(final=True)
    estado = Path("resultados/fluxo/estado.json")
    atual = estado.read_bytes()
    estado.write_text(json.dumps(dict(etapa="retomar")))
    assert verificar() and verificar(str(alvo))
    estado.write_bytes(atual)
    assert not verificar(str(alvo))
    ensaios[1]["condicoes"] = dict(apoio="livre")
    assert gerar()["candidato"] is None
    del ensaios[1]["condicoes"]
    for e in ensaios:
        del e["dominio"]
    assert gerar()["candidato"] is None
    for e in ensaios:
        e["dominio"]=[0,2]
    controle([[0,0],[1.5,1],[2,2]])
    assert gerar()["candidato"] is None
    # Reconheça também uma redução interna sem declaração de referência.
    del cfg["referencia_estrutural"]
    maior = trimesh.creation.box([2,2,2])
    menor = maior.difference(trimesh.creation.box([1,1,1]))
    caso = dict(stl="leve",m=menor,e={},itens=[])
    anterior = dict(nome="Original",stl="original",m=maior,e={},itens=[])
    mod["verificar_reducao"]([anterior,caso],[],caso,None)
    assert not caso["itens"][0]["ok"]
    cfg["criterios"]=[]
    assert gerar()["pendencias"]
    g.write_text("modificado")
    assert verificar()
    with pytest.raises(ValueError,match="G-code"):
        gerar()
    alvo.write_bytes(alvo.read_bytes()+b" ")
    with pytest.raises(ValueError,match="geometria"):
        gerar()

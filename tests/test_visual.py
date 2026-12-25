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
    pagina = Path("resultados/entrega/relatorio.html")
    assert "A &lt; B" in pagina.read_text() and "data:image/png;base64" in pagina.read_text()
    Path("resultados/ensaio.png").write_bytes(im.getvalue())
    Path("resultados/pontos.json").write_text(json.dumps(dict(stl_sha256=soma,pontos=[[0,0],[1,5]])))
    cfg["ensaios"]=[dict(nome="Força",metodo="Controle",efeito="Verificar",stl=str(alvo),
            dados="resultados/pontos.json",ilustracao="resultados/ensaio.png",x="Tempo (s)",y="Carga (N)",limites=[0,4])]
    assert gerar()["pendencias"] and verificar(str(alvo)) and not verificar()
    assert "Carga (N)" in pagina.read_text()
    cfg["criterios"]=[]
    assert gerar()["pendencias"]
    g.write_text("modificado")
    assert verificar()
    with pytest.raises(ValueError,match="G-code"):
        gerar()
    alvo.write_bytes(alvo.read_bytes()+b" ")
    with pytest.raises(ValueError,match="geometria"):
        gerar()

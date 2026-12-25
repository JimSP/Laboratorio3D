"""Integrações simuladas sem conta, rede ou impressora."""
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import parse_qs,urlsplit
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT/".agents/skills"


@pytest.fixture
def fonte(monkeypatch):
    monkeypatch.syspath_prepend(str(SKILLS/"precificacao-3d/scripts"))
    from fontes import consultar
    return consultar


def test_energia(fonte):
    dados = dict(grupo="B1",distribuidora="Fictícia")
    def obter(url):
        filtros=json.loads(parse_qs(urlsplit(url).query)["filters"][0])
        item=dict(filtros,DatInicioVigencia="2025-01-01",DatFimVigencia="2025-12-31",
                  VlrTE="300,5",VlrTUSD="400")
        return json.dumps(dict(success=True,result=dict(records=[item])))
    assert fonte("energia",dados,date(2025,2,1),obter)["reais_kwh"]=="0.7005"
    with pytest.raises(ValueError):
        fonte("energia",dados,date(2026,1,1),obter)


def test_frete(fonte):
    d=dict(origem="12345000",destino="87654000",gramas=501,altura=10,comprimento=30,largura=20)
    def obter(url,campos=None):
        if not campos:
            return b'<input name="data" value="01/02/2025"><select name="peso"><option value="0.5"><option value="1"></select>'
        assert campos["peso"]=="1" and campos["Altura"]==10
        return b"""<table><tr><th>Produto</th><th>SEDEX</th><th>PAC</th></tr>
        <tr><td>CEP</td><td>12345000</td><td>87654000</td></tr>
        <tr><td>Cidade / UF</td><td>A</td><td>B</td></tr>
        <tr><td>Valor total</td><td>R$ 33,10</td><td>R$ 15,50</td></tr></table>"""
    assert fonte("frete",d,date(2025,2,1),obter)["reais"]=={"PAC":"15.50","SEDEX":"33.10"}
    with pytest.raises(ValueError):
        fonte("frete",dict(d,destino="22222222"),obter=obter)


def test_tarifas(fonte,monkeypatch):
    d=dict(preco=150,plano="gold_special",categoria="MLB123",logistica="drop_off")
    def obter(url,token):
        assert token=="ficticio" and token not in url
        return '{"currency_id":"BRL","listing_type_id":"gold_special","sale_fee_amount":18,"listing_fee_amount":1}'
    monkeypatch.delenv("ML_ACCESS_TOKEN",raising=False)
    with pytest.raises(ValueError):
        fonte("tarifas",d,obter=obter)
    monkeypatch.setenv("ML_ACCESS_TOKEN","ficticio")
    r=fonte("tarifas",d,obter=obter)
    assert r["venda_reais"]=="18" and r["anuncio_reais"]=="1" and "ficticio" not in str(r)
    for f in ("tarifas","energia","frete"):
        with pytest.raises(ValueError):
            fonte(f,{},obter=lambda *args,**kw: None)


def test_inspecao_sem_dispositivo(tmp_path):
    p=tmp_path/"local.3mf"
    with ZipFile(p,"w") as z:
        z.writestr("3D/3dmodel.model","<model/>")
        z.writestr("Metadata/project_settings.config",json.dumps({"filament_colour":["#FF0000"],
                   "post_process":"ignorar","machine_start_gcode":"M104 S220"}))
        z.writestr("Metadata/plate_1.gcode","M104 S220")
    antes=p.read_bytes()
    src=SKILLS/"projetos-3mf/scripts/projeto.py"
    # Instalar o monitor antes de importar a própria ferramenta de inspeção.
    programa = """import sys,runpy
def recusar(evento,args):
    if evento.startswith(('socket.', 'subprocess.', 'os.spawn','os.exec','os.posix_spawn','os.system','webbrowser.')):
        raise RuntimeError(evento)
    if evento=='open' and args[2] & 3:
        raise RuntimeError('escrita')
sys.addaudithook(recusar)
sys.path.insert(0,sys.argv[1])
sys.argv=sys.argv[2:]
runpy.run_path(sys.argv[0],run_name='__main__')
"""
    r=subprocess.run([sys.executable,"-I","-B","-c",programa,src.parent,src,p],cwd=tmp_path,
                     capture_output=True,text=True,check=True)
    assert json.loads(r.stdout)["parametros"]=={"filament_colour":["#FF0000"]}
    assert p.read_bytes()==antes and list(tmp_path.iterdir())==[p]


def test_lote_completo_e_duplicado(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SKILLS/"fatiamento-fdm/scripts"))
    from producao import relatorio
    (tmp_path/"saida").mkdir()
    arquivo = tmp_path/"saida/result.json"
    objetos = [dict(name=f"modelo_{i:03}.stl",bbox=dict(x=10*i,y=1,width=5,depth=6))
               for i in range(1,7)]
    info = dict(sliced_plates=[dict(id=1,objects=objetos)])
    arquivo.write_text(json.dumps(info))
    estimativa = dict(tempo_estimado_s=1560,consumo_estimado_g=10.22,perfis={},mesa="teste")
    kit = ["base.stl","base.stl","<tampa>.stl"]
    relatorio(tmp_path,kit,2,estimativa)
    texto = (tmp_path/"producao.html").read_text()
    assert "2 kits • 6 peças em 1 mesa" in texto and "2 × base.stl" in texto
    assert texto.count("<rect ") == 6 and "&lt;tampa&gt;" in texto
    objetos[1]["name"] = objetos[0]["name"]
    arquivo.write_text(json.dumps(info))
    with pytest.raises(ValueError,match="Composição"):
        relatorio(tmp_path,kit,2,estimativa)

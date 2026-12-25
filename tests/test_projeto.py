from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import threading

import pytest
import trimesh

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def lab(tmp_path):
    # Só a infraestrutura é ligada à instalação. Projetos são descartáveis.
    for nome in (".agents", "materiais", ".venv", "src"):
        (tmp_path/nome).symlink_to(ROOT/nome)
    shutil.copytree(ROOT/"ferramentas", tmp_path/"ferramentas")
    return tmp_path


def preparar(lab, nome, sucesso=True):
    r = subprocess.run([sys.executable, "-I", lab/"ferramentas/projeto.py", nome],
                       capture_output=True, text=True, cwd=lab)
    assert (r.returncode == 0) == sucesso, r.stderr
    return lab/"projetos"/nome


def test_separacao(lab):
    a, b = preparar(lab, "alfa"), preparar(lab, "beta")
    consulta = ("import sys, os; from laboratorio3d import comprovante; "
                "print(sys.argv, sys.flags.isolated, os.environ['MPLBACKEND'])")
    ambiente = dict(os.environ, PYTHONPATH=str(b))
    ambiente.pop("MPLBACKEND",None)
    for modo in ("-c","-"):
        args = [modo,consulta] if modo=="-c" else [modo]
        resultado = subprocess.run(["./python-lab",*args,"peça"],input=consulta,
                                   env=ambiente,text=True,capture_output=True,cwd=a,check=True)
        assert resultado.stdout.strip()==f"['{modo}', 'peça'] 1 Agg"
    (a/"AGENTS.md").write_text("Instruções exclusivas")
    (a/"dados/brutos/privado.csv").write_text("a")
    (a/"resultados/local").touch()
    (a/".agents/skills/exclusiva").mkdir()
    preparar(lab, "alfa")
    assert (a/"AGENTS.md").read_text() == "Instruções exclusivas"
    assert "exclusivas" not in (b/"AGENTS.md").read_text()
    for nome in ("dados/brutos/privado.csv", "resultados/local", ".agents/skills/exclusiva"):
        assert not (b/nome).exists()
    for skill in (ROOT/".agents/skills").iterdir():
        if not skill.is_dir():
            continue
        for projeto in (a, b):
            assert (projeto/".agents/skills"/skill.name).samefile(skill)
    assert (a/"materiais").samefile(b/"materiais")
    preparar(lab, "../fora", False)
    (lab/"projetos/desvio").symlink_to(a)
    preparar(lab, "desvio", False)


def test_geometria_e_fatiamento(lab):
    pasta = preparar(lab, "controle")
    stl = pasta/"modelos/cubo.stl"
    trimesh.creation.box(extents=(10, 10, 10)).export(stl)
    def executar(skill, script, *args):
        return subprocess.run(["./python-lab", f".agents/skills/{skill}/scripts/{script}.py", stl, *args],
                              cwd=pasta, capture_output=True, text=True, timeout=210)
    geo = executar("geometria-3d", "inspecionar")
    assert geo.returncode == 0, geo.stderr
    assert json.loads(geo.stdout)["volume_mm3"] == pytest.approx(1000)
    opcoes = ["--maquina", "Bambu Lab A2L 0.4 nozzle", "--processo", "0.20mm Standard @BBL A2L",
              "--filamento", "Bambu PLA Basic @BBL A2L 0.4 nozzle", "--mesa", "Textured PEI Plate"]
    destino = pasta/"resultados/controle"
    for caminho in ("../outro", "resultados/../../outra-pasta"):
        assert executar("fatiamento-fdm", "fatiar", caminho, *opcoes).returncode != 0
    r = executar("fatiamento-fdm", "fatiar", destino, *opcoes)
    log = destino/"bambu.log"
    assert r.returncode == 0, r.stderr + (log.read_text(errors="replace")[-800:] if log.exists() else "")
    resumo = json.loads((destino/"estimativa.json").read_text())
    assert resumo["consumo_estimado_g"] > 0 and resumo["tempo_estimado_s"] > 0
    print(resumo)
    assert executar("fatiamento-fdm", "fatiar", destino, *opcoes).returncode != 0
    assert json.loads((destino/"estimativa.json").read_text()) == resumo


def test_catalogo_codex(lab):
    projetos = [preparar(lab, nome) for nome in ("alfa", "beta")]
    for projeto in projetos:
        nome = "controle-" + projeto.name
        pasta = projeto/".agents/skills"/nome
        pasta.mkdir()
        (pasta/"SKILL.md").write_text(
            f"---\nname: {nome}\ndescription: Controle local de descoberta.\n---\n\nExemplo local.\n")
    # A única consulta após a inicialização é skills/list. Nenhuma thread é iniciada.
    chamadas = [
        dict(id=1, method="initialize", params={"clientInfo": {"name": "laboratorio3d", "version": "1"}}),
        dict(method="initialized", params={}),
        dict(id=2, method="skills/list", params={"cwds": list(map(str, projetos)), "forceReload": True})
    ]
    p = subprocess.Popen(["codex", "app-server"], cwd=projetos[0], text=True,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    limite = threading.Timer(25, p.kill)
    limite.start()
    try:
        respostas = {}
        for req in chamadas:
            print(json.dumps({"jsonrpc": "2.0", **req}), file=p.stdin, flush=True)
            if "id" in req:
                for linha in p.stdout:
                    resp = json.loads(linha)
                    if resp.get("id") == req["id"]:
                        respostas[req["id"]] = resp["result"]
                        break
    finally:
        limite.cancel()
        p.terminate()
        p.wait(timeout=5)
    catalogos = {Path(d["cwd"]): d for d in respostas[2]["data"]}
    comuns = {s.parent.name for s in (ROOT/".agents/skills").glob("*/SKILL.md")}
    assert comuns and set(catalogos) == set(projetos)
    for projeto in projetos:
        ativas = [s["name"] for s in catalogos[projeto]["skills"] if s["enabled"] and s["scope"] == "repo"]
        assert all(ativas.count(nome) == 1 for nome in comuns)
        assert {n for n in ativas if n.startswith("controle-")} == {"controle-" + projeto.name}


def executar_local(pasta, script, *args):
    return subprocess.run(["./python-lab", script, *args], cwd=pasta,
                          capture_output=True, text=True, timeout=210)


def test_modulos_e_pdf(lab):
    pasta = preparar(lab, "estudo")
    (pasta/"ensaios/medida.py").write_text("comprimento = 42")
    (pasta/"ensaios/caso.py").write_text("""from medida import comprimento
from laboratorio3d.campanha import executar
import pymupdf
doc = pymupdf.open()
page = doc.new_page()
page.draw_line((0,0), (comprimento,0))
print(page.get_drawings()[0]['rect'].width)
""")
    r = executar_local(pasta, "ensaios/caso.py")
    assert r.returncode == 0 and float(r.stdout) == 42, r.stderr
    outra = preparar(lab, "outra")
    (outra/"ensaios/caso.py").write_text("import medida")
    assert executar_local(outra, "ensaios/caso.py").returncode != 0


def test_montagem_e_purga(lab):
    from zipfile import ZipFile
    pasta = preparar(lab, "montagem")
    a = trimesh.creation.box(extents=(10, 10, 10))
    a.units = "mm"
    b = a.copy().apply_translation((5, 0, 0))
    arquivo = pasta/"dados/brutos/par.3mf"
    trimesh.Scene([a, b]).export(arquivo)
    config = {"filament_type":["PLA","PLA"], "filament_colour":["#FF0000","#FFEE00"],
              "flush_volumes_matrix":["0","75","90","0"], "extra":"preservar"}
    campo = "Metadata/project_settings.config"
    with ZipFile(arquivo, "a") as z:
        z.writestr(campo, json.dumps(config))
    original = arquivo.read_bytes()
    geo = ".agents/skills/geometria-3d/scripts/inspecionar.py"
    for item in (arquivo, pasta/"modelos/par.stl"):
        if item.suffix == ".stl":
            trimesh.util.concatenate((a, b)).export(item)
        resultado = executar_local(pasta, geo, item)
        assert resultado.returncode == 0, resultado.stderr
        info = json.loads(resultado.stdout)
        assert info["dimensoes_mm"] == pytest.approx([15, 10, 10])
        assert info["volume_mm3"] == pytest.approx(1500)
    script = ".agents/skills/projetos-3mf/scripts/projeto.py"
    r = executar_local(pasta, script, arquivo)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["parametros"]["flush_volumes_matrix"] == config["flush_volumes_matrix"]
    copia = pasta/"resultados/ajustada.3mf"
    r = executar_local(pasta, script, arquivo, "--purga-50", copia)
    assert r.returncode == 0, r.stderr
    assert arquivo.read_bytes() == original
    with ZipFile(copia) as z, ZipFile(arquivo) as base:
        assert all(z.read(n) == base.read(n) for n in base.namelist() if n != campo)
        cfg = json.loads(z.read(campo))
        assert cfg["flush_volumes_matrix"] == ["0","50","50","0"]
        assert cfg["extra"] == "preservar"
    assert executar_local(pasta, script, arquivo, "--purga-50", copia).returncode != 0
    for nome in ("Metadata/plate_1.gcode", "_xmlsignatures/sig.xml"):
        outro = pasta/"modelos/recusa.3mf"
        outro.write_bytes(original)
        with ZipFile(outro, "a") as z:
            z.writestr(nome, "controle")
        assert executar_local(pasta, script, outro, "--purga-50", "resultados/recusa.3mf").returncode != 0
        assert not (pasta/"resultados/recusa.3mf").exists()


def test_kit_perfil_exportado(lab):
    pasta = preparar(lab, "kit")
    material = pasta/"dados/local.json"
    material.write_text(json.dumps({"inherits":"Bambu PLA Basic @BBL A2L 0.4 nozzle",
                                    "name":"PLA do controle", "filament_density":["1.21"]}))
    stls = []
    for j in (10, 12):
        stl = pasta/f"modelos/bloco-{j}.stl"
        trimesh.creation.box(extents=(10, 10, j)).export(stl)
        stls.append(stl)
    out = pasta/"resultados/kit"
    r = executar_local(pasta, ".agents/skills/fatiamento-fdm/scripts/fatiar.py", *stls, out,
                       "--maquina","Bambu Lab A2L 0.4 nozzle","--processo","0.20mm Standard @BBL A2L",
                       "--filamento","dados/local.json","--mesa","Textured PEI Plate")
    assert r.returncode == 0, r.stderr
    resumo = json.loads((out/"estimativa.json").read_text())
    assert [x["stl"] for x in resumo["pecas"]] == [stl.name for stl in stls]
    assert resumo["mesas"] == 1 and resumo["consumo_estimado_g"] > 0
    assert json.loads((out/"filament.json").read_text())["filament_density"] == ["1.21"]


def test_referencias_no_projeto(lab):
    import re
    from urllib.parse import urlsplit
    projeto = preparar(lab, "referencias")
    base = projeto/".agents/skills"
    assert (base/"validar-engenharia/references/biblioteca.md").is_file()
    for arquivo in [*base.glob("*/SKILL.md"), *base.glob("*/references/*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", arquivo.read_text()):
            url = urlsplit(link)
            if url.scheme:
                assert url.scheme == "https" and url.netloc
            elif url.path:
                caminho = (arquivo.parent/url.path).resolve()
                assert caminho.is_relative_to(ROOT/".agents/skills") and caminho.is_file(), link


def test_purga_nao_altera_macros_desconhecidas(lab):
    import runpy
    pasta = preparar(lab, "especial")
    rotina = runpy.run_path(str(pasta/".agents/skills/projetos-3mf/scripts/purga.py"))
    cfg = dict(printer_model="Bambu Lab A2L", printer_settings_id=rotina["A2L_BASE"],
               nozzle_diameter=["0.4"], filament_type=["PLA", "PLA"],
               change_filament_gcode="; controle modificado")
    saida = json.loads(rotina["adjust"](json.dumps(cfg).encode()))
    assert all(saida[k] == v for k,v in cfg.items())
    assert saida["flush_volumes_matrix"] == ["0", "50", "50", "0"]


def rodar(pasta, programa, *args, ok=True):
    r = executar_local(pasta, ".agents/skills/"+programa+".py", *args)
    assert (r.returncode == 0) == ok, r.stderr[-1800:] + r.stdout[-500:]
    return r.stdout


def test_fluxo_projeto(lab):
    pasta = preparar(lab, "fluxo")
    assert "gh project item-list" in (pasta/"AGENTS.md").read_text()
    assert "gh project item-list" in (ROOT/"AGENTS.md").read_text()
    subprocess.run(["gh", "project", "--help"], check=True, capture_output=True)


def test_cad_e_relevo(lab):
    from PIL import Image
    pasta = preparar(lab, "desenho")
    origem = pasta/"modelos/bloco.scad"
    origem.write_text("include <BOSL2/std.scad>\nlado=5;\ncuboid([lado,8,4]);\n")
    stl = pasta/"modelos/bloco.stl"
    rodar(pasta, "geometria-3d/scripts/modelar", origem, stl, "-D", "lado=12")
    bloco = trimesh.load_mesh(stl)
    assert bloco.is_volume and bloco.volume == pytest.approx(384)
    mapa = pasta/"dados/brutos/mapa.png"
    im = Image.new("L", (5, 3))
    im.putpixel((2, 1), 255)
    im.save(mapa)
    relevo = pasta/"modelos/placa.stl"
    args = [mapa, relevo, "--largura", "20", "--base", "2", "--altura", "3"]
    rodar(pasta, "geometria-3d/scripts/relevo", *args)
    m = trimesh.load_mesh(relevo)
    assert m.is_volume and m.body_count == 1 and m.extents == pytest.approx([20, 10, 5])
    rodar(pasta, "geometria-3d/scripts/relevo", *args, ok=False)


def test_vistas(lab):
    from PIL import Image
    pasta = preparar(lab, "vistas")
    base = trimesh.creation.box(extents=(8, 20, 5))
    base.units = "mm"
    base.export(pasta/"modelos/peca.stl")
    trimesh.Scene([base, base.copy().apply_translation([16, 0, 0])]).export(pasta/"modelos/par.3mf")
    script = "renderizacao-3d/scripts/renderizar"
    for arq, vista in [("peca.stl", "perspectiva"), ("par.3mf", "topo")]:
        png = pasta/f"resultados/{vista}.png"
        rodar(pasta, script, "modelos/"+arq, png, "--vista", vista, "--pixels", "80", "--amostras", "4")
        with Image.open(png) as im:
            assert im.size == (80, 80)
            assert im.getpixel((16, 40)) != im.getpixel((40, 40))
            if vista == "topo":
                assert im.getpixel((16, 40))[0] < im.getpixel((40, 40))[0]
    html = pasta/"resultados/par.html"
    rodar(pasta, script, "modelos/par.3mf", html)
    dados = html.read_text()
    assert "<script" in dados and "base64," in dados and "<script src=" not in dados
    rodar(pasta, script, "modelos/peca.stl", "../outra.png", ok=False)


def test_precificacao(lab):
    pasta = preparar(lab, "orcamento")
    dados = json.loads((ROOT/".agents/skills/precificacao-3d/assets/exemplo.json").read_text())
    def orcar(preco):
        (pasta/"dados/tabela.json").write_text(json.dumps(dados))
        return json.loads(rodar(pasta, "precificacao-3d/scripts/precificar", "dados/tabela.json",
                                "--preco", preco, "--lucro", "24.38"))
    r = orcar("250")
    assert r["producao"]["producao"] == 10878
    c = r["canais"]["exemplo"]
    assert c["equilibrio"]["preco"] == 21874
    assert c["meta"]["preco"] == 25000
    assert [c["venda"][k] for k in ("custo", "lucro", "retido", "a_recolher")] == [22562, 2438, 500, 750]
    assert orcar("218.73")["canais"]["exemplo"]["venda"]["lucro"] == -1
    lote = dados["lote"]
    del lote["maquina_h"], lote["watts"]
    lote.update(compra=3100, residual=100, vida_h=1000, kwh=.9)
    dados["canais"]["outro"] = dict(faixas=[
        dict(de=0, ate=200, comissao_pct=0, fixa=100),
        dict(de=200.01, comissao_pct=1, comissao_minima=10)])
    b = orcar("250")
    assert b["producao"] == r["producao"]
    assert b["canais"]["outro"]["equilibrio"]["preco"] == 20001
    assert b["canais"]["outro"]["venda"]["taxas"]["comissao"] == 1000


def test_movimentos(monkeypatch):
    import math
    monkeypatch.syspath_prepend(str(ROOT/".agents/skills/fatiamento-fdm/scripts"))
    from trajetoria import medir
    linhas = """G90
M82
G92 E0
; CHANGE_LAYER
; FEATURE: Outer wall
G1 X3 Y4 E1
G3 I1 J0 Z2 P1
; SKIPPABLE_START
G150.3
G1 X500
; SKIPPABLE_END
G2 X5 I1 J0 E2
G91
M83
G1 X-3 Y-4 E1
; WIPE_START
G1 X1 E-0.4
; WIPE_END""".splitlines()
    r = medir(linhas)
    assert r["extrusao_mm"] == pytest.approx(10+math.pi)
    assert r["deslocamento_mm"] == pytest.approx(math.hypot(math.tau, 2))
    assert r["limpeza_mm"] == 1 and r["retracao_filamento_mm"] == pytest.approx(.4)
    with pytest.raises(ValueError):
        medir(linhas + ["G3 R1 X2"])


def test_comparar_e_precificar(lab):
    pasta = preparar(lab, "lote")
    trimesh.creation.box(extents=(15, 15, 10)).export(pasta/"modelos/cubo.stl")
    script = "fatiamento-fdm/scripts/comparar"
    args = ["modelos/cubo.stl", "resultados/lote", "--maquina", "Bambu Lab A2L 0.4 nozzle",
            "--processo", "0.20mm Standard @BBL A2L", "--processo", "0.16mm Standard @BBL A2L",
            "--filamento", "Bambu PLA Basic @BBL A2L 0.4 nozzle", "--mesa", "Textured PEI Plate"]
    def executar(objetivo, *extras, ok=True):
        return json.loads(rodar(pasta, script, *args, "--objetivo", objetivo, *extras, ok=ok))
    a = executar("tempo", "--sem-suporte")
    assert len(a["casos"]) == 2 and all(not c["reutilizado"] for c in a["casos"])
    rapido = min(a["casos"], key=lambda c: c["tempo_estimado_s"])
    assert rapido["processo"] in a["melhores"]
    for c in a["casos"]:
        bruto = json.loads((pasta/c["estimativa"]).read_text())
        assert bruto["tempo_estimado_s"] == c["tempo_estimado_s"]
        assert bruto["consumo_estimado_g"] == c["consumo_estimado_g"]
        assert c["extrusao_mm"] > 0 and c["deslocamento_mm"] > 0
    b = executar("consumo")
    assert all(c["reutilizado"] for c in b["casos"])
    assert min(b["casos"], key=lambda c: c["consumo_estimado_g"])["processo"] in b["melhores"]
    assert not executar("tempo", "--max-gramas", ".01", ok=False)["melhores"]
    assert executar("tempo", "--processo", "ausente", ok=False)["falhas"].keys() == {"ausente"}
    shutil.copy(ROOT/".agents/skills/precificacao-3d/assets/exemplo.json", pasta/"dados/tabela.json")
    r = json.loads(rodar(pasta, "precificacao-3d/scripts/precificar", "dados/tabela.json",
                         "--estimativa", rapido["estimativa"]))
    assert r["producao"]["gramas"] == rapido["consumo_estimado_g"]
    assert r["producao"]["segundos"] == rapido["tempo_estimado_s"]
    anterior = (pasta/rapido["estimativa"]).parent
    anterior.rename(pasta/"resultados/isolado")
    retomada = executar("deslocamento")
    assert sum(c["reutilizado"] for c in retomada["casos"]) == 1
    (anterior/"saida/plate_1.gcode").write_text("incompleto")
    assert rapido["processo"] in executar("tempo", ok=False)["falhas"]


def test_biblioteca_no_projeto(lab):
    pasta = preparar(lab, "pesquisa")
    script = ".agents/skills/validar-engenharia/scripts/buscar.py"
    for termos, codigo in [("demora e gasta filamento","F6"), ("encaixe apertado","F4"),
                            ("turbulência de entrada","A9"), ("malha convergência","N1")]:
        r = executar_local(pasta, script, termos)
        assert r.returncode == 0 and r.stdout.startswith(codigo+" "), r
    for termos, codigo in [("OpenSCAD paramétrico", "M01"), ("silhueta foto", "M02"),
                            ("fechamento abertura camada", "M03"), ("pico de tensão", "M04"),
                            ("CofR momento", "M05")]:
        r = executar_local(pasta, script, termos)
        assert r.returncode == 0 and r.stdout.startswith(codigo+" "), r
    for codigo in ("F2", "F4", "F6", "F7", "A9"):
        r = executar_local(pasta, script, codigo, "--secao", "2")
        assert r.returncode == 0 and "doi.org/10.3390/" in r.stdout and len(r.stdout)>200, r
    assert executar_local(pasta, script, "../privado", "--secao", "1").returncode != 0
    assert "Sem ficha" in executar_local(pasta, script, "xyzzyqq").stdout

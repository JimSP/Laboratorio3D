from pathlib import Path
import json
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
    for nome in (".agents", "materiais", ".venv"):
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

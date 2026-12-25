"""Integração local em diretórios isolados, sem conta, modelo ou impressora."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT/"plugins/laboratorio3d"
SCRIPT = PLUGIN/"laboratorio.py"


@pytest.fixture
def lab(tmp_path):
    raiz = tmp_path/"Lab com espaço"
    raiz.mkdir()
    for nome in ("ferramentas", "materiais", "plugins", ".agents"):
        shutil.copytree(ROOT/nome, raiz/nome)
    for nome in (".venv", "src"):
        (raiz/nome).symlink_to(ROOT/nome)
    return raiz


def projeto(raiz, nome="peca"):
    subprocess.run([sys.executable, "-I", raiz/"ferramentas/projeto.py", nome], check=True)
    return raiz/"projetos"/nome


def test_preparo(lab):
    p = projeto(lab)
    cfg = p/".codex/config.toml"
    data = cfg.stat().st_mtime_ns
    projeto(lab)
    assert cfg.stat().st_mtime_ns == data
    for arq in [cfg, p/"AGENTS.md"]:
        arq.write_text("# instruções próprias")
    projeto(lab)
    assert cfg.read_text() == (p/"AGENTS.md").read_text() == "# instruções próprias"


def contexto(p):
    raiz = PLUGIN
    cfg = json.loads((raiz/"hooks/hooks.json").read_text())
    cmd = cfg["hooks"]["SessionStart"][0]["hooks"][0]["command"]
    return subprocess.check_output(["sh", "-c", cmd], env=dict(os.environ, PLUGIN_ROOT=str(raiz)),
        text=True, input=json.dumps(dict(cwd=str(p), hook_event_name="SessionStart")))


def test_acompanhamento(lab):
    p = projeto(lab)
    assert not contexto(p)
    programa = p/"ensaios/caso.py"
    destino = p/"resultados/tarefas/caso.py"
    def executar(acao, ok=True):
        r = subprocess.run(["./python-lab", ".agents/skills/planejar-ensaios/scripts/supervisionar.py",
                            acao, "ensaios/caso.py"], cwd=p, capture_output=True, timeout=15, text=True)
        assert (r.returncode == 0) == ok, r.stderr
        return r.stdout
    programa.write_text("print(42)")
    executar("iniciar")
    assert "finalizada" in executar("acompanhar")
    assert "finalizada: 1" in contexto(p)
    assert not contexto(projeto(lab, "outra"))
    programa.write_text("raise SystemExit(7)")
    executar("executar", False)
    assert "interrompida" in executar("acompanhar", False)
    assert "interrompida" in (destino/"andamento.md").read_text()
    (destino/"estado.json").write_text('{"estado":"ativa"}')
    assert "interrompida: 1" in contexto(p)


def test_consultas(lab):
    p = projeto(lab)
    outro = projeto(lab, "vizinho")
    (p/"resultados/salto").symlink_to(outro/"resultados")
    d = p/"resultados/lote"
    d.mkdir()
    (d/"comparacao.json").write_text(json.dumps(dict(objetivo="tempo", limites={}, melhores=["A"],
        casos=[dict(processo="A", tempo_estimado_s=50, consumo_estimado_g=10)], falhas={})))
    (d/"resumo.json").write_text(json.dumps(dict(referencia="A", cenarios={
        "uso":dict(previstos=2, concluidos=1, diferencas={})})))
    (d/"decisao.json").write_text('{"estado":"executando"}')
    (outro/"resultados/resumo.json").write_text((d/"resumo.json").read_text())
    reqs = [("initialize", {}), ("tools/list", {})]
    for nome, pasta in [("material", ""), ("tarefas", ""), ("fatiamento", "lote"), ("campanha", "lote"),
                        ("campanha", "salto"), ("campanha", "../../vizinho/resultados"),
                        ("campanha", str(outro/"resultados")), ("iniciar_impressao", "")]:
        reqs.append(("tools/call", dict(name="consultar_"+nome, arguments={"pasta":pasta} if pasta else {})))
    msgs = [json.dumps(dict(jsonrpc="2.0", id=i, method=m, params=a)) for i,(m,a) in enumerate(reqs)]
    r = subprocess.check_output([sys.executable, "-I", SCRIPT, "mcp"], text=True, cwd=p,
                                input="\n".join(msgs)+"\n", timeout=8)
    dados = [json.loads(l)["result"] for l in r.splitlines()]
    assert len(dados) == len(msgs) and len(dados[1]["tools"]) == 4
    assert dados[2]["structuredContent"]["densidade_g_cm3"] == 1.24
    assert dados[3]["structuredContent"] == {"tarefas":[]}
    assert dados[4]["structuredContent"]["casos"][0]["tempo_estimado_s"] == 50
    assert dados[5]["structuredContent"]["cenarios"]["uso"]["concluidos"] == 1
    assert dados[5]["structuredContent"]["decisao"]["estado"] == "interrompido"
    assert all(v["isError"] for v in dados[6:])


def test_plugin_nativo(lab, tmp_path):
    p = projeto(lab)
    home = tmp_path/"somente-teste"
    cfg = home/".codex"
    cfg.mkdir(parents=True)
    env = dict(os.environ, HOME=str(home), CODEX_HOME=str(cfg))
    # Exclusivamente o projeto descartável de teste.
    (cfg/"config.toml").write_text(f'[projects."{p}"]\ntrust_level = "trusted"\n')
    for i in range(2):
        subprocess.run([sys.executable, "-I", lab/"ferramentas/integracao_codex.py"],
                       check=True, env=env, cwd=lab, timeout=45)
        plugin = next(cfg.glob("plugins/cache/*/laboratorio3d/*/.codex-plugin/plugin.json"))
        if i == 0:
            inicio = plugin.stat().st_mtime_ns
        assert plugin.stat().st_mtime_ns == inicio
    proc = subprocess.Popen(["codex", "app-server"], cwd=p, env=env, text=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    limite = threading.Timer(40, proc.kill)
    def chamar(i, metodo, **params):
        msg = dict(method=metodo, params=params)
        if i is not None:
            msg["id"] = i
        proc.stdin.write(json.dumps(msg)+"\n")
        proc.stdin.flush()
        if i is not None:
            for linha in proc.stdout:
                obj = json.loads(linha)
                if obj.get("id") == i:
                    assert "error" not in obj, obj
                    return obj["result"]
            pytest.fail("Codex encerrou antes de responder a "+metodo)
    try:
        limite.start()
        chamar(0, "initialize", clientInfo=dict(name="teste", version="1.0"),
               capabilities=dict(experimentalApi=True))
        chamar(None, "initialized")
        skills = chamar(1, "skills/list", cwds=[str(p)], forceReload=True)["data"][0]
        nomes = [s["name"].split(":")[-1] for s in skills["skills"] if s["enabled"]]
        assert nomes.count("conduzir-laboratorio") == 1
        assert nomes.count("contexto-tecnico") == 1
        servidores = json.loads(subprocess.check_output(
            ["codex", "mcp", "list", "--json"], cwd=lab, env=env, timeout=20))
        assert any("context7" in s["name"] and s["enabled"] for s in servidores)
        assert all(nomes.count(k.parent.name) == 1 for k in (lab/".agents/skills").glob("*/SKILL.md"))
        hooks = chamar(2, "hooks/list", cwds=[str(p)])["data"][0]["hooks"]
        assert any(h["eventName"] == "sessionStart" and h.get("pluginId") == "laboratorio3d@laboratorio3d-local"
                   for h in hooks)
        assert {"sessionStart", "userPromptSubmit", "stop"} <= {
            h["eventName"] for h in hooks if h.get("pluginId") == "laboratorio3d@laboratorio3d-local"}
        thread = chamar(3, "thread/start", cwd=str(p), ephemeral=True,
                         approvalPolicy="never", sandbox="read-only")["thread"]["id"]
        resposta = chamar(4, "mcpServer/tool/call", threadId=thread, server="laboratorio3d",
                          tool="consultar_material", arguments={})
        assert json.loads(resposta["content"][0]["text"])["densidade_g_cm3"] == 1.24
    finally:
        limite.cancel()
        proc.terminate()
        proc.wait(timeout=5)

import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def test_retomada_e_revisao(tmp_path):
    pasta = tmp_path/"projetos"/"teste"
    pasta.mkdir(parents=True)
    (tmp_path/"ferramentas").mkdir()
    (tmp_path/"ferramentas/python-lab").touch()
    (pasta/"python-lab").symlink_to(tmp_path/"ferramentas/python-lab")
    registro = pasta/"resultados/gestao/estado.json"
    registro.parent.mkdir(parents=True)

    def evento(tipo, continuacao=False):
        msg = dict(cwd=str(pasta), hook_event_name=tipo, stop_hook_active=continuacao)
        return subprocess.check_output([sys.executable, "-I", ROOT/"plugins/laboratorio3d/laboratorio.py",
                                        "contexto"], input=json.dumps(msg), text=True)
    assert "gerir-projetos" in evento("UserPromptSubmit")
    assert json.loads(evento("Stop")) == {}
    registro.write_text(json.dumps(dict(revisar=True, itens={"trava":dict(estado="ativa", pendente=True)},
                                        aviso="offline")))
    assert "sincronização pendente" in evento("SessionStart")
    assert json.loads(evento("Stop"))["decision"] == "block"
    assert json.loads(evento("Stop", True)) == {}
    registro.write_text(json.dumps(dict(revisar=False, itens={"trava":dict(estado="bloqueada")})))
    assert json.loads(evento("Stop")) == {}
    fluxo = pasta/"resultados/fluxo"
    fluxo.mkdir()
    (fluxo/"estado.json").write_text('{"etapa":"retomar"}')
    assert json.loads(evento("Stop"))["decision"]=="block"
    assert json.loads(evento("Stop",True))=={}

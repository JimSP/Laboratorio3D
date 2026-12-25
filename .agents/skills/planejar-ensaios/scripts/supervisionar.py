"""Processo local independente para um ensaio de confiança."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from laboratorio3d.campanha import gravar

raiz = Path.cwd()
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("acao",choices=("iniciar","estado","executar"))
p.add_argument("script",type=Path)
a = p.parse_args()
script = a.script.resolve()
if not script.is_relative_to(raiz/"ensaios") or not script.is_file() or script.suffix!=".py":
    p.error("Use um ensaio local em ensaios/")
pasta = raiz/"resultados"/"tarefas"/script.relative_to(raiz/"ensaios")
if not pasta.resolve().is_relative_to(raiz/"resultados"):
    p.error("Destino fora do projeto")
pasta.mkdir(exist_ok=True,parents=True)
estado = pasta/"estado.json"
trava = (pasta/"ativa").open("a")
try:
    fcntl.flock(trava,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:
    print("Tarefa ativa",pasta)
    sys.exit(0 if a.acao=="estado" else 1)
if a.acao=="estado":
    info = json.loads(estado.read_text()) if estado.exists() else {}
    print("Interrompida" if info.get("estado")=="ativa" else info.get("estado","Sem execução"),pasta)
elif a.acao=="iniciar":
    with (pasta/"historico.log").open("a") as log:
        trava.close()
        filho = subprocess.Popen([raiz/"python-lab",Path(__file__).resolve(),"executar",script],
            stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    print("Supervisor",filho.pid,pasta)
else:
    gravar(estado,dict(estado="ativa",pid=os.getpid(),inicio=time.time()))
    tarefa = subprocess.Popen([raiz/"python-lab",script])
    def parar(*_):
        tarefa.send_signal(signal.SIGINT)
    signal.signal(signal.SIGTERM,parar)
    rc = tarefa.wait()
    gravar(estado,dict(estado="finalizada" if rc==0 else "interrompida",codigo=rc,fim=time.time()))
    sys.exit(rc)

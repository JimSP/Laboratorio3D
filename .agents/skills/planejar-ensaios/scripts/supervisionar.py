"""Processo local independente para um ensaio de confiança."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import NamedTemporaryFile
import time
from laboratorio3d.campanha import gravar

raiz = Path.cwd()
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("acao", choices=("iniciar", "estado", "executar", "acompanhar"))
p.add_argument("script", type=Path)
a = p.parse_args()
script = a.script.resolve()
if not script.is_relative_to(raiz/"ensaios") or not script.is_file() or script.suffix != ".py":
    p.error("Use um ensaio local em ensaios/")
pasta = raiz/"resultados"/"tarefas"/script.relative_to(raiz/"ensaios")
if pasta.resolve() != pasta:
    p.error("Destino fora do projeto")
pasta.mkdir(exist_ok=True, parents=True)
estado = pasta/"estado.json"
chave = pasta/"ativa"
logfile = pasta/"historico.log"
if any(arq.is_symlink() for arq in (estado, chave, logfile)):
    p.error("Use registros locais")

# Transfere a mesma trava ao supervisor para cobrir também o início do processo.
fd = os.environ.pop("LABORATORIO3D_TRAVA", None)
if fd is not None and a.acao == "executar":
    trava = os.fdopen(int(fd), "a")
    if not os.path.samestat(os.fstat(trava.fileno()), chave.stat()):
        p.error("Trava de outro ensaio")
else:
    trava = chave.open("a")
try:
    modo = fcntl.LOCK_SH if a.acao == "acompanhar" else fcntl.LOCK_EX | fcntl.LOCK_NB
    fcntl.flock(trava, modo)
except BlockingIOError:
    print("Tarefa ativa", pasta)
    sys.exit(0 if a.acao == "estado" else 1)

if a.acao in ("estado", "acompanhar"):
    info = json.loads(estado.read_text()) if estado.exists() else {}
    situacao = info.get("estado", "Sem execução")
    print("Interrompida" if situacao == "ativa" else situacao, pasta)
    if a.acao == "acompanhar" and situacao != "finalizada":
        sys.exit(1)
elif a.acao == "iniciar":
    with logfile.open("a") as log:
        filho = subprocess.Popen([raiz/"python-lab", Path(__file__).resolve(), "executar", script],
            stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
            pass_fds=(trava.fileno(),), env=dict(os.environ, LABORATORIO3D_TRAVA=str(trava.fileno())))
    print("Supervisor", filho.pid, pasta)
else:
    inicio = time.time()
    gravar(estado, dict(estado="ativa", pid=os.getpid(), inicio=inicio))
    rc = 1
    try:
        tarefa = subprocess.Popen([raiz/"python-lab", script])
        def parar(*_):
            tarefa.send_signal(signal.SIGINT)
        signal.signal(signal.SIGTERM, parar)
        rc = tarefa.wait()
    finally:
        fim = time.time()
        resultado = "finalizada" if rc == 0 else "interrompida"
        gravar(estado, dict(estado=resultado, codigo=rc, inicio=inicio, fim=fim))
        with NamedTemporaryFile(dir=pasta, delete=False, mode="w", encoding="utf8") as nota:
            nota.write(f"Ensaio {script.name} — execução {resultado} em {fim-inicio:.1f} s.\n\n")
            nota.write("Confira a cobertura e as medidas por cenário antes da decisão.\n" if rc == 0 else
                       "Consulte o [histórico](historico.log) e retome pelos casos pendentes.\n")
        os.replace(nota.name, pasta/"andamento.md")
    sys.exit(rc)

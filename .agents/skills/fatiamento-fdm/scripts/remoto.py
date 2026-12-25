"""Transporte opcional para fatiamento por SSH em outro projeto do laboratório."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

LIMITE = 64*1024**2


def cliente(stl,perfis,mesa,*,destino=None,projeto=None):
    caminho = Path(stl).resolve()
    if not caminho.is_relative_to(Path.cwd()) or caminho.suffix.lower()!=".stl":
        raise ValueError("Use o STL do projeto")
    dados = caminho.read_bytes()
    if not 0<len(dados)<=LIMITE:
        raise ValueError("STL fora do limite de 64 MiB")
    pedido = json.dumps(dict(stl=base64.b64encode(dados).decode(),perfis=perfis,mesa=mesa))
    cmd = ["./python-lab",".agents/skills/fatiamento-fdm/scripts/remoto.py"]
    if destino is not None:
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*",destino) or not re.fullmatch(
                r"/[A-Za-z0-9_./-]+",projeto or "") or ".." in projeto.split("/"):
            raise ValueError("Use alias SSH e caminho absoluto simples")
        cmd = ["ssh","-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes",destino,
               "cd "+projeto+" && "+" ".join(cmd)]
    proc = subprocess.run(cmd,input=pedido,text=True,capture_output=True,timeout=240,check=True)
    r = json.loads(proc.stdout)
    if r["sha256"]!=hashlib.sha256(dados).hexdigest() or r["perfis"]!=perfis or r["mesa"]!=mesa:
        raise ValueError("Retorno não corresponde ao pedido")
    return r


if __name__=="__main__":
    from fatiar import fatiar
    req = json.loads(sys.stdin.buffer.read(2*LIMITE))
    p = req["perfis"]
    if set(p)!={"machine","process","filament"} or any(s.lower().endswith(".json") for s in p.values()):
        raise ValueError("Somente perfis instalados")
    with TemporaryDirectory() as tmp:
        arq = Path(tmp)/"entrada.stl"
        dados = base64.b64decode(req["stl"],validate=True)
        if not 0<len(dados)<=LIMITE:
            raise ValueError("Tamanho inválido")
        arq.write_bytes(dados)
        print(json.dumps(fatiar(arq,Path(tmp)/"lote",p,req["mesa"])))

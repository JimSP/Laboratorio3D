"""Gera e reabre um projeto local no Studio. Sem chamadas a equipamentos."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from projeto import examinar
sys.path.append(str(Path(__file__).resolve().parents[2]/"fatiamento-fdm/scripts"))
from fatiar import APP, BIN, MAC, perfil


def ler_objetos(arquivo):
    with ZipFile(arquivo) as z:
        modelo = ET.fromstring(z.read("3D/3dmodel.model"))
        ids = [x.get("objectid") for x in modelo.findall(".//{*}build/{*}item")]
        dados = ET.fromstring(z.read("Metadata/model_settings.config"))
        cores = {o.get("id"):int(o.find("metadata[@key='extruder']").get("value"))
                 for o in dados.findall("./object")}
        return [cores[k] for k in ids]


def gerar(modelos,pasta,perfis,mesa,cores,indices,matriz=None):
    pasta = Path(pasta).resolve()
    n = len(cores)
    if (not pasta.is_relative_to(Path.cwd()/"resultados") or not modelos or
            not all(Path(m).resolve().is_relative_to(Path.cwd()) and Path(m).suffix.lower()==".stl" for m in modelos)
            or not 2<=n<=4 or len(indices)!=len(modelos) or set(indices)!=set(range(1,n+1))
            or not all(re.fullmatch("#[A-F0-9]{6}",cor) for cor in cores)):
        raise ValueError("Confira arquivos locais, cores e posições de filamento")
    if matriz is not None and (len(matriz)!=n*n or any(type(x)!=int or
            not (x==0 if i//n==i%n else 0<x<=999) for i,x in enumerate(matriz))):
        raise ValueError("Confira volumes direcionais em mm³")
    pasta.mkdir(parents=True)
    def salvar(nome, dados):
        (pasta/nome).write_text(json.dumps(dados))
        return nome
    fil = perfil("filament",perfis["filament"])
    if fil.get("filament_type")!=["PLA"]:
        raise ValueError("Fluxo de uma família de PLA por projeto")
    for k in ["machine","process"]:
        salvar(k+".json",perfil(k,perfis[k]))
    filamentos = [salvar(f"cor-{i}.json",dict(fil,filament_colour=[c],default_filament_colour=[c]))
                  for i,c in enumerate(cores)]
    entradas = []
    for i,m in enumerate(modelos):
        dest = pasta/f"item-{i+1}.stl"
        dest.write_bytes(Path(m).read_bytes())
        entradas.append(dest)
    def studio(*args):
        with tempfile.TemporaryDirectory() as home,(pasta/"studio.log").open("a") as log:
            env = dict(os.environ,HOME=home,XDG_CONFIG_HOME=home,XDG_CACHE_HOME=home)
            if not MAC:
                env.update(LD_LIBRARY_PATH=str(APP/"bin"),LC_ALL="C")
            subprocess.run([APP/BIN,"--datadir",home,"--outputdir",pasta,*args],cwd=pasta,env=env,
                           stdout=log,stderr=subprocess.STDOUT,timeout=180,check=True)
    studio("--load-settings","machine.json;process.json","--load-filaments",";".join(filamentos),
           "--load-filament-ids",",".join(map(str,indices)),"--arrange","1","--orient","0",
           "--curr-bed-type",mesa,"--export-3mf","original.3mf",*entradas)
    entrada = pasta/"original.3mf"
    cfg = examinar(entrada)["parametros"]
    if matriz is not None:
        if len(cfg["flush_volumes_matrix"])!=n*n:
            raise ValueError("Perfil com mais de uma matriz")
        novo = pasta/"transicoes.3mf"
        with ZipFile(entrada) as z,ZipFile(novo,"x") as saida:
            for info in z.infolist():
                b = z.read(info)
                if info.filename=="Metadata/project_settings.config":
                    d = json.loads(b)
                    d["flush_volumes_matrix"] = list(map(str,matriz))
                    b = json.dumps(d).encode()
                saida.writestr(info,b)
        entrada = novo
    studio("--arrange","0","--orient","0","--export-3mf","conferido.3mf",entrada)
    alvo = pasta/"conferido.3mf"
    parametros = examinar(alvo)["parametros"]
    if (ler_objetos(alvo)!=indices or parametros["filament_colour"]!=cores or
            parametros["filament_settings_id"]!=[perfis["filament"]]*n or
            (matriz is not None and list(map(float,parametros["flush_volumes_matrix"]))!=matriz)):
        raise ValueError("Reabertura não preservou a configuração")
    return alvo


def mapear(arquivo, slots):
    """Recebe leitura confirmada pelo operador ou pelo Studio. Sem inferir slots pelo arquivo."""
    cfg = examinar(arquivo)["parametros"]
    mapa = []
    for cor,tipo in zip(cfg["filament_colour"],cfg["filament_type"],strict=True):
        opcoes = [k for k,s in slots.items() if s==dict(cor=cor,tipo=tipo)]
        if len(opcoes)!=1:
            raise ValueError("Slot ausente ou ambíguo. Confira a leitura no Studio.")
        mapa.append(opcoes[0])
    return mapa

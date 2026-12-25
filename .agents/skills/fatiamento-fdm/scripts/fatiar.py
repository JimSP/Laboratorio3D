"""Fatia um ou mais STLs locais mantendo os perfis e o relatório na pasta do ensaio."""
import argparse
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import plistlib
import sys
import shutil
import subprocess
from tempfile import TemporaryDirectory

LAB = Path(__file__).resolve().parents[4]
MAC = sys.platform == "darwin"
BIN = "MacOS/BambuStudio" if MAC else "bin/bambu-studio"
if os.environ.get("BAMBU_ROOT"):
    APP = Path(os.environ["BAMBU_ROOT"]).resolve()
else:
    if MAC:
        bases = [d/"BambuStudio.app/Contents" for d in
                 (Path("/Applications"), Path.home()/"Applications", LAB/".cache")]
    else:
        bases = [Path("/opt/BambuStudio"), Path.home()/"Applications/BambuStudio", LAB/".cache/bambu"]
        instalado = shutil.which("bambu-studio")
        if instalado:
            bases.insert(0, Path(instalado).resolve().parents[1])
    recursos = "Resources" if MAC else "resources"
    APP = next((d for d in bases if os.access(d/BIN, os.X_OK) and (d/recursos/"profiles/BBL").is_dir()), None)
    if APP is None:
        raise SystemExit("Indique BAMBU_ROOT ou execute o setup do laboratório.")
PROFILES = APP/("Resources" if MAC else "resources")/"profiles/BBL"


def perfil(tipo, nome, cadeia=()):
    if nome in cadeia:
        raise ValueError(f"Herança circular em {nome}")
    if not cadeia and nome.lower().endswith(".json"):
        arquivo = Path(nome).resolve()
        if not arquivo.is_relative_to(Path.cwd()/"dados") or not arquivo.is_file():
            raise ValueError("Use perfil exportado em dados/ do projeto ativo.")
        arquivos = [arquivo]
    else:
        pasta = PROFILES / tipo
        arquivos = [p for p in pasta.rglob("*.json") if p.stem == nome]
    if len(arquivos) != 1:
        raise ValueError(f"Perfil ausente ou ambíguo em {tipo} para {nome}")
    dados = json.loads(arquivos[0].read_text())
    base = dados.pop("inherits", None)
    completo = {}
    for pai in ([base] if base else []) + dados.pop("include", []):
        completo.update(perfil(tipo, pai, cadeia + (nome,)))
    resolvido = completo | dados
    if resolvido.get("post_process") not in (None, "", [], [""]):
        raise ValueError("Perfil com pós-processamento externo requer revisão manual.")
    return resolvido


def fatiar(stl, pasta, perfis, mesa, *, organizar=True):
    pasta = pasta.resolve()
    modelos = [stl] if isinstance(stl, Path) else stl
    if not modelos or any(m.suffix.lower() != ".stl" or not m.is_file() for m in modelos):
        raise ValueError("Indique um STL local existente.")
    resolvidos = {tipo: perfil(tipo, nome) for tipo, nome in perfis.items()}
    pasta.mkdir(parents=True, exist_ok=False)
    for tipo, dados in resolvidos.items():
        (pasta / f"{tipo}.json").write_text(json.dumps(dados, indent=2))
    entradas = []
    for indice, origem in enumerate(modelos, 1):
        nome = "modelo.stl" if len(modelos) == 1 else f"modelo_{indice:03}.stl"
        entrada = pasta/nome
        entrada.write_bytes(origem.read_bytes())
        entradas.append(entrada)
    saida = pasta / "saida"
    saida.mkdir()
    with TemporaryDirectory() as home, (pasta/"bambu.log").open("w") as log:
        env = dict(os.environ, HOME=home, XDG_CONFIG_HOME=home, XDG_CACHE_HOME=home)
        if not MAC:
            env.update(LD_LIBRARY_PATH=str(APP/"bin"), LC_ALL="C")
        subprocess.run([APP/BIN, "--datadir", home,
                        "--load-settings", "machine.json;process.json",
                        "--load-filaments", "filament.json", "--arrange", "1" if organizar else "0",
                        "--slice", "0", "--outputdir", saida,
                        "--curr-bed-type", mesa, *entradas],
                       cwd=pasta, env=env, check=True,
                       stdout=log, stderr=subprocess.STDOUT, timeout=180)
    rel = json.loads((saida / "result.json").read_text())
    placas = rel["sliced_plates"]
    if rel["return_code"] != 0 or not placas or len({p["id"] for p in placas}) != len(placas):
        raise ValueError("O Studio não confirmou todas as mesas.")
    if organizar:
        nomes = [o["name"] for placa in placas for o in placa["objects"]]
        if sorted(nomes) != sorted(m.name for m in entradas):
            raise ValueError("Objetos diferentes do conjunto solicitado.")
    else:
        from mesa import conferir
        if len(placas)!=1:
            raise ValueError("O arranjo manual requer uma mesa")
        desvios = conferir(entradas,saida/f"plate_{placas[0]['id']}.gcode")
    massas = [sum(f["total_used_g"] for f in p["filaments"]) for p in placas]
    tempos = [p["total_predication"] for p in placas]
    if any(not 0 < v < float("inf") for v in massas + tempos):
        raise ValueError("Estimativa de massa ou tempo inválida.")
    itens = [dict(stl=m.name, sha256=sha256(e.read_bytes()).hexdigest())
             for m, e in zip(modelos, entradas)]
    if len(itens) == 1:
        resumo = itens[0]
        aviso = placas[0].get("warning_message")
    else:
        resumo = dict(pecas=itens, mesas=len(placas))
        aviso = [p["warning_message"] for p in placas if p.get("warning_message")]
    resumo["gcode_sha256"] = {}
    for placa in placas:
        arquivo = saida/f"plate_{int(placa['id'])}.gcode"
        with arquivo.open("rb") as fd:
            resumo["gcode_sha256"][arquivo.name] = file_digest(fd,"sha256").hexdigest()
    if not organizar:
        resumo["desvios_xy_mm"] = desvios
    resumo.update(perfis=perfis, mesa=mesa, tempo_estimado_s=sum(tempos),
                  consumo_estimado_g=sum(massas), aviso=aviso,
                  versao=(plistlib.loads((APP/"Info.plist").read_bytes())["CFBundleShortVersionString"]
                          if MAC else "sha256:" + sha256((APP/BIN).read_bytes()).hexdigest()))
    (pasta/"estimativa.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False))
    return resumo


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stl", type=Path, nargs="+")
    p.add_argument("destino", type=Path)
    for chave in ("maquina", "processo", "filamento", "mesa"):
        p.add_argument("--"+chave, required=True)
    a = p.parse_args()
    projeto = Path.cwd().resolve()
    stl, destino = [p.resolve() for p in a.stl], a.destino.resolve()
    if not all(m.is_relative_to(projeto) for m in stl) or not destino.is_relative_to(projeto/"resultados"):
        p.error("Use entrada do projeto e destino novo em resultados/.")
    print(json.dumps(fatiar(stl, destino, dict(machine=a.maquina, process=a.processo,
                                              filament=a.filamento), a.mesa), ensure_ascii=False))

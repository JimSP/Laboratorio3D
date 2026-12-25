"""Compara processos na mesma peça e retoma casos íntegros de um lote anterior."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from fatiar import APP, BIN, perfil, fatiar
from trajetoria import medir

OBJETIVOS = {"tempo": "tempo_estimado_s", "consumo": "consumo_estimado_g",
             "deslocamento": "deslocamento_mm"}


def digest(arquivo):
    with arquivo.open("rb") as f:
        h = sha256()
        for bloco in iter(lambda: f.read(1024*1024), b""):
            h.update(bloco)
        return h.hexdigest()


def manifesto(pasta):
    arquivos = ["modelo.stl", "machine.json", "process.json", "filament.json",
                "estimativa.json", "saida/result.json", "saida/plate_1.gcode"]
    return {nome: digest(pasta/nome) for nome in arquivos}


def caso(a, processo, base):
    perfis = dict(machine=a.maquina, process=processo, filament=a.filamento)
    entradas = {k: perfil(k, v) for k, v in perfis.items()}
    chave = sha256(json.dumps([base, entradas, a.mesa], sort_keys=True).encode()).hexdigest()
    pasta = a.destino/chave
    if pasta.is_symlink():
        raise ValueError("Pasta vinculada.")
    reuso = pasta.exists()
    if reuso:
        if manifesto(pasta) != json.loads((pasta/"manifesto.json").read_text()):
            raise ValueError("Arquivos alterados. Preserve o lote e escolha outro destino.")
    else:
        with TemporaryDirectory(dir=a.destino) as temporario:
            nova = Path(temporario)/"fatia"
            fatiar(a.stl, nova, perfis, a.mesa)
            if (digest(nova/"modelo.stl") != base["stl"]
                    or any(json.loads((nova/f"{k}.json").read_text()) != v for k, v in entradas.items())):
                raise ValueError("Entrada alterada durante o fatiamento.")
            (nova/"manifesto.json").write_text(json.dumps(manifesto(nova)))
            nova.rename(pasta)
    estimativa = json.loads((pasta/"estimativa.json").read_text())
    placa, = json.loads((pasta/"saida/result.json").read_text())["sliced_plates"]
    with (pasta/"saida/plate_1.gcode").open() as f:
        medidas = medir(f)
    tempos = placa.get("feature_type_times", {})
    suporte = any("support" in k.lower() and v > 0
                  for d in (tempos, medidas["por_funcao_mm"]) for k, v in d.items())
    razoes = []
    if a.sem_suporte and suporte:
        razoes.append("suporte detectado")
    if a.max_gramas and estimativa["consumo_estimado_g"] > a.max_gramas:
        razoes.append("consumo")
    if a.max_segundos and estimativa["tempo_estimado_s"] > a.max_segundos:
        razoes.append("tempo")
    return dict(estimativa, **medidas, processo=processo, reutilizado=reuso,
                estimativa=str((pasta/"estimativa.json").relative_to(Path.cwd())),
                tempos_por_funcao_s=tempos, suporte=suporte, excluido_por=razoes)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stl", type=Path)
    p.add_argument("destino", type=Path)
    for nome in ("maquina", "filamento", "mesa"):
        p.add_argument("--"+nome, required=True)
    p.add_argument("--processo", required=True, action="append")
    p.add_argument("--objetivo", choices=OBJETIVOS, required=True)
    p.add_argument("--sem-suporte", action="store_true")
    p.add_argument("--max-gramas", type=float)
    p.add_argument("--max-segundos", type=float)
    a = p.parse_args()
    a.stl, a.destino = a.stl.resolve(), a.destino.resolve()
    if (not a.stl.is_relative_to(Path.cwd()) or not a.stl.is_file()
            or not a.destino.is_relative_to(Path.cwd()/"resultados")):
        p.error("Use STL local e lote em resultados/.")
    if len(set(a.processo)) < 2:
        p.error("Informe ao menos dois processos distintos.")
    for valor in (a.max_gramas, a.max_segundos):
        if valor is not None and not (0 < valor < math.inf):
            p.error("Indique limites positivos e finitos.")
    a.destino.mkdir(parents=True, exist_ok=True)
    base = dict(stl=digest(a.stl), studio=digest(APP/BIN),
                fatiador=digest(Path(__file__).with_name("fatiar.py")))
    casos, falhas = [], {}
    for processo in dict.fromkeys(a.processo):
        try:
            casos.append(caso(a, processo, base))
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            falhas[processo] = str(exc)
    campo = OBJETIVOS[a.objetivo]
    candidatos = sorted((c for c in casos if not c["excluido_por"]), key=lambda c: c[campo])
    melhores = [c["processo"] for c in candidatos if c[campo] == candidatos[0][campo]]
    rel = dict(objetivo=a.objetivo, limites=dict(sem_suporte=a.sem_suporte, gramas=a.max_gramas,
               segundos=a.max_segundos), melhores=melhores, casos=casos, falhas=falhas)
    dados = json.dumps(rel, indent=2, ensure_ascii=False, allow_nan=False)
    with TemporaryDirectory(dir=a.destino) as temp:
        arquivo = Path(temp)/"comparacao.json"
        arquivo.write_text(dados)
        arquivo.replace(a.destino/arquivo.name)
    print(dados)
    if falhas or not melhores:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

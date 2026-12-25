"""Inspeção geométrica. O arquivo de origem permanece intocado."""
import json
import argparse
from pathlib import Path
import trimesh

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("modelo", type=Path)
arquivo = p.parse_args().modelo.resolve()
ext = arquivo.suffix.lower()
if not arquivo.is_relative_to(Path.cwd()) or ext not in {".stl", ".3mf"}:
    p.error("Indique um STL em mm ou um 3MF do projeto.")
if ext == ".3mf":
    cena = trimesh.load_scene(arquivo, process=False)
    if not cena.geometry or not cena.units:
        p.error("Geometria vazia ou sem unidade consistente.")
    m = cena.convert_units("mm").to_mesh()
else:
    m = trimesh.load_mesh(arquivo, process=False)
m.merge_vertices()
volume = None
if m.is_volume:
    if m.body_count == 1:
        volume = float(m.volume)
    else:
        partes = m.split(only_watertight=False)
        if all(parte.is_volume for parte in partes):
            solido = trimesh.boolean.union(partes, engine="manifold")
            if solido.is_volume:
                volume = float(solido.volume)
print(json.dumps(dict(dimensoes_mm=m.extents.tolist(), fechado=bool(m.is_watertight),
                      orientacao_consistente=bool(m.is_winding_consistent),
                      componentes=int(m.body_count), volume_mm3=volume), allow_nan=False))

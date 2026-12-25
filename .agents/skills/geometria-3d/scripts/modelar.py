"""Compila um SCAD em STL. Preserva o desenho e a saída anterior."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import trimesh

LAB = Path(__file__).resolve().parents[4]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("origem", type=Path)
p.add_argument("destino", type=Path)
p.add_argument("-D", action="append", default=[], metavar="nome=valor")
a = p.parse_args()
src, dst = a.origem.resolve(), a.destino.resolve()
root = Path.cwd()
if not src.is_file() or src.suffix != ".scad" or not src.is_relative_to(root):
    p.error("Indique um .scad local em modelos/.")
if not dst.is_relative_to(root/"modelos") or dst.suffix != ".stl" or dst.exists() or a.destino.is_symlink():
    p.error("Indique um novo .stl em modelos/.")
dirs = [Path.home()/"Documents/OpenSCAD/libraries/BOSL2",
        Path.home()/".local/share/OpenSCAD/libraries/BOSL2", LAB/".cache/BOSL2"]
if os.environ.get("BOSL2_DIR"):
    dirs = [Path(os.environ["BOSL2_DIR"])]
lib = next((d.resolve() for d in dirs if (d/"std.scad").is_file()), None)
if lib is None:
    p.error("BOSL2 indisponível. Execute o setup.")
native = os.environ.get("OPENSCAD_BIN") or shutil.which("openscad")
mac = Path("/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")
if not native:
    native = next((exe for exe in (mac, Path.home()/mac.relative_to("/")) if os.access(exe, os.X_OK)), None)
args = [item for text in a.D for item in ("-D",text)]
with TemporaryDirectory() as d:
    obj = Path(d)/"saida.stl"
    if native:
        (Path(d)/"BOSL2").symlink_to(lib)
        env = dict(os.environ, OPENSCADPATH=d+os.pathsep+os.getenv("OPENSCADPATH",""))
        subprocess.run([native, "-o", obj, *args, src], env=env, check=True, timeout=240)
    else:
        wasm = os.getenv("OPENSCAD_WASM", str(LAB/".cache/openscad-wasm/openscad.js"))
        subprocess.run(["node", Path(__file__).with_name("scad.mjs"), wasm, lib, src, obj, *args],
                       check=True, timeout=240)
    m = trimesh.load_mesh(obj)
    if not m.is_volume:
        p.error("O resultado não é um volume fechado e orientado.")
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open("xb") as f:
        f.write(m.export(file_type="stl"))
print(dst)

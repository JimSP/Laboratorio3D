"""Importa um STL em mm e prepara uma cena Blender editável com escala e câmera."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile

LAB = Path(__file__).resolve().parents[4]


def motor():
    opcoes = [shutil.which("blender"),"/Applications/Blender.app/Contents/MacOS/Blender",
              Path.home()/"Applications/Blender.app/Contents/MacOS/Blender"]
    for exe in opcoes:
        if exe and os.access(exe,os.X_OK):
            teste = subprocess.run([str(exe),"--version"],capture_output=True,text=True,timeout=25)
            if teste.returncode==0 and teste.stdout.startswith("Blender "):
                versao = teste.stdout.split()[1]
                if tuple(map(int,versao.split(".")[:2])) >= (4,2):
                    return [str(exe),"--background","--factory-startup","--disable-autoexec",
                            "--python-exit-code","1","--python",str(Path(__file__).resolve()),"--"]
    for py in dict.fromkeys([sys.executable,str(LAB/".cache/blender/bin/python"),shutil.which("python3")]):
        if not py or not Path(py).is_file():
            continue
        probe = "import importlib.util as i;raise SystemExit(i.find_spec('bpy') is None)"
        if subprocess.run([py,"-I","-c",probe],capture_output=True).returncode:
            continue
        teste = subprocess.run([py,"-I","-c","import bpy;raise SystemExit(bpy.app.version < (4,2,0))"],
                               capture_output=True,timeout=90)
        if teste.returncode==0:
            return [py,"-I",str(Path(__file__).resolve()),"--"]
    return None


def cena(origem,saida):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.unit_settings.scale_length = .001
    bpy.ops.wm.stl_import(filepath=str(origem),global_scale=1.0,use_scene_unit=False,
                          forward_axis="Y",up_axis="Z")
    p = bpy.context.selected_objects[0]
    p.name = "Peça"
    mat = bpy.data.materials.new("PLA ilustrativo")
    mat.diffuse_color = (.04,.36,.42,1)
    p.data.materials.append(mat)
    centro = sum((p.matrix_world @ Vector(v) for v in p.bound_box),Vector())/8
    tamanho = p.dimensions.length
    bpy.ops.object.camera_add(location=centro+Vector((1,-1.4,.98))*tamanho)
    cam = bpy.context.object
    cam.rotation_euler = (centro-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = tamanho*1.1
    cam.data.clip_end = 8*tamanho
    cam.data.clip_start = tamanho/1000
    sc.camera = cam
    sc.world = bpy.data.worlds.new("Estúdio")
    sc.world.color = (.65,.72,.8)
    bpy.ops.object.light_add(type="AREA",location=centro+Vector((-1,-1,2))*tamanho)
    luz = bpy.context.object
    luz.rotation_euler = (centro-luz.location).to_track_quat("-Z","Y").to_euler()
    luz.data.energy = 70*tamanho*tamanho
    luz.data.shape = "DISK"
    luz.data.size = 2*tamanho
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8
    sc.render.resolution_x = sc.render.resolution_y = 600
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = "//vista.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(saida/"peca.blend"),relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(saida/"peca.blend"),load_ui=False,use_scripts=False)
    sc = bpy.context.scene
    sc.render.filepath = str(saida/"vista.png")
    bpy.ops.render.render(write_still=True)
    dados = dict(mm=list(bpy.data.objects["Peça"].dimensions), escala=sc.unit_settings.scale_length,
                 motor=bpy.app.version_string)
    (saida/"conferencia.json").write_text(json.dumps(dados,ensure_ascii=False))


def executar():
    import argparse
    import numpy as np
    import trimesh
    from PIL import Image
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stl",type=Path)
    p.add_argument("pasta",type=Path)
    args = p.parse_args()
    src,dst = args.stl.resolve(),args.pasta.resolve()
    if not src.is_relative_to(Path.cwd()/"modelos") or src.suffix.lower()!=".stl":
        p.error("Use STL em modelos.")
    if not dst.is_relative_to(Path.cwd()/"resultados") or dst.exists():
        p.error("Use uma pasta nova em resultados.")
    cmd = motor()
    if not cmd:
        p.error("Prepare o motor com o instalador do plugin.")
    m = trimesh.load_mesh(src)
    if not m.is_volume:
        p.error("Confira o sólido.")
    dst.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as d:
        saida = Path(d)/"cena"
        saida.mkdir()
        subprocess.run([*cmd,str(src),str(saida)],check=True,timeout=240)
        r = json.loads((saida/"conferencia.json").read_text())
        if not np.allclose(m.extents,r["mm"],atol=1e-4) or not np.isclose(r["escala"],.001):
            p.error("A escala da cena diverge do STL.")
        with Image.open(saida/"vista.png") as im:
            im.verify()
        saida.rename(dst)
    print(r)


if __name__=="__main__":
    if "--" in sys.argv:
        cena(*map(Path,sys.argv[sys.argv.index("--")+1:]))
    elif sys.argv[1:]==["--detectar"]:
        cmd = motor()
        if cmd:
            print(cmd[0])
        sys.exit(0 if cmd else 1)
    else:
        executar()

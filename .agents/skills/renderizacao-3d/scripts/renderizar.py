"""Gera uma vista ortográfica PNG ou uma montagem giratória HTML local."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import trimesh


VISTAS = {"perspectiva": (.8, -1, .72), "frente": (0, -1, 0),
          "lado": (1, 0, 0), "topo": (0, 0, 1)}


def renderizar(malha, vista, pixels, amostras):
    import mitsuba as mi
    mi.set_variant("scalar_rgb")
    T = mi.ScalarTransform4f
    malha.apply_translation(-malha.bounds.mean(axis=0))
    malha.apply_scale(1 / malha.scale)
    direcao = np.array(VISTAS[vista])
    up = [0, 1, 0] if vista == "topo" else [0, 0, 1]
    camera = T.look_at(origin=3*direcao, target=[0, 0, 0], up=up)
    # Enquadrar a projeção da peça com a mesma escala nos dois eixos.
    xy = malha.vertices @ np.array(camera.matrix)[:3, :2]
    raio = float(np.abs(xy).max()) * 1.12

    def rgb(cor):
        return {"type": "rgb", "value": cor}

    cena = {
        "type": "scene", "integrator": {"type": "path", "max_depth": 5},
        "sensor": {"type": "orthographic", "to_world": camera @ T.scale([raio]*3),
                   "film": {"type": "hdrfilm", "width": pixels, "height": pixels,
                            "filter": {"type": "tent"}}},
        "ambiente": {"type": "constant", "radiance": rgb([.56, .62, .68])},
        "luz": {"type": "rectangle",
                "to_world": T.look_at(origin=[-1, -1.5, 2], target=[0, 0, 0], up=[0, 1, 0]),
                "emitter": {"type": "area", "radiance": rgb([5, 4.8, 4.5])}},
        "recorte": {"type": "directional", "direction": [-1, -.5, -1],
                    "irradiance": rgb([1.1, 1.2, 1.35])},
    }
    if direcao[2] > 0:
        cena["piso"] = {"type": "rectangle",
                        "to_world": T.translate([0, 0, float(malha.bounds[0, 2])-.0001]) @ T.scale(10),
                        "bsdf": {"type": "diffuse", "reflectance": rgb([.68, .7, .73])}}
    with TemporaryDirectory() as pasta:
        ply = Path(pasta)/"modelo.ply"
        malha.export(ply)
        cena["peca"] = {"type": "ply", "filename": str(ply), "face_normals": True,
                        "bsdf": {"type": "roughplastic", "alpha": .28,
                                 "diffuse_reflectance": rgb([.025, .32, .39])}}
        imagem = mi.render(mi.load_dict(cena), spp=amostras, seed=1)
        png = Path(pasta)/"vista.png"
        mi.Bitmap(imagem).convert(mi.Bitmap.PixelFormat.RGB, mi.Struct.Type.UInt8, True).write(str(png))
        return png.read_bytes()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("entrada", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--vista", choices=VISTAS, default="perspectiva")
    p.add_argument("--pixels", type=int, default=800)
    p.add_argument("--amostras", type=int, default=32)
    a = p.parse_args()
    src, dst = a.entrada.resolve(), a.saida.resolve()
    if not src.is_relative_to(Path.cwd()) or src.suffix.lower() not in (".stl", ".3mf"):
        p.error("Use STL em mm ou 3MF do projeto.")
    if (not dst.is_relative_to(Path.cwd()/"resultados") or dst.suffix not in (".png", ".html")
            or dst.exists() or a.saida.is_symlink() or min(a.pixels, a.amostras) < 1):
        p.error("Use um novo PNG ou HTML em resultados/ e parâmetros positivos.")
    cena = trimesh.load_scene(src)
    if src.suffix.lower() == ".3mf":
        cena = cena.convert_units("mm")
    m = cena.to_mesh()
    if m.is_empty or not np.isfinite(m.vertices).all() or not m.scale:
        p.error("Malha vazia ou inválida.")
    if dst.suffix == ".html":
        from trimesh.viewer import scene_to_html
        dados = scene_to_html(trimesh.Scene(m)).encode()
    else:
        dados = renderizar(m, a.vista, a.pixels, a.amostras)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("xb") as f:
        f.write(dados)
    print(dst)


if __name__ == "__main__":
    main()

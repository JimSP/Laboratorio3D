"""Triangula um mapa de alturas em uma placa com verso plano, em mm."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
import trimesh


def placa(mapa, largura, base, altura):
    linhas, colunas = mapa.shape
    passo = largura / (colunas - 1)
    y, x = np.indices(mapa.shape)
    z = base + mapa * (altura / 255)
    topo = np.column_stack((x.ravel()*passo, (linhas-1-y.ravel())*passo, z.ravel()))
    indice = np.arange(mapa.size).reshape(mapa.shape)
    a = indice[:-1, :-1].ravel()
    b, c, d = a+colunas, a+colunas+1, a+1
    faces = np.vstack((np.column_stack((a, b, c)), np.column_stack((a, c, d))))
    borda = np.concatenate((indice[:-1, 0], indice[-1, :-1],
                            indice[:0:-1, -1], indice[0, :0:-1]))
    fundo = topo[borda].copy()
    fundo[:, 2] = 0
    centro = fundo.mean(axis=0)
    vertices = np.vstack((topo, fundo, centro))
    n = np.arange(len(fundo)) + len(topo)
    vizinho = np.roll(n, -1)
    prox = np.roll(borda, -1)
    faces = np.vstack((faces, np.column_stack((borda, n, vizinho)),
                       np.column_stack((borda, vizinho, prox)),
                       np.column_stack((vizinho, n, np.full(len(n), len(vertices)-1)))))
    return trimesh.Trimesh(vertices, faces, process=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mapa", type=Path)
    p.add_argument("destino", type=Path)
    for nome in ("largura", "base", "altura"):
        p.add_argument("--"+nome, type=float, required=True)
    a = p.parse_args()
    src, dst = a.mapa.resolve(), a.destino.resolve()
    if not src.is_relative_to(Path.cwd()) or not dst.is_relative_to(Path.cwd()/"modelos"):
        p.error("Use um mapa local e uma saída em modelos/.")
    if dst.suffix != ".stl" or dst.exists() or a.destino.is_symlink():
        p.error("Escolha um STL novo.")
    if not all(0 < v < float("inf") for v in (a.largura, a.base, a.altura)):
        p.error("Dimensões devem ser positivas e finitas.")
    with Image.open(src) as imagem:
        if min(imagem.size) < 2:
            p.error("O mapa precisa de ao menos duas linhas e duas colunas.")
        mapa = np.asarray(ImageOps.exif_transpose(imagem).convert("L"))
    m = placa(mapa, a.largura, a.base, a.altura)
    if not m.is_volume:
        p.error("Falha na verificação do volume.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("xb") as f:
        f.write(m.export(file_type="stl"))
    print(dst)

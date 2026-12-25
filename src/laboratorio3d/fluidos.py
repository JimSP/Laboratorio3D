"""Execução local de um caso OpenFOAM confiável e integração de cargas superficiais."""
from pathlib import Path
import os
import subprocess
import numpy as np


def rodar(pasta,comandos,timeout):
    caso = Path(pasta).resolve()
    raiz = Path.cwd()/"resultados"
    if caso==raiz or not caso.is_relative_to(raiz) or not (caso/"system/controlDict").is_file():
        raise ValueError("Use uma cópia do caso preparado em resultados/.")
    imagem = subprocess.check_output(["docker","image","inspect","laboratorio3d-openfoam:bookworm",
                                      "--format","{{.Id}}"],text=True).strip()
    permitidos = {"blockMesh","surfaceFeatureExtract","snappyHexMesh","checkMesh","simpleFoam",
                  "pimpleFoam","icoFoam","postProcess","foamToVTK"}
    for i,cmd in enumerate(comandos):
        if not cmd or cmd[0] not in permitidos:
            raise ValueError("Comando não previsto para este fluxo.")
        with (caso/f"{i:02}-{cmd[0]}.log").open("x") as log:
            print(imagem,cmd,file=log,flush=True)
            subprocess.run(["docker","run","--rm","--network","none","--pull=never","--user",
                            f"{os.getuid()}:{os.getgid()}","-v",f"{caso}:/case",imagem,*cmd],
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=timeout)
        if cmd[0]=="checkMesh" and "Mesh OK." not in (caso/f"{i:02}-{cmd[0]}.log").read_text():
            raise ValueError("Qualidade da malha não confirmada.")
    return imagem


def integrar(centros_m,vetores_area_m2,pressao_pa,referencia_m,cisalhamento_pa=None):
    """Normais para fora do sólido, pressão relativa e tração tangencial sobre ele."""
    x,s,p = [np.asarray(v,float) for v in (centros_m,vetores_area_m2,pressao_pa)]
    if x.ndim!=2 or x.shape[1]!=3 or not len(x) or x.shape!=s.shape or p.shape!=(len(x),):
        raise ValueError("Confira faces e escala.")
    f = -p[:,None]*s
    if cisalhamento_pa is not None:
        tau = np.asarray(cisalhamento_pa,float)
        if tau.shape!=s.shape:
            raise ValueError("Falta tração por face.")
        f += tau*np.linalg.norm(s,axis=1)[:,None]
    m = np.cross(x-np.asarray(referencia_m),f)
    if not np.isfinite(f).all() or not np.isfinite(m).all():
        raise ValueError("Campo não finito.")
    return dict(forca_N=f.sum(axis=0).tolist(),momento_Nm=m.sum(axis=0).tolist(),
                inclui_cisalhamento=cisalhamento_pa is not None)

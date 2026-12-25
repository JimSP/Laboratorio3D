"""Confronta as posições dos STLs na mesa com os cordões realmente fatiados."""
import re
from collections import defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
import trimesh
from trajetoria import medir


def conferir(modelos,arquivo):
    atual = None
    pontos = defaultdict(list)
    def ler():
        nonlocal atual
        with arquivo.open() as g:
            for linha in g:
                m = re.match(r"; start printing object, unique label id: (\d+)",linha)
                if m:
                    atual = m[1]
                if linha.startswith("; stop printing object"):
                    atual = None
                yield linha
    def receber(a,b,e,tipo,camada,largura,altura):
        if atual and tipo.lower()=="outer wall" and largura:
            for p in (a,b):
                pontos[atual].append([p[0]-largura/2,p[1]-largura/2,p[0]+largura/2,p[1]+largura/2])
    medir(ler(),receber)
    if len(pontos)!=len(modelos):
        raise ValueError("Não foi possível identificar todas as peças no G-code")
    medido = [np.r_[np.min(v,axis=0)[:2],np.max(v,axis=0)[2:]] for v in pontos.values()]
    nominal = [trimesh.load_mesh(m).bounds[:,:2].ravel() for m in modelos]
    custo = np.max(np.abs(np.array(medido)[:,None,:]-np.array(nominal)),axis=2)
    i,j = linear_sum_assignment(custo)
    # Tolerância usada apenas para identificar a posição, sem inferir precisão física.
    if custo[i,j].max() > .5:
        raise ValueError(f"Posições manuais divergentes em {custo[i,j].max():.2f} mm")
    return custo[i,j].tolist()

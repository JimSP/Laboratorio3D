"""Operações com sólidos do projeto em mm."""
import numpy as np
import trimesh


def transformar(malha,matriz):
    m = np.asarray(matriz,float)
    if (m.shape!=(4,4) or not np.allclose(m[3],[0,0,0,1]) or not np.isfinite(m).all()
            or not np.allclose(m[:3,:3].T@m[:3,:3],np.eye(3)) or not np.isclose(np.linalg.det(m[:3,:3]),1)):
        raise ValueError("Informe uma pose rígida.")
    return malha.copy().apply_transform(m)


def compor(base, adicionar=(), retirar=()):
    """União de nervuras, guias e relevos. Subtração de ferramentas, sulcos e dutos."""
    partes = [base.copy(),*adicionar]
    volume = trimesh.boolean.union(partes,engine="manifold") if len(partes)>1 else partes[0]
    if retirar:
        volume = trimesh.boolean.difference([volume,*retirar],engine="manifold")
    if not volume.is_volume:
        raise ValueError("Sólido vazio ou aberto.")
    return volume


def interferencia(peca,outra,poses):
    """Inspeciona poses de montagem fornecidas. Contato sem volume não conta como penetração."""
    return [float(trimesh.boolean.intersection([transformar(peca,m),outra],engine="manifold").volume)
            for m in poses]


def haste(a,b,largura,espessura):
    """Reforço retangular ou escora entre dois pontos, com eixo local Z ao longo da haste."""
    v = np.subtract(b,a)
    if min(largura,espessura,np.linalg.norm(v))<=0:
        raise ValueError("Dimensões inválidas.")
    m = trimesh.geometry.align_vectors([0,0,1],v/np.linalg.norm(v))
    m[:3,3] = np.add(a,b)/2
    return trimesh.creation.box([largura,espessura,np.linalg.norm(v)],transform=m)

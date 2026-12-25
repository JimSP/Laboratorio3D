"""Propriedades das trajetórias de uma peça e passagem reta em seção retangular."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path

import numpy as np
from shapely import LineString, Point, box, union_all
from shapely.strtree import STRtree
from trajetoria import medir


@dataclass
class Trecho:
    a: list
    b: list
    e: float
    tipo: str
    camada: int
    largura: float
    altura: float

    def area(self):
        if not self.largura or not math.isfinite(self.largura) or self.largura <= 0:
            raise ValueError("Falta largura da linha.")
        return LineString([self.a[:2],self.b[:2]]).buffer(self.largura/2)

    def auxiliar(self):
        return any(t in self.tipo.lower() for t in
                   ("support","skirt","brim","purge","prime","flush","wipe","tower","raft"))


def ler(linhas):
    trechos = []
    medir(linhas, lambda *args: trechos.append(Trecho(*args)))
    if not trechos:
        raise ValueError("Nenhum depósito identificado.")
    return trechos


def propriedades(trechos, diametro, densidade, matriz=None):
    """Massa de filamento, CG e tensor central de linhas com distribuição uniforme."""
    if not all(0 < v < math.inf for v in (diametro,densidade)):
        raise ValueError("Diâmetro e densidade positivos necessários.")
    M = np.eye(4) if matriz is None else np.asarray(matriz, float)
    R = M[:3,:3]
    if (M.shape != (4,4) or not np.isfinite(M).all() or not np.allclose(R.T@R,np.eye(3))
            or not np.isclose(np.linalg.det(R),1.) or not np.allclose(M[3],[0,0,0,1])):
        raise ValueError("Use transformação rígida 4×4 da mesa para a peça.")
    p = [t for t in trechos if not t.auxiliar()]
    if not p:
        raise ValueError("Sem extrusão da peça.")
    massas = np.array([t.e for t in p]) * (math.pi*(diametro/2)**2 * densidade / 1000)
    if any(not t.altura or not 0 < t.altura < math.inf for t in p):
        raise ValueError("Faltou altura para localizar o centro do cordão.")
    ajuste = np.array([[0,0,t.altura/2] for t in p])
    a = (np.array([t.a for t in p])-ajuste) @ R.T + M[:3,3]
    b = (np.array([t.b for t in p])-ajuste) @ R.T + M[:3,3]
    centro = (a+b)/2
    cg = np.average(centro,axis=0,weights=massas)
    d, v = centro-cg, b-a
    momento = (d.T*massas)@d + (v.T*massas)@v/12
    tensor = np.eye(3)*momento.trace()-momento
    return dict(massa_g=float(massas.sum()), cg_mm=cg.tolist(), inercia_cg_g_mm2=tensor.tolist(),
                trechos_peca=len(p), trechos_excluidos=len(trechos)-len(p))


def pontes(trechos):
    por_camada = defaultdict(list)
    for t in trechos:
        por_camada[t.camada].append(t)
    rel = []
    for k, camada in por_camada.items():
        candidatas = [t for t in camada if "bridge" in t.tipo.lower()]
        if not candidatas:
            continue
        anteriores = por_camada.get(k-1, [])
        formas = [t.area() for t in anteriores]
        indice = STRtree(formas)
        for t in candidatas:
            if not t.altura or t.altura <= 0 or not math.isclose(t.a[2],t.b[2],abs_tol=1e-5):
                raise ValueError("Ponte sem altura de camada ou fora do plano.")
            # Critério conservador: eixo de cada ponta coberto pela camada em contato.
            reta = LineString([t.a[:2],t.b[:2]])
            # A altura de um cordão de ponte pode superar o incremento de Z.
            # Considere contato com o topo anterior em toda a espessura extrudada.
            contato = union_all([formas[i] for i in indice.query(reta)
                                 if 0 < t.a[2] - anteriores[i].b[2] <= t.altura + 1e-5])
            livre = reta.difference(contato)
            rel.append(dict(camada=k, inicio=t.a, fim=t.b,
                            apoio_inicio=bool(contato.covers(Point(t.a[:2]))),
                            apoio_fim=bool(contato.covers(Point(t.b[:2]))),
                            maior_vao_mm=max((p.length for p in getattr(livre,"geoms",[livre])), default=0.)))
    return rel


def passagem(trechos, eixo, limites):
    """Projeção do material no retângulo perpendicular ao eixo, ao longo de todo o vão."""
    x,y,z,X,Y,Z = limites
    if not (x<X and y<Y and z<Z and all(map(math.isfinite,limites))):
        raise ValueError("Limites inválidos.")
    base = box(x,y,X,Y)
    total = {"X":(Y-y)*(Z-z), "Y":(X-x)*(Z-z), "Z":base.area}[eixo]
    ocupada = []
    for t in trechos:
        if not t.altura or not 0 < t.altura < math.inf or not math.isclose(t.a[2],t.b[2],abs_tol=1e-5):
            raise ValueError("A seção requer deposição plana com altura informada.")
        baixo, alto = max(z,t.a[2]-t.altura), min(Z,t.a[2])
        if alto <= baixo:
            continue
        inter = t.area().intersection(base)
        if inter.area == 0:
            continue
        if eixo == "Z":
            ocupada.append(inter)
        else:
            i = 1 if eixo == "X" else 0
            ocupada.append(box(inter.bounds[i], baixo, inter.bounds[i+2], alto))
    invadida = union_all(ocupada).area
    return dict(eixo=eixo, secao_mm2=total, livre_reta_mm2=max(0.,total-invadida),
                sem_intrusao=bool(invadida < 1e-9))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arquivo", type=Path)
    p.add_argument("--diametro",type=float,required=True)
    p.add_argument("--densidade",type=float,required=True)
    p.add_argument("--matriz",type=json.loads)
    p.add_argument("--eixo",choices="XYZ")
    p.add_argument("--canal",nargs=6,type=float)
    a = p.parse_args()
    if not a.arquivo.resolve().is_relative_to(Path.cwd()) or bool(a.eixo)!=bool(a.canal):
        p.error("Use G-code local. Para canal, indique eixo e limites.")
    with a.arquivo.open() as f:
        linhas = ler(f)
    resultado = propriedades(linhas,a.diametro,a.densidade,a.matriz)
    resultado["pontes"] = pontes(linhas)
    if a.canal:
        resultado["canal"] = passagem(linhas,a.eixo,a.canal)
    print(json.dumps(resultado, allow_nan=False))

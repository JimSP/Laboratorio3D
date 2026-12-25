"""Requisitos no referencial da montagem em mm. Toda comparação usa o sólido exportado."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from shapely.geometry import Polygon
import trimesh


def numero(v):
    if isinstance(v, bool) or not isinstance(v, (float, int)) or not np.isfinite(v):
        raise ValueError("Informe um número finito.")
    return float(v)


def corte(m, z):
    sec = m.section(plane_origin=[0, 0, numero(z)], plane_normal=[0, 0, 1])
    if sec is None:
        return [], []
    linhas = [a[:, :2] for a in sec.discrete]
    poligonos = [Polygon(a) for a in linhas]
    furos = []
    for p in poligonos:
        if not p.is_valid:
            raise ValueError("Corte ambíguo. Escolha uma seção interna.")
        if sum(q.contains(p) and q.area > p.area for q in poligonos) % 2:
            furos.append(p)
    return linhas, furos


def furos(m, regra):
    centros = np.asarray(regra["centros"], float)
    z, diam, tol = map(numero, (regra["z"], regra["diametro"], regra["tolerancia"]))
    if (centros.ndim != 2 or centros.shape[1] != 2 or not len(centros)
            or not np.isfinite(centros).all() or len(np.unique(centros, axis=0)) != len(centros)
            or not 0 <= tol < diam / 2):
        raise ValueError("Confira centros, diâmetro e tolerância da interface.")
    _, internos = corte(m, z)
    reais = np.array([list(p.centroid.coords)[0] for p in internos]).reshape(-1, 2)
    dist = np.linalg.norm(centros[:, None] - reais[None, :], axis=2)
    i, j = linear_sum_assignment(dist)
    erros = []
    for a, b in zip(i, j):
        p = internos[b]
        maior = np.linalg.norm(np.array(p.exterior.coords) - reais[b], axis=1).max()
        menor = p.centroid.distance(p.exterior) if p.contains(p.centroid) else 0.
        erros.append(max(dist[a, b], abs(2*maior-diam), abs(2*menor-diam)))
    return dict(ok=bool(len(centros) == len(internos) and max(erros, default=np.inf) <= tol),
                previstos=centros.tolist(), observados=reais.tolist(), z=z,
                desvio_mm=float(dist[i,j].max()) if len(i) else None,
                diametro=diam, tolerancia=tol)


def passagem(m, trechos, regra):
    """Menor diâmetro circular livre por camada, no eixo exigido, incluindo suportes."""
    pontos = np.asarray(regra["centros"], float)
    baixo, alto = map(numero, regra["intervalo_z"])
    d = numero(regra["passagem"])
    dx, dy = map(numero, regra["translacao_xy"])
    if not m.bounds[0,2] <= baixo < alto <= m.bounds[1,2] or not 0 < d <= regra["diametro"]:
        raise ValueError("Confira a passagem e a extensão de montagem.")
    # Só translação. Confira a posição pelos limites depositados do corpo.
    a = np.array([t.a for t in trechos], float)
    b = np.array([t.b for t in trechos], float)
    w = np.array([t.largura for t in trechos], float)
    h = np.array([t.altura for t in trechos], float)
    if (not len(a) or not np.isfinite(np.c_[a,b,w,h]).all() or min(h)<=0 or min(w)<=0
            or not np.allclose(a[:,2],b[:,2],rtol=0,atol=1e-5)):
        raise ValueError("Trajetória incompleta ou fora do plano.")
    corpo = np.array([not t.auxiliar() for t in trechos])
    limites = np.array([(np.minimum(a,b)[:,:2]-w[:,None]/2)[corpo].min(0),
                        (np.maximum(a,b)[:,:2]+w[:,None]/2)[corpo].max(0)])
    if np.max(abs(m.bounds[:,:2]+[dx,dy]-limites)) > .5:
        raise ValueError("Confirme a posição e orientação do modelo na mesa.")
    z = a[:,2] + m.bounds[0,2]
    idx = (z>baixo+1e-7) & (z-h<alto-1e-7)
    if not idx.any():
        raise ValueError("Sem camadas no intervalo.")
    u = a[idx,:2]
    v = b[idx,:2]-u
    vv = (v*v).sum(1)
    livres = []
    for p in pontos + [dx,dy]:
        s = np.divide(((p-u)*v).sum(1),vv,out=np.zeros_like(vv),where=vv>0).clip(0,1)
        livres.append(2*np.linalg.norm(p-u-v*s[:,None],axis=1)-w[idx])
    diam = np.maximum(0,np.min(livres,axis=0))
    serie = []
    fim = baixo
    for topo in np.unique(z[idx]):
        linhas = z[idx] == topo
        if topo-h[idx][linhas].max() > fim+1e-5:
            raise ValueError("Intervalo de deposição incompleto.")
        fim = topo
        serie.append([float(topo),float(diam[linhas].min())])
    if fim < alto-1e-5:
        raise ValueError("Faltam camadas até o topo da interface.")
    return dict(ok=bool(diam.min() >= d), minimo_mm=float(diam.min()), necessario_mm=d, serie=serie)


def conferir(m, regras, trechos=None):
    if not m.is_volume:
        raise ValueError("Recupere a geometria fechada e orientada.")
    itens = []
    for r in regras:
        tipo = r["tipo"]
        if tipo == "furos":
            itens.append(dict(nome=r["nome"],tipo=tipo,**furos(m,r)))
            if "passagem" in r:
                dados = passagem(m,trechos,r) if trechos else dict(ok=False, motivo="Falta G-code")
                itens.append(dict(nome=r["nome"],tipo="passagem",**dados))
        elif tipo == "dimensao":
            x = float(m.extents["XYZ".index(r["eixo"])]) if r["eixo"] in ("X","Y","Z") else None
            a,b = map(numero,r["intervalo"])
            if x is None or not 0 < a <= b:
                raise ValueError("Confira o eixo e os limites.")
            itens.append(dict(nome=r["nome"],tipo=tipo,ok=a<=x<=b,valor=x,limites=[a,b]))
        elif tipo in ("livre","material"):
            # Gabarito para canais, batentes, dentes, nervuras e áreas de apoio.
            limites = np.array(r["caixa"],float)
            if limites.shape!=(2,3) or not np.isfinite(limites).all() or (limites[1]<=limites[0]).any():
                raise ValueError("Delimite a região de controle.")
            g = trimesh.creation.box(bounds=limites)
            op = trimesh.boolean.intersection if tipo=="livre" else trimesh.boolean.difference
            volume = abs(float(op([g,m],engine="manifold").volume))
            itens.append(dict(nome=r["nome"],tipo=tipo,ok=volume==0.,desvio_mm3=volume))
        else:
            raise ValueError(f"Controle desconhecido: {tipo}")
    return itens

"""Seções paramétricas no plano YZ. Extrusão ao longo de X, em mm."""

import numpy as np
from shapely.geometry import box, Point, LineString, Polygon
from shapely import union_all
from shapely.geometry.polygon import orient
import trimesh

FORMAS = {
    "G01": "Maciça",
    "G02": "T invertido",
    "G03": "Perfil I",
    "G04": "Canal U",
    "G05": "Caixa fechada",
    "G06": "Tubo circular",
    "G07": "L com raio",
    "G08": "Mão francesa",
    "G09": "Diagonal em X",
    "G10": "Treliça triangular",
    "G11": "Multicelular",
    "G12": "Janela com raio",
}


def secao(codigo, largura=30.0, altura=20.0, parede=2.0, raio=None):
    """Em G06 largura é o diâmetro. Em G07 e G12 o raio é interno."""
    b, h, t = map(float, (largura, altura, parede))
    if codigo not in FORMAS or not np.isfinite([b, h, t]).all() or min(b, h, t) <= 0:
        raise ValueError("Confira código e medidas em mm")
    if codigo == "G06":
        h = b
    if codigo != "G01" and min(b, h) <= 2 * t:
        raise ValueError("Não há vão para as paredes")
    r = min(t, (min(b, h) - 2 * t) / 3) if raio is None else float(raio)
    if raio is not None and codigo not in ("G07", "G12"):
        raise ValueError("Raio disponível em G07 e G12")
    externo = box(0, 0, b, h)
    fundo = box(0, 0, b, t)
    topo = box(0, h - t, b, h)
    lateral = box(0, 0, t, h)
    centro = box((b - t) / 2, 0, (b + t) / 2, h)
    interno = box(t, t, b - t, h - t)
    if codigo == "G01":
        p = externo
    elif codigo in ("G02", "G03"):
        p = union_all([fundo, centro] + ([topo] if codigo == "G03" else []))
    elif codigo == "G04":
        p = externo.difference(box(t, t, b - t, h + t))
    elif codigo == "G05":
        p = externo.difference(interno)
    elif codigo == "G06":
        c = Point(b / 2, b / 2)
        p = c.buffer(b / 2, quad_segs=96).difference(c.buffer(b / 2 - t, quad_segs=96))
    elif codigo == "G07":
        if not 0 <= r < min(b, h) - t:
            raise ValueError("Raio fora da seção")
        p = lateral.union(fundo)
        if r:
            p = p.union(
                box(t, t, t + r, t + r).difference(
                    Point(t + r, t + r).buffer(r, quad_segs=32)
                )
            )
    elif codigo == "G08":
        p = Polygon([(0, 0), (b, 0), (0, h)])
    elif codigo in ("G09", "G10"):
        linhas = (
            [[(0, 0), (b, h)], [(0, h), (b, 0)]]
            if codigo == "G09"
            else [[(0, 0), (b / 2, h), (b, 0)]]
        )
        p = union_all(
            [fundo, topo]
            + [LineString(l).buffer(t / 2, join_style="mitre") for l in linhas]
        ).intersection(externo)
        if len(p.interiors) != (2 if codigo == "G09" else 1):
            raise ValueError("As diagonais fecharam a abertura")
    elif codigo == "G11":
        if b <= 3 * t:
            raise ValueError("A alma central fecha a seção")
        p = externo.difference(interno).union(centro)
    else:
        if not 0 <= r < (min(b, h) - 2 * t) / 2:
            raise ValueError("Raio fora da seção")
        vazio = (
            box(t + r, t + r, b - t - r, h - t - r).buffer(r, quad_segs=32)
            if r
            else interno
        )
        p = externo.difference(vazio)
    if p.geom_type != "Polygon" or not p.is_valid or p.is_empty:
        raise ValueError("Seção inválida ou desconectada")
    return orient(p, sign=1.0)


def propriedades(p):
    """Integra pelos contornos orientados, descontando furos, em torno do centroide."""
    y, z = p.centroid.coords[0]
    iy = iz = iyz = 0.0
    p = orient(p, sign=1.0)
    for contorno in [p.exterior, *p.interiors]:
        pontos = np.array(contorno.coords) - [y, z]
        a, b = pontos[:-1].T
        c, d = pontos[1:].T
        w = a * d - c * b
        iy += w @ (b * b + b * d + d * d) / 12
        iz += w @ (a * a + a * c + c * c) / 12
        iyz += w @ (2 * a * b + a * d + c * b + 2 * c * d) / 24
    return dict(
        area_mm2=p.area,
        centro_yz_mm=[y, z],
        I_y_mm4=float(iy),
        I_z_mm4=float(iz),
        produto_yz_mm4=float(iyz),
        I_y_por_area_mm2=float(iy / p.area),
    )


def modelo(p, comprimento):
    if not 0 < comprimento < float("inf"):
        raise ValueError("Comprimento inválido")
    m = trimesh.creation.extrude_polygon(p, comprimento, engine="manifold")
    m.vertices = m.vertices[:, [2, 0, 1]]
    if not m.is_volume or not np.isclose(m.volume, p.area * comprimento, rtol=1e-5):
        raise ValueError("Confira a triangulação da seção")
    return m

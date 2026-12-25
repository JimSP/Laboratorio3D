"""Caso aerodinâmico de meia envergadura ou continuação transiente."""

import argparse
from pathlib import Path
import numpy as np
import trimesh
from laboratorio3d.aeronave import grade, calcular, transiente
from laboratorio3d.geometria import compor


def controle():
    def parte(tamanho, pos):
        return trimesh.creation.box(tamanho).apply_translation(pos)

    return compor(
        parte([120, 8, 8], [60, 0, 0]),
        [
            parte([32, 160, 4], [42, 0, 0]),
            parte([16, 64, 4], [108, 0, 0]),
            parte([12, 4, 20], [110, 0, 10]),
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    entradas = parser.add_mutually_exclusive_group(required=True)
    entradas.add_argument("--controle", action="store_true")
    entradas.add_argument("--modelo", type=Path)
    entradas.add_argument("--reiniciar", type=Path)
    for nome in ("passo", "afastamento", "area", "corda", "velocidade", "alfa", "dt"):
        parser.add_argument("--" + nome, type=float)
    parser.add_argument("--referencia", type=float, nargs=2)
    parser.add_argument("--nu", type=float, help="Viscosidade cinemática em m²/s")
    parser.add_argument("--rho", type=float, help="Densidade em kg/m³")
    parser.add_argument("--passos", type=int, default=160)
    parser.add_argument("--janela", type=int, default=25)
    parser.add_argument(
        "--esquema", choices=["upwind", "limitedLinearV 1"], default="upwind"
    )
    a = parser.parse_args()
    if a.reiniciar:
        if a.nu is not None or a.rho is not None:
            parser.error("O reinício preserva o fluido do caso estacionário")
        if not a.dt:
            parser.error("Informe dt em segundos")
        r = transiente(a.reiniciar, a.destino, a.dt, a.passos, a.janela)
    else:
        if a.controle:
            pontos, solido = grade(controle(), 2, 360)
            area, corda, ref = 0.00512, 0.032, [0.04, 0.0]
        else:
            if not a.modelo.resolve().is_relative_to(Path.cwd()):
                parser.error("Use modelo do projeto")
            if a.modelo.suffix == ".npz":
                with np.load(a.modelo, allow_pickle=False) as z:
                    pontos, solido = z["pontos"], z["solido"]
            else:
                if not a.passo or not a.afastamento:
                    parser.error("Informe passo e afastamento em mm")
                pontos, solido = grade(
                    trimesh.load_mesh(a.modelo), a.passo, a.afastamento
                )
            area, corda, ref = a.area, a.corda, a.referencia
            if not area or not corda or ref is None:
                parser.error("Informe área, corda e referência em SI")
        if a.velocidade is None or a.alfa is None:
            parser.error("Informe velocidade e alfa")
        r = calcular(
            a.destino,
            pontos,
            solido,
            velocidade=a.velocidade,
            alfa=a.alfa,
            referencia=ref,
            area=area,
            rho=1.225 if a.rho is None else a.rho,
            nu=1.48e-5 if a.nu is None else a.nu,
            corda=corda,
            iteracoes=a.passos,
            esquema=a.esquema,
            janela=a.janela,
        )
    for k in (
        "celulas",
        "Re",
        "CDfriction",
        "CDpressao",
        "CL",
        "CD",
        "Cm",
        "drift_CL",
        "drift_CD",
        "drift_Cm",
        "res_p",
        "Co_max",
    ):
        if k in r:
            print(k, r[k])


if __name__ == "__main__":
    main()

"""Gera amostra de seção para inspeção e fatiamento. Unidades em mm."""

import argparse
from pathlib import Path
from laboratorio3d.formas import FORMAS, secao, propriedades, modelo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codigo", choices=FORMAS)
    parser.add_argument("destino", type=Path)
    for nome, padrao in [
        ("comprimento", 60.0),
        ("largura", 30.0),
        ("altura", 20.0),
        ("parede", 2.0),
        ("raio", None),
    ]:
        parser.add_argument("--" + nome, type=float, default=padrao)
    a = parser.parse_args()
    dst = a.destino.resolve()
    if dst.suffix != ".stl" or not dst.is_relative_to(Path.cwd() / "modelos"):
        parser.error("Escolha um STL novo em modelos/")
    p = secao(a.codigo, a.largura, a.altura, a.parede, a.raio)
    m = modelo(p, a.comprimento)
    with dst.open("xb") as f:
        f.write(m.export(file_type="stl"))
    print(FORMAS[a.codigo], propriedades(p))
    print(
        "Medidas do sólido nominal. Confira orientação e trajetórias antes de interpretar a rigidez."
    )


if __name__ == "__main__":
    main()

"""Controle digital de tração. Efeitos da geometria e do perfil sobre rigidez, material e tempo."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np
import trimesh
from laboratorio3d.geometria import compor
from laboratorio3d.estrutura import tracao

sys.path.append(str(Path(__file__).resolve().parents[2] / "fatiamento-fdm/scripts"))
from deposito import ler, propriedades, pontes

sys.path.append(str(Path(__file__).resolve().parents[2] / "precificacao-3d/scripts"))
from precificar import produzir
from fatiar import fatiar
from comparar import manifesto


def integrar(pasta, *, diametro, densidade, funcao, custos=None, matriz=None):
    """Um único objeto e material. O projeto define a física a partir da deposição."""
    pasta = Path(pasta).resolve()
    if not pasta.is_relative_to(Path.cwd() / "resultados"):
        raise ValueError("Use a pasta local da variante")
    estimativa = json.loads((pasta / "estimativa.json").read_text())
    arquivos = manifesto(pasta)
    if arquivos["modelo.stl"] != estimativa["sha256"] or (
        (pasta / "manifesto.json").exists()
        and arquivos != json.loads((pasta / "manifesto.json").read_text())
    ):
        raise ValueError("Entradas alteradas. Confira a revisão do fatiamento")
    (placa,) = json.loads((pasta / "saida/result.json").read_text())["sliced_plates"]
    (objeto,) = placa["objects"]
    with (pasta / "saida" / f"plate_{placa['id']}.gcode").open() as arquivo:
        ts = ler(arquivo)
    fisica = propriedades(ts, diametro, densidade, matriz)
    resumo = dict(
        arquivos=arquivos,
        sha256=estimativa["sha256"],
        perfis=estimativa["perfis"],
        aviso=estimativa.get("aviso"),
        fisica=fisica,
        pontes=pontes(ts),
        tempos_s=placa.get("feature_type_times", {}),
        camadas=len({t.b[2] for t in ts}),
        gramas=estimativa["consumo_estimado_g"],
        segundos=estimativa["tempo_estimado_s"],
    )
    if custos is not None:
        if int(custos["lote"]["unidades"]) != 1:
            raise ValueError("Use os custos da mesma unidade fatiada")
        resumo["custo_centavos"] = produzir(custos["lote"], custos["kit"], estimativa)
    resumo["funcao"] = funcao(
        [t for t in ts if not t.auxiliar()], objeto["bbox"], fisica
    )
    if not resumo["funcao"]:
        raise ValueError("Faltou resposta funcional")
    return resumo


def avaliar(stl, pasta, perfis, mesa, *, dimensoes, passos, E, nu, carga):
    """Placa plana com extremos em X. Gera a malha de cada opção a partir da sua extrusão."""
    fatiar(Path(stl), pasta, perfis, mesa)

    def resposta(ts, b, fisica):
        if not np.allclose([b["width"], b["depth"]], dimensoes, atol=0.001):
            raise ValueError("Confira forma ou orientação na mesa")
        medidas = {}
        for passo in passos:
            forma = tuple(round(d / passo) for d in dimensoes)
            if not np.allclose(np.array(forma) * passo, dimensoes):
                raise ValueError("A grade não cobre exatamente a placa")
            dado = tracao(ts, [b["x"], b["y"]], forma, passo, E, nu, carga)
            (pasta / f"controle-{passo}.json").write_text(
                json.dumps(dado, allow_nan=False)
            )
            medidas[str(passo)] = dado["fem_mm"]
        return medidas

    ficha = json.loads(Path("materiais/bambu-pla-basic-v3.json").read_text())
    custos = json.loads(
        (
            Path(__file__).resolve().parents[2] / "precificacao-3d/assets/exemplo.json"
        ).read_text()
    )
    r = integrar(
        pasta,
        diametro=ficha["impressao_tds"]["diametro_mm"],
        densidade=ficha["densidade_g_cm3"],
        funcao=resposta,
        custos=custos,
    )
    from carregar import controle

    r["extensao_mm"] = r["funcao"]
    r["cargas"] = {}
    for passo in passos:
        res = controle(pasta, passo, pressao_MPa=-0.0001, torque_Nmm=1.0, pega_mm=4.0)
        (pasta / f"cargas-{passo}.json").write_text(json.dumps(res, allow_nan=False))
        r["cargas"][str(passo)] = res
    return r


def placa(altura, comprimento, largura, incremento, y):
    base = trimesh.creation.box([60, 12, altura])
    reforcos = []
    if incremento:
        reforcos = [
            trimesh.creation.box(
                [comprimento, largura, incremento + 0.1]
            ).apply_translation([0, y, altura / 2 + (incremento - 0.1) / 2])
        ]
    return compor(base, reforcos, [trimesh.creation.box([10, 4, 10])])


def comparar(casos, referencia):
    """Preserva cada alternativa, os avisos e a diferença em cada malha."""

    def medidas(v):
        return dict(
            gramas=v["gramas"],
            segundos=v["segundos"],
            **{"extensao_" + k: v for k, v in v["extensao_mm"].items()},
        )

    base = medidas(casos[referencia])
    diferencas = {}
    for nome, r in casos.items():
        if "falha" in r:
            continue
        atual = medidas(r)
        if atual.keys() != base.keys() or not all(
            0 < x < float("inf") for x in atual.values()
        ):
            raise ValueError("Compare a mesma grandeza em cada grade")
        diferencas[nome] = {k: atual[k] - v for k, v in base.items()}
    return dict(referencia=referencia, casos=casos, diferencas=diferencas)


FORMAS = {
    "nervura": (2, 60, 2, 1.9, 4),
    "sem": (2, 0, 0, 0, 0),
    "local": (2.4, 16, 12, 0.96, 0),
    "leve": (2.16, 16, 12, 0.96, 0),
}


def relatar(pasta, casos):
    resultado = comparar(casos, "nervura20")
    (pasta / "comparacao.json").write_text(
        json.dumps(resultado, indent=2, allow_nan=False)
    )
    texto = [
        "# Tração axial de 10 N",
        "",
        "Placa de 60 × 12 mm com abertura de 10 × 4 mm. A2L, PLA Basic, mesa texturizada.",
        "Tempo e massa estimados pelo fatiador. Alongamento calculado a partir da deposição.",
        "Extremidade fixa em X mínimo. Carga distribuída na seção oposta. E XY da ficha, Poisson 0,30 assumido.",
        "Menor alongamento sob a mesma carga indica maior rigidez axial no modelo.",
        "A projeção em cascas deixa de fora flexão excêntrica, ruptura e adesão entre camadas.",
        "",
        "| Desenho e perfil | Camadas | g | s | Extensão em mm na grade 2 mm | Na grade 1 mm | Aviso |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for k, r in casos.items():
        if "falha" in r:
            texto.append(f"| {k} | — | — | — | — | — | {r['falha']} |")
            continue
        e = r["extensao_mm"]
        texto.append(
            f"| {k} | {r['camadas']} | {r['gramas']:.4f} | {r['segundos']:.1f} | {e['2.0']:.7f} | {e['1.0']:.7f} | {r.get('aviso') or ''} |"
        )
    texto += [
        "",
        "## Efeitos medidos no fatiamento e na simulação",
        "",
        "20 e 24 indicam perfis de 0,20 e 0,24 mm. Cada perfil altera um conjunto de parâmetros.",
        "Nervura longitudinal e sem nervura usam base de 2 mm. O reforço local mede 16 × 12 × 0,96 mm. Sua base passa de 2,40 para 2,16 mm na versão leve.",
        "",
    ]

    texto.extend(
        [
            "",
            "## Economia e fabricação",
            "",
            "Custos fictícios de impressão por peça, em centavos. Massa da peça calculada sem auxiliares, separada do consumo do fatiador.",
            "",
        ]
    )
    for k, v in casos.items():
        if "custo_centavos" in v:
            texto.append(
                f"- {k} · {v['custo_centavos']['impressao_por_kit']} centavos, {v['fisica']['massa_g']:.4f} g na peça, {len(v['pontes'])} trajetos de ponte."
            )
    texto += [
        "",
        "## Resposta da mesma placa a outras cargas",
        "",
        "Exemplos independentes com uma extremidade fixa. Pressão de 100 Pa sobre a região ocupada ou torque de 1 N mm nos últimos 4 mm. Picos locais dependem da grade. A projeção é uma aproximação da rigidez em flexão.",
        "",
        "| Desenho | Grade mm | Carga | Deslocamento máximo mm | Tração máxima MPa | Cisalhamento local máximo MPa |",
        "|---|---:|---|---:|---:|---:|",
    ]
    for k, v in casos.items():
        if not v.get("cargas"):
            texto.append(f"| {k} | — | sem resultado | — | — | — |")
        for h, gr in v.get("cargas", {}).items():
            for t, d in gr.items():
                texto.append(
                    f"| {k} | {h} | {t} | {d['max_mm']:.6f} | {d['tracao_MPa']:.5f} | {d['cisalhamento_MPa']:.5f} |"
                )
    texto.extend(["", "## Comparações controladas", ""])

    def contraste(a, b):
        x, y = casos[a], casos[b]
        if "falha" in x or "falha" in y:
            return

        def paredes(r):
            return sum(r["tempos_s"].get(k, 0) for k in ("Inner wall", "Outer wall"))

        d = y["extensao_mm"]["1.0"] / x["extensao_mm"]["1.0"] - 1
        texto.append(
            f"- {a} → {b} · {y['gramas'] - x['gramas']:+.4f} g, {y['segundos'] - x['segundos']:+.1f} s, {d:+.2%} de alongamento. A parcela de paredes variou {paredes(y) - paredes(x):+.1f} s."
        )

    for k in FORMAS:
        contraste(k + "20", k + "24")
    for sufixo in ("20", "24"):
        contraste("nervura" + sufixo, "sem" + sufixo)
        contraste("nervura" + sufixo, "local" + sufixo)
        contraste("local" + sufixo, "leve" + sufixo)
    texto += ["", "## Proposta para a peça de controle", ""]
    contraste("nervura20", "leve24")
    d = resultado["diferencas"].get("leve24")
    if (
        d
        and all(v < 0 for v in d.values())
        and not any(casos[k].get("aviso") for k in ("leve24", "nervura20"))
    ):
        texto.append(
            "Para reduzir tempo mantendo rigidez axial próxima à referência, proponho a versão leve no perfil 24. A diferença tem o mesmo sinal nas duas grades. Ganhos pequenos em massa ou rigidez podem desaparecer na fabricação."
        )
    else:
        texto.append(
            "O par de referência e versão leve exige revisão das diferenças, falhas e avisos antes de atribuir ganho simultâneo."
        )
    a, b = [casos[n].get("cargas", {}) for n in ("nervura20", "leve24")]
    if a and a.keys() == b.keys():
        for t in ("pressao", "torcao"):
            variacoes = [b[h][t]["max_mm"] / a[h][t]["max_mm"] - 1 for h in a]
            nome = "pressão" if t == "pressao" else "torção"
            motivo = "A tendência muda com a grade. Investigue a resolução."
            if all(v > 0 for v in variacoes):
                motivo = "Prefira a nervura original se o objetivo for limitar esse deslocamento."
            if all(v < 0 for v in variacoes):
                motivo = "A versão leve reduz esse deslocamento nas duas grades."
            texto.append(
                f"\nSob {nome}, a variação do deslocamento máximo foi "
                + " e ".join(f"{v:+.1%}" for v in variacoes)
                + ". "
                + motivo
            )
    c = casos["nervura24"].get("cargas", {})
    if b and b.keys() == c.keys():
        texto += [
            "",
            "## Correção para flexão sob pressão",
            "",
            "A ficha F8 da biblioteca relaciona a curvatura à rigidez da seção. A hipótese é que o reforço contínuo junto ao engaste reduza a flecha. No perfil 24, a comparação muda o desenho completo, incluindo espessura da base, e não isola apenas a posição da nervura.",
        ]
        contraste("leve24", "nervura24")
        for h in b:
            for t in ("pressao", "torcao"):
                antes = b[h][t]["max_mm"]
                depois = c[h][t]["max_mm"]
                texto.append(
                    f"- Grade {h} mm, {t} · {antes:.6f} → {depois:.6f} mm ({depois / antes - 1:+.1%})."
                )
    saida = pasta / "comparacao.md"
    saida.write_text("\n".join(texto) + "\n")
    return saida


def demonstrar(pasta):
    if not pasta.resolve().is_relative_to(Path.cwd() / "resultados"):
        raise ValueError("Escolha uma pasta em resultados")
    pasta.mkdir(parents=True)
    E = json.loads(Path("materiais/bambu-pla-basic-v3.json").read_text())["mecanica"][
        "young_MPa"
    ]["xy"]["valor"]
    casos = {}
    for nome, forma in FORMAS.items():
        arquivo = pasta / (nome + ".stl")
        placa(*forma).export(arquivo)
        for codigo in ("20", "24"):
            perfis = dict(
                machine="Bambu Lab A2L 0.4 nozzle",
                process=f"0.{codigo}mm Standard @BBL A2L",
                filament="Bambu PLA Basic @BBL A2L 0.4 nozzle",
            )
            chave = nome + codigo
            try:
                casos[chave] = avaliar(
                    arquivo,
                    pasta / chave,
                    perfis,
                    "Textured PEI Plate",
                    dimensoes=(60, 12),
                    passos=(2.0, 1.0),
                    E=E,
                    nu=0.30,
                    carga=10.0,
                )
            except Exception as e:
                casos[chave] = dict(falha=str(e))
    if "falha" in casos["nervura20"]:
        (pasta / "casos.json").write_text(json.dumps(casos, indent=2))
        raise ValueError("Referência incompleta. Consulte casos.json")
    print(relatar(pasta, casos))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pasta", type=Path)
    demonstrar(p.parse_args().pasta)

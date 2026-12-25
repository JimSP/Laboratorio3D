"""Orça um kit por pedido. Valores de entrada em reais, saídas monetárias em centavos."""
import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path


def numero(valor):
    n = Decimal(str(valor))
    if not n.is_finite() or n < 0:
        raise ValueError("Use valores finitos não negativos.")
    return n


def inteiro(valor):
    n = numero(valor)
    if n < 1 or int(n) != n:
        raise ValueError("Quantidade deve ser inteira e positiva.")
    return int(n)


def centavos(valor):
    return int((numero(valor)*100).to_integral_value(rounding=ROUND_HALF_UP))


def acima(n, d):
    return -(-n // d)


def produzir(lote, kit, estimativa):
    qtd = inteiro(lote["unidades"])
    if estimativa is None:
        g, s = lote["gramas"], lote["segundos"]
    else:
        g, s = estimativa["consumo_estimado_g"], estimativa["tempo_estimado_s"]
    horas = numero(s)/3600
    if "maquina_h" in lote:
        if set(lote) & {"compra", "residual", "vida_h"}:
            raise ValueError("Escolha custo por hora ou depreciação.")
        maquina = numero(lote["maquina_h"])
    else:
        maquina = (numero(lote["compra"])-numero(lote["residual"]))/numero(lote["vida_h"])
    if "kwh" in lote and "watts" in lote:
        raise ValueError("Escolha kWh medidos ou potência.")
    energia = numero(lote["kwh"]) if "kwh" in lote else numero(lote["watts"])*horas/1000
    custos = dict(material=centavos(numero(g)*numero(lote["preco_kg"])/1000),
                  maquina=centavos(maquina*horas),
                  manutencao=centavos(numero(lote["manutencao_h"])*horas),
                  energia=centavos(energia*numero(lote["tarifa_kwh"])))
    custos["reimpressao"] = taxa(sum(custos.values()), centavos(lote["reimpressao_pct"]))
    unitario = acima(sum(custos.values()), qtd)
    trabalho = centavos(numero(kit["minutos"])*numero(kit["trabalho_h"])/60)
    insumos = centavos(kit["insumos"])
    return dict(gramas=float(g), segundos=float(s), unidades=qtd, custos_lote=custos,
                impressao_por_kit=unitario, trabalho=trabalho, insumos=insumos,
                producao=unitario+trabalho+insumos)


def taxa(preco, pontos):
    return (preco*pontos + 5000)//10000


def cotar(canal, base, lucro, teste=None):
    retencao = centavos(canal.get("retencao_pct", 0))
    if retencao > 10000 or ("anuncios_pct" in canal and "anuncios" in canal):
        raise ValueError("Confira retenção e modalidade de anúncios.")
    anterior = -1
    if not canal["faixas"]:
        raise ValueError("Informe ao menos uma faixa.")
    melhor = None
    for faixa in canal["faixas"]:
        de = centavos(faixa["de"])
        ate = centavos(faixa["ate"]) if "ate" in faixa else None
        if anterior is None or de <= anterior or (ate is not None and ate < de):
            raise ValueError("Use faixas crescentes sem sobreposição.")
        anterior = ate
        fixa = centavos(faixa.get("fixa", 0))
        minimo = centavos(faixa.get("comissao_minima", 0))
        anuncios = centavos(canal.get("anuncios", 0))
        fixos = base + fixa + anuncios
        taxas = {k: centavos(canal.get(k+"_pct", 0))
                 for k in ("pagamento", "parcelamento", "tributos", "anuncios")}
        taxas.update(tarifa=centavos(faixa.get("tarifa_pct", 0)),
                     comissao=centavos(faixa["comissao_pct"]))
        liquido = 10000-sum(taxas.values())
        if liquido <= 0:
            raise ValueError("Percentuais totais devem ficar abaixo de 100%.")
        if melhor or (teste is not None and (teste < de or (ate is not None and teste > ate))):
            continue
        # No máximo meio centavo de arredondamento por taxa. A comissão
        # mínima impõe um segundo limite inferior dentro de cada faixa.
        inicio = acima((fixos+lucro)*10000-len(taxas)*5000, liquido)
        piso = acima((fixos+lucro+minimo)*10000-(len(taxas)-1)*5000, liquido+taxas["comissao"])
        preco = teste if teste is not None else max(de, inicio, piso)
        while ate is None or preco <= ate:
            valores = {k: taxa(preco, v) for k, v in taxas.items()}
            valores["comissao"] = max(minimo, valores["comissao"])
            custo = fixos+sum(valores.values())
            if teste is not None or preco-custo >= lucro:
                retido = taxa(valores["tributos"], retencao)
                melhor = dict(preco=preco, custo=custo, lucro=preco-custo, fixa=fixa,
                              anuncios_fixos=anuncios, taxas=valores, retido=retido,
                              a_recolher=valores["tributos"]-retido)
                break
            preco += 1
    return melhor


def orcar(dados, estimativa, lucro, preco):
    producao = produzir(dados["lote"], dados["kit"], estimativa)
    canais = {}
    if not dados["canais"]:
        raise ValueError("Informe pelo menos um canal.")
    for nome, canal in dados["canais"].items():
        pedido = dados["pedido"] | canal.get("pedido", {})
        despesas = {k: centavos(pedido[k]) for k in ("embalagem", "frete", "devolucoes", "outros")}
        despesas["estrutura"] = acima(centavos(pedido["fixos_periodo"]), inteiro(pedido["pedidos_periodo"]))
        base = producao["producao"] + sum(despesas.values())
        canais[nome] = dict(pedido=despesas, equilibrio=cotar(canal, base, 0),
                            meta=cotar(canal, base, centavos(lucro)))
        if preco is not None:
            canais[nome]["venda"] = cotar(canal, base, 0, centavos(preco))
    return dict(producao=producao, canais=canais, moeda="BRL", unidade_monetaria="centavo")


def ler(caminho):
    if not caminho.resolve().is_relative_to(Path.cwd()):
        raise ValueError("Use um arquivo local do projeto.")
    return json.loads(caminho.read_text(), parse_float=Decimal)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dados", type=Path)
    p.add_argument("--estimativa", type=Path)
    p.add_argument("--lucro", default="0")
    p.add_argument("--preco")
    a = p.parse_args()
    try:
        resultado = orcar(ler(a.dados), ler(a.estimativa) if a.estimativa else None, a.lucro, a.preco)
    except (ArithmeticError, OSError, ValueError, KeyError, TypeError) as exc:
        p.error(f"Confira os dados do orçamento ({exc}).")
    print(json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False))

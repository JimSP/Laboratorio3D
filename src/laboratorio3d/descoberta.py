"""Contrastes locais em grades observadas. Não pressupõe pares físicos nem executa motores."""
from collections import defaultdict
from itertools import combinations, product
import json
import math


def _chave(x):
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    return json.dumps(x, sort_keys=True, allow_nan=False, ensure_ascii=False)


def _campos(prefixo, dados):
    if not isinstance(dados, dict):
        dados = {"valor": dados}
    return {prefixo+"."+k: v for k, v in dados.items()}


def _niveis(coluna):
    # A ordem só define o sentido da diferença. Preserve categorias distintas.
    valores = {_chave(v): v for v in coluna}
    if all(type(v) in (int, float) for v in valores.values()):
        return sorted(valores, key=valores.get)
    return sorted(valores)


def _inversoes(valores):
    p,q,r,s = valores
    efeitos = [[q-p, s-r], [r-p, s-q]]
    eps = sum(math.ulp(z) for z in valores)
    sinais = {i: (a > 0) for i,(a,b) in enumerate(efeitos) if min(a,b) < -eps and max(a,b) > eps}
    return efeitos, sinais, eps


def descobrir(cenarios, variantes, respostas, ausentes=None, *, controle=None):
    """Cruza fatores declarados e compara quatro observações com todo o restante fixo.

    Agrupa por grandeza e eixos. Registra contagens e um caso rastreável de cada
    tipo, mantendo as observações individuais na matriz de origem.
    """
    linhas = []
    ausentes = ausentes or {}
    faltam = []
    for c, v in product(cenarios, variantes):
        medidas = respostas.get(c, {}).get(v)
        if not medidas or v in ausentes.get(c, ()):
            faltam.append([c, v])
            continue
        if not all(type(x) in (int, float) and math.isfinite(x) for x in medidas.values()):
            raise ValueError("Use respostas finitas na mesma unidade por grandeza.")
        fatores = {**_campos("variante", variantes[v]), **_campos("cenario", cenarios[c])}
        linhas.append((fatores, medidas, [c, v]))
    resultado = dict(ausentes=faltam, repetidos=[], grupos=[], sem_quarteto=True)
    # Réplicas com as mesmas entradas não criam níveis adicionais nem são combinadas em uma média.
    unicos = defaultdict(list)
    for linha in linhas:
        unicos[tuple(sorted((k,_chave(v)) for k,v in linha[0].items()))].append(linha)
    blocos = defaultdict(list)
    for itens in unicos.values():
        if len(itens) != 1:
            resultado["repetidos"].append([item[2] for item in itens])
        else:
            blocos[tuple(sorted(itens[0][0]))].append(itens[0])
    grupos = {}
    for nomes, dados in blocos.items():
        niveis = {k: _niveis(d[0][k] for d in dados) for k in nomes}
        for x, y in combinations([k for k in nomes if len(niveis[k]) > 1], 2):
            matrizes = defaultdict(dict)
            for fatores, medidas, ids in dados:
                fixos = {k: v for k, v in fatores.items() if k not in (x, y)}
                matrizes[_chave({k:json.loads(_chave(v)) for k,v in fixos.items()})][_chave(fatores[x]), _chave(fatores[y])] = (medidas, ids)
            for fixos, matriz in matrizes.items():
                if len(matriz) < 4:
                    continue
                por_x = defaultdict(set)
                for a, b in matriz:
                    por_x[a].add(b)
                for a, b in combinations([k for k in niveis[x] if k in por_x], 2):
                    comuns = por_x[a] & por_x[b]
                    if len(comuns) < 2:
                        continue
                    for u, v in combinations([k for k in niveis[y] if k in comuns], 2):
                        pontos = [matriz[i,j] for j in (u,v) for i in (a,b)]
                        campos = set.intersection(*(set(m) for m,_ in pontos))
                        for campo in sorted(campos):
                            valores = [m[campo] for m,_ in pontos]
                            p, q, r, s = valores
                            diferenca = math.fsum([p, -q, -r, s])
                            efeitos, sinais, eps = _inversoes(valores)
                            grupo = grupos.setdefault((x,y,campo), dict(eixos=[x,y], medida=campo,
                                comparacoes=0, variacoes=0, inversoes=0, exemplos={}))
                            grupo["comparacoes"] += 1
                            if abs(diferenca) <= eps:
                                continue
                            grupo["variacoes"] += 1
                            mudam = [eixo for i,eixo in enumerate((x,y)) if i in sinais]
                            grupo["inversoes"] += int(bool(mudam))
                            # Pareie o MESMO quarteto, a MESMA resposta e o sentido em cada eixo.
                            comparacao = None
                            if sinais and controle is not None:
                                ver = grupo.setdefault("controle", dict(coincidem=0, mudam=0, ausentes=0))
                                anterior = [controle.get(c,{}).get(v,{}).get(campo) for _,(c,v) in pontos]
                                if any(type(z) not in (int,float) or not math.isfinite(z) for z in anterior):
                                    comparacao = "ausentes"
                                else:
                                    _, outros, _ = _inversoes(anterior)
                                    comparacao = "coincidem" if sinais == outros else "mudam"
                                ver[comparacao] += 1
                            tipo = "inversao" if mudam else "variacao"
                            exemplos = grupo["exemplos"]
                            if tipo not in exemplos or abs(diferenca)>abs(exemplos[tipo]["contraste"]):
                                exemplos[tipo] = dict(fixos=json.loads(fixos),
                                    niveis=[[json.loads(a),json.loads(b)],[json.loads(u),json.loads(v)]],
                                    pontos=[ids for _,ids in pontos], valores=valores, efeitos=efeitos,
                                    contraste=diferenca, sinais_invertidos=mudam)
                                if comparacao:
                                    exemplos[tipo].update(comparacao=comparacao, controle=anterior)
    resultado["grupos"] = list(grupos.values())
    resultado["sem_quarteto"] = not grupos
    return resultado

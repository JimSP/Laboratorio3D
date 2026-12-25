"""Campanha local. O motor recebe parâmetros e pasta exclusiva, devolve uma medida finita."""
from hashlib import sha256
from .descoberta import descobrir
from pathlib import Path
import json
import math
import os
from tempfile import mkdtemp, NamedTemporaryFile


def serializar(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)


def gravar(p, dados):
    with NamedTemporaryFile(dir=p.parent, delete=False, mode="w", encoding="utf8") as f:
        f.write(serializar(dados))
    os.replace(f.name, p)


def assinatura(pasta):
    arquivos = {}
    for p in pasta.rglob("*"):
        if p.is_symlink():
            raise ValueError("Use saídas locais sem vínculos.")
        if p.is_file():
            with p.open("rb") as f:
                h = sha256()
                for bloco in iter(lambda: f.read(1024**2), b""):
                    h.update(bloco)
                arquivos[str(p.relative_to(pasta))] = h.hexdigest()
    return arquivos


def executar(destino, cenarios, variantes, referencia, versao, motor):
    """Inclua em versao o motor, a unidade, revisões e hashes de todas as entradas externas."""
    raiz = Path(destino).resolve()
    if not raiz.is_relative_to(Path.cwd()/"resultados") or not versao:
        raise ValueError("Use resultados/ do projeto e identifique o motor.")
    if not cenarios or referencia not in variantes:
        raise ValueError("Faltam cenários ou variante de referência.")
    raiz.mkdir(parents=True, exist_ok=True)
    resumo = {"versao": versao, "referencia": referencia, "cenarios": {}}
    for nome, condicoes in cenarios.items():
        linha = {"casos": {}, "diferencas": {}, "previstos": len(variantes)}
        resumo["cenarios"][nome] = linha
        for variante in variantes:
            entradas = [versao, nome, condicoes, variante, variantes[variante]]
            chave = sha256(serializar(entradas).encode()).hexdigest()
            linha["casos"][variante] = {"estado": "pendente", "id": chave}
    rel = raiz/"resumo.json"

    def salvar():
        for linha in resumo["cenarios"].values():
            bons = {k: d["valor"] for k, d in linha["casos"].items() if d["estado"] == "ok"}
            linha["concluidos"] = len(bons)
            if referencia in bons:
                linha["diferencas"] = {k: v-bons[referencia] for k, v in bons.items() if k != referencia}
        gravar(rel, resumo)

    salvar()
    for nome, linha in resumo["cenarios"].items():
        for var, estado in linha["casos"].items():
            pasta = raiz/estado["id"]
            if pasta.is_symlink():
                raise ValueError("Pasta vinculada.")
            pasta.mkdir(exist_ok=True)
            pronto = pasta/"concluido.json"
            try:
                registro = json.loads(pronto.read_text())
                trabalho = (pasta/registro["pasta"]).resolve()
                if (trabalho.parent == pasta and trabalho.is_dir() and
                        registro["id"] == estado["id"] and assinatura(trabalho) == registro["arquivos"]):
                    valor = json.loads((trabalho/"valor.json").read_text())
                    if math.isfinite(valor):
                        estado.update(estado="ok", valor=valor, reutilizado=True, pasta=trabalho.name)
                        salvar()
                        continue
            except (OSError, KeyError, ValueError, TypeError):
                pass
            trabalho = Path(mkdtemp(dir=pasta, prefix="exec-"))
            estado.update(estado="executando", reutilizado=False, pasta=trabalho.name)
            salvar()
            try:
                gravar(trabalho/"entradas.json", [versao, nome, cenarios[nome], var, variantes[var]])
                valor = float(motor(cenarios[nome], variantes[var], trabalho))
                gravar(trabalho/"valor.json", valor)
                gravar(pronto, dict(id=estado["id"], pasta=trabalho.name, arquivos=assinatura(trabalho)))
                estado.update(estado="ok", valor=valor)
            except KeyboardInterrupt:
                estado.update(estado="interrompido")
                salvar()
                raise
            except Exception as e:
                estado.update(estado="falha", motivo=str(e))
            salvar()
    respostas = {c:{v:{"valor": item["valor"]} for v,item in linha["casos"].items()
                   if item["estado"] == "ok"} for c,linha in resumo["cenarios"].items()}
    resumo["execucao"] = sha256(serializar(resumo).encode()).hexdigest()
    resumo["descobertas"] = descobrir(cenarios, variantes, respostas)
    salvar()
    return resumo


def classificar(resumo, maior=True):
    """Compara cenários completos sem mascarar ausências ou empates."""
    resultados = {}
    for nome, linha in resumo["cenarios"].items():
        casos = linha["casos"]
        ausentes = [k for k,v in casos.items() if v["estado"]!="ok"]
        if ausentes:
            resultados[nome] = dict(ausentes=ausentes)
            continue
        ordem = sorted(casos,key=lambda k:casos[k]["valor"],reverse=maior)
        primeiro = casos[ordem[0]]["valor"]
        resultados[nome] = dict(vencedores=[k for k in ordem if casos[k]["valor"] == primeiro],
                                ordem=ordem, distancias={k:abs(primeiro-casos[k]["valor"]) for k in ordem})
    return resultados


def decidir(destino, cenarios, variantes, referencia, versao, motor, objetivo, limites, maior=True):
    """motor devolve {grandeza: número}. Limites inclusivos (mínimo, máximo), None para lado livre."""
    import fcntl
    raiz = Path(destino).resolve()
    if not raiz.is_relative_to(Path.cwd()/"resultados") or not versao:
        raise ValueError("Use uma campanha identificada em resultados/")
    raiz.mkdir(exist_ok=True,parents=True)
    def avaliar(c,v,p):
        medidas = motor(c,v,p)
        if not isinstance(medidas,dict) or not all(type(x) in (float,int) and math.isfinite(x)
                                                  for x in medidas.values()):
            raise ValueError("Informe respostas numéricas finitas")
        gravar(p/"medidas.json",medidas)
        return medidas[objetivo]
    with (raiz/".execucao").open("a") as trava:
        fcntl.flock(trava,fcntl.LOCK_EX|fcntl.LOCK_NB)
        alvo = raiz/"decisao.json"
        gravar(alvo,dict(estado="executando",pid=os.getpid()))
        try:
            resumo = executar(raiz,cenarios,variantes,referencia,[versao,objetivo],avaliar)
            comparacao = {}
            for nome,linha in resumo["cenarios"].items():
                bons, violacoes, ausentes, respostas = {}, {}, [], {}
                for chave,caso in linha["casos"].items():
                    if caso["estado"]!="ok":
                        ausentes.append(chave)
                        continue
                    arq = raiz/caso["id"]/caso["pasta"]/"medidas.json"
                    m = respostas[chave] = json.loads(arq.read_text())
                    if not set(limites)<=m.keys():
                        ausentes.append(chave)
                        continue
                    falhas = [k for k,(a,b) in limites.items()
                              if (a is not None and m[k]<a) or (b is not None and m[k]>b)]
                    if falhas:
                        violacoes[chave] = falhas
                    else:
                        bons[chave] = m[objetivo]
                ordem = sorted(bons,key=bons.get,reverse=maior)
                vencedores = [] if ausentes else [k for k in ordem if bons[k]==bons[ordem[0]]]
                comparacao[nome] = dict(respostas=respostas,fora=violacoes,ausentes=ausentes,
                                         efeitos=efeitos(respostas,variantes,referencia),
                                         motivos={k:linha["casos"][k].get("motivo","medida ausente") for k in ausentes},
                                         vencedores=vencedores,ordem_viavel=ordem)
            r = dict(estado="parcial" if any(v["ausentes"] for v in comparacao.values()) else "concluido",
                     objetivo=objetivo,limites=limites,maior=maior,cenarios=comparacao)
            r["contrastes"] = contrastes(cenarios,variantes,
                {k:l["respostas"] for k,l in comparacao.items()},
                {k:l["ausentes"] for k,l in comparacao.items()})
            r["execucao"] = resumo["execucao"]
            r["descobertas"] = descobrir(cenarios, variantes,
                {k:l["respostas"] for k,l in comparacao.items()},
                {k:l["ausentes"] for k,l in comparacao.items()})
            gravar(alvo,r)
            return r
        except BaseException:
            gravar(alvo,dict(estado="interrompido"))
            raise


def efeitos(respostas, variantes, referencia):
    """Diferenças na unidade de cada medida. Inclui opções fora de limites declarados."""
    def delta(a, b):
        return {k: v-respostas[a][k] for k,v in respostas[b].items() if k in respostas[a]}

    relativos = {k: delta(referencia,k) for k in respostas} if referencia in respostas else {}
    pares = []
    # Agrupar pelo restante das entradas evita cruzar variantes sem fatores comuns.
    grupos = {}
    for nome in respostas:
        dados = variantes[nome]
        if not isinstance(dados,dict):
            continue
        for fator in dados:
            chave = (fator,serializar({k:v for k,v in dados.items() if k!=fator}))
            iguais = grupos.setdefault(chave,[])
            for anterior in iguais:
                if variantes[anterior][fator]!=dados[fator]:
                    pares.append(dict(fator=fator,de=anterior,para=nome,delta=delta(anterior,nome)))
            iguais.append(nome)
    return dict(referencia=referencia,variacao=relativos,pares=pares)


def contrastes(cenarios, variantes, respostas, indisponiveis=None):
    """Compare um fator por vez, mantendo explícitos os pares e o domínio observado."""
    # A lista esperada vem do desenho do experimento, antes de consultar os resultados.
    pares = efeitos({v:{} for v in variantes},variantes,next(iter(variantes)))["pares"]
    grupos = {}
    for p in pares:
        a,b,k = p["de"],p["para"],p["fator"]
        if serializar(variantes[a][k])>serializar(variantes[b][k]):
            a,b = b,a
        chave = (k,serializar(variantes[a][k]),serializar(variantes[b][k]))
        grupo = grupos.setdefault(chave,dict(fator=k,de=variantes[a][k],para=variantes[b][k],
                                             observacoes=[],faltam=[]))
        fixos = {n:v for n,v in variantes[a].items() if n!=k}
        for nome,c in cenarios.items():
            linha = respostas.get(nome,{})
            id_ = dict(cenario=nome,condicoes=c,fixos=fixos,par=[a,b])
            if (not linha.get(a) or not linha.get(b) or set(linha[a])!=set(linha[b])
                    or {a,b}.intersection((indisponiveis or {}).get(nome,[]))):
                grupo["faltam"].append(id_)
                continue
            delta = {m:linha[b][m]-v for m,v in linha[a].items()}
            if not all(math.isfinite(d) for d in delta.values()):
                raise ValueError("Variação não finita.")
            grupo["observacoes"].append(dict(**id_,delta=delta))
    for g in grupos.values():
        obs = g["observacoes"]
        g["padrao"] = {}
        for m in sorted({m for o in obs for m in o["delta"]}):
            deltas = []
            contextos = set()
            for o in obs:
                if m in o["delta"]:
                    d = o["delta"][m]
                    deltas.append(d)
                    contextos.add(serializar([o["condicoes"],o["fixos"]]))
            if g["faltam"] or any(m not in o["delta"] for o in obs):
                estado = "incompleto"
            elif len(contextos)<2:
                estado = "observacao_local"
            else:
                estado = "faixa_observada"
            g["padrao"][m] = dict(estado=estado,contextos=len(contextos),
                minimo=min(deltas),maximo=max(deltas),zeros=deltas.count(0),
                sinais_opostos=min(deltas)<0<max(deltas))
    return list(grupos.values())


def localizar_limites(amostras, medir, *, criterio, resolucao, orcamento):
    """Refina inversões de sinal de resposta menos critério. Reusa as medidas fornecidas."""
    dados = {float(x):float(y) for x,y in amostras.items()}
    if (len(dados)<2 or not all(math.isfinite(v) for v in (*dados,*dados.values(),criterio,resolucao))
            or not resolucao>0 or type(orcamento)!=int or orcamento<0):
        raise ValueError("Confira amostras, critério, resolução e orçamento")
    def intervalos():
        xs = sorted(dados)
        return [(a,b) for a,b in zip(xs,xs[1:]) if a not in falhas and b not in falhas
                and (dados[a]<criterio<dados[b] or dados[b]<criterio<dados[a])]
    falhas = {}
    novas = []
    for _ in range(orcamento):
        pares = [(b-a,a,b) for a,b in intervalos() if b-a>resolucao]
        if not pares:
            break
        _,a,b = max(pares)
        x = a/2+b/2
        if not a<x<b:
            break
        try:
            y = float(medir(x))
            if not math.isfinite(y):
                raise ValueError("Resposta não finita")
        except Exception as exc:
            falhas[x] = str(exc)
            dados[x] = None
            continue
        dados[x] = y
        novas.append(x)
    return dict(criterio=criterio,amostras=dict(sorted(dados.items())),novas=novas,
                coincidencias=[x for x,v in dados.items() if v==criterio],
                transicoes=[dict(inicio=a,fim=b,resolvida=b-a<=resolucao) for a,b in intervalos()],
                falhas=falhas)


def varrer_limites(eixos, medir, *, eixo, criterio, sentido, resolucao, orcamento):
    """Grade cartesiana e refino de todas as inversões observadas por linha.

    medir recebe um dicionário de coordenadas e retorna uma resposta escalar.
    O orçamento de refino é por linha, adicional à grade obrigatória.
    """
    from itertools import product
    if eixo not in eixos or sentido not in ("maximo","minimo"):
        raise ValueError("Escolha o eixo e o sentido do limite.")
    niveis = {chave:list(valores) for chave,valores in eixos.items()}
    if any(not v or len(set(v))!=len(v) for v in niveis.values()):
        raise ValueError("Informe níveis únicos e não vazios.")
    xs = sorted(map(float,niveis.pop(eixo)))
    if (len(set(xs))!=len(xs) or len(xs)<2 or
            not all(math.isfinite(v) for v in [*xs,criterio,resolucao])
            or resolucao<=0 or type(orcamento)!=int or orcamento<0):
        raise ValueError("Confira eixo, critério, resolução e orçamento.")
    linhas = []
    for valores in product(*niveis.values()):
        fixos = dict(zip(niveis,valores))
        def calcular(x):
            v = float(medir({**fixos,eixo:x}))
            if not math.isfinite(v):
                raise ValueError("Resposta não finita.")
            return v
        dados,erros = {},{}
        for x in xs:
            try:
                dados[x] = calcular(x)
            except Exception as exc:
                erros[x] = f"{type(exc).__name__} {exc}".strip()
        if erros:
            # Uma lacuna na grade pode esconder outras transições.
            linha = dict(amostras=dados,novas=[],transicoes=[],coincidencias=[
                x for x,v in dados.items() if v==criterio],falhas=erros)
        else:
            linha = localizar_limites(dados,calcular,criterio=criterio,
                                       resolucao=resolucao,orcamento=orcamento)
        if linha["falhas"]:
            estado = "incompleta"
        elif any(not p["resolvida"] for p in linha["transicoes"]):
            estado = "refino_pendente"
        elif linha["transicoes"]:
            estado = "transicao"
        elif linha["coincidencias"]:
            estado = "atingiu_criterio"
        elif (max(dados.values())<criterio if sentido=="maximo" else min(dados.values())>criterio):
            estado = "sem_falha_observada"
        else:
            estado = "fora_em_toda_grade"
        linhas.append(dict(fixos=fixos,estado=estado,**linha))
    return dict(eixo=eixo,criterio=criterio,sentido=sentido,resolucao=resolucao,
                pontos_grade=len(xs)*len(linhas),linhas=linhas)

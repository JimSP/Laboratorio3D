"""Campanha local. O motor recebe parâmetros e pasta exclusiva, devolve uma medida finita."""
from hashlib import sha256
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
                                         vencedores=vencedores,ordem_viavel=ordem)
            r = dict(estado="parcial" if any(v["ausentes"] for v in comparacao.values()) else "concluido",
                     objetivo=objetivo,limites=limites,maior=maior,cenarios=comparacao)
            gravar(alvo,r)
            return r
        except BaseException:
            gravar(alvo,dict(estado="interrompido"))
            raise

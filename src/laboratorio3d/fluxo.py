"""Roteiro automático do relatório. Somente motores do Laboratório."""
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import numpy as np

from . import bandeja, bateria, campanha, estrutura
from .comprovante import assinatura

RAIZ = Path("resultados/fluxo")
FICHA = Path(__file__).resolve().parents[2]/"materiais/bambu-pla-basic-v3.json"
FORCAS = [0,2.5,5,7.5,10,12.5,15]


def grade(formas,raiz):
    """Mesmas condições para todos os desenhos. Largura limitada pelo menor vão."""
    modulo = json.loads(FICHA.read_text())["mecanica"]["young_MPa"]
    ex,ez = (modulo[k]["valor"] for k in ("xy","z"))
    largura = min(12.,min(min(f["largura"]-f["lado"],f["profundidade"]-f["frente"])
                           for f in formas.values())/4)
    cenarios = {str(i):dict(lateral=x,frente=y,contato=w) for i,(x,y,w) in
                enumerate(product(FORCAS,[0,10],[largura,2*largura]))}
    fontes = [FICHA,bandeja.__file__,estrutura.__file__]
    versao = sha256(b"".join(Path(p).read_bytes() for p in fontes)).hexdigest()
    variantes = {p:dict(forma=f,stl=assinatura(p)) for p,f in formas.items()}
    def motor(c,v,pasta):
        r = bandeja.simular(v["forma"],**c,ex=ex,ez=ez)
        campanha.gravar(pasta/"campos.json",r)
        return r["lateral"]
    resumo = campanha.executar(raiz/"paredes",cenarios,variantes,next(iter(formas)),versao,motor)
    return cenarios,resumo

def secoes(m):
    """Área de cortes internos por projeção da superfície orientada acima do plano."""
    if not m.is_volume:
        raise ValueError("Confira o fechamento e a orientação do sólido.")
    perfil = {}
    for eixo,n in zip("XYZ",np.eye(3)):
        cortes = []
        for t in range(1,10):
            origem = m.bounds[0]+m.extents*t/10
            parte = m.slice_plane(origem,n,cap=False)
            area = float(parte.area_faces @ (parte.face_normals @ n))
            if not math.isfinite(area) or area < -1e-7:
                raise ValueError("Confira a orientação da seção.")
            cortes.append(max(0.,area))
        perfil[eixo] = cortes
    return perfil


def explorar(formas,condicoes,medidas):
    """Margem até encostar em uma guia hipotética e retenção de mola ideal."""
    # O deslocamento vem da casca. Variar o espaço disponível não exige nova solução.
    def limite(eixos,medir,eixo):
        return campanha.varrer_limites(eixos,medir,eixo=eixo,criterio=0,
                                        sentido="minimo",resolucao=.05,orcamento=10)
    guia = limite(dict(modelo=list(formas),caso=list(condicoes),espaco_mm=[0,1,2,3,4]),
        lambda p:p["espaco_mm"]-medidas[p["caso"]][p["modelo"]]["lateral"],"espaco_mm")
    # Compare a mesma mola em todos os desenhos de mesma largura externa.
    molas = {}
    for nome,f in formas.items():
        for w in sorted({c["contato"] for c in condicoes.values()}):
            curvas = sorted((c["lateral"],medidas[i][nome]["abre"]) for i,c in
                            condicoes.items() if c["contato"]==w and c["frente"]==0)
            for k in (1,2,4):
                xs = [forca/k+2*u for forca,u in curvas]
                if any(b<=a for a,b in zip(xs,xs[1:])):
                    raise ValueError("Confira equilíbrio e monotonicidade da curva de mola.")
                molas[nome,w,k] = (xs,[x for x,_ in curvas])
    def margem(p):
        f = formas[p["modelo"]]
        xs,ys = molas[p["modelo"],p["contato_mm"],p["k_N_mm"]]
        compressao = 2*f["lado"]-p["recuo_mm"]
        if compressao>xs[-1]:
            raise ValueError("Comprimento fora da curva simulada.")
        normal = float(np.interp(max(0,compressao),xs,ys))
        return 2*p["atrito"]*normal-p["arrasto_N"]
    # Recuo = largura externa menos comprimento livre. Restrinja a busca à curva.
    menor = min(xs[-1]-2*formas[n]["lado"] for (n,_,_), (xs,_) in molas.items())
    inicio = max(0.,-menor+1e-10)
    retencao = limite(dict(modelo=list(formas),contato_mm=sorted({c["contato"] for c in condicoes.values()}),
        recuo_mm=[inicio+i for i in range(4)],k_N_mm=[1,2,4],atrito=[.15,.30,.45],
        arrasto_N=[0,2,4,6,8]),margem,"arrasto_N")
    return dict(guia=guia,retencao=retencao)


def descobrir_solidos(solidos):
    """Cada resolução é uma verificação separada do mesmo experimento."""
    variantes = {p:{"modelo":p} for p in solidos["pecas"]}
    condicoes = {f"{a}/{e}":{"apoio":a, "solicitacao":e}
                 for a,e in product(bateria.FACES,bateria.FAMILIAS)}
    mapas = {}
    anterior = None
    for nivel in bateria.MALHAS:
        valores = {}
        for p,peca in solidos["pecas"].items():
            faces = peca.get("niveis",{}).get(nivel,{}).get("respostas",{})
            for chave,c in condicoes.items():
                resposta = faces.get(c["apoio"],{}).get(c["solicitacao"],{})
                # Exclua coordenadas, vetores, séries, passo de tempo e indicadores de controle.
                medidas = {k:v for k,v in resposta.items()
                           if k in ("max_mm","normal_MPa","cisalhamento_MPa","condutancia_referencia_W_K")}
                if medidas:
                    valores.setdefault(chave,{})[p] = medidas
        mapas[nivel] = campanha.descobrir(condicoes,variantes,valores,controle=anterior)
        anterior = valores
    return mapas


def executar(casos,entrada,*,raiz=RAIZ):
    """A lista de ensaios é construída a partir de cada sólido, antes do cálculo."""
    import fcntl
    raiz.mkdir(exist_ok=True,parents=True)
    if raiz.resolve()!=Path.cwd()/raiz:
        raise ValueError("Use a pasta local do fluxo.")
    with (raiz/".trava").open("a") as trava:
        fcntl.flock(trava,fcntl.LOCK_EX|fcntl.LOCK_NB)
        estado = raiz/"estado.json"
        campanha.gravar(estado,dict(etapa="inventário"))
        plano,formas = {},{}
        for c in casos:
            p = c["stl"]
            if p in plano:
                raise ValueError("Use uma entrada por STL.")
            plano[p] = dict(sha256=assinatura(p),secoes=secoes(c["m"]))
            forma = bandeja.reconhecer(c["m"])
            if forma:
                formas[p] = forma
        campanha.gravar(raiz/"plano.json",dict(modelos=plano,bandejas=formas))
        entrada(raiz/"plano.json")
        saida = dict(etapa="concluída",previstos=len(formas)*len(FORCAS)*4,
                     concluidos=0,medidas={},condicoes={},contrastes=[],erros=[])
        campanha.gravar(estado,dict(etapa="varredura dos sólidos"))
        solidos = bateria.executar(raiz,casos,FICHA,entrada)
        saida["solidos"] = solidos
        saida["descobertas"] = descobrir_solidos(solidos)
        saida["erros"].extend(solidos["erros"])
        if formas:
            campanha.gravar(estado,dict(etapa="cálculo",previstos=saida["previstos"]))
            condicoes,r = grade(formas,raiz)
            saida["condicoes"] = condicoes
            entrada(raiz/"paredes/resumo.json")
            medidas = saida["medidas"]
            for i in condicoes:
                medidas[i] = {}
                for nome in formas:
                    caso = r["cenarios"][i]["casos"][nome]
                    if caso["estado"]!="ok":
                        saida["erros"].append([i,nome,caso.get("motivo","Caso pendente")])
                        continue
                    pasta = raiz/"paredes"/caso["id"]/caso["pasta"]
                    campos = json.loads(entrada(pasta/"campos.json").read_text())
                    if set(campos)!={"lateral","abre","frente","sobe","tracao"} or not all(
                            math.isfinite(v) for v in campos.values()):
                        raise ValueError("Campos mecânicos incompletos.")
                    medidas[i][nome] = campos
                    saida["concluidos"] += 1
            if not saida["erros"]:
                campanha.gravar(estado,dict(etapa="limites"))
                saida["contrastes"] = campanha.contrastes(condicoes,formas,medidas)
                saida["descobertas"]["paredes"] = campanha.descobrir(condicoes,formas,medidas)
                limites = explorar(formas,condicoes,medidas)
                for k,v in limites.items():
                    for linha in v["linhas"]:
                        if linha["estado"] in ("incompleta","refino_pendente"):
                            saida["erros"].append([k,linha["fixos"],linha["estado"]])
                campanha.gravar(raiz/"limites.json",limites)
                entrada(raiz/"limites.json")
        saida["totais"] = {k:saida[k]+solidos[k] for k in ("previstos","concluidos")}
        saida["totais"]["refinos_solidos"] = solidos["refinos"]
        if saida["erros"]:
            saida["etapa"] = "retomar"
        campanha.gravar(estado,saida)
        entrada(estado)
        return saida

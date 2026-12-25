"""Bateria comum a todos os sólidos. Casos de serviço somam-se aos de referência."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import campanha, solido
from .comprovante import assinatura, local

FACES = [d+s for d in "XYZ" for s in "-+"]
USO = Path("dados/solicitacoes.json")
FAMILIAS = ("flexao_1","flexao_2","tracao","compressao","torcao","pressao",
            "peso","combinada","pulso","conducao")
MALHAS = ("inicial","refinada")


def solicitacoes():
    if not USO.exists():
        return []
    dados = json.loads(local(USO).read_text())
    if not isinstance(dados,list) or not dados:
        raise ValueError("Descreva as solicitações da montagem por cenário.")
    nomes = set(FAMILIAS)
    for c in dados:
        if (not isinstance(c,dict) or set(c)-{"nome","apoio","forca_N","torque_Nmm",
                "pressao_MPa","gravidade_m_s2","limite_mm","fonte"}
                or not all(isinstance(c.get(k),str) and c[k].strip() for k in ("nome","fonte"))
                or c["nome"] in nomes or c.get("apoio") not in FACES):
            raise ValueError("Confira nome, fonte e face de apoio das solicitações.")
        nomes.add(c["nome"])
        for chave in ("forca_N","gravidade_m_s2"):
            v = c.get(chave,[0,0,0])
            if not isinstance(v,list) or len(v)!=3:
                raise ValueError("Use três componentes em X, Y e Z.")
        cargas = [*c.get("forca_N",[]),*c.get("gravidade_m_s2",[]),
                  c.get("pressao_MPa",0),c.get("torque_Nmm",0)]
        if (not all(type(v) in (float,int) and np.isfinite(v) for v in [*cargas,c.get("limite_mm")])
                or c["limite_mm"]<=0 or not any(cargas)):
            raise ValueError("Informe forças finitas e o limite funcional positivo em mm.")
    return dados


def cargas(face,uso):
    a = "XYZ".index(face[0])
    normal = np.eye(3)[a]*(1 if face[1]=="-" else -1)
    u,v = np.eye(3)[[(a+1)%3,(a+2)%3]]
    return [
        dict(nome="flexao_1",forca_N=u.tolist()),
        dict(nome="flexao_2",forca_N=v.tolist()),
        dict(nome="tracao",forca_N=normal.tolist()),
        dict(nome="compressao",forca_N=(-normal).tolist()),
        dict(nome="torcao",torque_Nmm=1.),
        dict(nome="pressao",pressao_MPa=.001),
        dict(nome="peso",gravidade_m_s2=[0.,0.,-9.80665]),
        dict(nome="combinada",forca_N=(u+v).tolist(),torque_Nmm=1.,pressao_MPa=.001),
        *(c for c in uso if c["apoio"]==face)]


def grades(m):
    """Refine regiões curvas e diagonais sem multiplicar divisões da extrusão."""
    retas = [i for i,x in enumerate(m.vertices.T) if len(np.unique(x))==2]
    for n in (5,8,10,12,14,16,18,20,22,24,26,28,30,32):
        if n<=8:
            yield (n,n,n)
        elif retas:
            for extra in (0,1):
                dims = [n]*3
                dims[retas[0]] = 8 if n<=18 else 10
                dims[(retas[0]+2)%3] += extra
                yield tuple(dims)
        else:
            yield (n,n-2,n-4)
            yield (n,n-4,n-2)
            yield (n,n,n)


def proximo(valores,limite):
    """A última mudança numérica é capaz de alterar a decisão de folga?"""
    a,b = valores[-2:]
    return (a<=limite)!=(b<=limite) or abs(a-b)>=abs(limite-b)


def refinar(m,plano,niveis):
    """Verificações adicionais para os cenários declarados próximos do limite."""
    revisoes = {}
    for c in plano["uso"]:
        if len(niveis)<2 or any(n["erros"] for n in niveis.values()):
            continue
        nome,face,limite = c["nome"],c["apoio"],c["limite_mm"]
        valores = [n["respostas"][face][nome]["max_mm"] for n in niveis.values()]
        adicionais = []
        grade = np.asarray(niveis["refinada"]["grade"])
        motivo = ""
        while proximo(valores,limite) and len(adicionais)<3:
            grade = grade + np.maximum(2,grade//4)
            try:
                if np.prod(grade)>64000:
                    raise ValueError("Refine a região do apoio localmente.")
                pos,elem = solido.malha(m,grade)
                if len(elem)>4500:
                    raise ValueError("Refine a região do apoio localmente.")
                sistema = solido.elementos(pos,elem,plano["E_MPa"],plano["nu"],plano["densidade"])
                residuo = float(sistema[3].sum()/m.volume-1)
                if abs(residuo)>.10:
                    raise ValueError("A nova grade alterou o volume em mais de 10%.")
                r = solido.resolver(pos,elem,sistema,face,[c],0)[nome]
                valores.append(r["max_mm"])
                adicionais.append(dict(grade=grade.tolist(),erro_volume=residuo,**r))
            except (ValueError,ArithmeticError,RuntimeError) as exc:
                motivo = str(exc)
                break
        if not motivo and proximo(valores,limite):
            motivo = "A variação com a malha ainda alcança o limite."
        revisoes[nome] = dict(valores=valores,adicionais=adicionais,motivo=motivo,
                              atende=not motivo and valores[-1]<=limite)
    return revisoes


def calcular(m,plano):
    tentativas, niveis = [],{}
    # A tolerância de volume serve apenas ao filtro da malha, nunca à aprovação.
    for grade in grades(m):
        if niveis and (any(x<y for x,y in zip(grade,niveis["inicial"]["grade"])) or
                       max(grade)<=max(niveis["inicial"]["grade"])):
            continue
        try:
            pos,elem = solido.malha(m,grade)
            volume = np.prod(pos[elem[:,-1]]-pos[elem[:,0]],axis=1).sum()
            erro = float(volume/m.volume-1)
            if abs(erro)>.10:
                raise ValueError(f"Volume discreto difere em {erro:.1%}.")
            if len(elem)>4500:
                raise ValueError("Refine localmente a malha ou separe a região de interesse.")
            sistema = solido.elementos(pos,elem,plano["E_MPa"],plano["nu"],plano["densidade"])
        except (ValueError,RuntimeError) as exc:
            tentativas.append(dict(grade=grade,motivo=str(exc)))
            if m.body_count!=1:
                break
            continue
        nivel = MALHAS[len(niveis)]
        respostas,erros = {},{}
        for face,casos in plano["faces"].items():
            try:
                linha = solido.resolver(pos,elem,sistema,face,casos,16 if not niveis else 32)
                for c in casos:
                    if "limite_mm" in c:
                        medida = linha[c["nome"]]
                        medida["folga_mm"] = c["limite_mm"]-medida["max_mm"]
                        # Superposição linear, somente dentro do intervalo de uso.
                        medida["fracao_no_limite"] = (c["limite_mm"]/medida["max_mm"]
                            if medida["folga_mm"]<=0 else None)
                campanha.serializar(linha)
                respostas[face] = linha
            except (ValueError,ArithmeticError,RuntimeError) as exc:
                erros[face] = str(exc)
        niveis[nivel] = dict(grade=grade,elementos=len(elem),erro_volume=erro,
                             respostas=respostas,erros=erros)
        if len(niveis)==2:
            break
    return dict(niveis=niveis,tentativas=tentativas,revisoes=refinar(m,plano,niveis))


def conferir(plano,r):
    faltam = []
    for nivel in MALHAS:
        dados = r["niveis"].get(nivel)
        if not dados:
            faltam.append(nivel+" • "+r["tentativas"][-1]["motivo"])
            continue
        for face,casos in plano["faces"].items():
            linha = dados["respostas"].get(face,{})
            esperado = {c["nome"] for c in casos}|{"pulso","conducao"}
            if set(linha)!=esperado:
                faltam.append(f'{nivel} {face} • '+dados["erros"].get(face,"respostas ausentes"))
    for nome,rev in r['revisoes'].items():
        if rev['motivo']:
            faltam.append(nome+' • '+rev['motivo'])
    return faltam


def executar(raiz,casos,ficha,entrada):
    uso = solicitacoes()
    if uso:
        entrada(USO)
    material = json.loads(ficha.read_text())
    motor = sha256(b"".join(Path(p).read_bytes() for p in (__file__,solido.__file__,ficha))).hexdigest()
    plano = dict(motor=motor,faces={f:cargas(f,uso) for f in FACES},malhas=MALHAS,
                 E_MPa=material["mecanica"]["young_MPa"]["xy"]["valor"],nu=.30,
                 densidade=material["densidade_g_cm3"],uso=uso,
                 modelos={c["stl"]:assinatura(c["stl"]) for c in casos})
    pasta = raiz/"solidos"
    pasta.mkdir(exist_ok=True)
    if pasta.resolve()!=Path.cwd()/pasta:
        raise ValueError("Use um diretório local para os ensaios.")
    campanha.gravar(pasta/"plano.json",plano)
    entrada(pasta/"plano.json")
    saida = dict(plano=plano,pecas={},erros=[],previstos=0,concluidos=0,refinos=0)
    cache = Path("resultados/cache-fisica")
    if cache.resolve()!=Path.cwd()/cache:
        raise ValueError("Use o cache local.")
    cache.mkdir(exist_ok=True)
    for c in casos:
        stl = c["stl"]
        chave = sha256(campanha.serializar(dict(motor=motor,uso=uso,
                    stl=plano["modelos"][stl])).encode()).hexdigest()
        arquivo = cache/(chave+".json")
        try:
            comprovante = json.loads(local(cache/(chave+".ok")).read_text())
            if comprovante!=assinatura(arquivo):
                raise ValueError("Resultado alterado.")
            r = json.loads(local(arquivo).read_text())
        except (ValueError,OSError):
            r = calcular(c["m"],plano)
            campanha.gravar(arquivo,r)
            if not conferir(plano,r):
                campanha.gravar(cache/(chave+".ok"),assinatura(arquivo))
        entrada(arquivo)
        saida["pecas"][stl] = r
        saida["refinos"] += sum(len(v["adicionais"]) for v in r["revisoes"].values())
        saida["erros"].extend(stl+" • "+e for e in conferir(plano,r))
        saida["previstos"] += len(MALHAS)*(len(FACES)*len(FAMILIAS)+len(uso))
        saida["concluidos"] += sum(len(l) for n in r["niveis"].values() for l in n["respostas"].values())
    return saida

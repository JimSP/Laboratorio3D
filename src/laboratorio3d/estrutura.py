"""Cascas quadrilaterais no OpenSees. Unidades mm, MPa e N."""
import numpy as np


def cascas(nos, paineis, apoios, forcas, materiais, passos=10):
    """Painéis (índices de quatro nós, espessura, material). Nós indexados a partir de zero."""
    import opensees.openseespy as ops
    pontos = np.asarray(nos, float)
    if pontos.ndim != 2 or pontos.shape[1]!=3 or not np.isfinite(pontos).all() or passos<1:
        raise ValueError("Malha ou passo inválido.")
    ops.wipe()
    try:
        ops.model("basic","-ndm",3,"-ndf",6)
        for i,x in enumerate(pontos):
            ops.node(i+1,*x)
        for i,restricoes in apoios.items():
            if len(restricoes)!=6 or not 0<=i<len(nos):
                raise ValueError("Apoio inválido.")
            ops.fix(i+1,*restricoes)
        secoes = {}
        for j,(ids,t,material) in enumerate(paineis,1):
            if len(set(ids))!=4 or len(ids)!=4 or min(ids)<0 or max(ids)>=len(nos) or not t>0:
                raise ValueError("Painel inválido.")
            chave = (t,material)
            if chave not in secoes:
                k = len(secoes)+1
                prop = materiais[material]
                if len(prop)==2:
                    E,nu = prop
                    ops.section("ElasticMembranePlateSection",k,E,nu,t,0.)
                elif len(prop)==9:
                    ops.nDMaterial("ElasticOrthotropic",k,*prop)
                    ops.section("PlateFiber",k,k,t)
                else:
                    raise ValueError("Informe E e Poisson ou as nove constantes ortotrópicas locais.")
                secoes[chave] = k
            eixo = pontos[ids[1]]-pontos[ids[0]]
            ops.element("ASDShellQ4",j,*(i+1 for i in ids),secoes[chave],"-corotational","-local",*eixo)
        ops.timeSeries("Linear",1)
        ops.pattern("Plain",1,1)
        soma = np.zeros(3)
        for i,f in forcas.items():
            if len(f)!=3 or not 0<=i<len(nos):
                raise ValueError("Força nodal inválida.")
            ops.load(i+1,*f,0.,0.,0.)
            soma += f
        ops.constraints("Plain")
        ops.numberer("RCM")
        ops.system("UmfPack")
        ops.test("NormDispIncr",1e-9,60)
        ops.algorithm("Newton")
        ops.integrator("LoadControl",1/passos)
        ops.analysis("Static")
        if ops.analyze(passos):
            raise ValueError("Sem convergência estática.")
        ops.reactions()
        reacoes = {i:ops.nodeReaction(i+1) for i in apoios}
        saldo = soma+np.sum([v[:3] for v in reacoes.values()],axis=0)
        if not np.isfinite(saldo).all() or np.linalg.norm(saldo)>1e-6*max(1.,np.linalg.norm(soma)):
            raise ValueError("Equilíbrio de forças não confirmado.")
        return dict(deslocamentos_mm=[ops.nodeDisp(i+1)[:3] for i in range(len(nos))],
                    reacoes_N_Nmm=reacoes,saldo_N=saldo.tolist())
    finally:
        ops.wipe()


def paineis_depositados(trechos, origem, forma, passo, material, angulo=0.):
    """Placa XY em mm. Espessura equivalente por área de união em cada plano Z."""
    import shapely as sh
    from shapely.affinity import rotate, translate
    from collections import defaultdict
    nx, ny = forma
    if min(nx, ny, passo) <= 0:
        raise ValueError("Grade inválida")
    x, y = np.meshgrid(np.arange(nx)*passo, np.arange(ny)*passo)
    celulas = sh.box(x, y, x+passo, y+passo)
    camadas = defaultdict(list)
    for t in trechos:
        if t.auxiliar():
            continue
        if not t.altura or t.altura <= 0 or not np.isclose(t.a[2],t.b[2]):
            raise ValueError("Só cordões planos com altura conhecida")
        p = translate(t.area(), -origem[0], -origem[1])
        camadas[t.b[2]].append((t.altura,rotate(p,-angulo,origin=(0,0))))
    esp = np.zeros_like(x, float)
    anterior = None
    for z, faixas in sorted(camadas.items()):
        alturas = np.array([h for h,_ in faixas])
        if anterior is not None:
            alturas = np.minimum(alturas,z-anterior)
        anterior = z
        valores = np.unique(alturas)
        inferior = 0
        for h in valores:
            solido = sh.union_all([p for altura,(_,p) in zip(alturas,faixas) if altura>=h])
            esp += (h-inferior)*sh.area(sh.intersection(celulas,solido))/passo**2
            inferior = h
    ids, paineis = {}, []
    for j,i in zip(*np.where(esp>1e-7)):
        vertices = [(int(i+u),int(j+v)) for u,v in [(0,0),(1,0),(1,1),(0,1)]]
        paineis.append(([ids.setdefault(pt,len(ids)) for pt in vertices],float(esp[j,i]),material))
    if not paineis:
        raise ValueError("Nenhum painel depositado na janela")
    nos = [[i*passo,j*passo,0.] for i,j in ids]
    return nos,paineis,esp


def tracao(trechos, origem, forma, passo, E, nu, carga_N, angulo=0.):
    """Extensão axial. Solução 1D independente com área variável por faixa."""
    nos,paineis,esp = paineis_depositados(trechos,origem,forma,passo,"peca",angulo)
    areas = esp.sum(axis=0)*passo
    if min(areas)<=0 or E<=0 or carga_N<=0:
        raise ValueError("Seção interrompida ou dados inválidos")
    apoios = {i:[1]*6 for i,(x,y,z) in enumerate(nos) if x==0}
    fim = [i for i,(x,y,z) in enumerate(nos) if x==passo*forma[0]]
    # Tração uniforme na face. Cada aresta final contribui metade da área a cada nó.
    pesos = dict.fromkeys(fim,0.)
    for ids,h,_ in paineis:
        if ids[1] in pesos and ids[2] in pesos:
            for i in ids[1:3]:
                pesos[i] += passo*h/2
    forcas = {i:[carga_N*pesos[i]/areas[-1],0,0] for i in fim}
    r = cascas(nos,paineis,apoios,forcas,{"peca":(E,nu)})
    return dict(fem_mm=float(sum(pesos[i]*r["deslocamentos_mm"][i][0] for i in fim)/areas[-1]),
                barra_mm=float(np.sum(carga_N*passo/(E*areas))),
                reacao_N=sum(float(v[0]) for v in r["reacoes_N_Nmm"].values()),
                espessura_mm=esp.tolist(),origem_mm=origem,angulo_graus=angulo,
                E_MPa=E,nu=nu,carga_N=carga_N)

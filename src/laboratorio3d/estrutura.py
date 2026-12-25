"""Cascas quadrilaterais no OpenSees. Unidades mm, MPa e N."""
import numpy as np


def cascas(nos, paineis, apoios, forcas, materiais, passos=10, *, pulso=None):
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
        if not paineis:
            raise ValueError("Faltam painéis")
        if pulso is None:
            ops.timeSeries("Linear",1)
        else:
            dt, fatores, massas_g = pulso
            if (len(fatores)<2 or fatores[0]!=0 or not 0<dt<float("inf")
                    or not np.isfinite(fatores).all() or not massas_g):
                raise ValueError("Informe o histórico de carga a partir do repouso")
            for i,m in massas_g.items():
                if not 0<=i<len(nos) or not 0<m<float("inf"):
                    raise ValueError("Confira as massas nodais")
                ops.mass(i+1,*([m*1e-6]*3),0.,0.,0.)
            ops.timeSeries("Path",1,"-dt",dt,"-values",*map(float,fatores),"-useLast")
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
        if pulso is not None:
            ops.integrator("Newmark",.5,.25)
            ops.analysis("Transient")
            historico=[]
            for passo in range(1,len(fatores)):
                if ops.analyze(1,dt):
                    raise ValueError("Sem convergência no pulso")
                u=np.array([ops.nodeDisp(i+1)[:3] for i in range(len(nos))])
                historico.append(dict(t_s=ops.getTime(),fator=ops.getLoadFactor(1),
                    max_mm=float(np.linalg.norm(u,axis=1).max()),**tensoes(ops,paineis)))
            return dict(historico=historico)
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
                    reacoes_N_Nmm=reacoes,saldo_N=saldo.tolist(),**tensoes(ops,paineis))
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
    return paineis_por_espessura(esp,passo,material)


def paineis_por_espessura(esp,passo,material):
    """Reaproveita o mapa em mm da deposição sem repetir a interseção dos cordões."""
    esp = np.asarray(esp,float)
    if (esp.ndim!=2 or not np.isfinite(esp).all() or np.any(esp<0)
            or not 0<passo<float("inf")):
        raise ValueError("Confira a grade de espessuras")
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
                tracao_MPa=r["tracao_MPa"],cisalhamento_MPa=r["cisalhamento_MPa"],
                barra_mm=float(np.sum(carga_N*passo/(E*areas))),
                reacao_N=sum(float(v[0]) for v in r["reacoes_N_Nmm"].values()),
                espessura_mm=esp.tolist(),origem_mm=origem,angulo_graus=angulo,
                E_MPa=E,nu=nu,carga_N=carga_N)


def tensoes(ops,paineis):
    """Resultantes de casca homogênea nos pontos de Gauss. Índices de painel desde zero."""
    campos = np.array([ops.eleResponse(i+1,"stresses") for i in range(len(paineis))])
    if campos.shape!=(len(paineis),32) or not np.isfinite(campos).all():
        raise ValueError("Confira as oito resultantes em cada ponto de integração")
    r = campos.reshape(-1,4,8)
    t = np.asarray([p[1] for p in paineis])[:,None,None]
    faces = np.concatenate([r[:,:,:3]/t+s*6*r[:,:,3:6]/t**2 for s in (-1,1)],axis=1)
    x,y,tau = np.moveaxis(faces,2,0)
    meio,raio = (x+y)/2,np.hypot((x-y)/2,tau)
    out = {}
    for nome,v in (("tracao",np.maximum(0,meio+raio)),("compressao",np.maximum(0,raio-meio)),
                   ("cisalhamento",abs(tau)),("cisalhamento_transversal_medio",np.linalg.norm(r[:,:,6:]/t,axis=2))):
        out[nome+"_MPa"] = float(v.max())
        out[nome+"_painel"] = int(np.argmax(v.max(axis=1)))
    return out


def distribuir(nos,paineis,*,pressao_MPa=0.,densidade_g_cm3=0.,gravidade=(0,0,-9.80665)):
    """Integra pressão normal orientada e peso próprio em painéis planos com quadratura 2×2."""
    p = np.asarray(nos,float)
    g = np.asarray(gravidade,float)
    if g.shape!=(3,) or not np.isfinite([*g,pressao_MPa,densidade_g_cm3]).all() or densidade_g_cm3<0:
        raise ValueError("Carga inválida")
    cargas,massas = {},{}
    u,v = np.array([[-1,-1],[1,-1],[1,1],[-1,1]]).T
    for ids,t,_ in paineis:
        x = p[list(ids)]
        for a,b in np.array([u,v]).T/np.sqrt(3):
            N = (1+a*u)*(1+b*v)/4
            area = np.cross((u*(1+b*v))@x/4,(v*(1+a*u))@x/4)
            m = np.linalg.norm(area)*t*densidade_g_cm3/1000
            for i,w in zip(ids,N):
                cargas[i] = cargas.get(i,np.zeros(3))+w*(pressao_MPa*area+m*g/1000)
                massas[i] = massas.get(i,0.)+w*m
    return cargas,massas


def binario(nos,indices,momento_Nmm):
    """Distribui um momento puro no grupo de nós por forças de resultante nula."""
    ids = list(indices)
    x = np.asarray(nos,float)[ids]
    r = x-x.mean(axis=0)
    J = r.T@r
    A = np.trace(J)*np.eye(3)-J
    if len(ids)!=len(set(ids)) or np.linalg.matrix_rank(A)<3:
        raise ValueError("Selecione uma região com nós não colineares")
    f = np.cross(np.linalg.solve(A,momento_Nmm),r)
    if not np.isfinite(f).all() or not np.allclose(np.cross(r,f).sum(axis=0),momento_Nmm):
        raise ValueError("Momento inconsistente")
    return dict(zip(ids,f))


def conducao(camadas,area_mm2,delta_C):
    """Condução estacionária 1D em série, espessuras em mm e k efetivo em W/(m K)."""
    x = np.asarray(camadas,float)
    if (x.ndim!=2 or x.shape[1]!=2 or not len(x) or np.any(x<=0) or not np.isfinite(x).all()
            or not area_mm2>0 or not np.isfinite([area_mm2,delta_C]).all()):
        raise ValueError("Use espessuras, condutividades e área positivas")
    R = 1000*x[:,0]/(area_mm2*x[:,1])
    q = delta_C/R.sum()
    return dict(resistencia_K_W=float(R.sum()),fluxo_W=float(q),quedas_C=(q*R).tolist())


def secoes_projetadas(espessura_mm,passo):
    """Faixas normais a X. Retângulos centrados em Z=0 na casca de espessura equivalente."""
    esp = np.asarray(espessura_mm,float)
    if (esp.ndim!=2 or not esp.size or not np.isfinite(esp).all() or np.any(esp<0)
            or not 0<passo<float("inf")):
        raise ValueError("Confira o mapa de deposição em mm")
    return dict(x_mm=((np.arange(esp.shape[1])+.5)*passo).tolist(),
                area_mm2=(passo*esp.sum(axis=0)).tolist(),
                I_y_mm4=(passo*(esp**3).sum(axis=0)/12).tolist())

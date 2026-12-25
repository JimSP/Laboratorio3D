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

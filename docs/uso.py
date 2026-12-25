"""Cenários de uso do organizador. Copie para ensaios e use python-lab. N, mm e MPa."""
from pathlib import Path
import json
import numpy as np
from math import ceil
from laboratorio3d.estrutura import cascas, paineis_por_espessura

pla = json.loads(Path('materiais/bambu-pla-basic-v3.json').read_text())['mecanica']['young_MPa']
ex,ez = [pla[k]['valor'] for k in ('xy','z')]
versoes = {'B':(2.,2.), 'C':(1.4,1.4), 'D':(2.,2.), 'E':(2.,1.4)}


def conjunto(nome, lateral, frente=0., passo=3., meia_faixa=6.):
    """Meia caixa por simetria em X. Apoio plano e travamento longitudinal da base."""
    t,p = versoes[nome]
    if lateral==0 and frente==0:
        # Sem peso próprio ou pré-tensão, a configuração inicial é a solução exata.
        return dict(folga=3.,altura=2.,frente=0.,tracao=0.,abre=0.)
    b = 2. if nome=='B' else 1.4
    A,B = 45-t/2,50-p/2
    def grade(r):
        return np.r_[np.linspace(0,meia_faixa,ceil(meia_faixa/passo)+1)[:-1],
                     np.linspace(meia_faixa,r,ceil((r-meia_faixa)/passo)+1)]
    x,y = grade(A),grade(B)
    y = np.r_[-y[:0:-1],y]
    z = np.linspace(b/2,30,ceil((30-b/2)/passo)+1)
    ids,faces = {},[]
    def malha(U,V,pos,d,mat):
        grid = np.array([[ids.setdefault(pos(u,v),len(ids)) for u in U] for v in V])
        for j in range(len(V)-1):
            for i in range(len(U)-1):
                indices = [int(grid[j+dv,i+du]) for du,dv in [(0,0),(1,0),(1,1),(0,1)]]
                faces.append((indices,d,mat))
        return grid
    lado = malha(y,z,lambda u,v:(A,u,v),t,'parede')
    curta = malha(x,z,lambda u,v:(u,-B,v),p,'parede')
    malha(x,z,lambda u,v:(u,B,v),p,'parede')
    malha(x,y,lambda u,v:(u,v,z[0]),b,'base')
    nos = np.array(list(ids))
    fix,f = {},{}
    for i,(u,v,a) in enumerate(nos):
        r = [u==0,a==z[0],a==z[0],a==z[0],u==0 or a==z[0],u==0]
        if any(r):
            fix[i]=list(map(int,r))
    for mal,coord,direcao,F in [(lado,y,0,lateral),(curta,x,1,-frente)]:
        for i,ds in enumerate(np.diff(coord)):
            if max(abs(coord[i]),abs(coord[i+1]))<=meia_faixa:
                for j in mal[-1,i:i+2]:
                    f.setdefault(int(j),[0.,0.,0.])[direcao]+=float(F*ds/(4*meia_faixa))
    assert np.allclose(np.sum(list(f.values()),axis=0),[lateral,-frente/2,0.])
    nu,g = .3,800.
    prop = {'parede':(ex,ez,ex,nu,nu,nu,g,g,ex/(2+2*nu)), 'base':(ex,nu)}
    r = cascas(nos.tolist(),faces,fix,f,prop,passos=2)
    u = np.array(r['deslocamentos_mm'])
    re = r['reacoes_N_Nmm']
    M = sum(np.cross(nos[i]+u[i],a[:3])+a[3:] for i,a in re.items())
    M += sum(np.cross(nos[i]+u[i],a) for i,a in f.items())
    if np.linalg.norm(M)>max(1e-8,.003*(lateral+frente)*50):
        raise ValueError('Desequilíbrio de momento na montagem deformada.')
    # Intervalos de curso em que cada nó de superfície passa entre as guias.
    inicio = np.maximum(0.,58+nos[:,1]+u[:,1]-125-p/2)
    fim = np.minimum(115.,58+nos[:,1]+u[:,1]+3+p/2)
    folga = 48-(nos[:,0]+u[:,0]+t/2)
    livre = min(folga[inicio<=fim])
    return dict(folga=float(livre),altura=float(2-u[:,2].max()),
                frente=float(-u[curta,1].min()),tracao=float(r['tracao_MPa']),
                abre=float(u[lado[-1,len(y)//2],0]))


def equivalente(fracoes,camada=.2):
    """Seção por unidade de largura. A hipótese é de ligação perfeita entre camadas."""
    z = (np.arange(len(fracoes))+.5)*camada
    eixo = np.average(z,weights=fracoes)
    inercia = np.dot(fracoes,camada**3/12+camada*(z-eixo)**2)
    return float((12*inercia)**(1/3))


def cobertura(gcode):
    """Projeção por camada na região de 40 x 40 mm da mesa do exemplo."""
    import sys
    from shapely import box,union_all
    sys.path.append(".agents/skills/fatiamento-fdm/scripts")
    from deposito import ler
    with Path(gcode).open() as f:
        ts = ler(f)
    regiao = box(145,140,185,180)
    fracao = []
    for j in range(1,11):
        camada = union_all([t.area() for t in ts if t.camada==j and not t.auxiliar()])
        area = camada.intersection(regiao).area
        if area<1e-6:
            break
        fracao.append(area/regiao.area)
    return fracao


def fundo(t,vao,passo):
    """Janela quadrada de apoio descontínuo. Carga de 10 N em 10 × 10 mm."""
    m = round(vao/passo)
    nos,faces,_ = paineis_por_espessura(np.full((m,m),t),passo,'base')
    fix = {i:[int(x==0), int(y==0), 1,0,0,0] for i,(x,y,_) in enumerate(nos)
           if x in (0,vao) or y in (0,vao)}
    forcas = {}
    for ids,_,_ in faces:
        x,y,_=np.mean([nos[i] for i in ids],axis=0)
        if max(abs(x-vao/2),abs(y-vao/2))<5:
            for i in ids:
                forcas.setdefault(i,[0.,0.,0.])[2]-=.1*passo**2/4
    assert np.isclose(sum(v[2] for v in forcas.values()),-10.)
    r=cascas(nos,faces,fix,forcas,{'base':(ex,.30)},passos=2)
    return -min(v[2] for v in r['deslocamentos_mm'])


def mola(nome,livre=90.,k=4.,mu=.3):
    """Equilíbrio de mola linear sem pré-carga interna com sapatas sem deslizamento."""
    largura = 90-2*versoes[nome][0]
    if livre<=largura:
        return dict(normal=0.,retencao=0.)
    def residuo(normal):
        r = conjunto(nome,normal,passo=3.)
        return normal-k*(livre-largura-2*r["abre"])
    # Raiz por interpolação secante, limitada à faixa simulada da montagem.
    a,b = 0.,min(15.,k*(livre-largura))
    fa,fb = -k*(livre-largura),residuo(b)
    if fb < 0:
        raise ValueError("Amplie o intervalo da busca e confira contato com as guias.")
    for _ in range(9):
        c = (a*fb-b*fa)/(fb-fa)
        fc = residuo(c)
        if abs(fc)<.005:
            r = conjunto(nome,c,passo=2.)
            return dict(normal=c,retencao=2*mu*c,folga=r["folga"],
                        erro_refinado_N=c-k*(livre-largura-2*r["abre"]))
        if fc<0:
            a,fa = c,fc
        else:
            b,fb = c,fc
    raise ValueError("A mola não convergiu.")


if __name__=='__main__':
    for nome in versoes:
        print(nome,'mola',mola(nome),flush=True)
        for passo in (3.,2.):
            print(nome,passo,conjunto(nome,10.,10.,passo),flush=True)
    # Frações arredondadas do G-code B. Com o arquivo, recalcule com cobertura().
    camadas = [1.,1.,1.,.159,.159,.889,1.,1.,1.,1.]
    for t in (1.4,2.,equivalente(camadas)):
        for vao in (20,40):
            print("fundo",t,vao,[fundo(t,vao,s) for s in (2.5,1.25)],flush=True)

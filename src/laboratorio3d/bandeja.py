"""Bandeja aberta simétrica, plana e sem nervuras. Casca em mm, MPa e N."""
from math import ceil
import numpy as np
from .estrutura import cascas


def reconhecer(m):
    """Confirme material e cavidade por diferença simétrica com o sólido ideal."""
    import trimesh
    x,y,z = [np.unique(np.round(v-v.min(),5)) for v in m.vertices.T]
    if (len(x),len(y),len(z))!=(4,4,3):
        return
    a,d,h,t,p,b = map(float,(x[-1],y[-1],z[-1],x[1],y[1],z[1]))
    if abs(a-x[2]-t)>2e-5 or abs(d-y[2]-p)>2e-5:
        return
    def caixa(tamanho,centro):
        return trimesh.creation.box(tamanho).apply_translation(centro)
    ideal = caixa([a,d,h],[a/2,d/2,h/2]).difference(
        caixa([a-2*t,d-2*p,h],[a/2,d/2,h/2+b]))
    local = m.copy().apply_translation(-m.bounds[0])
    if sum(abs(i.difference(j).volume) for i,j in ((ideal,local),(local,ideal)))>1e-5*m.volume:
        return
    return dict(largura=a,profundidade=d,altura=h,lado=t,frente=p,fundo=b)


def simular(forma,lateral,frente,contato,ex,ez):
    """Base apoiada em Z e travada em Y. Carga central na borda, com simetria X."""
    a,d,h = [forma[k] for k in ("largura","profundidade","altura")]
    t,p,b = [forma[k] for k in ("lado","frente","fundo")]
    A,B = (a-t)/2,(d-p)/2
    meia_faixa = contato/2
    if not 0 < meia_faixa < min(A,B):
        raise ValueError("A faixa deve caber nas duas paredes.")
    if lateral==frente==0:
        return dict(abre=0.,lateral=0.,frente=0.,sobe=0.,tracao=0.)
    passo = max(a,d,h)*.03
    def grade(r):
        return np.r_[np.linspace(0,meia_faixa,ceil(meia_faixa/passo)+1)[:-1],
                     np.linspace(meia_faixa,r,ceil((r-meia_faixa)/passo)+1)]
    x,y = grade(A),grade(B)
    y = np.r_[-y[:0:-1],y]
    z = np.linspace(b/2,h,ceil((h-b/2)/passo)+1)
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
    if not np.allclose(np.sum(list(f.values()),axis=0),[lateral,-frente/2,0.]):
        raise ValueError("Resultante incorreta.")
    nu,g = .3,800.
    prop = {'parede':(ex,ez,ex,nu,nu,nu,g,g,ex/(2+2*nu)), 'base':(ex,nu)}
    r = cascas(nos.tolist(),faces,fix,f,prop,passos=2)
    u = np.array(r['deslocamentos_mm'])
    re = r['reacoes_N_Nmm']
    M = sum(np.cross(nos[i]+u[i],a[:3])+a[3:] for i,a in re.items())
    M += sum(np.cross(nos[i]+u[i],a) for i,a in f.items())
    if np.linalg.norm(M)>max(1e-8,.003*(lateral+frente)*50):
        raise ValueError('Desequilíbrio de momento na montagem deformada.')
    return dict(abre=float(u[lado[-1,len(y)//2],0]),
                lateral=float(u[lado,0].max()),frente=float(-u[curta,1].min()),
                sobe=float(u[:,2].max()),tracao=float(r["tracao_MPa"]))

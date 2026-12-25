"""Sólido linear de referência. Coordenadas em mm, forças em N, tempo em s."""
from itertools import product

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu
from shapely import contains_xy
from shapely.geometry import Polygon

CANTOS = np.array(list(product((0,1),repeat=3)))
SINAIS = 2*CANTOS-1


def divisoes(m,eixo,n):
    """Conserve planos importantes (faces de paredes finas, degraus e nervuras)."""
    a,b = m.bounds[:,eixo]
    x = np.unique(np.round((m.vertices[:,eixo]-a)/(b-a),8))
    # Peças curvas usam a grade regular. Para poucos planos, subdivida o maior vão.
    if len(x)>n+1:
        return np.linspace(a,b,n+1)
    partes = np.ones(len(x)-1,int)
    while partes.sum()<n:
        partes[np.argmax(np.diff(x)/partes)] += 1
    return a+(b-a)*np.r_[np.concatenate([np.linspace(u,v,k,endpoint=False)
        for u,v,k in zip(x,x[1:],partes)]),1.]


def malha(m,n):
    """Classificação pelo centro da célula. Paridade de contornos inclui furos."""
    if m.body_count!=1:
        raise ValueError("Separe os sólidos e defina as interfaces de contato.")
    tamanhos = np.broadcast_to(n,(3,))
    e = [divisoes(m,j,int(tamanhos[j])) for j in range(3)]
    x,y,z = [(v[1:]+v[:-1])/2 for v in e]
    dentro = np.zeros(tamanhos,bool)
    for i,h in enumerate(z):
        corte = m.section(plane_origin=[0,0,h],plane_normal=[0,0,1])
        if corte is None:
            continue
        for anel in corte.discrete:
            p = Polygon(anel[:,:2])
            if not p.is_valid:
                raise ValueError("Seção ambígua na discretização.")
            dentro[:,:,i] ^= contains_xy(p.buffer(min(m.extents)*1e-10),x[:,None],y[None,:])
    if ndimage.label(dentro)[1]!=1:
        raise ValueError("Grade desconectada. Refine ou modele os contatos.")
    cel = np.argwhere(dentro)
    if np.any(cel.min(0)!=0) or np.any(cel.max(0)!=tamanhos-1):
        raise ValueError("A grade perdeu uma extremidade. Refine a discretização.")
    # Euler do complexo de cubos (V-A+F-C). Em um sólido orientável vale metade
    # da característica da superfície. Uma passagem perdida exige nova malha.
    def unir(a,d):
        return np.pad(a,[(0,int(i==d)) for i in range(3)]) | np.pad(
            a,[(int(i==d),0) for i in range(3)])
    faces = [unir(dentro,j) for j in range(3)]
    arestas = [unir(faces[j],(j+1)%3) for j in range(3)]
    chi = (unir(arestas[0],2).sum()-sum(a.sum() for a in arestas)
           +sum(f.sum() for f in faces)-len(cel))
    if chi*2 != m.euler_number:
        raise ValueError("A discretização alterou a topologia da peça.")
    idx,elem = np.unique((cel[:,None,:]+CANTOS).reshape(-1,3),axis=0,return_inverse=True)
    pos = np.column_stack([v[idx[:,j]] for j,v in enumerate(e)])
    return pos,elem.reshape(-1,8)


def matriz(ids,local,tamanho):
    i = np.broadcast_to(ids[:,:,None],local.shape)
    j = np.broadcast_to(ids[:,None,:],local.shape)
    return sparse.coo_matrix((local.ravel(),(i.ravel(),j.ravel())),shape=(tamanho,tamanho)).tocsc()


def elementos(pos,elem,E,nu,rho):
    """Hexaedros trilineares. Gauss 2×2×2. Massa concentrada, calor com k unitário."""
    if not (E>0 and -1<nu<.5 and rho>0):
        raise ValueError("Propriedades inválidas.")
    dims = pos[elem[:,-1]]-pos[elem[:,0]]
    vol = np.prod(dims,axis=1)
    mass = np.bincount(elem.ravel(),np.repeat(vol*(rho*1e-9/8),8))
    # Reutilize o bloco local para células congruentes.
    medidas,ind = np.unique(dims,axis=0,return_inverse=True)
    escala = np.prod(medidas,axis=1)[:,None,None]/8
    D = np.eye(6)*2
    D[3:,3:] *= .5
    D[:3,:3] += 2*nu/(1-2*nu)
    D *= E/(2*(1+nu))
    K = np.zeros((len(medidas),33,33))
    H = np.zeros((len(medidas),8,8))
    for q in SINAIS/np.sqrt(3):
        fatores = 1+SINAIS*q
        grad = (SINAIS*np.prod(fatores,axis=1)[:,None]/fatores)/(4*medidas[:,None,:])
        H += escala*(grad@grad.transpose(0,2,1))/1000
        # Modos internos 1-ξ², 1-η², 1-ζ² por componente. Jacobiano constante.
        internos = -4*np.diag(q)[None,:,:]/medidas[:,None,:]
        grad = np.concatenate([grad,internos],axis=1)
        B = np.zeros((len(medidas),6,33))
        for j in range(3):
            k = (j+1)%3
            B[:,j,j::3] = grad[:,:,j]
            B[:,3+j,j::3] = grad[:,:,k]
            B[:,3+j,k::3] = grad[:,:,j]
        K += escala*(B.transpose(0,2,1)@D@B)
    K = K[:,:24,:24]-K[:,:24,24:]@np.linalg.solve(K[:,24:,24:],K[:,24:,:24])
    dof = (3*elem[:,:,None]+np.arange(3)).reshape(-1,24)
    return matriz(dof,K[ind],3*len(pos)),matriz(elem,H[ind],len(pos)),mass,vol,D


def faces(pos,elem,eixo,sinal):
    """Áreas tributárias da superfície extrema, sem carregar nós de arestas isoladas."""
    ponta = sinal*pos[:,eixo]
    ids = elem[:,SINAIS[:,eixo]==sinal]
    ids = ids[(ponta[ids]==ponta.max()).all(axis=1)]
    area = np.prod(np.delete(np.ptp(pos[ids],axis=1),eixo,axis=1),axis=1)
    return np.bincount(ids.ravel(),np.repeat(area/4,4),minlength=len(pos))


def pulso(K,mass,f,dt,passos):
    """Meia senoide de duração passos*dt e igual janela de resposta livre."""
    M = sparse.diags(mass,format="csc")
    resolver = splu(M+K*(dt**2/4)).solve
    u = v = a = np.zeros_like(f)
    curva = [0.]
    for i in range(1,2*passos+1):
        carga = np.sin(np.pi*i/passos) if i<passos else 0.
        previsto = u+dt*v+(dt**2/4)*a
        seguinte = resolver(carga*f-K@previsto)
        u = previsto+(dt**2/4)*seguinte
        v = v+(dt/2)*(a+seguinte)
        a = seguinte
        curva.append(float(np.linalg.norm(u.reshape(-1,3),axis=1).max()))
    return curva


def resolver(pos,elem,sistema,apoio,casos,passos):
    """Resolve todas as solicitações com a mesma fatoração por face."""
    K,H,mass,_,D = sistema
    eixo = "XYZ".index(apoio[0])
    sinal = 1 if apoio[1]=="-" else -1
    preso = faces(pos,elem,eixo,-sinal)>0
    area = faces(pos,elem,eixo,sinal)
    livres = np.repeat(~preso,3)
    k = K[livres,:][:,livres]
    peso = area/area.sum()
    centro = peso@pos
    normal = np.eye(3)[eixo]*sinal
    tangente = np.cross(normal,pos-centro)
    momento = (peso@np.sum(tangente**2,axis=1))
    f = []
    for c in casos:
        forca = np.asarray(c.get("forca_N",[0.]*3))
        torque = c.get("torque_Nmm",0.)
        pressao = c.get("pressao_MPa",0.)
        g = c.get("gravidade_m_s2",[0.]*3)
        vetor = (peso[:,None]*(forca+torque*tangente/momento)
                 -area[:,None]*normal*pressao+mass[:,None]*np.asarray(g)*1000)
        if not np.allclose(np.cross(pos-centro,vetor-mass[:,None]*np.asarray(g)*1000).sum(0),
                           torque*normal,atol=1e-7):
            raise ValueError("Confira o momento aplicado na extremidade.")
        f.append(vetor.ravel())
    F = np.column_stack(f)
    U = np.zeros_like(F)
    U[livres] = splu(k).solve(F[livres])
    erro = K@U-F
    if not np.allclose(erro[livres],0.,atol=1e-7):
        raise ValueError("Desequilíbrio nos graus livres.")
    saida = {}
    # No centro os gradientes dos modos internos são nulos. As seis componentes
    # são XX, YY, ZZ, XY, YZ, ZX. Valores amostrados, não picos de ruptura.
    grad = SINAIS/(4*(pos[elem[:,-1]]-pos[elem[:,0]])[:,None,:])
    for j,c in enumerate(casos):
        u = U[:,j].reshape(-1,3)
        r = (F[:,j]+erro[:,j]*~livres).reshape(-1,3)
        if not np.allclose(r.sum(0),0,atol=1e-6) or not np.allclose(
                np.cross(pos-centro,r).sum(0),0,atol=1e-5):
            raise ValueError("Reações incompatíveis com força ou momento.")
        norma = np.linalg.norm(u,axis=1)
        imax = int(norma.argmax())
        g = grad.transpose(0,2,1)@u[elem]
        deformacao = np.column_stack([g[:,i,i] for i in range(3)]+[
            g[:,i,k]+g[:,k,i] for i,k in [(0,1),(1,2),(2,0)]])
        tensao = deformacao@D
        saida[c["nome"]] = dict(max_mm=float(norma[imax]),local_mm=pos[imax].tolist(),
                                normal_MPa=float(np.abs(tensao[:,:3]).max()),
                                cisalhamento_MPa=float(np.abs(tensao[:,3:]).max()),
                                media_face_mm=(peso@u).tolist())
    if not passos:
        return saida
    transiente = pulso(k,np.repeat(mass,3)[livres],F[livres,0],.001/passos,passos)
    T = (area>0).astype(float)
    interior = ~(preso | (area>0))
    T[interior] = splu(H[interior,:][:,interior]).solve(-(H@T)[interior])
    q = H@T
    if not np.isclose(q[preso].sum(),-q[area>0].sum(),atol=1e-9):
        raise ValueError("Balanço térmico inconsistente.")
    saida["conducao"] = dict(condutancia_referencia_W_K=float(q[area>0].sum()))
    saida["pulso"] = dict(max_mm=max(transiente),dt_s=.001/passos,curva_mm=transiente)
    return saida

"""Estimativa de flexão da parede longa com a base engastada. N, mm e MPa."""
from pathlib import Path
import json
import numpy as np
from laboratorio3d.estrutura import cascas


def resposta(t, fundo, forca, *, n=8, largura=100, e=2060., nu=.30):
    # Faixa vertical de 100 mm. Bordas laterais livres, sem reforço dos cantos.
    h = 30 - fundo
    m = 5*n//2
    nos = [[100*i/m,0,h*j/n] for j in range(n+1) for i in range(m+1)]
    fixos = {i:[1]*6 for i in range(m+1)}
    paineis = []
    for j in range(n):
        for i in range(m):
            k = j*(m+1)+i
            paineis.append(([k,k+1,k+m+2,k+m+1],t,"PLA"))
    cargas = {}
    for i in range(m):
        x0,x1 = i*100/m,(i+1)*100/m
        fracao = max(0.,min(x1,50+largura/2)-max(x0,50-largura/2))/largura
        for k in (i,i+1):
            cargas.setdefault(n*(m+1)+k,[0.,0.,0.])[1] += forca*fracao/2
    r = cascas(nos,paineis,fixos,cargas,{"PLA":(e,nu)},passos=4)
    u = np.asarray(r["deslocamentos_mm"])
    momento = np.zeros(3)
    for k,f in cargas.items():
        momento += np.cross(nos[k]+u[k],f)
    for k,reacao in r["reacoes_N_Nmm"].items():
        momento += np.cross(nos[k],reacao[:3])+reacao[3:]
    assert np.linalg.norm(momento)<.002*forca*h
    return float(max(u[:,1])),r["tracao_MPa"]


if __name__=="__main__":
    E = json.loads(Path("materiais/bambu-pla-basic-v3.json").read_text())["mecanica"]["young_MPa"]["z"]
    for nome,t,f in [("B",2,2),("C",1.4,1.4),("D",2,1.4)]:
        referencia = 4*(30-f)**3/(E["valor"]*100*t**3)
        controle = resposta(t,f,1,nu=0.,e=E["valor"])[0]
        assert abs(controle/referencia-1)<.03
        print(nome, "controle",referencia,controle,flush=True)
        for w in (100,20):
            for n in (8,16):
                print(nome,w,n,"10 N",resposta(t,f,10,n=n,largura=w,e=E["valor"]),flush=True)
            lo,hi = 0,80
            for _ in range(8):
                meio = (lo+hi)/2
                if resposta(t,f,meio,largura=w,e=E["valor"])[0]<3:
                    lo = meio
                else:
                    hi = meio
            # Confira cada lado da transição também na malha refinada.
            for carga,direcao in ((lo,-1),(hi,1)):
                for _ in range(10):
                    mm,mpa = resposta(t,f,carga,n=16,largura=w,e=E["valor"])
                    if (mm-3)*direcao>=0:
                        break
                    carga += direcao*.3125
                else:
                    raise ValueError("Reveja a faixa de contato.")
                print(nome,w,"contato",carga,mm,mpa,flush=True)
        for modulo in (E["valor"]-E["mais_menos"],E["valor"],E["valor"]+E["mais_menos"]):
            print(nome,"15 N em 20 mm",modulo,resposta(t,f,15,n=16,largura=20,e=modulo),flush=True)

"""Controle de seção NACA 0012. Reaproveita casos com assinatura da campanha."""
import argparse
import json
import hashlib
from pathlib import Path
import subprocess
import numpy as np
from laboratorio3d import perfil
from laboratorio3d.campanha import executar


def estudo(pasta):
    pasta=pasta.resolve()
    imagem=subprocess.check_output(["docker","image","inspect","laboratorio3d-openfoam:bookworm",
                                    "--format","{{.Id}}"],text=True).strip()
    versao=[imagem,hashlib.sha256(Path(perfil.__file__).read_bytes()).hexdigest(),"NACA0012",.31]
    grade={f"{r}_{a}":[r,a] for r in [900,1100] for a in [-4,0,4]}
    grade["1000_0"]=[1000,0]
    fino=dict(n=128,radial=52,dt=.004,fim=10.)
    def motor(c,v,p):
        dados=perfil.calcular(p/"caso",*c,.31,**v)
        (p/"forcas.json").write_text(json.dumps(dados))
        return dados["coeficientes"][1]
    def serie(nome,cond,config):
        raiz=pasta/nome
        resumo=executar(raiz,cond,{"base":config},"base",versao,motor)
        resultados={}
        for k,linha in resumo["cenarios"].items():
            v=linha["casos"]["base"]
            if v["estado"]!="ok":
                raise ValueError(v["motivo"])
            resultados[k]=json.loads((raiz/v["id"]/v["pasta"]/"forcas.json").read_text())
        return resultados
    bruto=serie("base",{"1000_0":[1000,0]},dict(n=96,radial=40,dt=.005,fim=8.))
    fino=serie("fino",grade,fino)
    return analisar(pasta,bruto,fino)


def analisar(pasta,bruto,fino):
    angulos=[-4,0,4]
    def campo(nome):
        return np.array([[fino[f"{r}_{a}"][nome] for a in angulos] for r in [900,1100]])
    c=campo("coeficientes")
    deriva=campo("deriva").max(axis=(0,1))
    # Demonstração de propagação de erro temporal, não um voo de validação.
    casos={str(v):dict(massa_kg=.001,inercia_kg_m2=1e-7,area_m2=.00015,corda_m=.0015,
        velocidade_ms=v,altura_m=.01,trajetoria_graus=-3,atitude_graus=-3,ar_kg_m3=1.2,
        cmq=0,clq=0,passo_s=.0001,limite_s=.1) for v in [9.5,10.5]}
    cd=fino["1000_0"]["coeficientes"][1]
    r=dict(cd_base=bruto["1000_0"]["coeficientes"][1],cd_fino=cd,
           desvio_referencia_pct=100*(cd/.11957-1),grade=fino,cenarios=casos,
           trajetorias=perfil.trajetorias(c,[9,11],angulos,deriva,casos))
    (pasta/"controle.json").write_text(json.dumps(r,indent=2))
    print(f"Cd {cd:.6f}. Desvio de {r['desvio_referencia_pct']:.2f}% da referência aproximada.")
    for nome,t in r["trajetorias"].items():
        print(nome,"m/s • intervalo de alcance em m",t["intervalo_m"],"• restaurador",t["restaurador_em_todos"])
    return r


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino",type=Path)
    estudo(p.parse_args().destino)

"""Seção simétrica NACA 00xx, corda e velocidade unitárias na simulação 2D."""
import json
import math
from pathlib import Path
import re
import numpy as np
from .fluidos import rodar


def vortices(angulo, cg, n=64):
    """Linha média reta. Vórtices a 1/4, não penetração a 3/4 de cada painel."""
    a = math.radians(angulo)
    x = (np.arange(n)+.25)/n
    controle = x+.5/n
    influencia = 1/(2*np.pi*(controle[:,None]-x))
    circulacao = np.linalg.solve(influencia, np.full(n, math.sin(a)))
    return [float(2*circulacao.sum()), 0., float(2*circulacao@(cg-x)*math.cos(a))]


def gerar(pasta, re_c, angulo, cg, n=96, radial=40, dt=.005, fim=8., espessura=.12):
    if not (0 < re_c and 0 < dt < fim and n%4 == 0 and n >= 32 and radial >= 12
            and 0 < espessura < .3 and abs(angulo) < 45 and 0 <= cg <= 1):
        raise ValueError("Parâmetros da seção inválidos")
    pasta = Path(pasta)
    dados = dict(re_c=re_c,angulo=angulo,cg=cg,n=n,radial=radial,dt=dt,fim=fim,espessura=espessura)
    if not np.isfinite(list(dados.values())).all():
        raise ValueError("Entrada não finita")
    pasta.mkdir(parents=True)
    (pasta/"parametros.json").write_text(json.dumps(dados))
    def gravar(nome, corpo, classe="dictionary"):
        p = pasta/nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("FoamFile\n{ version 2.0; format ascii; class "+classe+"; object "+p.name+"; }\n"+corpo+"\n")
    vertices, blocos = [], []
    faces = dict(perfil=[],entrada=[],saida=[],laterais=[])
    for i in range(n):
        u = 2*math.pi*i/n
        # Aumenta o espaçamento no bordo de fuga para evitar células degeneradas.
        t = u+.38*math.sin(u)
        x = (1+math.cos(t))/2
        y = 5*espessura*(.2969*math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4)
        if u > math.pi:
            y = -y
        for z in (0, .1):
            vertices.extend([f"({x} {y} {z})", f"({.5+20*math.cos(u)} {20*math.sin(u)} {z})"])
        a, b = i*4, (i+1)%n*4
        blocos.append(f"hex ({a} {a+1} {b+1} {b} {a+2} {a+3} {b+3} {b+2}) ({radial} 1 1) simpleGrading (600 1 1)")
        faces["perfil"].append(f"({a} {a+2} {b+2} {b})")
        faces["entrada" if n//4 <= i < 3*n//4 else "saida"].append(f"({a+1} {b+1} {b+3} {a+3})")
        faces["laterais"].extend([f"({a} {b} {b+1} {a+1})",f"({a+2} {a+3} {b+3} {b+2})"])
    contorno = ""
    for k, f in faces.items():
        tipo = dict(perfil="wall",laterais="empty").get(k,"patch")
        contorno += k+" { type "+tipo+"; faces ("+" ".join(f)+"); }\n"
    gravar("system/blockMeshDict","scale 1; vertices ("+" ".join(vertices)+"); blocks ("+
           " ".join(blocos)+"); edges (); boundary ("+contorno+"); mergePatchPairs ();")
    gravar("system/controlDict","""
    application pimpleFoam; startFrom startTime; startTime 0; stopAt endTime;
    endTime %s; deltaT %s; writeControl timeStep; writeInterval %d;
    writeFormat ascii; writePrecision 10; runTimeModifiable false;
    functions { cargas { type forces; libs ("libforces.so"); patches (perfil);
      rho rhoInf; rhoInf 1; CofR (%s 0 0); writeControl timeStep; writeInterval 1; } }
    """ % (fim, dt, round(fim/dt),cg))
    gravar("system/fvSchemes","""
    ddtSchemes { default backward; }
    gradSchemes { default Gauss linear; }
    divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U);
      div((nuEff*dev2(T(grad(U))))) Gauss linear; }
    laplacianSchemes { default Gauss linear corrected; }
    interpolationSchemes { default linear; }
    snGradSchemes { default corrected; }
    wallDist { method meshWave; }
    """)
    gravar("system/fvSolution","""
    solvers {
      p { solver GAMG; tolerance 1e-7; relTol .05; smoother GaussSeidel; }
      pFinal { $p; relTol 0; }
      U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0; }
      UFinal { $U; relTol 0; }
    }
    PIMPLE { nOuterCorrectors 1; nCorrectors 2; nNonOrthogonalCorrectors 1; }
    """)
    gravar("constant/transportProperties",f"transportModel Newtonian; nu [0 2 -1 0 0 0 0] {1/re_c};")
    gravar("constant/turbulenceProperties","simulationType laminar;")
    a = math.radians(angulo)
    v = f"({math.cos(a)} {math.sin(a)} 0)"
    gravar("0/U","""dimensions [0 1 -1 0 0 0 0]; internalField uniform %s;
    boundaryField { entrada { type fixedValue; value uniform %s; }
      perfil { type noSlip; } saida { type inletOutlet; inletValue uniform %s; value uniform %s; }
      laterais { type empty; } }"""%(v,v,v,v), "volVectorField")
    gravar("0/p","""dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
    boundaryField { entrada { type zeroGradient; } perfil { type zeroGradient; }
      saida { type fixedValue; value uniform 0; } laterais { type empty; } }""", "volScalarField")


def calcular(pasta, re_c, angulo, cg, **opcoes):
    gerar(pasta,re_c,angulo,cg,**opcoes)
    rodar(pasta,[["blockMesh"],["checkMesh"],["pimpleFoam"]],600)
    return ler(pasta,angulo,cg)


def ler(pasta,angulo,cg):
    """Média e variação das duas últimas janelas de 10% do transiente."""
    pasta = Path(pasta)
    if (pasta/"parametros.json").exists():
        parametros=json.loads((pasta/"parametros.json").read_text())
        if angulo!=parametros["angulo"] or cg!=parametros["cg"]:
            raise ValueError("Caso com ângulo ou centro de momentos diferente")
    def campo(nome):
        arq = pasta/"postProcessing/cargas/0"/(nome+".dat")
        dados = arq.read_text()
        centro = re.search(r"CofR\s*:\s*\(([^)]*)",dados)
        if not centro or not np.allclose(np.fromstring(centro[1],sep=" "),[cg,0,0]):
            raise ValueError("Centro de momentos diferente do solicitado")
        return np.loadtxt(dados.replace("(","").replace(")","").splitlines())
    f, m = campo("force"),campo("moment")
    controle = (pasta/"system/controlDict").read_text()
    fim = float(re.search(r"endTime\s+([\d.eE+-]+);",controle)[1])
    if (not np.isclose(f[-1,0],fim) or len(f)<20 or not np.array_equal(f[:,0],m[:,0])
            or not np.isfinite(f).all() or not np.isfinite(m).all()
            or "Mesh OK." not in (pasta/"01-checkMesh.log").read_text()
            or not (pasta/"02-pimpleFoam.log").read_text().strip().endswith("End")):
        raise ValueError("Série incompleta")
    a = math.radians(angulo)
    c, s = math.cos(a), math.sin(a)
    # Corpo com x do nariz para a cauda. Momento de nariz para cima é -Mz.
    dados = np.column_stack((c*f[:,2]-s*f[:,1], c*f[:,1]+s*f[:,2], -m[:,3]))/.05
    k = len(dados)//10
    media = dados[-k:].mean(axis=0)
    return dict(coeficientes=media.tolist(), deriva=np.abs(media-dados[-2*k:-k].mean(axis=0)).tolist(),
                faixa=np.ptp(dados[-k:],axis=0).tolist(),vortices=vortices(angulo,cg))


def trajetorias(grade, velocidades, angulos, margem, cenarios):
    """Propaga a caixa de perturbações sistemáticas CL/CD/Cm nos oito vértices."""
    from itertools import product
    from .voo import polar, simular
    a = np.asarray(grade,float)
    m = np.broadcast_to(np.asarray(margem,float),a.shape)
    if not np.isfinite(m).all() or (m<0).any():
        raise ValueError("Margem inválida")
    saida = {}
    for nome,parametros in cenarios.items():
        casos = []
        for sinais in [(0,0,0),*product((-1,1),repeat=3)]:
            matriz = a+m*sinais
            r = simular(polar(velocidades,angulos,matriz),**parametros)
            # Estabilidade estática longitudinal no intervalo tabulado.
            estavel = bool(np.all(np.diff(matriz[:,:,2],axis=1)<0))
            casos.append(dict(sinais=sinais,alcance_m=r["alcance_m"],duracao_s=r["duracao_s"],
                               restaurador=estavel))
        saida[nome] = dict(casos=casos,restaurador_em_todos=all(x["restaurador"] for x in casos),
                           intervalo_m=[fn(x["alcance_m"] for x in casos) for fn in (min,max)])
    return saida

"""Verificação local do OpenFOAM e do OpenSees contra soluções analíticas."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess

import numpy as np

IMAGEM = "laboratorio3d-openfoam:bookworm"


def difusao(pasta, n, passos):
    # Entre paredes fixas, u(y,0)=sin(pi*y), sem gradiente longitudinal.
    def escrever(nome, texto, classe="dictionary"):
        p = pasta/nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("FoamFile\n{ version 2.0; format ascii; class "+classe+"; object "+p.name+"; }\n"+texto)
    escrever("system/blockMeshDict", """
    scale 1;
    vertices ((0 0 0)(1 0 0)(1 1 0)(0 1 0)(0 0 1)(1 0 1)(1 1 1)(0 1 1));
    blocks (hex (0 1 2 3 4 5 6 7) (2 %d 1) simpleGrading (1 1 1));
    edges ();
    boundary (
      esquerda {type cyclic; neighbourPatch direita; faces ((0 4 7 3));}
      direita {type cyclic; neighbourPatch esquerda; faces ((1 2 6 5));}
      paredes {type wall; faces ((0 1 5 4)(3 7 6 2));}
      lados {type empty; faces ((0 3 2 1)(4 5 6 7));}
    );
    mergePatchPairs ();
    """ % n)
    escrever("system/controlDict", """
    application icoFoam;
    startFrom startTime; startTime 0; stopAt endTime; endTime 1;
    deltaT %s; writeControl timeStep; writeInterval %d; writeFormat ascii; writePrecision 14;
    """ % (1/passos, passos))
    escrever("system/fvSchemes", """
    ddtSchemes { default Euler; }
    gradSchemes { default Gauss linear; }
    divSchemes { default none; div(phi,U) Gauss linear; }
    laplacianSchemes { default Gauss linear corrected; }
    interpolationSchemes { default linear; }
    snGradSchemes { default corrected; }
    """)
    escrever("system/fvSolution", """
    solvers {
      p {solver PCG; preconditioner DIC; tolerance 1e-11; relTol 0;}
      pFinal { $p; relTol 0; }
      U {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-11; relTol 0;}
    }
    PISO { nCorrectors 2; nNonOrthogonalCorrectors 0; pRefCell 0; pRefValue 0; }
    """)
    escrever("constant/transportProperties", "nu [0 2 -1 0 0 0 0] 0.1;")
    bordas = """
    boundaryField {
      esquerda {type cyclic;} direita {type cyclic;}
      lados {type empty;} paredes {type %s;}
    }"""
    modo = np.repeat(np.sin(np.pi*(np.arange(n)+.5)/n), 2)
    lista = "\n".join(f"({v} 0 0)" for v in modo)
    escrever("0/U", f"dimensions [0 1 -1 0 0 0 0]; internalField nonuniform List<vector> {2*n}\n(\n{lista}\n);"
             + bordas % "noSlip", "volVectorField")
    escrever("0/p", "dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;"
             + bordas % "zeroGradient", "volScalarField")
    with (pasta/"motor.log").open("w") as f:
        subprocess.run(["docker","run","--rm","--pull=never","--network","none","--user",
                        f"{os.getuid()}:{os.getgid()}", "-v", f"{pasta}:/case", IMAGEM, "sh",
                        "-ec","blockMesh && checkMesh && icoFoam"], stdout=f, stderr=subprocess.STDOUT,
                       timeout=120, check=True)
    if "Mesh OK." not in (pasta/"motor.log").read_text():
        raise ValueError("Malha inválida.")
    campo = (pasta/"1/U").read_text()
    dados = re.search(r"internalField\s+nonuniform\s+List<vector>\s+\d+\s*\((.*?)\)\s*;", campo, re.S)
    u = np.fromstring(dados[1].replace("(", " ").replace(")", " "), sep=" ").reshape(2*n,3)
    amplitude = float(modo @ u[:,0] / (modo @ modo))
    if np.max(abs(u[:,0]-amplitude*modo)) > 1e-7 or np.max(abs(u[:,1:])) > 1e-7:
        raise ValueError("Perfil incompatível com o modo analítico.")
    return amplitude


def barra(n, carga=10., modulo=2580.):
    """Alongamento de barra engastada sob força axial por comprimento q(x)=carga*x/L."""
    import opensees.openseespy as ops
    ops.wipe()
    try:
        L, A = 100., 10.
        h = L/n
        ops.model("basic", "-ndm", 2, "-ndf", 2)
        ops.uniaxialMaterial("Elastic", 1, modulo)
        for i in range(n+1):
            ops.node(i+1, i*h, 0.)
            ops.fix(i+1, int(i == 0), 1)
            if i:
                ops.element("Truss", i, i, i+1, A, 1)
        ops.timeSeries("Linear", 1)
        ops.pattern("Plain", 1, 1)
        # Integração trapezoidal da força nodal, com meio peso na extremidade.
        for i in range(1, n+1):
            ops.load(i+1, carga*i/n*h*(.5 if i == n else 1.), 0.)
        ops.constraints("Plain")
        ops.numberer("RCM")
        ops.system("UmfPack")
        ops.algorithm("Linear")
        ops.integrator("LoadControl", 1.)
        ops.analysis("Static")
        if ops.analyze(1):
            raise ValueError("Falha estática")
        ops.reactions()
        if not math.isclose(-ops.nodeReaction(1,1), carga*L/2, rel_tol=1e-8):
            raise ValueError("Desequilíbrio")
        return ops.nodeDisp(n+1,1)
    finally:
        ops.wipe()


def ordem(valores, exato):
    a,b,c = valores
    erros = [abs(x-exato) for x in valores]
    if not (erros[0] > erros[1] > erros[2] and (a-b)*(b-c) > 0):
        raise ValueError("Sem convergência monotônica")
    p = math.log2((a-b)/(b-c))
    return dict(valores=valores, referencia=exato, erros=erros, ordem=p,
                gci_fino_pct=125*abs((c-b)/c)/(2**p-1), erro_fino_pct=100*erros[-1]/abs(exato))


def verificar(pasta):
    if not pasta.resolve().is_relative_to(Path.cwd()/"resultados"):
        raise ValueError("Use destino novo em resultados/.")
    pasta.mkdir(parents=True)
    exato = math.exp(-.1*math.pi**2)
    malha = [difusao(pasta/f"malha-{n}",n,256) for n in (8,16,32)]
    tempo = [difusao(pasta/f"passos-{m}",64,m) for m in (8,16,32)]
    r = dict(malha=ordem(malha,exato), tempo=ordem(tempo,exato),
             barra=ordem([barra(n) for n in (4,8,16)],10*100**2/(3*2580*10)))
    (pasta/"verificacao.json").write_text(json.dumps(r, indent=2, allow_nan=False))
    return r


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino",type=Path)
    for nome, v in verificar(p.parse_args().destino.resolve()).items():
        print(f"{nome} — ordem {v['ordem']:.3f}, erro fino {v['erro_fino_pct']:.4f}%, GCI {v['gci_fino_pct']:.4f}%")

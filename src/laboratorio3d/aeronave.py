"""Domínio simétrico 3D, em SI. X para a cauda, Y para a semi-asa, Z para cima."""

from pathlib import Path
import numpy as np
import math
import json
import re
import shutil
from .fluidos import rodar


def header(kind, obj):
    return (
        "FoamFile\n{\n version 2.0; format ascii; class "
        + kind
        + "; object "
        + obj
        + ";\n}\n"
    )


def write(path, points, solid):
    d = Path(path) / "constant/polyMesh"
    d.mkdir(parents=True, exist_ok=True)
    ids = np.full(solid.shape, -1, dtype=int)
    ids[~solid] = np.arange((~solid).sum())
    idx = np.arange(np.prod(points.shape[:3])).reshape(points.shape[:3])
    stride = np.array(idx.strides) // idx.itemsize
    boundary = {
        key: []
        for key in ["inlet", "outlet", "sky", "bottom", "side", "middle", "plane"]
    }
    internals = []
    for a in range(3):
        u, v = stride[(a + 1) % 3], stride[(a + 2) % 3]
        c = idx[:-1, :-1, :-1]
        for sign in [1, -1]:
            face = c + (stride[a] if sign == 1 else 0)
            other = np.roll(ids, -sign, axis=a)
            lim = np.zeros_like(solid)
            sl = [slice(None)] * 3
            sl[a] = -1 if sign == 1 else 0
            lim[tuple(sl)] = True

            def pack(ok):
                vert = face[ok, None] + np.array(
                    [0, u, u + v, v] if sign == 1 else [0, v, u + v, u]
                )
                return np.column_stack([ids[ok], other[ok], vert])

            if sign == 1:
                internals.append(pack((ids >= 0) & (other >= 0) & ~lim))
            boundary["plane"].append(pack((ids >= 0) & (other < 0) & ~lim))
            boundary[
                ["inlet", "outlet", "middle", "side", "bottom", "sky"][
                    2 * a + int(sign == 1)
                ]
            ].append(pack((ids >= 0) & lim))
    internal = np.vstack(internals)
    internal = internal[np.lexsort((internal[:, 1], internal[:, 0]))]
    faces = [internal]
    start = len(internal)
    out = ""
    for name, parts in boundary.items():
        faces.append(np.vstack(parts))
        kind = {"middle": "symmetryPlane", "plane": "wall"}.get(name, "patch")
        out += (
            f"{name}\n{{ type {kind}; nFaces {len(faces[-1])}; startFace {start}; }}\n"
        )
        start += len(faces[-1])
    (d / "boundary").write_text(
        header("polyBoundaryMesh", "boundary")
        + str(len(boundary))
        + "\n(\n"
        + out
        + ")\n"
    )
    F = np.vstack(faces)
    vertex, rev = np.unique(F[:, 2:].flatten(), return_inverse=True)

    def emit(fname, kind, data, fmt):
        with open(d / fname, "w") as f:
            f.write(header(kind, fname) + str(len(data)) + "\n(\n")
            np.savetxt(f, data, fmt=fmt)
            f.write(")\n")

    emit("points", "vectorField", points.reshape(-1, 3)[vertex], "(%.11g %.11g %.11g)")
    emit("faces", "faceList", rev.reshape(-1, 4), "4(%d %d %d %d)")
    emit("owner", "labelList", F[:, 0], "%d")
    emit("neighbour", "labelList", internal[:, 1], "%d")


def generate(root, cg, speed, angle, count, scheme, rho, nu):
    p = Path(root)

    def make(file, content, kind="dictionary"):
        target = p / file
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(
            "FoamFile\n{ version 2.0; format ascii; class "
            + kind
            + "; object "
            + target.name
            + "; }\n"
            + content
            + "\n"
        )

    make(
        "system/controlDict",
        f"""
application simpleFoam;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {count};
deltaT 1;
writeControl timeStep;
writeInterval {count};
purgeWrite 1;
writeFormat binary;
writePrecision 10;
runTimeModifiable false;
functions
{{
 loads
 {{
  type forces;
  libs ("libforces.so");
  writeControl timeStep;
  writeInterval 1;
  log false;
  patches (plane);
  rho rhoInf;
  rhoInf {rho};
  CofR ({cg[0]} 0 {cg[1]});
 }}
}}
""",
    )
    make(
        "system/fvSchemes",
        """
ddtSchemes { default steadyState; }
gradSchemes { default cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss """
        + scheme
        + """; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited 0.5; }
wallDist { method meshWave; }
""",
    )
    make(
        "system/fvSolution",
        """
solvers
{
 p {solver GAMG; tolerance 1e-8; relTol 0.08; smoother GaussSeidel; nCellsInCoarsestLevel 20; cacheAgglomeration true; agglomerator faceAreaPair; mergeLevels 1;}
 U {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1;}
}
SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; }
relaxationFactors { fields { p 0.3; } equations { U 0.75; } }
""",
    )
    make(
        "constant/transportProperties",
        f"transportModel Newtonian;\nnu [0 2 -1 0 0 0 0] {nu};",
    )
    make("constant/turbulenceProperties", "simulationType laminar;")
    a = math.radians(angle)
    velocity = f"({speed * math.cos(a):.11g} 0 {speed * math.sin(a):.11g})"
    for fld, kind, dim, initial in [
        ("p", "volScalarField", "0 2 -2 0 0 0 0", "0"),
        ("U", "volVectorField", "0 1 -1 0 0 0 0", velocity),
    ]:
        fields = f"dimensions [{dim}];\ninternalField uniform {initial};\nboundaryField\n{{\n"
        for patch in ["plane", "inlet", "outlet", "bottom", "sky", "side", "middle"]:
            if patch == "middle":
                value = "type symmetryPlane;"
            elif patch == "plane":
                value = "type noSlip;" if fld == "U" else "type zeroGradient;"
            elif patch == "side":
                value = "type slip;"
            elif patch == ("inlet" if abs(angle) <= 90 else "outlet") or patch == (
                "bottom" if angle >= 0 else "sky"
            ):
                value = (
                    f"type fixedValue; value uniform {velocity};"
                    if fld == "U"
                    else "type zeroGradient;"
                )
            else:
                value = (
                    f"type inletOutlet; inletValue uniform {velocity}; value uniform {velocity};"
                    if fld == "U"
                    else "type fixedValue; value uniform 0;"
                )
            fields += patch + " { " + value + " }\n"
        make("0/" + fld, fields + "}", kind)


def calcular(
    pasta,
    pontos,
    solido,
    *,
    velocidade,
    alfa,
    referencia,
    area,
    corda,
    iteracoes=160,
    esquema="upwind",
    rho=1.225,
    nu=1.48e-5,
    janela=25,
    timeout=1800,
):
    """Simulação de meia geometria. Referência (x,z), área da asa inteira."""
    pasta = Path(pasta).resolve()
    if not pasta.is_relative_to(Path.cwd() / "resultados") or pasta.exists():
        raise ValueError("Use destino novo em resultados")
    if (
        pontos.shape != tuple(n + 1 for n in solido.shape) + (3,)
        or solido.ndim != 3
        or solido.dtype != bool
        or not solido.any()
        or not np.isfinite(pontos).all()
        or solido[[0, -1]].any()
        or solido[:, -1].any()
        or solido[:, :, [0, -1]].any()
        or not np.allclose(pontos[:, 0, :, 1], 0)
        or pontos[..., 1].min() < 0
    ):
        raise ValueError("Confira meia malha, fronteiras e plano de simetria Y=0")
    if (
        len(referencia) != 2
        or not np.isfinite([velocidade, alfa, area, corda, rho, nu, *referencia]).all()
        or min(velocidade, area, corda, rho, nu) <= 0
        or abs(alfa) >= 90
        or esquema not in ("upwind", "limitedLinearV 1")
        or type(iteracoes) != int
        or type(janela) != int
        or not 2 <= janela <= iteracoes // 2
    ):
        raise ValueError("Condições inválidas")
    write(pasta, pontos, solido)
    generate(pasta, referencia, velocidade, alfa, iteracoes, esquema, rho, nu)
    parametros = dict(
        velocidade=velocidade,
        alfa=alfa,
        referencia=list(map(float, referencia)),
        area=area,
        corda=corda,
        rho=rho,
        nu=nu,
        iteracoes=iteracoes,
        janela=janela,
        esquema=esquema,
        celulas=int((~solido).sum()),
    )
    (pasta / "controle.json").write_text(json.dumps(parametros, allow_nan=False))
    rodar(pasta, [["checkMesh"], ["simpleFoam"]], timeout)
    saida = ler(pasta)
    (pasta / "coeficientes.json").write_text(
        json.dumps(saida, indent=2, allow_nan=False)
    )
    return saida


def ler(pasta):
    """Coeficientes da aeronave inteira, momento em torno de Y no ponto de referência."""
    pasta = Path(pasta)
    p = json.loads((pasta / "controle.json").read_text())
    log = (
        pasta / ("01-pimpleFoam.log" if "dt" in p else "01-simpleFoam.log")
    ).read_text()
    if "Mesh OK." not in (
        pasta / "00-checkMesh.log"
    ).read_text() or not log.strip().endswith("End"):
        raise ValueError("Caso incompleto")

    def dados(nome):
        arquivo = pasta / "postProcessing/loads/0" / (nome + ".dat")
        x = np.loadtxt(
            arquivo.read_text().replace("(", "").replace(")", "").splitlines(), ndmin=2
        )
        if (
            x.shape != (p["iteracoes"], 10)
            or not np.isfinite(x).all()
            or not np.allclose(
                x[:, 0],
                np.arange(1, len(x) + 1) * p.get("dt", 1),
                rtol=1e-9,
                atol=1e-13,
            )
        ):
            raise ValueError("Histórico de cargas inválido")
        return x

    F, M = dados("force"), dados("moment")
    a = math.radians(p["alfa"])
    ca, sa = math.cos(a), math.sin(a)
    div = 0.5 * p["rho"] * p["velocidade"] ** 2 * p["area"]
    j = p["janela"]
    r = dict(**p, imagem=log.split()[0], V=p["velocidade"], alpha=p["alfa"])
    for k, u in dict(
        CL=(F[:, 3] * ca - F[:, 1] * sa),
        CD=(F[:, 1] * ca + F[:, 3] * sa),
        Cm=M[:, 2] / p["corda"],
        CDfriction=F[:, 7] * ca + F[:, 9] * sa,
    ).items():
        x = 2 * u / div
        r[k] = x[-j:].mean()
        r["drift_" + k] = r[k] - x[-2 * j : -j].mean()
        r["std_" + k] = x[-j:].std()
    for k in ("Ux", "Uy", "Uz", "p"):
        r["res_" + k] = float(
            re.findall(f"Solving for {k}, Initial residual = ([^,]+)", log)[-1]
        )
    if "dt" in p:
        r["Co_max"] = max(
            map(float, re.findall(r"Courant Number mean: .*? max: (\S+)", log))
        )
    r["Re"] = p["velocidade"]*p["corda"]/p["nu"]
    r["CDpressao"] = r["CD"]-r["CDfriction"]
    r["continuity"] = float(re.findall("sum local = ([^,]+)", log)[-1])
    if (
        not np.isfinite([v for v in r.values() if isinstance(v, (int, float))]).all()
        or r["CD"] <= 0
    ):
        raise ValueError("Resultado não físico")
    return r


def transiente(origem, pasta, dt, passos, janela, timeout=1800):
    """Reinício a partir de um caso estacionário local do laboratório."""
    origem, pasta = Path(origem).resolve(), Path(pasta).resolve()
    if (
        any(not x.is_relative_to(Path.cwd() / "resultados") for x in [origem, pasta])
        or pasta.exists()
    ):
        raise ValueError("Confira os caminhos")
    p = ler(origem)
    if (
        "dt" in p
        or type(passos) != int
        or type(janela) != int
        or not 2 <= janela <= passos // 2
        or not 0 < dt < float("inf")
        or any(i.is_symlink() for i in origem.rglob("*"))
    ):
        raise ValueError("Confira a origem, o passo e a janela")
    generate(
        pasta,
        p["referencia"],
        p["V"],
        p["alpha"],
        passos,
        p["esquema"],
        p["rho"],
        p["nu"],
    )
    shutil.copytree(origem / "constant/polyMesh", pasta / "constant/polyMesh")
    for campo in ("U", "p", "phi"):
        shutil.copyfile(origem / str(p["iteracoes"]) / campo, pasta / "0" / campo)
    sistema = pasta / "system"
    controle = sistema / "controlDict"
    controle.write_text(
        controle.read_text()
        .replace("simpleFoam", "pimpleFoam")
        .replace(f"endTime {passos};", f"endTime {passos * dt:.12g};")
        .replace("deltaT 1;", f"deltaT {dt:.12g};\ntimePrecision 11;")
    )
    esquema = sistema / "fvSchemes"
    esquema.write_text(esquema.read_text().replace("steadyState", "backward"))
    sol = sistema / "fvSolution"
    sol.write_text(
        header("dictionary", "fvSolution")
        + """
solvers
{
 p {solver GAMG; tolerance 1e-8; relTol 0.05; smoother GaussSeidel; nCellsInCoarsestLevel 20; cacheAgglomeration true; agglomerator faceAreaPair; mergeLevels 1;}
 pFinal { $p; relTol 0.005; }
 U {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.05;}
 UFinal { $U; relTol 0; }
}
PIMPLE { nOuterCorrectors 1; nCorrectors 2; nNonOrthogonalCorrectors 0; momentumPredictor yes; }
"""
    )

    params = json.loads((origem / "controle.json").read_text())
    params.update(dt=dt, iteracoes=passos, janela=janela, origem=origem.name)
    (pasta / "controle.json").write_text(json.dumps(params, allow_nan=False))
    rodar(pasta, [["checkMesh"], ["pimpleFoam"]], timeout)
    resultado = ler(pasta)
    (pasta / "coeficientes.json").write_text(
        json.dumps(resultado, indent=2, allow_nan=False)
    )
    return resultado


def grade(malha, passo_mm, afastamento_mm):
    """Triagem cartesiana de STL fechado. Rasteriza cruzamentos em Z com sinal."""
    if (
        not malha.is_volume
        or not np.isfinite([passo_mm, afastamento_mm]).all()
        or min(passo_mm, afastamento_mm) <= 0
    ):
        raise ValueError("Use volume fechado em mm e distâncias positivas")
    lo, hi = malha.bounds
    if not lo[1] < 0 < hi[1] or abs(lo[1] + hi[1]) > 1e-5:
        raise ValueError("Centralize a aeronave em Y=0")
    h = passo_mm
    n = np.ceil((hi - lo) / h).astype(int)
    n[1] = 2 * int(np.ceil(hi[1] / h))

    def exterior(dist):
        esp = [h]
        while sum(esp) < dist and len(esp) < 100:
            esp.append(esp[-1] * 1.25)
        if sum(esp) < dist:
            raise ValueError("Confira unidades")
        return np.cumsum(esp)

    margem = exterior(afastamento_mm)
    if math.prod([int(i) + 2 * len(margem) for i in n]) > 4_000_000:
        raise ValueError(
            "Reduza o tamanho da grade de triagem ou importe uma grade adaptada"
        )
    x, y, z = [
        (a + b) / 2 + h * (np.arange(k + 1) - k / 2) for a, b, k in zip(lo, hi, n)
    ]
    y -= y[len(y) // 2]
    xc, yc, zc = [(a[:-1] + a[1:]) / 2 for a in (x, y, z)]
    sinais = np.zeros((*n[:2], n[2] + 1), dtype=np.int32)
    for a, b, c in malha.triangles:
        u, v = b - a, c - a
        det = u[0] * v[1] - u[1] * v[0]
        if det == 0:
            continue
        t = np.array([a, b, c])
        # Mesmo deslocamento subcelular em ambas as metades para evitar raios em arestas.
        X = xc + 1.37e-8 * h
        Y = yc + np.sign(yc) * 2.71e-8 * h
        i = np.flatnonzero((X >= min(t[:, 0])) & (X <= max(t[:, 0])))
        j = np.flatnonzero((Y >= min(t[:, 1])) & (Y <= max(t[:, 1])))
        if not i.size or not j.size:
            continue
        dx, dy = X[i, None] - a[0], Y[j] - a[1]
        r = (dx * v[1] - dy * v[0]) / det
        s = (dy * u[0] - dx * u[1]) / det
        m, l = np.where((r >= 0) & (s >= 0) & (r + s <= 1))
        k = np.searchsorted(zc, a[2] + r[m, l] * u[2] + s[m, l] * v[2])
        sinais[i[m], j[l], k] += 1 if det < 0 else -1
    cheio = sinais.cumsum(axis=2)
    if (
        cheio[:, :, -1].any()
        or cheio.min() < 0
        or cheio.max() != 1
        or not np.array_equal(cheio, cheio[:, ::-1])
    ):
        raise ValueError("Confira interseções, passo e simetria do sólido")
    meio = len(y) // 2
    mascara = cheio[:, meio:, :-1].astype(bool)

    def eixo(a):
        return np.r_[a[0] - margem[::-1], a, a[-1] + margem]

    e = len(margem)
    coords = np.meshgrid(
        eixo(x), np.r_[y[meio:], y[-1] + margem], eixo(z), indexing="ij"
    )
    return np.stack(coords, axis=-1) * 0.001, np.pad(mascara, ((e, e), (0, e), (e, e)))

"""Controles de instalação. Os arquivos dos testes são temporários."""
from pathlib import Path
import subprocess
import sys
import os
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def test_isolamento():
    assert Path(sys.prefix) == ROOT / ".venv"
    assert sys.prefix != sys.base_prefix
    assert "include-system-site-packages = false" in (ROOT / ".venv/pyvenv.cfg").read_text()


def test_tcl_para_opensees():
    import tkinter
    assert tkinter.Tcl().eval("info patchlevel").startswith("8."), "OpenSees 0.2.0 exige Tcl 8"


def test_calculo_e_grafico(tmp_path, monkeypatch):
    monkeypatch.setenv("MPLCONFIGDIR", str(tmp_path / "mpl"))
    from scipy.integrate import solve_ivp
    from matplotlib.figure import Figure
    sol = solve_ivp(lambda t, y: -y, (0, 1), [1.0], rtol=1e-9, atol=1e-12)
    assert sol.success and abs(sol.y[0, -1] - np.exp(-1)) < 1e-8
    fig = Figure()
    fig.subplots().plot(sol.t, sol.y[0])
    fig.savefig(tmp_path / "controle.png")
    assert (tmp_path / "controle.png").stat().st_size > 1000


def test_geometria(tmp_path):
    import meshio
    import trimesh
    box = trimesh.creation.box(extents=[1, 2, 3])
    assert box.is_watertight and np.isclose(box.volume, 6)
    path = tmp_path / "controle.stl"
    box.export(path)
    mesh = meshio.read(path)
    assert mesh.cells_dict["triangle"].shape == (12, 3)
    assert np.allclose(np.ptp(mesh.points, axis=0), [1, 2, 3])


def test_openfoam(tmp_path):
    # Cavidade quadrada com uma parede móvel. Só o diretório temporário entra no contêiner.
    def write(rel, data, kind="dictionary"):
        f = tmp_path / rel
        f.parent.mkdir(exist_ok=True)
        f.write_text("FoamFile\n{ version 2.0; format ascii; class " + kind +
                     "; object " + f.name + "; }\n" + data + "\n")

    write("system/blockMeshDict", """
    scale 1;
    vertices ((0 0 0) (1 0 0) (1 1 0) (0 1 0)
              (0 0 0.1) (1 0 0.1) (1 1 0.1) (0 1 0.1));
    blocks (hex (0 1 2 3 4 5 6 7) (12 12 1) simpleGrading (1 1 1));
    edges ();
    boundary (
        top { type wall; faces ((3 7 6 2)); }
        walls { type wall; faces ((0 4 7 3) (1 2 6 5) (0 1 5 4)); }
        sides { type empty; faces ((0 3 2 1) (4 5 6 7)); }
    );
    mergePatchPairs ();
    """)
    write("system/controlDict", """
    application icoFoam;
    startFrom startTime; startTime 0; stopAt endTime; endTime 0.05;
    deltaT 0.005; writeControl timeStep; writeInterval 10; writeFormat ascii;
    """)
    write("system/fvSchemes", """
    ddtSchemes { default Euler; }
    gradSchemes { default Gauss linear; }
    divSchemes { default none; div(phi,U) Gauss linear; }
    laplacianSchemes { default Gauss linear corrected; }
    interpolationSchemes { default linear; }
    snGradSchemes { default corrected; }
    """)
    write("system/fvSolution", """
    solvers {
      p { solver PCG; preconditioner DIC; tolerance 1e-9; relTol 0; }
      pFinal { $p; relTol 0; }
      U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0; }
    }
    PISO { nCorrectors 2; nNonOrthogonalCorrectors 0; pRefCell 0; pRefValue 0; }
    """)
    write("constant/transportProperties", "nu [0 2 -1 0 0 0 0] 0.01;")
    write("0/U", """
    dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
    boundaryField {
      top { type fixedValue; value uniform (1 0 0); }
      walls { type noSlip; }
      sides { type empty; }
    }""", "volVectorField")
    write("0/p", """
    dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
    boundaryField {
      top { type zeroGradient; }
      walls { type zeroGradient; }
      sides { type empty; }
    }""", "volScalarField")
    result = subprocess.run([
        "docker", "run", "--rm", "--pull=never", "--network", "none",
        "--user", f"{os.getuid()}:{os.getgid()}", "-v", f"{tmp_path}:/case",
        "laboratorio3d-openfoam:bookworm", "sh", "-ec",
        "blockMesh && checkMesh && icoFoam"
    ], capture_output=True, text=True, timeout=90)
    assert result.returncode == 0, result.stdout[-1200:] + result.stderr[-1200:]
    assert "Mesh OK." in result.stdout
    field = (tmp_path / "0.05/U").read_text()
    values = re.search(r"internalField\s+nonuniform\s+List<vector>\s+144\s*\((.*?)\)\s*;", field, re.S)
    assert values is not None
    vectors = np.fromstring(values[1].replace("(", " ").replace(")", " "), sep=" ").reshape(144, 3)
    assert np.isfinite(vectors).all() and np.max(vectors[:, 0]) > 0

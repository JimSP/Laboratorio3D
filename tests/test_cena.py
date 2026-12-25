"""O instalador do plugin exige uma cena real gravada e reaberta."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
import trimesh

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(os.getenv("LAB_VERIFICAR_BLENDER")!="1",reason="Instalação do plugin")
def test_blender(tmp_path):
    (tmp_path/"modelos").mkdir()
    m = tmp_path/"modelos/controle.stl"
    trimesh.creation.box([19,13,5]).export(m)
    pasta = tmp_path/"resultados/cena"
    cmd = [sys.executable,"-I",ROOT/".agents/skills/renderizacao-3d/scripts/cena.py",m,pasta]
    subprocess.run(cmd,cwd=tmp_path,check=True,timeout=360)
    assert (pasta/"peca.blend").stat().st_size>0 and (pasta/"vista.png").is_file()
    assert json.loads((pasta/"conferencia.json").read_text())["mm"] == pytest.approx([19,13,5])
    assert subprocess.run(cmd,cwd=tmp_path,capture_output=True).returncode!=0

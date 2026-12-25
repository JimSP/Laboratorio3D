"""Controles independentes da seção ideal e dos resultados publicados."""
from pathlib import Path
import json
import runpy

import pytest

BASE = Path(__file__).resolve().parents[1]/".agents/skills/geometria-3d"
rotina = runpy.run_path(str(BASE/"scripts/caracterizar.py"))


def test_caracterizacao_digital():
    p = rotina["secao"]("G01")
    f = rotina["fibra"](p)
    assert f["Y"]["nominal_MPa"] == pytest.approx(100*15/45000)
    assert f["Z"]["nominal_MPa"] == pytest.approx(100*10/20000)
    assert rotina["variante"]("G04").equals(rotina["secao"]("G05"))
    assert rotina["variante"]("G06").area == pytest.approx(rotina["secao"]("G06").area)
    for k in rotina["FORMAS"]:
        p = rotina["variante"](k)
        assert p.is_valid and rotina["modelo"](p,100).is_volume


def test_integridade_da_serie(tmp_path):
    r = json.loads((BASE/"assets/caracterizacao.json").read_text())
    assert set(r["formas"]) == set(rotina["FORMAS"])
    assert r["avaliacoes"] == 12*2*6*10*2
    assert r["fem"]["faces"]["X-"][0]["forca_N"] == [0,1,0]
    for k,par in r["formas"].items():
        assert par["alteracao"] == rotina["ALTERACAO"][k]
        for l in "AB":
            v = par[l]
            p = rotina["secao"](k) if l=="A" else rotina["variante"](k)
            assert v["secao"]["area_mm2"] == pytest.approx(p.area)
            assert v["impressao"]["s"]>0 and v["impressao"]["g"]>0
            for e in rotina["EIXOS"]:
                assert rotina["resposta"](par,l,e)["max_mm"]>0
            assert abs(v["malhas"][par["comparacao"]]["erro_volume"])<=.10
        if "rotacao_B" in par:
            assert par["B"]["impressao"]["aviso"] and not par["rotacao_B"]["aviso"]
    assert r["formas"]["G04"]["B"]==r["formas"]["G05"]["A"]
    assert r["formas"]["G08"]["A"]["impressao"]["g"]<r["formas"]["G08"]["B"]["impressao"]["g"]
    for nome in ("modelo.stl","machine.json","process.json","filament.json","estimativa.json",
                 "saida/plate_1.gcode","saida/result.json"):
        p = tmp_path/nome
        p.parent.mkdir(exist_ok=True)
        p.write_text(nome)
    (tmp_path/"manifesto.json").write_text(json.dumps({"modelo.stl":"alterado"}))
    with pytest.raises(ValueError,match="Arquivo alterado"):
        rotina["verificar_fatia"](tmp_path,tmp_path/"modelo.stl")

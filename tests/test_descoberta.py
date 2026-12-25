"""A descoberta usa valores e a geometria do experimento, independentemente do produto."""
import ast
import json
from pathlib import Path
import subprocess
import sys

from laboratorio3d import campanha
from laboratorio3d.capacidades import BASE, OPERACOES
from laboratorio3d.descoberta import descobrir

ROOT = Path(__file__).resolve().parents[1]


def test_operacoes():
    pastas = [ROOT/".agents/skills", ROOT/"plugins/laboratorio3d/skills"]
    presentes = {s.parent.name for p in pastas for s in p.glob("*/SKILL.md")}
    assert presentes == set(BASE) | {d[1] for d in OPERACOES.values()}
    for _, skill, destinos, _ in OPERACOES.values():
        for destino in destinos.split():
            if destino.startswith("@"):
                nome, _, funcao = destino[1:].partition(".")
                codigo = (ROOT/"src/laboratorio3d"/(nome+".py")).read_text()
                if funcao:
                    assert funcao in {n.name for n in ast.parse(codigo).body if isinstance(n, ast.FunctionDef)}
            else:
                assert (pastas[0]/skill/destino).is_file()


def test_quartetos():
    # O mesmo efeito em dois contextos, efeito variável e inversão em respostas diferentes.
    cenarios = {"a":{"i":0}, "b":{"i":1}}
    variantes = {"p":{"j":2}, "q":{"j":3}}
    dados = {c:{v:dict(linha=i+j, curva=(i+1)*j, troca=(2*i-1)*j)
                for v,j in zip(variantes,(2,3))} for i,c in enumerate(cenarios)}
    def conferir():
        return descobrir(cenarios, variantes, dados)
    grupos = {g["medida"]:g for g in conferir()["grupos"]}
    assert grupos["linha"]["variacoes"] == 0
    assert grupos["curva"]["variacoes"] == 1 and grupos["curva"]["inversoes"] == 0
    e = grupos["troca"]["exemplos"]["inversao"]
    assert e["contraste"] == 2 and e["efeitos"][1] == [-1,1]
    assert e["sinais_invertidos"] == ["variante.j"]
    # Um controle adicional mudou junto com o primeiro fator.
    cenarios["b"]["outro"] = 1
    cenarios["a"]["outro"] = 0
    assert conferir()["sem_quarteto"]
    cenarios["b"]["outro"] = 0
    cenarios["duplicado"] = {"i":1.0,"outro":0}
    dados["duplicado"] = dados["b"]
    assert conferir()["repetidos"] and conferir()["sem_quarteto"]
    del cenarios["duplicado"],dados["b"]["q"]
    assert conferir()["ausentes"] == [["b","q"]] and conferir()["sem_quarteto"]


def test_grade_observada():
    # Todos os pares surgem da grade de uma única variante. Unidade incompatível fica de fora.
    cenarios = {str(i):{"a":i//2,"b":i%2} for i in range(6)}
    valores = {k:{"x":{"medida":d["a"]*d["b"]}} for k,d in cenarios.items()}
    valores["1"]["x"]["outra"] = 17
    g, = descobrir(cenarios, {"x":{}}, valores)["grupos"]
    assert g["comparacoes"] == g["variacoes"] == 3 and g["inversoes"] == 0
    assert g["exemplos"]["variacao"]["contraste"] == 2


def test_descoberta_local(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    pasta = Path("resultados/controle")
    cenarios = {"a":0,"b":1}
    variantes = {"p":2,"q":3}
    chamadas = []
    def medir(c,v,p):
        chamadas.append((c,v))
        return {"x":v,"y":(1-2*c)*v}
    for i in range(2):
        r = campanha.decidir(pasta,cenarios,variantes,"p","v1",medir,"x",{})
        assert len(chamadas)==4
        assert sum(g["inversoes"] for g in r["descobertas"]["grupos"])==1
    programa = ROOT/".agents/skills/planejar-ensaios/scripts/explorar.py"
    def ler():
        return json.loads(subprocess.check_output([sys.executable, "-I", "-c",
            "import sys,runpy;sys.path.append(sys.argv.pop(1));runpy.run_path(sys.argv.pop(1),run_name='__main__')",
            str(ROOT/"src"),str(programa),"--campanha","controle"]))
    assert ler() == r["descobertas"]
    campanha.executar(pasta,cenarios,variantes,"p","v2",lambda c,v,p:c+v)
    assert not ler()["grupos"][0]["variacoes"]


def test_cruzamento_solidos():
    from laboratorio3d import bateria, fluxo
    niveis = {}
    for nivel in bateria.MALHAS:
        faces = {}
        for i,face in enumerate(bateria.FACES):
            faces[face] = {e:{"max_mm":float((i+1)*(j+1))} for j,e in enumerate(bateria.FAMILIAS[:-1])}
            faces[face]["conducao"] = {"condutancia_referencia_W_K":float(i)}
        niveis[nivel] = {"respostas":faces}
    mapas = fluxo.descobrir_solidos({"pecas":{"mod":{"niveis":niveis}}})
    assert set(mapas)==set(bateria.MALHAS)
    for mapa in mapas.values():
        g, = mapa["grupos"]
        assert g["medida"] == "max_mm"
        assert g["comparacoes"] == g["variacoes"] == 15*36
        assert g["inversoes"] == 0


def test_pareamento_de_resolucoes():
    c = {"A":0, "B":1}
    v = {"C":0, "D":1}
    def ensaio(a,b):
        return {"A":{"C":{"u":0},"D":{"u":a}}, "B":{"C":{"u":0},"D":{"u":b}}}
    def comparar(controle):
        grupo, = descobrir(c,v,ensaio(-1,2),controle=controle)["grupos"]
        return grupo["controle"]
    assert comparar(ensaio(-2,3))["coincidem"] == 1
    assert comparar(ensaio(2,-3))["mudam"] == 1  # mesma contagem, sentido contrário
    assert comparar(ensaio(2,3))["mudam"] == 1
    assert comparar({})["ausentes"] == 1

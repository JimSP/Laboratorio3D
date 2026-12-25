"""Controles locais do primeiro uso. Não executam sessões de modelo."""
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def test_resumo_legivel(capsys):
    exemplo = runpy.run_path(str(ROOT/"ferramentas/exemplo.py"))
    casos = [
        dict(processo=nome, tempo_estimado_s=s, consumo_estimado_g=g, aviso=aviso)
        for nome, s, g, aviso in zip(exemplo["PERFIS"], [3600, 4200, 4800],
                                   [22, 21.25, 23], ["", "Rever <apoio>", ""])
    ]
    conta = dict(equilibrio=dict(preco=899), meta=dict(preco=3105, custo=1105, lucro=2000))
    html = exemplo["resumo"](dict(casos=casos), conta, [80, 30, 10])
    texto = capsys.readouterr().out
    for v in ("80 × 30 × 10 mm", "1 h 10 min", "21,25 g", "Menor tempo com 0,16 mm",
              "Menor consumo com 0,20 mm", "R$ 8,99", "R$ 31,05", "R$ 11,05", "R$ 20,00",
              "valores fictícios"):
        assert v in texto and v in html
    assert "Rever &lt;apoio&gt;" in html
    assert ".json" not in html+texto
    assert 'href="girar.html"' in html and 'src="vista.png"' in html


def test_primeiro_acesso(tmp_path):
    entrada = tmp_path/"sem ambiente"
    entrada.mkdir()
    script = shutil.copy2(ROOT/"exemplo", entrada)
    assert os.access(script, os.X_OK)
    r = subprocess.run([script], text=True, capture_output=True, cwd=tmp_path)
    assert r.returncode != 0 and "Peça ao Codex" in r.stderr
    assert not (entrada/"projetos").exists()


def test_guia_e_links():
    for pagina in (ROOT/"README.md", *sorted((ROOT/"docs").glob("*.md"))):
        texto = pagina.read_text()
        for link in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"', texto):
            href = link[0] or link[1]
            if not href.startswith(("https://", "#")):
                alvo = (pagina.parent / href.split("#")[0]).resolve()
                assert alvo.is_relative_to(ROOT) and alvo.exists(), href
    inicio = (ROOT/"README.md").read_text()
    assert ".json" not in inicio and "./python-lab" not in inicio
    # Instalação e demonstração acessíveis sem expandir seções.
    visivel = re.sub(r"<details>.*?</details>", "", inicio, flags=re.S)
    primeira = visivel.split("\n## ")[1]
    assert primeira.startswith("Instalar o plugin no Codex")
    assert "bash setup.sh --plugin meu-projeto" in primeira
    assert "archive/refs/heads/main.zip" in visivel.split("\n## ")[0]
    assert "](#índice)" in visivel and "## Índice" in visivel
    assert "](docs/suporte-96.stl)" in visivel
    secoes = {re.sub(r"[^\w -]", "", titulo.lower()).replace(" ", "-")
              for titulo in re.findall(r"^##+ (.+)$", inicio, re.M)}
    for ancora in re.findall(r"\]\(#([^)]+)\)", inicio):
        assert ancora in secoes, ancora

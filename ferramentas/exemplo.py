"""Demonstração local com os mesmos programas usados nas skills do laboratório."""
from html import escape
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import webbrowser

RAIZ = Path(__file__).resolve().parents[1]
PERFIS = {f"0.{n}mm Standard @BBL A2L": f"0,{n} mm" for n in (16, 20, 24)}


def reais(centavos):
    return f"R$ {centavos // 100},{centavos % 100:02d}"


def tempo(segundos):
    horas, minutos = divmod(round(segundos / 60), 60)
    return f"{horas} h {minutos:02d} min"


def gramas(valor):
    return f"{valor:.2f} g".replace(".", ",")


def resumo(comparacao, conta, medidas):
    casos = comparacao["casos"]
    rapido = min(casos, key=lambda c: c["tempo_estimado_s"])
    leve = min(casos, key=lambda c: c["consumo_estimado_g"])
    dimensoes = " × ".join(f"{d:g}" for d in medidas).replace(".", ",")
    linhas = [("Camada", "Tempo estimado", "Filamento")]
    avisos = []
    for c in casos:
        nome = PERFIS[c["processo"]]
        linhas.append((nome, tempo(c["tempo_estimado_s"]), gramas(c["consumo_estimado_g"])))
        if c["aviso"]:
            avisos.append(f'Aviso do fatiador para {nome} — {c["aviso"]}')
    meta = conta["meta"]
    notas = [
        f'Menor tempo com {PERFIS[rapido["processo"]]}. Menor consumo com {PERFIS[leve["processo"]]}.',
        'A espessura de cada camada também afeta o acabamento. Confira os apoios antes de imprimir.',
        *avisos,
        f'Para o perfil mais rápido, a venda cobre os custos a partir de {reais(conta["equilibrio"]["preco"])}.',
        f'Vendendo por {reais(meta["preco"])}, o custo é {reais(meta["custo"])} e sobram {reais(meta["lucro"])}.',
        'Exemplo com valores fictícios de material, trabalho, frete, taxas e outras despesas.',
    ]
    titulo = f"Suporte de {dimensoes} mm"
    print("\n"+titulo)
    for a, b, c in linhas:
        print(f"{a:<12}{b:<20}{c}")
    print("\n"+"\n".join(notas))
    tabela = ""
    for i, linha in enumerate(linhas):
        tag = "th" if i == 0 else "td"
        tabela += "<tr>"+"".join(f"<{tag}>{escape(x)}</{tag}>" for x in linha)+"</tr>"
    return f"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Laboratório 3D · {titulo}</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#f2f6f7;color:#142e3d;font:16px/1.48 system-ui}}
main{{max-width:1060px;margin:auto;padding:4vw 20px}}h1,h2{{line-height:1.2;letter-spacing:-.03em}}
header,b{{color:#046961}}header{{font-weight:700;letter-spacing:.1em;font-size:.85rem}}
article{{display:grid;grid-template-columns:2fr 3fr;gap:4%;align-items:start}}
section{{background:white;border-radius:18px;padding:5%}}h2{{margin:0 0 16px}}
img{{display:block;width:100%;border-radius:14px}}a{{display:inline-block;background:#066761;color:white;
padding:10px 16px;text-decoration:none;border-radius:9px;margin:12px 4px 0 0}}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
th,td{{text-align:right;padding:10px 2px;border-bottom:1px solid #dae4e8}}
th:first-child,td:first-child{{text-align:left}}small{{color:#435962}}
@media(max-width:760px){{article{{display:block}}section{{margin-top:20px}}table{{font-size:.89rem}}}}
</style><main><header>LABORATÓRIO 3D &nbsp; / &nbsp; DEMONSTRAÇÃO</header>
<h1>{titulo}</h1><article><div><img src="vista.png" alt="Suporte com base e quatro furos">
<a href="girar.html">Girar a peça</a><a href="../modelos/suporte.stl" download>Baixar modelo 3D</a>
<p><small>Estimativas do Bambu Studio para a A2L, bico de 0,4 mm e PLA Basic.
Nenhum arquivo foi enviado à impressora.</small></p></div><section>
<h2>Tempo e material</h2><table>{tabela}</table><p><b>{notas[0]}</b></p>
{''.join('<p>'+escape(x)+'</p>' for x in notas[1:-3])}
<h2>Quanto cobrar?</h2><p>{notas[-3]}</p><p>{notas[-2]}</p><small>{notas[-1]}</small>
</section></article></main></html>"""


def main():
    nome = "exemplo-" + secrets.token_hex(4)
    projeto = RAIZ/"projetos"/nome
    if projeto.exists() or projeto.is_symlink():
        raise SystemExit("A pasta de exemplo já existe. Repita a demonstração.")
    subprocess.run([sys.executable, "-I", RAIZ/"ferramentas/projeto.py", nome, "--local"],
                   check=True, stdout=subprocess.DEVNULL)
    saida = projeto/"resultados"
    log = saida/"execucao.log"

    def rodar(skill, acao, *args):
        with log.open("a") as arquivo:
            r = subprocess.run(["./python-lab", f".agents/skills/{skill}/scripts/{acao}.py", *args],
                               cwd=projeto, text=True, stderr=arquivo, stdout=subprocess.PIPE)
            arquivo.write(r.stdout)
        if r.returncode:
            raise SystemExit(f"A etapa “{etapa}” não terminou. Peça ao Codex para conferir {log}.")
        return r.stdout

    def passo(n, texto):
        print(f"[{n}/4] {texto}…", flush=True)
        return texto

    etapa = passo(1, "Preparando o suporte e conferindo as medidas")
    skills = RAIZ/".agents/skills"
    shutil.copyfile(skills/"geometria-3d/assets/suporte.scad", projeto/"modelos/suporte.scad")
    shutil.copyfile(skills/"precificacao-3d/assets/exemplo.json", projeto/"dados/custos.json")
    stl = "modelos/suporte.stl"
    rodar("geometria-3d", "modelar", "modelos/suporte.scad", stl)
    geometria = json.loads(rodar("geometria-3d", "inspecionar", stl))
    if not geometria["fechado"] or geometria["componentes"] != 1:
        raise SystemExit("A geometria do suporte precisa de revisão. Nenhuma estimativa foi gerada.")
    etapa = passo(2, "Gerando a imagem e a vista giratória")
    for arquivo in ("vista.png", "girar.html"):
        rodar("renderizacao-3d", "renderizar", stl, "resultados/"+arquivo)
    etapa = passo(3, "Comparando três espessuras de camada no Bambu Studio")
    opcoes = [arg for perfil in PERFIS for arg in ("--processo", perfil)]
    rodar("fatiamento-fdm", "comparar", stl, "resultados/lote", "--maquina", "Bambu Lab A2L 0.4 nozzle",
          "--filamento", "Bambu PLA Basic @BBL A2L 0.4 nozzle", "--mesa", "Textured PEI Plate",
          *opcoes, "--objetivo", "tempo")
    comp = json.loads((saida/"lote/comparacao.json").read_text())
    if comp["falhas"] or not comp["melhores"] or len(comp["casos"]) != len(PERFIS):
        raise SystemExit(f"Faltou um resultado de impressão. Peça ao Codex para conferir {log}.")
    escolhido = next(c for c in comp["casos"] if c["processo"] in comp["melhores"])
    etapa = passo(4, "Calculando o preço com custos fictícios")
    dados = rodar("precificacao-3d", "precificar", "dados/custos.json", "--estimativa",
                  escolhido["estimativa"], "--lucro", "20")
    (saida/"orcamento.json").write_text(dados)
    conta = json.loads(dados)["canais"]["exemplo"]
    pagina = saida/"resumo.html"
    pagina.write_text(resumo(comp, conta, geometria["dimensoes_mm"]), encoding="utf-8")
    print(f"\nAbra o resultado no navegador\n{pagina.as_uri()}")
    if sys.stdout.isatty():
        webbrowser.open(pagina.as_uri())


if __name__ == "__main__":
    main()

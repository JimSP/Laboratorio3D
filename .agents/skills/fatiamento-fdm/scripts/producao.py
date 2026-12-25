"""Fatia o lote real, identifica a mesa de cada item e prepara uma ficha de produção."""
import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
import sys

from fatiar import fatiar

sys.path.append(str(Path(__file__).resolve().parents[2]/"precificacao-3d/scripts"))
from precificar import ler, orcar


def reais(c):
    return f"R$ {c//100},{c%100:02d}"


def valor(v):
    return f"{v:.2f}".replace(".",",")


def relatorio(pasta, pecas, kits, fatia, custos=None, lucro=0, preco=None):
    placas = json.loads((pasta/"saida/result.json").read_text())["sliced_plates"]
    nomes = pecas*kits
    origem = {("modelo.stl" if len(nomes)==1 else f"modelo_{i:03}.stl"): nome
              for i,nome in enumerate(nomes,1)}
    itens = [o["name"] for placa in placas for o in placa["objects"]]
    if sorted(itens) != sorted(origem):
        raise ValueError("Composição incompleta ou duplicada no fatiamento.")
    h,m = divmod(round(fatia["tempo_estimado_s"]/60),60)
    def quantidade(n, nome):
        return f"{n} {nome}" + ("s" if n != 1 else "")
    resumo = (f'{quantidade(kits, "kit")} • {quantidade(len(nomes), "peça")} em {quantidade(len(placas), "mesa")} • '
              f'{h} h {m:02d} min • {valor(fatia["consumo_estimado_g"])} g no lote')
    linhas = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Ficha de produção</title>
    <style>body{font:16px/1.5 system-ui;color:#153341;max-width:840px;margin:4% auto;padding:16px}
    h2,strong{color:#006657}section{break-inside:avoid} table{width:100%;border-collapse:collapse}
    td,th{border-bottom:1px solid #b1c7ca;padding:7px;text-align:left}svg{max-width:330px}
    @media print{button{display:none}}</style><h1>Ficha de produção</h1>""",
    f"<strong>{resumo}</strong><h2>Composição de cada kit</h2>"]
    for nome,qtd in Counter(pecas).items():
        linhas.append(f"<div>{qtd} × {escape(nome)}</div>")
    linhas.append("<p>"+escape(" · ".join([*fatia["perfis"].values(),fatia["mesa"]]))+"</p>")
    if fatia.get("aviso"):
        linhas.append(f'<p>Avisos do fatiador — {escape(str(fatia["aviso"]))}</p>')
    if custos is not None:
        dados = dict(custos, lote=dict(custos["lote"], unidades=kits))
        orc = orcar(dados,fatia,lucro,preco)
        with (pasta/"orcamento.json").open("x") as f:
            json.dump(orc,f,indent=2,ensure_ascii=False)
        linhas.append("<h2>Orçamento por kit</h2><p>Produção por kit — "+
                      reais(orc["producao"]["producao"])+"</p>")
        for canal, c in orc["canais"].items():
            linhas.append("<section><h3>"+escape(canal)+"</h3>")
            for k,label in (("equilibrio","Equilíbrio"),("meta","Meta"),("venda","Venda informada")):
                if k not in c:
                    continue
                v = c[k]
                msg = (f'preço {reais(v["preco"])}, custo {reais(v["custo"])}, '
                       f'{"lucro" if v["lucro"]>=0 else "prejuízo"} {reais(abs(v["lucro"]))}'
                       if v else "fora das faixas informadas")
                linhas.append(f"<div>{label} — {msg}</div>")
            linhas.append("</section>")
    linhas.append("<h2>Disposição calculada pelo fatiador</h2><p>Os retângulos mostram o espaço externo de cada peça. As medidas e posições estão em milímetros.</p>")
    for placa in placas:
        objetos = placa["objects"]
        caixas = [o["bbox"] for o in objetos]
        x = min(b["x"] for b in caixas)
        y = min(b["y"] for b in caixas)
        X = max(b["x"]+b["width"] for b in caixas)
        Y = max(b["y"]+b["depth"] for b in caixas)
        linhas.append(f'<section><h3>Mesa {int(placa["id"])}</h3><svg viewBox="{x-2} -2 {X-x+4} {Y-y+4}">')
        tabela = ["<table><tr><th>Item</th><th>Arquivo</th><th>Posição X / Y</th><th>Largura × profundidade</th></tr>"]
        for i,o in enumerate(objetos,1):
            b = o["bbox"]
            a,d,w,hb = (float(b[k]) for k in ("x","y","width","depth"))
            linhas.append(f'<rect x="{a}" y="{Y-d-hb}" width="{w}" height="{hb}" fill="#e0f4f1" stroke="#137573" stroke-width=".3"/>'
                          f'<text x="{a+w/2}" y="{Y-d-hb/2}" font-size="{min(w,hb)/3}" text-anchor="middle" dominant-baseline="middle">{i}</text>')
            tabela.append(f'<tr><td>{i}</td><td>{escape(origem[o["name"]])}</td><td>{valor(a)} / {valor(d)}</td>'
                          f'<td>{valor(w)} × {valor(hb)}</td></tr>')
        linhas.extend(["</svg>",*tabela,"</table></section>"])
    linhas.append("<p>Estimativa do Bambu Studio. Confira a montagem e a orientação antes de fabricar.</p></html>")
    with (pasta/"producao.html").open("x",encoding="utf8") as f:
        f.write("\n".join(linhas))
    return resumo


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pecas",type=Path,nargs="+")
    p.add_argument("destino",type=Path)
    p.add_argument("--kits",type=int,default=1)
    for k in ("maquina","processo","filamento","mesa"):
        p.add_argument("--"+k,required=True)
    p.add_argument("--custos",type=Path)
    p.add_argument("--lucro")
    p.add_argument("--preco")
    a = p.parse_args()
    pasta = a.destino.resolve()
    modelos = [m.resolve() for m in a.pecas]
    if (not pasta.is_relative_to(Path.cwd()/"resultados") or a.kits < 1 or
            not all(m.is_relative_to(Path.cwd()) for m in modelos)):
        p.error("Use modelos do projeto, quantidade positiva e nova pasta em resultados/.")
    if not a.custos and (a.lucro or a.preco):
        p.error("Faltam custos para calcular o orçamento.")
    custos = ler(a.custos) if a.custos else None
    perfis = dict(machine=a.maquina,process=a.processo,filament=a.filamento)
    fatia = fatiar(modelos*a.kits,pasta,perfis,a.mesa)
    print(relatorio(pasta,[str(m.relative_to(Path.cwd())) for m in modelos],a.kits,
                    fatia,custos,a.lucro or 0,a.preco))
    print((pasta/"producao.html").as_uri())

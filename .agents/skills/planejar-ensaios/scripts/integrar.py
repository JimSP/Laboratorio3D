"""Demonstração neutra. Perfis de referência, custos fictícios, sem conexão com a impressora."""
import argparse
import json
from pathlib import Path
import sys
import trimesh as t

from laboratorio3d.geometria import compor
from laboratorio3d.estrutura import tracao
from laboratorio3d.kit import editor, exportar

skills = Path(__file__).resolve().parents[2]
for nome in ("fatiamento-fdm","projetos-3mf","precificacao-3d"):
    sys.path.insert(0,str(skills/nome/"scripts"))
from fatiar import fatiar
from deposito import ler
from producao import relatorio
from cores import gerar
from precificar import ler as custos


def demonstrar(p, multicolorido=False):
    p=p.resolve()
    if not p.is_relative_to(Path.cwd()/"resultados"):
        raise ValueError("Use destino novo em resultados/")
    p.mkdir(parents=True)
    perfis = dict(machine="Bambu Lab A2L 0.4 nozzle",process="0.20mm Standard @BBL A2L",
                  filament="Bambu PLA Basic @BBL A2L 0.4 nozzle")
    mesa="Textured PEI Plate"
    itens=[dict(pos=[0,0,0],tam=[36,20,3],texto="AB",profundidade=.4),
           dict(pos=[0,0,3],tam=[24,14,2])]
    editor(itens,p/"montagem.html")
    modelos=exportar(itens,p/"conjunto",[[100,100],[155,110]])
    manual=fatiar(modelos,p/"manual",perfis,mesa,organizar=False)
    auto=fatiar(modelos,p/"automatico",perfis,mesa)
    dados=p/"custos-ficticios.json"
    dados.write_bytes((skills/"precificacao-3d/assets/exemplo.json").read_bytes())
    exemplo=custos(dados)
    relatorio(p/"automatico",[m.name for m in modelos],1,auto,exemplo,20)
    placa=compor(t.creation.box([60,12,2]),[t.creation.box([60,2,2]).apply_translation([0,4,1.9])],
                 [t.creation.box([10,4,6])])
    f=p/"placa.stl"
    placa.export(f)
    d=p/"estrutura"
    fatiar(f,d,perfis,mesa)
    with (d/"saida/plate_1.gcode").open() as g:
        ts=ler(g)
    b=json.loads((d/"saida/result.json").read_text())["sliced_plates"][0]["objects"][0]["bbox"]
    if not (b["width"]==60 and b["depth"]==12):
        raise ValueError("Orientação da placa mudou")
    r=tracao(ts,[b["x"],b["y"]],(30,6),2.,2580,.3,10.)
    secao=[l[14] for l in r["espessura_mm"]]
    if max(secao[2:4])>1e-6 or min(secao[4:])<=max(secao[:2]) or abs(r["reacao_N"]+10)>1e-5:
        raise ValueError("Abertura, reforço ou reação divergente")
    (d/"tracao.json").write_text(json.dumps(r))
    if multicolorido:
        gerar(modelos,p/"cores",perfis,mesa,["#E74937","#FABC21"],[1,2],[0,238,152,0])
    msg=f"""# Demonstração integrada

Dados fictícios. Bambu Studio {auto['versao']}, PLA Basic, A2L de 0,4 mm.

[Editar as duas peças](montagem.html) · [Ver disposição e preço](automatico/producao.html)

A peça superior precisa sair primeiro. A gravação tem 0,4 mm. Na mesa manual, os desvios máximos de posição por peça em mm foram {manual['desvios_xy_mm']}.

| Disposição | Segundos | Gramas |
|---|---:|---:|
| Manual | {manual['tempo_estimado_s']:.2f} | {manual['consumo_estimado_g']:.3f} |
| Automática | {auto['tempo_estimado_s']:.2f} | {auto['consumo_estimado_g']:.3f} |

Orçamento ilustrativo do arranjo automático com uma cor. Não inclui trocas do projeto multicolorido.

## Controle estrutural independente do kit

A placa separada tem abertura e reforço identificados na trajetória. Com tração de 10 N, reação {r['reacao_N']:.4f} N, extensão por cascas {r['fem_mm']:.6f} mm e por barra {r['barra_mm']:.6f} mm. Módulo de 2580 MPa e Poisson 0,30 assumidos. Sem medição ou previsão de ruptura.
"""
    if multicolorido:
        msg+="\n[Projeto de duas cores reaberto no Studio](cores/conferido.3mf). Volumes fictícios de transição.\n"
    (p/"relatorio.md").write_text(msg)
    print(msg)


if __name__=="__main__":
    par=argparse.ArgumentParser(description=__doc__)
    par.add_argument("destino",type=Path)
    par.add_argument("--cores",action="store_true")
    a=par.parse_args()
    demonstrar(a.destino,a.cores)

"""Experimento digital de seções. X é o comprimento. Medidas em mm."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import math
import sys

import numpy as np
from shapely import LineString, box, union_all
from shapely.affinity import rotate, translate
from laboratorio3d.formas import FORMAS, modelo, propriedades, secao

RAIZ = Path(__file__).resolve().parents[4]
ALTERACAO = {
    "G01":"Girar 90° em X (20 × 30)",
    "G02":"Alongar a alma em 5 mm",
    "G03":"Girar o I 90° em X",
    "G04":"Fechar o U com teto de 2 mm",
    "G05":"Abrir fenda de 4 mm no teto",
    "G06":"Diâmetro 36 mm, mesma área",
    "G07":"Raio interno de 2 para 5 mm",
    "G08":"Aliviar o centro, borda de 3 mm",
    "G09":"Retirar uma diagonal",
    "G10":"Inverter o V entre as peles",
    "G11":"Reduzir a parede de 2 para 1,6 mm",
    "G12":"Raio interno de 2 para 5 mm",
}


def variante(k):
    p = secao(k)
    if k in ("G01","G03"):
        p = rotate(p, 90)
        return translate(p,-p.bounds[0],-p.bounds[1])
    if k == "G02":
        return secao(k, altura=25)
    if k == "G04":
        return secao("G05")
    if k == "G05":
        return p.difference(box(13,17,17,21))
    if k == "G06":
        return secao(k, largura=36, parede=18-math.sqrt(18**2-(15**2-13**2)))
    if k in ("G07","G12"):
        return secao(k, raio=5)
    if k == "G08":
        return p.difference(p.buffer(-3, join_style="mitre"))
    if k in ("G09","G10"):
        pontos = [(0,0),(30,20)] if k == "G09" else [(0,20),(15,0),(30,20)]
        alma = LineString(pontos).buffer(1,join_style="mitre")
        return union_all([box(0,0,30,2),box(0,18,30,20),alma]).intersection(box(0,0,30,20))
    return secao(k, parede=1.6)


def gerar():
    for k in FORMAS:
        for nome,p in ((k,secao(k)),(k+"B",variante(k))):
            for l in (100,240):
                dest = Path(f"modelos/{l}/{nome}.stl")
                dest.parent.mkdir(parents=True,exist_ok=True)
                salvar_stl(dest,modelo(p,l))


def salvar_stl(dest,m):
    dados = m.export(file_type="stl")
    if dest.exists():
        if dest.read_bytes()!=dados:
            raise ValueError(f"Preserve a versão existente em {dest}")
    else:
        dest.write_bytes(dados)


def ler(p):
    return json.loads(p.read_text())


def hash_arquivo(p):
    return sha256(p.read_bytes()).hexdigest()


def simular():
    import trimesh
    from laboratorio3d import bateria, campanha
    from laboratorio3d.comprovante import local
    from laboratorio3d.fluxo import FICHA
    if bateria.USO.exists():
        raise ValueError("Use um projeto separado para o ensaio de referência.")
    pasta = Path("resultados/mecanica")
    pasta.mkdir(exist_ok=True)
    casos = []
    for k in FORMAS:
        for nome in (k,k+"B"):
            p = Path(f"modelos/100/{nome}.stl")
            casos.append(dict(stl=str(p),m=trimesh.load(p)))
    r = bateria.executar(pasta,casos,FICHA,local)
    campanha.gravar(pasta/"serie.json",r)
    print(r["concluidos"],r["previstos"],r["erros"])
    if r["erros"]:
        raise ValueError("Revise a resolução das malhas incompletas.")


def fatiar_serie():
    sys.path.insert(0, str(RAIZ/".agents/skills/fatiamento-fdm/scripts"))
    for k in FORMAS:
        for nome in (k,k+"B"):
            fatiar_um("G05" if nome=="G04B" else nome, Path(f"modelos/240/{nome}.stl"))
    for k,angulo in (("G05",180),("G09",90)):
        p = rotate(variante(k),angulo)
        stl = Path(f"modelos/240/{k}C.stl")
        salvar_stl(stl,modelo(translate(p,-p.bounds[0],-p.bounds[1]),240))
        fatiar_um(k+"C",stl)


def fatiar_um(nome,stl):
    from fatiar import fatiar
    dest = Path("resultados/fatias")/nome
    if not dest.exists():
        perfis = dict(machine="Bambu Lab A2L 0.4 nozzle",filament="Bambu PLA Basic @BBL A2L 0.4 nozzle",
                       process="0.20mm Standard @BBL A2L")
        fatiar(stl,dest,perfis,"Textured PEI Plate")
        arqs = [*dest.glob("*.json"),dest/"modelo.stl",dest/"saida/result.json",dest/"saida/plate_1.gcode"]
        (dest/"manifesto.json").write_text(json.dumps({str(p.relative_to(dest)):hash_arquivo(p) for p in arqs}))
    verificar_fatia(dest,stl)
    a = ler(dest/"estimativa.json")
    print(nome,round(a["tempo_estimado_s"]),round(a["consumo_estimado_g"],2),a["aviso"],flush=True)


def verificar_fatia(dest,stl):
    manifesto = ler(dest/"manifesto.json")
    exigidos = ("modelo.stl","machine.json","filament.json","process.json","estimativa.json",
                "saida/plate_1.gcode","saida/result.json")
    for nome in exigidos:
        if hash_arquivo(dest/nome)!=manifesto[nome]:
            raise ValueError(f"Arquivo alterado em {dest}/{nome}")
    a = ler(dest/"estimativa.json")
    if not hash_arquivo(stl)==a["sha256"]==manifesto["modelo.stl"]:
        raise ValueError(f"Fatiamento de outra versão em {dest}")

EIXOS = ("flexao_1","flexao_2","torcao","tracao","compressao")
PASTA = Path("resultados/mecanica")


def conferir():
    import trimesh
    from laboratorio3d import solido
    plano = ler(PASTA/"serie.json")["plano"]
    casos = [c for c in plano["faces"]["X-"] if c["nome"] in EIXOS]
    for k in ["G09","G07","G12","G06","G08","G10"]:
        for nome in (k,k+"B"):
            stl = Path(f"modelos/100/{nome}.stl")
            m = trimesh.load(stl)
            grades = {"G06": (32,36,38), "G08": (24,26,30), "G09": (24,26,30)}
            for n in grades.get(k,(24,30)):
                grade = [10 if n==24 else 12,n,n]
                chave = dict(grade=grade,stl=hash_arquivo(stl),motor=plano["motor"],
                             casos=casos,E=plano["E_MPa"],nu=plano["nu"])
                dest = PASTA/f"{nome}-{n}.json"
                if dest.exists() and ler(dest)["chave"]==chave:
                    continue
                r = dict(chave=chave)
                try:
                    pos,elem = solido.malha(m,grade)
                    if len(elem)>4500:
                        raise ValueError("Mais de 4500 elementos")
                    sistema = solido.elementos(pos,elem,plano["E_MPa"],plano["nu"],plano["densidade"])
                    r["erro_volume"] = float(sistema[3].sum()/m.volume-1)
                    if abs(r["erro_volume"])>.10:
                        raise ValueError("Erro de volume acima de 10%")
                    r["respostas"] = solido.resolver(pos,elem,sistema,"X-",casos,0)
                except (ValueError,ArithmeticError,RuntimeError) as exc:
                    r["motivo"] = str(exc)
                print(nome,n,r.get("motivo","OK"),flush=True)
                dest.write_text(json.dumps(r,ensure_ascii=False))

def fibra(p):
    """Tensão normal nominal por flexão no engaste, carga unitária na ponta."""
    g = propriedades(p)
    j = g["produto_yz_mm4"]
    matriz = [[g["I_z_mm4"],j],[j,g["I_y_mm4"]]]
    pontos = np.array(p.exterior.coords)
    sigma = np.abs((pontos-g["centro_yz_mm"]) @ np.linalg.solve(matriz,100*np.eye(2)))
    return {e:dict(yz_mm=pontos[col.argmax()].tolist(),nominal_MPa=float(col.max()))
            for e,col in zip("YZ",sigma.T)}


def fabricacao(nome,config):
    from trajetoria import medir
    dest = Path("resultados/fatias")/nome
    verificar_fatia(dest,Path(f"modelos/240/{nome}.stl"))
    a = ler(dest/"estimativa.json")
    m = ler(dest/"manifesto.json")
    perfil = {k:a[k] for k in ("perfis","mesa","versao")}
    perfil["arquivos"] = {k:m[k+".json"] for k in ("machine","filament","process")}
    perfil["densidade"] = float(ler(dest/"filament.json")["filament_density"][0])
    perfil["preenchimento"] = ler(dest/"process.json")["sparse_infill_density"]
    if config and config!=perfil:
        raise ValueError(f"Perfis diferentes em {nome}")
    config.update(perfil)
    extrusao = {}
    def somar(a,b,e,tipo,*args):
        extrusao[tipo] = extrusao.get(tipo,0)+e
    with (dest/"saida/plate_1.gcode").open() as f:
        medir(f,somar)
    return dict(g=a["consumo_estimado_g"],s=a["tempo_estimado_s"],aviso=a["aviso"],
                filamento_mm=extrusao,stl=a["sha256"],gcode=m["saida/plate_1.gcode"])


def resumir():
    sys.path.insert(0,str(RAIZ/".agents/skills/fatiamento-fdm/scripts"))
    serie = ler(PASTA/"serie.json")
    plano = serie["plano"]
    if serie["erros"] or serie["concluidos"]!=serie["previstos"] or plano["uso"]:
        raise ValueError("Confira a bateria de referência")
    resultado = dict(fem={k:plano[k] for k in ("E_MPa","nu","motor","densidade","faces")},
                     avaliacoes=serie["concluidos"],fatiador={},formas={})
    for k in FORMAS:
        par = dict(alteracao=ALTERACAO[k])
        for rotulo,nome,p in (("A",k,secao(k)),("B",k+"B",variante(k))):
            caminho = f"modelos/100/{nome}.stl"
            h = hash_arquivo(Path(caminho))
            if h!=plano["modelos"][caminho]:
                raise ValueError("Simulação de outra revisão de "+nome)
            niveis = {}
            for nivel,r in serie["pecas"][caminho]["niveis"].items():
                niveis[nivel] = dict(grade=r["grade"],erro_volume=r["erro_volume"],
                    pressao_base=r["respostas"]["Z-"]["pressao"],
                    respostas={c:r["respostas"]["X-"][c] for c in EIXOS})
            for arq in sorted(PASTA.glob(nome+"-*.json")):
                r = ler(arq)
                if r["chave"]["stl"]!=h or r["chave"]["motor"]!=plano["motor"]:
                    raise ValueError("Atualize o refinamento de "+nome)
                niveis[arq.stem.split("-")[1]] = dict(grade=r["chave"]["grade"],
                    **{campo:r[campo] for campo in ("respostas","motivo","erro_volume") if campo in r})
            par[rotulo] = dict(stl=h,secao=propriedades(p),fibra=fibra(p),malhas=niveis,
                impressao=fabricacao("G05" if nome=="G04B" else nome,resultado["fatiador"]))
        if k in ("G05","G09"):
            par["rotacao_B"] = fabricacao(k+"C",resultado["fatiador"])
        pares = [n for n,r in par["A"]["malhas"].items()
                 if "respostas" in r and "respostas" in par["B"]["malhas"][n]
                 and (n in ("inicial","refinada") or r["grade"]==par["B"]["malhas"][n]["grade"])]
        par["comparacao"] = pares[-1]
        resultado["formas"][k] = par
    (PASTA/"caracterizacao.json").write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+"\n")
    return resultado

def resposta(par,lado,eixo):
    return par[lado]["malhas"][par["comparacao"]]["respostas"][eixo]


def numero(x,n=2):
    return f"{x:.{n}f}".replace(".",",")


def painel(dados):
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.path import Path as Contorno
    from shapely.geometry.polygon import orient
    azul,verde,escuro = "#18508d","#007463","#102942"
    fig = plt.figure(figsize=(14,12),dpi=140)
    ax = fig.add_axes([0,0,1,1],xlim=(0,1400),ylim=(0,1200))
    ax.axis("off")
    def texto(x,y,s,tam=11,cor=escuro,peso="normal",alinha="left"):
        ax.text(x,y,s,fontsize=tam,color=cor,va="center",ha=alinha,weight=peso)
    texto(40,1152,"Como a seção muda o comportamento da peça",23,escuro,"bold")
    texto(40,1105,"A   Referência",13,azul,"bold")
    texto(210,1105,"B   Alteração",13,verde,"bold")
    texto(445,1105,"Deslocamento máximo  ·  µm",13,escuro,"bold")
    texto(1035,1105,"Fatiamento  ·  diferença B − A",13,escuro,"bold")
    texto(40,1063,"Seção e alteração avaliada",11,escuro,"bold")
    for x,s in zip((535,729,923,1115,1280),("1 N em Y","1 N em Z","1 N·mm em X","Filamento","Tempo")):
        texto(x,1063,s,11,escuro,"bold","center")
    for i,(k,par) in enumerate(dados["formas"].items()):
        y = 1006-76*i
        if i%2==0:
            ax.add_patch(Rectangle((22,y-38),1356,76,fc="#f0f5f9"))
        for lado,x,p,cor in (("A",64,secao(k),azul),("B",138,variante(k),verde)):
            p = orient(p,sign=1.0)
            centro = np.mean(np.array(p.bounds).reshape(2,2),axis=0)
            cp = Contorno.make_compound_path(*[Contorno((np.array(c.coords)-centro)*1.57+[x,y],closed=True)
                                               for c in (p.exterior,*p.interiors)])
            ax.add_patch(PathPatch(cp,facecolor=cor,lw=0))
        texto(195,y+12,k+"  "+FORMAS[k],11,escuro,"bold")
        texto(195,y-13,par["alteracao"],9)
        for x,e in zip((535,729,923),EIXOS[:3]):
            a,b = [1000*resposta(par,l,e)["max_mm"] for l in "AB"]
            for v,xx,cor in ((a,x-43,azul),(b,x+43,verde)):
                texto(xx,y+8,numero(v,3 if e=="torcao" else 2),11,cor,"bold","center")
                ax.add_patch(Rectangle((xx-32,y-16),64*v/max(a,b),5,fc=cor))
        a,b = (par[l]["impressao"] for l in "AB")
        texto(1115,y,numero(b["g"]-a["g"])+" g" if b["g"]<a["g"] else "+"+numero(b["g"]-a["g"])+" g",12,escuro,"bold","center")
        t = round(b["s"]-a["s"])
        texto(1280,y,("+" if t>=0 else "−")+f"{abs(t)//60}:{abs(t)%60:02d}",12,escuro,"bold","center")
    texto(40,99,"Barras em escala local por par. Menor deslocamento indica menor movimento sob a mesma carga. Tempo em minutos e segundos.",11)
    texto(40,66,"Mecânica  •  seção homogênea de PLA, vão de 100 mm, engaste em X−. Fatiamento  •  240 mm, A2L, camada de 0,20 mm, sem rotação extra.",11)
    avisos = [k+" "+l for k,par in dados["formas"].items() for l in "AB" if par[l]["impressao"]["aviso"]]
    texto(40,33,"Resultados digitais. Avisos do Bambu Studio em "+(", ".join(avisos) or "nenhuma variante")+". Consulte as orientações alternativas no guia.",10)
    fig.savefig(PASTA/"secoes.png")
    plt.close(fig)

def relatorio(dados):
    from base64 import b64encode
    from html import escape
    imagem = b64encode((PASTA/"secoes.png").read_bytes()).decode()
    html = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Laboratório 3D · 12 seções</title>
    <style>body{font:16px/1.5 system-ui;color:#102942;margin:auto;max-width:1150px;padding:2%}
    a{color:#18508d}details{margin:1em 0;border-top:2px solid #dbe7ec;overflow:auto}
    summary{padding:1em 0;cursor:pointer;font-weight:bold}img{width:100%}
    table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
    th,td{padding:.45em;text-align:right;border-bottom:1px solid #dde7f1}
    th:first-child,td:first-child{text-align:left}th{background:#edf5fa}
    svg{max-width:100%}h1{line-height:1.1}p{max-width:90ch}</style>
    <h1>Laboratório 3D · 12 seções sob carga</h1>
    <p>Abra cada linha para ver os efeitos nos dois eixos, a sensibilidade à malha e a previsão de fabricação.
    A representa a referência. B muda uma característica. As cores e as escalas valem dentro de cada comparação.</p>""",
    f'<img alt="Seções e respostas em Y, Z e torção" src="data:image/png;base64,{imagem}">',
    """<p>Peça virtual com 100 mm, presa em X−. Cargas distribuídas na ponta livre.
    PLA homogêneo isotrópico. As tensões são máximos amostrados nos centros dos elementos.
    A posição indicada corresponde ao maior deslocamento. O torque mede o movimento em µm.
    A fabricação compara perfis de 240 mm no Bambu Studio. As previsões de impressão e o cálculo
    idealizado têm comprimentos e estruturas internas diferentes.</p>"""]
    for k,par in dados["formas"].items():
        html.append(f'<details><summary>{k} · {FORMAS[k]} — {par["alteracao"]}</summary>')
        html.append("<table><tr><th>Solicitação</th><th>Máx. (µm)</th><th>Normal (MPa)</th>"
                    "<th>Cisalhamento (MPa)</th><th>Posição do movimento XYZ (mm)</th></tr>")
        for e,label in zip(EIXOS,("Y · 1 N","Z · 1 N","X · 1 N·mm","Tração · 1 N","Compressão · 1 N")):
            for l in "AB":
                r = resposta(par,l,e)
                xyz = " / ".join(numero(v,1) for v in r["local_mm"])
                html.append(f'<tr><td>{l} · {label}</td><td>{numero(r["max_mm"]*1000,4)}</td>'
                            f'<td>{numero(r["normal_MPa"],5)}</td><td>{numero(r["cisalhamento_MPa"],5)}</td>'
                            f'<td>{xyz}</td></tr>')
        html.append("</table><h3>Movimento sob carga em Z</h3><p>Projeção linear entre 0 e 1 N com a resposta unitária. "
                    "A curva representa o regime elástico do modelo.</p>")
        valores = [1000*resposta(par,l,"flexao_2")["max_mm"] for l in "AB"]
        html.append('<svg width="520" viewBox="0 0 520 215"><path d="M60 10V178H420" stroke="#102942" fill="none"/>'
                    '<text x="5" y="20">µm</text><text x="42" y="196">0</text><text x="370" y="196">1 N</text>')
        for i,(v,cor) in enumerate(zip(valores,("#18508d","#007463"))):
            y = 178-150*v/max(valores)
            html.append(f'<path d="M60 178L410 {y}" stroke="{cor}" stroke-width="3" stroke-dasharray="{("1 0","6 6")[i]}"/>'
                        f'<text fill="{cor}" x="420" y="{y+(-5 if i==int(np.argmax(valores)) else 14)}">{"AB"[i]} {numero(v)}</text>')
        html.append('</svg><h3>Raiz em X = 0 e refinamento</h3>')
        for lado in "AB":
            a = par[lado]
            forca = []
            for eixo,f in a["fibra"].items():
                yz = " / ".join(numero(v,1) for v in f["yz_mm"])
                forca.append(f'{eixo} → {numero(f["nominal_MPa"],4)} MPa em Y/Z {yz} mm')
            html.append(f'<p><b>{lado}</b> · Flexão nominal na fibra extrema. '+" • ".join(forca)+"</p>")
            for n,r in a["malhas"].items():
                grade = " × ".join(map(str,r["grade"]))
                leitura = (numero(1000*r["respostas"]["flexao_2"]["max_mm"],3)+" µm"
                           if "respostas" in r else escape(r["motivo"]))
                html.append(f'{grade} → {leitura}'+(" (tabela)" if n==par["comparacao"] else "")+"<br>")
        html.append("<h3>Fatiamento</h3>")
        for l,f in [("A",par["A"]["impressao"]),("B",par["B"]["impressao"]),("B girada",par.get("rotacao_B"))]:
            if f:
                aviso = " · aviso de balanço" if f["aviso"] else ""
                html.append(f'{l} · {numero(f["g"])} g · {numero(f["s"]/60,1)} min{aviso}<br>')
        html.append("</details>")
    (PASTA/"secoes.html").write_text("\n".join(html)+"</html>")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resumir",action="store_true",help="Usar a série calculada neste projeto")
    args = parser.parse_args()
    gerar()
    if not args.resumir:
        simular()
        conferir()
        fatiar_serie()
    dados = resumir()
    painel(dados)
    relatorio(dados)
    print(PASTA/"secoes.html")

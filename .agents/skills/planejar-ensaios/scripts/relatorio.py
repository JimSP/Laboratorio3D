"""Relatório visual autônomo. Executar no projeto ativo com python-lab."""
import argparse
import base64
from html import escape
import io
import json
from pathlib import Path
import sys
from textwrap import fill

from laboratorio3d.comprovante import assinatura, fontes_uso, local, modelos, resumo_uso, verificar

SKILLS = Path(__file__).resolve().parents[2]
for pasta in ("renderizacao-3d","fatiamento-fdm"):
    sys.path.insert(0,str(SKILLS/pasta/"scripts"))


def ler_caso(v, requisitos, entrada):
    from deposito import ler
    import trimesh
    from laboratorio3d.interfaces import conferir
    p = entrada(v["stl"])
    if p.suffix.lower()!=".stl" or p.parts[0]!="modelos":
        raise ValueError("Exporte o sólido final em modelos, em mm.")
    e = {}
    ts = None
    if v.get("estimativa"):
        est = entrada(v["estimativa"])
        e = json.loads(est.read_text())
        perfis = [est.parent/(k+".json") for k in ("machine","process","filament")]
        e["arquivos_perfil"] = [assinatura(entrada(p)) for p in perfis if p.is_file()]
        if assinatura(p)!=e["sha256"]:
            raise ValueError("A estimativa pertence a outra geometria.")
        [(nome,soma)] = e["gcode_sha256"].items()
        if Path(nome).name != nome:
            raise ValueError("Confira o arquivo de impressão.")
        g = entrada(est.parent/"saida"/nome)
        if assinatura(g)!=soma:
            raise ValueError("O G-code mudou após o fatiamento.")
        if any("passagem" in r for r in requisitos):
            with g.open() as f:
                ts = ler(f)
    m = trimesh.load_mesh(p)
    return dict(nome=v["nome"], stl=str(p), m=m, e=e, itens=conferir(m,requisitos,ts))


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".").replace(".",",")


def resumo(i):
    if i["tipo"]=="ensaio":
        return i["resultado"]
    if i["tipo"]=="furos":
        if len(i["observados"])!=len(i["previstos"]):
            return f'{len(i["observados"])} de {len(i["previstos"])} aberturas'
        return "Deslocamento máximo de centro "+fmt(i["desvio_mm"])+" mm • Ø nominal "+fmt(i["diametro"])+" mm"
    if i["tipo"]=="passagem":
        if "motivo" in i:
            return i["motivo"]
        return f'Passagem mínima {fmt(i["minimo_mm"])} mm • exigida {fmt(i["necessario_mm"])} mm'
    if i["tipo"]=="dimensao":
        a,b = i["limites"]
        return f'{fmt(i["valor"])} mm • permitido de {fmt(a)} a {fmt(b)} mm'
    return "Volume fora do requisito "+fmt(i["desvio_mm3"])+" mm³"


def figura(casos, cfg, ensaio=None):
    from renderizar import renderizar
    from laboratorio3d.interfaces import corte
    from matplotlib.figure import Figure
    from matplotlib.image import imread
    from matplotlib.patches import Circle
    import numpy as np
    n = len(casos)
    cores = ["#16647b","#c14423","#06755e","#7e539a","#7f671a"]
    fig = Figure(figsize=(12,4.4+2.45*n),facecolor="white",layout="constrained")
    grid = fig.add_gridspec(n+1,3,height_ratios=[2.5]*n+[3.1],width_ratios=[1,2.1,1.12])
    fig.suptitle(fill(cfg["titulo"],65),fontsize=19,weight="bold",color="#142f41")
    ax = fig.add_subplot(grid[n,:])
    todas = []
    for k,c in enumerate(casos):
        m = c["m"]
        cor = cores[k%len(cores)]
        a = fig.add_subplot(grid[k,0])
        if "vista" not in c:
            c["vista"] = renderizar(m.copy(),"perspectiva",440,20)
        a.imshow(imread(io.BytesIO(c["vista"]),format="png"))
        a.axis("off")
        a.set_title(fill(c["nome"], 24),color=cor,weight="bold",fontsize=11)
        a = fig.add_subplot(grid[k,1])
        f = next((i for i in c["itens"] if i["tipo"]=="furos"), None)
        z = f["z"] if f else float(m.bounds[:,2].mean())
        linhas,_ = corte(m,z)
        for linha in linhas:
            a.plot(*linha.T,color=cor,lw=1.5)
        if f:
            for x,y in f["previstos"]:
                a.add_patch(Circle((x,y),f["diametro"]/2,edgecolor="#172639",fill=False,ls="--",lw=1.6))
                a.plot(x,y,"+",color="#172639")
        a.set_aspect("equal",adjustable="box")
        if f:
            a.set_xlim(min(v["m"].bounds[0,0] for v in casos)-4,max(v["m"].bounds[1,0] for v in casos)+4)
            a.set_ylim(min(v["m"].bounds[0,1] for v in casos)-3,max(v["m"].bounds[1,1] for v in casos)+3)
        a.margins(.13)
        a.set_title(f"Corte a {fmt(z)} mm" + ("   /   + centro exigido" if f else ""),fontsize=10)
        a.tick_params(labelsize=8)
        a.set_xlabel("Posição em mm",fontsize=9)
        a.spines[["top","right"]].set_visible(False)
        b = fig.add_subplot(grid[k,2])
        b.axis("off")
        e = c["e"]
        p = next((i for i in c["itens"] if "serie" in i),None)
        status = "Rever" if any(not i["ok"] for i in c["itens"]) else (
            "Critérios atendidos" if c["itens"] else "Inspeção inicial")
        b.text(.01,.87,status,color="#ae371d" if status=="Rever" else "#124e56",weight="bold",size=11)
        texto = [" × ".join(map(fmt,m.extents))+" mm"]
        if f and f["desvio_mm"] is not None:
            texto.append("Desvio    "+fmt(f["desvio_mm"])+" mm")
        if p:
            texto.append("Passagem    "+fmt(p["minimo_mm"])+" mm")
        if e:
            texto.append(fmt(round(e["consumo_estimado_g"],2))+" g   /   "+fmt(round(e["tempo_estimado_s"]/60,2))+" min")
        b.text(.01,.71,"\n".join(texto),va="top",linespacing=1.8,fontsize=10,color="#213949")
        if p:
            todas.append((p,c["nome"],cor))
    if ensaio:
        x,y = np.array(ensaio["pontos"]).T
        ax.plot(x,y,"o-",color=cores[0],markersize=3)
        ax.set(xlabel=ensaio["x"],ylabel=ensaio["y"],title=ensaio["nome"])
    elif todas:
        agrupadas = {}
        for p,nome,cor in todas:
            chave = tuple(tuple(round(v,4) for v in linha) for linha in p["serie"])
            if chave not in agrupadas:
                agrupadas[chave] = [p,nome,cor]
            else:
                agrupadas[chave][1] += "\n+ "+nome
        for k,(p,nome,cor) in enumerate(agrupadas.values()):
            xy = np.array(p["serie"])
            ax.plot(*xy.T,label=nome,color=cor,lw=3-k%3,ls=["-","--",":"][k%3])
        ax.axhline(todas[0][0]["necessario_mm"],color="#263447",ls="--",lw=1,label="Mínimo exigido")
        ax.set(xlabel="Altura da camada (mm)",ylabel="Passagem livre (mm)",
               title="Menor passagem prevista no fatiamento por camada")
        ax.legend(fontsize=8,loc="center left",bbox_to_anchor=(1,.5))
    else:
        for k,c in enumerate(casos):
            m = c["m"]
            z = np.linspace(*m.bounds[:,2],26)[1:-1]
            largura = []
            for h in z:
                linhas,_ = corte(m,h)
                largura.append(np.ptp(np.vstack(linhas)[:,0]) if linhas else np.nan)
            ax.plot(z,largura,label=c["nome"],color=cores[k%len(cores)])
        ax.set(xlabel="Altura do corte (mm)",ylabel="Largura em X (mm)",title="Perfil externo do modelo por altura")
        ax.legend(fontsize=8)
    ax.grid(alpha=.18)
    ax.spines[["top","right"]].set_visible(False)
    fig.text(.005,.001,"Laboratório 3D    /    Geometria nominal e previsões digitais",size=8,color="#516775")
    arq = io.BytesIO()
    fig.savefig(arq,format="png",dpi=125,bbox_inches="tight",pad_inches=.17)
    return arq.getvalue()

def tabela(titulos,linhas):
    def linha(tag,valores):
        return "<tr>"+"".join(f"<{tag}>{escape(str(v))}</{tag}>" for v in valores)+"</tr>"
    return ('<div class="scroll"><table><thead>'+linha("th",titulos)+'</thead><tbody>'+
            "".join(linha("td",r) for r in linhas)+"</tbody></table></div>")


def img(png,legenda):
    return '<figure><img alt="'+escape(legenda)+'" src="data:image/png;base64,'+base64.b64encode(
        png).decode()+'"><figcaption>'+escape(legenda)+'</figcaption></figure>'


def controle_ensaio(ensaio, pts):
    from laboratorio3d.interfaces import numero
    lo,hi = map(numero,ensaio["limites"])
    if lo>hi:
        raise ValueError("Ordene os limites do ensaio.")
    xs,ys = zip(*pts)
    texto = (f'{ensaio["y"]} de {fmt(min(ys))} a {fmt(max(ys))}'
             f' • permitido de {fmt(lo)} a {fmt(hi)}')
    falha = next(((x,y) for x,y in pts if not lo<=y<=hi),None)
    if falha:
        texto += f' • {ensaio["x"]} = {fmt(falha[0])} → {fmt(falha[1])}'
    ok = falha is None
    if "dominio" in ensaio:
        a,b = map(numero,ensaio["dominio"])
        if not a<b:
            raise ValueError("Informe o intervalo crescente de uso.")
        if a not in xs or b not in xs or not any(a<x<b for x in xs):
            texto += f' • faltam extremos ou interior de {fmt(a)} a {fmt(b)} em {ensaio["x"]}'
            ok = False
    return dict(nome=ensaio["nome"],tipo="ensaio",ok=ok,resultado=texto)


def verificar_reducao(casos, series, alvo, referencia):
    """Ligue a redução de material à resposta sob a mesma condição de uso."""
    import numpy as np
    if referencia:
        pares = [c for c in casos if c["stl"]==referencia and c is not alvo]
        if len(pares)!=1:
            raise ValueError("Identifique o STL de referência da alteração estrutural.")
    else:
        # Mesmo envelope e menos material são sinais para investigar, sem inferir
        # a resistência a partir do peso. Priorize a referência de maior volume.
        pares = [c for c in casos if c is not alvo and
                 np.allclose(c["m"].extents,alvo["m"].extents,rtol=0,atol=1e-5) and
                 (c["m"].volume > alvo["m"].volume + 1e-5 or
                  (c["e"] and alvo["e"] and
                   c["e"]["consumo_estimado_g"] > alvo["e"]["consumo_estimado_g"]))]
    if not pares:
        return
    base = max(pares,key=lambda c:c["m"].volume)
    def condicoes(caso):
        from collections import Counter
        return Counter((e["x"],e["y"],e["metodo"],json.dumps(e.get("condicoes"),sort_keys=True),
                        tuple(e["limites"]),tuple(e["dominio"]),tuple(x for x,_ in pts))
                       for e,pts,c in series if c is caso and e.get("tipo")=="mecanico"
                       and "limites" in e and "dominio" in e
                       and all(x<y for (x,_),(y,_) in zip(pts,pts[1:]))
                       and len(pts)>=3 and pts[0][0]==e["dominio"][0] and pts[-1][0]==e["dominio"][1])
    atuais, anteriores = condicoes(alvo),condicoes(base)
    previstos = sum(e.get("tipo")=="mecanico" and "limites" in e
                    for e,_,c in series if c is alvo or c is base)
    if not atuais or atuais!=anteriores or 2*sum(atuais.values())!=previstos:
        alvo["itens"].append(dict(nome="Efeito mecânico da redução",tipo="ensaio",ok=False,
            resultado="Compare com "+base["nome"]+" sob as mesmas cargas e limites de uso."))

    return base


def cobertura(funcoes, casos, series, alvo, base):
    """Relacione funções declaradas a ensaios com limites de cada STL."""
    linhas = []
    nomes = set()
    if base and not funcoes:
        alvo["itens"].append(dict(nome="Funções do conjunto",tipo="ensaio",ok=False,
            resultado="Vincule os ensaios de uso da referência e da alternativa a cada função."))
    for funcao in funcoes:
        nome, testes = funcao["nome"],funcao["ensaios"]
        if (not isinstance(nome,str) or not nome.strip() or nome in nomes or
                not isinstance(testes,list) or not testes or
                not all(isinstance(t,str) and t.strip() for t in testes)):
            raise ValueError("Use funções distintas com nomes de ensaios.")
        nomes.add(nome)
        for caso in casos:
            vinculados = [(e,controle_ensaio(e,pts)) for e,pts,c in series
                          if c is caso and e["nome"] in testes and "limites" in e]
            if vinculados:
                estado = "Atende" if all(i["ok"] for _,i in vinculados) else "Rever"
                evidencia = " · ".join(e["nome"] for e,_ in vinculados)
            else:
                estado,evidencia = "A conferir","Falta ensaio com limites"
                if alvo and (caso is alvo or caso is base):
                    alvo["itens"].append(dict(nome=nome,tipo="ensaio",ok=False,
                        resultado="Complete a comparação de uso para "+caso["nome"]+"."))
            linhas.append([nome,caso["nome"],evidencia,estado])
    return linhas


def comparacoes(casos,base,alvo,series,fluxo):
    """A comparação publicada é calculada. Texto livre tem origem separada."""
    from itertools import combinations
    partes = ["<h2>Diferenças calculadas</h2>"]
    valores = []
    for a,b in combinations(casos,2):
        if base is b or alvo is a and base is not a:
            a,b = b,a
        par = a["nome"]+" → "+b["nome"]
        valores.append([par,"Volume nominal (cm³)","STL",fmt((b["m"].volume-a["m"].volume)/1000)])
        u,v = a["e"],b["e"]
        if u and v and len(u["arquivos_perfil"])==3 and not (u.get("aviso") or v.get("aviso")) and all(
                u[k]==v[k] for k in ("perfis","mesa","versao","arquivos_perfil")):
            for k,nome in (("tempo_estimado_s","Tempo (s)"),("consumo_estimado_g","Filamento (g)")):
                valores.append([par,nome,"Estimativas do mesmo perfil",fmt(v[k]-u[k])])
    if valores:
        partes.append("<p>Valores da segunda opção menos os da primeira. Cada linha vale para os arquivos comparados.</p>")
        partes.append(tabela(["Versões","Medida","Origem","Diferença"],valores))
    if base:
        curvas = []
        for e,pts,c in series:
            if c is not alvo or e.get("tipo")!="mecanico":
                continue
            pares = [q for f,q,d in series if d is base and all(
                f.get(k)==e.get(k) for k in ("tipo","metodo","x","y","limites","dominio","condicoes"))
                and [x for x,_ in q]==[x for x,_ in pts]]
            if len(pares)==1:
                for (x,y),(_,a) in zip(pts,pares[0]):
                    curvas.append([e["nome"],e["x"]+" = "+fmt(x),e["y"],fmt(a),fmt(y),fmt(y-a)])
        if curvas:
            partes.append(tabela(["Ensaio","Condição","Medida",base["nome"],alvo["nome"],"Diferença"],curvas))
    if fluxo["previstos"]:
        partes.append("<h2>Bandejas • simulação de referência</h2><p>"+
            str(fluxo["concluidos"])+" de "+str(fluxo["previstos"])+
            " casos. PLA Basic idealizado, base apoiada e travada longitudinalmente. "
            "Cargas centrais de comparação. A linha sem esforço é o estado inicial. "
            "O uso real exige seus próprios apoios, cargas e folgas.</p>")
        linhas = []
        nomes = {c["stl"]:c["nome"] for c in casos}
        for i,d in fluxo["condicoes"].items():
            for stl,m in fluxo["medidas"][i].items():
                linhas.append([nomes[stl],fmt(d["lateral"]),fmt(d["frente"]),fmt(d["contato"]),
                               fmt(m["lateral"]),fmt(m["frente"]),fmt(m["tracao"])])
        partes.append("<details><summary>Ver cada combinação de forças e contato</summary>"+
            tabela(["Modelo","N por lado","N na frente","Contato (mm)","Lado (mm)","Frente (mm)",
                    "Tração nominal (MPa)"],linhas)+"</details>")
        for g in fluxo["contrastes"]:
            a,b = g["observacoes"][0]["par"]
            fator = {"lado":"paredes laterais","frente":"paredes das pontas","fundo":"fundo",
                     "altura":"altura","largura":"largura","profundidade":"profundidade"}[g["fator"]]
            titulo = nomes[a]+" → "+nomes[b]+" • "+fator+" de "+fmt(g["de"])+" a "+fmt(g["para"])+" mm"
            linhas = []
            for o in g["observacoes"]:
                c,d = o["condicoes"],o["delta"]
                linhas.append([fmt(c["lateral"]),fmt(c["frente"]),fmt(c["contato"]),
                               fmt(d["lateral"]),fmt(d["frente"])])
            partes.append("<details><summary>"+escape(titulo)+"</summary>"+
                "<p>Diferenças calculadas na mesma condição, arredondadas a 0,001 mm. "
                "O arredondamento serve para leitura. A precisão depende do modelo e da malha.</p>"+
                tabela(["N por lado","N na frente","Contato (mm)","Δ lado (mm)","Δ frente (mm)"],linhas)+
                "</details>")
    return "".join(partes)


def descobertas(fluxo, casos):
    """Indique onde consultar os quatro pontos sem atribuir causalidade."""
    nomes = {c["stl"]:c["nome"] for c in casos}
    campos = {"max_mm":"Deslocamento (mm)", "normal_MPa":"Tensão normal (MPa)",
              "cisalhamento_MPa":"Cisalhamento (MPa)", "condutancia_referencia_W_K":"Condutância (W/K)",
              "lateral":"Deslocamento lateral (mm)", "frente":"Deslocamento frontal (mm)",
              "sobe":"Elevação (mm)", "abre":"Abertura (mm)", "tracao":"Tração (MPa)"}
    def rotulo(x):
        return nomes.get(str(x),str(x)).replace("_"," ")
    partes = []
    for nivel, dados in fluxo.get("descobertas",{}).items():
        controles = [g["controle"] for g in dados["grupos"] if "controle" in g]
        if controles:
            mesmos, mudam, faltam = (sum(c[k] for c in controles) for k in ("coincidem","mudam","ausentes"))
            partes.append(f"<p>Dos {mesmos+mudam+faltam} cruzamentos com inversão na malha refinada, "
                          f"{mesmos} repetem o sentido na inicial, {mudam} diferem e {faltam} estão sem par. "
                          "Esses contrastes podem compartilhar pontos. A concordância entre malhas é um controle "
                          "de sensibilidade, não uma medição independente.</p>")
        linhas = []
        for g in dados["grupos"]:
            xy = " × ".join(k.split(".",1)[1] for k in g["eixos"])
            for tipo,ex in g["exemplos"].items():
                niveis = " / ".join(" → ".join(map(rotulo,par)) for par in ex["niveis"])
                fixos = ", ".join(k.split(".",1)[1]+" = "+rotulo(v) for k,v in ex["fixos"].items())
                eixo = int(bool(ex["sinais_invertidos"]) and g["eixos"][0] not in ex["sinais_invertidos"])
                efeito = " e ".join(f"{x:+.5g}".replace(".",",") for x in ex["efeitos"][eixo])
                controle = {"coincidem":"mesmo sentido nas duas malhas", "mudam":"mudou entre malhas",
                            "ausentes":"sem par na malha inicial"}.get(ex.get("comparacao"),"")
                sinal = "Inversão" if tipo=="inversao" else "Variação"
                linhas.append([sinal+(" • "+controle if controle else ""),xy,campos.get(g["medida"],g["medida"]),
                    niveis + (" • "+fixos if fixos else ""),g["eixos"][eixo].split(".",1)[1],efeito])
        if linhas:
            partes.append("<details><summary>"+escape(nivel.capitalize())+" • contrastes locais</summary>"+
                tabela(["Sinal","Fatores","Medida","Níveis e condições fixas","Efeito de","Diferenças"],linhas)+"</details>")
    if not partes:
        return ""
    return ("<h2>Onde o efeito mudou?</h2><p>Cada linha compara a mesma mudança em duas condições. "
            "Uma inversão indica que a diferença mudou de sinal. Mostramos o maior contraste absoluto de cada tipo "
            "por par e medida. Confira os níveis, a precisão e a repetição nas duas malhas antes de interpretar "
            "a causa. A troca de modelo inclui todas as alterações daquela versão.</p>"+"".join(partes))


def painel_fisico(caso,peca):
    """Mostre as seis fixações e os pulsos aplicados na mesma direção da curva 1."""
    from matplotlib.figure import Figure
    from laboratorio3d.bateria import FACES
    fig = Figure(figsize=(11,4.6),layout="constrained")
    a,b = fig.subplots(1,2)
    fig.suptitle(caso["nome"]+" • sólido de referência",weight="bold",fontsize=14)
    linhas = peca["niveis"]["refinada"]["respostas"]
    for j,(campo,cor) in enumerate((("flexao_1","#06786e"),("flexao_2","#e59843"))):
        a.barh([i+.36*j for i in range(6)],[linhas[f][campo]["max_mm"] for f in FACES],
               .35,label="Direção "+str(j+1),color=cor)
    a.set_yticks([i+.18 for i in range(6)],FACES)
    a.invert_yaxis()
    a.set(title="Força transversal de 1 N",ylabel="Face fixa",xlabel="Deslocamento máximo (mm)")
    a.legend()
    for face in FACES:
        q = linhas[face]["pulso"]
        b.plot([i*q["dt_s"]*1000 for i in range(len(q["curva_mm"]))],q["curva_mm"],label=face)
    b.set(title="Pulso transversal na direção 1",xlabel="Tempo (ms)",ylabel="Deslocamento máximo (mm)")
    b.legend(ncol=2,fontsize=8)
    for ax in (a,b):
        ax.grid(alpha=.15)
        ax.set_axisbelow(True)
    png = io.BytesIO()
    fig.savefig(png,format="png",dpi=110)
    return png.getvalue()


def comparacao_uso(casos,r):
    linhas = []
    for c in r["plano"]["uso"]:
        for caso in casos:
            revisao = r["pecas"][caso["stl"]]["revisoes"].get(c["nome"])
            if not revisao:
                continue
            valores = revisao["valores"]
            estado = ("Refinar" if revisao["motivo"] else
                      "Dentro" if revisao["atende"] else "Acima")
            if any((x<=c["limite_mm"])!=(valores[-1]<=c["limite_mm"]) for x in valores):
                estado += " • mudou após refino"
            sequencia = " → ".join(f"{x:.5g}".replace(".",",") for x in valores)
            linhas.append([c["nome"],c["apoio"],caso["nome"],sequencia,fmt(c["limite_mm"]),estado])
    if not linhas:
        return ""
    return ("<h2>Limites da montagem</h2><p>Cada seta indica uma malha mais fina. "
            "A comparação usa a última resposta de cada caso. Confira a carga e a origem dos limites "
            "na seção de verificações.</p>"+tabela(
            ["Condição","Face fixa","Modelo","Deslocamento (mm)","Limite (mm)","Resultado"],linhas))


def resultados_fisicos(casos,r):
    texto = ["<h2>Como a peça reage quando muda o apoio?</h2>",
        f'<p>{r["concluidos"]} de {r["previstos"]} casos na grade de duas malhas. {r["refinos"]} verificações adicionais de limite. '
        'Cada face extrema é presa por vez. A carga atua na face oposta. '
        'X− é a extremidade de menor coordenada X. Para apoios em X, Y e Z, '
        'as direções transversais 1 e 2 são respectivamente Y/Z, Z/X e X/Y.</p>',
        '<p>Referência digital com sólido cheio e uniforme. Módulo de Young de '+
        fmt(r["plano"]["E_MPa"])+' MPa da ficha de PLA Basic em XY, Poisson de 0,30 como hipótese. '
        'As diferenças entre malhas mostram sensibilidade numérica. A força de ruptura, '
        'as camadas reais e o contato da montagem exigem evidências próprias.</p>']
    texto.extend("<p>"+escape(e)+"</p>" for e in r["erros"])
    for caso in casos:
        peca = r["pecas"][caso["stl"]]
        niveis = peca["niveis"]
        if len(niveis)==2 and all(not v["erros"] for v in niveis.values()):
            texto.append(img(painel_fisico(caso,peca),"Malha refinada • pulso de 1 N com duração de 1 ms."))
        linhas,termicas = [],[]
        for nivel,n in sorted(niveis.items()):
            texto.append("<p>"+escape(caso["nome"])+" • "+nivel+" • "+str(n["elementos"])+
                " elementos • diferença de volume para o STL "+fmt(n["erro_volume"]*100)+"%.</p>")
            for face,linha in sorted(n["respostas"].items()):
                for nome,v in sorted(linha.items()):
                    if nome=="conducao":
                        termicas.append([nivel,face,format(v["condutancia_referencia_W_K"],".5g")])
                        continue
                    def valor(k):
                        return format(v[k],".5g").replace(".",",") if k in v else "—"
                    linhas.append([nivel,face,nome,valor("max_mm"),valor("normal_MPa"),
                                   valor("cisalhamento_MPa"),valor("folga_mm")])
        texto.append("<details><summary>Resultados por condição • "+escape(caso["nome"])+"</summary>"+
            "<p>Forças de 1 N, torque de 1 N·mm, pressão de 1 kPa e peso próprio em −Z. "
            "A combinação soma as duas forças transversais, torque e pressão. "
            "Tensões em módulo nos centros dos elementos. A margem é o limite informado menos o deslocamento.</p>"+
            tabela(["Malha","Apoio","Caso","Movimento (mm)","Normal (MPa)","Cisalhamento (MPa)",
                    "Margem (mm)"],linhas)+
            "<p>Condução entre extremidades, faces restantes isoladas e condutividade unitária de referência (1 W/m·K).</p>"+
            tabela(["Malha","Face","Condutância (W/K)"],termicas)+"</details>")
    return "".join(texto)


def avaliar_uso(casos,r):
    for caso in casos:
        revisoes = r["pecas"][caso["stl"]]["revisoes"]
        for c in r["plano"]["uso"]:
            nome = c["nome"]
            revisao = revisoes.get(nome,{"valores":[],"atende":False,"motivo":"Cálculo incompleto."})
            valores = revisao["valores"]
            resultado = " → ".join(f"{v:.5g} mm".replace(".",",") for v in valores)
            resultado += f' • limite {fmt(c["limite_mm"])} mm • apoio {c["apoio"]} • {c["fonte"]}'
            for campo,unidade in (("forca_N","N"),("torque_Nmm","N·mm"),("pressao_MPa","MPa"),
                                  ("gravidade_m_s2","m/s²")):
                if campo in c:
                    resultado += f' • {c[campo]} {unidade}'
            if revisao["motivo"]:
                resultado += " • "+revisao["motivo"]
            elif not revisao["atende"]:
                fracao = c["limite_mm"]/valores[-1]
                resultado += f" • O deslocamento atinge o limite a {fracao:.1%} da solicitação linear."
            caso["itens"].append(dict(nome=nome,tipo="ensaio",ok=revisao["atende"],resultado=resultado))


def varrer(stls):
    """Diagnóstico separado da entrega. A revisão e os resultados anteriores ficam intactos."""
    from laboratorio3d import campanha
    pasta = Path("resultados/varredura")
    if pasta.resolve()!=Path.cwd()/pasta:
        raise ValueError("Use a pasta de varredura local.")
    pasta.mkdir(exist_ok=True,parents=True)
    arquivo = pasta/"entrada.json"
    variantes = [dict(nome=local(p).stem,stl=str(local(p))) for p in stls]
    campanha.gravar(arquivo,dict(titulo="Varredura de sólidos",variantes=variantes,
        objetivo="Comparar as respostas sob as mesmas solicitações e localizar diferenças entre apoios.",
        origem="Geometria nominal do STL em milímetros. Simulação linear de referência do Laboratório 3D.",
        conclusao="Confira as duas discretizações antes de interpretar as diferenças.",
        acao="Revise as regiões sensíveis na montagem e compare o desenho corrigido.",
        criterios=[],pendencias=[]))
    return gerar(arquivo,diagnostico=True)


def gerar(arquivo,*,diagnostico=False):
    from laboratorio3d.interfaces import numero
    import tempfile
    entradas = {}
    def entrada(nome):
        p = local(nome)
        entradas.setdefault(str(p),assinatura(p))
        return p
    cfg = json.loads(entrada(arquivo).read_text())
    fontes = fontes_uso()
    inventario = modelos()
    for fonte in cfg.get("fontes_uso",[]):
        entrada(fonte)
    regras = cfg["criterios"]
    casos = [ler_caso(v,regras,entrada) for v in cfg["variantes"]]
    candidato = cfg.get("candidato")
    alvos = [c for c in casos if c["stl"]==candidato]
    if not casos or (candidato and len(alvos)!=1):
        raise ValueError("Identifique uma única revisão candidata.")
    pendencias = list(cfg["pendencias"])
    if not all(isinstance(cfg[k],str) and cfg[k].strip() for k in
               ("titulo","objetivo","origem","conclusao","acao")):
        raise ValueError("Complete o objetivo, origem, conclusão e ação.")
    if any(r["tipo"]=="furos" and "passagem" not in r for r in regras):
        pendencias.append("Confira a passagem dos furos em todas as camadas.")
    if not regras and not diagnostico:
        pendencias.append("Identifique os requisitos funcionais e verifique as interfaces.")
    if not alvos:
        pendencias.append("Diagnóstico para comparação entre cenários." if diagnostico else
                          "Relatório de investigação sem revisão selecionada.")
    elif not alvos[0]["e"]:
        pendencias.append("Confira a fabricação da revisão selecionada no fatiador.")
    elif alvos[0]["e"].get("aviso"):
        pendencias.append("Revise o aviso do fatiador.")
    series = []
    for ensaio in cfg.get("ensaios",[]):
        from PIL import Image
        dados = json.loads(entrada(ensaio["dados"]).read_text())
        pts = [[numero(x),numero(y)] for x,y in dados["pontos"]]
        if not pts:
            raise ValueError("Inclua os valores medidos ou calculados.")
        if dados["stl_sha256"]!=assinatura(entrada(ensaio["stl"])) or not any(
                c["stl"]==ensaio["stl"] for c in casos):
            raise ValueError("Ensaio de outra revisão.")
        caso = next(c for c in casos if c["stl"]==ensaio["stl"])
        if "dominio" in ensaio and "limites" not in ensaio:
            raise ValueError("Informe os limites da resposta ao longo do domínio.")
        if "limites" in ensaio:
            caso["itens"].append(controle_ensaio(ensaio,pts))
        series.append((ensaio,pts,caso))
    alvo = alvos[0] if alvos else None
    antes = len(alvo["itens"]) if alvo else 0
    base = verificar_reducao(casos,series,alvo,cfg.get("referencia_estrutural")) if alvo else None
    from laboratorio3d import fluxo
    pasta = Path("resultados/varredura" if diagnostico else "resultados/entrega")
    auto = fluxo.executar(casos,entrada,raiz=pasta/"fluxo" if diagnostico else fluxo.RAIZ)
    if auto["erros"]:
        pendencias.append("Retome os cálculos incompletos em resultados/fluxo/estado.json.")
    mapa = cobertura(cfg.get("funcoes",[]),casos,series,alvo,base)
    lacunas = [i["nome"] for i in alvo["itens"][antes:] if not i["ok"]] if alvo else []
    avaliar_uso(casos,auto["solidos"])
    referencias = set(inventario) - {c["stl"] for c in casos}
    montagem = fontes or referencias or cfg.get("fontes_uso")
    for caso in casos:
        itens = caso["itens"]
        if montagem and all(i["tipo"]=="dimensao" for i in itens):
            itens.append(dict(nome="Função na montagem",tipo="ensaio",ok=False,
                              resultado="Confira a interface ou o ensaio de uso além das dimensões."))
    linhas = []
    controles = []
    perfis = []
    for c in casos:
        e = c["e"]
        if e:
            perfis.append(" · ".join([*e["perfis"].values(),e["mesa"],e["versao"]]))
        linhas.append([c["nome"]," × ".join(map(fmt,c["m"].extents)),
                       fmt(round(c["m"].volume/1000,2)),
                       fmt(round(e["tempo_estimado_s"]/60,2)) if e else "—",
                       fmt(round(e["consumo_estimado_g"],2)) if e else "—",
                       e.get("aviso") or "—"])
        for i in c["itens"]:
            controles.append([c["nome"],i["nome"],resumo(i),"Atende" if i["ok"] else "Rever"])
            if not i["ok"] and c["stl"]==candidato:
                pendencias.append(i["nome"]+" • "+resumo(i))
    if len(set(perfis))>1 or len({tuple(c["e"]["arquivos_perfil"]) for c in casos if c["e"]})>1:
        pendencias.append("Perfis diferentes. Isole o efeito do perfil ao comparar os modelos.")
    extras = ""
    for ensaio,pts,caso in series:
        desenho = entrada(ensaio["ilustracao"])
        with Image.open(desenho) as im:
            if im.format!="PNG":
                raise ValueError("Use a ilustração PNG do ensaio.")
            im.verify()
        extras += "<h2>"+escape(ensaio["nome"])+"</h2>"+img(desenho.read_bytes(),ensaio["metodo"])
        if len(pts)>1:
            extras += img(figura([caso],cfg,
                                 dict(ensaio,pontos=pts)),"Interpretação do autor • "+ensaio["efeito"])
        else:
            extras += "<p>Interpretação do autor • "+escape(ensaio["efeito"])+"</p>"
        extras += tabela([ensaio["x"],ensaio["y"]],[[fmt(x),fmt(y)] for x,y in pts])
    png = figura(casos,cfg)
    status = "Diagnóstico • revisar antes de fabricar" if pendencias else "Revisão conferida nos critérios declarados"
    html = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Relatório da peça</title>
<style>
*{box-sizing:border-box}body{background:#f3f6f6;color:#163447;font:17px/1.55 system-ui,sans-serif;margin:0}
main{max-width:1080px;margin:auto;padding:clamp(15px,4vw,52px);background:white}
header{font-weight:700;letter-spacing:.12em;color:#116453;font-size:13px}
h1{line-height:1.16;font-size:clamp(26px,4vw,42px)}h2{font-size:23px;margin:32px 0 10px}
strong{display:block;background:#edf3f6;padding:18px;border-left:5px solid #156b7b}
img,table{width:100%}figure{margin:20px 0}figcaption,small{font-size:14px;color:#455c6a}
table{border-collapse:collapse;font-size:15px}th,td{padding:10px;text-align:left;border-bottom:1px solid #cfdbdf}
th{background:#103f50;color:white}.scroll{overflow:auto}details{overflow-wrap:anywhere;margin-top:22px}
@media print{body,main{padding:0;background:white}figure,tr{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}}
</style><main><header>LABORATÓRIO 3D &nbsp; / &nbsp; REVISÃO DA PEÇA</header>"""
    html += "<h1>"+escape(cfg["titulo"])+"</h1><strong>"+escape(status)+"</strong>"
    html += "<p>"+escape(cfg["objetivo"])+"</p>"
    html += comparacao_uso(casos,auto["solidos"])
    html += comparacoes(casos,base,alvo,series,auto)
    html += resultados_fisicos(casos,auto["solidos"])
    html += descobertas(auto,casos)
    if alvos:
        rotulo = "Revisão em análise"
        if any(not i["ok"] for i in alvos[0]["itens"]):
            rotulo = "Revisão incompatível com os critérios ou sem verificação suficiente"
            candidato = None
        html += "<p>"+rotulo+" · "+escape(alvos[0]["nome"])+"</p>"
    html += ("<details><summary>Interpretação e proposta do autor</summary><p>"+
             escape(cfg["conclusao"])+"</p><p>"+escape(cfg["acao"])+"</p></details>")
    html += "".join("<p>• "+escape(x)+"</p>" for x in pendencias)
    html += img(png,"Vistas do STL e cortes em escala geométrica. O gráfico usa dados digitais da peça.")
    html += "<h2>Comparação por versão</h2>"+tabela(
        ["Modelo","Dimensões (mm)","Volume (cm³)","Tempo (min)","Filamento (g)","Avisos"],linhas)
    if perfis:
        html += "<p>Tempo e material estimados pelo Bambu Studio.</p>"
        html += "".join("<small>"+escape(p)+"</small><br>" for p in dict.fromkeys(perfis))
    if mapa:
        html += "<h2>Funções verificadas no uso</h2>"+tabela(
            ["Etapa e função","Modelo","Ensaio","Resultado"],mapa)
    if controles:
        html += "<h2>O que foi conferido</h2>"+tabela(["Modelo","Requisito","Resultado","Avaliação"],controles)
    html += extras+"<h2>De onde vieram os dados</h2><p>"+escape(cfg["origem"])+"</p>"
    html += "<details><summary>Arquivos e assinaturas SHA-256</summary>"+"".join(
        "<p>"+escape(p)+" · "+s+"</p>" for p,s in entradas.items())+"</details></main></html>"
    if pasta.resolve()!=Path.cwd()/pasta:
        raise ValueError("Use resultados locais.")
    pasta.mkdir(parents=True,exist_ok=True)
    if any(assinatura(p)!=s for p,s in entradas.items()):
        raise ValueError("As entradas mudaram durante a revisão.")
    if fontes != fontes_uso() or inventario != modelos():
        raise ValueError("Os dados de uso ou modelos mudaram durante a revisão.")
    for p in inventario:
        if p not in entradas:
            entrada(p)
    with tempfile.TemporaryDirectory(dir=pasta) as d:
        for nome,dados in (("painel.png",png),("relatorio.html",html.encode())):
            tmp = Path(d)/nome
            tmp.write_bytes(dados)
            tmp.replace(pasta/nome)
            entrada(pasta/nome)
        controle = dict(fluxo=auto["etapa"] if not lacunas else "retomar",lacunas=lacunas,config=str(arquivo),candidato=candidato,pendencias=pendencias,
                        arquivos=entradas,modelos=inventario,uso_sha256=resumo_uso(fontes))
        tmp = Path(d)/"controle.json"
        tmp.write_text(json.dumps(controle,ensure_ascii=False,indent=2))
        tmp.replace(pasta/tmp.name)
    print(status,pasta/"relatorio.html",pasta/"painel.png",sep="\n")
    return controle


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    op = p.add_mutually_exclusive_group(required=True)
    op.add_argument("--varrer",nargs="+",metavar="STL")
    op.add_argument("--gerar")
    op.add_argument("--fabricar")
    op.add_argument("--conferir",action="store_true")
    a = p.parse_args()
    if a.varrer:
        if varrer(a.varrer)["fluxo"]!="concluída":
            p.error("Confira os casos incompletos no relatório da varredura.")
    elif a.gerar:
        gerar(a.gerar)
    else:
        erro = verificar(a.fabricar)
        if erro:
            p.error(erro)
        print("Conferência concluída nos critérios declarados.")

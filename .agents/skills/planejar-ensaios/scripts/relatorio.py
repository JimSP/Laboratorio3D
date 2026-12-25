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
        return {(e["x"],e["y"],tuple(e["limites"]),tuple(e.get("dominio",())),x)
                for e,pts,c in series if c is caso and e.get("tipo")=="mecanico"
                and "limites" in e for x,_ in pts}
    atuais, anteriores = condicoes(alvo),condicoes(base)
    if not atuais or atuais != anteriores:
        alvo["itens"].append(dict(nome="Efeito mecânico da redução",tipo="ensaio",ok=False,
            resultado="Compare com "+base["nome"]+" sob as mesmas cargas e limites de uso."))


def gerar(arquivo):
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
    if not regras:
        pendencias.append("Identifique os requisitos funcionais e verifique as interfaces.")
    if not alvos:
        pendencias.append("Relatório de investigação sem revisão selecionada.")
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
    if alvos:
        verificar_reducao(casos,series,alvos[0],cfg.get("referencia_estrutural"))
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
    if len(set(perfis))>1:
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
                                 dict(ensaio,pontos=pts)),ensaio["efeito"])
        else:
            extras += "<p>"+escape(ensaio["efeito"])+"</p>"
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
    html += "<p>"+escape(cfg["objetivo"])+"</p><h2>O que mudou</h2><p>"+escape(cfg["conclusao"])+"</p>"
    if alvos:
        rotulo = "Revisão em análise"
        if any(not i["ok"] for i in alvos[0]["itens"]):
            rotulo = "Revisão incompatível com os critérios ou sem verificação suficiente"
            candidato = None
        html += "<p>"+rotulo+" · "+escape(alvos[0]["nome"])+"</p>"
    html += "<p>"+escape(cfg["acao"])+"</p>"+"".join("<p>• "+escape(x)+"</p>" for x in pendencias)
    html += img(png,"Vistas do STL e cortes em escala geométrica. O gráfico usa dados digitais da peça.")
    html += "<h2>Comparação por versão</h2>"+tabela(
        ["Modelo","Dimensões (mm)","Volume (cm³)","Tempo (min)","Filamento (g)","Avisos"],linhas)
    if perfis:
        html += "<p>Tempo e material estimados pelo Bambu Studio.</p>"
        html += "".join("<small>"+escape(p)+"</small><br>" for p in dict.fromkeys(perfis))
    if controles:
        html += "<h2>O que foi conferido</h2>"+tabela(["Modelo","Requisito","Resultado","Avaliação"],controles)
    html += extras+"<h2>De onde vieram os dados</h2><p>"+escape(cfg["origem"])+"</p>"
    html += "<details><summary>Arquivos e assinaturas SHA-256</summary>"+"".join(
        "<p>"+escape(p)+" · "+s+"</p>" for p,s in entradas.items())+"</details></main></html>"
    pasta = Path("resultados/entrega")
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
        controle = dict(config=str(arquivo),candidato=candidato,pendencias=pendencias,
                        arquivos=entradas,modelos=inventario,uso_sha256=resumo_uso(fontes))
        tmp = Path(d)/"controle.json"
        tmp.write_text(json.dumps(controle,ensure_ascii=False,indent=2))
        tmp.replace(pasta/tmp.name)
    print(status,pasta/"relatorio.html",pasta/"painel.png",sep="\n")
    return controle


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    op = p.add_mutually_exclusive_group(required=True)
    op.add_argument("--gerar")
    op.add_argument("--fabricar")
    op.add_argument("--conferir",action="store_true")
    a = p.parse_args()
    if a.gerar:
        gerar(a.gerar)
    else:
        erro = verificar(a.fabricar)
        if erro:
            p.error(erro)
        print("Conferência concluída nos critérios declarados.")

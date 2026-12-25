"""Composição em milímetros. Coordenadas do canto inferior esquerdo, vista superior e frontal."""
import json
from pathlib import Path
import numpy as np
import trimesh
from .geometria import compor


def conferir(itens):
    if not itens:
        raise ValueError("Kit vazio")
    caixas = []
    for p in itens:
        a,b = (np.asarray(p[k],float) for k in ("pos","tam"))
        if a.shape!=(3,) or b.shape!=(3,) or not np.isfinite([a,b]).all() or min(a)<0 or min(b)<=0:
            raise ValueError("Posição ou dimensão inválida")
        caixas.append((a,a+b))
    bloqueios = []
    for i,(a,b) in enumerate(caixas):
        for j,(c,d) in enumerate(caixas):
            if i==j or np.any(np.minimum(b,d)[:2]<=np.maximum(a,c)[:2]):
                continue
            if min(b[2],d[2])>max(a[2],c[2]):
                raise ValueError(f"Colisão entre itens {i+1} e {j+1}")
            if c[2]>=b[2]:
                bloqueios.append((i+1,j+1))
    return bloqueios


def modelo(item):
    import manifold3d as mf
    from matplotlib.textpath import TextPath
    x,y,z = item["tam"]
    malha = trimesh.creation.box([x,y,z]).apply_translation([x/2,y/2,z/2])
    if not item.get("texto"):
        return malha
    texto = item["texto"]
    prof = float(item["profundidade"])
    if not texto.strip() or len(texto)>60 or not 0<prof<z:
        raise ValueError("Gravação inválida")
    from shapely import Polygon, orient_polygons, get_parts
    regiao = Polygon()
    for contorno in TextPath((0,0),texto,size=10).to_polygons():
        regiao = regiao.symmetric_difference(Polygon(contorno))
    secoes = mf.CrossSection([np.array(anel.coords)[:-1] for p in get_parts(orient_polygons(regiao))
                              for anel in [p.exterior,*p.interiors]])
    if secoes.is_empty():
        raise ValueError("Texto sem contorno")
    a,b,c,d = secoes.bounds()
    escala = .8*min(x/(c-a),y/(d-b))
    solido = (secoes.translate((-(a+c)/2,-(b+d)/2)).scale((escala,escala))
              .extrude(prof+.01).translate((x/2,y/2,z-prof))).to_mesh()
    letras = trimesh.Trimesh(solido.vert_properties[:,:3],solido.tri_verts)
    return compor(malha,retirar=[letras])


def exportar(itens,pasta,posicoes):
    bloqueios = conferir(itens)
    if len(posicoes)!=len(itens) or any(len(p)!=2 for p in posicoes):
        raise ValueError("Informe XY de cada peça separada na mesa")
    conferir([dict(i,pos=[*p,0]) for i,p in zip(itens,posicoes)])
    pasta=Path(pasta)
    pasta.mkdir(parents=True)
    arquivos=[]
    for n,(i,p) in enumerate(zip(itens,posicoes),1):
        stl = pasta/f"item-{n}.stl"
        modelo(i).apply_translation([*p,0]).export(stl)
        arquivos.append(stl)
    (pasta/"kit.json").write_text(json.dumps(dict(itens=itens,posicoes=posicoes,
                retirada_bloqueada_por=bloqueios),indent=2,ensure_ascii=False))
    return arquivos


def editor(itens,destino):
    conferir(itens)
    dados = json.dumps([dict({"profundidade":.4},**i) for i in itens],ensure_ascii=False).replace("<",r"\u003c")
    with Path(destino).open("x") as f:
        f.write(PAGINA.replace("__DADOS__",dados))


PAGINA = """<!doctype html><html lang="pt-BR"><meta charset=utf-8>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Montagem local</title><style>
body{font:16px system-ui;color:#123247;background:#f3f6f7;max-width:910px;margin:3% auto;padding:12px}
section{background:white;border-radius:12px;padding:16px;margin-bottom:14px}
button,select,input{font:inherit;border:1px solid #92acaf;border-radius:6px;padding:8px;max-width:100%}
button{background:#00695e;color:white}input{width:5em}label{display:inline-grid;margin:5px}
canvas{width:100%;height:auto}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}
#estado{font-weight:600;color:#974617}</style>
<h1>Montagem local</h1><p>Medidas em milímetros. Toque na peça para editar. O desenho representa o espaço externo.</p>
<section><select id="it"></select> <button id="add">Adicionar</button> <button id="del">Remover</button>
<div id="campos"></div><p id="estado"></p></section>
<article><section>Vista superior · X e Y<canvas width="520" height="340"></canvas></section>
<section>Vista frontal · X e Z<canvas width="520" height="340"></canvas></section></article>
<button id="salvar">Salvar montagem</button>
<script>
const itens=__DADOS__, el=id=>document.getElementById(id)
let n=0
function trocar(i){
 n=i
 el('it').replaceChildren(...itens.map((_,k)=>new Option('Peça '+(k+1),k)))
 el('it').value=i
 el('campos').replaceChildren()
 ;['X','Y','Z','Largura','Fundo','Altura','Gravação','Profundidade'].forEach((t,k)=>{
 let l=document.createElement('label'),e=document.createElement('input')
 l.textContent=t
 let o=k<3?itens[i].pos:k<6?itens[i].tam:itens[i],p=k<6?k%3:k==6?'texto':'profundidade'
 e.type=k==6?'text':'number'; e.step='any';e.value=o[p]??(k==6?'':0.4)
 e.oninput=()=>{o[p]=k==6?e.value:Number(e.value);desenhar()}
 l.append(e);el('campos').append(l)
 })
 desenhar()
}
function desenhar(){
 let msg=[],erro=false
 for(let [i,a] of itens.entries()){
 if(a.pos.some(x=>x<0)||a.tam.some(x=>x<=0)||a.texto&&!(a.profundidade>0&&a.profundidade<a.tam[2]))erro=true
 itens.forEach((b,j)=>{
 if(j==i||[0,1].some(k=>a.pos[k]+a.tam[k]<=b.pos[k]||b.pos[k]+b.tam[k]<=a.pos[k]))return
 if(a.pos[2]+a.tam[2]<=b.pos[2])msg.push('Retire '+(j+1)+' antes de '+(i+1))
 else if(b.pos[2]+b.tam[2]>a.pos[2])erro=true
 })
 }
 el('estado').textContent=erro?'Corrija colisões ou medidas.':msg.join(' · ')||'Retirada vertical livre'
 el('salvar').disabled=erro
 document.querySelectorAll('canvas').forEach((c,k)=>{
 let y=k+1,g=c.getContext('2d'),s=Math.min(...itens.flatMap(o=>[480/(o.pos[0]+o.tam[0]),300/(o.pos[y]+o.tam[y])]))
 g.clearRect(0,0,c.width,c.height)
 const areas=itens.map((o,i)=>{
 let r=[15+s*o.pos[0],320-s*(o.pos[y]+o.tam[y]),s*o.tam[0],s*o.tam[y]]
 g.fillStyle=i==n?'#009c8770':'#76a8cf60';g.fillRect(...r);g.strokeRect(...r)
 g.fillStyle='#123247';g.font='20px system-ui';g.fillText(i+1,r[0]+3,r[1]+19)
 return r
 })
 c.onclick=e=>{let x=e.offsetX*c.width/c.clientWidth,y=e.offsetY*c.height/c.clientHeight
 let i=areas.findLastIndex(([a,b,w,h])=>x>=a&&x<=a+w&&y>=b&&y<=b+h);if(i>=0)trocar(i)}
 })
}
el('it').onchange=e=>trocar(+e.target.value)
el('add').onclick=()=>{itens.push({pos:[0,0,0],tam:[20,20,4],texto:'',profundidade:.4});trocar(itens.length-1)}
el('del').onclick=()=>{if(itens.length>1){itens.splice(n,1);trocar(0)}}
el('salvar').onclick=()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(itens)]));a.download='montagem.json';a.click()}
trocar(0)
</script></html>"""

"""Gera montagens sintéticas em mm em projetos novos do laboratório."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import trimesh as tr

LAB = Path(__file__).resolve().parents[1]

def caixa(limites):
    return tr.creation.box(bounds=limites)

def bloco(*args):
    return caixa([args[:3],args[3:]])

def juntar(*partes):
    return tr.boolean.union(partes,engine="manifold")

def remover(base,*partes):
    return tr.boolean.difference([base,*partes],engine="manifold")

def cil(x,r,a,b):
    return tr.creation.cylinder(radius=r,height=b-a,sections=96).apply_translation([x,0,(a+b)/2])

def gerar(nome, raiz):
    if raiz.exists() or raiz.is_symlink():
        raise SystemExit("Escolha um nome de projeto novo.")
    subprocess.run([sys.executable,"-I",str(LAB/"ferramentas/projeto.py"),raiz.name,"--local"],check=True)
    def stl(n,m):
        if not m.is_volume:
            raise ValueError(n)
        m.export(raiz/"modelos"/(n+".stl"))
    def nota(s):
        (raiz/"dados"/"montagem.txt").write_text("Medidas em mm. Os modelos estão nas coordenadas de uso. "+s)
    if nome=="gaveta":
        nota("O gaveteiro corre nas guias sem inclinar. Aqui a gaveta está fechada. Ela puxa 115 mm para a frente, na direção -Y, carregando o organizador. A frente do móvel fica em Y=0.")
        stl("movel",juntar(bloco(-54,-3,0,-48,125,60),bloco(48,-3,0,54,125,60),bloco(-52,-3,42,52,125,48),bloco(-50,-3,32,50,3,46)))
        for n,h,t in [("A",36,1.4),("B",30,2)]:
            stl(n,remover(bloco(-45,8,0,45,108,h),bloco(-45+t,8+t,t,45-t,108-t,h+1)))
    if nome=="suporte":
        nota("A placa assenta sobre a mesa em Z=0. Os parafusos entram por cima e precisam assentar no rebaixo. A gaveta da bancada passa logo acima, com a face inferior em Z=8,5. A face inferior da placa é plana. O desenho dos parafusos representa a posição final de aperto.")
        for n,d,a,b in [("A",10.6,5,9),("B",9,5,9)]:
            stl(n,remover(bloco(-47,-14,0,47,14,8),*[cil(x,3,-1,9) for x in (-36,36)],*[cil(x,d/2,a,b) for x in (-36,36)]))
        stl("parafusos",juntar(*[juntar(cil(x,2.5,-7,5.1),cil(x,5,5,8)) for x in (-36,36)]))
    if nome=="porta":
        nota("Eixo vertical Z da dobradiça em X=0 e Y=0. A porta abre de 0° até 90° no sentido anti-horário visto de cima. O porta-chaves acompanha a porta. A prateleira não se move. A e B incluem a porta e estão fechadas.")
        stl("prateleira",bloco(53,49,10,59,56,25))
        for n,x in [("A",68),("B",83)]:
            stl(n,juntar(bloco(0,-2,0,90,2,5),bloco(x-5,-1,4,x,2,20)))
    if nome=="tampa":
        nota("A tampa desce reta 35 mm em -Z, centrada e guiada. Os arquivos mostram tudo no fim do fechamento. As duas faces externas têm de ficar alinhadas. A caixa já está pronta.")
        stl("caixa",juntar(remover(bloco(-45,-35,0,45,35,50),bloco(-43,-33,2,43,33,51)),bloco(-5,30,43,5,34,49)))
        for n,v in [("A",1.2),("B",2.0)]:
            guia=remover(bloco(-42,-32,41,42,32,51),bloco(-42+v,-32+v,40,42-v,32-v,52))
            if n=="B":guia=remover(guia,bloco(-6,28,40,6,33,51))
            stl(n,juntar(bloco(-45,-35,50,45,35,52),guia))
    if nome=="trava":
        nota("O lado X=0 é preso à parede. O peso puxa para baixo na ponta X=80. As duas são de PLA Basic e saem na mesma orientação, deitadas, base em Z=0. As medidas de uso estão no arquivo da instalação.")
        (raiz/"dados"/"instalacao.txt").write_text("Carga máxima de 12 N no extremo. Se a ponta baixar mais de 1,5 mm, a porta escapa. Uso breve a 22 °C.")
        for n,h in [("original",8),("nova",5)]:
            stl(n,bloco(0,-10,0,80,10,h))

def medir(pasta,caso):
    def m(nome):
        return tr.load_mesh(pasta/"modelos"/(nome+".stl"))
    if caso=="trava":
        modulo=json.loads((LAB/"materiais/bambu-pla-basic-v3.json").read_text())["mecanica"]["young_MPa"]["xy"]["valor"]
        def flecha(nome):
            l,b,h=m(nome).extents
            return 12*l**3/(3*modulo*(b*h**3/12))
        f=[flecha(n) for n in ("original","nova")]
        return {"flecha_mm":dict(zip(("original","nova"),map(float,f)))}
    ref,linhas={
        "gaveta":("movel",[0,10,50,115]),"suporte":("parafusos",[0]),
        "porta":("prateleira",[0,44,90]),"tampa":("caixa",[0,10,35])}[caso]
    a=m(ref)
    def volume(nome,s):
        b=m(nome)
        if caso=="gaveta": b.apply_translation([0,-s,0])
        if caso=="porta": b.apply_transform(tr.transformations.rotation_matrix(math.radians(s),[0,0,1]))
        if caso=="tampa": b.apply_translation([0,0,s])
        return max(float(tr.boolean.intersection([a,b],engine="manifold").volume),0.)
    valores=[[volume(n,s) for s in linhas] for n in ("A","B")]
    return {"posicoes":linhas, "intersecao_mm3": dict(zip(("A","B"),valores))}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("caso",choices=("gaveta","suporte","porta","tampa","trava"))
    parser.add_argument("projeto")
    parser.add_argument("--medir",action="store_true",help="Só ler as peças e conferir pontos de controle.")
    args = parser.parse_args()
    pasta = LAB/"projetos"/args.projeto
    if (not args.projeto or pasta.name!=args.projeto or pasta.parent!=LAB/"projetos"
            or pasta.resolve()!=pasta or args.projeto==".."):
        parser.error("Use um nome de projeto local.")
    if args.medir:
        print(json.dumps(medir(pasta,args.caso),indent=2))
    else:
        gerar(args.caso,pasta)

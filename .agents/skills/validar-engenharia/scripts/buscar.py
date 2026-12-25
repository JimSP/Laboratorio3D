"""Pesquisa local em fichas e textos científicos do laboratório, sem enviar a consulta."""
import argparse
from pathlib import Path
import re
import unicodedata

from lxml import etree

BASE = Path(__file__).resolve().parents[1] / "references"
TEMAS = {
    "M01": "parametrico openscad bosl2 cadquery build123d step articulacao referencias montagem",
    "M02": "silhueta contorno vista fotografia foto escala reproducao imagem",
    "M03": "fechamento aberturas apoio pontas camada cobertura teto canal ancoragem",
    "M04": "singularidade pico concentracao tensao contato vinculo reacao",
    "M05": "cofr momento coeficientes referencia aerodinamico openfoam arrasto",

    "G01":"barra retangular maciça eixo fraco seção orientação",
    "G02":"nervura longitudinal raiz reforço engaste ponta cede apoio",
    "G03":"perfil i mesas viga alma flambagem",
    "G04":"canal U aberta abas excentricidade",
    "G05":"caixa fechada tubo retangular giro torção",
    "G06":"tubo circular anel eixo bucha torção",
    "G07":"cantoneira L filete raio entalhe canto trinca",
    "G08":"mão francesa triangular esquadro suporte",
    "G09":"diagonais X cruzeta contraventamento cruzamento",
    "G10":"treliça triangular sanduíche peles núcleo",
    "G11":"multicelular divisória alma central painel pele",
    "G12":"janela pega alça abertura furo cantos arredondados",

    "F1": "quebra quebrar descola delaminacao interface fratura camadas",
    "F2": "relaxacao deformacao fluencia tempo carga calor temperatura mola pressao",
    "F3": "ponte pontes teto canal duto vao cair suporte alca flecha",
    "F4": "interferencia tolerancia geometria encaixe encaixa folga atrito montagem trava apertado tampa deslizar",
    "F5": "bambu basic modulo densidade propriedade fabricante",
    "F6": "demora demorado rapido economizar reduzir tempo leve massa gasto gramas filamento preenchimento velocidade infill fatiamento",
    "F8": "engaste balanco flexao rigidez flecha nervura dobra dobrar apoio pressao deformacao espessura fragilidade",
    "F7": "tracao resistencia resistente padrao preenchimento infill aguenta peso carga",
    "A3": "viscosidade viscoso viscosa separacao transicao aerodinamica estol incidencia arrasto reynolds",
    "A9": "turbulencia turbulento escoamento arrasto sustentacao vento transicao reynolds",
    "A8": "equilibrio centro gravidade voo planador estabilidade estavel cg",
    "N1": "malha convergencia gci refinamento",
    "N4": "experimento variaveis interacao fatores incerteza",
}


def termos(texto):
    s = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return set(re.findall(r"[a-z0-9]{2,}", s)) - set(
        "um com da do de no na em por ao as os que para uma ou como quero este sem minha mais isso".split())


def artigos():
    for arquivo in sorted((BASE/"artigos").glob("*.xml")):
        raiz = etree.parse(arquivo, etree.XMLParser(no_network=True, resolve_entities=False))
        yield arquivo.stem, raiz.getroot()


def secoes(raiz):
    for n, sec in enumerate(raiz.findall("body/sec"), 1):
        yield n, sec.findtext("title"), " ".join("".join(sec.itertext()).split())


def buscar(consulta):
    palavras = termos(consulta)
    fichas = {}
    fontes = [BASE/"biblioteca.md",BASE.parents[1]/"geometria-3d/references/formas.md"]
    for ficha in ("\n".join(p.read_text() for p in fontes)).split("\n### ")[1:]:
        codigo = ficha.split()[0]
        fichas[codigo] = ficha.split("\n## ")[0].strip()
    locais = dict(artigos())
    resultados = []
    for codigo, ficha in fichas.items():
        pontos = 5*len(palavras & termos(TEMAS.get(codigo, "")))
        pontos += 3*len(palavras & termos(ficha.splitlines()[0])) + len(palavras & termos(ficha))
        if codigo.lower() in palavras:
            pontos += 100
        acesso = "Ficha e links. Verifique o nível de leitura."
        if codigo in locais:
            hits = [(len(palavras & termos(t)), n, nome) for n, nome, t in secoes(locais[codigo])]
            pontos += max(h[0] for h in hits)
            acesso = "Texto local " + codigo + " | " + " | ".join(f"{n} — {nome.split('. ', 1)[-1]}" for _, n, nome in hits)
        if pontos:
            resultados.append((pontos, ficha, acesso))
    return [f"{f}\n{a}" for _, f, a in sorted(resultados, reverse=True)[:4]]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("consulta", nargs="+")
    p.add_argument("--secao", type=int, help="Número da seção de um artigo local")
    p.add_argument("--inicio", type=int, default=0, help="Posição no texto da seção")
    a = p.parse_args()
    if a.secao is None:
        print("\n\n".join(buscar(" ".join(a.consulta))) or
              "Sem ficha correspondente. Pesquise uma fonte primária externa.")
    else:
        codigo = " ".join(a.consulta).upper()
        raiz = dict(artigos()).get(codigo)
        if raiz is None or a.inicio < 0 or not 1 <= a.secao <= len(raiz.findall("body/sec")):
            p.error("Confira o ID local, a seção e o início.")
        _, nome, texto = list(secoes(raiz))[a.secao-1]
        print(raiz.findtext("titulo"), "https://doi.org/"+raiz.get("doi"), nome, sep="\n")
        print(texto[a.inicio:a.inicio+4000])
        if len(texto) > a.inicio+4000:
            print("Continua com --inicio", a.inicio+4000)

"""Consultas unitárias de referência. Nenhuma chamada de rede ao abrir ou calcular um orçamento."""
import argparse
from datetime import date
from decimal import Decimal
import json
import os
import re
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from lxml import html
from precificar import ler, numero

CORREIOS = "https://www2.correios.com.br/sistemas/precosPrazos/"
ANEEL = "https://dadosabertos.aneel.gov.br/api/3/action/datastore_search"
ML = "https://api.mercadolibre.com/sites/MLB/listing_prices"


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def requisitar(url, campos=None, token=None):
    dados = urlencode(campos).encode() if campos else None
    req = Request(url, data=dados)
    if token:
        req.add_unredirected_header("Authorization","Bearer "+token)
    with build_opener(SemRedirecionamento()).open(req,timeout=20) as r:
        return r.read(2_000_000)


def energia(d, hoje, obter):
    grupo = d["grupo"]
    classe = {"B1":"Residencial","B3":"Não se aplica"}[grupo]
    filtros = dict(SigAgente=d["distribuidora"], DscSubGrupo=grupo,
                   DscModalidadeTarifaria="Convencional", DscClasse=classe, DscSubClasse=classe,
                   DscBaseTarifaria="Tarifa de Aplicação", DscUnidadeTerciaria="MWh",
                   DscDetalhe="Não se aplica", NomPostoTarifario="Não se aplica",
                   SigAgenteAcessante="Não se aplica")
    url = ANEEL+"?"+urlencode(dict(resource_id="fcf2906c-7c32-4b9b-a637-054e7a5234f4",
                                  filters=json.dumps(filtros,ensure_ascii=False),limit=100,
                                  sort="DatInicioVigencia desc"))
    resposta = json.loads(obter(url))
    if resposta["success"] is not True:
        raise ValueError
    registro, = (r for r in resposta["result"]["records"]
                 if all(r[k]==v for k,v in filtros.items()) and
                 date.fromisoformat(r["DatInicioVigencia"]) <= hoje <= date.fromisoformat(r["DatFimVigencia"]))
    kwh = sum(numero(str(registro[k]).replace(",",".")) for k in ("VlrTE","VlrTUSD"))/1000
    return dict(fonte=ANEEL, local=d["distribuidora"], grupo=grupo,
                fim=registro["DatFimVigencia"], reais_kwh=str(kwh),
                limite="TE e TUSD sem tributos, bandeiras e encargos adicionais")


def frete(d, hoje, obter):
    ceps = [d[k] for k in ("origem","destino")]
    if not all(re.fullmatch("[0-9]{8}",c) and c!="00000000" for c in ceps):
        raise ValueError
    medidas = {k:d[k.lower()] for k in ("Comprimento","Largura","Altura")}
    if not all(type(v) is int and v>0 for v in [*medidas.values(),d["gramas"]]):
        raise ValueError
    def pagina(dados):
        return html.fromstring(dados,parser=html.HTMLParser(encoding="iso-8859-1",no_network=True))
    formulario = pagina(obter(CORREIOS))
    campos = {i.get("name"):i.get("value","") for i in formulario.xpath('//input[@name and not(@type="checkbox")]')}
    faixas = [v for v in formulario.xpath('//select[@name="peso"]//option/@value')
              if re.fullmatch(r"\d+(\.\d+)?",v) and Decimal(v)*1000>=d["gramas"]]
    if not campos.get("data"):
        raise ValueError
    campos.update(medidas,cepOrigem=ceps[0][:5]+"-"+ceps[0][5:],cepDestino=ceps[1][:5]+"-"+ceps[1][5:],
                  peso=min(faixas,key=Decimal),servico="04014",compararServico="on",
                  Formato="1",embalagem1="outraEmbalagem1")
    tabela = pagina(obter(CORREIOS+"prazos.cfm",campos))
    linhas = [[" ".join(t.text_content().split()) for t in l.xpath("./th|./td")] for l in tabela.xpath("//tr")]
    def linha(rotulo):
        r, = (l for l in linhas if l and l[0].startswith(rotulo))
        return r
    if [v.replace("-","") for v in linha("CEP")[1:]]!=ceps:
        raise ValueError
    servicos, = (l for l in linhas if "PAC" in l and "SEDEX" in l)
    total = linha("Valor total")
    if len(total)!=len(servicos):
        raise ValueError
    precos = {}
    for k in ("PAC","SEDEX"):
        texto = total[servicos.index(k)]
        if re.fullmatch(r"R\$ [0-9.]+,\d{2}",texto):
            v = numero(texto[3:].replace(".","").replace(",","."))
            if v>0:
                precos[k]=str(v)
    if not precos:
        raise ValueError
    return dict(fonte=CORREIOS, local=linha("Cidade / UF")[1:], postagem=campos["data"],
                faixa_kg=campos["peso"], reais=precos)


def tarifas(d, hoje, obter):
    token = os.environ.get("ML_ACCESS_TOKEN")
    if not token:
        raise ValueError
    if not re.fullmatch("MLB[0-9]+",d["categoria"]) or not numero(d["preco"]):
        raise ValueError
    params = dict(category_id=d["categoria"],price=str(numero(d["preco"])),currency_id="BRL",
                  listing_type_id=d["plano"],shipping_mode="me2",logistic_type=d["logistica"])
    if "peso_tarifavel_g" in d:
        params["billable_weight"]=int(numero(d["peso_tarifavel_g"]))
    dados = json.loads(obter(ML+"?"+urlencode(params),token=token),parse_float=Decimal)
    possibilidades = dados if isinstance(dados,list) else [dados]
    r, = (v for v in possibilidades if v["listing_type_id"] == d["plano"] and v["currency_id"]=="BRL")
    return dict(fonte=ML,local="Brasil",categoria=d["categoria"],plano=d["plano"],
                logistica=d["logistica"],preco=params["price"],
                venda_reais=str(numero(r["sale_fee_amount"])),anuncio_reais=str(numero(r["listing_fee_amount"])))


FONTES = {"energia":energia,"frete":frete,"tarifas":tarifas}


def consultar(fonte, dados, hoje=None, obter=requisitar):
    dia = hoje or date.today()
    try:
        r = FONTES[fonte](dados,dia,obter)
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,html.etree.Error):
        raise ValueError(f"Consulta de {fonte} indisponível. Confira dados, acesso e vigência. Nenhum valor aplicado.") from None
    return dict(r,data=dia.isoformat())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fonte",choices=FONTES)
    p.add_argument("entrada",type=Path)
    a=p.parse_args()
    try:
        print(json.dumps(consultar(a.fonte,ler(a.entrada)),ensure_ascii=False))
    except ValueError as exc:
        p.error(str(exc))

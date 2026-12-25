"""Cotação MLB e conciliação por pedido. Valores monetários de saída em centavos."""
from datetime import date
from decimal import Decimal
import json
import re
import threading
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from fontes import requisitar
from precificar import centavos, inteiro, orcar

API = "https://api.mercadolibre.com"
TRAVA = threading.Lock()


class Sessao:
    """O provedor local autorizado lê e grava de forma atômica fora do projeto."""
    def __init__(self, ler, salvar, transporte=requisitar):
        self.ler, self.salvar, self.transporte = ler,salvar,transporte

    def acesso(self, recusado=None):
        with TRAVA:
            c = self.ler()
            if float(c["expires"])>time.time()+60 and c["access_token"]!=recusado:
                return c
            campos = dict(grant_type="refresh_token",client_id=c["client_id"],
                          client_secret=c["client_secret"],refresh_token=c["refresh_token"])
            resposta = json.loads(self.transporte(API+"/oauth/token",campos))
            if (str(c["user_id"])!=str(resposta["user_id"]) or not resposta["refresh_token"]
                    or not resposta["access_token"] or inteiro(resposta["expires_in"])<=60):
                raise ValueError("Renovação incompatível com a conta")
            nova = dict(c,access_token=resposta["access_token"],refresh_token=resposta["refresh_token"],
                        expires=time.time()+int(resposta["expires_in"]))
            self.salvar(nova)
            return nova

    def consultar(self,caminho,params,usuario):
        url = API+caminho+"?"+urlencode(params)
        conta = self.acesso()
        for tentativa in range(2):
            if str(conta["user_id"])!=usuario:
                raise ValueError("Conta alterada")
            try:
                return json.loads(self.transporte(url,token=conta["access_token"]),parse_float=Decimal)
            except HTTPError as e:
                if e.code!=401 or tentativa:
                    raise ValueError("Cotação indisponível") from None
                conta = self.acesso(conta["access_token"])


def cotar(sessao, pedido):
    usuario = str(sessao.acesso()["user_id"])
    if (not usuario.isdigit() or not re.fullmatch(r"MLB[0-9]+",pedido["categoria"])
            or not re.fullmatch(r"[0-9]{8}",pedido["origem"])):
        raise ValueError("Dados da cotação inválidos")
    a,l,c,g = (inteiro(pedido[k]) for k in ("altura","largura","comprimento","gramas"))
    preco = centavos(pedido["preco"])
    if preco<=0:
        raise ValueError("Preço de venda ausente")
    reais = f"{preco//100}.{preco%100:02d}"
    plano, logistica = pedido["plano"],pedido["logistica"]
    opcoes = dict(dimensions=f"{a}x{l}x{c},{g}",item_price=reais,listing_type_id=plano,mode="me2",
                  logistic_type=logistica,condition="new",free_shipping="true",verbose="true",
                  zip_code=pedido["origem"])
    entrega = sessao.consultar(f"/users/{usuario}/shipping_options/free",opcoes,usuario)["coverage"]["all_country"]
    parametros = dict(category_id=pedido["categoria"],price=reais,currency_id="BRL",listing_type_id=plano,
                      shipping_mode="me2",logistic_type=logistica)
    if "billable_weight" in entrega:
        parametros["billable_weight"] = inteiro(entrega["billable_weight"])
    dados = sessao.consultar("/sites/MLB/listing_prices",parametros,usuario)
    taxas, = (d for d in (dados if isinstance(dados,list) else [dados]) if d["listing_type_id"]==plano)
    if taxas["currency_id"]!="BRL" or entrega["currency_id"]!="BRL":
        raise ValueError("Moeda inesperada")
    return dict(data=date.today().isoformat(),canal="MLB",preco=preco,plano=plano,logistica=logistica,
                categoria=pedido["categoria"],frete=centavos(entrega["list_cost"]),
                comissao=centavos(taxas["sale_fee_amount"]),anuncio=centavos(taxas["listing_fee_amount"]))


def conciliar(dados,estimativa,canal,cotacao,extrato,*,data_venda=None):
    """Um lançamento em BRL, frete grátis ao comprador. Extrato em centavos."""
    if (cotacao["data"]!=(data_venda or date.today()).isoformat() or
            any(extrato[k]!=cotacao[k] for k in ("preco","canal","plano","categoria","logistica")) or
            extrato["moeda"]!="BRL" or extrato["canal"]!=canal):
        raise ValueError("Cotação fora da vigência ou venda incompatível")
    if not all(type(extrato[k]) is int for k in ("preco","recebido","retido","ajustes")):
        raise ValueError("Extrato em centavos")
    valor = cotacao["preco"]
    orc = orcar(dados,estimativa,0,Decimal(valor)/100)
    c = orc["canais"][canal]
    v = c["venda"]
    if v is None:
        raise ValueError("Preço fora da faixa")
    previsto = valor-cotacao["comissao"]-cotacao["anuncio"]-cotacao["frete"]-extrato["retido"]+extrato["ajustes"]
    # O extrato já descontou frete e tarifas. Despesas restantes são externas ao repasse.
    custo = orc["producao"]["producao"]+sum(c["pedido"].values())-c["pedido"]["frete"]
    return dict(repasse_previsto=previsto,diferenca=extrato["recebido"]-previsto,
                saldo_antes_de_outros_encargos=extrato["recebido"]-custo,
                lucro_do_orcamento=v["lucro"])

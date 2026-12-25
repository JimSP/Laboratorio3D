---
name: precificacao-3d
description: Investigar custo de fabricação, desperdício, prazo de máquina, preço por pedido ou lote, margem, frete, taxas, lucro e conciliação de repasses. Comparar alternativas e canais de venda.
---

# Precificação de impressão 3D

Comece pela unidade vendável e pela decisão econômica. Reaproveite consumo, duração e rendimento da revisão correta de $fatiamento-fdm. Compare custo incremental e total. Varie o fator que domina a diferença e os degraus de tarifa, quantidade ou frete que possam inverter a escolha. Quando a economia alterar a peça, retorne a $planejar-ensaios com a mudança funcional a verificar. Entregue **parcela determinante → valor por unidade e pedido → ponto de mudança → proposta**.

Monte a entrada para o usuário. Aproveite registros locais, recibos e estimativas compatíveis. Pergunte pelo que falta em termos de compra ou venda, um dado por vez. Se só conhece o valor do rolo e a quantidade usada, apresente o custo parcial do plástico e explique o que falta. Converta centavos para reais na resposta e mantenha o JSON interno. Para custos reais use os preços e as condições do pedido.

Copie o [exemplo fictício](assets/exemplo.json) para um novo arquivo em dados/ e substitua os valores. Registre fonte, data e abrangência das tarifas, frete e tributos no projeto. Valores em reais, tempos nas unidades dos campos e percentuais em pontos percentuais. Use ponto decimal no JSON. O programa imprime os valores monetários em **centavos**.

```sh
./python-lab .agents/skills/precificacao-3d/scripts/precificar.py dados/custos.json --estimativa resultados/fatia-01/estimativa.json --preco 250 --lucro 24.38
```

- O arquivo de $fatiamento-fdm substitui gramas e segundos do lote. Informe o número de kits vendáveis em unidades. O cálculo considera um preço por kg e um kit por pedido. Confirme a composição antes de usar lotes mistos.
- Escolha maquina_h ou compra, residual e vida_h. Use watts ou kwh do lote. Contabilize energia e manutenção uma única vez, conferindo a composição da hora de máquina. A provisão de reimpressão incide sobre material, máquina, manutenção e energia. O trabalho ativo e os insumos são por kit. Impressão e estrutura são rateadas para cima ao centavo.
- Para cada canal, sobrescreva em pedido somente os valores que mudam. Use anuncios ou anuncios_pct. Informe faixas crescentes com de e ate inclusivos. Só a última pode omitir ate. Cada faixa possui comissao_pct e pode incluir comissao_minima, fixa e tarifa_pct. A retenção abate o tributo provisionado uma vez.
- O cálculo arredonda cada cobrança ao centavo. A busca verifica a menor venda dentro das faixas que alcança o lucro solicitado em reais. Resultado nulo indica que nenhuma faixa aplicável foi encontrada. Confira a venda, a meta e o equilíbrio separadamente.

O exemplo retorna custo de R$ 225,62 na venda de R$ 250 e equilíbrio em R$ 218,74 sem usar uma estimativa externa. A consulta a serviços comerciais e a validade das tarifas dependem de fontes externas.

## Atualização de custos

Quando necessário e autorizado, use [fontes.py](scripts/fontes.py) com o nome da consulta e um arquivo local de entradas. Cada consulta é separada. Confira data, localidade e correspondência da resposta antes de incorporar qualquer valor. Dados pessoais e de conta só podem sair com autorização. Mantenha os tokens exclusivamente no mecanismo de autenticação, fora de registros e saídas. Se faltar acesso, a página mudar ou a resposta for ambígua, preserve os custos anteriores com sua data, use faixas fundamentadas ou mostre a parcela em aberto. Trate esse custo como dado pendente e apresente o subtotal conhecido.

- `energia` consulta a [ANEEL](https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica) sem login. Use distribuidora e grupo B1 ou B3 no Brasil, modalidade convencional. Confira a vigência na data e converta TE e TUSD para reais por kWh. Bandeiras e tributos precisam de conferência na fatura local.
- `frete` usa o [simulador público dos Correios](https://www2.correios.com.br/sistemas/precosPrazos/) sem login. Envia origem e destino em CEP de oito dígitos, comprimento, largura e altura da embalagem em cm e faixa de peso calculada a partir de gramas. Confira cidades, serviço e data de postagem. Contratos podem ter outros preços.
- `tarifas` usa a [API do Mercado Livre Brasil](https://developers.mercadolivre.com.br/pt_br/comissao-por-vender) com ML_ACCESS_TOKEN no ambiente autorizado. Envia categoria MLB, preco, plano, logistica e, quando pertinente, peso_tarifavel_g. Confira país, moeda, modalidade e data. Separe comissão de venda e anúncio. Some apenas parcelas distintas e confira a composição dos totais.

As respostas de teste são sintéticas. Um orçamento real exige conferência atual da fonte. Para [lotes e kits](../fatiamento-fdm/scripts/producao.py), use o tempo e o material do lote inteiro.

Para venda no Brasil com frete grátis ao comprador, [vendas.py](scripts/vendas.py) separa `Sessao(ler,salvar)`, `cotar(sessao,pedido)` e `conciliar(dados,estimativa,canal,cotacao,extrato)`. Vincule os callbacks a um cofre autorizado fora do projeto. O contrato da sessão usa client_id, client_secret, access_token, refresh_token, user_id e expires em segundos Unix. O provedor deve garantir acesso exclusivo por conta e gravação atômica. A renovação troca o token e confere o vendedor. Sem autorização e cofre, use os custos informados. Mantenha segredos e tokens exclusivamente no ambiente de autenticação autorizado, fora da conversa e das saídas.

A cotação recebe origem, categoria, plano, logistica, dimensões em cm, gramas e preco em reais. Para conciliar, configure o canal MLB. O extrato tem moeda BRL, canal, categoria, plano, logistica, preco, recebido, retido e ajustes assinados. Valores monetários no extrato e na resposta em centavos. Confirme que o lançamento é do mesmo pedido e que o frete real corresponde à cobertura consultada. Confira a data, usando data_venda apenas para a cotação histórica correspondente. O saldo antes de outros encargos ainda pode exigir tributos e despesas adicionais. [Autorização](https://developers.mercadolivre.com.br/pt_br/autenticacao-e-autorizacao), [envio](https://developers.mercadolivre.com.br/pt_br/envio-de-produto/custos-de-envio) e [comissão](https://developers.mercadolivre.com.br/pt_br/comissao-por-vender).

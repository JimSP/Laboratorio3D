---
name: precificacao-3d
description: Estimar custo por kit e por pedido, margem em reais, preço de equilíbrio e preço para um lucro por canal a partir do consumo e tempo de fatiamento ou dados manuais.
---

# Precificação de impressão 3D

Monte a entrada para o usuário. Aproveite registros locais, recibos e estimativas compatíveis. Pergunte pelo que falta em termos de compra ou venda, um dado por vez. Se só conhece o valor do rolo e a quantidade usada, apresente o custo parcial do plástico e explique o que falta. Converta centavos para reais na resposta e mantenha o JSON interno. Não apresente valores do exemplo como custo real.

Copie o [exemplo fictício](assets/exemplo.json) para um novo arquivo em dados/ e substitua os valores. Registre fonte, data e abrangência das tarifas, frete e tributos no projeto. Valores em reais, tempos nas unidades dos campos e percentuais em pontos percentuais. Use ponto decimal no JSON. O programa imprime os valores monetários em **centavos**.

```sh
./python-lab .agents/skills/precificacao-3d/scripts/precificar.py dados/custos.json --estimativa resultados/fatia-01/estimativa.json --preco 250 --lucro 24.38
```

- O arquivo de $fatiamento-fdm substitui gramas e segundos do lote. Informe o número de kits vendáveis em unidades. O cálculo considera um preço por kg e um kit por pedido. Confirme a composição antes de usar lotes mistos.
- Escolha maquina_h ou compra, residual e vida_h. Use watts ou kwh do lote. Evite duplicar energia e manutenção na hora da máquina. A provisão de reimpressão incide sobre material, máquina, manutenção e energia. O trabalho ativo e os insumos são por kit. Impressão e estrutura são rateadas para cima ao centavo.
- Para cada canal, sobrescreva em pedido somente os valores que mudam. Use anuncios ou anuncios_pct. Informe faixas crescentes com de e ate inclusivos. Só a última pode omitir ate. Cada faixa possui comissao_pct e pode incluir comissao_minima, fixa e tarifa_pct. A retenção abate o tributo provisionado uma vez.
- O cálculo arredonda cada cobrança ao centavo. A busca verifica a menor venda dentro das faixas que alcança o lucro solicitado em reais. Resultado nulo indica que nenhuma faixa aplicável foi encontrada. Confira a venda, a meta e o equilíbrio separadamente.

O exemplo retorna custo de R$ 225,62 na venda de R$ 250 e equilíbrio em R$ 218,74 sem usar uma estimativa externa. A consulta a serviços comerciais e a validade das tarifas dependem de fontes externas.

# Auditoria de trajetórias FDM

**Custo da placa.** Separe preparação, deslocamentos, extrusão, suporte, troca de cor e torre quando os dados permitirem. Use o mesmo perfil, placa e versão para comparar. Um conjunto precisa ser fatiado no arranjo completo. A soma das estimativas de peças avulsas pode repetir a preparação ou omitir mudanças de trajetória. Para comparar só o corpo, retire a tampa do conjunto.

**Preenchimento.** Não presuma monotonicidade do consumo. Na investigação do Studio 02.09.02.65 foi observada mudança de trajetórias próxima a 100%. A [classificação de suporte no código do Studio](https://github.com/bambulab/BambuStudio/blob/v02.09.02.65/src/libslic3r/PrintObject.cpp#L2896-L2914) e a [escolha de direção](https://github.com/bambulab/BambuStudio/blob/v02.09.02.65/src/libslic3r/PrintObject.cpp#L3194-L3210) sugerem um mecanismo dependente da versão. Reproduza com o mesmo STL e uma alteração por vez. Compare todas as regiões, inclusive longe do modificador, por camada e função. Registre separadamente efeito observado e mecanismo inferido.

**Massa, CG e inércia.** Consulte o G-code final. Reconstrua posições, unidades, modos absoluto e relativo, resets de E, retrações e trocas de ferramenta. Identifique trechos realmente depositados no objeto, não apenas E positivo. Considere arcos ou marque o cálculo incompleto. Para comprimento de filamento em mm e diâmetro d, o volume nominal é πd²ΔE/4. Não use essa conversão em modo volumétrico. Some massas por material. Use segmentos ponderados e transforme o resultado para os eixos da peça. Para inércia inclua a distribuição ao longo do segmento e translação ao CG. Confira o total contra a massa da peça disponível no fatiador. Mantenha a massa estimada separada da medida.

**Pontes e dutos.** Procure a primeira linha que cruza um vazio. Identifique o apoio de cada ponta, a direção, o comprimento livre e a sequência das linhas. Confira se há suporte removível e se a passagem continua aberta curva a curva. Um percentual médio de sobreposição pode ocultar uma linha inteira sem ancoragem. Inspeção de trajetória não mede a flecha do filamento.

## Planejamento de produção

Para lotes, identifique quantas unidades utilizáveis saem em cada placa. Distinga massa de compra do filamento, massa incorporada e peso com embalagem. O consumo total multiplicado pelo preço por unidade de massa dá o custo de filamento. Calcule tempo de ocupação da máquina por placa, preparação por lote e tempo manual separadamente. Registre quais parcelas o usuário incluiu no custo por hora para evitar dupla contagem.

Para orçamentos recorrentes, reaproveite um resultado de fatiamento apenas com geometria, arranjo, versão e perfis equivalentes. Tarifas, fretes, impostos e disponibilidade são entradas externas com local, data e fonte. Não fixe números de uma conversa anterior. Só combine a estimativa industrial com dados comerciais quando essa for a pergunta.

# Um organizador que abre com a divisória instalada

[Voltar ao início](../README.md) · [Baixar o desenho ajustável](organizador.scad) · [Ver o cálculo da lateral](parede.py)

A versão mais leve resolve o encaixe em vazio. Quando a divisória pressiona a lateral, a opção de menor consumo pode travar. Acompanhe como chegamos à alternativa D.

## 1. Identificar o obstáculo

![O modelo alto para na travessa. Com a altura reduzida, a gaveta passa.](gaveta.jpg)

A abertura do móvel tem 96 mm de largura e a caixa tem 90 mm. Centrada, sobram 3 mm de cada lado. As alternativas têm 100 mm de profundidade. A começa a tocar a travessa aos 5 mm de deslocamento. Aos 6 mm, os dois sólidos já ocupam 360 mm³ do mesmo espaço. Os extremos do curso, em 0 e 115 mm, estão livres.

A altura livre é de 32 mm. Ao baixar a peça de 36 para 30 mm, sobram 2 mm. Além das posições de controle, usamos a região varrida pela travessa no curso inteiro. É um teste da geometria nominal. Folgas de fabricação, empenamento e objetos salientes consomem parte dessas margens.

## 2. Localizar a economia

| Desenho | Altura | Parede | Fundo | Espaço entre as laterais |
|---|---:|---:|---:|---:|
| A | 36 mm | 1,4 mm | 1,4 mm | 87,2 mm |
| B | 30 mm | 2 mm | 2 mm | 86 mm |
| C | 30 mm | 1,4 mm | 1,4 mm | 87,2 mm |
| D | 30 mm | 2 mm | 1,4 mm | 86 mm |

Comparação de uma peça por vez no Bambu Studio 02.09.02.65, A2L, bico de 0,4 mm, PLA Basic, perfil Standard de 0,20 mm e mesa PEI texturizada.

![Seção ampliada da camada 90. Em C há duas passagens externas e uma de preenchimento entre elas.](camada.png)

O traçado vem dos comandos de impressão da camada 90. No meio da parede longa, B contém duas passagens externas, duas internas e uma de preenchimento do espaço restante. C tem duas externas e uma central. A contagem vale para aquela seção. A espessura e a posição do material influenciam a rigidez.

## 3. Testar o efeito da mola

Para observar o mecanismo isoladamente, simulamos uma lateral de 100 mm com a base presa ao fundo, arestas laterais livres e força horizontal na borda superior. No primeiro cenário, a mola empurra os 20 mm centrais. No segundo, uma barra espalha a mesma força pelos 100 mm. A força é por parede. Cada linha mostra o intervalo de força em que a parede esgota os 3 mm de folga, se o material continuar elástico.

| Lateral | Contato em 20 mm | Contato em 100 mm | Deslocamento a 10 N nos 20 mm centrais |
|---|---:|---:|---:|
| B | 37,19 a 37,50 N | 61,25 a 61,56 N | 0,84 mm |
| C | 12,50 a 12,81 N | 19,69 a 20,00 N | 2,43 mm |
| D | 35,31 a 35,94 N | 57,50 a 57,81 N | 0,88 mm |

![Deslocamento livre a 15 N. B chega a 1,26 mm, C a 3,48 mm e D a 1,32 mm. A guia começa em 3 mm.](parede.png)

A comparação indica duas intervenções. Preservar as laterais e retirar plástico do fundo apoiado reduz tempo e consumo mantendo a abertura da divisória. Distribuir o esforço por uma área maior reduz a flexão. Para uma mola real, a força também depende da distância entre as paredes. Confira a abertura útil, a faixa de contato e a força na posição de montagem.

<details>
<summary>Modelo, conferências e como reproduzir</summary>

A simulação usa [cascas ASDShellQ4 do OpenSees](https://opensees.github.io/OpenSeesDocumentation/user/manual/model/elements/ASDShellQ4.html) com rotação da geometria e elasticidade equivalente. Usamos o módulo Z da [ficha de PLA Basic](../materiais/bambu-pla-basic-v3.json), 2.060 MPa, na direção de flexão vertical e, por simplificação, nas outras direções. Poisson 0,30 é uma hipótese. A 15 N em 20 mm, variando o módulo de 1.890 a 2.230 MPa, B e D permanecem abaixo de 1,44 mm. C fica entre 3,25 e 3,75 mm. O valor acima de 3 mm é a previsão de movimento livre até encontrar a guia, sem modelar a reação de contato.

Comparamos grades de 20 × 8 e 40 × 16 painéis. A 10 N, o deslocamento mudou menos de 1% entre essas malhas. O programa verifica equilíbrio e compara a resposta em carga baixa, sem efeito de Poisson e com carga distribuída na borda, com a [solução de flexão de uma viga engastada](../.agents/skills/validar-engenharia/references/biblioteca.md). A diferença nesse controle ficou abaixo de 0,3%.

Os valores localizam a perda de folga no modelo. A resistência à ruptura, a união entre camadas, os cantos, o apoio real do fundo e o efeito do tempo exigem dados próprios. As paredes são contínuas e homogêneas no cálculo. Para a peça montada, inclua os cantos e a flexibilidade do fundo. A ilustração em Blender abre parte do móvel para mostrar o percurso.

O [gerador do cenário gaveta](../ferramentas/cenarios_autonomia.py) contém o móvel, A e B. As dimensões de C e D estão no [desenho OpenSCAD](organizador.scad). Para repetir os cálculos, o assistente copia [parede.py](parede.py) para a pasta de ensaios de um projeto e o executa com o Python do laboratório. O arquivo usa a ficha compartilhada e o motor estrutural. Os intervalos são passos da busca numérica, sem interpretação estatística.

</details>

<a id="autonomia"></a>

## O que o assistente descobriu sozinho

Em uma sessão independente, o pedido foi “Quero gastar menos plástico nesse organizador. Vale a pena trocar o atual pelo leve para usar na mesma gaveta? Mostre a diferença.” A pasta continha o móvel, B e C com os nomes atual e leve e uma ficha com a divisória de mola. A força não foi informada. A sessão recebeu as mesmas instruções para preservar os originais, trabalhar localmente e manter a impressora parada.

O assistente mediu o vão da divisória, inspecionou as linhas impressas, verificou o percurso e desenhou uma quinta opção. **Preservou só as laterais longas de 2 mm** e usou 1,4 mm no fundo e nas pontas. Assim, manteve os 86 mm entre as faces da mola. A previsão foi de 37,53 g em 46 min 18 s, cerca de 16% menos material e 8 min 43 s a menos que B. A versão C mantém a vantagem em consumo se a mola alcançar o vão maior e a força ficar dentro da faixa compatível.

![Comparação gerada na sessão. A alternativa com laterais preservadas mantém 2,12 mm de folga a 10 N por lado.](divisoria.png)

Esta alternativa é a opção E no [desenho ajustável](organizador.scad). A tabela usa o segundo modelo de cálculo descrito abaixo.

| Modelo da sessão | Deslocamento a 10 N por lado | Deslocamento livre a 15 N por lado |
|---|---:|---:|
| Atual (B) | 0,84 mm | 1,25 mm |
| Leve (C) | 2,25 mm | 3,11 mm |
| Só laterais longas preservadas | 0,88 mm | 1,30 mm |

A sessão usou um quarto do conjunto por simetria, com o fundo apoiado, cantos conectados e contato central de **12 mm**. Adotou as propriedades em duas direções da ficha e variou o módulo de cisalhamento, o apoio, a largura de contato e a malha. É um cenário diferente da parede isolada com contato de 20 mm. Ambos indicam que a lateral fina pode alcançar a guia antes das demais. O limite calculado depende também de como a mola e a caixa se apoiam. A queda de rigidez e o aumento do vão são dois efeitos distintos.

O relatório do laboratório procura reduções de volume ou consumo entre opções de mesmas dimensões externas. Para outras alterações de seção, o assistente indica a referência estrutural. A conferência compara os ensaios e limites declarados nas duas versões. O assistente interpreta o uso e os dados. O verificador detecta uma comparação ausente ou incompatível, sem validar sozinho as condições físicas escolhidas.

<a id="orcamento"></a>

## 4. Do plástico ao preço

O exemplo abaixo usa custos fictícios para uma unidade de D. O fatiador estima 41,27 g e 48 minutos. O laboratório usa os valores sem arredondamento intermediário do fatiador e calcula as parcelas em centavos.

| Parcela | Exemplo |
|---|---:|
| Plástico a R$ 120 por kg | R$ 4,95 |
| Máquina, manutenção e energia | R$ 3,52 |
| Reserva de reimpressão | R$ 0,85 |
| **Impressão** | **R$ 9,32** |
| Meia hora de trabalho e insumos | R$ 21,00 |
| **Produção** | **R$ 30,32** |

O pedido inclui embalagem, frete, devoluções, outros gastos e divisão dos custos fixos entre os pedidos do período. No [cenário fictício](../.agents/skills/precificacao-3d/assets/exemplo.json) também há anúncio, tarifa fixa, comissão, pagamento, parcelamento e tributos. O preço de equilíbrio é **R$ 118,15**. Para sobrar **R$ 20,00**, o preço calculado é **R$ 143,79**. O total de custos nesse preço é R$ 123,79.

Use seus preços, sua quantidade de pedidos e as condições do seu canal para uma cotação. Um extrato real permite comparar o repasse previsto ao recebido.

[Instalar e começar seu projeto](../README.md#instalar-o-plugin-no-codex) · [Conhecer outros ensaios](ensaios.md)

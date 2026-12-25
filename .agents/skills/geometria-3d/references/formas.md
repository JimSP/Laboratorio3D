# Biblioteca de formas e comportamento mecânico

Comece pelo problema. A figura mostra material em azul e o centroide geométrico em laranja. A posição do centroide pode cair no vazio. Cada desenho é uma seção transversal ideal, vista na direção do comprimento. Em uma peça real, orientação, ligações e deposição mudam o comportamento.

![Doze seções com os centroides](../assets/formas.svg)

| O que acontece | Comece por | Confira também |
|---|---|---|
| A ponta cede ou uma prateleira empena | G01, G02, G03 | Onde nasce a curvatura, como o reforço chega ao apoio e se a mesa superior exige suporte |
| Uma peça comprida torce ou se abre | G04, G05, G06, G11 | Local de aplicação da carga, fechamento efetivo da seção e adesão |
| Um canto trinca ou um suporte dobra | G07, G08, G12 | Raiz da ligação, abertura mantida, direção entre camadas e seção líquida |
| Um painel fica pesado ou vibra | G09, G10, G11 | Flambagem das almas, união com as peles e vão livre de impressão |

## Como comparar

O eixo X acompanha o comprimento. A largura está em Y e a altura em Z. Para uma viga homogênea que dobra no plano XZ, compare a rigidez E vezes I em torno de Y, respeitando os eixos principais. A orientação importa. Uma barra maciça de seção 20 × 4 mm tem 80 mm². Virando a seção para 4 × 20 mm, a área continua em 80 mm² e o segundo momento de área muda de 106,67 para 2.666,67 mm⁴. A razão geométrica é 25. O resultado depende da direção do carregamento, do espaço disponível e do módulo efetivo após impressão.

Compare primeiro com o mesmo espaço, ligação e carga. Em outra comparação iguale massa útil ou área e comprimento quando o material for homogêneo. Verifique o custo de suporte e o tempo separadamente. O quociente I/área indica distribuição de material para flexão em um eixo. Não dá a carga de ruptura, rigidez à torção ou uma classificação universal. Para seções assimétricas observe produto de inércia e acoplamento entre direções. Consulte [como ligar a geometria aos ensaios](mecanica.md) e a [biblioteca científica](../../validar-engenharia/references/biblioteca.md).

### G01 • Maciça e retangular

**Quando usar.** Referência para barras, abas e paredes. Aumentar a altura perpendicular ao eixo de flexão afasta material da linha neutra. Em tração axial centrada com a mesma área, mudar apenas a proporção não dá o mesmo benefício.

**Experimento.** Vire a seção mantendo volume e vão. Separe rotação da carga em uso de rotação na mesa. Compare flecha e esforço no eixo fraco. Confira se o fatiamento preencheu o centro e se o novo sentido solicita interfaces Z. Base técnica em F1, F7, F8 e [flexão de vigas](https://mechref.engr.illinois.edu/sol/bending.html).

### G02 • T invertido e nervura longitudinal

**Quando usar.** Base fina que precisa levar carga até o apoio. A alma modifica o eixo neutro. Se terminar abruptamente pode transferir a concentração para a raiz.

**Experimento.** Compare nervura curta e contínua variando um fator por vez. Confira raio da transição, número de linhas na alma, vínculo com a base e seção sob o apoio. Verifique a rigidez transversal e a torção. Base em F8. Uma nervura projetada no plano médio perde a excentricidade que pode justificar seu uso.

### G03 • Perfil I e mesas afastadas

**Quando usar.** Flexão em direção conhecida. As mesas afastadas contribuem para o segundo momento de área. A alma transmite cisalhamento. Avalie instabilidade lateral e da mesa comprimida.

**Experimento.** Varie a altura mantendo a mesma quantidade de material e verifique a flecha, a tensão na ligação e o giro. Inspecione o balanço das mesas superiores, o suporte e a continuidade da alma. Consulte [flexão](https://mechref.engr.illinois.edu/sol/bending.html) e F3.

### G04 • Canal U e seção aberta

**Quando usar.** Canaletas, acesso interno e guias. Carga fora do centro de cisalhamento pode induzir torção. Abertura voltada para cima pode reduzir pontes.

**Experimento.** Compare carga centrada e excêntrica, posição das abas e a versão fechada G05. Meça giro relativo, abertura das abas e folga após montagem. Examine empenamento e direção das paredes. Veja [seções finas e fluxo de cisalhamento, MIT](https://ocw.mit.edu/courses/2-082-ship-structural-analysis-design-13-122-spring-2003/efb6e93e77888f3847ee382b9aad250e_notes_12_bending_wo_t.pdf).

### G05 • Caixa fechada e tubo retangular

**Quando usar.** Uma parede contínua ao redor da seção permite fluxo de cisalhamento em circuito fechado. Recortes ou emendas podem interrompê-lo.

**Experimento.** Compare tubo fechado e tubo com fenda sob o mesmo torque. Meça o ângulo por comprimento, flexão das faces e concentração na fenda. Confira teto, primeira linha da ponte, solda das paredes e suporte preso. Consulte [MIT, torção e flexão de membros prismáticos](https://ocw.mit.edu/courses/1-571-structural-analysis-and-control-spring-2004/54e4fa5ad6027f5e45116953cdeb9fce_connor_ch11.pdf) e F3.

### G06 • Tubo circular e anel

**Quando usar.** Eixos, buchas e dutos. Para tubo circular homogêneo sob torção de Saint-Venant, a rigidez depende do módulo de cisalhamento e de π vezes a diferença das quartas potências dos diâmetros, dividida por 32.

**Experimento.** Varie diâmetro e parede a massa constante. Confira ovalização, esmagamento em apoios, circularidade da passagem e aderência das linhas. Compare a orientação de impressão. A expressão circular não se transfere a G04 ou G05. Consulte [torção](https://mechref.engr.illinois.edu/sol/torsion.html).

### G07 • Cantoneira L com raio interno

**Quando usar.** Transição entre duas faces. Um raio pode distribuir a transferência de carga e reduzir a severidade de um entalhe. Pode interferir no componente apoiado.

**Experimento.** Varie o raio preservando a seção útil. Verifique pico e vizinhança com malha refinada e monte a peça ao longo do percurso completo. Confira se o raio sobrevive ao tamanho de linha e à escada das camadas. Veja F4 e [Roylance, análise de tensões em descontinuidades](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Mechanics_of_Materials_%28Roylance%29/05%3A_General_Stress_Analysis/5.01%3A_Closed-Form_Solutions).

### G08 • Mão francesa e reforço triangular

**Quando usar.** Ligar duas superfícies que tendem a girar entre si. O exemplo é uma chapa triangular maciça por extrusão. Seu efeito exige ligação às duas faces e depende da extensão da raiz.

**Experimento.** Compare com G07 sem e com a chapa, variando o comprimento da ligação. Examine tensões nas duas terminações, perda de espaço e flambagem fora do plano. Verifique perímetros no vértice fino e a inclinação na orientação escolhida. Base em [estruturas e quadros](https://engineeringstatics.org/Chapter_06-structures.html) e F1.

### G09 • Diagonais em X

**Quando usar.** Contraventar duas faixas opostas sob deslocamento relativo. Uma diagonal pode ficar comprimida, a outra tracionada. O encontro central altera o comportamento.

**Experimento.** Compare uma diagonal e duas sob esforço em ambos os sentidos. Verifique esbeltez, união no cruzamento e espessamento no nó. Examine impressão das diagonais, vãos e passagens. Para cruzetas de piso adapte os reforços ao plano da base. A extrusão de uma seção X não simula automaticamente uma grelha em planta. Base em [estruturas trianguladas](https://engineeringstatics.org/Chapter_06-structures.html).

### G10 • Treliça triangular entre peles

**Quando usar.** Manter peles separadas por diagonais. A eficiência depende da transferência pelas junções. A peça impressa forma ligações contínuas que também transmitem momentos.

**Experimento.** Varie ângulo, passo e espessura. Separe flexão das peles, cisalhamento do núcleo e flambagem das diagonais. Confira o vão que cada linha superior precisa fechar e o material gasto nos nós. Veja [MIT, painéis sanduíche](https://ocw.mit.edu/courses/3-054-cellular-solids-structure-properties-and-applications-spring-2015/17788388b717f5b5900281db3ebf15e3_MIT3_054S15_L17_trans.pdf) e F3.

### G11 • Multicelular com alma central

**Quando usar.** Dividir vãos largos, dar apoio à pele e limitar deslocamento local. Uma divisória acrescenta massa e pode dificultar a passagem, limpeza ou inspeção.

**Experimento.** Compare G05 e G11 com pressão sobre a face e carga localizada. Confira flexão entre almas, união com a pele, fluxo interno, comprimento das pontes, tempo e consumo. Veja [painéis sanduíche, MIT](https://ocw.mit.edu/courses/3-054-cellular-solids-structure-properties-and-applications-spring-2015/17788388b717f5b5900281db3ebf15e3_MIT3_054S15_L17_trans.pdf).

### G12 • Janela retangular com cantos arredondados

**Quando usar.** Abertura, pega ou passagem onde importa a seção restante. A curva redistribui a tensão e muda a área livre. A direção do esforço e a proximidade da borda podem deslocar o ponto frágil.

**Experimento.** Compare G05 e G12 como contornos de abertura com a mesma passagem funcional. Avalie carga na região real de contato e continuidade dos perímetros acima da abertura. Observe início e fim das pontes. Inspecione se a mão ou o objeto passa em toda a trajetória. Veja [Roylance, concentração de tensões](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Mechanics_of_Materials_%28Roylance%29/05%3A_General_Stress_Analysis/5.01%3A_Closed-Form_Solutions), F3 e F4.

## Para o assistente

Gere as seções com [formas.py](../scripts/formas.py) no projeto ou importe `laboratorio3d.formas`. Exemplo interno para um corpo de prova paramétrico.

```sh
./python-lab .agents/skills/geometria-3d/scripts/formas.py G02 modelos/nervura.stl --comprimento 60 --largura 30 --altura 20 --parede 2
```

A função `secao` devolve um polígono no plano YZ. `modelo` extruda a seção em X. `propriedades` integra o contorno incluindo furos e devolve área, centroide, segundos momentos e produto de inércia. Em G06 a largura é o diâmetro. Em G07 e G12 o raio interno é opcional. Em G01 e G08 o contorno é maciço. As dimensões são de demonstração. Para uma peça real preserve envelope, orientação, zonas de contato e requisitos da montagem. Busque por código ou mecanismo e verifique a seção crítica do G-code antes de atribuir uma vantagem.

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

## O que mudou nas 12 seções

Cada par contrapõe o perfil de referência A à modificação B. Leia primeiro a coluna da carga que sua peça recebe. Menos movimento sob a mesma carga ajuda a preservar uma folga. A coluna de tempo mostra quanto a alteração acrescentou ou economizou no fatiador.

![Desenhos antes e depois, deslocamento em dois sentidos, movimento sob torque, material e tempo](../assets/secoes.png)

### Como interpretar os resultados

- **Uso.** Vão de 100 mm, extremidade X− fixa, solicitação distribuída em X+. Comparei forças de 1 N em Y e Z, torque de 1 N·mm em X e forças axiais de ±1 N. O painel mostra a maior magnitude do deslocamento nodal, inclusive sob torque. Um micrômetro (µm) equivale a 0,001 mm. A grandeza sob torque inclui empenamento e movimento lateral. Para medir giro de uma montagem, acompanhe a rotação relativa entre duas seções.
- **Região crítica.** Na flexão de referência, o momento nominal máximo vale 100 N·mm na raiz. Para cada força, resolvi o sistema com os momentos de área em torno de Z e Y na diagonal e o produto de inércia nos demais termos. A tensão axial nominal varia linearmente em Y e Z a partir do centroide. O relatório identifica uma fibra extrema em X = 0 e a posição do maior movimento, separadamente. As tensões digitais são amostras no centro dos elementos. Veja [flexão assimétrica](https://courses.washington.edu/me354a/Unsym.pdf) e [F8 e N1](../../validar-engenharia/references/biblioteca.md).
- **Comparabilidade.** Elementos sólidos lineares, PLA homogêneo isotrópico com E de 2.580 MPa, ν de 0,30 e densidade de 1,24 g/cm³. Os perfis representam a geometria ideal. A rigidez prevista serve para comparar mudanças no desenho. A resistência à ruptura de uma impressão depende também da deposição, das interfaces e do material real.
- **Sensibilidade.** A bateria percorreu seis apoios, dez solicitações e duas malhas. Recuperei 1.440 avaliações das referências por assinatura dos arquivos. G04 fechado coincide com G05. As outras 11 alterações acrescentaram 1.320 avaliações únicas. Para curvas e diagonais comparei ainda grades comuns mais finas. O painel usa a última grade aceita pelo par, com conectividade e erro de volume até 10%, ou a segunda grade da bateria para as seções ortogonais. Os registros mostram também grades recusadas. O controle de volume sozinho não demonstra convergência.
- **Fabricação.** Comprimento de 240 mm para aproveitar os fatiamentos anteriores. Bambu Studio 02.09.02.65, A2L de 0,4 mm, PLA Basic a 1,26 g/cm³ no perfil, mesa PEI texturizada, camada de 0,20 mm e preenchimento de 15%. As diferenças em segundos usam os tempos antes do arredondamento. Os números são estimativas do fatiador para esse comprimento. A ausência de aviso de balanço ainda exige verificar pontes e apoio na trajetória da peça real.

Os [dados por seção](../assets/caracterizacao.json) guardam as assinaturas, parâmetros, malhas, componentes de tensão, posição e extrusão por tipo de linha. As orientações adicionais de G05 e G09 mantêm o eixo de uso ao voltar à montagem. O modelo isotrópico não quantifica adesão entre camadas.

### G01 • Maciça e retangular

**Quando usar.** Referência para barras, abas e paredes. Aumentar a altura perpendicular ao eixo de flexão afasta material da linha neutra. Em tração axial centrada com a mesma área, mudar apenas a proporção não dá o mesmo benefício.

**Experimento.** Vire a seção mantendo volume e vão. Separe rotação da carga em uso de rotação na mesa. Compare flecha e esforço no eixo fraco. Confira se o fatiamento preencheu o centro e se o novo sentido solicita interfaces Z. Base técnica em F1, F7, F8 e [flexão de vigas](https://mechref.engr.illinois.edu/sol/bending.html).

**Resultado digital.** Girar 90° trocou os momentos de área de 20.000 e 45.000 mm⁴. Se a ponta cede em Z, use o lado de 30 mm na vertical quando houver espaço. A perda em Y é simétrica. A área permaneceu em 600 mm².

A · Y 3,04 µm, Z 6,48 µm, 48,82 g, 60,03 min<br>
B · Y 6,48 µm, Z 3,04 µm, 49,28 g, 64,49 min

### G02 • T invertido e nervura longitudinal

**Quando usar.** Base fina que precisa levar carga até o apoio. A alma modifica o eixo neutro. Se terminar abruptamente pode transferir a concentração para a raiz.

**Experimento.** Compare nervura curta e contínua variando um fator por vez. Confira raio da transição, número de linhas na alma, vínculo com a base e seção sob o apoio. Verifique a rigidez transversal e a torção. Base em F8. Uma nervura projetada no plano médio perde a excentricidade que pode justificar seu uso.

**Resultado digital.** A alma 5 mm mais alta elevou I em torno de Y de 3.242 para 6.116 mm⁴. A tensão nominal na fibra extrema em Z caiu de 0,470 para 0,304 MPa. Use a altura adicional para carga em Z. A resposta lateral e sob torque piorou, por isso confira a união da alma com a mesa.

A · Y 82,79 µm, Z 46,88 µm, 26,11 g, 40,08 min<br>
B · Y 116,02 µm, Z 27,55 µm, 29,01 g, 42,95 min

### G03 • Perfil I e mesas afastadas

**Quando usar.** Flexão em direção conhecida. As mesas afastadas contribuem para o segundo momento de área. A alma transmite cisalhamento. Avalie instabilidade lateral e da mesa comprimida.

**Experimento.** Varie a altura mantendo a mesma quantidade de material e verifique a flecha, a tensão na ligação e o giro. Inspecione o balanço das mesas superiores, o suporte e a continuidade da alma. Consulte [flexão](https://mechref.engr.illinois.edu/sol/bending.html) e F3.

**Resultado digital.** A rotação eliminou o alerta de balanço e trocou os eixos de maior rigidez. Em Z o movimento caiu, mas a tensão nominal extrema cresceu de 0,096 para 0,167 MPa porque a borda ficou mais distante do centro. Para preservar o eixo original, gire apenas na mesa e confira a direção das camadas na montagem.

A · Y 15,47 µm, Z 18,29 µm, 40,59 g, 63,79 min<br>
B · Y 18,29 µm, Z 15,47 µm, 42,90 g, 54,29 min

### G04 • Canal U e seção aberta

**Quando usar.** Canaletas, acesso interno e guias. Carga fora do centro de cisalhamento pode induzir torção. Abertura voltada para cima pode reduzir pontes.

**Experimento.** Compare carga centrada e excêntrica, posição das abas e a versão fechada G05. Meça giro relativo, abertura das abas e folga após montagem. Examine empenamento e direção das paredes. Veja [seções finas e fluxo de cisalhamento, MIT](https://ocw.mit.edu/courses/2-082-ship-structural-analysis-design-13-122-spring-2003/efb6e93e77888f3847ee382b9aad250e_notes_12_bending_wo_t.pdf).

**Resultado digital.** O teto de 2 mm conectou as abas. Sob torque o movimento caiu de 3,952 para 0,117 µm. Há também 52 mm² a mais na seção. Para isolar melhor o efeito da continuidade, compare a fenda de G05. Use o fechamento onde houver espaço e a abertura superior puder desaparecer.

A · Y 61,42 µm, Z 29,50 µm, 36,56 g, 48,90 min<br>
B · Y 7,32 µm, Z 14,53 µm, 49,86 g, 68,15 min

### G05 • Caixa fechada e tubo retangular

**Quando usar.** Uma parede contínua ao redor da seção permite fluxo de cisalhamento em circuito fechado. Recortes ou emendas podem interrompê-lo.

**Experimento.** Compare tubo fechado e tubo com fenda sob o mesmo torque. Meça o ângulo por comprimento, flexão das faces e concentração na fenda. Confira teto, primeira linha da ponte, solda das paredes e suporte preso. Consulte [MIT, torção e flexão de membros prismáticos](https://ocw.mit.edu/courses/1-571-structural-analysis-and-control-spring-2004/54e4fa5ad6027f5e45116953cdeb9fce_connor_ch11.pdf) e F3.

**Resultado digital.** Uma fenda de 4 mm retirou só 8 mm² e interrompeu o contorno. O movimento sob torque subiu de 0,117 para 0,822 µm. Preserve o contorno para limitar torção. Quando a passagem é essencial, girar B em 180° na mesa retirou o aviso de balanço e resultou em 47,97 g e 71,5 min. A rotação de fabricação mantém a fenda em uso.

A · Y 7,32 µm, Z 14,53 µm, 49,86 g, 68,15 min<br>
B · Y 24,49 µm, Z 31,15 µm, 47,99 g, 70,86 min

### G06 • Tubo circular e anel

**Quando usar.** Eixos, buchas e dutos. Para tubo circular homogêneo sob torção de Saint-Venant, a rigidez depende do módulo de cisalhamento e de π vezes a diferença das quartas potências dos diâmetros, dividida por 32.

**Experimento.** Varie diâmetro e parede a massa constante. Confira ovalização, esmagamento em apoios, circularidade da passagem e aderência das linhas. Compare a orientação de impressão. A expressão circular não se transfere a G04 ou G05. Consulte [torção](https://mechref.engr.illinois.edu/sol/torsion.html).

**Resultado digital.** Elevar o diâmetro de 30 para 36 mm, mantendo a área, levou os dois momentos de área de 17.327 para 26.035 mm⁴. Nas grades transversais 36 e 38 o tubo maior cedeu menos nos dois eixos. Confira o espaço de montagem e a parede mais fina junto ao suporte.

A · Y 9,09 µm, Z 9,09 µm, 50,41 g, 96,68 min<br>
B · Y 6,86 µm, Z 6,86 µm, 51,19 g, 105,21 min

### G07 • Cantoneira L com raio interno

**Quando usar.** Transição entre duas faces. Um raio pode distribuir a transferência de carga e reduzir a severidade de um entalhe. Pode interferir no componente apoiado.

**Experimento.** Varie o raio preservando a seção útil. Verifique pico e vizinhança com malha refinada e monte a peça ao longo do percurso completo. Confira se o raio sobrevive ao tamanho de linha e à escada das camadas. Veja F4 e [Roylance, análise de tensões em descontinuidades](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Mechanics_of_Materials_%28Roylance%29/05%3A_General_Stress_Analysis/5.01%3A_Closed-Form_Solutions).

**Resultado digital.** A concordância de raio 5 mm acrescentou material na união das abas. Em Z, A e B passaram de 204,69 e 170,91 µm na grade 24 para 236,13 e 193,05 µm na 30. A direção do efeito persistiu. Preserve a folga interna. Para avaliar trinca na raiz, refine a tensão local com o contato real.

A · Y 81,90 µm, Z 236,13 µm, 26,18 g, 39,92 min<br>
B · Y 67,21 µm, Z 193,05 µm, 26,26 g, 40,95 min

### G08 • Mão francesa e reforço triangular

**Quando usar.** Ligar duas superfícies que tendem a girar entre si. O exemplo é uma chapa triangular maciça por extrusão. Seu efeito exige ligação às duas faces e depende da extensão da raiz.

**Experimento.** Compare com G07 sem e com a chapa, variando o comprimento da ligação. Examine tensões nas duas terminações, perda de espaço e flambagem fora do plano. Verifique perímetros no vértice fino e a inclinação na orientação escolhida. Base em [estruturas e quadros](https://engineeringstatics.org/Chapter_06-structures.html) e F1.

**Resultado digital.** A abertura deixou 203 dos 300 mm² originais. As paredes interna e externa juntas consumiram 3,15 → 4,84 m de filamento e o sólido interno 1,18 → 2,98 m. Surgiram ainda 0,66 m de pontes. Neste perfil, prefira A para poupar tempo e material e reduzir movimento. A seção representa um prisma triangular, sem os parafusos de uma mão francesa montada.

A · Y 13,41 µm, Z 25,33 µm, 32,08 g, 42,96 min<br>
B · Y 16,58 µm, Z 31,25 µm, 40,68 g, 74,12 min

### G09 • Diagonais em X

**Quando usar.** Contraventar duas faixas opostas sob deslocamento relativo. Uma diagonal pode ficar comprimida, a outra tracionada. O encontro central altera o comportamento.

**Experimento.** Compare uma diagonal e duas sob esforço em ambos os sentidos. Verifique esbeltez, união no cruzamento e espessamento no nó. Examine impressão das diagonais, vãos e passagens. Para cruzetas de piso adapte os reforços ao plano da base. A extrusão de uma seção X não simula automaticamente uma grelha em planta. Base em [estruturas trianguladas](https://engineeringstatics.org/Chapter_06-structures.html).

**Resultado digital.** Com apenas uma diagonal, a ligação entre as peles ficou assimétrica. Nas grades 24 e 26, Z passou de 12,74 → 75,92 e de 15,00 → 64,25 µm. Preserve o X para conter esse movimento. Para priorizar fabricação, girar B 90° na mesa eliminou o balanço indicado e resultou em 50,46 g e 62,5 min. A redução de rigidez continua relevante.

A · Y 9,82 µm, Z 15,00 µm, 62,34 g, 123,06 min<br>
B · Y 14,18 µm, Z 64,25 µm, 47,73 g, 89,87 min

### G10 • Treliça triangular entre peles

**Quando usar.** Manter peles separadas por diagonais. A eficiência depende da transferência pelas junções. A peça impressa forma ligações contínuas que também transmitem momentos.

**Experimento.** Varie ângulo, passo e espessura. Separe flexão das peles, cisalhamento do núcleo e flambagem das diagonais. Confira o vão que cada linha superior precisa fechar e o material gasto nos nós. Veja [MIT, painéis sanduíche](https://ocw.mit.edu/courses/3-054-cellular-solids-structure-properties-and-applications-spring-2015/17788388b717f5b5900281db3ebf15e3_MIT3_054S15_L17_trans.pdf) e F3.

**Resultado digital.** Inverter a treliça deslocou os dois encontros das diagonais para a pele superior. O aviso de balanço desapareceu. As duas grades adicionais deram movimentos iguais entre A e B na precisão exibida. A inversão favorece a deposição neste perfil sem ganho demonstrado de rigidez.

A · Y 10,67 µm, Z 16,04 µm, 54,26 g, 83,14 min<br>
B · Y 10,67 µm, Z 16,04 µm, 54,29 g, 85,03 min

### G11 • Multicelular com alma central

**Quando usar.** Dividir vãos largos, dar apoio à pele e limitar deslocamento local. Uma divisória acrescenta massa e pode dificultar a passagem, limpeza ou inspeção.

**Experimento.** Compare G05 e G11 com pressão sobre a face e carga localizada. Confira flexão entre almas, união com a pele, fluxo interno, comprimento das pontes, tempo e consumo. Veja [painéis sanduíche, MIT](https://ocw.mit.edu/courses/3-054-cellular-solids-structure-properties-and-applications-spring-2015/17788388b717f5b5900281db3ebf15e3_MIT3_054S15_L17_trans.pdf).

**Resultado digital.** A parede e a alma de 1,6 mm pouparam material e tempo, com maior movimento. Sob pressão de 1 kPa em Z+ com a base Z− fixa, comparei também o teto fechado G05 e a alma central G11. Na segunda grade o movimento caiu de 1,632 para 0,100 µm com a alma e voltou a 0,172 µm ao afiná-la. A primeira grade deu 1,045, 0,048 e 0,062 µm. Preserve a alma quando for preciso conter a flexão da pele e dimensione a espessura pela folga sob carga.

A · Y 7,18 µm, Z 11,73 µm, 59,06 g, 78,95 min<br>
B · Y 8,88 µm, Z 13,92 µm, 51,72 g, 64,35 min

### G12 • Janela retangular com cantos arredondados

**Quando usar.** Abertura, pega ou passagem onde importa a seção restante. A curva redistribui a tensão e muda a área livre. A direção do esforço e a proximidade da borda podem deslocar o ponto frágil.

**Experimento.** Compare G05 e G12 como contornos de abertura com a mesma passagem funcional. Avalie carga na região real de contato e continuidade dos perímetros acima da abertura. Observe início e fim das pontes. Inspecione se a mão ou o objeto passa em toda a trajetória. Veja [Roylance, concentração de tensões](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Mechanics_of_Materials_%28Roylance%29/05%3A_General_Stress_Analysis/5.01%3A_Closed-Form_Solutions), F3 e F4.

**Resultado digital.** O raio interno de 5 mm ocupou mais 18 mm² da passagem e aumentou I em torno de Y de 11.322 para 12.162 mm⁴. As duas grades adicionais favoreceram B em Z. Use o raio maior se o objeto passar pelos cantos. Valide o contorno completo do encaixe antes de reduzir a abertura.

A · Y 7,33 µm, Z 14,63 µm, 49,90 g, 70,40 min<br>
B · Y 6,49 µm, Z 12,98 µm, 49,98 g, 77,21 min

## Para o assistente

Para repetir a série em um projeto separado com os perfis de referência, execute [caracterizar.py](../scripts/caracterizar.py). A rotina confere as assinaturas e reaproveita os cálculos e fatiamentos compatíveis. Use `--resumir` com uma série local pronta para reconstruir o painel, as curvas e as tabelas em `resultados/mecanica/secoes.html`.

```sh
./python-lab .agents/skills/geometria-3d/scripts/caracterizar.py
```


Gere as seções com [formas.py](../scripts/formas.py) no projeto ou importe `laboratorio3d.formas`. Exemplo interno para um corpo de prova paramétrico.

```sh
./python-lab .agents/skills/geometria-3d/scripts/formas.py G02 modelos/nervura.stl --comprimento 60 --largura 30 --altura 20 --parede 2
```

A função `secao` devolve um polígono no plano YZ. `modelo` extruda a seção em X. `propriedades` integra o contorno incluindo furos e devolve área, centroide, segundos momentos e produto de inércia. Em G06 a largura é o diâmetro. Em G07 e G12 o raio interno é opcional. Em G01 e G08 o contorno é maciço. As dimensões são de demonstração. Para uma peça real preserve envelope, orientação, zonas de contato e requisitos da montagem. Busque por código ou mecanismo e verifique a seção crítica do G-code antes de atribuir uma vantagem.

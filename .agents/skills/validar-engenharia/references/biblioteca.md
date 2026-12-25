# Biblioteca técnica de engenharia

As fichas abaixo são sínteses locais para orientar decisões, inclusive offline. Os títulos dão acesso às publicações. O nível de leitura indica o material conferido, sem presumir acesso ao texto integral. Para extrair coeficientes consulte a seção e as condições da publicação original. Veja os [artigos com texto local e licenças](artigos.md). Outras fontes estão no [índice de pesquisa](indice.md).

Consulte também as [12 formas paramétricas e seus mecanismos](../../geometria-3d/references/formas.md). A busca local inclui as fichas G01 a G12.

## Fabricação, tolerâncias e comportamento do PLA

### F1 • Interfaces e anisotropia

D. B. Perez, E. Celik e R. L. Karkkainen, 2021. [Investigation of Interlayer Interface Strength and Print Morphology Effects in Fused Deposition Modeling 3D-Printed PLA](https://doi.org/10.1089/3dp.2020.0109). *3D Printing and Additive Manufacturing*. [Resumo conferido no PubMed](https://pubmed.ncbi.nlm.nih.gov/36655175/).

O estudo combina tração na direção das camadas e elementos finitos da microestrutura. As propriedades da amostra diferem das propriedades do filamento. Para analisar ruptura entre camadas, registre orientação, vazios e contato dos cordões. Não transporte os números daquele PLA para outra formulação sem caracterização.

### F2 • Tempo sob carga e tratamento térmico

A. Bertocco et al., 2022. [Stress Relaxation Behavior of Additively Manufactured Polylactic Acid (PLA)](https://doi.org/10.3390/ma15103509). *Materials*. Texto consultado, ensaios e conclusões.

A direção dos cordões, o contorno e o tratamento térmico compõem o histórico do corpo ensaiado. O estudo mede a evolução da tensão sob deformação imposta. Para encaixes mantidos deformados, considere perda de força com o tempo. Para carga sustentada, procure dados de fluência sob tensão imposta. Uma curva de relaxação não fornece diretamente a flecha de longo prazo.

### F3 • Pontes e vãos sem suporte

C. Yang et al., 2021. [Experimental Study on the Dimension Error of Bridged Structures Printed by Fused Deposition Modeling](https://doi.org/10.1088/1755-1315/772/1/012069). *IOP Conference Series: Earth and Environmental Science*. Resumo do editor.

O experimento investiga a flecha variando vão, camada, velocidade e temperatura. Para testar uma abertura ou o teto de um canal, registre o vão real de cada linha e essas condições. Não adote uma distância máxima universal. Uma ponte ancorada pode ainda deformar a passagem.

### F4 • Encaixes e atrito

P. A. Passeraub et al., 2024. [A Study of Fit and Friction Force as a Function of the Printing Process for FFF 3D-Printed Piston–Cylinder Assembly](https://doi.org/10.3390/jmmp8060249). *Journal of Manufacturing and Materials Processing*. Texto consultado, resumo e resultados.

A montagem estudada relaciona fabricação, ajuste dimensional e força de deslizamento. Separe folga nominal, erro de forma e resistência ao movimento. Para uma junta nova confira orientação, superfícies em contato e caminho de inserção. A geometria cilíndrica estudada não fixa a folga de uma trava de outra forma.

### F5 • Dados do fabricante e método estrutural

[Bambu Lab, PLA Basic, TDS V3.0](https://store.bblcdn.com/s1/default/58b85d0f3db94878854a28fdb8a0006e/Bambu_PLA_Basic_Technical_Data_Sheet.pdf), páginas 2 a 4 verificadas. [Dados e limites de uso](../../materiais-fdm/references/pla-basic.md) e [ensaio estrutural](../../estruturas-fem/references/pecas-fdm.md). A ficha descreve propriedades típicas e o preparo das amostras. Preserve em cada cálculo a distinção entre condições do ensaio, processo fatiado e dados medidos da peça.

### F6 • Tempo, peso e preenchimento

M. Moradi et al., 2023. [Correlation between Infill Percentages, Layer Width, and Mechanical Properties in Fused Deposition Modelling of Poly-Lactic Acid 3D Printing](https://doi.org/10.3390/machines11100950). *Machines*. Método consultado, seção 2. [Texto local](artigos/F6.xml).

Os autores investigaram preenchimento e largura de camada em corpos de tração de PLA numa Ultimaker 3. Verifique como o artigo define largura antes de comparar com altura de camada. Para economizar tempo ou massa, separe a contribuição de trajetórias internas e externas. Meça tempo e quantidade em cada fatiamento e avalie a função mecânica separadamente. Este trabalho não fornece o ajuste ótimo para a máquina do projeto.

### F7 • Padrão de preenchimento e tração

T. D. Harpool et al., 2021. [Evaluation of the Infill Design on the Tensile Response of 3D Printed Polylactic Acid Polymer](https://doi.org/10.3390/ma14092195). *Materials*. Método consultado, seção 2. [Texto local](artigos/F7.xml).

Compare o desenho interno, a massa efetiva e a orientação em relação ao esforço. O ensaio de tração de corpos ASTM D638 não reproduz a flexão de uma tampa ou a concentração de tensão numa abertura. Verifique o caminho da carga e as seções críticas da própria peça.

### F8 • Flexão, seção crítica e posição da nervura

D. Roylance, [Mechanics of Materials, seção 4.3, Beam Displacements](https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Mechanics_of_Materials_%28Roylance%29/04%253A_Bending/4.03%253A_Beam_Displacements). Trecho consultado sobre relação entre momento, curvatura e rigidez EI.

Em balanço com pressão distribuída uniforme, o momento cresce na direção do engaste. Compare o segundo momento de área da seção nessa região e na abertura. A hipótese é que levar o reforço até o apoio reduza a flexão. Teste no mesmo perfil e com as mesmas cargas, depois verifique a sensibilidade ao perfil. A teoria de vigas orienta a hipótese. Para placas, anisotropia, furos e nervuras excêntricas confira a distribuição de rigidez e a convergência no modelo aplicável. Não derive uma resistência à ruptura da rigidez.

## Métodos numéricos, experimentos e incerteza

### N1 • Erro de discretização

I. B. Celik et al., 2008. [Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications](https://doi.org/10.1115/1.2960953). *Journal of Fluids Engineering*. Resumo e registro bibliográfico. O procedimento organiza estimativas da incerteza de discretização. Antes de aplicá-lo, verifique a sequência de refinamento, as grandezas de interesse e o comportamento da solução. [Orientação operacional de convergência espacial da NASA](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html), texto consultado.

### N2 • Refinamento com dispersão

L. Eça e M. Hoekstra, 2014. [A procedure for the estimation of the numerical uncertainty of CFD calculations based on grid refinement studies](https://doi.org/10.1016/j.jcp.2014.01.006). *Journal of Computational Physics*. Resumo do editor.

O método trata sequências de refinamento sistemático e ajusta o comportamento do erro. Se a tendência oscila, preserve os pontos, examine dispersão e outras fontes de erro e decida se é preciso ampliar a sequência. Não extraia uma precisão percentual de duas malhas próximas ou de uma extrapolação monotônica inadequada.

### N3 • Convergência, verificação e validação

NASA Glenn, tutorial de verificação e validação. Textos consultados sobre [convergência iterativa](https://www.grc.nasa.gov/www/wind/valid/tutorial/iterconv.html) e [validação](https://www.grc.nasa.gov/www/wind/valid/tutorial/valassess.html). Antes de comparar discretizações, cheque a evolução da grandeza usada para decidir. Antes de alegar precisão física, compare com evidência experimental independente no domínio de aplicação. [Procedimento do laboratório](../../fluidos-cfd/references/malha-e-convergencia.md).

### N4 • Planejamento e propagação da incerteza

NIST/SEMATECH, [seção 5.2.1.2 do Engineering Statistics Handbook](https://www.itl.nist.gov/div898/handbook/pri/section2/pri212.htm), e NIST, [Technical Note 1297, apêndice A](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty). Textos consultados. A variação isolada pode perder interações. Uma mesma fonte de incerteza pode afetar as duas alternativas. Considere a covariância em comparações pareadas. Veja [campanhas](../../planejar-ensaios/references/campanhas.md) e [propagação](evidencia.md).

## Aerodinâmica de baixa velocidade e dinâmica

### A1 • Comparação de planadores em túnel e em voo

M. Koike e M. Ishii, 2009. [Aerodynamic Performance of Hand Launch Glider](https://doi.org/10.2322/jjsass.57.166). [Resumo do editor](https://www.jstage.jst.go.jp/article/jjsass/57/663/57_663_166/_article/-char/en). O trabalho examina modelos na vizinhança de Reynolds 20 mil e a consistência entre túnel de vento e planeio em ar calmo. Use o desenho do ensaio como referência metodológica. Igualdade aproximada de Reynolds não iguala perfil, razão de aspecto, centro de gravidade ou lançamento.

### A2 • Medição de estabilidade

D. V. Uhlig e M. S. Selig, 2011. [Stability and Control Characteristics of Micro Air Vehicles from Experimental Measurements](https://doi.org/10.2514/6.2011-3659). [Texto dos autores](https://m-selig.ae.illinois.edu/pubs/UhligSelig-2011-AIAA-2011-3659-MAVsMotionTracking.pdf), primeira página e resumo consultados. Os autores inferiram forças e momentos por rastreamento de voo em dois veículos a Reynolds abaixo de 25 mil. Houve diferença entre estabilidade estimada e observada. Não deduza amortecimento ou posição ótima do CG apenas da geometria.

### A3 • Separação e transição

B. F. Klose, G. R. Spedding e G. B. Jacobs, 2025. [Flow separation, instability and transition to turbulence on a cambered airfoil at Reynolds number 20 000](https://doi.org/10.1017/jfm.2025.212). *Journal of Fluid Mechanics*. Resumo consultado. [Trabalho anterior do grupo](https://arxiv.org/abs/2108.04910), resumo consultado. No perfil estudado, o estado do escoamento muda com a incidência. Examine separação e transiente quando a classificação variar com a velocidade. Não transfira o ângulo de transição a outro perfil.

### A4 • Perfil Ishii

M. Anyoji et al., 2014. [Computational and Experimental Analysis of a High-Performance Airfoil Under Low-Reynolds-Number Flow Condition](https://doi.org/10.2514/1.C032553). *Journal of Aircraft*. [Resumo institucional](https://kyushu-u.elsevierpure.com/en/publications/computational-and-experimental-analysis-of-a-high-performance-air/). Túnel e simulação de grandes escalas foram usados no perfil Ishii a Reynolds 23 mil. Empregue a comparação para avaliar detalhe geométrico e regime. Uma asa finita impressa com degraus de camada requer verificação própria.

### A5 • Seções triangulares

H. Hidaka e M. Okamoto, 2014. [An Experimental Study of Triangular Airfoils for Mars Airplane](https://doi.org/10.2322/tastj.12.Pk_21). *Aerospace Technology Japan*. Resumo do editor. Foram estudadas seções triangulares em baixo Reynolds em contexto de aeronave para Marte. Use como hipótese para uma comparação controlada de seção. O estudo não demonstra vantagem universal de asas triangulares, nervuras ou canais internos.

### A6 • Efeito solo

T. Lee e G. Lin, 2022. [Review of experimental investigations of wings in ground effect at low Reynolds numbers](https://doi.org/10.3389/fpace.2022.975158). *Frontiers in Aerospace Engineering*. Revisão, resumo e introdução consultados. Geometria e distância ao solo influenciam a comparação. Separe a condição geométrica de primeiro contato do efeito aerodinâmico de proximidade do solo. Evite uma correção universal nos metros finais.

### A7 • Referência experimental para extração de curvas

J. McArthur, 2008. [Aerodynamics of Wings at Low Reynolds Numbers: Boundary Layer Separation and Reattachment](https://sites.usc.edu/drydenwt/files/2023/05/mcarthur-thesis-2008.pdf). Tese, University of Southern California. PDF localizado e identificação conferida. Para a seção de placa plana, confira a seção 4.1 e as figuras 5.1 e 5.2 antes de extrair dados. A digitalização gráfica requer calibração dos eixos e distinção entre as varreduras. O ensaio de seção não valida por si só uma trajetória tridimensional.

### A8 • Equilíbrio e estabilidade

[Cornell, Static Longitudinal Stability and Control](https://courses.cit.cornell.edu/mae5070/StaticLongitudinal.pdf), [MIT, Controls and Stability](https://web.mit.edu/16.00/www/Stability_control.pdf) e [NASA, balanço de forças](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/vector-balance-of-forces-glider/). Notas e material didático consultados. Decida separadamente equilíbrio, tendência restauradora, amortecimento e alcance. [Aplicação à dinâmica](../../fluidos-cfd/references/voo.md).

### A9 • Turbulência de entrada em baixo Reynolds

Zhang et al., 2020. [Aerodynamic Characteristics of Different Airfoils under Varied Turbulence Intensities at Low Reynolds Numbers](https://doi.org/10.3390/app10051706). *Applied Sciences*. Método e comparação numérica consultados, seções 2 a 4. [Texto local](artigos/A9.xml).

O estudo confronta cálculos com dados de referência e varia a turbulência incidente. Se o desempenho mudar com a velocidade, confira Reynolds, transição, intensidade turbulenta e condições do experimento. A análise de perfil não inclui automaticamente rugosidade da impressão ou efeitos de ponta.

## Fontes para modelos estruturais e térmicos

- [Bower, Applied Mechanics of Solids, seção 8.1](https://solidmechanics.org/Text/Chapter8_1/Chapter8_1.php). Formulação de elasticidade por elementos finitos, cargas superficiais e vínculos. Trechos consultados. Apoia a modelagem do equilíbrio. A resistência de interfaces impressas requer dados específicos.
- [OpenSees, Newmark Integrator](https://opensees.github.io/OpenSeesDocumentation/user/manual/analysis/integrator/Newmark.html). Documentação do integrador. Aceleração média com gamma 0,5 e beta 0,25. A verificação do passo continua necessária. A lei de contato é uma entrada física separada.
- [MIT, transferência de calor por condução](https://ocw.mit.edu/courses/16-050-thermal-energy-fall-2002/87d9f4544b7fd64a77201382500d057c_10_part3.pdf#page=12). Referência para resistências em série e condução unidimensional. Consulte a condutividade da fabricação específica.

Aplicação e limites em [estruturas impressas](../../estruturas-fem/references/pecas-fdm.md).

## Seleção de métodos e ferramentas

Estas fichas orientam a investigação. [Comparação das skills e dos motores](../../planejar-ensaios/references/ferramentas.md). Os guias de software documentam operações. Use os artigos e controles aplicáveis para as conclusões físicas.

### M01 • OpenSCAD paramétrico e interfaces de montagem

Fixe a face de referência, o centro do furo e a direção de montagem que precisam permanecer invariantes. Associe os demais parâmetros a essas referências. Gere a dimensão pedida e os extremos de uso. Confira encaixe, interferência e limites em cada exportação. Uma vista pode esconder um furo fechado. Inspecione também o corte e o percurso de montagem. Consulte F4. Documentação de [âncoras do BOSL2](https://github.com/BelfrySCAD/BOSL2/wiki/Tutorial-Attachment-Basic-Positioning) e [restrições de montagem do CadQuery](https://cadquery.readthedocs.io/en/stable/assy.html), trechos consultados.

### M02 • Silhueta, escala e fidelidade da reprodução

Alinhe uma vista do modelo com a referência usando uma dimensão conhecida no mesmo plano. Compare o contorno em alturas de uso, furos e eixos funcionais. Se duas formas coincidirem de frente, use uma vista lateral ou seção para distinguir a profundidade. Preserve em separado a dimensão medida, a deduzida e a escolhida. A comparação de vistas em [print3d-designer](https://github.com/gjaloyan/print3d-designer) é um método de inspeção visual. Para encaixes, complete com medição dimensional e F4.

### M03 • Fechamento de aberturas camada por camada

Localize a primeira camada que cobre a abertura e a camada imediatamente anterior. Nas linhas de ponte confira ambos os apoios e o maior trecho livre. Verifique também contornos internos, suportes e linhas sem rótulo de ponte. Compare orientações ou um teto inclinado sob o mesmo perfil. Reavalie a folga e a seção útil. Consulte F3 para a flecha e F6 para consumo. [Guia de projeto FDM da Prusa](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135), seção sobre suportes. A capacidade de vencer o vão depende da deposição real.

### M04 • Singularidade, concentração de tensão e contato

Compare o pico local, uma grandeza em posição física fixa fora do ponto idealizado e a resposta global ao refinar a mesma região. Se apenas o pico cresce, confira o raio modelado e a área real de transferência de carga. Compare um contato distribuído equivalente em força e momento. Um pico crescente sozinho pede investigação. Para decidir sobre a peça, localize a seção crítica e confira orientação das camadas, reações e deslocamento. Consulte F1, F8 e N1. [Exemplos de singularidades em elementos finitos da COMSOL](https://www.comsol.com/blogs/singularities-in-finite-element-models-dealing-with-red-spots), texto técnico consultado.

### M05 • Referência de momento e convergência aerodinâmica

Registre eixos, sentido positivo, origem do momento, área, comprimento e condições de escoamento. Reexpresse momentos na mesma origem para isolar o efeito da forma. Use o CG de cada variante para avaliar sua dinâmica. Confira forças e momentos ao longo das iterações e entre malhas para cada condição que altera a escolha. Consulte N1, N3 e A8. [OpenFOAM forces](https://doc.openfoam.com/2306/tools/post-processing/function-objects/forces/forces/) e [forceCoeffs](https://doc.openfoam.com/2212/tools/post-processing/function-objects/forces/forceCoeffs/), documentação de outras versões para conceitos. Confira a sintaxe no motor instalado.

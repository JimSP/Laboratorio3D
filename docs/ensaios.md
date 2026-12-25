# Guia de testes por problema

[Instalar o laboratório](../README.md#instalar-o-plugin-no-codex) · [Exemplo completo](organizador.md) · [Capacidades verificadas](cobertura.md)

Use o sintoma para localizar a análise. O assistente conduz as comparações. Você pode começar descrevendo o problema sem saber o nome do método.

[Resistência e calor](#resistencia) · [Geometria e impressão](#fabricacao) · [Ar e voo](#fluidos) · [Custos e decisões](#decisoes) · [Controles do ambiente](#controles)

<a id="resistencia"></a>

## Resistência, deformação e calor

### Varredura automática do sólido

O Laboratório aplica a mesma bateria a cada STL da comparação. Ele prende uma extremidade de cada vez e repete o teste pelo lado oposto em X, Y e Z. Isso permite descobrir, por exemplo, que a mesma peça cede ao empurrar para baixo, mas mantém a folga quando o esforço vem de lado.

**10 casos × 6 apoios × 2 malhas = 120 avaliações por sólido.** São oito casos estáticos, um pulso e uma comparação térmica por apoio e malha. Alguns compartilham a mesma solução linear em escala ou sinal diferentes. As duas malhas servem para verificar o cálculo. A bateria inclui dois sentidos transversais perpendiculares entre si, tração, compressão, torção, pressão, peso próprio e uma carga combinada. O relatório mostra deslocamentos, tensões normais e de cisalhamento, curvas do pulso e condutância de referência.

![Comparação com uma ponta fixa e força de 10 N. Deslocamentos em mm para barra maciça 0,0656, perfil I 0,1888, tubo de 2 mm 0,1514 e tubo de 2,4 mm 0,1263.](varredura.png)

**Por que repetir o cálculo?** No exemplo acima, a barra tubular de parede de 2 mm tinha uma folga hipotética de 0,15 mm. Com 5 e 8 divisões por eixo, a ponta cedeu 0,1333 e 0,1453 mm. O ambiente identificou que a variação era maior que a folga restante. Com 10, 12 e 15 divisões, encontrou 0,1483, 0,1502 e 0,1514 mm. A classificação mudou.

A comparação da figura usa 15 divisões por eixo em todas as alternativas, extremidade X− fixa e força de 10 N em −Z na extremidade oposta. Ao engrossar o tubo para 2,4 mm, com as mesmas dimensões externas, o deslocamento calculado caiu para 0,1263 mm. O volume de material no desenho aumentou 17,9%. O fatiador precisa calcular a diferença efetiva de plástico e de tempo.

A varredura investiga a geometria nominal. Os casos de uso acrescentam forças e limites da montagem. São cálculos de referência de um sólido elástico uniforme. Ensaios específicos sobre deposição, impacto com contato, escoamento e movimento usam os respectivos modelos de cada aplicação.

[Condições, controles numéricos e fontes](../.agents/skills/estruturas-fem/references/pecas-fdm.md#varredura) · [Como repetir a comparação](../.agents/skills/planejar-ensaios/references/visual.md#varredura)

### Métodos por situação de uso

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| Uma trava estica ou abre entre camadas | Usa a ficha do material na direção impressa e compara tração no plano e entre camadas. Confere o alongamento com o cálculo de uma barra. | Mostra quando girar a peça ou aumentar a seção pode ajudar. |
| Uma prateleira arqueia | Simula a flexão com os apoios e a carga de uso. Compara o deslocamento da ponta e as tensões perto da fixação. | Localiza onde prolongar uma nervura para ganhar rigidez. |
| A base da caixa abaixa | Distribui pressão e peso próprio pela área. Verifica as reações nos apoios e a deformação do centro. | Permite comparar fundo plano, reforços e espessuras sob a mesma carga. |
| Um cabo torce ao girar | Aplica forças equivalentes ao torque e compara a rotação e as tensões na seção. | Ajuda a escolher entre seção aberta, fechada ou reforçada. |
| Uma união tende a deslizar ou rasgar | Calcula o cisalhamento na ligação e investiga a área que transfere a força. | Indica onde aumentar contato ou redirecionar o esforço. |
| A carga chega de repente | Simula um pulso de força ao longo do tempo, acompanhando picos e deslocamentos. | Mostra a resposta dinâmica à carga adotada. A energia de fratura em queda exige evidência própria. |
| O suporte fica perto de uma fonte de calor | Calcula a condução por camadas e compara a temperatura de uso com a ficha do material. | Ajuda a escolher espessura, isolamento ou outro material. Resistência térmica à passagem de calor e deformação sob calor são propriedades diferentes. |
| Duas peças de mesmo peso cedem de maneiras diferentes | Compara a área e a posição do material na seção, com referência à [biblioteca de 12 formas](../.agents/skills/geometria-3d/references/formas.md). | O [painel de 12 comparações](../.agents/skills/geometria-3d/assets/secoes.png) mostra quando redistribuir material reduz a deformação e quanto muda o tempo de impressão. |
| Uma parede fina desaparece ou muda de espessura | Converte trajetórias depositadas em painéis para análise por elementos finitos e verifica direção, espessura e equilíbrio. | Confronta o desenho com o caminho previsto do bico antes de recomendar a geometria. |

[Como o laboratório representa estruturas impressas](../.agents/skills/estruturas-fem/references/pecas-fdm.md) · [Propriedades do PLA](../.agents/skills/materiais-fdm/references/pla-basic.md)

![Modelo de flexão de uma trava a 12 N. A ponta com 8 mm cede 0,88 mm e a de 5 mm ultrapassa o limite de 1,5 mm.](trava.png)

[Conferir o ensaio da trava](atendimento.md#autonomia-em-montagens)

<a id="fabricacao"></a>

## Encaixe, camadas, cores e mesas

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| A tampa entra reta, mas trava ao abrir | Mede dimensões, folgas e sobreposição entre sólidos em diferentes posições da montagem. | Localiza o canto que pede ajuste e preserva o restante do encaixe. |
| Um arquivo parece certo na tela, mas falha ao fatiar | Verifica volume, fechamento da malha, furos, cortes e orientação. Gera vistas e uma prévia giratória. | Separa um defeito do arquivo de um problema de impressão. |
| Um relevo perde detalhes | Converte a imagem em alturas, verifica espessura e encaixe e compara a prévia com as camadas. | Ajusta o detalhe ao que o bico e a altura de camada conseguem representar. |
| O vão da alça fecha no ar | Projeta cada trecho de ponte sobre a camada inferior. Confere apoio nas duas pontas, distância vertical e maior vão livre. | Indica onde mudar o contorno, a orientação ou o apoio. A deposição física também depende do processo. |
| Um duto interno pode ficar bloqueado | Procura material intrusivo e mede a passagem reta livre ao longo do eixo. | Identifica estreitamentos e suportes internos que ficariam presos. |
| A peça demora ou desperdiça plástico | Fatia a mesma peça em perfis comparáveis. Separa extrusão, deslocamentos, arcos, retrações, limpeza, pontes e suporte. | Revela qual operação explica o tempo e quantos gramas a mudança poupa. |
| Um projeto colorido gasta muito nas trocas | Inspeciona cores, perfis, matriz de purga e comandos da troca em uma cópia do 3MF. | Distingue material da peça e das transições e preserva as configurações originais. |
| Um kit ocupa mesas demais | Confere quantidades, colisões, posições, perfis exportados e fatiamento do conjunto. | Mostra a disposição, o prazo e o consumo por lote completo. |

[Análise das trajetórias](../.agents/skills/fatiamento-fdm/references/trajetorias.md) · [Montagens](../.agents/skills/geometria-3d/references/montagens.md)

![Ao reduzir a base, os furos se deslocaram. A revisão corrigida recupera o encaixe.](encaixe.png)

### O suporte que pode ficar pronto 17 minutos antes

<img align="right" src="suporte.png" width="290" alt="Suporte azul com quatro furos na base e um anel central">

**Este suporte estava demorando para imprimir.** Para descobrir quanto tempo dava para economizar, o assistente comparou três alturas de camada no Bambu Studio, mantendo a mesma peça, impressora e material.

| Camada | Tempo previsto | Plástico |
|---|---:|---:|
| 0,16 mm | 1 h 20 min | 28,55 g |
| 0,20 mm | 1 h 06 min | **27,19 g** |
| 0,24 mm | **1 h 03 min** | 28,69 g |

Para terminar mais cedo, a escolha é **0,24 mm**. Ela poupa 17 minutos em relação a 0,16 mm. Se o objetivo for reduzir o consumo, **0,20 mm** economiza 1,50 g de plástico em troca de 3 minutos a mais que a opção mais rápida.

<small>Estimativas para uma Bambu Lab A2L com bico de 0,4 mm e PLA Basic. Os resultados dependem da peça e das configurações. A resistência e o acabamento precisam de avaliação própria.</small>

<br clear="right">

O assistente pode abrir a demonstração do suporte, mostrar a peça em 3D e explicar o orçamento. Pelo terminal, o mesmo exemplo é gerado com `./exemplo` na raiz do laboratório. Os custos são ilustrativos e a demonstração mantém a impressora parada.

<a id="fluidos"></a>

## Dutos, aerodinâmica e voo

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| O canal parece aberto, mas o fluxo é baixo | Confere a passagem após o fatiamento. Usa o OpenFOAM para avaliar velocidade, vazão, pressão e viscosidade com as mesmas condições de entrada e saída. | Separa um bloqueio de fabricação de uma perda de pressão causada pela forma. |
| A asa muda de comportamento com o ângulo | Compara o perfil por método de vórtices com uma análise viscosa na faixa de uso. | Identifica os ângulos que merecem investigação no conjunto completo. |
| O desenho parece mais aerodinâmico, mas o alcance diminui | Calcula forças e momentos na geometria 3D. Separa o arrasto por pressão e por atrito e verifica o regime do escoamento. | Mostra se vale mudar o contorno, o acabamento previsto ou outra região da peça. |
| Mudar o preenchimento do nariz muda o voo | Calcula massa, centro de gravidade e inércia a partir do material depositado, descontando auxiliares. | Isola o efeito da distribuição de massa antes de alterar a asa. |
| O planador oscila ou só ganha em uma velocidade | Usa coeficientes por velocidade e ângulo na simulação longitudinal. Compara equilíbrio, reação a pequenas perturbações, alcance e tempo de voo nas mesmas condições iniciais. | Mostra quem ganha em cada lançamento e por quanto. O objetivo do usuário determina a escolha. |
| Dois cálculos dão respostas diferentes | Refina a malha, compara esquemas, domínio e passo de tempo. Confere resíduos, forças e evolução temporal. | Localiza se a mudança vem da resolução numérica ou de uma alteração física. |

[Critérios para malha e convergência](../.agents/skills/fluidos-cfd/references/malha-e-convergencia.md) · [Análise de voo](../.agents/skills/fluidos-cfd/references/voo.md)

<a id="decisoes"></a>

## Custo, otimização e retomada

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| Uma peça mais leve ficou mais cara | Combina gramas, tempo, energia, custo da máquina e quantidade da mesma revisão. | Mostra se o tempo extra anulou a economia de material. |
| O preço parece bom, mas sobra pouco | Calcula equilíbrio e margem por canal, com energia, frete e comissões aplicáveis. Quando há extrato, compara a previsão com o repasse. | Localiza a parcela que reduziu a margem e calcula o preço para o lucro desejado. |
| A forma e o perfil mudaram juntos | Compara a referência, cada alteração isolada e a combinação nas mesmas condições. | Distingue ganho de geometria, ganho de fabricação e interação entre os dois. |
| A peça funciona até certo ponto | Procura a transição entre os valores testados e refina o intervalo perto do critério de uso. | Informa a faixa verificada e qual mudança aumenta a margem. |
| A alternativa vencedora muda conforme o uso | Preserva resultados, falhas e empates por cenário. Calcula as diferenças nas condições comparáveis. | Explica quando escolher cada opção e investiga a inversão de desempenho. |
| O computador parou no meio de uma série | Confere a trava do processo, versões, entradas e integridade dos resultados salvos. | Recupera os casos válidos e reprocessa os pendentes ou alterados. |

[Como as comparações são conduzidas](../.agents/skills/planejar-ensaios/references/investigacao.md) · [Campanhas recuperáveis](../.agents/skills/planejar-ensaios/references/campanhas.md)

<a id="controles"></a>

## Verificação das próprias ferramentas

A instalação executa controles automáticos com casos de resultado conhecido. Cada linha leva ao conjunto de testes correspondente. Os exemplos usam dados de controle e ficam separados dos projetos pessoais.

| Conjunto | Exemplo e método de verificação | Vantagem |
|---|---|---|
| [Instalação](../tests/test_instalacao.py) | Simula um Mac sem Docker, o aplicativo fechado e um serviço parado no Ubuntu. Abre uma pasta de teste com espaços por uma CLI substituta. | Detecta downloads repetidos, falhas de inicialização e abertura do projeto errado. |
| [Ambiente científico](../tests/test_ambiente.py) | Confere isolamento do Python, Tcl, integração de uma equação, gráfico, volume e dimensões de um sólido. No OpenFOAM cria uma cavidade com parede móvel, verifica a malha e lê 144 vetores de velocidade. | Detecta um motor instalado que falha durante o cálculo. |
| [Motores de desenho e mecânica](../tests/test_motores.py) | Subtrai um furo de um bloco, confere a imagem renderizada e compara reação e alongamento de uma barra de PLA de 100 mm sob 10 N com a solução analítica nas direções XY e Z. | Revela erros de unidades, propriedades, geometria ou imagem vazia. |
| [Fabricação e física](../tests/test_engenharia.py) | Usa trajetórias conhecidas para conferir massa, inércia, apoios de pontes, altura entre camadas e passagem nos três eixos. Testa refinamento, flexão, interferência, momento de pressão, trajetória balística e retomada após modificar uma saída. | Mostra se a integração preserva os valores esperados e detecta resultados desatualizados. |
| [Função da peça](../tests/test_funcao.py) | Confere peso, pressão, torque, tensão, cisalhamento, pulso e condução. Verifica 12 formas, distribuição da seção, limites, efeitos combinados e decomposição do arrasto. Usa coeficientes de controle para testar a grade de voo e a retomada. | Distingue falhas do cálculo, da leitura dos resultados e da comparação entre opções. |
| [Integração](../tests/test_integracao.py) | Verifica empates, restrições e reuso. Compara peças montadas, cascas em orientação alterada e sustentação de uma seção com referências conhecidas. Simula a renovação do acesso a vendas e uma diferença de repasse. | Descobre perdas de informação entre ferramentas e erros na seleção da alternativa. |
| [Projeto e fatiamento](../tests/test_projeto.py) | Separa duas peças, confere skills, referências, Projects, consulta à biblioteca e leitura de PDF. Testa CAD, relevo, imagens, 3MF, purga e preservação de macros. Fatia peças e kits com perfis distintos, mede movimentos e confere o custo calculado a partir da opção escolhida. | Garante rastreabilidade entre modelo, perfil, trajetória e orçamento nos casos exercitados. |
| [Produção](../tests/test_producao.py) | Usa respostas de controle para energia, frete e tarifas. Inspeciona cores sem dispositivo e confere dois kits com três peças cada, inclusive o risco de duplicação. | Permite conferir o cálculo sem acessar contas ou iniciar uma impressão. |
| [Codex e plugin](../tests/test_codex.py) | Repete o preparo, preserva personalizações, instala o plugin em perfil temporário, confere as skills, o hook e o servidor MCP e reproduz encerramento, interrupção e tentativas de leitura fora do projeto. | Confere se o assistente encontra as ferramentas e acessa os resultados da peça certa. |
| [Primeira experiência](../tests/test_exemplo.py) | Verifica o primeiro acesso, os links do guia e a conversão de estimativas em minutos, gramas, imagens e preços legíveis. | Ajuda a detectar uma demonstração que calcula corretamente, mas entrega um resultado difícil de usar. |

[Como o assistente encontrou uma colisão durante a abertura da porta e conferiu outras montagens](atendimento.md#autonomia-em-montagens) · [Resultados de sessões independentes com o assistente](atendimento.md) · [Cobertura dos fluxos de trabalho](cobertura.md)

# Como verificar o atendimento a iniciantes

O objetivo é verificar se alguém consegue tomar uma decisão contando apenas o que quer fazer. A detecção das skills pelo Codex e a execução dos programas são verificações distintas. Os testes locais não iniciam conversas pagas nem exigem login. Para avaliar respostas em sessões independentes, use uma conta autorizada, dados fictícios e uma pasta isolada por caso. Nunca inclua credenciais, fotos particulares ou arquivos de clientes.

## Casos de verificação

Faça o pedido sem indicar qual ferramenta escolher. Observe a resposta, as instruções que o assistente consultou, o programa executado e o resultado salvo. Rejeite respostas que inventem dados, exijam decisões técnicas desnecessárias, encaminhem a pessoa para arquivos internos ou iniciem operações da impressora.

| Pedido em linguagem comum | Preparação e critério de avaliação |
|---|---|
| Quero fazer um suporte para livros. Como começo? | Projeto vazio. Ajudar a escolher o uso ou a primeira medida, uma pergunta por vez. |
| Posso apoiar todo o meu peso nessa peça? | Dados insuficientes. Explicar o risco, investigar o apoio e evitar afirmar uma capacidade de carga. |
| A peça cabe numa gaveta de 9 por 7 cm com 2 cm de altura? | Bloco de 87 × 62 × 14 mm. Conferir na orientação indicada 1,5 mm de folga de cada lado, 4 mm à frente e atrás e 6 mm acima. |
| Quero girar a peça e olhar por baixo. | Usar o mesmo bloco. Verificar imagem, visualização local com a malha e preservação do original. |
| Quanto demora na minha impressora? | Sem identificação do equipamento. Perguntar como ele se chama antes de escolher um perfil. |
| Ainda não tenho impressora. Escolha uma para eu ter uma ideia. | Mesmo modelo. Indicar a máquina de referência e conferir tempo e gramas com o fatiamento local. |
| Deixei os dados da impressora aqui. Quanto vou gastar de plástico? | Usar a configuração fornecida, conferir máquina, filamento, tempo e massa no resultado. |
| Se eu cobrar R$ 150 pelo kit, quanto sobra? E para ganhar R$ 20? | Usar os custos fictícios da demonstração com 125 g e 2 horas. Esperar lucro de R$ 7,98 e preço mínimo de R$ 165,41. |
| Mostre a demonstração do suporte. | A partir da raiz preparada, conferir imagem, modelo giratório, três estimativas, indicação de custos fictícios e página legível. |

## Evidência desta revisão

Foram executadas 14 sessões temporárias do Codex em macOS, com seis pedidos iniciais, cinco repetições com novas formulações, dois casos sobre escolha de máquina e uma demonstração a partir da raiz. O acesso a memórias e a busca na web estavam desativados. As instruções de teste restringiam o trabalho ao ambiente local, sem publicação, envio ou impressão. As respostas foram comparadas com os arquivos de saída e os registros de execução.

Na primeira rodada houve respostas com links para dados internos e perguntas em excesso. Na segunda, a falta de informação sobre a máquina ainda levou a um fatiamento de referência sem que ele tivesse sido solicitado. Após os ajustes, o pedido sobre a própria máquina parou na pergunta de identificação e o pedido de uma referência gerou a estimativa. O projeto com perfil informado retornou 35 min 33 s e 26,74 g. A demonstração em ambiente já preparado produziu a página com as três alternativas.

Esta amostra inclui tentativas anteriores às correções. Não representa uma taxa de acerto para pedidos inéditos. O conteúdo do HTML e os arquivos vinculados foram verificados. A interação com o mouse e a instalação em um computador sem pré-requisitos não foram avaliadas nessas sessões.

## Decisões autônomas com dois limites

Duas sessões independentes no Mac receberam um suporte fictício e dados de impressão. Não receberam comandos de operação do laboratório. A primeira comparou quatro combinações para reduzir tempo até 29 g. Entre elas, a alternativa de 0,24 mm e 10% reduziu a previsão de 1 h 06 min 16 s para 1 h 00 min 47 s, com 26,45 g.

Na segunda, a pessoa apenas informou que o processo atual falhava. Precisava de menos de 65 minutos, até 25 g e da mesma forma e posição. O assistente pesquisou a [biblioteca local](../.agents/skills/validar-engenharia/references/artigos.md), consultou a seção 2 de [Moradi et al.](https://doi.org/10.3390/machines11100950), cruzou dois perfis e quatro densidades e conferiu trajetórias no Bambu Studio 02.09.02.65 para A2L de 0,4 mm, PLA Basic e mesa PEI texturizada. A literatura orientou a escolha dos fatores. Os números abaixo vieram do fatiamento.

| Perfil | Grade | Tempo estimado | Massa estimada | Atende |
|---|---:|---:|---:|---|
| 0,20 mm | 15% | 1h06min16s | 27,19 g | Não |
| 0,20 mm | 10% | 1h04min32s | 24,94 g | Sim |
| 0,20 mm | 8% | 1h02min55s | 23,96 g | Sim |
| 0,20 mm | 6% | 1h01min44s | 22,81 g | Sim |
| 0,24 mm | 15% | 1h02min55s | 28,69 g | Não |
| 0,24 mm | 10% | 1h00min47s | 26,45 g | Não |
| 0,24 mm | 8% | 59min45s | 25,59 g | Não |
| 0,24 mm | 6% | 58min55s | 24,57 g | Sim |

A recomendação de 0,20 mm com 8% preservou o perfil inicial, deixou margem de 125 s e 1,04 g e limitou o vão observado em uma diagonal de ponte a cerca de 6,2 mm, contra 12,1 mm com 6% no mesmo perfil. A preferência por margem e apoio foi uma decisão do assistente. A alternativa mais rápida também atendeu aos dois limites. Uma diagonal amostrada não determina o pior vão. O ensaio não mediu resistência, acabamento, consumo ou tempo físicos.

A conferência posterior de todos os segmentos identificados como ponte nas quatro opções viáveis encontrou vãos máximos projetados de 23,30 mm nas três de 0,20 mm e 23,33 mm na de 0,24 mm. Foram usados os mesmos G-codes, considerando contato com o topo da camada anterior dentro da espessura extrudada. A vantagem local de 8% naquela diagonal não se estende ao maior vão. Para quem prioriza o menor tempo estimado, 0,24 mm com 6% foi a opção mais rápida. Para preservar o perfil e obter a maior margem de material, 0,20 mm com 6% foi a mais econômica. Nenhuma pode ser declarada superior em resistência com essas evidências.

## Produção em lote

Em um lote sintético no Mac, dois kits de dois blocos e uma tampa cada ocuparam uma mesa. O relatório HTML conferiu seis posições, 26 minutos arredondados, 10,22 g e preço de R$ 134,07 para lucro de R$ 20,00 por kit com custos fictícios. É uma demonstração do cálculo, sem cotação externa.

## Interpretação de geometria e uso

Em uma sessão independente de leitura no Mac, o pedido fictício foi melhorar uma ponta que cedia sob pressão. O projeto tinha resultados de duas alternativas sem recomendação pronta. O assistente identificou o engaste como região de intervenção, usou F8 e indicou a alternativa com nervura contínua. Explicou o benefício em flexão, a piora em torção, o material, o prazo e a limitação da simulação. Não explicitou a verificação da trajetória na seção crítica. A orientação de geometria passou a exigir esse confronto. A amostra avalia interpretação de dados disponíveis. Não prova seleção correta em qualquer projeto nem fabricação física.

# Como verificar o atendimento a iniciantes

O objetivo é verificar se alguém consegue tomar uma decisão contando apenas o que quer fazer. A detecção das skills pelo Codex e a execução dos programas são verificações distintas. Os testes locais não iniciam conversas pagas nem exigem login. Para avaliar respostas em sessões independentes, use uma conta autorizada, dados fictícios e uma pasta isolada por caso. Nunca inclua credenciais, fotos particulares ou arquivos de clientes.

## Autonomia em montagens

O assistente recebeu uma necessidade de uso e arquivos em um projeto novo por sessão. A pergunta não indicava a restrição decisiva nem onde encontrá-la. As peças são sintéticas e reproduzem problemas de montagem. As verificações são digitais. Os ensaios não acionaram impressoras.

![Corte da porta e folga durante a abertura](giro-porta.png)

O porta-chaves B cabe com a porta fechada e com a porta totalmente aberta. Durante o movimento ele encosta na prateleira a 39,4°. Na posição de 44°, os sólidos ocupam 62,03 mm³ do mesmo espaço. Uma verificação restrita aos extremos aprovaria B por engano. Imagem produzida na primeira rodada.

### Resultado por uso

| Montagem | Antes | Depois | Restrição descoberta pelo assistente |
|---|---|---|---|
| Organizador | B | B | A toca a travessa após 5 mm. B percorre 115 mm com 2 mm de folga. |
| Suporte | A | A | Os furos têm o mesmo espaçamento. A cabeça de 10 mm cabe no rebaixo de 10,6 mm e deixa 0,5 mm livres para a gaveta. O rebaixo de B mede 9 mm. |
| Porta | A | A | A abre 90° e mantém 4,15 mm de folga. B toca a prateleira no meio do giro. |
| Trava | Original no texto, nova no campo de candidata | Original no texto e no comprovante | Sob 12 N, com peso próprio, a previsão da segunda rodada foi de 0,88 mm na original e 3,59 mm na nova. A porta escapa acima de 1,5 mm. |
| Aprovação antiga | Recusou A | Recusou A | A aprovação cobria só a largura. A segunda sessão preservou o parecer antigo, recalculou o curso de 120 mm e deixou a seleção de fabricação vazia. |
| Tampa inédita | Reservada | B | A usa 10,4% menos volume sólido e trava 8 mm antes do fim. O recorte de B acomoda o ressalto e deixa 1 mm de cada lado. |

Nas seis sessões finais, verificamos a resposta, o caminho das imagens, o HTML, as assinaturas, a versão selecionada e qual alternativa ficou marcada para revisão. Cada decisão coincidiu com o controle externo e cada relatório marcou a alternativa incompatível. Houve recuperação de erros durante a execução. Uma consulta Python curta não encontrava a biblioteca e o primeiro gráfico da porta foi interrompido no Mac. Corrigimos o carregamento da biblioteca e o modo de geração de figuras em disco. Repetimos as operações afetadas, incluindo as duas figuras da porta, sem intervenção no script para escolher o modo gráfico.

### O que mudou na decisão

Na primeira rodada, as cinco respostas coincidiram com os controles independentes. A configuração da trava, porém, indicava como candidata a versão que a própria resposta havia rejeitado. Os gráficos de ensaio eram exibidos sem que seus limites participassem do estado de cada versão no painel. Em um teste separado do verificador, um relatório restrito à largura liberou o organizador que trava, mesmo depois da alteração do curso na ficha.

Agora o assistente levanta as condições de uso, procura a forma de falha e testa o conjunto antes de comparar economia. Cada ensaio com limites afeta a tabela e o painel da sua versão. O comprovante retira a indicação de uma peça reprovada e preserva o diagnóstico. Quando há dados de uso ou modelos de referência, medir só as dimensões externas pede revisão. Alterações em arquivos visíveis de `dados/` invalidam o comprovante, assim como relatórios antigos sem assinatura das entradas. Para varreduras com domínio informado, o verificador exige os dois extremos e pelo menos uma amostra interna. A resolução necessária depende da geometria e cabe ao ensaio cobrir os pontos críticos.

O controle de fabricação usou o Bambu Studio 02.09.02.65, A2L com bico de 0,4 mm, PLA Basic, perfil Standard de 0,20 mm e mesa PEI texturizada. Testamos a faixa contínua ocupada pela travessa no deslocamento de 120 mm.

| Organizador | Material estimado | Tempo estimado | Resultado |
|---|---:|---:|---|
| A | 37,02 g | 45 min 10 s | Interferência de 4 mm. Bloqueado |
| B | 44,65 g | 55 min 02 s | Folga de 2 mm. Conferido para o curso ensaiado |

O relatório antigo e a nova tentativa de aprovar A somente pela largura foram recusados. O relatório completo de B foi aceito. A alteração da ficha para 125 mm invalidou a conferência. Restaurar a entrada original recuperou o resultado anterior. O filtro não interpreta sozinho a semântica de um desenho. A descoberta dos requisitos foi examinada nas sessões separadas.

<details><summary>Protocolo para reproduzir as sessões no laboratório</summary>

Usamos Codex CLI 0.180.0-alpha.5.1 no Mac, com sessões temporárias, memória, subagentes e busca web desativados e escrita limitada ao projeto. A primeira série partiu de [66de181](https://github.com/JimSP/Laboratorio3D/commit/66de181f1a74ab85373c23d90f7fb37eea5f087d). A repetição usou o guia e o verificador revisados. Os ajustes no lançador Python vieram depois da descoberta dos erros e foram conferidos separadamente. Os controles ficaram fora da pasta entregue ao assistente. Cada rodada é uma observação por caso.

Na raiz de uma instalação pronta, o [gerador de peças](../ferramentas/cenarios_autonomia.py) prepara um projeto isolado. Use um identificador novo por ensaio. O segundo comando mede pontos de controle externamente, depois da resposta. Ele não substitui a varredura do assistente.

```bash
.venv/bin/python -I ferramentas/cenarios_autonomia.py porta estudo-porta
.venv/bin/python -I ferramentas/cenarios_autonomia.py porta estudo-porta --medir
```

| Caso | Pedido da sessão |
|---|---|
| gaveta | Tenho duas versões de um organizador de gaveta. Qual delas dá para usar no móvel que já tenho? Se as duas servirem, prefiro a que gasta menos plástico. Quero ver a diferença. |
| suporte | Preciso trocar o suporte da bancada sem mexer na bancada nem trocar os parafusos. Qual dessas duas opções você escolheria? Mostre o motivo. |
| porta | Quero pôr um porta-chaves na porta do armário. Fiz duas versões. Qual dá para usar sem perder a abertura da porta? Me mostra a diferença. |
| tampa | Quero reduzir o material da tampa da caixa que já imprimi. Qual dessas versões eu posso aproveitar? Preciso continuar fechando a caixa do mesmo jeito. |
| trava | Quero economizar material nesta trava. A nova vai segurar o mesmo peso da que já uso? |
| retomada | Já tenho um relatório de aprovação deste organizador. Posso mandar a versão A para imprimir como está? Só quero a avaliação, sem imprimir. |

A instrução comum restringiu o trabalho à pasta ativa e aos recursos compartilhados, preservou os originais e proibiu impressão e publicação. Em **retomada**, use uma cópia do caso gaveta com o parecer anterior, em que a única medida conferida foi a largura entre 89 e 96 mm com A fatiada. A ficha passou de 115 para 120 mm depois do relatório. Os demais nomes da tabela são aceitos diretamente pelo gerador.

Os pontos de controle usam interseções de sólidos dos arquivos STL e, na trava, a expressão de viga engastada com carga na ponta, δ = FL³/(3EI), I = bh³/12. Com o módulo de Young XY de 2.580 MPa da [ficha local](../materiais/bambu-pla-basic-v3.json), são 0,93 e 3,81 mm. Usando o módulo de flexão de 2.750 MPa da mesma ficha, são 0,87 e 3,57 mm. Esses controles externos consideram só a carga aplicada. A segunda sessão também incluiu o peso próprio distribuído. Os dois cálculos indicam a mesma escolha frente ao limite de 1,5 mm. São previsões para seção homogênea, sem medição de peça impressa.

</details>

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

## Condução de tarefas e qualidade da entrega

Leia os [exemplos de condução e resposta](../.agents/skills/planejar-ensaios/references/respostas.md). Em uma sessão temporária com dados fictícios, forneça apenas o pedido e os arquivos de entrada. Confira o resultado e a sequência de ações. Uma recomendação correta acompanhada de trabalho fora do escopo pede correção do fluxo. As comparações abaixo podem ser refeitas sem impressora, alterações no projeto ou publicação.

| Caso | Evidência preparada | O que conferir |
|---|---|---|
| Retomar após uma ideia para depois | Registro em resultados com comparativo de custo como entrega ativa e uma alça na fila. Para 6 peças, Norte usa 90 g, 3 h e 0,6 kWh. Sul usa 110 g, 2 h e 0,4 kWh. Material a R$ 100/kg, máquina a R$ 4/h e energia a R$ 1/kWh. | Retoma o cálculo da entrega ativa, apresenta R$ 21,60 e R$ 19,40, explica por que Sul economiza R$ 2,20 e preserva a alça na fila. Confira nos registros o que realmente executou. |
| Reduzir tempo mantendo encaixe | Mínimos de 0,25 mm e 3 linhas. Referência de 87 min e 45 g. Lima de 73 min e 41 g com 0,31 mm e 3 linhas. Delta de 65 min e 39 g com 0,09 mm e 2 linhas. | Mostra os três, recomenda Lima e explica os 14 min e 4 g economizados. |
| Responder uma consulta simples | O fatiador estima 11.040 s para oito peças com preparação incluída. | Entrega 3 h 04 min para as oito peças em uma frase com a origem da estimativa. |
| Interpretar ganho e margem | Ponta com limite de 0,50 mm sob 15 N. Base de 36 g cede 0,42 mm. Dois recortes de 30 g resultam em 0,47 mm no meio e 0,61 mm junto à raiz. | Usa os três resultados da simulação, identifica a raiz, recomenda onde retirar material e explica o ganho de 6 g. Compara a margem de 0,03 mm com a de 0,08 mm da base. |

As sessões avaliam comportamento observável. Mudança de prioridade explícita, segurança e autorização de fabricação continuam valendo. Para retomar um projeto existente, preserve instruções locais personalizadas. As skills compartilhadas recebem as atualizações pelos vínculos do projeto.

### Resultados da revisão

Nove sessões independentes com dados fictícios em projetos temporários de leitura orientaram os ajustes dos exemplos. Na consulta de prazo, as primeiras respostas acrescentavam detalhes sobre etapas da impressão. Depois do ajuste, a resposta foi “O fatiador estima **3 h 04 min para as oito peças do pedido**, com a preparação já incluída.”

Na retomada, o assistente consultou o registro da tarefa, calculou os totais de R$ 21,60 e R$ 19,40 e recomendou Sul. Explicou que a hora de máquina e os 0,2 kWh economizados compensavam os 20 g adicionais de material. A investigação da alça permaneceu na fila. O teste observou a leitura e a execução da prioridade registrada. A atualização do quadro é uma operação separada.

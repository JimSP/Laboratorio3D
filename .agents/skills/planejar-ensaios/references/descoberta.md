# Descoberta a partir dos resultados

A pessoa define o uso e a decisão. O assistente opera o laboratório. Para uma pergunta simples, responda com os dados pertinentes. Para investigar ou melhorar, preserve o original e recupere primeiro o registro ativo e as evidências disponíveis.

## Encontrar uma operação

Na peça, `./python-lab .agents/skills/planejar-ensaios/scripts/explorar.py` mostra as operações compartilhadas. Para detalhar uma ou mais delas, acrescente as chaves indicadas. Caminhos com `@` identificam módulos e funções em `laboratorio3d`. Os demais são relativos à skill. Consulte apenas o que precisar para a próxima medição. O catálogo é um índice, e as condições observadas no projeto definem o estudo. Um efeito novo merece pesquisa e controle próprio.

## Medir antes de atribuir uma causa

1. Registre **função | condição | grandeza e unidade | referência | margem que importa**. Recupere o ciclo de uso, inclusive as interfaces e os extremos. Use a [bateria comum](visual.md#varredura) para todos os sólidos. Acrescente medições aplicáveis ao uso real. Uma avaliação comercial ou consulta conceitual pode partir de dados existentes.
2. Para uma campanha, identifique graus de liberdade reais no projeto. Defina níveis com base em medidas, tolerâncias, fontes e faixa de operação. Use o produto das condições fisicamente realizáveis e variantes comparáveis. Separe um fator por campo no primeiro nível dos dicionários de entrada. Identificadores, hashes e controles de versão ficam em `versao`. Valores aninhados contam como um único fator. Mantenha o mesmo método e unidade para cada resposta.
3. Use `campanha.decidir` para várias respostas ou `campanha.executar` para uma. O ambiente analisa todos os pares de fatores com quatro pontos comparáveis, inclusive dentro das variantes e dentro das condições. Consulte `descobertas` pelo MCP `consultar_campanha` ou execute `./python-lab .agents/skills/planejar-ensaios/scripts/explorar.py --campanha nome-da-pasta`. No relatório automático, consulte a mesma análise por malha em `resultados/fluxo/estado.json`.
4. Examine as respostas de cada cenário e as falhas. As diferenças significativas para a função, os limites atravessados e as inversões motivam a próxima investigação. A distribuição das medidas, o histórico e os extremos também podem revelar mecanismos quando há um único fator. Use o catálogo para localizar a operação que mede a grandeza observada e a biblioteca para construir hipóteses concorrentes.
5. Teste a hipótese que muda a decisão. Complete pontos ausentes quando forem admissíveis. Repita a comparação em condição independente ou resolução mais fina, controle incerteza e examine o efeito de uma alteração isolada. Retorne ao mesmo cenário e compare a correção com a referência. Reutilize as evidências equivalentes. Consulte [investigação](investigacao.md) para decidir o próximo passo.

## Interpretar os sinais

Use [o método apropriado à origem dos dados](../../validar-engenharia/references/evidencia.md#escolher-o-método-pelo-desenho-do-estudo). Na bateria, o campo `controle` compara os mesmos quatro pontos das duas malhas. Confira os grupos em que o sentido mudou e confronte a magnitude do efeito com a variação numérica.

Em cada grupo, `pontos` identifica [cenário, variante] de cada observação. A sequência é (x0,y0), (x1,y0), (x0,y1), (x1,y1). Subtraia a primeira resposta da segunda, depois a terceira da quarta. A diferença entre os dois efeitos é o contraste. Por exemplo, respostas 10, 8, 11 e 14 dão efeitos −2 e +3, contraste +5 e inversão. A evidência é local aos níveis, fatores fixos e unidades mostrados.

Os contadores incluem todos os quartetos comparáveis. `variacoes` inclui inversões e usa apenas proteção contra arredondamento aritmético. Os exemplos localizam o maior contraste absoluto de cada tipo para abrir a investigação. Leia a matriz original para as demais observações. Compare magnitude com erro numérico, dispersão e tolerância de uso antes de atribuir relevância. Uma interação na escala medida é um indício, cuja causa exige controle físico.

Dados ausentes, níveis repetidos e grades incompletas ficam identificados. Quatro pontos exigem a mesma grandeza calculada em conjunto. Resultados de motores separados só permitem investigar um acoplamento depois de verificar como a saída de um altera as entradas do outro e executar a comparação correspondente. Preserve o caso de referência e as condições constantes. Um rótulo de modelo identifica o conjunto de diferenças da revisão.

## Saída interna por descoberta

**Observação com unidade e condição → explicações possíveis → fonte ou controle discriminante → resultado do controle → consequência para a escolha e evidência vinculada.** Registre o controle decisivo na tarefa ativa. Apresente a recomendação por condição e o efeito medido em linguagem comum, com imagem e tabela conforme o tipo de entrega.

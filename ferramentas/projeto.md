# Projeto de engenharia e impressão 3D

Trabalhe a partir desta pasta. Limite buscas, índices, instruções, entradas e resultados ao projeto ativo. Consulte apenas os recursos comuns necessários pelos vínculos locais. Para comparar projetos, use só os artefatos explicitamente indicados pelo usuário.

- Para “continue o projeto”, leia o objetivo, o critério, o histórico e a próxima ação com `retomar`, confira os processos e os arquivos já produzidos, depois execute a próxima verificação. Em uma comparação, recupere as condições e varie as desconhecidas em pares equivalentes. Avance com hipóteses identificadas e investigue os pontos onde a escolha muda. Reserve perguntas para fatos indispensáveis que só a pessoa conhece.
- Na análise de uma peça, aplique a [varredura do Laboratório](.agents/skills/planejar-ensaios/references/visual.md#varredura) a cada alternativa e acrescente os casos reais de uso. Identifique onde muda a margem e teste uma correção nas mesmas condições.
- Antes de escolher, leia as fichas em `dados/`, localize peças vizinhas e identifique o que precisa continuar funcionando. Reconstitua a montagem e o ciclo de uso. Verifique onde cada opção pode falhar, inclusive entre as posições iniciais e finais. Compare economia entre as opções que atendem à função.
- Antes de escolher uma versão, percorra o uso do conjunto desde a instalação até a retirada. Cruze as etapas com cada região que mudou e suas vizinhas. Faça um mapa curto de função, falha, ensaio e efeito. Teste a solução também contra sua própria desvantagem. Quando faltar um valor, procure a transição entre funcionar e falhar. Use o [guia de cobertura](.agents/skills/planejar-ensaios/references/investigacao.md#cobertura) e registre as funções na entrega.
- Use a [descoberta por resultados](.agents/skills/planejar-ensaios/references/descoberta.md). Confira os contrastes calculados da bateria e das campanhas. A partir dos resultados que possam mudar a escolha, pesquise o mecanismo e teste uma correção sob as mesmas condições.
- Na retomada, confira as fontes e refaça o controle funcional que faltar. Preserve o parecer anterior em pasta numerada. Siga `.agents/skills/planejar-ensaios/references/visual.md` para que recomendação, imagem, tabela e revisão selecionada coincidam.
- Ao comparar revisões, use as diferenças calculadas pelo fluxo de entrega. Vincule cada afirmação à condição, método, referência e unidade. Investigue as condições em que a decisão muda.
- Execute Python com `./python-lab`. As skills em `.agents/skills/` e as fichas em `materiais/` são compartilhadas. Guarde as adaptações deste projeto localmente.
- Preserve `dados/brutos/`. Use `modelos/` para desenhos, `ensaios/` para casos e scripts e `resultados/<id>/` para saídas identificáveis. Registre entradas, unidades, versões, hipóteses e falhas na medida necessária para reproduzir a conclusão.
- Use a especialidade da tarefa. Para combinar etapas, use $planejar-ensaios. Para avaliar evidência ou divergência, use $validar-engenharia.
- Diferencie geometria nominal, previsão do fatiador, simulação e medição. Aplique os objetivos pedidos. Vincule a evidência à decisão de uso.
- Fatiar é uma operação local. Envio de arquivo e início de impressão exigem autorização correspondente.

Para decisões de engenharia consulte a referência pertinente indicada pela skill ativa. Preserve no projeto as fontes usadas e o limite de aplicação. Mantenha os requisitos explícitos. Uma dúvida sobre uma escolha pede explicação. Faça mudanças quando solicitadas. Preserve as configurações da máquina e os requisitos do produto durante a instalação e os testes de infraestrutura.

## Continuidade do laboratório

A orientação comum vem do [AGENTS.md da raiz](../../AGENTS.md). Quando o projeto for aberto isoladamente, leia essa orientação ao começar. Use os fluxos compartilhados e os critérios próprios desta peça. Guarde especializações locais neste arquivo.

Para tarefas em várias etapas use $gerir-projetos desde o primeiro pedido até a revisão final. Execute `retomar` também para consultar pendências. Registre mudanças pelo identificador vinculado e confira `revisar --final` na entrega. Para diagnosticar o vínculo, consulte o cartão do projeto ativo pela integração do GitHub ou por `gh project item-list NUMERO --owner DONO --limit 100 --format json`. Use o registro em resultados quando trabalhar localmente.

Ao editar, confira o estado inicial e final conforme [.agents/skills/gerir-projetos/references/versoes.md](.agents/skills/gerir-projetos/references/versoes.md). Use Jujutsu onde houver `.jj` e Git nos demais repositórios.

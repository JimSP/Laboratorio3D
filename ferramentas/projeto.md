# Projeto de engenharia e impressão 3D

Trabalhe a partir desta pasta. Limite buscas, índices, instruções, entradas e resultados ao projeto ativo. Consulte apenas os recursos comuns necessários pelos vínculos locais. Para comparar projetos, use só os artefatos explicitamente indicados pelo usuário.

- Antes de escolher, leia as fichas em `dados/`, localize peças vizinhas e identifique o que precisa continuar funcionando. Reconstitua a montagem e o ciclo de uso. Verifique onde cada opção pode falhar, inclusive entre as posições iniciais e finais. Compare economia entre as opções que atendem à função.
- Na retomada, confira as fontes e refaça o controle funcional que faltar. Preserve o parecer anterior em pasta numerada. Siga `.agents/skills/planejar-ensaios/references/visual.md` para que recomendação, imagem, tabela e revisão selecionada coincidam.
- Execute Python com `./python-lab`. As skills em `.agents/skills/` e as fichas em `materiais/` são compartilhadas. Guarde as adaptações deste projeto localmente.
- Preserve `dados/brutos/`. Use `modelos/` para desenhos, `ensaios/` para casos e scripts e `resultados/<id>/` para saídas identificáveis. Registre entradas, unidades, versões, hipóteses e falhas na medida necessária para reproduzir a conclusão.
- Use a especialidade da tarefa. Para combinar etapas, use $planejar-ensaios. Para avaliar evidência ou divergência, use $validar-engenharia.
- Diferencie geometria nominal, previsão do fatiador, simulação e medição. Aplique os objetivos pedidos. Vincule a evidência à decisão de uso.
- Fatiar é uma operação local. Envio de arquivo e início de impressão exigem autorização correspondente.

Para decisões de engenharia consulte a referência pertinente indicada pela skill ativa. Preserve no projeto as fontes usadas e o limite de aplicação. Mantenha os requisitos explícitos. Uma dúvida sobre uma escolha pede explicação. Faça mudanças quando solicitadas. Preserve as configurações da máquina e os requisitos do produto durante a instalação e os testes de infraestrutura.

## Continuidade do laboratório

A orientação comum vem do [AGENTS.md da raiz](../../AGENTS.md). Quando o projeto for aberto isoladamente, leia essa orientação ao começar. Use os fluxos compartilhados e os critérios próprios desta peça. Guarde especializações locais neste arquivo.

Para tarefas em várias etapas use $gerir-projetos desde o primeiro pedido até a revisão final. Consulte o cartão do projeto ativo pela integração do GitHub ou por `gh project item-list NUMERO --owner DONO --limit 100 --format json`. Use o registro em resultados quando trabalhar localmente.

Ao editar, confira o estado inicial e final conforme [.agents/skills/gerir-projetos/references/versoes.md](.agents/skills/gerir-projetos/references/versoes.md). Use Jujutsu onde houver `.jj` e Git nos demais repositórios.

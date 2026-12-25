# Projeto de engenharia e impressão 3D

Trabalhe a partir desta pasta. Limite buscas, índices, instruções, entradas e resultados ao projeto ativo. Consulte apenas os recursos comuns necessários pelos vínculos locais. Para comparar projetos, use só os artefatos explicitamente indicados pelo usuário.

- Execute Python com `./python-lab`. As skills em `.agents/skills/` e as fichas em `materiais/` são compartilhadas. Guarde as adaptações deste projeto localmente.
- Preserve `dados/brutos/`. Use `modelos/` para desenhos, `ensaios/` para casos e scripts e `resultados/<id>/` para saídas identificáveis. Registre entradas, unidades, versões, hipóteses e falhas na medida necessária para reproduzir a conclusão.
- Use a especialidade da tarefa. Para combinar etapas, use $planejar-ensaios. Para avaliar evidência ou divergência, use $validar-engenharia.
- Diferencie geometria nominal, previsão do fatiador, simulação e medição. Aplique os objetivos pedidos. Indique o que ficou sem verificar.
- Fatiar é uma operação local. Envio de arquivo e início de impressão exigem autorização correspondente.

Para decisões de engenharia consulte a referência pertinente indicada pela skill ativa. Preserve no projeto as fontes usadas e o limite de aplicação. Mantenha os requisitos explícitos. Uma dúvida sobre uma escolha pede explicação e não autoriza por si só mudanças. A instalação do laboratório e os testes de infraestrutura não devem alterar configurações da máquina nem adicionar regras ao produto.

## Retomada com GitHub Projects

Use o quadro do GitHub Projects vinculado ao repositório para acompanhar entregas. Antes de iniciar ou retomar trabalho com várias etapas, confira os cartões do escopo ativo. Use a integração do GitHub ou a CLI `gh project item-list NUMERO --owner DONO --limit 100 --format json`. Consulte o vínculo na aba Projects do repositório. Em clones sem gh no PATH, consulte também `.cache/bin/gh` da raiz do laboratório.

- Reaproveite o cartão existente. Registre o pedido, estado observado, próximo passo, critério de conclusão e links verificáveis. Mantenha pendências anteriores quando chegarem novas solicitações. Uma pergunta não autoriza abrir outra frente de desenvolvimento.
- Atualize o status ao iniciar, testar, interromper ou concluir. Em caso de interrupção, deixe o ponto de retomada e a pendência exata. Ao revisar, confira o código publicado, os testes e o que ficou apenas localmente.
- Use Done só com evidência do critério atendido. Vincule o commit e o teste quando houver. Diferencie implementação local, publicação, verificação em clone e validação física. Não reabra itens descartados sem pedido.
- Respeite o escopo do quadro e as autorizações. Não publique dados privados, configurações pessoais, nomes ou resultados de projetos de terceiros. Trabalhe apenas nos cartões pertinentes. Se não houver acesso, explicite a limitação e prossiga com o trabalho local. Não crie quadros duplicados, não troque a conta e não altere permissões automaticamente.

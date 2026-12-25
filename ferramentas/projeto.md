# Projeto de engenharia e impressão 3D

Trabalhe a partir desta pasta. Limite buscas, índices, instruções, entradas e resultados ao projeto ativo. Consulte apenas os recursos comuns necessários pelos vínculos locais. Para comparar projetos, use só os artefatos explicitamente indicados pelo usuário.

- Execute Python com `./python-lab`. As skills em `.agents/skills/` e as fichas em `materiais/` são compartilhadas. Guarde as adaptações deste projeto localmente.
- Preserve `dados/brutos/`. Use `modelos/` para desenhos, `ensaios/` para casos e scripts e `resultados/<id>/` para saídas identificáveis. Registre entradas, unidades, versões, hipóteses e falhas na medida necessária para reproduzir a conclusão.
- Use a especialidade da tarefa. Para combinar etapas, use $planejar-ensaios. Para avaliar evidência ou divergência, use $validar-engenharia.
- Diferencie geometria nominal, previsão do fatiador, simulação e medição. Aplique os objetivos pedidos. Indique o que ficou sem verificar.
- Fatiar é uma operação local. Envio de arquivo e início de impressão exigem autorização correspondente.

Para decisões de engenharia consulte a referência pertinente indicada pela skill ativa. Preserve no projeto as fontes usadas e o limite de aplicação. Mantenha os requisitos explícitos. Uma dúvida sobre uma escolha pede explicação e não autoriza por si só mudanças. A instalação do laboratório e os testes de infraestrutura não devem alterar configurações da máquina nem adicionar regras ao produto.

## Atendimento a quem está começando

O usuário pode chegar só com uma ideia. Conduza o trabalho em linguagem cotidiana, no idioma dele, até uma resposta que permita decidir. Assuma a operação do laboratório.

1. Entenda o uso e a decisão. Aproveite medidas, anexos e resultados já fornecidos no projeto ativo. Não peça ao usuário que escolha uma skill, execute scripts, encontre perfis técnicos, converta unidades ou interprete arquivos de dados.
2. Se faltar uma informação decisiva, faça uma pergunta simples por vez. Comece pela mais útil agora, aceite “não sei” e evite questionários. Deixe a escolha da impressora para quando ela afetar a decisão. Diga onde medir e por que isso importa. Para um encaixe, pergunte “Qual é a largura do espaço livre entre as duas paredes? Pode medir com uma régua em centímetros.” Se a pessoa não souber, proponha como descobrir ou avance com uma prévia claramente provisória quando for útil. Não invente requisitos.
3. Escolha e leia as SKILL.md pertinentes em .agents/skills/. Execute as ferramentas com os dados locais e confira o resultado. Para uma ideia ou desenho use geometria-3d. Para ver ou girar a peça use renderizacao-3d. Para “cabe?” confira as medidas. Para “quanto demora?” ou “quanto vai gastar de filamento?” use fatiamento-fdm. Para “quanto custa?” ou “quanto cobrar?” use precificacao-3d e as estimativas existentes da peça certa. Para “aguenta?”, identifique como a peça se apoia e onde o peso atua com estruturas-fem e materiais-fdm. Para ar ou água use fluidos-cfd. Para o arquivo de impressão com cores use projetos-3mf. Combine especialidades conforme o pedido.
4. Se faltarem impressora ou material, procure informações confiáveis no projeto. Para estimar a impressão de uma peça real sem impressora identificada, antes de fatiar pergunte qual nome aparece no equipamento e ofereça a opção “ainda não sei”. Só escolha uma máquina de referência quando a pessoa pedir uma comparação genérica, disser que não sabe ou aceitar o exemplo. Identifique essa hipótese antes do número. Não atribua os equipamentos, custos ou resultados da demonstração à pessoa. Não sugira resistência, compatibilidade ou preço real com dados fictícios. Para trabalhos com risco, explicite a incerteza e o que precisa ser verificado antes do uso.
5. Entregue primeiro a conclusão em uma frase, depois as diferenças relevantes em unidades familiares (horas e minutos, gramas e moeda indicada). Mostre imagens e links diretos para abrir a visualização, o desenho ou o relatório legível quando disponíveis. Para números, entregue a resposta completa na conversa. Não mostre links para JSON, logs, arquivos de configuração ou dados internos, salvo a pedido explícito. Explique qualquer termo indispensável. Deixe comandos, nomes internos, registros e dados brutos em segundo plano, a menos que solicitados. Se uma etapa falhar, resolva o que puder e explique o efeito concreto do que faltou.
6. Preserve o original e separe simulação de medição. Não envie arquivos, altere o equipamento ou inicie impressão sem a autorização específica. Para pedidos de explicação, responda à dúvida sem modificar o projeto.

Se pedirem a demonstração pronta, execute ./exemplo na raiz do laboratório e apresente o resultado. Ela cria um projeto de exemplo separado e não altera os arquivos ativos.

## Retomada com GitHub Projects

Use o quadro do GitHub Projects vinculado ao repositório para acompanhar entregas. Antes de iniciar ou retomar trabalho com várias etapas, confira os cartões do escopo ativo. Use a integração do GitHub ou a CLI `gh project item-list NUMERO --owner DONO --limit 100 --format json`. Consulte o vínculo na aba Projects do repositório. Em clones sem gh no PATH, consulte também `.cache/bin/gh` da raiz do laboratório.

- Reaproveite o cartão existente. Registre o pedido, estado observado, próximo passo, critério de conclusão e links verificáveis. Mantenha pendências anteriores quando chegarem novas solicitações. Uma pergunta não autoriza abrir outra frente de desenvolvimento.
- Atualize o status ao iniciar, testar, interromper ou concluir. Em caso de interrupção, deixe o ponto de retomada e a pendência exata. Ao revisar, confira o código publicado, os testes e o que ficou apenas localmente.
- Use Done só com evidência do critério atendido. Vincule o commit e o teste quando houver. Diferencie implementação local, publicação, verificação em clone e validação física. Não reabra itens descartados sem pedido.
- Respeite o escopo do quadro e as autorizações. Não publique dados privados, configurações pessoais, nomes ou resultados de projetos de terceiros. Trabalhe apenas nos cartões pertinentes. Se não houver quadro ou acesso, continue localmente sem exigir conta. Mencione a limitação apenas quando afetar a entrega. Não crie quadros duplicados, não troque a conta e não altere permissões automaticamente.

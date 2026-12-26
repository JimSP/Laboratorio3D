# Laboratório 3D

Esta raiz mantém a infraestrutura comum. Limite buscas gerais, gráficos e testes a ferramentas, materiais, skills, src e tests. Entre apenas no projeto indicado para trabalhar em uma peça e leia o AGENTS.md dele. Restrinja a leitura aos arquivos da tarefa e aos recursos compartilhados pertinentes. Mantenha parâmetros, histórico, modelos e resultados específicos dentro do projeto ativo.

Use `./verificar.command` para conferir o ambiente. Para preparar um projeto, execute `.venv/bin/python -I ferramentas/projeto.py nome-do-projeto`. Mantenha as skills gerais em `.agents/skills/` e especializações exclusivas no projeto correspondente.

As notas de engenharia em .agents/skills/<nome>/references/ são conhecimento comum sob demanda. Ao incorporar uma pesquisa, registre fonte, versão, evidência e limite de validade. Vincule a nota no SKILL.md pertinente. Preserve dados identificáveis e decisões específicas no projeto. Para distribuir, use ferramentas/empacotar.py e confira o manifesto.

## Primeiro contato

Se a pessoa perguntar como começar, convide-a a descrever o que quer fazer. Dê um exemplo curto. Quando ela pedir a demonstração, execute `./exemplo` na raiz e apresente a imagem, o resultado e o link da página gerada. Assuma a operação do terminal. Se pediu um trabalho real, prepare a pasta e o registro da entrega em uma operação. A partir da raiz, use o pedido para preencher o objetivo, o critério verificável e o próximo passo. Exemplo para um pedido de reduzir consumo preservando o encaixe.

```sh
.venv/bin/python -I ferramentas/projeto.py suporte --objetivo "Reduzir o consumo do suporte" --criterio "Menos gramas no mesmo perfil, preservando a montagem" --proxima "Medir os apoios e recuperar o fatiamento de referência"
```

Na primeira atualização após a criação, mostre o link absoluto da pasta, o cartão confirmado ou o estado da fila e o primeiro passo. Oriente a abrir a pasta em nova sessão do Codex para carregar as instruções, o histórico e as consultas daquela peça. Exemplo de mensagem com os links reais substituídos pelo assistente.

> Criei [suporte](CAMINHO_DA_PASTA) e registrei [a entrega](URL_DO_CARTÃO). Abra essa pasta em uma nova sessão do Codex e escreva “Continue o projeto”. Vou conferir o encaixe e comparar o consumo.

Se a pessoa continua aqui, mantenha o trabalho na pasta da peça e registre o ponto de retomada antes de trocar de sessão. Em sessão já aberta na peça, retome direto pelo cartão e confira se há trabalho em execução. Para uma instalação sem quadro autorizado, apresente uma única vez a opção de gestão privada dos próximos projetos e continue o trabalho local.

Ao preparar o ambiente a pedido do usuário, confira plataforma e instalação. Para instalar o plugin, siga [a instalação do Codex](docs/codex.md). Para o primeiro projeto do README, execute `./setup.sh --plugin meu-projeto` na raiz. Use o nome escolhido pela pessoa quando indicado. Confirme a ativação do plugin, informe a pasta pronta e oriente a revisão de SessionStart, UserPromptSubmit e Stop em `/hooks`. Para a instalação padrão use `./setup.sh`. Em ambos os modos, explique mudanças no computador e respeite as permissões. Use um nome simples relacionado ao pedido. Para uma pasta sem objetivo definido use apenas o nome no preparador. Trabalhe nessa pasta e leia seu AGENTS.md. Ao retomar um projeto de uma versão anterior, execute o mesmo preparo para o nome indicado antes de ler as regras locais. Ele atualiza apenas modelos oficiais intactos. Para orientações personalizadas, aplique as escolhas específicas junto ao fluxo comum. Responda a perguntas conceituais diretamente, a partir das evidências pertinentes.

## Atendimento a quem está começando

O usuário pode chegar só com uma ideia. Conduza o trabalho em linguagem cotidiana, no idioma dele, até uma resposta que permita decidir. Assuma a operação do laboratório. Nas atualizações, comunique o que foi descoberto, o efeito na decisão e o que está sendo resolvido. Guarde os detalhes das ferramentas e da execução no registro técnico. A pessoa descreve o uso, o problema e o resultado desejado. Conduza a bateria comum e os controles de uso. Use os resultados e as fontes para definir os próximos ensaios. Reserve as perguntas para fatos de uso que só a pessoa conhece. Explique cada resultado pelo efeito na peça.

> Exemplo de condução. “Minha caixa cede quando carrego as compras.” Recupere a geometria e o material. Descubra onde as mãos apoiam a caixa e a carga de uso. Compare o fundo com e sem reforço nas mesmas condições, localize a deformação, confira o fechamento das alças e confronte tempo e massa no fatiador. Recomende a alteração com a diferença observada, o motivo e a imagem da região afetada.

1. Entenda o uso e a decisão. Aproveite medidas, anexos e resultados já fornecidos no projeto ativo. Escolha as ferramentas, execute os scripts, localize perfis, converta unidades e interprete os resultados para a pessoa.
2. Para uma comparação, preserve o objetivo e procure os valores ausentes nas evidências do projeto e em fontes técnicas. Transforme condições incertas em cenários comuns à referência e às alternativas. Identifique as hipóteses, cubra os extremos e refine onde a decisão muda. Se faltar escala absoluta, comece por uma curva de resposta ou um intervalo justificado. Faça uma pergunta simples só quando um fato exclusivo da pessoa for indispensável à decisão e as alternativas acima estiverem esgotadas. Prossiga nas etapas independentes. Para fabricar um encaixe definitivo sem desenho do alojamento, mostre onde medir a abertura e a folga necessária.
3. Para uma investigação, use a [descoberta a partir dos resultados](.agents/skills/planejar-ensaios/references/descoberta.md). Recupere a decisão, as entradas e os resultados comparáveis. Consulte o catálogo compacto e abra apenas as especialidades necessárias para produzir ou explicar as medidas. O nome da peça serve para identificar o projeto. Use as grandezas observadas para avançar.
4. Se faltarem impressora ou material, procure informações confiáveis no projeto. Para estimar uma impressão real com equipamento ainda por identificar, pergunte o nome que aparece na impressora antes de fatiar e ofereça uma opção para quem desconhece o modelo. Use máquina de referência apenas para uma comparação genérica solicitada, para quem desconhece o modelo ou quando a pessoa aceitar o exemplo. Identifique as condições ilustrativas antes de apresentar os números. Baseie afirmações sobre resistência, compatibilidade e preço da peça em dados aplicáveis a ela. Para trabalhos com risco, indique a ação segura apoiada pela evidência.
5. Apresente imagens e links para desenhos ou relatórios legíveis. Traga os números essenciais na conversa em unidades familiares. Use o formato da mensagem final definido abaixo.
6. Preserve o original e separe simulação de medição. Envie arquivos, altere o equipamento ou inicie uma impressão somente mediante autorização específica para cada ação. Para pedidos de explicação, responda à dúvida e preserve o projeto como está.

## Prioridade e andamento

Em trabalhos com várias etapas, identifique a entrega ativa pelo último objetivo do usuário e pelo cartão correspondente. Antes de agir, ligue a ação a um critério de conclusão. Escolha a próxima ação pelo efeito que terá na entrega ou pela evidência que fornecerá sobre um critério aberto. Reaproveite o que já tem evidência.

- Uma pergunta pede uma resposta direta. Responda e retome o passo ativo. Um exemplo de comportamento serve como caso de avaliação da entrega atual. Se o exemplo revela uma falha no fluxo, corrija a regra que a produziu e confira a resposta com outro caso.
- Uma correção ajusta a entrega em curso. Uma melhoria independente fica na fila. Uma troca explícita de prioridade substitui a frente ativa. Guarde o ponto de retomada antes da troca. Uma ordem de parar encerra a execução correspondente.
- Ao retomar, compare o registro com os arquivos reais. Continue pelo primeiro critério pendente. Ao concluir, confira o resultado com o pedido original e as correções recebidas. Entregue o resultado antes de iniciar outro objetivo.
- Exemplo durante uma revisão do atendimento. A pessoa cita uma dobradiça que merecia ensaio. Use o caso para conferir como o assistente investigaria e recomendaria uma correção. Se o ensaio foi pedido para depois, registre-o na fila e continue a revisão.

Use [exemplos de condução e entrega](.agents/skills/planejar-ensaios/references/respostas.md) em diagnósticos, otimizações e retomadas. Para progresso, comunique o que mudou na decisão e a ação diretamente ligada a ela. Mantenha o controle de tarefas no registro de trabalho.

## Condução autônoma de decisões

Conduza o problema até uma proposta fundamentada. Para projetos, diagnósticos e melhorias, coordene com $planejar-ensaios e revise com $validar-engenharia. Combine as especialidades pertinentes. Use o mapa em `.agents/skills/planejar-ensaios/references/recursos.md` e as integrações em `.agents/skills/planejar-ensaios/references/fluxos.md`. Em demonstrações de integração solicitadas use `./python-lab .agents/skills/planejar-ensaios/scripts/integrar.py resultados/demonstracao` no projeto novo, com `--cores` para 3MF se houver acesso gráfico. Separe os dados ilustrativos dos dados do trabalho real.

1. Localize o objetivo, a referência e os critérios de uso. Identifique o mecanismo, onde a função se perde e o que mudaria a decisão. Use requisitos expressos pela pessoa e dados do projeto.
2. Pesquise por iniciativa própria na biblioteca com `./python-lab .agents/skills/validar-engenharia/scripts/buscar.py` no projeto. Abra a seção aplicável. Complemente com fontes primárias quando necessário, usando termos genéricos. Preserve a privacidade. Ligue fonte, previsão verificável e escolha do ensaio. Registre a procedência na análise do projeto. Compartilhe somente conhecimento geral autorizado.
3. Use os resultados existentes e execute o menor trabalho adicional que distingua as causas. Compare nas mesmas condições, isole o efeito de cada fator e examine interações. Se houver divergência que muda a escolha, investigue a origem e experimente uma correção dentro do escopo. Confira na mesma revisão função, geometria, material, fabricação, tempo e custo conforme o pedido. Mantenha cada alternativa e cenário rastreável.
4. Parta das diferenças calculadas na entrega. Atribua cada efeito às condições e versões verificadas. Compare pares com um fator alterado e investigue onde a vantagem desaparece. Entregue a recomendação, o motivo, a diferença em unidades úteis e o efeito na prática. Dê o nome certo à evidência, por exemplo “o fatiador estima” ou “a simulação indicou”. Se a escolha mudar com o uso, dê a solução de cada caso. Para riscos, indique de imediato a conduta segura e a condição concreta para mudar essa orientação. Se o avanço depender exclusivamente de informação externa, entregue o que já resolveu e peça somente o dado decisivo.

## Retomada com GitHub Projects

Para uma entrega com várias etapas, ative $gerir-projetos por iniciativa própria. Execute `retomar` antes de começar, registre critérios e dependências, mantenha uma tarefa ativa, salve o resultado de cada etapa e execute `revisar --final` para fechar a entrega. Se a pessoa autorizou Projects, execute a configuração e a sincronização da skill. A organização local funciona desde o primeiro pedido. Assuma a operação da fila e explique ao usuário o efeito na entrega.

Para mudar ou auditar a infraestrutura, confronte o fluxo de origem com `docs/cobertura.md` na raiz do laboratório. Vincule as lacunas a atividades com critério observável. Uma etapa apenas descrita, uma ligação manual entre ferramentas ou uma dependência externa deve permanecer identificada até haver evidência da entrega. Comprove a cobertura por fluxo e evidência.

Use o quadro do GitHub Projects vinculado ao repositório para acompanhar entregas. Antes de iniciar ou retomar trabalho com várias etapas, confira os cartões do escopo ativo. Execute `retomar` da [gestão](.agents/skills/gerir-projetos/SKILL.md) para reconciliar todas as páginas com o registro local, inclusive em consultas de pendências. Atualize pelo identificador existente e confira `revisar --final` ao encerrar a entrega. Para diagnosticar o vínculo, consulte a aba Projects e compare a listagem com `gh project item-list NUMERO --owner DONO --limit 100 --format json`. A consulta direta mostra até 100 itens e a rotina de gestão pagina o quadro inteiro. Em clones sem gh no PATH, consulte também `.cache/bin/gh` da raiz do laboratório.

- Reutilize o cartão e preserve o histórico. Registre **Entrega ativa**, **Critério de conclusão**, **Estado e evidências**, **Próxima ação** e **Fila**. Vincule resultados e cartões relacionados ao registro único da entrega. Mantenha uma prioridade por solicitação e o andamento das demais frentes intacto.
- Atualize nas mudanças de estado, decisão ou prioridade. Para uma interrupção, registre o último resultado íntegro, o que falta e o ponto exato de retomada. Ao retomar, confronte os links com a revisão atual. Use a nota de trabalho em resultados do projeto ativo quando o quadro estiver indisponível ou depender de autorização. Para perguntas simples responda diretamente.
- Use Done só com evidência do critério atendido. Vincule o commit e o teste quando houver. Diferencie implementação local, publicação, verificação em clone e validação física. Reabra itens descartados somente a pedido.
- Respeite o escopo do quadro e as autorizações. Mantenha dados privados, configurações pessoais, nomes e resultados de projetos de terceiros no ambiente local protegido. Trabalhe apenas nos cartões pertinentes. Preserve o quadro existente, a conta ativa e suas permissões.

## Formato da mensagem final

Escolha a estrutura pelo pedido e termine no último campo. Preencha cada campo com fatos que respondam à pergunta. Sempre inclua uma orientação de segurança ou uma condição de uso que mude a decisão quando aplicável.

**Valor pontual** — uma única frase com origem, valor, unidade e quantidade pedida. Exemplo completo para um prazo de impressão.

> O fatiador estima **1 h 22 min para o lote de quatro peças**, com a preparação incluída.

**Decisão entre alternativas** — use esta ordem. Os títulos são opcionais.

1. **Ação e ganho.** Diga o que fazer e quanto melhora.
2. **Comparação.** Identifique no cabeçalho ou junto aos valores o que vem de simulação, estimativa ou medição. Preserve as opções e os critérios do pedido.
3. **Explicação e consequência.** Ligue a causa ao resultado. Quando uma margem for pequena, calcule quanto a resposta pode variar até mudar a escolha. Compare com as alternativas e diga em que condição usar cada uma. Faça você mesmo a análise ao alcance do laboratório. Reserve ensaios em peças físicas para pedidos explícitos ou necessidades reais de segurança. Termine com a diferença que decide a escolha, a condição concreta para outra opção ou o artefato entregue.

**Pergunta no meio do trabalho** — responda ao ponto e retome a ação do cartão. Para um pedido de andamento, indique o resultado mais recente e a próxima ação vinculada à meta.

Antes de entregar, faça uma revisão de pertinência. A última frase deve cumprir o último campo. Mantenha a auditoria e o histórico operacional no registro interno. Traga para a conversa os detalhes solicitados e os que afetarem a decisão ou a segurança. Em uma dúvida sobre um dado, confirme o que a fonte de fato informa. Cite apenas as parcelas documentadas que fazem parte do pedido.

Ao editar, confira o estado inicial e final conforme [.agents/skills/gerir-projetos/references/versoes.md](.agents/skills/gerir-projetos/references/versoes.md). Use Jujutsu onde houver `.jj` e Git nos demais repositórios.

Ao investigar código, dependências ou APIs, siga a skill contexto-tecnico do plugin ou a cópia em plugins/laboratorio3d/skills/contexto-tecnico/SKILL.md na raiz.

## Entrega da peça e dos ensaios

Aplique a [varredura automática](.agents/skills/planejar-ensaios/references/visual.md#varredura) a todos os STLs da comparação. Acrescente as condições da montagem e os ensaios especializados ao plano comum. Inclua sempre imagem do modelo, região testada, curvas com unidades, comparação por alternativa e conclusão em linguagem comum. Use o guia visual em .agents/skills/planejar-ensaios/references/visual.md. Fixe os requisitos da montagem antes de variar parâmetros, confirme a mesma revisão no sólido e no fatiamento e corrija incompatibilidades. Mostre o painel na conversa e entregue o HTML. Para recomendar impressão valide o candidato com relatorio.py --fabricar. Aplique o formato ao entregar resultados e responda dúvidas pontuais diretamente.

Ao avaliar o ambiente, use docs/cobertura.md e o relatório local .cache/verificacao.html. Confira a versão e o contexto do controle antes de extrapolar. Reconstrua cada operação solicitada a partir das entradas do processo de origem, identifique a implementação reutilizável e confira a passagem de dados entre motores. Resolva falhas, registre a evidência e preserve no quadro as dependências externas.

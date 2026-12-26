# Usar o laboratório no Codex

Abra a pasta da peça no Codex e descreva o resultado desejado. Por exemplo, “quero que essa trava dobre menos e use menos plástico”. O assistente procura o ensaio anterior, compara alterações de desenho e confere se a trajetória preservou a seção que recebe o esforço.

## Instalação e atualização

Na raiz do clone, peça “prepare o laboratório com o plugin e crie o projeto suporte”. O assistente pode executar a instalação e a verificação em uma chamada.

```bash
./setup.sh --plugin suporte
```

O nome do projeto é opcional. Esse modo registra o catálogo local no perfil Codex e instala o plugin. O instalador reaproveita instalações compatíveis e preserva catálogos em uso por outra cópia. A versão do plugin acompanha seu manifesto. Atualize a versão ao publicar alterações nos arquivos distribuídos dentro do plugin. Para usar apenas o ambiente do repositório, mantenha o comando habitual `./setup.sh suporte`.

Em uma instalação já preparada, o assistente pode executar `.venv/bin/python -I ferramentas/integracao_codex.py` para instalar a extensão, e `.venv/bin/python -I ferramentas/projeto.py suporte` para preparar ou atualizar somente a peça indicada. O preparo reconhece modelos oficiais anteriores pela assinatura do arquivo. Arquivos personalizados ficam intactos. Uma configuração MCP personalizada tem prioridade. Quando o instalador identificar esse caso, incorpore o servidor à configuração existente com a autorização da pessoa.

Abra uma nova sessão em `projetos/suporte`. Revise o projeto antes de confiar nele. Em `/hooks`, confira a origem e os comandos de SessionStart, UserPromptSubmit e Stop e aprove a definição para ativar a retomada automática. O Codex exige revisão individual por versão do hook. A conta, a confiança e a conexão com o GitHub ficam sob controle de cada pessoa.

## O que é compartilhado

- O [AGENTS.md](../AGENTS.md) centraliza a conduta. O [modelo local](../ferramentas/projeto.md) mantém o contexto da peça e aponta para a raiz inclusive em pacotes extraídos fora do Git.
- As [especialidades técnicas e a gestão de projetos](guia-tecnico.md#skills-e-referências) ficam disponíveis por vínculo local. O [plugin](../plugins/laboratorio3d/skills/conduzir-laboratorio/SKILL.md) acrescenta uma skill de coordenação e um hook. O clone fornece motores e referências. Mantenha a pasta do clone no caminho cadastrado.
- A [sequência de investigação](../.agents/skills/planejar-ensaios/references/fluxos.md) liga o pedido às operações e aos critérios de decisão. O [guia de resposta](../.agents/skills/planejar-ensaios/references/respostas.md) contém exemplos de continuidade e recomendações.
- O preparo gera no projeto uma configuração local de MCP com o caminho absoluto do servidor. Isso também funciona na CLI em que a variável do diretório do plugin permanece literal nos argumentos. Reprepare a peça depois de mover o clone. A configuração personalizada permanece sob gestão do dono.
- A integração GitHub consulta arquivos e revisões. Para Projects use as operações disponíveis na sessão ou a CLI autenticada. A alternativa local mantém o andamento no diretório de resultados da peça. O clone público usa o quadro e as credenciais do próprio usuário.

## Descoberta a partir dos resultados

O catálogo reúne operações das especialidades compartilhadas e a coordenação do plugin. O assistente consulta o índice compacto no projeto e abre as referências pertinentes. A bateria comum e as campanhas registram comparações locais em `descobertas`. A rotina encontra variações e inversões a partir das entradas e saídas dos ensaios, sem uma lista de pares de fenômenos predefinidos. Uma diferença calculada motiva uma investigação. Para estabelecer a causa, o assistente pesquisa o mecanismo, executa o controle e compara a correção na condição observada.

[Como a descoberta funciona](../.agents/skills/planejar-ensaios/references/descoberta.md) · [Catálogo de operações](../src/laboratorio3d/capacidades.py) · [Comparação dos quatro pontos](../src/laboratorio3d/descoberta.py)

## Consultas e execução

O [servidor MCP](../plugins/laboratorio3d/laboratorio.py) usa entrada e saída padrão. As quatro consultas leem arquivos locais. Abra a sessão na pasta da peça para dar acesso aos dados correspondentes.

| Peça ao assistente | Operação | Evidência |
|---|---|---|
| Qual ficha usamos? | consultar_material | PLA Basic, direção, propriedades, versão e fonte |
| Em que ponto parou? | consultar_tarefas | Estado registrado e trava do processo |
| Compare as opções do lote | consultar_fatiamento | Objetivo, limites, casos, tempos, consumo e falhas |
| Quais cenários faltam? | consultar_campanha | Cobertura, diferenças, inversões e decisão quando disponível |

O [supervisor](../.agents/skills/planejar-ensaios/scripts/supervisionar.py) mantém uma trava por ensaio e gera a nota de conclusão automaticamente. A ação acompanhar espera a liberação dessa trava. O hook entrega contagens de tarefas na abertura ou retomada do projeto. Para avisos agendados use o modelo de acompanhamento dos fluxos quando houver pedido de horário ou frequência. O cálculo local precisa da estação em funcionamento.

<a id="gestao"></a>

## Gestão de entregas

**Para iniciar**, descreva o que pretende fazer. O assistente prepara a pasta, um repositório local e o cartão da entrega com o critério e o próximo passo. Abra a pasta indicada em uma nova sessão do Codex e escreva “Continue o projeto”. Se já houver um trabalho em andamento, prossiga na sessão atual. A sessão aberta na pasta tem as consultas MCP da peça. Na raiz o assistente também pode trabalhar pelos arquivos da pasta criada.

**Para usar GitHub Projects por padrão**, diga uma vez “Use meu quadro privado para gerenciar os novos projetos do laboratório”. O assistente confirma a conta e executa `conectar --novos-projetos` na raiz pela [rotina de gestão](../.agents/skills/gerir-projetos/SKILL.md). O vínculo fica nesta instalação, em resultados/gestao, fora da distribuição. Cada peça recebe uma identificação própria. Ao criar a pasta antes de haver uma ideia, o primeiro cartão começa quando o objetivo e o critério forem informados.

O quadro recebe títulos, critérios, andamento, próximas ações e referências às evidências. Os desenhos, anexos e dados locais permanecem na pasta. A conta, privacidade e permissão são conferidas a cada sincronização. Se a rede cair, a tarefa fica salva e a próxima operação conectada tenta de novo. As demonstrações usam pastas locais. Para uma exceção peça um projeto só local. Para voltar ao modo local nas próximas criações, peça para desativar o padrão. As duas escolhas preservam as demais entregas.

A [skill de gestão](../.agents/skills/gerir-projetos/SKILL.md) registra o plano dentro de resultados/gestao de cada projeto. As operações mantêm uma atividade ativa por escopo. A conclusão exige resultado e prova. A revisão final revalida arquivos locais pela assinatura, confere dependências e lista tarefas abertas ou bloqueadas. Uma atividade adiada fica separada da entrega. Uma URL é uma referência que o assistente confere ao anexar.

O assistente usa `retomar` no início e `revisar --final` no fechamento. O hook SessionStart sinaliza uma entrega existente, UserPromptSubmit reforça o fluxo e Stop pede uma conferência adicional se o registro mudou desde a revisão. A execução dos hooks depende da aprovação da definição pelo usuário. Os hooks apenas consultam o estado local. A consulta MCP consultar_tarefas também mostra as contagens do planejamento.

Para quem autorizou o GitHub Projects, o assistente executa `acesso` e `conectar` na pasta ativa. O primeiro acesso pode exigir login individual com a permissão [project](https://cli.github.com/manual/gh_project). O destino é um quadro pessoal privado e editável da conta ativa com os status de fila, andamento e conclusão. O vínculo com um repositório é opcional e exige que a pessoa seja administradora do repositório da própria conta. Em um quadro compartilhado, todos que têm permissão de leitura veem os resumos.

O [adaptador do GitHub](../.agents/skills/gerir-projetos/scripts/quadro.py) usa a API GraphQL via gh. Cada projeto de peça tem identificador próprio. O assistente registra resumos autorizados, próximos passos e evidências. Arquivos locais permanecem no computador. Após cada mudança e na retomada, a sincronização procura os cartões pelos marcadores, preserva notas externas ao trecho gerenciado e relê o estado. Edições concorrentes no trecho gerenciado, cartões arquivados e mudanças de conta exigem reconciliação. O comando `local` pausa os envios. [Testes de acesso e sincronização](../tests/test_gestao.py) e [controle dos hooks](../tests/test_ganchos.py).

### Como a sincronização acompanha o quadro

A raiz mantém no registro local o status, o título e o link de cada cartão do quadro autorizado. As pastas de peça continuam limitadas ao seu identificador. Cartões externos são espelhados pela identidade do item. As leituras atualizam o espelho, incluindo itens sem status, e a revisão aponta as pendências mesmo quando todas as tarefas criadas localmente terminaram. Um cartão arquivado sai da fila de trabalho. Um cartão gerenciado que desaparece ou muda de forma conflitante requer reconciliação.

O assistente atualiza ao retomar, alterar e revisar. Para conferir alterações feitas no site, use a sincronização do quadro. O resumo offline reflete a última leitura disponível. A [rotina de gestão](../.agents/skills/gerir-projetos/SKILL.md) permite assumir um rascunho existente preservando as anotações originais. Issues e pull requests permanecem sob gestão no GitHub.

## Conferência

Os [testes de integração](../tests/test_codex.py) instalam o plugin duas vezes em perfil temporário, verificam a descoberta no app-server, exercitam uma consulta MCP pelo Codex, verificam os limites de leitura e reproduzem encerramento e interrupção. Para repetir especificamente essa conferência, rode `.venv/bin/python -I -m pytest -q tests/test_codex.py` na raiz. O perfil de teste confia apenas na pasta descartável. A definição do hook é descoberta pelo Codex e seu comando é testado separadamente.

## Evidência desta versão no macOS

Na instalação isolada e na segunda execução do setup, os 58 testes passaram. A segunda execução preservou o conteúdo e as datas dos metadados dos pacotes Python, do script instalado do plugin, da configuração gerada, das instruções personalizadas e do resultado de controle. Ambas reutilizaram a imagem existente do OpenFOAM. O teste de migração usou cópias dos sete modelos publicados de fc0c92f até e2ea455.

O teste do app-server confere as especialidades, as skills do plugin e os hooks. A consulta MCP pelo Codex retornou a ficha de PLA Basic. As consultas de campanha e fatiamento foram confrontadas com arquivos de controle pelo protocolo local. O acompanhamento reconheceu uma execução concluída, um processo que terminou com código 7 e um registro ativo cuja trava já havia sido liberada.

Documentação oficial de [instruções](https://developers.openai.com/codex/guides/agents-md/), [skills](https://developers.openai.com/codex/skills/), [plugins](https://developers.openai.com/codex/plugins/build/), [MCP](https://developers.openai.com/codex/mcp/), [hooks](https://developers.openai.com/codex/hooks/) e [tarefas agendadas](https://developers.openai.com/codex/app/automations).

## Busca de código e APIs

A [skill de contexto técnico](../plugins/laboratorio3d/skills/contexto-tecnico/SKILL.md) recupera trechos com ripgrep, investiga relações com Graphify e usa RTK para resumir comandos. A instalação com plugin usa as ferramentas existentes ou instala as ausentes na pasta local. O assistente conserva os registros completos e verifica o trecho que motivou a decisão. A busca de APIs consulta [Context7](https://github.com/upstash/context7) pelo [MCP do plugin](https://developers.openai.com/plugins/build/plugins) com perguntas públicas e confere a versão local. A leitura do código e das assinaturas instaladas também funciona offline.

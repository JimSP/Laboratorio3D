---
name: gerir-projetos
description: Organizar entregas em etapas, recuperar prioridade, controlar versões, dependências, hipóteses e evidências por projeto e sincronizar o quadro autorizado do GitHub Projects.
---

# Gestão de entregas

Registre o resultado esperado e o critério observável. Em estudos de engenharia, transforme diferenças que podem mudar a decisão no [fluxo de descoberta](../planejar-ensaios/references/descoberta.md) em critérios do cartão ativo. Agrupe os que compartilham o mesmo ensaio. Na retomada recupere o primeiro efeito decisivo ainda sem prova. Em cada avanço salve **decisão → evidência da revisão → próxima verificação**. Separe ideias futuras da entrega em andamento.

Assuma o planejamento e a manutenção dos cartões. Para perguntas pontuais responda diretamente. Para um trabalho em etapas, use o registro assim que identificar a entrega. A pessoa descreve o resultado esperado. Você determina as dependências e a sequência.

Para trabalhar nos arquivos da peça, aplique [controle de versões](references/versoes.md) ao iniciar e ao conferir a entrega.

Ao planejar uma peça inclua o [relatório visual](../planejar-ensaios/references/visual.md) nos critérios. Vincule o relatório conferido ao cartão. A revisão final detecta modelos sem laudo ou com entradas alteradas. Para uma recomendação de fabricação execute também a conferência do candidato.

## Início e continuidade

A partir da raiz, use o preparador com `--objetivo`, `--criterio` e `--proxima` conforme o AGENTS.md. Ele inicia a tarefa `entrega` e confirma o link quando o quadro está disponível. Reutilize o identificador retornado. Para um projeto vazio criado no setup, use `iniciar --objetivo "..." --criterio "..." --proxima "..."` na pasta da peça. Mostre o link absoluto da pasta e oriente abrir uma nova sessão nela. Salve o próximo passo antes da troca. Se a sessão atual já trabalha na peça, preserve as execuções e prossiga.

Com autorização para os próximos projetos, configure uma vez na raiz `conectar --novos-projetos`. O preparador herda o quadro privado verificado e mantém um identificador por peça. O comando `desativar-padrao` encerra essa herança. Para criar uma peça somente local, passe `--local` ao preparador. Respeite as pausas e os vínculos de cada projeto anterior. Na falta de rede, a fila persiste no disco e a próxima operação conectada confirma a atualização. Ao concluir, confira o link do cartão, a evidência e a revisão.

## Comando no escopo ativo

Na raiz do laboratório use `.venv/bin/python -I .agents/skills/gerir-projetos/scripts/gerir.py`. Na pasta da peça use `./python-lab .agents/skills/gerir-projetos/scripts/gerir.py`. Os exemplos mostram os argumentos finais. Execute o comando completo em cada ação.

1. Comece por `retomar`. Confira a prioridade, o último resultado e os cartões vinculados. O registro local fica em resultados/gestao. Use `resumo` para uma leitura compacta sem rede. Reutilize o identificador registrado.
2. Quando o usuário autorizou GitHub Projects para esse escopo, consulte `acesso` e, no primeiro vínculo, execute `conectar`. A rotina identifica a conta ativa e procura o quadro pessoal privado Laboratório 3D. Se faltar, cria um. Para o quadro indicado use `conectar --numero 1` com o número correto. Para um repositório próprio autorizado, inclua `--repositorio Nome`. Um clone de terceiros usa a conta de quem o instalou. Em um primeiro acesso auxilie a pessoa na autorização individual indicada pelo gh. Continue localmente nas entregas independentes.
3. Registre uma tarefa por resultado verificável, primeiro as dependências. `avancar` seleciona a única atividade ativa. Cada operação salva localmente antes de sincronizar os resumos com o quadro conectado. Escreva nos campos somente informações autorizadas para esse quadro. Preserve anexos, credenciais e dados pessoais no ambiente local. A prova em arquivo envia apenas a sua assinatura.
4. Ao receber nova mensagem, responda a dúvida, incorpore a correção ou adicione uma ideia futura com `--depois`. Uma troca explícita de prioridade pede `pausar` com ponto de retomada, seguida da nova ação. Use `bloquear` para uma dependência externa e prossiga no próximo resultado independente. Mantenha o histórico ao `replanejar` ou `reabrir`.
5. Antes de concluir cada tarefa, confira o resultado e vincule uma prova. Prefira um arquivo local estável, relativo à pasta ativa, ou um link HTTPS cujo conteúdo você conferiu. A rotina verifica integridade de arquivos e formato de links. Use `revisar --final` antes de declarar a entrega concluída. Resolva as pendências identificadas. Para uma pausa ou atualização parcial use `revisar`.
6. Em queda de rede, retome a tarefa local. `retomar` ou `sincronizar` reaplica as mudanças autorizadas e confere o GitHub. Código 2 indica fila pendente. Para divergência, leia o cartão e preserve a contribuição humana. Confira a conta, a atividade e o marcador exatos antes de reconciliar. `local` pausa a sincronização. `conectar` retoma o vínculo.

## Cobertura do quadro

Use `retomar` na abertura e antes de escolher uma tarefa. A raiz reflete todos os cartões da última leitura, inclusive itens sem marcador, issues e pull requests. Na pasta da peça, confira somente seu escopo. O prefixo `gh-` com número identifica uma entrada importada. Use a URL e o estado do quadro para descobrir trabalho anterior. Antes de registrar uma tarefa, procure seu cartão. Para assumir um rascunho próprio já solicitado e ainda sem vínculo, execute `vincular gh-NUMERO --criterio "Resultado verificável" --proxima "Primeira ação"` e depois avance pelo mesmo identificador. Preserve o histórico e use controles locais de evidência para concluir.

As operações conectadas fazem nova leitura. A renomeação de um rascunho no Projects atualiza o título local e o cabeçalho do bloco após a identificação pelo ID e pelo marcador. `resumo` consulta a cópia local e `local` pausa a sincronização. Em caso de divergência, preserve a contribuição humana, confira a conta e a revisão e retome a sincronização. Diferencie a conclusão da entrega solicitada das pendências gerais do quadro. O quadro completo só está em dia após leitura confirmada e revisão de evidências.

## Exemplo de condução

A caixa cede pelas alças e a pessoa também pensa em personalizar a tampa depois. A sequência interna começa assim.

```bash
registrar apoio "Comparar o fundo durante o transporte" --criterio "Comparação sob 1 kg com apoio nas alças" --proxima "Recuperar os desenhos"
registrar imprimir "Conferir fabricação" --criterio "Trajetória, tempo e massa de cada revisão" --depende apoio --proxima "Conferir os vãos"
registrar arte "Personalizar a tampa" --criterio "Prévia aprovada" --proxima "Retomar após o fundo" --depois
avancar apoio "Apoios e carga conferidos" --proxima "Simular as duas geometrias"
```

Depois de realizar e conferir a comparação, por exemplo:

```bash
concluir apoio "Comparação e região crítica documentadas" --evidencia resultados/fundo/comparacao.md
avancar imprimir "Geometrias conferidas" --proxima "Fatiar nas mesmas condições"
```

Conclua a fabricação com a evidência efetiva e confira a entrega. Se a pessoa perguntar o andamento, informe a descoberta e a ação que ela motivou. Exemplo de saída:

> Localizei a deformação entre os apoios do fundo. Estou verificando se a nervura que reduziu essa deformação também preserva o tempo de impressão. A arte da tampa ficou para depois.

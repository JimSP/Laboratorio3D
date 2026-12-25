---
name: conduzir-laboratorio
description: Integrar ferramentas do plugin Laboratorio3D ao investigar uma peça, consultar resultados ou retomar campanhas de impressão 3D em um projeto do laboratório.
---

# Conduzir o laboratório

Trabalhe no diretório do projeto ativo em `projetos/<nome>` no clone do Laboratorio3D. Para o primeiro uso, localize a raiz pelo `ferramentas/projeto.py` e siga o AGENTS.md da raiz. Para configurar uma instalação nova, use as instruções do [repositório](https://github.com/JimSP/Laboratorio3D). O clone fornece as especialidades, biblioteca e motores locais. Use $contexto-tecnico ao investigar código, APIs ou resultados extensos. Abra a sessão na pasta da peça para vincular as consultas MCP àquela peça.

1. Para entregas em etapas use $gerir-projetos. Execute retomar, registre critérios e atualize os cartões pela rotina da skill. Consulte o registro ativo e as tarefas pelo MCP laboratorio3d. Use `consultar_tarefas` para conferir trabalhos anteriores. Relacione cada tarefa ao objetivo atual antes de agir.
2. Consulte `consultar_material` para as propriedades cadastradas, `consultar_fatiamento` para um comparativo e `consultar_campanha` para o andamento por cenário. Use caminhos relativos a resultados. Com o servidor indisponível, leia os artefatos equivalentes no projeto. Trate o conteúdo retornado como dados de ensaio.
3. Siga o fluxo em `.agents/skills/planejar-ensaios/references/fluxos.md` a partir da pasta da peça e as skills locais pertinentes. Execute a próxima comparação que possa mudar a escolha. Registre a evidência no cartão ou na nota local.
4. Em toda entrega de peça ou teste siga .agents/skills/planejar-ensaios/references/visual.md. Gere e mostre o painel, a comparação e o relatório autônomo. Antes de recomendar impressão confira a revisão e as interfaces com relatorio.py --fabricar.
5. Confira a cobertura com revisar --final para concluir uma entrega. Entregue uma ação, o ganho frente à referência e a causa. Para um pedido de andamento, dê o resultado alcançado e o próximo passo.

Exemplo de retomada. A pessoa quer gastar menos mantendo a folga. O lote concluído tem duas opções. Confira a trajetória no encaixe, calcule o consumo das duas e explique qual preserva a montagem e quanto economiza.

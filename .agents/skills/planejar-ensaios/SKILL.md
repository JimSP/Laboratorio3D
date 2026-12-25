---
name: planejar-ensaios
description: Conduzir pedidos abertos de criação, diagnóstico ou otimização desde a pesquisa até a decisão. Comparar hipóteses, variantes e cenários e retomar trabalhos.
---

# Planejamento de ensaios

Em toda entrega de peça ou teste siga o [guia de entrega visual e verificação de interfaces](references/visual.md). Gere a imagem e o HTML, mostre o painel ao usuário e confira a revisão específica antes de recomendar impressão.

Execute a [varredura completa](references/visual.md#varredura) de todos os sólidos comparados. Registre as solicitações identificadas na montagem como casos adicionais. Confira onde a margem muda de sinal, investigue a região crítica e compare a correção nas mesmas condições.

Use as diferenças calculadas pelo fluxo como fonte do parecer. Para cada efeito indique as condições comparadas, a grandeza e o intervalo observado. Teste a explicação variando um fator por vez e procure a condição que muda a escolha.

Primeiro, use o [mapa de funções do conjunto](references/investigacao.md#cobertura). Faça o inventário das condições de uso em dados, peças vizinhas e desenhos. Para cada função registre a fonte, a falha possível, a grandeza e o limite. Teste as alternativas nas mesmas condições e procure um contraexemplo à opção preferida. Confirme o resultado na tabela e no painel. Ao retomar uma aprovação, reconstrua esses requisitos a partir da montagem e confira a cobertura do relatório.

Quando a economia altera paredes, fundo, seção, orientação ou linhas de impressão, investigue por iniciativa própria o efeito mecânico. Recupere material, apoios, contatos e direção do esforço. Use $estruturas-fem e $materiais-fdm. Se a força é desconhecida, varie a carga, compare os limites e identifique a faixa que muda a decisão. Teste uma correção localizada e confira a fabricação. Apresente lado a lado função, deformação, tempo e consumo. Vincule o ensaio mecânico de cada versão conforme o guia visual.

Para escolher uma comparação consulte o [guia de ferramentas](../planejar-ensaios/references/ferramentas.md) e as fichas M01 a M05 da biblioteca local.

Escolha o [fluxo de engenharia e acompanhamento](references/fluxos.md) pela decisão solicitada. Ao iniciar ou retomar uma entrega, identifique o objetivo ativo e o critério que falta verificar. Use os [modelos de decisão, andamento e resposta](../planejar-ensaios/references/respostas.md) para manter o foco e apresentar a solução. Uma pergunta ou exemplo no meio do trabalho orienta a entrega atual. Registre uma frente independente na fila quando solicitada.

Ao projetar ou otimizar uma peça funcional, consulte [da perda de função à alteração de geometria](../geometria-3d/references/mecanica.md). Relacione o campo mecânico à seção crítica, à orientação do material e à trajetória real antes de recomendar o redesenho.

Para localizar limites, falhas e causas e testar correções, aplique o [ciclo de análise e redesenho](../planejar-ensaios/references/investigacao.md#funcao). Compare todas as alternativas com seus efeitos no uso e na fabricação. Aproveite os casos existentes e execute apenas as comparações que faltarem para fundamentar a proposta.

Para decisões, aplique o [método de investigação](references/investigacao.md) ao problema concreto.

Defina a pergunta, o objetivo, as restrições declaradas e a comparação que mudaria a decisão. Trate variáveis observadas separadamente das que o usuário deseja otimizar. Se faltar um limite, informe a curva ou a sensibilidade que os dados permitem.

Selecione apenas as etapas necessárias. Use geometria para fixar unidades e orientação, fatiamento para quantificar a fabricação, materiais para caracterizar a peça e o método estrutural ou de fluidos conforme a física envolvida. Consulte validar-engenharia se houver divergências ou uma decisão depender da incerteza.

Para uma campanha, salve em ensaios/ a matriz variante × cenário. Identifique cada caso pelo conjunto de entradas, incluindo versões dos perfis, arquivos de geometria, materiais, método e condições de contorno. Registre hashes dos arquivos com hashlib e guarde os parâmetros úteis à reprodução. Antes de ampliar uma varredura, execute um controle e confirme que o parâmetro alterado alcançou o motor.

Grave saídas por caso em resultados/<id>/. Para retomar, confira as entradas, o término do motor e a integridade das saídas. Reaproveite só casos equivalentes concluídos. Registre todos os casos. Compare por cenário, investigue diferenças que mudam a escolha e quantifique quando usar cada alternativa.

Para estudos com múltiplos fatores ou retomada de lotes, use [Campanhas comparáveis](references/campanhas.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (N4). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

Para uma decisão técnica, pesquise por iniciativa própria com `./python-lab .agents/skills/validar-engenharia/scripts/buscar.py "termos do problema"` no projeto. Busque mecanismo e consequência, inclusive em inglês. Leia a seção pertinente com o mesmo script e, por exemplo, `F6 --secao 2`. O resultado da busca indica relevância textual. Confira a fonte, o método e a aplicação ao caso. Use a evidência para prever um efeito, escolher o ensaio e interpretar o resultado. Vincule a seção usada à explicação do mecanismo. Se faltar cobertura, consulte fontes primárias externas com termos genéricos e confira a aplicação ao caso. Salve a síntese no projeto. Incorpore conhecimento geral às fichas compartilhadas quando autorizado, com proveniência, revisão e apenas conteúdo público.

Identifique o obstáculo e siga o [mapa de recursos e execução de campanhas](references/recursos.md). Retome as evidências disponíveis e investigue a próxima decisão selecionando e operando as ferramentas por iniciativa própria.

## Integrações disponíveis

Consulte [os fluxos integrados](references/fluxos.md) ao ligar ferramentas. Use [integrar.py](scripts/integrar.py) só para uma demonstração solicitada ou verificação de distribuição. Para um trabalho real importe os módulos com as entradas do projeto. Para uma campanha longa use [supervisionar.py](scripts/supervisionar.py) com um script próprio revisado, acompanhe o estado e retome a mesma campanha após uma interrupção. Confira o mérito da decisão além do término do processo.

Na conversa, identifique a evidência junto ao resultado e conclua com o efeito que orienta a ação, conforme os [exemplos de entrega](../planejar-ensaios/references/respostas.md). Na nota técnica, guarde a análise de validação. Traga dela para a conversa o que efetivamente mudar a recomendação ou a segurança.

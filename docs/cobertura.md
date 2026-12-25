# O que o laboratório consegue entregar

Use esta matriz para decidir se o laboratório já resolve um problema completo. O escopo examinado inclui projetos de organização e montagem, fabricação multicolorida, estudos de voo, catálogo, custos, guias técnicos e ferramentas de produção. A revisão considera os arquivos e relatos disponíveis. Conversas ausentes, contas pessoais e operações físicas sem autorização ficam fora da evidência.

## O que já tem evidência

| Necessidade | Caminho disponível | Evidência e limite |
|---|---|---|
| Abrir um projeto sem misturar dados | [Instalação](guia-tecnico.md), [criação de projeto](../ferramentas/projeto.py) e skills compartilhadas | [Isolamento, descoberta e importação](../tests/test_projeto.py). A instalação identifica ferramentas existentes. Licenças e acesso a contas dependem da pessoa. |
| Partir de uma queixa e comparar soluções | [Investigação](../.agents/skills/planejar-ensaios/references/investigacao.md), [artigos](../.agents/skills/validar-engenharia/references/artigos.md), [fichas](../.agents/skills/validar-engenharia/references/biblioteca.md) e [pesquisa](../.agents/skills/validar-engenharia/references/indice.md) | [Sessões independentes](atendimento.md). As fontes do índice exigem verificação. As sessões cobrem uma amostra de pedidos. |
| Modelar e visualizar | [CAD e relevo](../.agents/skills/geometria-3d/SKILL.md), [malhas](../src/laboratorio3d/geometria.py) e [vistas](../.agents/skills/renderizacao-3d/SKILL.md) | [Controles de desenho, exportação e visualização](../tests/test_projeto.py). Personalização e composição interativa em C4. |
| Economizar tempo e material | [Fatiamento por perfis](../.agents/skills/fatiamento-fdm/SKILL.md) e [Bambu Studio](../ferramentas/bambu.sh) | [Oito alternativas](atendimento.md). O tempo previsto depende da máquina. Cor e envio em C5. |
| Verificar se a peça cumpre sua função | [Material](../.agents/skills/materiais-fdm/SKILL.md), [engenharia](../tests/test_engenharia.py), [motores](../tests/test_motores.py) | Massa, centro, inércia, pontes, canais, cargas e movimento têm controles separados. A cadeia de engenharia permanece parcial em C1–C3. |
| Montar e orçar a produção | [Lote e preço](atendimento.md), [cálculo por canal](../.agents/skills/precificacao-3d/scripts/precificar.py) | Seis peças em dois kits, orçamento com dados fictícios. Dependências de conta e de interface em C6–C7. |
| Distribuir e retomar | [Empacotamento](../ferramentas/empacotar.py) e [regras do assistente](../AGENTS.md) | O pacote confere o conteúdo de cada entrada. O fechamento integrado exige C8. |

## Critérios para considerar o ambiente completo

Os identificadores C1 a C8 vinculam o escopo técnico às atividades do GitHub Projects. O quadro mantém estado e histórico. Esta página mantém o requisito e a evidência para quem usa um clone sem acesso ao quadro. A existência de uma integração no produto de origem não a torna pré-requisito de instalação. Uma dependência específica deve ficar explícita.

<a id="c1"></a>

### C1 • Levar o caminho fatiado à verificação estrutural da peça

A massa e as cascas estão disponíveis separadamente. Falta transportar paredes, vazios e reforços efetivos entre os dois métodos.

[Deposição](../.agents/skills/fatiamento-fdm/scripts/deposito.py) e [cascas](../src/laboratorio3d/estrutura.py).

**Critério de entrega**

Partir de um sólido neutro com abertura e reforço. Preservar eixos e unidades ao montar os painéis, comparar reações e deslocamento contra solução independente e separar hipóteses de propriedades medidas.

<a id="c2"></a>

### C2 • Integrar geometria externa, análise simplificada, CFD e trajetória

O executor requer um caso pronto. Falta a cadeia de preparação de malha externa, método de vórtices, extração de polares e conferência de estabilidade.

[Fluidos](../src/laboratorio3d/fluidos.py), [movimento](../src/laboratorio3d/voo.py) e [controles numéricos](../.agents/skills/validar-engenharia/references/controles.md).

**Critério de entrega**

Usar uma geometria pública ou sintética. Reproduzir a mesma condição nos dois métodos, conferir malha e transiente, integrar cargas com referência no CG e propagar intervalos de incerteza até a decisão por cenário. Identificar extrapolação e validar contra dados publicados aplicáveis.

<a id="c3"></a>

### C3 • Retomar campanhas longas em segundo plano com restrições simultâneas

O motor atual trata uma grandeza por caso e retoma quando chamado. Falta supervisão persistente e uma decisão conjunta de viabilidade e desempenho.

[Retomada](../src/laboratorio3d/campanha.py) e [casos interrompidos](../tests/test_engenharia.py).

**Critério de entrega**

Em um estudo neutro com múltiplas respostas, interromper e retomar sem repetir casos íntegros. Preservar cobertura e empates por condição, restrições explícitas e estado acessível após fechar a sessão.

<a id="c4"></a>

### C4 • Generalizar a composição interativa e a personalização de kits

O pacote cobre geometria, relevo e lote. Faltam edição por planta e elevação, gravação em faces e comparação da disposição manual com a automática.

[Montagens](../.agents/skills/geometria-3d/references/montagens.md) e [lotes](../.agents/skills/fatiamento-fdm/scripts/producao.py).

**Critério de entrega**

Usar duas peças neutras, redimensionar, empilhar e verificar a retirada, personalizar uma face, comparar arranjos e exportar um conjunto reproduzível. Manter desenhos e interfaces de marca separados.

<a id="c5"></a>

### C5 • Encadear personalização multicolorida, perfis e fabricação autorizada

Leitura 3MF e purga em cópia estão disponíveis. Falta integrar geração de cores por região ou camada com dados de transição, conferência de slots reais e transferência separada do início.

[3MF e limites de operação](../.agents/skills/projetos-3mf/SKILL.md) e [controle de purga](../.agents/skills/projetos-3mf/references/purga.md).

**Critério de entrega**

Conferir primeiro a paleta e os perfis em um arquivo neutro reaberto no Studio. Documentar o que ficou apenas no arquivo. Leitura de máquina depende de pareamento. Transferência real depende de autorização específica. Nunca iniciar automaticamente.

<a id="c6"></a>

### C6 • Completar a integração de orçamento com condições reais de venda

As consultas isoladas foram exercitadas com respostas sintéticas. Renovação de sessão, frete contratual e reconciliação do repasse real ainda dependem da aplicação e de acesso externo.

[Fontes e autenticação](../.agents/skills/precificacao-3d/SKILL.md) e [respostas sintéticas](../tests/test_producao.py).

**Critério de entrega**

Separar o cálculo local das credenciais. Conferir expiração, renovação, tarifas aplicáveis e conciliação por canal com dados autorizados. Tratar diferenças de contrato e impedir uso silencioso de dados vencidos.

<a id="c7"></a>

### C7 • Delimitar e portar os modos de uso fora da estação local

O pacote entrega uso local e relatórios portáveis. Edição móvel offline, serviço remoto de fatiamento e associação de links do sistema permanecem específicos das aplicações originais.

[Dependências específicas das aplicações](../.agents/skills/planejar-ensaios/references/recursos.md).

**Critério de entrega**

Separar os adaptadores de aplicação dos projetos e dos segredos. Documentar uma entrada e uma saída neutras por integração. Demonstrar quais podem funcionar em um clone sem serviços privados, sem implantar ou mudar o sistema sem autorização.

<a id="c8"></a>

### C8 • Conferir a entrega integrada contra os fluxos de origem

A cobertura de arquivos e o fechamento das tarefas individuais não demonstram equivalência funcional. Usar a matriz de cobertura e os vínculos deste quadro.

[Pacote](../ferramentas/empacotar.py), [atendimento](atendimento.md) e [guia de instalação](guia-tecnico.md).

**Critério de entrega**

Reconciliar cada fluxo do inventário com artefato, método, dependências, resultado e limites. Conferir que um clone isolado conduz pedidos de fabricação, engenharia e orçamento sem código privado. Registrar pendências externas separadamente. Reabrir sempre que uma entrega alegada não puder ser reproduzida.

## Como revisar uma entrega

1. Comece pelo pedido real e reconstrua a sequência de entradas, transformações, decisões e saídas. Inclua aplicações auxiliares e conhecimento técnico usado. Compare a sequência ao mapa de recursos e às atividades. Registre uma lacuna se faltar uma etapa, mesmo que todos os arquivos estejam no pacote.
2. Vincule cada etapa à skill, comando ou método disponível e ao resultado que permite verificar sua função. Confira a transferência de unidades, versões, referências e restrições entre etapas. Reutilize as evidências existentes antes de executar algo novo.
3. Classifique o que está apenas documentado, o que foi executado com entradas sintéticas, o que usa serviço real e o que foi confirmado fisicamente. Não promova uma categoria por inferência.
4. Na distribuição, confronte os caminhos versionados com o manifesto e os bytes do pacote. Confirme que arquivos privados, credenciais e resultados de projetos ficaram fora. Registre a revisão publicada no quadro.
5. Se uma nova necessidade revelar uma ausência, associe-a ao fluxo de origem, registre o critério observável e atualize a matriz. Só conclua a entrega integrada quando cada ausência relevante estiver resolvida ou delimitada pelo usuário.

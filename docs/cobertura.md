# O que o laboratório consegue entregar

Use esta matriz para decidir se o laboratório já resolve um problema completo. O escopo examinado inclui projetos de organização e montagem, fabricação multicolorida, estudos de voo, catálogo, custos, guias técnicos e ferramentas de produção. A revisão considera os arquivos e relatos disponíveis. Conversas ausentes, contas pessoais e operações físicas sem autorização ficam fora da evidência.

## Revisão do ambiente por função

O assistente deve recuperar o último relatório em `.cache/verificacao.html` antes de repetir verificações. O [avaliador](../ferramentas/avaliar.py) usa o resultado real do pytest durante a instalação, nomeia cada controle e distingue o que passou, falhou, foi omitido ou ficou sem cobertura no mapa. Controles novos pedem classificação. A instalação com plugin exercita também a cena Blender. Um teste de integração com entradas controladas comprova o caminho indicado na tabela.

O levantamento de origem considerou 161 arquivos Python, inclusive 144 de estudos, o editor e serviço em JavaScript, a triagem numérica em C++, as automações de sistema e a ferramenta de purga. Cruzou importações, comandos, dependências instaladas, exemplos de uso e a distribuição do laboratório. O pacote preserva as ferramentas comuns. Projetos, modelos privados, credenciais, catálogos e dados comerciais permanecem com as pessoas que os criaram.

| Função recuperada | Implementação disponível | Como interpretar o resultado |
|---|---|---|
| CAD, máscaras, relevo e furos | [OpenSCAD, BOSL2 e malhas](../.agents/skills/geometria-3d/SKILL.md), Manifold3D, Trimesh e Pillow | O controle exporta o sólido e mede o corte. O exemplo de 90 mm falhou com os furos deslocados 5 mm. O de 96 mm mantém os centros a 78 × 22 mm. |
| Renderização | [Mitsuba, visualização giratória e Blender](../.agents/skills/renderizacao-3d/SKILL.md) | A cena de demonstração, reaberta no Blender 5.2.6, preservou 96 × 42 × 52 mm. O motor bpy é uma adição. As referências ao Blender no ambiente de origem incluíam sondagens de disponibilidade. FreeCAD e CadQuery continuam alternativas, sem dependência no fluxo verificado. |
| Peça e fabricação | [Interfaces](../src/laboratorio3d/interfaces.py), [leitor de deposição](../.agents/skills/fatiamento-fdm/scripts/deposito.py), [relatório visual](../.agents/skills/planejar-ensaios/references/visual.md) | Conferência de 40 camadas de base em cada revisão. Os modelos de 100 e 96 mm deram 5,974 mm de passagem mínima prevista. A revisão de 90 mm deu zero no eixo requerido. Os critérios precisam representar a interface real. |
| Propriedades do material e forças | [Ficha de PLA](../materiais/bambu-pla-basic-v3.json), [OpenSees](../src/laboratorio3d/estrutura.py) e [controle independente](../tests/test_motores.py) | A tração de controle usa os módulos XY e Z da ficha. A placa de demonstração usa modelo elástico simplificado. O resultado informa rigidez no carregamento analisado. |
| Escoamento e movimento | [OpenFOAM](../src/laboratorio3d/aeronave.py), [polar e trajetória](../src/laboratorio3d/planeio.py), [campanhas](../src/laboratorio3d/campanha.py) | O controle tridimensional reproduziu os três coeficientes abaixo. A suíte cotidiana usa uma cavidade no solver e uma polar sintética para verificar a integração dinâmica. A triagem acelerada original em C++ era específica da campanha. A versão reutilizável dispõe da integração Python e de cenários parametrizados. |
| Otimização e acompanhamento | [Comparar perfis](../.agents/skills/fatiamento-fdm/scripts/comparar.py), [relação com desempenho](../.agents/skills/estruturas-fem/scripts/otimizar.py) e [supervisor](../.agents/skills/planejar-ensaios/scripts/supervisionar.py) | Reutilize casos com assinatura equivalente. Examine as diferenças por cenário e a região de falha. Preserve a tarefa e a evidência ao mudar o desenho. |
| Biblioteca e decisões | [Fichas e pesquisa local](../.agents/skills/validar-engenharia/references/biblioteca.md), [seleção de ferramentas](../.agents/skills/planejar-ensaios/references/ferramentas.md) | Há material integral com licença e fichas com links. Os [12 perfis](../.agents/skills/geometria-3d/references/formas.md) têm controles geométricos, comparação mecânica digital por eixo, variantes e fatiamentos. O painel distingue a seção ideal da previsão de fabricação. |
| Kits, custos e 3MF | [Montagem](../src/laboratorio3d/kit.py), [precificação](../.agents/skills/precificacao-3d/SKILL.md), [purga](../.agents/skills/projetos-3mf/scripts/purga.py) | Editor, duas disposições de mesa, orçamento ilustrativo e reabertura do 3MF em duas cores foram exercitados. O repasse real depende da cotação e venda correspondentes. |
| Aplicação externa | [Execução remota](../.agents/skills/fatiamento-fdm/scripts/remoto.py) e [integrações específicas](../.agents/skills/planejar-ensaios/references/recursos.md) | Os adaptadores usam artefatos locais ou canal SSH autorizado. O aplicativo móvel, o serviço privado Node/WASM, o servidor em nuvem, a conta de venda e a extensão nativa de origem têm configurações próprias. O acesso a uma impressora e ao AMS é individual. |
| Assistente | [Codex](codex.md), [gestão e GitHub Projects](../.agents/skills/gerir-projetos/SKILL.md), [versões](../.agents/skills/gerir-projetos/references/versoes.md) | Descoberta de skills e hooks pelo Codex, consulta MCP, adaptação à presença de Git/Jujutsu, retomada local e transições em quadro autorizado. A revisão por software verifica as entradas declaradas. O assistente deve buscar a interface receptora e medir também o que ficou implícito no pedido. |

![Resultados da placa tracionada e do controle tridimensional](controles.png)

O controle de estrutura usa a grade da placa gerada por [integrar.py](../.agents/skills/planejar-ensaios/scripts/integrar.py). No controle de escoamento, a curva é calculada com as forças e momentos da meia geometria, usando simetria, nas 160 iterações. A tabela compara as últimas duas janelas de 25 iterações. Os controles verificam execução e consistência numérica. Uma previsão sobre outra geometria exige suas próprias condições.

## O que já tem evidência

A [integração nativa com o Codex](codex.md) cobre herança, fluxos, plugin, consultas de resultados e acompanhamento. Veja os [testes isolados](../tests/test_codex.py).

| Necessidade | Caminho disponível | Evidência e limite |
|---|---|---|
| Abrir um projeto sem misturar dados | [Instalação](guia-tecnico.md), [criação de projeto](../ferramentas/projeto.py) e skills compartilhadas | [Isolamento, descoberta e importação](../tests/test_projeto.py). A instalação identifica ferramentas existentes. Licenças e acesso a contas dependem da pessoa. |
| Partir de uma queixa e comparar soluções | [Investigação](../.agents/skills/planejar-ensaios/references/investigacao.md), [artigos](../.agents/skills/validar-engenharia/references/artigos.md), [fichas](../.agents/skills/validar-engenharia/references/biblioteca.md) e [pesquisa](../.agents/skills/validar-engenharia/references/indice.md) | [Sessões independentes](atendimento.md). As fontes do índice exigem verificação. As sessões cobrem uma amostra de pedidos. |
| Modelar e visualizar | [CAD e relevo](../.agents/skills/geometria-3d/SKILL.md), [malhas](../src/laboratorio3d/geometria.py) e [vistas](../.agents/skills/renderizacao-3d/SKILL.md) | [Controles de desenho, exportação e visualização](../tests/test_projeto.py). Personalização e composição interativa em C4. |
| Economizar tempo e material | [Fatiamento por perfis](../.agents/skills/fatiamento-fdm/SKILL.md) e [Bambu Studio](../ferramentas/bambu.sh) | [Oito alternativas](atendimento.md). O tempo previsto depende da máquina. Cor e envio em C5. |
| Verificar se a peça cumpre sua função | [Material](../.agents/skills/materiais-fdm/SKILL.md), [engenharia](../tests/test_engenharia.py), [motores](../tests/test_motores.py) | Massa, centro, inércia, pontes, canais, cargas e movimento têm controles separados. Veja o alcance das integrações em C1–C3. |
| Montar e orçar a produção | [Lote e preço](atendimento.md), [cálculo por canal](../.agents/skills/precificacao-3d/scripts/precificar.py) | Seis peças em dois kits, orçamento com dados fictícios. Dependências de conta e de interface em C6–C7. |
| Distribuir e retomar | [Empacotamento](../ferramentas/empacotar.py) e [regras do assistente](../AGENTS.md) | O pacote confere o conteúdo de cada entrada. O fechamento integrado exige C8. |

## Critérios para considerar o ambiente completo

Os identificadores C1 a C8 vinculam o escopo técnico às atividades do GitHub Projects. O quadro mantém estado e histórico. Esta página mantém o requisito e a evidência para quem usa um clone sem acesso ao quadro. A existência de uma integração no produto de origem não a torna pré-requisito de instalação. Uma dependência específica deve ficar explícita.

Os resultados abaixo usam o Mac e casos neutros. [Procedimento para o assistente](../.agents/skills/planejar-ensaios/references/fluxos.md) · [Demonstração integrada](../.agents/skills/planejar-ensaios/scripts/integrar.py) · [Regressões](../tests/test_integracao.py).

<a id="c1"></a>

### C1 • Levar o caminho fatiado à verificação estrutural da peça

**Da peça ao redesenho.** O [fluxo integrado](../.agents/skills/planejar-ensaios/references/investigacao.md#funcao) relaciona o fatiamento de cada peça a massa, inércia, pontes, resposta funcional, tempo, consumo e custos disponíveis. O [exemplo reproduzível](../.agents/skills/estruturas-fem/scripts/otimizar.py) cruza quatro desenhos com dois perfis. No Mac, mover o reforço e mudar o perfil reduziu o tempo previsto de 703,3 para 640,3 s. As paredes explicam 37,4 s da diferença pelo detalhamento do fatiador. O consumo mudou de 1,813 para 1,807 g e a extensão na grade de 1 mm de 0,010306 para 0,010239 mm. Ganhos físicos pequenos exigem cautela. No mesmo mapa de deposição com uma extremidade fixa e grade de 1 mm, o deslocamento máximo sob 100 Pa aumentou de 0,0588 para 0,0893 mm. Sob torque de 1 N mm caiu de 0,0173 para 0,0119 mm. A grade de 2 mm manteve o sentido das duas diferenças. O modelo de espessura equivalente limita a precisão desses números em flexão. Se a prioridade for limitar a flecha sob pressão, preserve a nervura. Com o mesmo perfil 0,24, a alternativa com nervura até o apoio reduziu a flecha de 0,0893 para 0,0531 mm na grade de 1 mm, com acréscimo de 35,4 s e 0,120 g. Sob torque o deslocamento passou de 0,0119 para 0,0130 mm. O contraste se refere ao conjunto de alterações geométricas. A [ficha F8](../.agents/skills/validar-engenharia/references/biblioteca.md) orienta a hipótese.

A pressão em que a versão leve igualou a flecha calculada da referência a 100 Pa ficou entre 65,625 e 68,75 Pa na grade de 1 mm e entre 78,125 e 81,25 Pa na de 2 mm. A mudança com a grade impede fixar um limite único. É uma comparação de serviço do modelo, sem previsão de ruptura. As [comparações por fator](../src/laboratorio3d/campanha.py) preservam os casos fora dos limites e mostram o efeito em cada grandeza.

**Alcance dos motores.** [Cascas, pressão normal, peso próprio, torque, pulso e condução](../.agents/skills/estruturas-fem/references/pecas-fdm.md) têm [controles numéricos](../tests/test_funcao.py). Essa cobertura permite investigar mecanismos pertinentes à função. Ruptura, impacto com contato, fadiga, fluência e deformação sob calor dependem de leis e dados adicionais. Uma [sessão independente](atendimento.md) avaliou a interpretação de resultados disponíveis. A escolha e execução autônomas de todos os modos de análise não foram demonstradas.

**Executado em placa com abertura e nervura.** O caminho fatiado gerou uma grade de 30 × 6 painéis potenciais de 2 mm. A seção central preservou as duas células vazias e uma região reforçada. Reação de −10 N sob 10 N aplicados. A extensão axial deu 0,010189 mm por cascas e 0,009965 mm por barra, diferença de 2,24%. E de 2580 MPa e Poisson de 0,30 são hipóteses. O modelo projetado não representa a flexão excêntrica de uma nervura nem determina ruptura.

[Deposição](../.agents/skills/fatiamento-fdm/scripts/deposito.py) e [cascas](../src/laboratorio3d/estrutura.py).

**Critério de entrega**

Partir de um sólido neutro com abertura e reforço. Preservar eixos e unidades ao montar os painéis, comparar reações e deslocamento contra solução independente e separar hipóteses de propriedades medidas.

<a id="c2"></a>

### C2 • Integrar geometria externa, análise simplificada, CFD e trajetória

**Aeronave tridimensional.** O [fluxo de meia envergadura](../.agents/skills/fluidos-cfd/references/aeronave.md) usa [geometria e OpenFOAM](../src/laboratorio3d/aeronave.py), [polar e dinâmica longitudinal](../src/laboratorio3d/planeio.py). O controle público com corpo, asa e cauda teve 265.296 células, CL 0,38707, CD 0,22597 e Cm −0,01437 a 10 m/s e 6°. É uma referência de execução, sem qualificação de desempenho.

Em reprodução local de uma aeronave anterior, onze casos com as grades de origem reproduziram CL, CD e Cm com diferença absoluta inferior a 2 × 10⁻¹⁶. Incluem três resoluções, dois esquemas e três passos temporais. No primeiro ensaio com uma grade reconstruída, CL diferiu cerca de 4,2 × 10⁻⁶. Recuperar a grade exata resolveu a diferença. Nas quatro configurações, 72 cenários por configuração, a diferença máxima em alcance foi inferior a 5 × 10⁻¹⁴ m. Foram reutilizadas as polares históricas, com um nó recalculado. Os dados particulares ficam fora da distribuição. A sensibilidade da arfagem ao esquema excedeu a diferença entre as duas geometrias no ponto comparado. Reprodutibilidade não valida estabilidade lateral, transição ou alcance em voo real.

**Controle de seção 2D.** [Gerador e métodos](../src/laboratorio3d/perfil.py) e [comparação externa](../.agents/skills/validar-engenharia/references/controles.md). Oito simulações no OpenFOAM, com coeficientes de força e momento, comparação com vórtices e propagação em dois cenários. O sinal do momento rejeitou a hipótese de estabilidade estática no intervalo. A referência numérica cobre um ponto de arrasto.

[Fluidos](../src/laboratorio3d/fluidos.py), [movimento](../src/laboratorio3d/voo.py) e [controles numéricos](../.agents/skills/validar-engenharia/references/controles.md).

**Critério de entrega**

Usar uma geometria pública ou sintética. Reproduzir a mesma condição nos dois métodos, conferir malha e transiente, integrar cargas com referência no CG e propagar intervalos de incerteza até a decisão por cenário. Identificar extrapolação e validar contra dados publicados aplicáveis.

<a id="c3"></a>

### C3 • Retomar campanhas longas em segundo plano com restrições simultâneas

**Executado em processos separados.** Um lote de dois arranjos e duas quantidades foi interrompido após o primeiro resultado e retomado com reaproveitamento desse caso. Com limite fictício de 4 g, a produção unitária teve duas alternativas viáveis e a quantidade dupla não teve nenhuma. O [supervisor](../.agents/skills/planejar-ensaios/scripts/supervisionar.py) preserva os registros. O [motor](../src/laboratorio3d/campanha.py) também preserva empates. Após desligamento é necessário retomar pelo script.

[Retomada](../src/laboratorio3d/campanha.py) e [casos interrompidos](../tests/test_engenharia.py).

**Critério de entrega**

Em um estudo neutro com múltiplas respostas, interromper e retomar sem repetir casos íntegros. Preservar cobertura e empates por condição, restrições explícitas e estado acessível após fechar a sessão.

<a id="c4"></a>

### C4 • Generalizar a composição interativa e a personalização de kits

**Executado com duas peças retangulares.** O [editor local](../src/laboratorio3d/kit.py) mostra planta e vista frontal, altera dimensões e verifica a retirada vertical. A exportação grava a face superior e separa as peças na mesa. O Studio estimou 768,18 s na mesa manual e 767,52 s na automática, ambas com 2,721 g. O desvio na localização das paredes foi zero na precisão da leitura. Essa diferença de tempo é pequena demais para garantir ganho real.

[Montagens](../.agents/skills/geometria-3d/references/montagens.md) e [lotes](../.agents/skills/fatiamento-fdm/scripts/producao.py).

**Critério de entrega**

Usar duas peças neutras, redimensionar, empilhar e verificar a retirada, personalizar uma face, comparar arranjos e exportar um conjunto reproduzível. Manter desenhos e interfaces de marca separados.

<a id="c5"></a>

### C5 • Encadear personalização multicolorida, perfis e fabricação autorizada

**Arquivo e leitura de equipamento verificados separadamente.** O [gerador](../.agents/skills/projetos-3mf/scripts/cores.py) reabriu duas peças no Studio com cores distintas, perfis e volumes de transição fictícios preservados. O mapeamento exato foi exercitado com slots sintéticos. Uma leitura separada do painel pareado identificou quatro carretéis de PLA. Sem transferência, sincronização ou impressão. As cores do projeto de demonstração não representam os carretéis reais.

[3MF e limites de operação](../.agents/skills/projetos-3mf/SKILL.md) e [controle de purga](../.agents/skills/projetos-3mf/references/purga.md).

**Critério de entrega**

Conferir primeiro a paleta e os perfis em um arquivo neutro reaberto no Studio. Documentar o que ficou apenas no arquivo. Leitura de máquina depende de pareamento. Transferência real depende de autorização específica. Nunca iniciar automaticamente.

<a id="c6"></a>

### C6 • Completar a integração de orçamento com condições reais de venda

**Integração implementada, operação comercial real pendente.** O [adaptador de vendas](../.agents/skills/precificacao-3d/scripts/vendas.py) renovou credenciais simuladas, repetiu a consulta após resposta 401, combinou tarifa e frete, detectou um repasse R$ 1,00 abaixo da previsão e rejeitou data incompatível. Não houve uso de credenciais, contrato ou extrato de venda real. Estes dependem de autorização e de uma venda correspondente.

[Fontes e autenticação](../.agents/skills/precificacao-3d/SKILL.md) e [respostas sintéticas](../tests/test_producao.py).

**Critério de entrega**

Separar o cálculo local das credenciais. Conferir expiração, renovação, tarifas aplicáveis e conciliação por canal com dados autorizados. Tratar diferenças de contrato e impedir uso silencioso de dados vencidos.

<a id="c7"></a>

### C7 • Delimitar e portar os modos de uso fora da estação local

**Adaptadores portados.** O [editor](../src/laboratorio3d/kit.py) gera HTML autocontido com download da montagem. O [processo de fatiamento](../.agents/skills/fatiamento-fdm/scripts/remoto.py) recebeu um STL neutro e devolveu a estimativa com hash por entrada e saída padrão. O [adaptador macOS](../ferramentas/links.swift) consultou a associação existente sem alterá-la. A chamada entre dois hosts exige SSH configurado e autorizado. Não houve implantação, alteração de associação, execução em telefone físico ou envio a outro host.

[Dependências específicas das aplicações](../.agents/skills/planejar-ensaios/references/recursos.md).

**Critério de entrega**

Separar os adaptadores de aplicação dos projetos e dos segredos. Documentar uma entrada e uma saída neutras por integração. Demonstrar quais podem funcionar em um clone sem serviços privados, sem implantar ou mudar o sistema sem autorização.

<a id="c8"></a>

### C8 • Conferir a entrega integrada contra os fluxos de origem

**Execução integrada local com dependências isoladas.** O pacote gerou montagem, gravação, STLs, comparação de trajetórias, orçamento, controle estrutural e projeto de duas cores sem arquivos de projetos de origem. O orçamento fictício indicou R$ 133,64 para lucro de R$ 20,00 por kit monocromático. A evidência não cobre produção física, implantação externa, resultado comercial real ou equivalência integral com aplicações específicas. O fechamento completo depende da conciliação real de C6 e do escopo efetivamente validado.

[Pacote](../ferramentas/empacotar.py), [atendimento](atendimento.md) e [guia de instalação](guia-tecnico.md).

**Critério de entrega**

Reconciliar cada fluxo do inventário com artefato, método, dependências, resultado e limites. Conferir que um clone isolado conduz pedidos de fabricação, engenharia e orçamento sem código privado. Registrar pendências externas separadamente. Reabrir sempre que uma entrega alegada não puder ser reproduzida.

## Como revisar uma entrega

1. Comece pelo pedido real e reconstrua a sequência de entradas, transformações, decisões e saídas. Inclua aplicações auxiliares e conhecimento técnico usado. Compare a sequência ao mapa de recursos e às atividades. Registre uma lacuna se faltar uma etapa, mesmo que todos os arquivos estejam no pacote.
2. Vincule cada etapa à skill, comando ou método disponível e ao resultado que permite verificar sua função. Confira a transferência de unidades, versões, referências e restrições entre etapas. Reutilize as evidências existentes antes de executar algo novo.
3. Classifique o que está apenas documentado, o que foi executado com entradas sintéticas, o que usa serviço real e o que foi confirmado fisicamente. Não promova uma categoria por inferência.
4. Na distribuição, confronte os caminhos versionados com o manifesto e os bytes do pacote. Confirme que arquivos privados, credenciais e resultados de projetos ficaram fora. Registre a revisão publicada no quadro.
5. Se uma nova necessidade revelar uma ausência, associe-a ao fluxo de origem, registre o critério observável e atualize a matriz. Só conclua a entrega integrada quando cada ausência relevante estiver resolvida ou delimitada pelo usuário.

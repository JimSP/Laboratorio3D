# Laboratório 3D para Codex

**Crie uma peça, descubra onde ela falha e compare soluções antes de imprimir.** Descreva o uso ou traga um modelo. O Codex combina desenho 3D, pesquisa técnica, simulações de engenharia, planejamento da impressão e cálculo de custos.

[OpenSCAD e Blender para criar e visualizar](#desenhar-e-visualizar) · [OpenSees para analisar estruturas](#estruturas-deformação-e-calor) · [OpenFOAM para fluidos e viscosidade](#dinâmica-dos-fluidos-e-viscosidade) · [Bambu Studio para fabricar](#preparar-a-impressão-e-a-venda)

**[Baixar o ZIP](https://github.com/JimSP/Laboratorio3D/archive/refs/heads/main.zip)** · [Como funciona](#recursos-do-laboratório) · [Primeira peça](#primeira-peça) · [Girar uma peça em 3D](docs/suporte-96.stl) · [Índice](#índice)

## Instalar o plugin no Codex

**Mac com chip Apple e macOS 15+** ou **Ubuntu 24.04 x86-64**. Use internet. Você pode começar sem Git e sem impressora.

1. [Baixe o ZIP](https://github.com/JimSP/Laboratorio3D/archive/refs/heads/main.zip), extraia em uma pasta permanente e abra a pasta que contém `setup.sh`.
2. **No Codex**, abra essa pasta e escreva “Instale o Laboratório 3D com o plugin e crie meu-projeto”. **Pelo terminal**, o comando abaixo faz a mesma instalação e prepara o Codex de terminal caso ele falte.

   ```bash
   bash setup.sh --plugin meu-projeto
   ```

3. Acompanhe as permissões até aparecer **Projeto pronto**. Abra `projetos/meu-projeto` em uma nova sessão do Codex ou execute `bash codex-lab meu-projeto` na pasta principal. Entre na sua conta, confira **Laboratório 3D** em Plugins e revise as ações em `/hooks` para ativar a retomada automática.

O instalador aproveita o que já funciona, prepara as ferramentas que faltam e verifica o conjunto. Pode pedir senha de administrador e aceite de termos. No Ubuntu, o grupo Docker concede privilégios equivalentes aos de administrador. Mantenha a pasta no lugar para preservar o vínculo com o plugin.

[Guia do plugin](docs/codex.md#instalação-e-atualização) · [Instalar com Git](docs/guia-tecnico.md#instalação) · [Permissões e aplicativos](docs/guia-tecnico.md#o-que-o-instalador-prepara) · [Resolver problemas](docs/guia-tecnico.md#solução-de-problemas)

## Índice

**Começar**　[Instalação](#instalar-o-plugin-no-codex) · [Aplicativos e recursos](#recursos-do-laboratório) · [Primeira peça](#primeira-peça) · [Organização e retomada](#como-retomar-um-projeto)

**Projetar e testar**　[Geometria e montagem](#geometria-encaixes-e-montagem) · [Estruturas e calor](#estruturas-deformação-e-calor) · [Dinâmica dos fluidos](#dinâmica-dos-fluidos-e-viscosidade) · [Massa e movimento](#massa-equilíbrio-e-movimento)

**Decidir e produzir**　[Otimização e limites de uso](#otimização-e-limites-de-uso) · [Fatiamento e produção](#fatiamento-e-produção) · [Custos e preço](#custos-e-preço-de-venda)

## Recursos do Laboratório

**O Codex conduz a investigação.** As [especialidades do Laboratório](docs/guia-tecnico.md#skills-e-referências) orientam o assistente a identificar a função da peça, consultar fontes, criar alternativas e testá-las nas mesmas condições. Você pode começar pelo desenho, por um problema de uso ou por uma meta de produção.

**O ambiente executa os controles.** O relatório de engenharia aplica a [bateria de 120 avaliações por sólido](#estruturas-deformação-e-calor). O assistente acrescenta os estudos específicos da aplicação, como simular o escoamento de um líquido. Antes de recomendar a impressão, o verificador confere se modelo, fatiamento e resultados pertencem à mesma versão.

### Desenhar e visualizar

| Para fazer o quê | Aplicativos e ferramentas | O que fica visível |
|---|---|---|
| [Criar uma peça sob medida](.agents/skills/geometria-3d/SKILL.md) | **OpenSCAD** e **BOSL2** | Desenho ajustável. Mude largura, espessura, furos ou nervuras e gere outro STL. |
| [Adaptar e montar peças](#geometria-encaixes-e-montagem) | **Trimesh** e **Manifold3D** | Dimensões, volume, cortes, uniões, folgas e colisões durante o movimento. |
| [Transformar uma imagem em relevo](.agents/skills/geometria-3d/SKILL.md#modelagem-e-relevo) | **Pillow** e gerador de relevo | A imagem vira uma superfície 3D. O assistente confere recorte, escala, espessura e definição nas camadas. |
| [Examinar e apresentar](.agents/skills/renderizacao-3d/SKILL.md) | **Mitsuba**, **Blender** e visualizador 3D | Vistas de frente, lado e topo, perspectiva, cena editável e página para girar a peça no navegador. |

O instalador procura o OpenSCAD no computador e pode usar a versão WebAssembly com Node.js. Para gerar cenas, usa o Blender disponível ou instala seu motor Python **bpy**. A edição visual de arquivos `.blend` requer a interface do Blender.

### Investigar e comparar

| Área | Ferramentas | O que você pode comparar |
|---|---|---|
| [Forma e rigidez](.agents/skills/geometria-3d/references/formas.md) | Biblioteca de 12 seções e [guias de mecânica](.agents/skills/geometria-3d/references/mecanica.md) | Distribuição de material, espessuras, cantos e reforços. |
| [Materiais e orientação](.agents/skills/materiais-fdm/references/pla-basic.md) | Fichas técnicas, incluindo a do PLA Basic | Rigidez e resistência ao longo dos filamentos e entre camadas, além da temperatura de uso. |
| [Mecânica e condução de calor](#estruturas-deformação-e-calor) | **OpenSees**, cálculo de sólidos do Laboratório, **NumPy** e **SciPy** | Deformações, tensões, efeito de cargas súbitas e passagem de calor. |
| [Dinâmica dos fluidos](#dinâmica-dos-fluidos-e-viscosidade) | **OpenFOAM** em **Docker** | Efeitos da viscosidade, vazão, pressão, velocidade, atrito, forças e momentos. |
| [Distribuição de massa e movimento](#massa-equilíbrio-e-movimento) | Análise do material depositado e modelos de movimento | Peso, centro de gravidade, inércia e resposta a forças externas. |
| [Otimização](#otimização-e-limites-de-uso) | Campanhas de simulação e gráficos com **Matplotlib** | Qual opção atende melhor a cada condição e onde ela deixa de funcionar. |

**De onde vêm os critérios?** O assistente pesquisa nos [artigos disponíveis na íntegra](.agents/skills/validar-engenharia/references/artigos.md), nas [fichas de engenharia](.agents/skills/validar-engenharia/references/biblioteca.md) e no [índice de fontes](.agents/skills/validar-engenharia/references/indice.md). Pode consultar documentos com **PyMuPDF** e buscar fontes originais. Uma hipótese vira uma comparação entre versões sob as mesmas condições. [Como os cálculos são conferidos](docs/ensaios.md#controles).

### Preparar a impressão e a venda

| O que fazer | Ferramenta | O que você descobre |
|---|---|---|
| [Comparar perfis](#fatiamento-e-produção) | **Bambu Studio** e analisador de G-code | Tempo e gramas por opção. Mostra os caminhos do bico, pontes, suportes, deslocamentos, limpeza e canais obstruídos. |
| [Planejar cores](docs/cobertura.md#c5) | Leitor e gerador de **3MF**, projetos do **MakerWorld**, **AMS** e [**Purga 50**](.agents/skills/projetos-3mf/references/purga.md) | Compara as cores do arquivo com os carretéis do alimentador automático e estima o descarte nas trocas. Preserva as calibrações e testa alterações em cópia, a pedido. |
| [Montar kits e lotes](docs/cobertura.md#c4) | Editor local no navegador e organizador de mesas | Planta, vista frontal, peças por kit, possibilidade de retirada, colisões e diferença entre distribuição manual e automática. |
| [Calcular quanto cobrar](#custos-e-preço-de-venda) | Calculadora de custos e [comparador de vendas](docs/cobertura.md#c6) | Custo por unidade, preço de equilíbrio e lucro por canal. Com cotação e extrato da mesma venda, compara o repasse previsto com o recebido. |

**Integrações no Brasil.** Com autorização, o assistente pode [consultar energia na ANEEL, frete nos Correios e tarifas no Mercado Livre](.agents/skills/precificacao-3d/SKILL.md#atualização-de-custos). O Mercado Livre exige acesso à conta. Os exemplos de venda usam dados fictícios.

**Você controla a impressora.** O assistente pode trabalhar com perfis de fábrica ou exportados. Consultar o equipamento, enviar um arquivo e iniciar a impressão são ações distintas, cada uma com sua autorização. O [fatiamento em outro computador](docs/cobertura.md#c7) requer conexão SSH configurada.

[Acompanhar uma primeira peça](#primeira-peça) · [Como o Codex organiza o trabalho](#como-retomar-um-projeto) · [Voltar ao índice](#índice)

## Primeira peça

Descreva a ideia. O assistente cria uma pasta própria, registra o objetivo e mostra o link. Abra a pasta em uma nova sessão do Codex e escreva **“Continue o projeto”**. Se você já iniciou o trabalho, pode continuar na sessão atual. Para acompanhar os próximos projetos no GitHub, peça uma vez **“Gerencie os novos projetos no meu quadro privado”**. [Como funciona a gestão automática](docs/codex.md#gestao).

> Tenho uma gaveta baixa e quero organizar as ferramentas. A divisória que já tenho precisa continuar cabendo.

Esse é o ponto de partida. Uma foto, um rascunho, um STL ou um projeto 3MF ajudam. O assistente recupera as medidas disponíveis e indica onde medir se faltar uma dimensão decisiva. Ele conduz a investigação, escolhe as ferramentas e compara as correções.

| 1. A gaveta abre? | 2. A parede cede? | 3. Onde economizar? |
|---|---|---|
| [![Corte no Blender com a travessa e as duas alturas](docs/gaveta.jpg)](docs/organizador.md#1-identificar-o-obstáculo) | [![Curvas da parede sob a força da mola](docs/parede.png)](docs/organizador.md#3-testar-o-efeito-da-mola) | [![Caminhos do bico na camada 90](docs/camada.png)](docs/organizador.md#2-localizar-a-economia) |
| A caixa cabia com a gaveta aberta e fechada. No caminho, batia na travessa após **5 mm**. | A divisória tem uma mola. Com paredes finas, o deslocamento livre previsto de **3,48 mm** superou os **3 mm** de folga. | O fatiamento revelou quantas linhas formavam a parede. Afinar só o fundo apoiado poupou **3,38 g** por caixa. |

O desenho corrigido passou de 36 para 30 mm de altura. Sob a mesma força da mola (15 N nos 20 mm centrais da lateral), a parede de 2 mm cedeu **1,32 mm** na simulação. Ao reduzir só o fundo de 2 para 1,4 mm, a estimativa do Bambu Studio caiu de 44,65 para 41,27 g. [Veja os desenhos, as cargas e os resultados](docs/organizador.md).

**Você recebe o modelo e um relatório visual em HTML** com a região testada, as curvas, a comparação das alternativas e a recomendação. Se o objetivo inclui produção, entram também o arquivo de fabricação, o tempo, o consumo e o orçamento.

**Experimente sem impressora.** Abra a pasta principal no Codex e peça a demonstração do suporte. O Laboratório cria a peça, compara três configurações no Bambu Studio e monta um orçamento fictício. [Ver o resultado agora](docs/ensaios.md#o-suporte-que-pode-ficar-pronto-17-minutos-antes).

<a id="modelagem-e-encaixe"></a>

## Geometria, encaixes e montagem

**O desenho precisa funcionar junto com as outras peças.** O assistente identifica as medidas que devem permanecer fixas e as que podem mudar. O Laboratório confere o sólido exportado, mede folgas nas seções críticas e verifica o caminho de montagem, uso e retirada. Depois, compara as aberturas com as linhas que o bico vai depositar.

Isso inclui interferências que só aparecem durante o movimento. Em um [teste de abertura](docs/atendimento.md#autonomia-em-montagens), um porta-chaves cabia com a porta fechada e totalmente aberta. No caminho, tocava a prateleira a 39,4°.

**Uma base menor ainda serve nos parafusos antigos?** Ao encurtar um suporte de 100 para 90 mm, o primeiro desenho deslocou cada furo 5 mm para dentro. O modelo era sólido e imprimível. A montagem falharia.

[![Suporte com quatro parafusos e vista da base corrigida. A largura caiu de 100 para 96 mm e os centros dos furos continuam separados por 78 mm.](docs/suporte-medidas.jpg)](docs/suporte-96.stl)

A correção preservou os **78 mm entre os centros dos furos** e reduziu a base para **96 mm**. O Laboratório conferiu também as 40 camadas da base para verificar se o caminho dos parafusos permanecia aberto depois do fatiamento.

**[Girar o suporte corrigido no GitHub](docs/suporte-96.stl)** · [Conferir as medidas e o método](docs/cobertura.md#revisão-do-ambiente-por-função)

<a id="como-encontrar-pontos-fracos"></a>

## Estruturas, deformação e calor

**Quanto a peça cede, onde o esforço se concentra e como o calor atravessa o material?** A análise por elementos finitos divide a peça em pequenas regiões para calcular a resposta de cada uma. O Laboratório estuda sólidos em 3D e representa paredes e placas finas com painéis no OpenSees.

**10 condições × 6 posições de apoio × 2 níveis de detalhe = 120 avaliações por sólido STL.** O Laboratório repete cada cálculo com uma divisão mais fina do modelo para descobrir se a precisão da simulação muda a escolha.

- **Esforços contínuos.** Oito casos cobrem flexão em duas direções, tração, compressão, torção, pressão, peso próprio e esforços combinados. O relatório mostra deslocamentos e tensões, inclusive o cisalhamento que tende a fazer uma região deslizar sobre outra.
- **Cargas súbitas.** Um pulso de força permite acompanhar o pico de deslocamento e a oscilação depois que a carga termina.
- **Condução térmica.** Uma diferença de temperatura entre faces mostra como a forma afeta a passagem de calor. Com as propriedades de cada camada, o cálculo de isolamento estima a potência térmica transmitida e a queda de temperatura por camada.

A bateria usa um sólido elástico uniforme e uma condutividade de referência. Para estudar o produto impresso, o assistente acrescenta apoios e cargas de uso, considera a orientação das camadas e pode reconstruir a espessura de um painel a partir das linhas de impressão. [Ver métodos e condições de cálculo](docs/ensaios.md#resistencia).

![Sob 10 N, o tubo de 2 mm ultrapassa a folga de 0,15 mm e o de 2,4 mm permanece dentro dela. Comparação com a barra maciça e o perfil I.](docs/varredura.png)

**Por que refinar o cálculo?** O tubo de 2 mm parecia caber na folga de 0,15 mm. A diferença entre os primeiros resultados era maior que a folga restante. O ambiente repetiu o cálculo com mais detalhe e a ponta chegou a **0,1514 mm**. Com parede de 2,4 mm, o deslocamento caiu para **0,1263 mm**, à custa de **17,9% mais volume no desenho**.

<a id="dutos-e-voo"></a>

## Dinâmica dos fluidos e viscosidade

**Como o ar ou um líquido se move dentro de uma peça ou ao redor dela?** O OpenFOAM calcula a velocidade e a pressão em diferentes pontos. Essa técnica, chamada dinâmica dos fluidos computacional (CFD), ajuda a localizar uma restrição de passagem ou a estimar a força do vento sobre uma superfície.

| O que investigar | O que a simulação compara | Que decisão isso ajuda a tomar |
|---|---|---|
| **Efeito da viscosidade** | Mantém a geometria e a vazão, varia a viscosidade informada e compara a diferença de pressão necessária e o atrito nas paredes. | Escolher uma passagem que continue atendendo à vazão desejada com fluidos diferentes. |
| **Escoamento interno** | Com a mesma diferença de pressão entre entrada e saída, compara vazão, velocidades e regiões onde o fluido recircula. | Redimensionar uma abertura, suavizar uma curva ou redistribuir saídas. |
| **Escoamento externo** | Varia a forma, a orientação e a velocidade do fluido. Separa as forças da pressão das forças de atrito na superfície. | Reduzir arrasto, alterar sustentação ou localizar uma tendência de giro. |
| **Evolução no tempo** | Compara uma condição estabilizada com a evolução de pressões, velocidades e forças ao longo do tempo. | Descobrir se uma carga oscila ou tem picos que o valor estabilizado esconde. |

**Viscosidade é a resistência interna do fluido ao escoamento.** Com o valor informado para cada líquido, é possível estudar, por exemplo, se um dosador mantém a vazão desejada ao trocar um líquido mais fluido por outro mais viscoso. A comparação indica se vale mudar a abertura ou a pressão de alimentação.

**Como o estudo é preparado.** O assistente define o fluido, as entradas, as saídas e as paredes. Confere o balanço de massa e repete o cálculo com regiões menores ou intervalos de tempo mais curtos para verificar se a conclusão se mantém. Os casos prontos de perfil e aeronave usam escoamento laminar. Para [escoamentos turbulentos](https://api.openfoam.com/2312/pimpleFoam_8C.html), o assistente precisa configurar e verificar um modelo de turbulência para a geometria e a faixa de velocidades do projeto.

[Fluxo de trabalho com OpenFOAM](.agents/skills/fluidos-cfd/SKILL.md) · [Malha e convergência](.agents/skills/fluidos-cfd/references/malha-e-convergencia.md) · [Cálculo de forças e momentos](https://doc.openfoam.com/2606/tools/post-processing/function-objects/forces/forces/)

## Massa, equilíbrio e movimento

Duas peças com o mesmo contorno e o mesmo peso podem se comportar de formas diferentes. **Importa onde está o material.** Para uma peça de um único material, o Laboratório lê os caminhos de plástico previstos pelo fatiador e estima três propriedades.

| Propriedade | O que você descobre |
|---|---|
| Massa | Quanto material ficará na peça, separando o que será descartado na fabricação. |
| Centro de gravidade | Onde o peso atua em relação a um apoio, eixo ou ponto de suspensão. |
| Momento de inércia | Como a distribuição do material altera a resistência a mudanças de rotação em torno de um eixo. |

**Uma aplicação é o voo de um planador.** O simulador longitudinal combina essas propriedades com a sustentação, o arrasto e a tendência de girar o nariz para cima ou para baixo. Para cada velocidade e ângulo de lançamento, compara equilíbrio, resposta a pequenas perturbações, distância e tempo de voo.

[Propriedades calculadas a partir do fatiamento](.agents/skills/fatiamento-fdm/scripts/deposito.py) · [Exemplo de aerodinâmica e trajetória](docs/ensaios.md#fluidos)

<a id="quanto-plástico-dá-para-tirar"></a>

## Otimização e limites de uso

**Em quais condições uma mudança ajuda e em quais ela prejudica?** O Laboratório pode cruzar medidas da peça, propriedades do material, cargas, velocidades e configurações de impressão. Cada combinação forma um cenário que pode ser repetido e conferido.

1. **Comparar.** Mede a diferença para a referência em cada cenário. Registra empates, falhas e opções que ultrapassam algum limite.
2. **Investigar.** Compara pares em que só um fator mudou e procura as situações em que o resultado se inverte. Refina a busca perto dos limites observados.
3. **Recomendar.** Mostra o ganho de cada alternativa e o que ela custa em outros critérios. Se a escolha mudar com o uso, indica a melhor opção para cada condição.

[Como funcionam as campanhas de comparação](docs/cobertura.md#c3)

**Exemplo de redução de material.** O que muda ao afinar todas as paredes ou só o fundo de um organizador? O Laboratório cruzou quatro desenhos, sete forças laterais, duas cargas na frente e duas larguras de contato. O gráfico mostra uma das 112 combinações.

![Simulação com 10 N por lado e na frente. As versões D e E cedem cerca de 0,83 e 0,84 mm de lado, mas 0,77 e 1,98 mm na frente.](docs/paredes-e-consumo.png)

Na previsão do Bambu Studio, a versão E economiza **3,74 g e 1 min 42 s** por unidade em relação à D. Se houver só 1 mm livre na frente, a simulação acima favorece **D**. A frente de E alcançaria o obstáculo. Sem a força frontal, a diferença nesse ponto ficou abaixo de 0,001 mm nos 14 cenários comparados.

<details>
<summary>Ver os números dos quatro desenhos e as condições do cálculo</summary>

| Fundo e paredes | Filamento | Lado cede | Frente cede |
|---|---:|---:|---:|
| B · tudo com 2 mm | 44,65 g | 0,82 mm | 0,76 mm |
| C · tudo com 1,4 mm | 33,30 g | 2,16 mm | 2,00 mm |
| D · apenas o fundo com 1,4 mm | 41,27 g | 0,83 mm | 0,77 mm |
| E · apenas as laterais longas com 2 mm | 37,53 g | 0,84 mm | 1,98 mm |

O Bambu Studio estimou consumo e tempo para PLA Basic numa A2L, bico de 0,4 mm e camadas de 0,20 mm. O OpenSees calculou o deslocamento com fundo apoiado, malha de 3 mm e forças de 10 newtons nas faixas centrais de 12 mm. O estudo completo também compara uma malha mais fina e a perda de apoio do fundo. São simulações de uso. A força da mola e a folga de outra gaveta podem mudar a escolha.

</details>

[Como foram calculados os 112 casos](docs/organizador.md#ciclo) · [Abrir o desenho ajustável](docs/organizador.scad) · [Como a alternativa E surgiu](docs/organizador.md#autonomia)

<a id="tempo-de-impressão-e-consumo"></a>

## Fatiamento e produção

O Bambu Studio divide a peça em camadas. O Laboratório lê as instruções de impressão, conhecidas como G-code, para conferir o que a máquina vai fazer.

- **Qualidade da peça.** Localiza pontes sobre vãos, procura material obstruindo passagens retas e verifica as dimensões de paredes e aberturas.
- **Tempo e desperdício.** Compara perfis na mesma máquina e examina os percursos de impressão, as viagens do bico e as trocas de cor. Quando o perfil detalha o consumo, separa o plástico da peça do gasto com suportes, limpeza e torre de purga.
- **Produção em série.** Compara disposições na mesa, confere se cada kit está completo e gera uma [ficha de produção](docs/atendimento.md#produção-em-lote) com quantidades, consumo e prazo do lote.

**A opção mais rápida também usa menos plástico?** Veja as estimativas para o suporte de 100 mm da demonstração, na mesma Bambu Lab A2L com PLA Basic.

| Camada | Tempo estimado | Filamento |
|---|---:|---:|
| 0,16 mm | 1 h 20 min | 28,55 g |
| 0,20 mm | 1 h 06 min | **27,19 g** |
| 0,24 mm | **1 h 03 min** | 28,69 g |

A camada de 0,24 mm poupa 17 minutos frente à de 0,16 mm. Se puder esperar mais três minutos, a de 0,20 mm economiza 1,50 g em relação à mais rápida. [Inspecionar camadas, cores e lotes](docs/ensaios.md#fabricacao)

<a id="quanto-cobrar-pela-impressão-3d"></a>

## Custos e preço de venda

O orçamento parte do tempo e do consumo da versão escolhida. O Laboratório distribui o custo da impressão entre as unidades vendáveis do lote e soma mão de obra, insumos e reserva para reimpressão. Por pedido, considera embalagem, frete, taxas, impostos e comissões. Assim você pode comparar venda direta e marketplace, calcular quanto sobra a um preço dado ou encontrar o preço para um lucro desejado.

**Exemplo com valores fictícios.** O organizador D usa **R$ 4,95 de filamento** com o rolo a R$ 120 por quilo. A impressão chega a **R$ 9,32** ao incluir máquina, energia, manutenção e reserva para reimpressão. Com trabalho e insumos, produzir uma unidade custa **R$ 30,32**.

![Preço fictício de R$ 143,79. Produção de R$ 30,32, pedido e custos fixos de R$ 52,84, canal e tributos de R$ 40,63 e lucro de R$ 20.](docs/preco-organizador.png)

Nesse pedido, a venda cobre as despesas a **R$ 118,15**. Para sobrar R$ 20, o preço chega a **R$ 143,79**.

[Abrir a conta do organizador](docs/organizador.md#orcamento) · [Comparar venda direta e marketplace](docs/cobertura.md#c6)

## Como retomar um projeto

**Cada projeto novo ganha uma pasta e um repositório Git local próprios.** Desenhos, dados e resultados ficam separados. As ferramentas e a biblioteca são compartilhadas. Ao voltar, abra a pasta da peça no Codex. O assistente recupera a tarefa, confere o que mudou e retoma pelo primeiro resultado pendente.

| O que acontece nos bastidores | Como funciona |
|---|---|
| [Coordenar especialidades](docs/codex.md#o-que-é-compartilhado) | O plugin usa dois guias de trabalho, chamados **skills**, para conduzir o trabalho e buscar informação técnica. O projeto dá acesso a outras 11, do planejamento à precificação. |
| [Consultar o trabalho em andamento](docs/codex.md#consultas-e-execução) | O servidor local **MCP** permite ao Codex consultar materiais, tarefas, fatiamentos e campanhas. O supervisor acompanha cálculos e registra a conclusão. |
| [Preservar resultados](docs/codex.md#gestao) | As ações automáticas do Codex (**hooks**) lembram o assistente de recuperar o plano e revisar a entrega. Campanhas interrompidas retomam os casos pendentes e reaproveitam resultados válidos. |
| [Conferir antes de fabricar](.agents/skills/planejar-ensaios/references/visual.md) | O verificador cruza modelo, fatiamento, relatório e critérios de uso. Se a peça mudar, a recomendação anterior precisa de nova conferência. |
| [Controlar versões e tarefas](.agents/skills/gerir-projetos/references/versoes.md) | **Git** mantém o histórico local, com **Jujutsu** opcional. Quem autorizar pode usar **GitHub CLI (gh)** e **GitHub Projects** para acompanhar etapas e evidências num quadro privado. |
| [Localizar código e documentação](docs/codex.md#busca-de-código-e-apis) | **ripgrep** encontra trechos, **Graphify** mostra relações entre arquivos, **RTK** resume saídas e **Context7** consulta documentação pública de bibliotecas. |

O instalador usa **uv** para preparar o Python e as bibliotecas do projeto. O [guia técnico](docs/guia-tecnico.md) detalha as dependências. A [matriz de cobertura](docs/cobertura.md) separa os fluxos demonstrados das integrações que exigem acesso externo. Veja também os [cenários de autonomia do assistente](docs/atendimento.md).

**[Instalar e começar](#instalar-o-plugin-no-codex)** · [Voltar ao índice](#índice)

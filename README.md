# Laboratório 3D

**Conte o que a peça precisa fazer. O assistente escolhe os testes.** Você pode começar com uma foto, um desenho, uma peça pronta ou uma ideia. O Codex usa o Laboratório 3D para investigar o problema, experimentar alterações e explicar qual desenho ou ajuste vale a pena fabricar.

Imagine uma caixa que precisa carregar 1 kg de objetos. O fundo cede quando você levanta a caixa pelas alças e a impressão está demorando. Já há informação para começar. Se faltar um dado decisivo, como a maneira pela qual os objetos se apoiam, o assistente pergunta em linguagem comum.

Quando uma alça falha, por exemplo, o assistente verifica em que camada o vão começa a fechar e como a carga chega às paredes. Isso ajuda a escolher entre mudar o caminho de impressão e reforçar a peça. [Como o assistente escolhe as ferramentas e os testes](.agents/skills/planejar-ensaios/references/ferramentas.md).

A instalação gera um painel local de verificação por atividade. O assistente consulta os resultados, investiga o que falhou e mostra o efeito para seu projeto. [Veja como as ferramentas foram verificadas](docs/cobertura.md#revisão-do-ambiente-por-função).

## O que você recebe

Em cada entrega de peça, o assistente mostra um painel e entrega um relatório que abre no navegador. As imagens mostram a montagem, as curvas localizam o problema e a tabela compara as opções. No exemplo abaixo, encurtar a base deslocou os furos. A terceira versão recuperou o encaixe e manteve parte da economia.

![Comparação do suporte com a furação original, deslocada e corrigida](docs/encaixe.png)

[Como a revisão é feita](.agents/skills/planejar-ensaios/references/visual.md) · [Verificações disponíveis](docs/cobertura.md)

## Instalar o plugin no Codex

Use **macOS 15 ou posterior com chip Apple** ou **Ubuntu 24.04 x86-64**. A primeira instalação precisa de internet. Mantenha a pasta do laboratório em um local permanente, pois ela contém as ferramentas que o plugin usa.

1. [Baixe o Laboratório 3D em ZIP](https://github.com/JimSP/Laboratorio3D/archive/refs/heads/main.zip) e extraia a pasta. Quem já tem o repositório pode usar a própria pasta atualizada.
2. No Codex, abra a pasta que contém `setup.sh`. Envie esta mensagem uma vez.

   > Instale o Laboratório 3D com o plugin do Codex, prepare meu primeiro projeto e confira se tudo funciona. Use o nome meu-projeto.

3. Acompanhe as solicitações do sistema. O instalador procura aplicativos compatíveis, instala os ausentes e executa as verificações. Senha de administrador, termos de uso e acesso à conta ficam com você.
4. Quando aparecer **Projeto pronto**, abra `projetos/meu-projeto` em uma nova sessão do Codex. Confira a pasta antes de confiar nela. Confira se **Laboratório 3D** aparece em Plugins. Para ativar a retomada automática, abra o Terminal na pasta do laboratório, execute `./codex-lab meu-projeto`, digite `/hooks` no Codex e revise e aprove as ações do laboratório para abertura, nova mensagem e conclusão.
5. Descreva o que espera da peça ou anexe o arquivo. Uma primeira experiência possível é abrir a demonstração do suporte ilustrado abaixo. Ela funciona sem impressora conectada.

### Se você ainda vai instalar o Codex ou prefere o terminal

Abra o Terminal na pasta extraída. O mesmo comando prepara o ambiente, instala a versão de terminal do Codex se faltar, registra o plugin e cria o projeto.

```bash
./setup.sh --plugin meu-projeto
```

Depois, abra o projeto com o comando abaixo. Ele também localiza o Codex instalado dentro do laboratório. Entre na sua conta quando solicitado e confira `/hooks` conforme o passo 4.

```bash
./codex-lab meu-projeto
```

Pode repetir a instalação para concluir uma etapa interrompida. Os projetos ficam separados e o instalador preserva as instruções personalizadas. Para criar outra peça, basta informar ao assistente que se trata de um novo projeto.

<details>
<summary>O que será instalado e quais permissões podem aparecer?</summary>

O ZIP permite começar mesmo sem Git. A instalação verifica o Git e prepara os componentes do sistema quando faltam. Cada peça nova ganha um repositório Git local independente. O assistente confere o que já mudou, preserva o trabalho anterior e só grava commits ou publica com autorização. Dados locais e resultados ficam fora do histórico por padrão. Pastas existentes mantêm o controle de versões que já possuem. Quem usa Jujutsu pode incluir `--jj` antes do nome no comando de instalação para criar uma peça com Jujutsu e Git juntos.

- **Integração** — Codex CLI, GitHub CLI, plugin local e quatro consultas de leitura para os resultados e o material. O cadastro de impressoras e o login no GitHub são individuais.
- **Pesquisa técnica** — o assistente localiza código e relações entre ferramentas, resume registros extensos e confere as APIs instaladas. Consultas públicas de documentação usam Context7 pela internet. Arquivos privados ficam no projeto. [Como funciona](docs/codex.md#busca-de-código-e-apis).
- **Cenas editáveis** — o plugin reaproveita o Blender 4.2 ou posterior quando disponível. Se faltar, instala o [motor Python oficial do Blender](https://pypi.org/project/bpy/5.2.6/) em uma pasta isolada. O assistente gera a cena, abre de novo para conferir a escala e entrega uma imagem. A interface de desktop é opcional.
- **Desenho e fabricação** — Bambu Studio, biblioteca BOSL2 e OpenSCAD. Quando falta o aplicativo OpenSCAD, o laboratório instala o motor local com Node.js, suficiente para gerar as peças.
- **Engenharia e visualização** — Python isolado com uv, OpenSees, Mitsuba, bibliotecas de geometria e cálculo, Docker e a imagem do OpenFOAM. Uma imagem compatível existente é reutilizada.
- **Mac** — as ferramentas da Apple podem abrir uma janela de instalação. O Docker Desktop pode pedir autorização e concordância com seus termos. O instalador pode obtê-lo diretamente da Docker.
- **Ubuntu** — o sistema pode pedir acesso administrativo para pacotes e para iniciar o Docker. Se a conta precisar de acesso ao grupo docker, o instalador explica o privilégio e pede autorização. A associação ao grupo equivale a acesso de administrador. Depois da alteração, saia da conta e entre novamente.

[Guia de instalação e solução de problemas](docs/guia-tecnico.md) · [Como o plugin e a retomada funcionam](docs/codex.md)

</details>

## Quem organiza o trabalho?

O assistente mantém as tarefas da peça. Ao iniciar uma entrega em etapas, ele recupera o ponto de parada, define o que precisa demonstrar, inclui as descobertas na fila e registra a evidência de cada conclusão. Uma pergunta no meio do trabalho mantém a prioridade. Um pedido de mudança explícito atualiza o plano.

O registro funciona localmente. Se você quiser acompanhar pelo GitHub, basta autorizar o uso do Projects para a peça. O assistente verifica o acesso e prepara o quadro privado na sua conta. A autenticação é individual. Quando a conexão volta, o assistente confere e sincroniza as mudanças na próxima operação. [Como a gestão funciona](docs/codex.md#gestao)

## Veja um exemplo

<img align="right" src="docs/suporte.png" width="290" alt="Suporte azul com quatro furos na base e um anel central">

**Este suporte estava demorando para imprimir.** Para descobrir quanto tempo dava para economizar, o assistente comparou três alturas de camada no Bambu Studio, mantendo a mesma peça, impressora e material.

| Camada | Tempo previsto | Plástico |
|---|---:|---:|
| 0,16 mm | 1 h 20 min | 28,55 g |
| 0,20 mm | 1 h 06 min | **27,19 g** |
| 0,24 mm | **1 h 03 min** | 28,69 g |

Para terminar mais cedo, a escolha é **0,24 mm**. Ela poupa 17 minutos em relação a 0,16 mm. Se o objetivo for reduzir o consumo, **0,20 mm** economiza 1,50 g de plástico em troca de 3 minutos a mais que a opção mais rápida.

<small>Estimativas para uma Bambu Lab A2L com bico de 0,4 mm e PLA Basic. Os resultados dependem da peça e das configurações. A resistência e o acabamento precisam de avaliação própria.</small>

<br clear="right">

O assistente pode abrir a demonstração do suporte, mostrar a peça em 3D e explicar o orçamento. Pelo terminal, o mesmo exemplo é gerado com `./exemplo` na raiz do laboratório. Os custos são ilustrativos e a demonstração mantém a impressora parada.

## Como o assistente decide o que testar

Na caixa do exemplo, a mesma peça trabalha de duas maneiras. Sobre a mesa, o fundo recebe apoio. Durante o transporte, o peso passa do fundo para as laterais e chega às mãos. **A diferença muda onde o assistente procura a falha.**

1. **Entender o uso.** O assistente recupera dimensões, material, impressora e resultados da peça. Para a caixa, considera a carga distribuída de 1 kg, o peso próprio e o apoio nas duas alças durante o transporte.
2. **Investigar a causa.** Consulta a [biblioteca técnica](.agents/skills/validar-engenharia/references/biblioteca.md), identifica onde o fundo se deforma e onde o esforço se concentra. Compara a caixa original com variações de espessura e nervuras acima de um fundo plano.
3. **Conferir a fabricação.** Verifica se o fatiador preservou as paredes, onde os fios se apoiam no fechamento das alças e quantos minutos e gramas cada alternativa consome. Se o fatiamento modificou a região resistente, volta ao cálculo com a seção que será impressa.
4. **Recomendar.** Mostra o efeito de cada mudança, qual atende ao uso e por quê. Se uma alternativa economiza tempo, mas perde rigidez, o assistente investiga onde devolver material e compara a correção com a referência.

A vantagem é descobrir **onde uma mudança ajuda**. Engrossar toda a caixa custa material até nas regiões que já funcionam. A comparação mostra se um reforço localizado resolve a deformação e quanto custa imprimi-lo. Esse é um exemplo de investigação. Os valores de cada peça vêm dos seus próprios arquivos e condições de uso.

## O que o laboratório investiga por iniciativa própria

As situações abaixo ilustram como o assistente trabalha. Ele seleciona as verificações aplicáveis a cada peça. As tabelas são para quem quer entender as decisões.

<details>
<summary><strong>Uma peça cede, gira, esquenta ou quebra perto da fixação</strong></summary>

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| Uma trava estica ou abre entre camadas | Usa a ficha do material na direção impressa e compara tração no plano e entre camadas. Confere o alongamento com o cálculo de uma barra. | Mostra quando girar a peça ou aumentar a seção pode ajudar. |
| Uma prateleira arqueia | Simula a flexão com os apoios e a carga de uso. Compara o deslocamento da ponta e as tensões perto da fixação. | Localiza onde prolongar uma nervura para ganhar rigidez. |
| A base da caixa abaixa | Distribui pressão e peso próprio pela área. Verifica as reações nos apoios e a deformação do centro. | Permite comparar fundo plano, reforços e espessuras sob a mesma carga. |
| Um cabo torce ao girar | Aplica forças equivalentes ao torque e compara a rotação e as tensões na seção. | Ajuda a escolher entre seção aberta, fechada ou reforçada. |
| Uma união tende a deslizar ou rasgar | Calcula o cisalhamento na ligação e investiga a área que transfere a força. | Indica onde aumentar contato ou redirecionar o esforço. |
| A carga chega de repente | Simula um pulso de força ao longo do tempo, acompanhando picos e deslocamentos. | Mostra a resposta dinâmica à carga adotada. A energia de fratura em queda exige evidência própria. |
| O suporte fica perto de uma fonte de calor | Calcula a condução por camadas e compara a temperatura de uso com a ficha do material. | Ajuda a escolher espessura, isolamento ou outro material. Resistência térmica à passagem de calor e deformação sob calor são propriedades diferentes. |
| Duas peças de mesmo peso cedem de maneiras diferentes | Compara a área e a posição do material na seção, com referência à [biblioteca de 12 formas](.agents/skills/geometria-3d/references/formas.md). | Identifica onde redistribuir material para resistir à flexão. |
| Uma parede fina desaparece ou muda de espessura | Converte trajetórias depositadas em painéis para análise por elementos finitos e verifica direção, espessura e equilíbrio. | Confronta o desenho com o caminho previsto do bico antes de recomendar a geometria. |

[Como o laboratório representa estruturas impressas](.agents/skills/estruturas-fem/references/pecas-fdm.md) · [Propriedades do PLA](.agents/skills/materiais-fdm/references/pla-basic.md)

</details>

<details>
<summary><strong>A tampa prende, a impressão demora ou um vão parece difícil de fechar</strong></summary>

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| A tampa entra reta, mas trava ao abrir | Mede dimensões, folgas e sobreposição entre sólidos em diferentes posições da montagem. | Localiza o canto que pede ajuste e preserva o restante do encaixe. |
| Um arquivo parece certo na tela, mas falha ao fatiar | Verifica volume, fechamento da malha, furos, cortes e orientação. Gera vistas e uma prévia giratória. | Separa um defeito do arquivo de um problema de impressão. |
| Um relevo perde detalhes | Converte a imagem em alturas, verifica espessura e encaixe e compara a prévia com as camadas. | Ajusta o detalhe ao que o bico e a altura de camada conseguem representar. |
| O vão da alça fecha no ar | Projeta cada trecho de ponte sobre a camada inferior. Confere apoio nas duas pontas, distância vertical e maior vão livre. | Indica onde mudar o contorno, a orientação ou o apoio. A deposição física também depende do processo. |
| Um duto interno pode ficar bloqueado | Procura material intrusivo e mede a passagem reta livre ao longo do eixo. | Identifica estreitamentos e suportes internos que ficariam presos. |
| A peça demora ou desperdiça plástico | Fatia a mesma peça em perfis comparáveis. Separa extrusão, deslocamentos, arcos, retrações, limpeza, pontes e suporte. | Revela qual operação explica o tempo e quantos gramas a mudança poupa. |
| Um projeto colorido gasta muito nas trocas | Inspeciona cores, perfis, matriz de purga e comandos da troca em uma cópia do 3MF. | Distingue material da peça e das transições e preserva as configurações originais. |
| Um kit ocupa mesas demais | Confere quantidades, colisões, posições, perfis exportados e fatiamento do conjunto. | Mostra a disposição, o prazo e o consumo por lote completo. |

[Análise das trajetórias](.agents/skills/fatiamento-fdm/references/trajetorias.md) · [Montagens](.agents/skills/geometria-3d/references/montagens.md)

</details>

<details>
<summary><strong>O ar passa mal por um duto ou um planador perde estabilidade em certa velocidade</strong></summary>

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| O canal parece aberto, mas o fluxo é baixo | Confere a passagem após o fatiamento. Usa o OpenFOAM para avaliar velocidade, vazão, pressão e viscosidade com as mesmas condições de entrada e saída. | Separa um bloqueio de fabricação de uma perda de pressão causada pela forma. |
| A asa muda de comportamento com o ângulo | Compara o perfil por método de vórtices com uma análise viscosa na faixa de uso. | Identifica os ângulos que merecem investigação no conjunto completo. |
| O desenho parece mais aerodinâmico, mas o alcance diminui | Calcula forças e momentos na geometria 3D. Separa o arrasto por pressão e por atrito e verifica o regime do escoamento. | Mostra se vale mudar o contorno, o acabamento previsto ou outra região da peça. |
| Mudar o preenchimento do nariz muda o voo | Calcula massa, centro de gravidade e inércia a partir do material depositado, descontando auxiliares. | Isola o efeito da distribuição de massa antes de alterar a asa. |
| O planador oscila ou só ganha em uma velocidade | Usa coeficientes por velocidade e ângulo na simulação longitudinal. Compara equilíbrio, reação a pequenas perturbações, alcance e tempo de voo nas mesmas condições iniciais. | Mostra quem ganha em cada lançamento e por quanto. O objetivo do usuário determina a escolha. |
| Dois cálculos dão respostas diferentes | Refina a malha, compara esquemas, domínio e passo de tempo. Confere resíduos, forças e evolução temporal. | Localiza se a mudança vem da resolução numérica ou de uma alteração física. |

[Critérios para malha e convergência](.agents/skills/fluidos-cfd/references/malha-e-convergencia.md) · [Análise de voo](.agents/skills/fluidos-cfd/references/voo.md)

</details>

<details>
<summary><strong>O custo subiu, a melhora depende do cenário ou o trabalho foi interrompido</strong></summary>

| Sinal ou situação | Método escolhido pelo assistente | Como o resultado orienta a melhoria |
|---|---|---|
| Uma peça mais leve ficou mais cara | Combina gramas, tempo, energia, custo da máquina e quantidade da mesma revisão. | Mostra se o tempo extra anulou a economia de material. |
| O preço parece bom, mas sobra pouco | Calcula equilíbrio e margem por canal, com energia, frete e comissões aplicáveis. Quando há extrato, compara a previsão com o repasse. | Localiza a parcela que reduziu a margem e calcula o preço para o lucro desejado. |
| A forma e o perfil mudaram juntos | Compara a referência, cada alteração isolada e a combinação nas mesmas condições. | Distingue ganho de geometria, ganho de fabricação e interação entre os dois. |
| A peça funciona até certo ponto | Procura a transição entre os valores testados e refina o intervalo perto do critério de uso. | Informa a faixa verificada e qual mudança aumenta a margem. |
| A alternativa vencedora muda conforme o uso | Preserva resultados, falhas e empates por cenário. Calcula as diferenças nas condições comparáveis. | Explica quando escolher cada opção e investiga a inversão de desempenho. |
| O computador parou no meio de uma série | Confere a trava do processo, versões, entradas e integridade dos resultados salvos. | Recupera os casos válidos e reprocessa os pendentes ou alterados. |

[Como as comparações são conduzidas](.agents/skills/planejar-ensaios/references/investigacao.md) · [Campanhas recuperáveis](.agents/skills/planejar-ensaios/references/campanhas.md)

</details>

## Como saber de onde veio a conclusão

O assistente identifica no próprio resultado o que o fatiador **estima**, o que um modelo físico **simula** e o que foi **medido** em uma peça. Por exemplo, o fatiamento mostra onde o fio começa e termina sobre uma abertura. A flecha real do fio durante a impressão depende também de temperatura, velocidade e resfriamento. Essa distinção orienta qual variável investigar em seguida.

<details>
<summary><strong>Como o laboratório confere as próprias ferramentas</strong></summary>

A instalação executa controles automáticos com casos de resultado conhecido. Cada linha leva ao conjunto de testes correspondente. Os exemplos usam dados de controle e ficam separados dos projetos pessoais.

| Conjunto | Exemplo e método de verificação | Vantagem |
|---|---|---|
| [Instalação](tests/test_instalacao.py) | Simula um Mac sem Docker, o aplicativo fechado e um serviço parado no Ubuntu. Abre uma pasta de teste com espaços por uma CLI substituta. | Detecta downloads repetidos, falhas de inicialização e abertura do projeto errado. |
| [Ambiente científico](tests/test_ambiente.py) | Confere isolamento do Python, Tcl, integração de uma equação, gráfico, volume e dimensões de um sólido. No OpenFOAM cria uma cavidade com parede móvel, verifica a malha e lê 144 vetores de velocidade. | Detecta um motor instalado que falha durante o cálculo. |
| [Motores de desenho e mecânica](tests/test_motores.py) | Subtrai um furo de um bloco, confere a imagem renderizada e compara reação e alongamento de uma barra de PLA de 100 mm sob 10 N com a solução analítica nas direções XY e Z. | Revela erros de unidades, propriedades, geometria ou imagem vazia. |
| [Fabricação e física](tests/test_engenharia.py) | Usa trajetórias conhecidas para conferir massa, inércia, apoios de pontes, altura entre camadas e passagem nos três eixos. Testa refinamento, flexão, interferência, momento de pressão, trajetória balística e retomada após modificar uma saída. | Mostra se a integração preserva os valores esperados e detecta resultados desatualizados. |
| [Função da peça](tests/test_funcao.py) | Confere peso, pressão, torque, tensão, cisalhamento, pulso e condução. Verifica 12 formas, distribuição da seção, limites, efeitos combinados e decomposição do arrasto. Usa coeficientes de controle para testar a grade de voo e a retomada. | Distingue falhas do cálculo, da leitura dos resultados e da comparação entre opções. |
| [Integração](tests/test_integracao.py) | Verifica empates, restrições e reuso. Compara peças montadas, cascas em orientação alterada e sustentação de uma seção com referências conhecidas. Simula a renovação do acesso a vendas e uma diferença de repasse. | Descobre perdas de informação entre ferramentas e erros na seleção da alternativa. |
| [Projeto e fatiamento](tests/test_projeto.py) | Separa duas peças, confere skills, referências, Projects, consulta à biblioteca e leitura de PDF. Testa CAD, relevo, imagens, 3MF, purga e preservação de macros. Fatia peças e kits com perfis distintos, mede movimentos e confere o custo calculado a partir da opção escolhida. | Garante rastreabilidade entre modelo, perfil, trajetória e orçamento nos casos exercitados. |
| [Produção](tests/test_producao.py) | Usa respostas de controle para energia, frete e tarifas. Inspeciona cores sem dispositivo e confere dois kits com três peças cada, inclusive o risco de duplicação. | Permite conferir o cálculo sem acessar contas ou iniciar uma impressão. |
| [Codex e plugin](tests/test_codex.py) | Repete o preparo, preserva personalizações, instala o plugin em perfil temporário, confere as skills, o hook e o servidor MCP e reproduz encerramento, interrupção e tentativas de leitura fora do projeto. | Confere se o assistente encontra as ferramentas e acessa os resultados da peça certa. |
| [Primeira experiência](tests/test_exemplo.py) | Verifica o primeiro acesso, os links do guia e a conversão de estimativas em minutos, gramas, imagens e preços legíveis. | Ajuda a detectar uma demonstração que calcula corretamente, mas entrega um resultado difícil de usar. |

[Como o assistente encontrou uma colisão durante a abertura da porta e conferiu outras montagens](docs/atendimento.md#autonomia-em-montagens) · [Resultados de sessões independentes com o assistente](docs/atendimento.md) · [Cobertura dos fluxos de trabalho](docs/cobertura.md)

</details>

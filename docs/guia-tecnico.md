# Guia técnico do Laboratório 3D

[Voltar ao início](../README.md) · [Verificação do atendimento a iniciantes](atendimento.md)

## Instalação

O instalador usa Bash e internet para obter dependências ausentes. Você pode começar pelo ZIP ou pelo clone com Git. Use o terminal da sua conta de usuário.

| Plataforma | O que preparar |
|---|---|
| macOS 15 ou superior, Apple Silicon | O setup verifica as ferramentas da Apple e instala o [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/) a partir da imagem oficial para Apple Silicon quando necessário. |
| Ubuntu 24.04, x86-64 | Tenha acesso ao APT e ao `sudo` se faltarem pacotes. O setup inicia o serviço local e verifica a permissão. A inclusão no [grupo docker](https://docs.docker.com/engine/install/linux-postinstall/) exige autorização explícita e concede privilégios equivalentes a root. |

A instalação completa desta versão foi testada em macOS com Apple Silicon. A [verificação da instalação em Ubuntu](https://github.com/JimSP/Laboratorio3D/actions/runs/51828790080) cobriu a instalação e repetição da base. As verificações adicionais de engenharia e atendimento desta revisão foram feitas no Mac. Windows nativo e Macs Intel ficam fora das plataformas previstas.

```bash
git clone https://github.com/JimSP/Laboratorio3D.git
cd Laboratorio3D
./setup.sh --plugin meu-projeto
```

Troque `meu-projeto` por um nome com letras minúsculas, números e hífens entre palavras. O [instalador](../setup.sh) prepara o ambiente, executa os testes e imprime o caminho do projeto quando conclui. Na primeira execução, o sistema pode solicitar permissões ou a aceitação dos termos do Docker Desktop.

**Abra `projetos/meu-projeto` como pasta de trabalho no Codex.** Se a CLI do Codex foi baixada pelo instalador, o executável fica em `.cache/bin/codex` na raiz do clone. A autenticação é individual. O comando `./codex-lab meu-projeto` localiza a CLI. Para ativar o acompanhamento automático, revise a definição em `/hooks`. Consulte [a integração com o Codex](codex.md).

## Acompanhamento das entregas

Se você acompanha entregas no GitHub, use o [GitHub Projects](https://cli.github.com/manual/gh_project) vinculado ao seu repositório. Abra a aba Projects para ver o andamento. O acesso ao quadro é individual. Para organizar trabalho próprio em um fork, use o quadro da sua conta. O instalador reutiliza a CLI gh ou a disponibiliza em `.cache/bin/gh`. A instalação e os testes locais dispensam login no GitHub.

O Codex recebe a rotina de retomada pelo [AGENTS.md](../AGENTS.md) e pelo [modelo de projeto](../ferramentas/projeto.md). Cada cartão registra o estado observado, a próxima ação, o critério de conclusão e os links de evidência. Os cartões são atualizados durante o trabalho. Não há sincronização em segundo plano. O gerador preserva instruções locais já existentes.

## Skills e referências

O Codex encontra as [skills locais](../.agents/skills/) na pasta do projeto. Você pode descrever a tarefa em linguagem natural ou mencionar uma skill pelo nome.

| Skill | Quando usar | Referência local |
|---|---|---|
| [`$gerir-projetos`](../.agents/skills/gerir-projetos/SKILL.md) | Acompanhar etapas, evidências e pendências localmente ou no GitHub Projects | [Versões por projeto](../.agents/skills/gerir-projetos/references/versoes.md) |
| [`$planejar-ensaios`](../.agents/skills/planejar-ensaios/SKILL.md) | Definir variantes e cenários, retomar comparações e identificar casos ausentes | [Campanhas](../.agents/skills/planejar-ensaios/references/campanhas.md) |
| [`$geometria-3d`](../.agents/skills/geometria-3d/SKILL.md) | Modelar sólidos, inspecionar STL e 3MF ou preparar vistas | [Montagem e encaixes](../.agents/skills/geometria-3d/references/montagens.md) |
| [`$renderizacao-3d`](../.agents/skills/renderizacao-3d/SKILL.md) | Gerar vistas PNG e HTML interativo de STLs e montagens 3MF. | [Vistas](../.agents/skills/renderizacao-3d/SKILL.md) |
| [`$precificacao-3d`](../.agents/skills/precificacao-3d/SKILL.md) | Orçar kits, calcular o equilíbrio por canal e conferir o lucro. | [Método](../.agents/skills/precificacao-3d/SKILL.md) |
| [`$materiais-fdm`](../.agents/skills/materiais-fdm/SKILL.md) | Selecionar propriedades segundo a orientação de impressão e as condições do ensaio | [PLA Basic](../.agents/skills/materiais-fdm/references/pla-basic.md) |
| [`$projetos-3mf`](../.agents/skills/projetos-3mf/SKILL.md) | Conferir filamentos, AMS e purga ou ajustar uma cópia de um projeto compatível | [Matriz e troca de cores](../.agents/skills/projetos-3mf/references/purga.md) |
| [`$fatiamento-fdm`](../.agents/skills/fatiamento-fdm/SKILL.md) | Fatiar uma peça ou um conjunto de STLs e investigar o consumo | [Trajetórias e pontes](../.agents/skills/fatiamento-fdm/references/trajetorias.md) |
| [`$estruturas-fem`](../.agents/skills/estruturas-fem/SKILL.md) | Analisar cargas, deslocamentos e reações com OpenSees | [Estruturas impressas](../.agents/skills/estruturas-fem/references/pecas-fdm.md) |
| [`$fluidos-cfd`](../.agents/skills/fluidos-cfd/SKILL.md) | Estudar escoamento interno ou externo no OpenFOAM | [Convergência](../.agents/skills/fluidos-cfd/references/malha-e-convergencia.md) e [voo](../.agents/skills/fluidos-cfd/references/voo.md) |
| [`$validar-engenharia`](../.agents/skills/validar-engenharia/SKILL.md) | Avaliar divergências entre métodos, publicações e medições | [Evidência e incerteza](../.agents/skills/validar-engenharia/references/evidencia.md) |

## Como organizar o trabalho

Cada projeto recebe [instruções próprias](../ferramentas/projeto.md) e vínculos relativos para as ferramentas comuns. Mantenha o projeto dentro do clone.

```text
projetos/meu-projeto/
├── dados/brutos/     Arquivos de entrada e medições originais
├── modelos/          Desenhos, STLs e montagens
├── ensaios/          Scripts e condições de cada caso
├── resultados/       Saídas separadas por execução
├── materiais/        Vínculo com o catálogo compartilhado
├── .agents/skills/   Skills comuns e especializações locais
└── python-lab        Python do laboratório
```

Para criar uma skill específica, adicione uma pasta com nome exclusivo em `.agents/skills/` **do projeto**. Editar o destino de um vínculo compartilhado afeta os outros projetos. Essa organização separa o contexto de trabalho e não restringe permissões do sistema operacional.

### Comandos úteis

Execute na raiz do repositório.

| Objetivo | Comando |
|---|---|
| Preparar somente a infraestrutura | `./setup.sh` |
| Criar outro projeto ou vincular novas skills sem repetir o setup | `.venv/bin/python -I ferramentas/projeto.py outro-projeto` |
| Verificar a instalação sem instalar pacotes | `./verificar.command` |
| Gerar um pacote da infraestrutura em `dist/` | `.venv/bin/python -I ferramentas/empacotar.py` |

## O que o instalador prepara

- **Integração.** Com a opção `--plugin`, o preparo registra o catálogo local e instala o plugin. O instalador procura Git, GitHub CLI e Codex CLI. A autenticação com cada serviço fica a cargo da pessoa. O projeto novo tem seu próprio repositório Git local. Consulte [contexto e busca de APIs](codex.md#busca-de-código-e-apis).
- **Cenas editáveis.** O laboratório aproveita o Blender compatível ou instala o motor Python isolado quando necessário. A interface de desktop é opcional. Veja o [fluxo de renderização](../.agents/skills/renderizacao-3d/SKILL.md).

- **Python e bibliotecas.** O uv mantém as dependências de [uv.lock](../uv.lock) em `.venv`. O OpenSees requer CPython 3.13 com Tcl 8. Se faltar um interpretador compatível, o setup procura a distribuição 3.13.4 do uv. NumPy e SciPy fazem os cálculos no computador. Manifold3D, trimesh, meshio e Mitsuba atendem à geometria e à renderização. Pillow e PyMuPDF permitem analisar imagens e documentos técnicos.
- **OpenSCAD e BOSL2.** O instalador procura o executável nativo e bibliotecas existentes. Na ausência do executável, usa openscad-wasm 0.0.4 com Node 18 ou superior. Se faltar Node, o instalador baixa a versão 22.22.0 no cache local. Para instalações personalizadas, indique caminhos absolutos em OPENSCAD_BIN, OPENSCAD_WASM e BOSL2_DIR conforme o caso. Mantenha as variáveis também ao trabalhar no projeto.
- **Bambu Studio.** O fatiador aceita perfis de fábrica BBL e perfis JSON exportados para `dados/`. Para preservar modificadores e configurações complexas de um 3MF editável, faça o fatiamento no próprio Studio. O instalador não cadastra impressoras, altera associações do MakerWorld ou importa calibrações pessoais.
- **OpenFOAM.** O setup reutiliza a imagem `laboratorio3d-openfoam:bookworm` e só a constrói se estiver ausente. O [Dockerfile](../ferramentas/Dockerfile) fixa a imagem base e a versão do pacote. O teste de CFD executa em um contêiner sem rede.
- **Verificação.** Os downloads diretos de Docker Desktop, uv, Codex, gh, Bambu Studio, Node, OpenSCAD WASM e BOSL2 têm verificação SHA-256. Os [testes](../tests/) cobrem a descoberta das skills, a separação de projetos, a geometria, o fatiamento, a tração elástica e um caso de escoamento. Uma peça nova ainda exige condições de contorno, propriedades e critérios de validação adequados à aplicação.

## Solução de problemas

| Sintoma | Como resolver |
|---|---|
| Docker indisponível | Inicie o serviço e confirme que `docker info` funciona com seu usuário. Depois repita o comando de instalação. |
| Bambu Studio instalado em outro local | Defina `BAMBU_ROOT` com o caminho absoluto de `Contents` no macOS ou da raiz extraída no Linux. Para usar um AppImage existente, defina `BAMBU_APPIMAGE` antes do setup. |
| Python incompatível ou conflito de pacotes | O setup preserva o ambiente existente. Confira a versão do Python, o Tcl e os pacotes indicados na mensagem. Se a pasta pertencer a outro trabalho, use um clone separado. |
| Uma skill nova não aparece | Execute o gerador de projeto novamente para o mesmo nome e confira os vínculos em `projetos/meu-projeto/.agents/skills/`. |

O [arquivo de exclusões do Git](../.gitignore) mantém os projetos locais fora do versionamento da infraestrutura. Guarde cópias de segurança dos seus modelos e ensaios separadamente.

## Investigação orientada pelo problema

O [mapa de recursos](../.agents/skills/planejar-ensaios/references/recursos.md) conecta a necessidade, as ferramentas e os limites de cada método. A [biblioteca local](../.agents/skills/validar-engenharia/references/artigos.md) traz textos científicos de acesso aberto, [fichas de engenharia](../.agents/skills/validar-engenharia/references/biblioteca.md) e um [índice de fontes complementares](../.agents/skills/validar-engenharia/references/indice.md). O assistente consulta apenas as seções pertinentes, confere a aplicabilidade e investiga lacunas em fontes originais. Confira os [controles numéricos](../.agents/skills/validar-engenharia/references/controles.md) e os [exemplos de atendimento](atendimento.md).

A preparação de um projeto existente preserva instruções personalizadas. As skills vinculadas recebem as mudanças do laboratório. Ao atualizar uma instalação, compare as instruções locais com o [modelo atual](../ferramentas/projeto.md) e incorpore as orientações ausentes sem substituir regras do projeto.

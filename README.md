# Laboratório 3D

**Projete peças para impressão FDM, estime tempo e consumo no Bambu Studio e teste hipóteses de engenharia antes de fabricar.** O Laboratório 3D reúne ferramentas de geometria, simulação estrutural e dinâmica dos fluidos em um ambiente local com oito skills para o Codex.

Imagine que você precisa reduzir o peso de um suporte sem aumentar demais a deformação. Você pode comparar duas geometrias, fatiar as duas com o mesmo perfil, estimar a flecha sob a mesma carga e registrar quais hipóteses ainda precisam de verificação física. O laboratório mantém os arquivos dessa comparação separados dos seus outros projetos.

[Instalação](#instalação) · [Primeiro exemplo](#primeiro-exemplo) · [Skills e referências](#skills-e-referências) · [Solução de problemas](#solução-de-problemas)

## Por que usar

- **Reaproveite a instalação.** Cada projeto usa o mesmo Python, as mesmas ferramentas e o mesmo catálogo de materiais. O instalador detecta componentes compatíveis e baixa o que falta.
- **Compare alternativas com critérios explícitos.** Guarde a geometria, o perfil de impressão, as unidades, as cargas e os resultados de cada ensaio. Assim você consegue identificar o que mudou entre dois desenhos.
- **Comece sem depender de conversas anteriores.** A [biblioteca científica](.agents/skills/validar-engenharia/references/biblioteca.md) inclui 17 fichas temáticas com fontes, aplicações e limites. As sínteses ficam disponíveis offline. Os textos integrais estão nas publicações indicadas.
- **Mantenha o trabalho local.** O Git ignora a pasta de projetos, os resultados, os caches e o ambiente Python. Os testes de instalação não enviam arquivos à impressora.

## Instalação

Você precisa de Git, Bash e acesso à internet para baixar as dependências ausentes. Use o terminal da sua conta de usuário.

| Plataforma | O que preparar |
|---|---|
| macOS 15 ou superior, Apple Silicon | Tenha o Docker funcionando ou o Homebrew disponível para instalar o Docker Desktop. |
| Ubuntu 24.04, x86-64 | Tenha acesso ao APT e ao `sudo` se faltarem pacotes. O usuário precisa ter permissão para executar o Docker. |

A instalação completa desta versão foi testada em macOS com Apple Silicon. O instalador também contempla o Ubuntu indicado. Windows nativo e Macs Intel ficam fora das plataformas previstas.

```bash
git clone https://github.com/JimSP/Laboratorio3D.git
cd Laboratorio3D
./setup.sh meu-projeto
```

Troque `meu-projeto` por um nome com letras minúsculas, números e hífens entre palavras. O [instalador](setup.sh) prepara o ambiente, executa os testes e imprime o caminho do projeto quando conclui. Na primeira execução, o sistema pode solicitar permissões ou a aceitação dos termos do Docker Desktop.

**Abra `projetos/meu-projeto` como pasta de trabalho no Codex.** Se a CLI do Codex foi baixada pelo instalador, o executável fica em `.cache/bin/codex` na raiz do clone. A autenticação é individual.

## Primeiro exemplo

Para confirmar que a geometria funciona sem precisar de um arquivo externo, execute os comandos a seguir na raiz do clone.

```bash
cd projetos/meu-projeto
./python-lab -c 'import trimesh; trimesh.creation.box(extents=(20, 10, 5)).export("modelos/bloco.stl")'
./python-lab .agents/skills/geometria-3d/scripts/inspecionar.py modelos/bloco.stl
```

O resultado esperado é uma malha fechada, com um componente, dimensões de **20 × 10 × 5 mm** e volume de **1.000 mm³**. Esse é o volume geométrico do sólido. O consumo de filamento depende das paredes, do preenchimento e das trajetórias produzidas pelo fatiador.

Com o projeto aberto, experimente este pedido no Codex.

> Use `$fatiamento-fdm` para fatiar modelos/bloco.stl no Bambu Studio com a A2L, bico de 0,4 mm, processo Standard de 0,20 mm, Bambu PLA Basic e placa PEI texturizada. Mostre o tempo e o consumo estimados. Salve o resultado localmente.

O perfil acima serve para o exemplo. Para o seu trabalho, escolha a máquina, o bico, o material e a placa que pretende usar.

## Skills e referências

O Codex encontra as [skills locais](.agents/skills/) na pasta do projeto. Você pode descrever a tarefa em linguagem natural ou mencionar uma skill pelo nome.

| Skill | Quando usar | Referência local |
|---|---|---|
| [`$planejar-ensaios`](.agents/skills/planejar-ensaios/SKILL.md) | Definir variantes e cenários, retomar comparações e identificar casos ausentes | [Campanhas](.agents/skills/planejar-ensaios/references/campanhas.md) |
| [`$geometria-3d`](.agents/skills/geometria-3d/SKILL.md) | Modelar sólidos, inspecionar STL e 3MF ou preparar vistas | [Montagem e encaixes](.agents/skills/geometria-3d/references/montagens.md) |
| [`$materiais-fdm`](.agents/skills/materiais-fdm/SKILL.md) | Selecionar propriedades segundo a orientação de impressão e as condições do ensaio | [PLA Basic](.agents/skills/materiais-fdm/references/pla-basic.md) |
| [`$projetos-3mf`](.agents/skills/projetos-3mf/SKILL.md) | Conferir filamentos, AMS e purga ou ajustar uma cópia de um projeto compatível | [Matriz e troca de cores](.agents/skills/projetos-3mf/references/purga.md) |
| [`$fatiamento-fdm`](.agents/skills/fatiamento-fdm/SKILL.md) | Fatiar uma peça ou um conjunto de STLs e investigar o consumo | [Trajetórias e pontes](.agents/skills/fatiamento-fdm/references/trajetorias.md) |
| [`$estruturas-fem`](.agents/skills/estruturas-fem/SKILL.md) | Analisar cargas, deslocamentos e reações com OpenSees | [Estruturas impressas](.agents/skills/estruturas-fem/references/pecas-fdm.md) |
| [`$fluidos-cfd`](.agents/skills/fluidos-cfd/SKILL.md) | Estudar escoamento interno ou externo no OpenFOAM | [Convergência](.agents/skills/fluidos-cfd/references/malha-e-convergencia.md) e [voo](.agents/skills/fluidos-cfd/references/voo.md) |
| [`$validar-engenharia`](.agents/skills/validar-engenharia/SKILL.md) | Avaliar divergências entre métodos, publicações e medições | [Evidência e incerteza](.agents/skills/validar-engenharia/references/evidencia.md) |

## Como organizar o trabalho

Cada projeto recebe [instruções próprias](ferramentas/projeto.md) e vínculos relativos para as ferramentas comuns. Mantenha o projeto dentro do clone.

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

- **Python e bibliotecas.** O uv mantém as dependências de [uv.lock](uv.lock) em `.venv`. O OpenSees requer CPython 3.13 com Tcl 8. Se faltar um interpretador compatível, o setup procura a distribuição 3.13.4 do uv. NumPy e SciPy fazem os cálculos no computador. Manifold3D, trimesh, meshio e Mitsuba atendem à geometria e à renderização. Pillow e PyMuPDF permitem analisar imagens e documentos técnicos.
- **Bambu Studio.** O fatiador aceita perfis de fábrica BBL e perfis JSON exportados para `dados/`. Para preservar modificadores e configurações complexas de um 3MF editável, faça o fatiamento no próprio Studio. O instalador não cadastra impressoras, altera associações do MakerWorld ou importa calibrações pessoais.
- **OpenFOAM.** O setup reutiliza a imagem `laboratorio3d-openfoam:bookworm` e só a constrói se estiver ausente. O [Dockerfile](ferramentas/Dockerfile) fixa a imagem base e a versão do pacote. O teste de CFD executa em um contêiner sem rede.
- **Verificação.** Os downloads diretos de uv, Codex e Bambu Studio têm verificação SHA-256. Os [testes](tests/) cobrem a descoberta das skills, a separação de projetos, a geometria, o fatiamento, a tração elástica e um caso de escoamento. Uma peça nova ainda exige condições de contorno, propriedades e critérios de validação adequados à aplicação.

## Solução de problemas

| Sintoma | Como resolver |
|---|---|
| Docker indisponível | Inicie o serviço e confirme que `docker info` funciona com seu usuário. Depois repita o comando de instalação. |
| Bambu Studio instalado em outro local | Defina `BAMBU_ROOT` com o caminho absoluto de `Contents` no macOS ou da raiz extraída no Linux. Para usar um AppImage existente, defina `BAMBU_APPIMAGE` antes do setup. |
| Python incompatível ou conflito de pacotes | O setup preserva o ambiente existente. Confira a versão do Python, o Tcl e os pacotes indicados na mensagem. Se a pasta pertencer a outro trabalho, use um clone separado. |
| Uma skill nova não aparece | Execute o gerador de projeto novamente para o mesmo nome e confira os vínculos em `projetos/meu-projeto/.agents/skills/`. |

O [arquivo de exclusões do Git](.gitignore) mantém os projetos locais fora do versionamento da infraestrutura. Guarde cópias de segurança dos seus modelos e ensaios separadamente.

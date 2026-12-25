# Laboratório 3D para Codex

**Da ideia à impressão 3D.** Descreva a peça. O Codex cria o modelo, simula o uso e compara tempo, filamento e preço antes de imprimir.

**[Baixar o ZIP](https://github.com/JimSP/Laboratorio3D/archive/refs/heads/main.zip)** · [Ver em 3D](docs/suporte-96.stl) · [Índice](#índice) · [Ajuda](docs/guia-tecnico.md#solução-de-problemas)

## Instalar o plugin no Codex

**Mac com chip Apple e macOS 15+** ou **Ubuntu 24.04 x86-64**. Extraia o ZIP em uma pasta permanente. Escolha uma das opções.

**No Codex**, abra a pasta que contém `setup.sh` e cole esta mensagem.

> Instale o Laboratório 3D com o plugin e crie meu-projeto.

**Pelo terminal**, use este comando na pasta extraída.

```bash
bash setup.sh --plugin meu-projeto
```

O instalador também prepara o Codex de terminal se necessário. Use internet, acompanhe as permissões e aguarde **Projeto pronto**. Você pode começar sem Git e sem impressora.

**Abra `projetos/meu-projeto`** em uma nova sessão do Codex ou execute `bash codex-lab meu-projeto` na pasta principal. Entre na sua conta e confira **Laboratório 3D** em Plugins. Para ativar a retomada automática, revise as ações do Laboratório em `/hooks`.

[Começar minha primeira peça](#primeira-peça) · [Guia do plugin](docs/codex.md#instalação-e-atualização) · [Instalar com Git](docs/guia-tecnico.md#instalação)

<details>
<summary><strong>O que muda no computador? E se a instalação parar?</strong></summary>

O instalador reaproveita versões compatíveis, prepara os aplicativos que faltam e executa testes locais. Isso inclui ferramentas de desenho, renderização, Bambu Studio, Docker e simuladores. Mantenha a pasta no lugar para preservar o vínculo com o plugin.

O computador pode pedir senha de administrador ou aceite de termos. No Ubuntu, o grupo Docker concede privilégios equivalentes aos de administrador. Em caso de interrupção, resolva a etapa indicada e repita a instalação na mesma pasta.

[Aplicativos e permissões](docs/guia-tecnico.md#o-que-o-instalador-prepara) · [Resolver problemas de instalação](docs/guia-tecnico.md#solução-de-problemas)

</details>

## Índice

[Instalar](#instalar-o-plugin-no-codex) · [Primeira peça](#primeira-peça) · [Modelagem e encaixe](#modelagem-e-encaixe) · [Resistência e economia](#quanto-plástico-dá-para-tirar) · [Tempo de impressão](#tempo-de-impressão-e-consumo) · [Preço de venda](#quanto-cobrar-pela-impressão-3d) · [Todos os recursos](#recursos-do-laboratório) · [Retomar um projeto](#como-retomar-um-projeto)

## Primeira peça

> Tenho uma gaveta baixa e quero organizar as ferramentas. A divisória que já tenho precisa continuar cabendo.

Pode começar assim. Anexe uma foto, um desenho ou um arquivo STL ou 3MF se tiver. O Codex procura as medidas, identifica o que precisa encaixar e indica onde medir com uma régua quando necessário.

**Você recebe um modelo para girar e um relatório visual.** Para cada modelo, o ambiente [simula esforços com seis posições de apoio](docs/ensaios.md#resistencia) e compara duas malhas para conferir o cálculo. O assistente investiga o uso e compara as correções. As imagens mostram onde a peça encosta, as curvas mostram quanto ela cede e o orçamento mostra quanto custa cada escolha.

**Quer experimentar sem impressora?** Peça a demonstração do suporte no Codex, com a pasta principal aberta. O Laboratório cria a peça, compara três configurações no Bambu Studio e calcula um orçamento fictício. [Ver a demonstração](docs/ensaios.md#o-suporte-que-pode-ficar-pronto-17-minutos-antes)

## Modelagem e encaixe

**Uma base menor ainda serve nos parafusos antigos?** Ao encurtar um suporte de 100 para 90 mm, o primeiro desenho deslocou cada furo 5 mm para dentro. O modelo era sólido e imprimível. A montagem falharia.

[![Suporte com quatro parafusos e vista da base corrigida. A largura caiu de 100 para 96 mm e os centros dos furos continuam separados por 78 mm.](docs/suporte-medidas.jpg)](docs/suporte-96.stl)

A correção preservou os **78 mm entre os centros dos furos** e reduziu a base para **96 mm**. O Laboratório conferiu também as 40 camadas da base para verificar se o caminho dos parafusos permanecia aberto depois do fatiamento.

**[Girar o suporte corrigido no GitHub](docs/suporte-96.stl)** · [Conferir as medidas e o método](docs/cobertura.md#revisão-do-ambiente-por-função)

## Quanto plástico dá para tirar?

Uma caixa pode caber na gaveta fechada e ainda assim travar ao abrir. No primeiro desenho, a parede tinha 36 mm de altura e a travessa deixava passar apenas 32 mm. A colisão apareceu **depois de 5 mm de movimento**. Com a parede de 30 mm, a gaveta completou o percurso de 115 mm.

![Corte do móvel no Blender. À esquerda a caixa alta bate na travessa. À direita a caixa mais baixa passa com 2 mm de folga.](docs/gaveta.jpg)

Faltava acomodar a divisória de mola. Ela empurra as laterais para fora. **Afinar todas as paredes ou só o fundo?** O Laboratório cruzou quatro desenhos, sete forças laterais, duas cargas na frente e duas larguras de contato. O gráfico mostra uma dessas condições.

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

## Tempo de impressão e consumo

No fatiamento, o Bambu Studio divide o modelo em camadas e calcula o caminho do bico. O Laboratório examina essas linhas para descobrir se um vão tem apoio, se um canal continua aberto e onde a máquina gasta tempo.

**A opção mais rápida também usa menos plástico?** Veja as estimativas para o suporte de 100 mm da demonstração, na mesma Bambu Lab A2L com PLA Basic.

| Camada | Tempo estimado | Filamento |
|---|---:|---:|
| 0,16 mm | 1 h 20 min | 28,55 g |
| 0,20 mm | 1 h 06 min | **27,19 g** |
| 0,24 mm | **1 h 03 min** | 28,69 g |

A camada de 0,24 mm poupa 17 minutos frente à de 0,16 mm. Se puder esperar mais três minutos, a de 0,20 mm economiza 1,50 g em relação à mais rápida. [Inspecionar camadas, cores e lotes](docs/ensaios.md#fabricacao)

## Quanto cobrar pela impressão 3D?

O organizador D usa **R$ 4,95 de filamento** com o rolo a R$ 120 por quilo. A impressão chega a **R$ 9,32** ao incluir máquina, energia, manutenção e reserva para reimpressão. Com trabalho e insumos, produzir uma unidade custa **R$ 30,32**.

![Preço fictício de R$ 143,79. Produção de R$ 30,32, pedido e custos fixos de R$ 52,84, canal e tributos de R$ 40,63 e lucro de R$ 20.](docs/preco-organizador.png)

Com os custos e taxas fictícios desse pedido, a venda cobre as despesas a **R$ 118,15**. Para sobrar R$ 20, o preço chega a **R$ 143,79**. O Laboratório recalcula com seus valores, tamanho do lote, frete e canal de venda.

[Abrir a conta do organizador](docs/organizador.md#orcamento) · [Comparar venda direta e marketplace](docs/cobertura.md#c6)

## Recursos do Laboratório

### Da ideia ao desenho

- **Criar ou adaptar.** [Modelagem paramétrica](.agents/skills/geometria-3d/SKILL.md) permite trocar medidas sem redesenhar tudo. Adapte arquivos STL e 3MF, acrescente encaixes, nervuras e dutos ou transforme uma imagem em relevo.
- **Apresentar a peça.** Use [vistas, cortes, modelo giratório e cenas editáveis no Blender](.agents/skills/renderizacao-3d/SKILL.md) para enxergar detalhes internos e mostrar a proposta a um cliente.
- **Conferir a montagem.** O [teste de movimento](docs/atendimento.md#autonomia-em-montagens) revelou um porta-chaves que cabia com a porta aberta e fechada, mas batia na prateleira a 39,4°.

### Do desenho aos testes

- **Material e forma.** Compare [12 formas de seção](.agents/skills/geometria-3d/references/formas.md), direção das camadas e [propriedades do PLA](.agents/skills/materiais-fdm/references/pla-basic.md) para localizar onde vale reforçar.
- **Resistência e calor.** Os [ensaios de engenharia](docs/ensaios.md#resistencia) investigam tração, flexão, torção, pressão, cisalhamento, cargas repentinas e condução de calor. As curvas indicam quando a deformação compromete o uso.
- **Ar e voo.** [Simulações com OpenFOAM e estudos de trajetória](docs/ensaios.md#fluidos) ajudam a comparar a vazão de dutos ou o arrasto, equilíbrio, estabilidade e alcance de um planador.
- **Escolha entre alternativas.** As [campanhas](docs/cobertura.md#c3) cruzam medidas, cargas e condições de uso. A [biblioteca técnica](.agents/skills/validar-engenharia/references/biblioteca.md) reúne artigos, estudos e fichas para investigar as causas das diferenças.

### Da impressora à venda

- **Cores.** Examine [projetos 3MF e trocas de filamento](docs/cobertura.md#c5), inclusive de modelos do MakerWorld. Compare desperdício e confira os carretéis disponíveis com acesso autorizado.
- **Kits e lotes.** O [editor de kits](docs/cobertura.md#c4) ajuda a organizar peças, detectar colisões na mesa e comparar custo por unidade. Enviar o arquivo e iniciar a impressão exigem autorizações separadas.
- **Encomendas.** A [precificação](.agents/skills/precificacao-3d/SKILL.md) inclui embalagem, devoluções, impostos e comissões. Com a cotação e o extrato da mesma venda, é possível investigar diferenças de repasse.

## Como retomar um projeto

Cada peça tem sua própria pasta, histórico e resultados. Ao voltar, o assistente recupera as tarefas e confere o que mudou. O ambiente verifica os arquivos ligados ao relatório e sinaliza quando uma revisão precisa de novo cálculo. O acompanhamento funciona localmente, com opção de [GitHub Projects](docs/codex.md#gestao) privado.

<details>
<summary>Ferramentas para quem quer estudar, reproduzir ou ampliar o ambiente</summary>

- [Guia técnico e especialidades do Codex](docs/guia-tecnico.md#skills-e-referências) · OpenSCAD, BOSL2, Manifold3D, Trimesh, Mitsuba, Blender, OpenSees, OpenFOAM e Bambu Studio.
- [Organização e versões](.agents/skills/gerir-projetos/references/versoes.md) · Git por projeto e Jujutsu opcional. [Plugin, MCP e pesquisa de código e APIs](docs/codex.md) · Integração com as ferramentas do Codex.
- [O que foi verificado](docs/cobertura.md) · [Testes do assistente](docs/atendimento.md) · [Controles dos simuladores](docs/ensaios.md#controles) · [Execução remota autorizada](docs/cobertura.md#c7).

</details>

**[Instalar e começar](#instalar-o-plugin-no-codex)**　·　[Voltar ao índice](#índice)

# Laboratório 3D · Impressão 3D com o Codex

**Descubra se a peça vai encaixar, onde pode ceder e quanto vai custar antes de imprimir.** Descreva o problema. O Codex cria o modelo 3D, simula o uso e compara tempo e filamento no Bambu Studio.

**[Baixar o Laboratório 3D em ZIP](https://github.com/JimSP/Laboratorio3D/archive/refs/heads/main.zip)** · [Como economizamos 16% de filamento na simulação](docs/organizador.md#autonomia) · [Índice](#índice-por-objetivo) · [Ajuda](docs/guia-tecnico.md#solução-de-problemas)

## Instalar o plugin no Codex

**Mac com chip Apple e macOS 15 ou posterior** ou **Ubuntu 24.04 x86-64**. Use internet na primeira instalação. Pode começar sem Git e sem impressora conectada.

1. **Extraia o ZIP** em uma pasta permanente. Abra no Codex a pasta que contém `setup.sh`.
2. **Cole a mensagem abaixo** e acompanhe os pedidos de permissão do sistema.

   > Instale o Laboratório 3D com o plugin do Codex, crie meu-projeto e confira se tudo funciona.

3. **Quando aparecer “Projeto pronto”**, abra `projetos/meu-projeto` em uma nova sessão do Codex. Confira se **Laboratório 3D** aparece em Plugins. Para continuar, [descreva a primeira peça](#primeira-peça).

<details>
<summary><strong>Ainda não tenho o Codex ou prefiro instalar pelo terminal</strong></summary>

Abra o terminal na pasta extraída e execute o primeiro comando. Ele também prepara a versão de terminal do Codex quando necessário.

```bash
bash setup.sh --plugin meu-projeto
```

Ao terminar, abra o projeto e entre na sua conta do Codex.

```bash
bash codex-lab meu-projeto
```

Quem usa Git encontra as instruções de clonagem no [guia de instalação](docs/guia-tecnico.md#instalação).

</details>

<details>
<summary>O que será instalado? E se o processo parar?</summary>

O instalador procura versões compatíveis, prepara o que falta e testa as ferramentas. Isso inclui modelagem, renderização, Bambu Studio, Docker e os motores de simulação. O sistema pode solicitar senha de administrador, aceite de termos ou uma nova entrada na conta. No Ubuntu, entrar no grupo Docker concede privilégios equivalentes aos de administrador.

Se uma etapa for interrompida, conclua a autorização solicitada e repita a instalação na mesma pasta. [Aplicativos e permissões](docs/guia-tecnico.md#o-que-o-instalador-prepara) · [Solução de problemas](docs/guia-tecnico.md#solução-de-problemas)

</details>

## Índice por objetivo

[Instalar](#instalar-o-plugin-no-codex) · [Ver o projeto completo](#o-organizador-que-travava) · [Retomar o trabalho](#retomar) · [Conferir resultados e fontes](#como-conferir-os-resultados)

| Seu objetivo | Onde começar |
|---|---|
| Conhecer a impressão 3D, mesmo sem ter uma máquina | [Veja como economizar filamento sem travar a gaveta](#o-organizador-que-travava) |
| Transformar uma ideia, foto ou desenho em uma peça | [Do problema ao primeiro modelo](#primeira-peça) |
| Consertar um encaixe ou melhorar um arquivo pronto | [Explore seis situações de uso](docs/atendimento.md#autonomia-em-montagens) |
| Imprimir mais rápido, em cores ou em lotes | [Compare perfis, cores e mesas](#fabricação-e-produção-em-lote) |
| Projetar para esforço, calor ou passagem de ar | [Veja o que o assistente investiga](#testes-e-recursos) |
| Orçar uma encomenda ou vender kits | [Do filamento ao preço de venda](#quanto-cobrar) |

## Primeira peça

“Preciso organizar minhas ferramentas, mas a gaveta é baixa.” Isso já basta para começar. Se tiver uma foto, um esboço ou um arquivo da peça, anexe o que tiver. O assistente procura as medidas disponíveis e indica onde medir com uma régua quando falta uma dimensão decisiva.

Você recebe o **modelo para visualizar**, as **alternativas comparadas** e um **relatório que abre no navegador**. O assistente escolhe os testes a partir do uso, mostra onde a peça falharia e experimenta uma correção.

**Quer experimentar com um modelo pronto?** Na pasta principal do Laboratório, peça ao Codex a demonstração do suporte. Ele gera uma vista 3D que você pode girar, compara três configurações e monta um orçamento fictício. A impressora fica parada.

## O organizador que travava

A gaveta abre 115 mm. A travessa do móvel deixa 32 mm livres. O primeiro organizador cabe dentro da gaveta fechada, mas a parede de 36 mm bate na travessa assim que você puxa.

![Montagem em corte no Blender. O organizador A encosta na travessa após 5 mm. O C passa por baixo com 2 mm livres.](docs/gaveta.jpg)

**Baixar a parede resolveu o encaixe. Afiná-la mudou o uso.** Uma divisória de mola empurra as laterais para fora. Ao reduzir a espessura de 2 para 1,4 mm, o vão interno aumenta de 86 para 87,2 mm. A mola precisa alcançar essa distância e a parede precisa manter a folga lateral de 3 mm.

![Na camada 90, a lateral de B tem cinco linhas de plástico e a de C tem três. A mais fina consome menos e termina antes.](docs/camada.png)

### Onde vale tirar material?

Testamos outra ideia. Como a gaveta apoia o fundo, a versão D mantém as paredes de B e afina apenas o fundo. A tabela reúne a estimativa do Bambu Studio e a simulação da lateral sob a mesma força.

| Versão | Filamento | Tempo | Quanto a parede cede |
|---|---:|---:|---:|
| A · alta demais | 37,02 g | 45 min 10 s | Trava mesmo vazia |
| B · parede e fundo de 2 mm | 44,65 g | 55 min 02 s | 0,84 mm |
| C · ambos de 1,4 mm | 33,30 g | 41 min 21 s | 2,43 mm |
| **D · só o fundo de 1,4 mm** | **41,27 g** | **48 min** | **0,88 mm** |

A tabela usa uma força de 10 newtons (N), distribuída nos 20 mm centrais da borda. Os tempos e consumos são estimativas para PLA Basic em uma Bambu Lab A2L. No gráfico abaixo, aumentamos a força para 15 N.

![A lateral fina se aproxima da guia com uma força menor. A parede de D se comporta de forma próxima à de B.](docs/parede.png)

**Para a gaveta com divisória, D preserva o espaço interno entre as laterais e poupa cerca de 7 minutos e 3,38 g por peça em relação a B.** Já C é a mais rápida e leve. Aos 15 N no centro da borda, a simulação indica que C encosta na guia. B e D ainda mantêm folga. Se você retirar a caixa e carregá-la, o fundo perde o apoio da gaveta e passa a exigir outro ensaio.

**O que o Codex fez sozinho?** Em uma sessão independente, o Codex encontrou a divisória na ficha de uso, simulou a pressão e criou outra alternativa. Preservou os 2 mm apenas nas duas paredes que recebem a força da mola. O fatiador estimou **37,53 g e 46 min 18 s**. [Ver o que o assistente fez por conta própria](docs/organizador.md#autonomia).

**E se o esforço vier da frente?** O Laboratório comparou as quatro bandejas em 112 condições. [Veja em quais delas a economia de plástico mudou a rigidez da frente](docs/organizador.md#ciclo).

[Ver a simulação, os limites e o custo do organizador](docs/organizador.md) · [Abrir o desenho ajustável](docs/organizador.scad)

## Testes e recursos

O assistente usa a função da peça para escolher as verificações. Cada grupo abaixo leva aos métodos, exemplos e decisões de projeto.

### Desenho e encaixe

- **Criar e personalizar.** Altere medidas, furos, nervuras e encaixes, aplique uma imagem em relevo ou adapte um modelo existente. O desenho ajustável permite repetir a peça em outro tamanho. [Modelagem e biblioteca de formas](.agents/skills/geometria-3d/references/formas.md)
- **Ver antes de fabricar.** Explore a peça por vários lados, gire o modelo no navegador ou abra a cena editável no Blender. Cortes mostram canais e guias escondidos. [Imagens e cenas 3D](.agents/skills/renderizacao-3d/SKILL.md)
- **Testar a montagem.** Confira furos, parafusos, folgas e o movimento completo. Em um dos casos, um porta-chaves cabia com a porta aberta e fechada, mas batia na prateleira a 39,4°. [Ver o giro e os resultados](docs/atendimento.md#autonomia-em-montagens)

### Resistência, calor e movimento

- [Esforços e materiais](docs/ensaios.md#resistencia) · O assistente verifica o que estica, dobra, torce, desliza ou cede sob pressão. Compara o efeito das camadas, de uma carga repentina e do calor. Isso ajuda a decidir onde reforçar e onde economizar.
- [Ar, dutos e voo](docs/ensaios.md#fluidos) · Compara a passagem de ar, perdas de pressão, arrasto, sustentação e estabilidade. Para um planador, cruza a distribuição de plástico com o equilíbrio e o alcance em cada condição de lançamento.

### Fabricação e produção em lote

- [Caminho da impressora](docs/ensaios.md#fabricacao) · O Bambu Studio transforma o modelo em camadas. O assistente verifica onde o fio começa e termina, se uma ponte tem apoio, se um canal continua aberto e onde a máquina gasta tempo.
- [Cores e arquivos 3MF](.agents/skills/projetos-3mf/SKILL.md) · Examine projetos do Bambu Studio ou MakerWorld, compare o desperdício nas trocas de cor e confira os carretéis disponíveis com acesso autorizado.
- [Kits e lotes](docs/cobertura.md) · Ajuste a composição de um kit, confira posições e colisões na mesa e compare tempo e custo por unidade. O envio de um arquivo e o início da impressão dependem de autorização separada.

## Quanto cobrar?

Na versão D, o plástico custa **R$ 4,95** com um rolo de R$ 120 por quilo. Ao incluir máquina, energia, manutenção e reserva para reimpressão, a impressão chega a **R$ 9,32**. Ainda falta pagar trabalho, embalagem, entrega e taxas de venda.

O assistente calcula o preço que cobre o pedido e o valor para o lucro desejado. Você pode comparar venda direta e marketplaces, revisar tarifas e conferir o repasse quando tiver o extrato. [Abrir a conta ilustrativa](docs/organizador.md#orcamento) · [Método de precificação](.agents/skills/precificacao-3d/SKILL.md)

## Retomar

Cada projeto tem sua própria pasta, versões, testes e decisões. Ao voltar, o assistente recupera o ponto de parada e verifica o que mudou antes de aproveitar um resultado. Se uma medida ou o modelo mudar, a revisão anterior precisa ser conferida de novo.

Para ativar o acompanhamento automático, execute `bash codex-lab meu-projeto` no terminal da pasta principal. Digite `/hooks`, confira a origem e revise as ações de abertura, nova mensagem e conclusão. O acompanhamento local funciona sem conta no GitHub. Você também pode autorizar um quadro privado no [GitHub Projects](docs/codex.md#gestao).

## Como conferir os resultados

A [biblioteca técnica](.agents/skills/validar-engenharia/references/biblioteca.md) reúne estudos, fichas de material e critérios de análise. Os relatórios distinguem estimativas de impressão, simulações e medições físicas. Você pode conferir os números e repetir as comparações.

[Guia de testes por problema](docs/ensaios.md) · [Todas as ferramentas e especialidades](docs/guia-tecnico.md#skills-e-referências) · [Capacidades verificadas](docs/cobertura.md) · [Sessões do assistente](docs/atendimento.md) · [Plugin e ferramentas do Codex](docs/codex.md) · [Ajuda com a instalação](docs/guia-tecnico.md#solução-de-problemas)

**[Instalar o Laboratório 3D e começar uma peça](#instalar-o-plugin-no-codex)**

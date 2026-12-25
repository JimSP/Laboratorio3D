# Laboratório 3D

**Descreva o que você quer fazer.** O Codex pode desenhar a peça, mostrar como ela fica, comparar formas de imprimir e calcular quanto custa. Você pode começar com uma ideia, uma foto ou um modelo pronto.

> Quero um organizador para a gaveta da cozinha. Nunca fiz um desenho em 3D. O que preciso medir primeiro?

O assistente orienta a medição, usa as ferramentas do laboratório e mostra o resultado na conversa. Você escolhe o que importa, como gastar menos plástico, terminar mais cedo ou acertar o encaixe.

## Veja um exemplo

<img align="right" src="docs/suporte.png" width="290" alt="Suporte azul com quatro furos na base e um anel central">

**Qual é a maneira mais rápida de imprimir este suporte?** Comparamos três espessuras de camada no Bambu Studio, mantendo a mesma peça, impressora e material.

| Camada | Tempo previsto | Plástico |
|---|---:|---:|
| 0,16 mm | 1 h 20 min | 28,55 g |
| 0,20 mm | 1 h 06 min | **27,19 g** |
| 0,24 mm | **1 h 03 min** | 28,69 g |

A opção mais rápida poupa cerca de **3 minutos**. Se puder esperar esses minutos, a camada de 0,20 mm economiza **1,50 g** de plástico.

<small>Estimativas para uma Bambu Lab A2L com bico de 0,4 mm e PLA Basic. Os resultados dependem da peça e das configurações. A resistência e o acabamento precisam de avaliação própria.</small>

<br clear="right">

## Como começar pelo Codex

1. No GitHub, clique em **Code → Download ZIP** e extraia a pasta. Se você já clonou o repositório, use a pasta do clone.
2. Abra a pasta **Laboratorio3D** no Codex. Confira se o arquivo `setup.sh` está nela.
3. Envie esta mensagem.

> Prepare o laboratório neste computador e me mostre o exemplo do suporte. Quero ver a peça em 3D, comparar o tempo e o gasto de plástico e entender quanto custaria vendê-la. Não envie nada à impressora.

O assistente verifica o que já está instalado e orienta você se o sistema pedir permissão. A demonstração usa custos fictícios e gera uma página que permite girar a peça. Você pode experimentar sem conectar uma impressora.

**Antes de instalar** — Use um Mac com chip Apple e macOS 15 ou mais recente. A instalação em Ubuntu 24.04 x86-64 também passou por uma [verificação automatizada](https://github.com/JimSP/Laboratorio3D/actions/runs/51828790080). A primeira instalação precisa de internet. No Mac, se faltar Docker e Homebrew, o assistente orientará a preparação. O acesso ao Codex é individual.

## Traga sua própria ideia

Comece com o que você sabe. Se já tiver um arquivo, anexe-o à conversa ou coloque-o na pasta do projeto.

| O que você pode pedir | O que esperar |
|---|---|
| “Tenho só uma foto. Dá para fazer uma peça parecida?” | Orientação sobre a primeira medida e uma prévia do desenho. |
| “Essa caixa cabe na minha estante?” | Medidas da peça e espaço livre de cada lado. |
| “Quero saber se a base vai dobrar.” | Uma explicação de como o peso e os apoios afetam a peça e, com dados suficientes, uma simulação. |
| “Quanto sobra se eu vender por R$ 150?” | Custos e lucro em reais, com indicação das despesas que ainda faltam. |

Você pode começar pelo problema. Por exemplo, “a peça demora demais e fica fraca perto do encaixe”. O assistente procura a causa, consulta [artigos técnicos disponíveis offline](.agents/skills/validar-engenharia/references/artigos.md), compara soluções e explica qual delas recomenda. Veja [como ele investigou uma peça de exemplo](docs/atendimento.md).

Ao pedir uma melhoria, diga para que serve a peça. O assistente investiga o que pode comprometer o uso, compara as alternativas e propõe um redesenho. A comparação reúne o efeito na função, o tempo de máquina, o material e os custos conhecidos. Veja [exemplos, evidências e limites](docs/cobertura.md#c1).

Na [biblioteca visual de formas](.agents/skills/geometria-3d/references/formas.md), você pode ver como uma nervura, um tubo ou uma abertura afetam o comportamento da peça e quais cuidados tomar na impressão.

Cada projeto guarda seus próprios arquivos. O laboratório compartilha as ferramentas e as [referências de engenharia](.agents/skills/validar-engenharia/references/biblioteca.md). Uma simulação ajuda a comparar alternativas e tem limites. Em aplicações que envolvem segurança, é preciso confirmar as condições reais de uso.

Para retomar ensaios e consultar resultados na conversa, peça ao Codex “prepare o laboratório com o plugin e crie meu projeto”. Veja [como ativar o acompanhamento](docs/codex.md).

<details>
<summary><strong>Prefiro usar o terminal</strong></summary>

Na pasta do repositório, prepare o ambiente uma vez.

```bash
./setup.sh
```

Depois, gere a demonstração completa com um comando.

```bash
./exemplo
```

O resumo aparece no terminal, com o endereço da página para abrir no navegador. Cada execução cria uma pasta separada em `projetos/`. Nenhum arquivo é enviado à impressora.

</details>

[Guia técnico, instalação manual e solução de problemas](docs/guia-tecnico.md)

Para conhecer as integrações, peça ao assistente “Mostre como montar um kit, comparar a disposição das peças na mesa e calcular o preço”. A demonstração usa peças e custos fictícios e inclui um exemplo de análise de resistência à deformação.

Veja [o que funciona hoje e quais etapas ainda dependem de integração](docs/cobertura.md).

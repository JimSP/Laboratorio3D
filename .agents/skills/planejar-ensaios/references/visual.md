# Entrega visual de uma peça ou ensaio

Use a [descoberta por resultados](descoberta.md) para identificar efeitos e comparar explicações. Os exemplos a seguir ilustram operações que podem ser combinadas conforme as observações.

Assuma a preparação do relatório e mostre a imagem diretamente na conversa junto com o link do HTML. Use linguagem cotidiana. A pessoa recebe a conclusão, a comparação e a imagem. O assistente prepara as entradas técnicas.

## Como o ambiente confere uma conclusão

<a id="varredura"></a>

### Executar a bateria por geometria

O assistente prepara os dados no projeto. A pessoa descreve a necessidade. Ao receber os STLs de alternativas, execute a varredura antes do parecer. O exemplo abaixo usa dois nomes ilustrativos.

```bash
./python-lab .agents/skills/planejar-ensaios/scripts/relatorio.py --varrer modelos/original.stl modelos/reforco.stl
```

Abra `resultados/varredura/relatorio.html`. A pasta de entrega é independente. O comando normal `--gerar` incorpora obrigatoriamente a bateria em todos os STLs da entrega. A execução reaproveita respostas íntegras da mesma geometria, ficha, condições e versão do motor. Cada modelo tem duas discretizações, seis faces de apoio e dez solicitações de referência. O plano, o histórico das tentativas e as respostas ficam na pasta de fluxo da operação.

Inspecione os desenhos, os arquivos em dados e os requisitos. Registre as solicitações conhecidas em `dados/solicitacoes.json` como uma lista. Exemplo de cenário para barras paralelas ao eixo X, com a face mínima em X engastada e força distribuída pela face oposta.

```json
[{"nome":"Ponta vertical","apoio":"X-","forca_N":[0,0,-10],"limite_mm":0.15,"fonte":"Exemplo de folga na ponta"}]
```

Inclua nome único, origem, face X−, X+, Y−, Y+, Z− ou Z+ (use hífen ASCII), limite positivo de deslocamento máximo em mm e uma ou mais ações. São aceitos `forca_N` e `gravidade_m_s2` como vetores nos eixos do STL, `torque_Nmm` em torno da normal externa da face carregada e `pressao_MPa` positiva para dentro. Cada linha combina as ações simultâneas e vale para todas as variantes. Preserve as posições funcionais ao exportar cada sólido. Use somente vínculos compatíveis. Para uma pega localizada, articulação, anisotropia ou contato, execute também o ensaio específico com os vínculos reais. Identifique as hipóteses como tal e registre as condições desconhecidas relevantes nas pendências da peça.

Para reproduzir a figura do [guia de ensaios](https://github.com/JimSP/Laboratorio3D/blob/main/docs/ensaios.md#resistencia), use `formas.modelo(formas.secao(codigo, parede=t),100)` de `laboratorio3d` com G01, G03 e G05, espessura 2 mm e também G05 a 2,4 mm. O caso vertical de G05 a 2 mm aciona três refinos. Para comparar as outras alternativas no mesmo nível, use `solido.malha(m,15)`, `solido.elementos(pos,elem,2580,.30,1.24)` e `solido.resolver(pos,elem,sistema,"X-",casos,0)`, com a lista estática acima. Mostre a condição que decide a escolha, o sinal da margem e a sequência dos valores. Faça uma alteração localizada, repita e confira o consumo no fatiador.

### Controles da entrega

O comando de geração executa o fluxo do laboratório. Para cada STL, confere o sólido e mede nove seções em cada eixo. Para bandejas retangulares abertas e simétricas reconhecidas, o próprio ambiente chama OpenSees e explora deslocamento, folga e retenção com hipóteses de referência. O relatório identifica essas condições. Vincule as condições de serviço da peça e os limites de aceitação aos ensaios próprios do projeto. Um resultado de referência serve para formular a hipótese a investigar.

Em uma redução estrutural, identifique em `condicoes` os apoios, aplicação da carga, material e orientação. Use o mesmo método e as mesmas condições na referência e na candidata. Informe `dominio` com os extremos da curva, os dois extremos entre as amostras e pelo menos um ponto interior, em ordem crescente. A revisão de conclusão verifica a cobertura das funções. Uma entrega de diagnóstico preserva as falhas para orientar o próximo cálculo. Ao retomar, gere novamente. O motor recupera os casos íntegros e recalcula os afetados.

O relatório calcula diferenças de volume pelos STLs e diferenças de tempo e massa pelas estimativas com arquivos de perfil idênticos. A interpretação do autor tem seção própria. Para comunicar um resultado, indique versão, condição, valor de referência, resultado e unidade. Preserve inversões e empates. Exemplo de saída para uma observação local — “Sob 10 N, no apoio central do ensaio, a ponta passou de 1,2 para 0,9 mm. Vamos comparar o apoio nas extremidades.” Execute essa comparação antes de ampliar o alcance da proposta.

## Da função à escolha

Exemplo de verificação para um passa-cabos. O cabo de 4 mm atravessa um furo de 6 mm. O conector já montado mede 9 mm. Simule a passagem do conjunto desde a entrada, inclua a mudança de direção e meça a menor folga. Um conector preso exige outra geometria. Compare o consumo das versões que permitem a instalação.

- Para cada versão, vincule os resultados determinantes ao STL exato, com `limites` inclusivos em Y. Em uma varredura, registre também `dominio` em X, por exemplo `"dominio":[0,40],"limites":[0,0]` para interferência em mm³ ao longo de 40 mm. Cubra os extremos e o interior. Determine o passo a partir da menor interferência possível, refine os trechos críticos e confirme por geometria contínua quando possível. A checagem automática de amostras é um mínimo.
- Use `candidato` para a opção recomendada que atende aos limites. Omita o campo em diagnóstico sem escolha. Represente alternativas reprovadas na comparação com suas causas. Verifique o estado do relatório antes de reaproveitá-lo. Dados de uso novos, removidos ou alterados pedem nova avaliação.
- Guarde as fichas de entrada em `dados/`. A entrega vincula automaticamente os arquivos locais visíveis dessa pasta por uma assinatura conjunta. Para documentos adicionais em outras pastas do projeto, use `"fontes_uso":["ensaios/requisitos.md"]`. Guarde saídas em `resultados/`. Ao atualizar uma entrega antiga, confira a montagem e regenere o relatório.

### Quando reduzir material muda a função

Exemplo. Para baratear uma presilha, a seção ficou mais fina. A distância entre os furos continua correta. Compare a abertura das duas versões sob a mesma força e localize a carga que solta a presilha. Experimente preservar material na região que dobra. Fatie novamente e mostre o efeito na função e no consumo.

Na configuração de uma redução estrutural indique `"referencia_estrutural":"modelos/original.stl"` e a revisão candidata. O verificador também procura automaticamente uma versão mais pesada ou volumosa com as mesmas dimensões externas. Em cada ensaio de resposta mecânica use `"tipo":"mecanico"`, dados vinculados ao STL correspondente, mesmas condições, mesmos eixos com unidades, mesmos valores de X, domínio e limites de uso. Registre uma observação isolada como diagnóstico local. Separe a investigação do limite, que pode ultrapassar a faixa de uso, das cargas exigidas para fabricação. Explique as hipóteses usadas. Guarde uma hipótese de carga ainda sem confirmação nas pendências e apresente a faixa de aplicação calculada. Após mudar apenas o perfil, preserve uma cópia identificada por variante do STL e vincule cada estimativa ao G-code correspondente.

### Funções verificadas

Para comparar uma redução estrutural, inclua em `ensaios/entrega.json` uma lista `funcoes`. Cada item tem `nome` (etapa, região e função) e `ensaios` (nomes exatos de ensaios com limites, um por versão comparada). Exemplo de uma linha para uma presilha:

```json
{"nome":"Instalada · braço · manter aperto","ensaios":["Aperto original","Aperto fino","Aperto reforçado"]}
```

Associe a cada função os resultados correspondentes em todas as versões que disputam a escolha. Use séries próprias para funções distintas. Mostre a folga, resistência ou resposta na unidade que decide o uso. Registre as condições que dependem de dado externo nas pendências e faça a investigação de sensibilidade no relatório. O quadro é gerado a partir dos resultados conferidos.

## Fluxo

1. Antes de editar, registre em ensaios o uso, quais faces encostam, o que passa pelos vãos, a posição de cada referência e de onde veio a medida. Use a peça receptora, o desenho cotado ou a revisão aceita. Fixe essas referências para todas as variantes. Meça a revisão original. Se uma medida vier de um pressuposto, identifique-a como hipótese e investigue sua sensibilidade.
2. Crie variantes com nomes distintos. Verifique o sólido exportado em mm e a montagem no mesmo referencial. Confira o caminho de inserção com as poses de geometria.interferencia. Confira paredes, apoios, curso, bordas, folgas, eixos e tolerâncias nos extremos. Procure a forma de falha mais provável, simule e confira o mesmo ponto no fatiamento. Corrija e repita o trecho que mudou.
3. Guarde as previsões e medições separadas. Para cada ensaio apresente no mínimo uma ilustração com escala e legenda, condição de contorno, dados com unidades e efeito sobre a função. Exemplos incluem carga e deformação, distribuição térmica, plano de escoamento e forças, seção da ponte e apoios ou custo e quantidade. Use os resultados completos por cenário para as curvas. Um valor isolado pede uma tabela. O painel traz também o perfil geométrico ou a passagem por camada.
4. Escreva ensaios/entrega.json seguindo o exemplo abaixo. Use uma cópia do STL de fabricação na orientação real para cada revisão, incluindo projetos 3MF ou STEP. Estimativas geradas por fatiar.py contêm assinaturas do STL e do G-code. Informe o candidato pelo caminho exato. Guarde as verificações pendentes explicitamente. Compare as diferenças com os requisitos, corrija o que falhou e gere o relatório de novo.
5. Execute `./python-lab .agents/skills/planejar-ensaios/scripts/relatorio.py --gerar ensaios/entrega.json`. Abra a imagem e confira a tabela, as unidades, as legendas e o sentido da recomendação. Use `--conferir` para revisar as assinaturas. Vincule resultados/entrega/relatorio.html ao cartão. Ao responder, inclua resultados/entrega/painel.png, o link para o relatório e um resumo dos números decisivos. Preserve versões anteriores copiando a pasta de entrega em uma pasta numerada antes de uma nova análise.
6. Antes de recomendar fabricação ou enviar à impressora execute o mesmo script com `--fabricar modelos/fixo.stl` para o candidato real. A verificação exige o candidato, o fatiamento correspondente, critérios verificados, arquivos atuais e pendências resolvidas. Um diagnóstico visual pode ser entregue enquanto uma opção precisa de correção. O resultado confere apenas os critérios declarados. Avalie os requisitos específicos do uso e a autorização de envio separadamente.

## Exemplo interno

O suporte original usa a distância entre centros como referência. O gabarito de 5 mm e a tolerância digital de 0,01 mm são ilustrativos.

```json
{
  "titulo": "Suporte  •  Os quatro parafusos ainda encaixam?",
  "objetivo": "Manter os quatro centros da base original a 78 × 22 mm e comparar o tempo e o consumo. Neste exemplo, o gabarito de passagem mede 5 mm.",
  "origem": "Suporte de demonstração. A medida de referência vem do STL de 100 mm. A tolerância de 0,01 mm verifica a geometria digital. A passagem de 5 mm é um gabarito ilustrativo.",
  "criterios": [
    {
      "tipo": "furos",
      "nome": "Quatro fixações",
      "z": 3,
      "diametro": 6,
      "tolerancia": 0.01,
      "centros": [
        [
          -39,
          -11
        ],
        [
          39,
          -11
        ],
        [
          -39,
          11
        ],
        [
          39,
          11
        ]
      ],
      "passagem": 5,
      "intervalo_z": [
        0,
        8
      ],
      "translacao_xy": [
        165,
        160
      ]
    }
  ],
  "variantes": [
    {
      "nome": "Original  ·  100 mm",
      "stl": "modelos/s-100.stl",
      "estimativa": "resultados/ver-s-100/estimativa.json"
    },
    {
      "nome": "Reduzido  ·  90 mm",
      "stl": "modelos/s-90.stl",
      "estimativa": "resultados/ver-s-90/estimativa.json"
    },
    {
      "nome": "Corrigido  ·  96 mm",
      "stl": "modelos/fixo.stl",
      "estimativa": "resultados/ver-fixo/estimativa.json"
    }
  ],
  "candidato": "modelos/fixo.stl",
  "conclusao": "A base de 90 mm desloca cada furo 5 mm para dentro. A de 96 mm mantém os furos nas posições originais. Poupa cerca de 0,60 g e 54 segundos por peça.",
  "acao": "Preserve a distância entre os furos ao mudar a largura. Para uso sob carga, confira também a borda dos rebaixos e a resistência da fixação.",
  "pendencias": [
    "O exemplo verifica encaixe nominal e fatiamento. Para decidir sobre carga, faltam as condições de uso."
  ]
}
```

Cada critério exige nome e tipo. Para dimensao use eixo X, Y ou Z e intervalo [mínimo, máximo]. Para livre ou material indique caixa [[x,y,z],[X,Y,Z]] que deve ficar vazia ou inteiramente preenchida no sólido nominal. Para furos informe todos os centros na seção horizontal indicada e diâmetro comum. A passagem considera todas as linhas depositadas no intervalo Z, inclusive suportes, em mesa com uma peça sem rotação e apenas translação XY. Um furo em outro eixo exige outra orientação ou um controle específico do projeto. Verifique se o modelo cobre toda a face necessária e declare regiões de material ao redor do furo. O limite de posição da mesa usado pelo leitor serve para reconhecer o alinhamento global. A tolerância funcional vem do projeto.

Para outros ensaios inclua uma lista ensaios. Cada item contém nome, stl, metodo, efeito, ilustracao (PNG do teste), dados (arquivo de resultados), x e y (títulos com unidades). O arquivo de resultados contém stl_sha256 e pontos, uma lista de pares numéricos na ordem do ensaio. Inclua limites [mínimo, máximo] para verificar todos os valores de Y quando a faixa for um requisito. Inclua no texto a carga, a origem das propriedades e o significado do ganho observado. Registre critérios específicos adicionais e seus resultados com o cartão.

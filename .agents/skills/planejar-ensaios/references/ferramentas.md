# Escolha de ferramentas de modelagem e engenharia

Use a função da peça para selecionar a linha pertinente. Comece com o que já funciona no laboratório. Consulte a [biblioteca](../../validar-engenharia/references/biblioteca.md) pelo código e associe a comparação ao cartão ativo. Valide a alteração na peça e no fatiamento antes de recomendar fabricação.

## O que aproveitar das skills externas

Leitura das fontes originais abaixo. As skills sugerem procedimentos. Os critérios de aceitação vêm do uso, das referências técnicas e dos resultados do projeto. Os procedimentos foram adaptados localmente. Os instaladores e scripts de terceiros ficaram fora da distribuição.

| Fonte consultada | O que acrescenta à condução | Aplicação com os recursos instalados |
|---|---|---|
| [OpenSCAD paramétrico](https://github.com/SPL4D/OpenSCAD-Agent-Skill/blob/main/openscad-parametric-generation/SKILL.md) | Verificar relações entre parâmetros no próprio desenho e reexportar ao editar | M01. Use asserções derivadas da montagem. Em geometria-3d, passe variações por `modelar.py -D nome=valor` com destinos distintos. Examine cada STL com `inspecionar.py` e meça a interface. |
| [print3d-designer](https://github.com/gjaloyan/print3d-designer/blob/main/README.md) | Sobrepor vistas com escala e examinar as camadas geradas | M02 e M03. Ligue renderizacao-3d ao CAD e compare a região crítica no G-code de fatiamento-fdm. Para a peça multicolorida verifique também a atribuição no 3MF e as trocas. |
| [cad-skill](https://github.com/flowful-ai/cad-skill/blob/main/SKILL.md) | Recuperar medidas funcionais de componentes antes de desenhar o alojamento | M01 e F4. Priorize o desenho cotado da revisão exata e as tolerâncias reais. Modele nominal e extremos. Em encaixe móvel, confira o curso inteiro. |
| [finite-element-modeling](https://github.com/axscience/matsci-skills/blob/main/finite-element-modeling/SKILL.md) | Testar a sensibilidade aos vínculos | M04. Compare o vínculo idealizado com a superfície de apoio de uso, mantendo carga, geometria e material. Verifique reações e deslocamento. |
| [fea-fundamentals](https://github.com/MP-AI-20/mechanical-engineering-skills/blob/main/skills/fea-fundamentals/SKILL.md) | Separar singularidade e concentração física | M04. Refine localmente com a posição de leitura fixa. Compare a geometria original e o raio fabricável após investigar a causa. Use o modelo compatível com o esforço. |
| [openfoam-agent](https://github.com/walterkken/doc-driven-engineering-software-skills/blob/main/openfoam-agent/SKILL.md) | Verificar a distribuição instalada e começar por um caso curto representativo | M05. Confira tutoriais e sintaxe compatíveis com o OpenFOAM 1912 do laboratório. Acompanhe a grandeza decisiva além dos resíduos. Reutilize casos equivalentes pela assinatura. |

## Decisões de integração

- **Desenho paramétrico e fabricação**. Use OpenSCAD, BOSL2, Trimesh, Manifold e Bambu Studio para os fluxos atuais. Se um furo existe no STL e desaparece no fatiamento, compare diâmetro e orientação no CAD, largura de linha e trajetórias na altura do furo. Mude um fator por vez e confirme a montagem. Para custo use tempo e material da variante realmente fatiada.
- **Montagem com juntas ou intercâmbio STEP**. Para juntas móveis, avalie [build123d](https://build123d.readthedocs.io/en/stable/how_to/joints.html). Para montagem por restrições e exportação, avalie [CadQuery](https://cadquery.readthedocs.io/en/stable/assy.html). Ambos são candidatos externos. Se a entrega exigir esse recurso, compare uma montagem pequena no ambiente isolado quanto a posições, curso, escala na reimportação e fatiamento. Integre o motor que atender ao caso. O [Zoo MCP](https://zoo.dev/docs/developer-tools/mcp) é uma opção do catálogo para modelar e medir quando o projeto já usa Zoo e o acesso está autorizado. Para dúvidas de produto Autodesk consulte Autodesk Product Help, se conectado.
- **Estruturas e materiais**. Use OpenSees e os modelos do laboratório conforme o regime. O exemplo de placa engastada em `carregar.py` representa uma placa. Para uma caixa suspensa, modele o caminho da carga do fundo às paredes e às duas áreas de pega. Verifique força e momento resultantes, deslocamento no fundo e efeito do apoio na abertura. Use as propriedades direcionais com referência à impressão. Se a malha disponível encobrir o detalhe, [Gmsh, tutorial t10](https://gmsh.info/doc/texinfo/) oferece controle local de tamanho. Para adotá-lo, confira transferência de nós, grupos físicos, espessuras e vínculos num caso de solução conhecida.
- **Escoamento e dinâmica**. O gerador de aeronaves em src/laboratorio3d/aeronave.py usa forças e momento referidos ao CG. Compare primeiro a mesma geometria e condição, transformando a referência do momento quando o CG mudar. Na dinâmica, use a massa e a inércia correspondentes ao fatiamento. Para inversões de classificação, localize o intervalo e confira [convergência espacial](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html) e [iterativa](https://www.grc.nasa.gov/www/wind/valid/tutorial/iterconv.html) por grandeza. Apresente o resultado por cenário e otimize o objetivo declarado.

## Controle executado no suporte de demonstração

No [desenho de exemplo](../../geometria-3d/assets/suporte.scad), o centro de cada furo fica a 11 mm da borda. Reduzir a largura muda a distância entre centros. Esse é o detalhe funcional a verificar antes de tentar economizar material.

| Largura pedida | Dimensões do STL em mm | Volume geométrico em mm³ | Distância entre centros em X |
|---|---|---|---|
| 100 mm | 100 × 42 × 52 | 56.162 | 78 mm |
| 90 mm | 90 × 42 × 52 | 52.836 | 68 mm |
| 110 mm | 110 × 42 × 52 | 59.488 | 88 mm |
| 72 mm | A asserção do desenho interrompeu a geração | Sem STL | Sem medição |

Para reproduzir, copie o desenho em modelos e gere saídas distintas com modelar.py e `-D largura=100`, repetindo para cada largura. Confira os volumes com inspecionar.py. Nos três sólidos fechados, um corte paralelo à base em Z = 3 mm mostrou quatro furos de 6 mm. Para cada contorno interno, use a média dos extremos em X e em Y para localizar o centro. A separação em Y ficou em 22 mm.

Se a base receptora exige 78 × 22 mm, a redução de 10 mm desloca cada furo 5 mm para dentro. Recomende manter os centros e investigar material fora das interfaces, verificando a borda dos rebaixos, o caminho da carga e as trajetórias. Um volume geométrico menor só vira economia de filamento depois de comparar o fatiamento.

## Exemplo de decisão

Uma pessoa relata que a alça de uma caixa fecha mal na impressão. Recupere o perfil e encontre a primeira linha sobre o vão. Use `deposito.py` para conferir apoios e comprimento livre das pontes identificadas. Se o problema estiver no início de uma linha sobre o ar, compare uma transição inclinada com o desenho original, mantendo a abertura útil. Se a deposição estiver apoiada e houver deformação em uso, investigue a seção da pega e a ligação às paredes. Refaça o fatiamento da variante e confronte a mudança com a carga real.

Registre em cada cartão a condição observada, mecanismo proposto, comparação que distingue as causas, resultado por variante, efeito na função, tempo e consumo. Entregue à pessoa a mudança recomendada, o efeito medido ou previsto e a evidência que sustenta a escolha.

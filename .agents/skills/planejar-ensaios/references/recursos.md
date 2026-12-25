# Da queixa à solução

Use a [descoberta por resultados](descoberta.md) para identificar efeitos e comparar explicações. Os exemplos a seguir ilustram operações que podem ser combinadas conforme as observações.

Comece pelo efeito observado e pela decisão de uso. Reaproveite dados do projeto ativo. Faça você mesmo a seleção de ferramentas. Diante de “demora e gasta demais”, identifique o que domina o tempo e o material no fatiamento atual, compare alternativas que preservem a função e entregue a melhor combinação viável com os efeitos colaterais. Conduza as etapas necessárias por iniciativa própria. Se a pessoa pede apenas uma explicação, preserve o projeto.

## Escolher uma investigação

| Problema | O que conectar e verificar | Entrega esperada |
|---|---|---|
| Peças que prendem na montagem | [Geometria](../../geometria-3d/SKILL.md), [materiais](../../materiais-fdm/SKILL.md) e artigo F4. Varra poses de montagem, espessura e tolerância. Inspecione a seção de menor passagem e o percurso de retirada. | Comparação dimensionada com margem de folga e posição crítica. |
| Quero ver ou personalizar | [Geometria](../../geometria-3d/SKILL.md), [renderização](../../renderizacao-3d/SKILL.md) e [3MF](../../projetos-3mf/SKILL.md). Verifique unidades, recorte, relevo mínimo, verso, união, orientação e cores. | Prévia e arquivo editável. Compare com a resolução efetiva das camadas. |
| Demora ou desperdiça | [Fatiamento](../../fatiamento-fdm/SKILL.md), [3MF](../../projetos-3mf/SKILL.md), F3 e F6. Separe paredes, superfícies, interior, suporte, troca e deslocamento. Mantenha uma referência idêntica. Varie primeiro o componente dominante. | Tempo e gramas do lote, perfil aplicável, efeito em resistência, aparência, montagem e trocas. |
| Vai cair ou quebrar | [Estruturas](../../estruturas-fem/SKILL.md), [materiais](../../materiais-fdm/SKILL.md) e F1–F3, F5, F7. Distinga deposição sem apoio de resistência durante o uso. Proponha reforço, seção autoportante ou outra orientação conforme a causa. | Verificação do caminho impresso, deslocamento, reação, região crítica e limites sob as cargas solicitadas. |
| Perde desempenho em certas condições | [Fluidos](../../fluidos-cfd/SKILL.md), [fatiamento](../../fatiamento-fdm/SKILL.md), A1–A9. Separe efeito de forma, massa, inércia, regime e método. Verifique individualmente os cenários em que a escolha se inverte. | Resultado por condição, sensibilidade, alternativas e limite de aplicação. |
| Quero melhorar a margem de produção | [Produção em lote](../../fatiamento-fdm/scripts/producao.py) e [precificação](../../precificacao-3d/SKILL.md). Confira lista por kit, sobras, disposição, frete, custos e repasse. | Ficha legível com composição, mesas, custo e preço por canal. |
| Resultados divergem ou falta uma alternativa | [Biblioteca](../../validar-engenharia/references/artigos.md), [pesquisa complementar](../../validar-engenharia/references/indice.md), [verificação](../../validar-engenharia/SKILL.md) e [investigação](investigacao.md). Isole a variável capaz de explicar a diferença, execute um controle, corrija e compare de novo. | Explicação ligada à evidência e ação recomendada. |

## Reaproveitar recursos e preservar o isolamento dos projetos

Use o G-code e as propriedades do mesmo fatiamento. Leve a geometria ao sistema de coordenadas correto e converta unidades na fronteira entre as ferramentas. Faça scripts específicos em `ensaios/` e execute `./python-lab ensaios/arquivo.py`. Os módulos comuns em `src/laboratorio3d` são importáveis por esses scripts. Veja os exemplos sintéticos de integração em `tests/test_engenharia.py`.

Para comparar variantes, use `from laboratorio3d.campanha import executar, classificar`. Passe a `executar(destino, cenarios, variantes, referencia, versao, motor)` uma pasta em resultados, dois dicionários nome → parâmetros, o nome da referência, uma identificação serializável com hashes das entradas externas, versões, unidade e método, e uma função `motor(cenario, variante, pasta)`. Ela salva evidências na pasta recebida e devolve uma grandeza finita. Eleve uma exceção para saída incompleta. Reexecute com as mesmas entradas para retomar. Examine cobertura, falhas e diferenças. Use `classificar(resumo, maior=False)` para minimizar. A ordenação é aritmética. Aplique as restrições e examine incertezas antes de recomendar. Preserve as outras métricas para verificar a função da peça.

## Integrações específicas

Os fluxos comuns terminam em arquivos portáveis, por exemplo STL, 3MF, SVG, página de orçamento e tabelas de resultados. Para um catálogo, mantenha código do item, composição, quantidades e revisão. Para comparar disposição manual e automática, preserve as transformações no 3MF, confira duplicatas, exclusões da mesa e trajetórias e fatie cada alternativa. Para exportar, confira as unidades, totais, caracteres especiais e abertura offline. O relatório HTML é independente de servidor.

Aplicações específicas podem ter interface web ou móvel, fontes, renderização de tela, cache offline, autenticação, implantação em nuvem ou associação de links no macOS. Teste abertura e exportação no cliente solicitado e mantenha credenciais fora do pacote. Servidores, contas, catálogos privados, extensões nativas e arte de produto pertencem à aplicação. Esses serviços exigem provisionamento próprio. Para aeronaves simétricas use a [geração de casos e polares](../../fluidos-cfd/references/aeronave.md). Prepare a geometria e as condições da análise para o problema ativo.

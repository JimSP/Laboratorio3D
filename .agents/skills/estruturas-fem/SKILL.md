---
name: estruturas-fem
description: Analisar rigidez, tensões, deformações, torção, pressão, cisalhamento, pulsos, condução térmica e condições de falha por elementos finitos ou mecânica dos sólidos em peças impressas. Inclui verificar vínculos e equilíbrio.
---

# Análise estrutural

Ao projetar ou otimizar uma peça funcional, consulte [da perda de função à alteração de geometria](../geometria-3d/references/mecanica.md). Relacione o campo mecânico à seção crítica, à orientação do material e à trajetória real antes de recomendar o redesenho.

Para localizar limites, falhas e causas e testar correções, aplique o [ciclo de análise e redesenho](../planejar-ensaios/references/investigacao.md#funcao). Compare todas as alternativas com seus efeitos no uso e na fabricação. Aproveite os casos existentes e execute apenas as comparações que faltarem para fundamentar a proposta.

Para “aguenta?” sem desenho ou dados suficientes, explique a limitação e pergunte primeiro pela informação que muda a análise, como onde a peça se apoia. Se a pessoa estiver começando, avance uma pergunta por vez. Não declare uma carga segura com base no aspecto da peça ou apenas na ficha do material.

Desenhe o caminho de carga, apoios, contatos e direção das camadas. Escolha barras, cascas ou sólidos conforme os modos de falha relevantes. Identifique o que a idealização exclui. Para OpenSees use ./python-lab com import opensees.openseespy as ops e limpe o domínio entre casos com ops.wipe().

Mantenha um sistema coerente, por exemplo N, mm e MPa em estática. Distinga massa de força, área carregada e peso próprio. Mapeie as propriedades da ficha às direções da impressão. Modele paredes e nervuras ou justifique qualquer homogeneização. Não converta porcentagem de preenchimento diretamente em módulo elástico.

Confira o retorno de analyze, resíduos, equilíbrio de forças e momentos e um limite analítico independente. Refine perto de mudanças de seção e apoios. Investigue picos que crescem com a malha. Relate deslocamentos e tensões por direção, incerteza e modos de falha não avaliados. O controle de barra axial em tests/test_motores.py da infraestrutura verifica apenas tração elástica uniaxial.

Para paredes, reforços e peças carregadas em uso, consulte [Estrutura e fabricação](references/pecas-fdm.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F1, F2 e F5). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

Para paredes finas use `laboratorio3d.estrutura.cascas(nos, paineis, apoios, forcas, materiais, passos=10)` em [script do projeto](../planejar-ensaios/references/recursos.md). Use mm, MPa e N, nós desde zero, painéis com quatro índices em ordem, espessura e chave de material. O eixo local segue a primeira aresta. Passe dicionários por nó com seis restrições e três componentes de força, respectivamente. Use E e Poisson no caso isotrópico ou as nove constantes de ElasticOrthotropic na convenção do OpenSees com fonte. Não invente constantes ausentes. Confira equilíbrio, refinamento, orientação das camadas e validade da hipótese elástica. A resposta de casca não determina sozinha a carga de ruptura.

Para integrar cálculos e fabricação, consulte [operações e limites](../planejar-ensaios/references/fluxos.md).

---
name: estruturas-fem
description: Investigar perda de função por carga, flexão, tração, pressão, torção, cisalhamento, deformação, instabilidade, pulso ou isolamento térmico. Calcular estruturas, condução e efeitos da deposição.
---

# Estruturas e condução de calor

Comece pela grandeza que compromete a função. Escolha as operações em `laboratorio3d.estrutura`.

- **Rigidez e resistência.** Reconstitua o caminho entre carga e apoio. Use `distribuir`, `binario`, `cascas` e `tensoes`. Confronte deslocamento com a folga e tensão com a propriedade aplicável.
- **Carga variável.** Compare histórico, pico e resposta após retirada com `cascas(..., pulso=...)`. Se houver impacto com contato, instabilidade, fadiga ou fluência, desenvolva e verifique a análise específica com $validar-engenharia.
- **Isolamento.** Para camadas em série use `conducao(camadas, area_mm2, delta_C)`. Cada par contém espessura em mm e condutividade em W/(m·K). Confira a soma das quedas e a potência em W.
- **Redistribuição de material.** Confira a seção depositada com `paineis_depositados`. Leve a região crítica a $geometria-3d e repita os cenários após o redesenho.

Comece pela [bateria tridimensional](references/pecas-fdm.md#varredura) para todas as geometrias, [acrescente os casos de uso](../planejar-ensaios/references/visual.md#varredura) e confronte as respostas com material, orientação, deposição, montagem e fontes de cada projeto.

Para escolher uma comparação consulte o [guia de ferramentas](../planejar-ensaios/references/ferramentas.md) e as fichas M04 da biblioteca local.

Ao projetar ou otimizar uma peça funcional, consulte [da perda de função à alteração de geometria](../geometria-3d/references/mecanica.md). Relacione o campo mecânico à seção crítica, à orientação do material e à trajetória real antes de recomendar o redesenho.

Para localizar limites, falhas e causas e testar correções, aplique o [ciclo de análise e redesenho](../planejar-ensaios/references/investigacao.md#funcao). Compare todas as alternativas com seus efeitos no uso e na fabricação. Aproveite os casos existentes e execute apenas as comparações que faltarem para fundamentar a proposta.

Para “aguenta?”, recupere desenho, material, carga e apoios do projeto. Use esses dados para localizar a região crítica e avaliar a ação segura. Se faltar um dado decisivo que apenas a pessoa conhece, pergunte por ele, por exemplo onde a peça se apoia. Se a pessoa estiver começando, avance uma pergunta por vez. Atribua capacidade de carga somente com evidência adequada à montagem e ao uso.

Desenhe o caminho de carga, apoios, contatos e direção das camadas. Escolha barras, cascas ou sólidos conforme os modos de falha relevantes. Identifique o que a idealização exclui. Para OpenSees use ./python-lab com import opensees.openseespy as ops e limpe o domínio entre casos com ops.wipe().

Mantenha um sistema coerente, por exemplo N, mm e MPa em estática. Distinga massa de força, área carregada e peso próprio. Mapeie as propriedades da ficha às direções da impressão. Modele paredes e nervuras ou justifique qualquer homogeneização. Derive a rigidez da geometria depositada e das propriedades direcionais compatíveis.

Confira o retorno de analyze, resíduos, equilíbrio de forças e momentos e um limite analítico independente. Refine perto de mudanças de seção e apoios. Investigue picos que crescem com a malha. Registre campos e modos de falha no ensaio. Mostre ao usuário onde intervir e o efeito da alteração. Para uma margem estreita, calcule a diferença até o critério, compare-a à margem da referência e indique qual opção usar quando a demanda mudar. Qualifique uma previsão como simulação no próprio valor. O controle de barra axial em tests/test_motores.py da infraestrutura verifica apenas tração elástica uniaxial.

Para paredes, reforços e peças carregadas em uso, consulte [Estrutura e fabricação](references/pecas-fdm.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F1, F2 e F5). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

Para paredes finas use `laboratorio3d.estrutura.cascas(nos, paineis, apoios, forcas, materiais, passos=10)` em [script do projeto](../planejar-ensaios/references/recursos.md). Use mm, MPa e N, nós desde zero, painéis com quatro índices em ordem, espessura e chave de material. O eixo local segue a primeira aresta. Passe dicionários por nó com seis restrições e três componentes de força, respectivamente. Use E e Poisson no caso isotrópico ou as nove constantes de ElasticOrthotropic na convenção do OpenSees com fonte. Para constantes adicionais, use fontes aplicáveis ou hipóteses identificadas em uma análise de sensibilidade. Confira equilíbrio, refinamento, orientação das camadas e validade da hipótese elástica. Para avaliar ruptura, complemente a resposta da casca com critérios de falha e resistências adequados à peça.

Para integrar cálculos e fabricação, consulte [operações e limites](../planejar-ensaios/references/fluxos.md).

Na conversa, identifique a evidência junto ao resultado e conclua com o efeito que orienta a ação, conforme os [exemplos de entrega](../planejar-ensaios/references/respostas.md). Na nota técnica, guarde a análise de validação. Traga dela para a conversa o que efetivamente mudar a recomendação ou a segurança.

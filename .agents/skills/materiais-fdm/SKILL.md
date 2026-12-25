---
name: materiais-fdm
description: Investigar variação com material, direção de impressão, temperatura, tempo, lote ou ambiente. Selecionar e cadastrar fichas técnicas, conferir propriedades térmicas e mecânicas e reconciliar densidade com o fatiamento.
---

# Materiais FDM

Separe o que controla massa, rigidez, resistência, isolamento, estabilidade dimensional e duração. Para cada cálculo registre **propriedade → unidade → direção e condição → intervalo e fonte**. Relacione a orientação de fabricação aos eixos de uso. Se faltar uma propriedade, consulte $validar-engenharia e compare o intervalo fundamentado antes de solicitar uma medição.

Ao projetar ou otimizar uma peça funcional, consulte [da perda de função à alteração de geometria](../geometria-3d/references/mecanica.md). Relacione o campo mecânico à seção crítica, à orientação do material e à trajetória real antes de recomendar o redesenho.

Busque apenas a ficha pertinente em materiais/. Para PLA Basic, consulte materiais/bambu-pla-basic-v3.json. Registre fabricante, revisão, fonte, unidades e preparo dos corpos de prova. Confira a fonte primária antes de extrapolar ou atribuir um limite de projeto. Registre correções específicas de lote em dados/ do projeto.

Mapeie XY e Z da impressão ao carregamento. Separe tração, flexão, impacto e temperatura de serviço. Preserve a dispersão reportada e sua definição se disponível. Sem propriedades de cisalhamento e coeficientes de Poisson suficientes, declare o modelo reduzido e a sensibilidade às lacunas antes de assumir uma constituição ortotrópica.

Para massa nominal em g, multiplique o volume em mm³ pela densidade em g/cm³ e divida por 1000. Para a peça fatiada, use o material depositado nela. Separe paredes, peles e enchimento de purgas e suportes removidos.

Para PLA Basic e interpretação da ficha compartilhada, consulte [Aplicação das propriedades](references/pla-basic.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F1, F2 e F5). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

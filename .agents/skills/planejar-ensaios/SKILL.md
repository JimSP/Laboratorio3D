---
name: planejar-ensaios
description: Planejar ou retomar campanhas de engenharia com várias variantes, cenários ou etapas de fabricação e simulação. Para uma operação isolada, usar a especialidade correspondente.
---

# Planejamento de ensaios

Defina a pergunta, o objetivo, as restrições declaradas e a comparação que mudaria a decisão. Trate variáveis observadas separadamente das que o usuário deseja otimizar. Se faltar um limite, informe a curva ou a sensibilidade que os dados permitem.

Selecione apenas as etapas necessárias. Use geometria para fixar unidades e orientação, fatiamento para quantificar a fabricação, materiais para caracterizar a peça e o método estrutural ou de fluidos conforme a física envolvida. Consulte validar-engenharia se houver divergências ou uma decisão depender da incerteza.

Para uma campanha, salve em ensaios/ a matriz variante × cenário. Identifique cada caso pelo conjunto de entradas, incluindo versões dos perfis, arquivos de geometria, materiais, método e condições de contorno. Registre hashes dos arquivos com hashlib e guarde os parâmetros úteis à reprodução. Antes de ampliar uma varredura, execute um controle e confirme que o parâmetro alterado alcançou o motor.

Grave saídas por caso em resultados/<id>/. Para retomar, confira as entradas, o término do motor e a integridade das saídas. Reaproveite só casos equivalentes concluídos. Separe falhas e casos ausentes. Compare por cenário sob as mesmas condições, informe diferenças na unidade solicitada e identifique resultados inconclusivos.

Para estudos com múltiplos fatores ou retomada de lotes, use [Campanhas comparáveis](references/campanhas.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (N4). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

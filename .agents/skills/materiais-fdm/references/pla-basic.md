# Bambu Lab PLA Basic

Fonte primária [Bambu Lab, TDS V3.0, páginas 2 a 4](https://store.bblcdn.com/s1/default/58b85d0f3db94878854a28fdb8a0006e/Bambu_PLA_Basic_Technical_Data_Sheet.pdf). Leia os números em materiais/bambu-pla-basic-v3.json do projeto ativo. São valores típicos. A revisão, o material, o sentido da impressão e o processo fazem parte da entrada do cálculo.

| Campo | Uso no modelo | Limite |
|---|---|---|
| densidade_g_cm3 | Volume efetivamente depositado na peça para obter massa e peso próprio | Exclua suportes removidos e purga. Não aplique ao volume externo vazio |
| young_MPa | Rigidez elástica na direção do esforço | XY e Z isolados não completam o tensor ortotrópico |
| resistencia_tracao_MPa e alongamento_ruptura_pct | Comparação com corpos de prova em tração | Não são admissíveis nem curva completa do material |
| modulo_flexao_MPa e resistencia_flexao_MPa | Referência de flexão conforme ensaio correspondente | Justifique o módulo usado e evite misturar propriedades de ensaios distintos |
| impacto_kJ_m2 | Comparação sob condições de impacto equivalentes | Entalhe e direção importam. Não fornece altura de queda |
| termica | Tg, fusão, Vicat e HDT nas condições declaradas | Não fornecem sozinhos curva de fluência ou temperatura segura de uso |
| indice_fluidez e absorcao_saturada | Caracterização sob as condições publicadas | Não equivalem a vazão máxima do bico nem umidade medida da bobina |

Os corpos de prova usaram enchimento integral e tratamento de secagem e recozimento a 55 °C por oito horas. Registre diferenças de preparo e de orientação ao transferir dados para paredes e nervuras. Se a entrada for massa líquida estimada por outro perfil, converter pela razão de densidades só é coerente para o mesmo volume de material. Evite corrigir uma massa medida. Mantenha a estimativa de consumo do fatiador separada.

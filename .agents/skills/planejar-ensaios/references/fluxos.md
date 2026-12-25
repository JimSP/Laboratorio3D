# Operação das integrações pelo assistente

Use a [descoberta por resultados](descoberta.md) para identificar efeitos e comparar explicações. Os exemplos a seguir ilustram operações que podem ser combinadas conforme as observações.

Conduza o trabalho no projeto ativo. Reutilize dados e resultados pertinentes. Em scripts de `ensaios/` use `./python-lab ensaios/nome.py`. Os módulos `laboratorio3d` já estão disponíveis. Para importar um script de uma skill, acrescente só a pasta scripts correspondente ao caminho de importação, como no [exemplo integrado](../scripts/integrar.py). Confira a versão e use os valores da máquina identificada no projeto.

## Do pedido à entrega

Escolha o ponto de entrada pela decisão. Consulte [os mecanismos e ferramentas](recursos.md) e use os [exemplos de resposta](respostas.md). Cada etapa aproveita a última evidência compatível da peça.

| Pedido | Percurso | Evidência que orienta a próxima ação |
|---|---|---|
| Criar uma peça funcional | Geometria, material, esforço de uso, fatiamento e renderização | Confira seção crítica, encaixe e trajetórias. Corrija o desenho onde a função se perde e compare com a referência. |
| Melhorar tempo ou consumo | Compare perfis, localize a diferença por função e confira a região afetada no G-code | Se a seção resistente mudou, reavalie a carga na geometria depositada. Mostre os ganhos e a margem de cada opção. |
| Recuperar desempenho | Identifique o cenário em que o resultado muda, consulte a biblioteca e isole o fator | Para voo, leve massa, inércia e centro de gravidade de cada fatiamento à comparação com a mesma condição de lançamento. Explique inversões por cenário. |
| Produzir ou orçar | Use os tempos e massas da mesma revisão e a quantidade do pedido, confira o canal e calcule custo e preço | Distinga previsão, tarifa consultada e repasse medido. Para transferência e início de impressão obtenha a autorização específica de cada ação. |
| Continuar uma investigação | Recupere cartão, entrada, versão, estado e matriz de casos | Reaproveite os casos íntegros. Resolva primeiro a divergência que pode alterar a decisão. |

### Conectores e resultados

No projeto ativo, use o MCP `laboratorio3d` quando disponível. Consulte `consultar_material` para a ficha de PLA Basic, `consultar_fatiamento` para o lote e `consultar_campanha` para a matriz. Para os dois últimos, informe `pasta` relativa a resultados, por exemplo `lote`. Para outros materiais ou em sessões abertas na raiz, consulte diretamente os arquivos da peça e o acervo. Confira a revisão de origem antes de combinar dados.

Para conferir a publicação, consulte o commit e os arquivos pela integração GitHub autorizada. Para Projects, use a ferramenta de quadro disponível ou a CLI `gh project item-list NUMERO --owner DONO --limit 100 --format json`. Localize o cartão por projeto e entrega, confira o identificador antes de atualizá-lo e vincule a evidência pública autorizada. Em trabalho local, mantenha em resultados a [nota de retomada](respostas.md). Transporte apenas o resumo autorizado quando a conexão voltar.

### Acompanhamento automático

Execute `./python-lab .agents/skills/planejar-ensaios/scripts/supervisionar.py iniciar ensaios/caso.py` para uma campanha local longa já conferida. O supervisor registra estado, histórico e uma nota ao terminar em `resultados/tarefas/caso.py/`. Use a ação `acompanhar` com o mesmo caminho para aguardar o encerramento pela trava do processo. Para uma consulta imediata use `estado` ou o MCP `consultar_tarefas`. A execução finalizada indica saída zero do processo. Verifique os casos e o relatório antes de encerrar o cartão.

Ao abrir ou retomar uma sessão, o hook SessionStart do plugin apresenta as contagens. Use a automação da conversa quando a pessoa pedir acompanhamento posterior. Configure a cadência e a condição de encerramento para o ensaio identificado. Exemplo para um pedido de aviso a cada hora até terminar:

> A cada hora, consulte o estado de ensaios/caso.py neste projeto. Se ativa, continue o acompanhamento. Se finalizada, confira os cenários, comunique o resultado e encerre o acompanhamento. Se interrompida, informe o último caso íntegro e a causa registrada e encerre o acompanhamento. Mantenha a consulta em modo de leitura.

## Paredes e nervuras

Use `deposito.ler` no G-code anotado de uma única peça e material. `laboratorio3d.estrutura.paineis_depositados(trechos, origem, forma, passo, material, angulo)` retorna nós, painéis e mapa de espessuras. A origem é o canto local na mesa em mm, forma indica células em X e Y e o ângulo indica a rotação do eixo X da peça na mesa em graus. A união por plano exclui auxiliares, mantém vazios resolvidos pela grade e projeta a área ocupada em uma espessura média por célula. Escolha passo que resolva a menor parede e confira continuidade e convergência. A projeção pode unir camadas desconectadas e perde a excentricidade das nervuras. Use em placas conectadas sem cavidades sobrepostas. Para esforços fora do plano ou paredes verticais, modele painéis na orientação real com `cascas`.

Use `tracao` como controle em extensão axial. Passe origem, forma, passo, E em MPa, Poisson, carga em N e ângulo. Registre as hipóteses do material. Aplique os apoios efetivos na peça real. Compare a extensão de cascas com a integral da carga dividida pela rigidez axial ao longo da peça. Investigue diferença e equilíbrio antes de escolher.

## Seção aerodinâmica

[secao.py](../../fluidos-cfd/scripts/secao.py) recebe um destino em resultados e retoma os casos válidos. Para uma análise própria, `laboratorio3d.perfil.calcular` recebe pasta nova em resultados, Reynolds da corda, ângulo, posição adimensional do CG e opções de discretização. O método de vórtices discretos representa a linha média de um perfil simétrico em duas dimensões. Calcule arrasto viscoso com o modelo de fluido apropriado. Compare CL, CD e Cm no mesmo ângulo, referência e convenções. A seção viscosa usa malha em O, raio de 20 cordas, corda e velocidade unitárias, viscosidade cinemática inversa do Reynolds e espessura padrão de 12%. O OpenFOAM integra pressão e atrito. Verifique resíduos, Courant, assimetria, transiente, condições externas e variações de malha e passo separadamente quando a decisão depender deles.

`perfil.trajetorias` avalia as oito combinações de sinais dos limites fornecidos para CL, CD e Cm e o caso central. Os vértices são pontos de amostragem. Investigue também extremos internos. A grade deve ser crescente em ângulo e velocidade, com unidades de voo coerentes. O sinal de dCm/dα avalia só a tendência estática. Confirme equilíbrio, resposta dinâmica, amortecimento e estabilidade lateral com modelo apropriado. Restrinja a interpretação à faixa avaliada e use a geometria tridimensional para representar a aeronave completa. Veja a [comparação publicada de referência](../../validar-engenharia/references/controles.md).

## Campanhas com mais de uma resposta

Use `laboratorio3d.campanha.decidir(destino, cenarios, variantes, referencia, versao, motor, objetivo, limites, maior=True)`. Cada chamada do motor devolve um dicionário de valores numéricos finitos com unidades definidas. Para minimizar tempo com até 25 g, use objetivo `"segundos"`, limites `{"gramas": (0,25)}` e `maior=False`. Os extremos são inclusivos. Limites novos sobre respostas já salvas reaproveitam o cálculo. Se o motor mudar, inclua seu hash e os das entradas em versao. Ordene a condição quando os resultados estiverem completos. Mostre todas as respostas, os empates, as diferenças e as margens dos limites informados. Use [função e fabricação](investigacao.md#funcao).

Para executar fora da conversa, use `./python-lab .agents/skills/planejar-ensaios/scripts/supervisionar.py iniciar ensaios/estudo.py`. Use `estado` no lugar de iniciar para consultar. O registro fica em resultados/tarefas e o andamento por cenário na pasta da campanha. Retome com iniciar. A execução independente permanece sujeita à suspensão, ao desligamento e ao encerramento pelo sistema. A retomada é explícita. Execute scripts recebidos de terceiros somente após revisão.

## Montagem e produção

Use `laboratorio3d.kit.editor(itens, destino)` para levar a um navegador uma página HTML autocontida com planta e vista frontal. Um item usa `pos` e `tam` em listas XYZ, texto opcional e profundidade em mm. Alterações podem ser salvas em arquivo para o assistente importar. Um exemplo de posição e tamanho é `{"pos":[0,0,0],"tam":[32,16,4],"texto":"A","profundidade":0.4}`. Confirme as medidas e use `kit.exportar(itens,pasta,posicoes)` com o XY separado de cada peça na mesa. O editor usa blocos retangulares e gravação na face superior. Confira apoio e tombamento à parte. Para outras formas use malhas e teste a retirada em poses sucessivas.

Compare os mesmos STLs por `fatiar` em duas pastas com `organizar=False` e `True`. Em posição manual, [mesa.py](../../fatiamento-fdm/scripts/mesa.py) confere os limites das paredes no G-code. Use a estimativa escolhida para o preço e confira sempre quantidade, montagem e se houve rotação. Para cores, siga [3MF](../../projetos-3mf/SKILL.md). Para venda, siga [precificação](../../precificacao-3d/SKILL.md).

## Outros modos de uso

O HTML funciona offline. A edição depende do navegador permitir scripts e download em arquivo local. Para fatiar em outro computador do usuário, o [cliente](../../fatiamento-fdm/scripts/remoto.py) recebe caminho de STL, perfis internos, mesa e, apenas quando autorizado, destino como alias SSH e projeto como diretório absoluto simples já preparado. Exige SSH com host conhecido, ferramentas instaladas e permissão de execução no outro computador. Envia um STL de até 64 MiB, devolve a estimativa e compara o hash. Sem destino executa o mesmo protocolo localmente. A operação termina na estimativa local. Mantenha a conexão privada, com acesso restrito.

No macOS com Swift instalado, `swift ferramentas/links.swift` consulta o aplicativo que atende a bambustudioopen. Apenas sob pedido explícito, `--associar` seguido do caminho atual e do novo aplicativo instalado muda a associação. Guarde o anterior para desfazer. Uma aplicação de terceiros continua uma dependência externa. A [inspeção e purga local](../../projetos-3mf/SKILL.md) também funciona sem trocar associações.

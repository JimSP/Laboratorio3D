# Campanhas comparáveis e recuperáveis

Registre em ensaios/ o objetivo e as restrições expressamente pedidas. Separe métricas a maximizar, critérios de elegibilidade e variáveis de diagnóstico. Aplique somente restrições confirmadas. Defina o que significa estabilidade para o sistema estudado.

Para cada caso registre variante, cenário, versão da ferramenta, parâmetros, unidades, entradas e seus hashes, estado da execução, caminho dos resultados e controle de qualidade. Guarde a referência sob as mesmas condições. Para recuperar um lote, confira assinatura de entradas, conclusão do processo, integridade das saídas e validade do caso. Um arquivo existente pode estar incompleto. Preserve o resultado anterior se a entrada mudar.

Uma alteração por vez ajuda a localizar uma falha. Para otimizar fatores que interagem, cruze níveis relevantes e inclua o caso combinado. Em dois fatores, compare o efeito de A em cada nível de B. Se ele mudar, investigue a interação. Veja [NIST, limites de variar um fator por vez](https://www.itl.nist.gov/div898/handbook/pri/section2/pri212.htm).

Compare apenas pares com cenário e definição de métrica coincidentes. Mostre cobertura, casos ausentes, empates, perdas, vitórias e margens. Se o usuário exigir domínio em todos os casos, um cenário faltante impede essa conclusão. Para apontar o segundo colocado, filtre pela elegibilidade declarada antes de ordenar. Mostre as inversões de posição por cenário.

Informe progresso com casos completos, em execução, invalidados e pendentes. Para prever duração, use vazão observada em casos de custo semelhante. Registre o comando de retomada antes de executar em segundo plano. Confirme o processo e a persistência antes de dizer que uma tarefa continua ativa.

<a id="comparacoes"></a>

## Comparações com condições em aberto

Use `laboratorio3d.campanha.decidir` com uma matriz de condições comuns, as variantes e a referência. O motor recebe o mesmo cenário para cada alternativa. Preserve as propriedades próprias de cada variante, incluindo massa e rigidez derivadas da geometria. Declare como critério somente o que foi solicitado. Registre o motivo de cada valor assumido e o que mudou ao variá-lo.

| Pedido | Primeira ação autônoma | O que decide |
|---|---|---|
| Quero mais alcance que o original em toda a faixa de velocidade | Recupere a condição de lançamento do autor. Repita cada velocidade e altura para ambos. Com altura desconhecida, justifique uma faixa de estudo, compare alturas e refine velocidades onde a margem se aproxima de zero. | Menor diferença de alcance da mesma variante nos pares válidos. Mostre vitórias, empates, derrotas, lacunas e sensibilidade. |
| Quero uma prateleira que ceda menos | Recupere o vão e as fixações. Compare as duas versões sob carga unitária com os mesmos apoios. Varie a posição da carga e investigue a região de maior deslocamento. | Curvas de deslocamento por carga e posição, preservando os encaixes. Para atestar uma carga de uso específica, confronte o limite real. |
| A tampa deve fechar na caixa que já tenho | Busque o contorno nos anexos e simule o caminho de fechamento para uma faixa de folgas. | Se duas medidas plausíveis exigirem desenhos incompatíveis, peça a dimensão da caixa que os distingue e mostre onde medir. |

Exemplo de andamento para quem está começando.

> A versão mais leve cedeu menos no centro e mais na borda. Vou testar uma nervura junto à fixação e comparar as duas posições novamente.

Na retomada, recupere o registro de condições e o próximo controle. Reutilize os pares íntegros e avance nos ausentes.

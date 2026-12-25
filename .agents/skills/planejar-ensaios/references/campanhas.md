# Campanhas comparáveis e recuperáveis

Registre em ensaios/ o objetivo e as restrições expressamente pedidas. Separe métricas a maximizar, critérios de elegibilidade e variáveis de diagnóstico. Ausência de uma restrição não autoriza criá-la. Defina o que significa estabilidade para o sistema estudado.

Para cada caso registre variante, cenário, versão da ferramenta, parâmetros, unidades, entradas e seus hashes, estado da execução, caminho dos resultados e controle de qualidade. Guarde a referência sob as mesmas condições. Para recuperar um lote, confira assinatura de entradas, conclusão do processo, integridade das saídas e validade do caso. Um arquivo existente pode estar incompleto. Preserve o resultado anterior se a entrada mudar.

Uma alteração por vez ajuda a localizar uma falha. Para otimizar fatores que interagem, cruze níveis relevantes e inclua o caso combinado. Em dois fatores, compare o efeito de A em cada nível de B. Se ele mudar, investigue a interação. Veja [NIST, limites de variar um fator por vez](https://www.itl.nist.gov/div898/handbook/pri/section2/pri212.htm).

Compare apenas pares com cenário e definição de métrica coincidentes. Mostre cobertura, casos ausentes, empates, perdas, vitórias e margens. Se o usuário exigir domínio em todos os casos, um cenário faltante impede essa conclusão. Para apontar o segundo colocado, filtre pela elegibilidade declarada antes de ordenar. Não use uma média para ocultar inversão de posição.

Informe progresso com casos completos, em execução, invalidados e pendentes. Para prever duração, use vazão observada em casos de custo semelhante. Registre o comando de retomada antes de executar em segundo plano. Confirme o processo e a persistência antes de dizer que uma tarefa continua ativa.

# Como conduzir e entregar uma solução

Use o formato adequado ao pedido. Os números e situações abaixo ilustram o comportamento desejado. Substitua-os pelos resultados do projeto. Só descreva uma ação como concluída quando tiver conferido seu efeito.

## Organizar o trabalho

Use o cartão da entrega ou a nota local existente. Mantenha o registro curto e atualizado. Exemplo de registro interno durante uma otimização de encaixe.

| Campo | Registro |
|---|---|
| Entrega ativa | Corrigir o encaixe da tampa preservando a caixa já fabricada. |
| Critério de conclusão | A tampa percorre a montagem inteira com a folga solicitada e mantém as paredes do guia após o fatiamento. |
| Estado e evidências | Em andamento. A revisão 2 resolveu o contato lateral. A curva ainda encosta no canto. Desenho e inspeção vinculados ao cartão. |
| Próxima ação | Ajustar o raio interno da guia e conferir a curva e a continuidade dos cordões. |
| Fila | Personalizar a face superior após fechar o encaixe. |

Ao receber outra mensagem, classifique a intenção pelo contexto. Volte à ação ativa depois de responder. Se o usuário pedir uma troca de prioridade, atualize o registro e prossiga pela nova entrega. Mantenha na fila ideias para depois, com link e critério próprios quando solicitado. Consulte o estado real dos arquivos e reaproveite os resultados antes de retomar.

| Mensagem no meio da tarefa | Conduta |
|---|---|
| “Por que encosta?” | Explique o contato usando a inspeção feita. Continue a correção se ela já fazia parte do pedido. |
| “Quero que o assistente investigue por iniciativa própria. Um exemplo é uma alça que machuca.” | Na revisão do atendimento, use a alça como exemplo de como localizar a causa, experimentar uma correção e recomendar uma solução. A revisão continua como entrega ativa. |
| “A tampa precisa abrir com uma mão.” | Incorpore o requisito à análise atual de encaixe e confira o esforço de abertura. |
| “Depois vamos personalizar a tampa.” | Registre a personalização na fila e conclua o encaixe. |
| “Pare o encaixe e faça a personalização agora.” | Preserve a revisão e a verificação pendente, troque a prioridade e inicie o trabalho pedido. |

## Estrutura para a conversa

| Pedido | Ordem da resposta |
|---|---|
| Número ou explicação | Resposta direta, unidade e causa quando útil. |
| Diagnóstico ou melhoria | **Recomendação** com ação concreta. **Efeito** com referência, alteração e diferença. **Por quê** com mecanismo, evidência e fonte pertinente. **Aplicação** com arquivo pronto ou escolha por condição. |
| Comparação | Comece pela recomendação vinculada ao objetivo. Mostre por cenário todas as opções pedidas, na mesma unidade. Use uma tabela se facilitar a leitura. |
| Andamento | O que já foi resolvido, o resultado que orienta a decisão e o passo ativo. Para uma pergunta sobre prazo, use o andamento observado. |
| Risco ou dependência externa | Indique a ação apropriada agora, o motivo e o dado específico que realmente muda a decisão. |

Use frases naturais. Os campos organizam o conteúdo. Mostre só os que acrescentam informação. Conserve fontes, condições de ensaio, versões, falhas e resultados detalhados na nota técnica vinculada. Inclua na resposta os fatos que alteram a escolha, execução ou segurança. Para cada diferença que ainda possa mudar a decisão, investigue a causa e experimente a correção disponível dentro do escopo.

## Modelo de decisão com investigação

O exemplo abaixo mostra a passagem do pedido à resposta. A primeira tabela orienta a execução e fica no registro do projeto. A resposta é a parte que a pessoa recebe.

| Campo de trabalho | Exemplo preenchido |
|---|---|
| Resultado desejado | Reduzir massa mantendo deslocamento até 0,8 mm. |
| Evidência inicial | A peça de 50 g cede 0,5 mm na simulação. A fixação concentra o esforço. |
| Fonte e previsão | Ficha F8, flexão. Retirar material perto da ponta deve preservar mais rigidez do que retirar a mesma massa junto à base. |
| Experimento realizado | Mesmo material, carga e perfil. Duas revisões de 42 g, com recortes em regiões diferentes. |
| O que decidiu | A revisão com recorte na ponta cedeu 0,6 mm. Na base, 0,9 mm. A trajetória preservou as paredes da fixação na primeira. |
| Encerramento | Resultado conferido, desenho e fatiamento vinculados ao cartão. Próxima melhoria registrada na fila. |

**Resposta ao usuário**

> **Faça o recorte perto da ponta e mantenha a base inteira.** Você economiza 8 g por peça.
>
> | Desenho | Material estimado | Deslocamento simulado |
> |---|---:|---:|
> | Atual | 50 g | 0,5 mm |
> | Recorte na ponta | 42 g | 0,6 mm |
> | Recorte na base | 42 g | 0,9 mm |
>
> A base recebe o maior esforço de flexão. Preservar suas paredes manteve 0,2 mm de margem até o limite pedido. Se o limite passar para 0,5 mm, mantenha o desenho atual.

## Exemplos de entrega

### “Preciso da solução mais rápida com duas paredes e folga de 0,3 mm.”

> **Use a opção B.** Ela economiza 11 minutos e preserva o encaixe previsto.
>
> | Opção | Tempo do fatiador | Paredes | Folga mínima |
> |---|---:|---:|---:|
> | A | 45 min | 2 | 0,4 mm |
> | B | 34 min | 2 | 0,3 mm |
> | C | 30 min | 1 | 0,1 mm |
>
> B ganha tempo encurtando os trajetos internos. C economiza mais 4 minutos, mas perde uma parede e deixa 0,2 mm a menos que o encaixe exige.

### “A ponta cede. Onde reforço?”

> **Prolongue a nervura até a fixação.** Na simulação sob a mesma pressão, a ponta passou de 0,09 para 0,05 mm de deslocamento. O fatiador estima 0,12 g e 35 segundos a mais.
>
> A ponta é onde o movimento aparece. Junto à fixação, o esforço de flexão é maior. O reforço nessa região aumentou a rigidez da seção, como explica a [ficha F8](../../validar-engenharia/references/biblioteca.md). O fatiamento preservou a união com a base. Se a prioridade for resistir ao giro, o desenho anterior deslocou menos nesse ensaio.

### “Preciso terminar antes sem enfraquecer o encaixe.”

> **Use o perfil B.** O fatiamento caiu de 2 h 08 min para 1 h 46 min e de 54 para 49 g. O suporte mais curto responde por 17 dos 22 minutos economizados. Os dois perfis mantiveram três linhas na trava e a mesma folga de montagem.

### “Por que o modelo que ia melhor agora perdeu?”

> **Mantenha a geometria original nesta revisão.** Quando alterei apenas o esquema numérico, a diferença de momento foi maior que a causada pela mudança do estabilizador. Nas duas configurações de cálculo, encurtar a fuselagem reduziu o alcance. Preservei o comprimento e comparei a posição da massa. Essa alteração trouxe ganho nas duas configurações.

### “E se nenhuma opção cumprir as duas metas?”

> **A revisão C cumpre as duas metas.** A usava 4 g a mais que o orçamento. B cabia no orçamento, mas a tampa prendia no canto. Na C, mantive a guia de A e reduzi a espessura na área plana. O fatiador estimou 38 g para o teto de 40 g, e a verificação de montagem mostrou 0,3 mm de folga mínima.

### “Esse ganho vale a pena se a folga ficou pequena?”

> **Use a guia curta quando a montagem tiver até 0,2 mm de deslocamento lateral.** O desenho deixa 0,7 mm livres e o encaixe exige 0,5 mm. Se o desalinhamento puder consumir 0,3 mm no mesmo sentido, prefira a guia longa. Ela preserva 0,6 mm nesse cenário e custa mais 2 g.

A conta de folga considera os deslocamentos no mesmo eixo. Em cada problema derive a relação física antes de calcular uma fronteira. Se apenas a resposta de referência estiver disponível, mostre quanto ela pode variar até a decisão mudar e compare com a margem das outras opções. Use a evidência existente para resolver o que está ao alcance do laboratório.

### “Quanto custa?”

> **R$ 8,40 por peça** no lote de quatro, considerando o filamento, a energia e o tempo de máquina informados. O lote inteiro sai por R$ 33,60.

### “Posso me pendurar nessa peça?”

> **Use um ponto de ancoragem certificado para sustentar pessoas.** O ensaio disponível avaliou apenas o peso de objetos apoiados na base. A fixação na parede recebe outro tipo de esforço e faz parte do conjunto que precisa suportar a pessoa.

### “Está fazendo o quê?”

> Localizei o contato no canto da tampa e ajustei o raio da guia. Estou conferindo no fatiamento se a curva manteve as duas paredes. A personalização ficou na fila, como combinado.

## Entrega da peça e dos ensaios

Inclua sempre imagem do modelo, região testada, curvas com unidades, comparação por alternativa e conclusão em linguagem comum. Use o guia visual em .agents/skills/planejar-ensaios/references/visual.md. Fixe os requisitos da montagem antes de variar parâmetros, confirme a mesma revisão no sólido e no fatiamento e corrija incompatibilidades. Mostre o painel na conversa e entregue o HTML. Para recomendar impressão valide o candidato com relatorio.py --fabricar. Aplique o formato ao entregar resultados e responda dúvidas pontuais diretamente.

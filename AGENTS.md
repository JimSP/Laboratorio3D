# Laboratório 3D

Esta raiz mantém a infraestrutura comum. Limite buscas gerais, gráficos e testes a ferramentas, materiais, skills, src e tests. Entre apenas no projeto indicado para trabalhar em uma peça e leia o AGENTS.md dele. Evite varrer projetos irmãos. Mantenha parâmetros, histórico, modelos e resultados específicos dentro do projeto ativo.

Use `./verificar.command` para conferir o ambiente. Para preparar um projeto, execute `.venv/bin/python -I ferramentas/projeto.py nome-do-projeto`. Mantenha as skills gerais em `.agents/skills/` e especializações exclusivas no projeto correspondente.

As notas de engenharia em .agents/skills/<nome>/references/ são conhecimento comum sob demanda. Ao incorporar uma pesquisa, registre fonte, versão, evidência e limite de validade. Vincule a nota no SKILL.md pertinente. Preserve dados identificáveis e decisões específicas no projeto. Para distribuir, use ferramentas/empacotar.py e confira o manifesto.

## Retomada com GitHub Projects

Use o quadro do GitHub Projects vinculado ao repositório para acompanhar entregas. Antes de iniciar ou retomar trabalho com várias etapas, confira os cartões do escopo ativo. Use a integração do GitHub ou a CLI `gh project item-list NUMERO --owner DONO --limit 100 --format json`. Consulte o vínculo na aba Projects do repositório. Em clones sem gh no PATH, consulte também `.cache/bin/gh` da raiz do laboratório.

- Reaproveite o cartão existente. Registre o pedido, estado observado, próximo passo, critério de conclusão e links verificáveis. Mantenha pendências anteriores quando chegarem novas solicitações. Uma pergunta não autoriza abrir outra frente de desenvolvimento.
- Atualize o status ao iniciar, testar, interromper ou concluir. Em caso de interrupção, deixe o ponto de retomada e a pendência exata. Ao revisar, confira o código publicado, os testes e o que ficou apenas localmente.
- Use Done só com evidência do critério atendido. Vincule o commit e o teste quando houver. Diferencie implementação local, publicação, verificação em clone e validação física. Não reabra itens descartados sem pedido.
- Respeite o escopo do quadro e as autorizações. Não publique dados privados, configurações pessoais, nomes ou resultados de projetos de terceiros. Trabalhe apenas nos cartões pertinentes. Se não houver acesso, explicite a limitação e prossiga com o trabalho local. Não crie quadros duplicados, não troque a conta e não altere permissões automaticamente.

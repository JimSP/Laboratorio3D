# Controle de versões por peça

1. Entre na pasta ativa. Identifique a raiz local por `.jj` ou `.git`, inclusive arquivos de worktree. Em pasta antiga sem marcador, preserve o conteúdo e use o registro local da entrega. Trate o histórico da infraestrutura separadamente. Para peças novas use o preparador do laboratório, com `--jj` quando solicitado.
2. Com `.jj`, inclusive em repositórios colocados, use `jj status`, `jj diff --stat` e `jj log -r '@ | @-' --limit 2`. Confira bookmarks e descendentes antes de uma operação de histórico autorizada. Respeite a revisão de trabalho e inspecione alterações específicas com `jj diff -- caminho`.
3. Com Git puro use `git status --short --branch`, `git diff --stat`, `git diff --cached --stat` e inspecione os trechos relevantes. Registre as alterações prévias e preserve o que pertence ao usuário. Inclua os arquivos novos relevantes na revisão.
4. Compare desenho, parâmetros, condições e resultados antes e depois. Vincule ao cartão os arquivos de evidência locais e, quando existir, a revisão que os produziu. Antes de qualquer publicação, confira dados pessoais, chaves, perfis de máquina e licenças. Faça commits, mova referências e publique somente no escopo autorizado. Repita a inspeção do estado e dos arquivos alterados.

Exemplo de registro interno — Peça suporte. Git local. Desenho original já editado pela pessoa. Variante em modelos/suporte-b.scad. Condições mantidas em ensaios/carga.py. Comparação em resultados/carga/relatorio.md. Alterações originais preservadas.

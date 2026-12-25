# Usar o laboratório no Codex

Abra a pasta da peça no Codex e descreva o resultado desejado. Por exemplo, “quero que essa trava dobre menos e use menos plástico”. O assistente procura o ensaio anterior, compara alterações de desenho e confere se a trajetória preservou a seção que recebe o esforço.

## Instalação e atualização

Na raiz do clone, peça “prepare o laboratório com o plugin e crie o projeto suporte”. O assistente pode executar a instalação e a verificação em uma chamada.

```bash
./setup.sh --plugin suporte
```

O nome do projeto é opcional. Esse modo registra o catálogo local no perfil Codex e instala o plugin. O instalador reaproveita instalações compatíveis e preserva catálogos em uso por outra cópia. A versão do plugin acompanha seu manifesto. Atualize a versão ao publicar alterações nos arquivos distribuídos dentro do plugin. Para usar apenas o ambiente do repositório, mantenha o comando habitual `./setup.sh suporte`.

Em uma instalação já preparada, o assistente pode executar `.venv/bin/python -I ferramentas/integracao_codex.py` para instalar a extensão, e `.venv/bin/python -I ferramentas/projeto.py suporte` para preparar ou atualizar somente a peça indicada. O preparo reconhece sete versões oficiais do modelo anterior. Arquivos personalizados ficam intactos. Uma configuração MCP personalizada tem prioridade. Quando o instalador identificar esse caso, incorpore o servidor à configuração existente com a autorização da pessoa.

Abra uma nova sessão em `projetos/suporte`. Revise o projeto antes de confiar nele. Em `/hooks`, confira a origem e o comando de SessionStart e aprove a definição para ativar a retomada automática. O Codex exige revisão individual por versão do hook. A conta, a confiança e a conexão com o GitHub ficam sob controle de cada pessoa.

## O que é compartilhado

- O [AGENTS.md](../AGENTS.md) centraliza a conduta. O [modelo local](../ferramentas/projeto.md) mantém o contexto da peça e aponta para a raiz inclusive em pacotes extraídos fora do Git.
- As dez [skills técnicas](../.agents/skills) ficam disponíveis por vínculo local. O [plugin](../plugins/laboratorio3d/skills/conduzir-laboratorio/SKILL.md) acrescenta uma skill de coordenação e um hook. O clone fornece motores e referências. Mantenha a pasta do clone no caminho cadastrado.
- A [sequência de investigação](../.agents/skills/planejar-ensaios/references/fluxos.md) liga o pedido às operações e aos critérios de decisão. O [guia de resposta](../.agents/skills/planejar-ensaios/references/respostas.md) contém exemplos de continuidade e recomendações.
- O preparo gera no projeto uma configuração local de MCP com o caminho absoluto do servidor. Isso também funciona na CLI em que a variável do diretório do plugin permanece literal nos argumentos. Reprepare a peça depois de mover o clone. A configuração personalizada permanece sob gestão do dono.
- A integração GitHub consulta arquivos e revisões. Para Projects use as operações disponíveis na sessão ou a CLI autenticada. A alternativa local mantém o andamento no diretório de resultados da peça. O clone público usa o quadro e as credenciais do próprio usuário.

## Consultas e execução

O [servidor MCP](../plugins/laboratorio3d/laboratorio.py) usa entrada e saída padrão. As quatro consultas leem arquivos locais. Abra a sessão na pasta da peça para dar acesso aos dados correspondentes.

| Peça ao assistente | Operação | Evidência |
|---|---|---|
| Qual ficha usamos? | consultar_material | PLA Basic, direção, propriedades, versão e fonte |
| Em que ponto parou? | consultar_tarefas | Estado registrado e trava do processo |
| Compare as opções do lote | consultar_fatiamento | Objetivo, limites, casos, tempos, consumo e falhas |
| Quais cenários faltam? | consultar_campanha | Cobertura e diferenças, decisão quando disponível |

O [supervisor](../.agents/skills/planejar-ensaios/scripts/supervisionar.py) mantém uma trava por ensaio e gera a nota de conclusão automaticamente. A ação acompanhar espera a liberação dessa trava. O hook entrega contagens de tarefas na abertura ou retomada do projeto. Para avisos agendados use o modelo de acompanhamento dos fluxos quando houver pedido de horário ou frequência. O cálculo local precisa da estação em funcionamento.

## Conferência

Os [testes de integração](../tests/test_codex.py) instalam o plugin duas vezes em perfil temporário, verificam a descoberta no app-server, exercitam uma consulta MCP pelo Codex, verificam os limites de leitura e reproduzem encerramento e interrupção. Para repetir especificamente essa conferência, rode `.venv/bin/python -I -m pytest -q tests/test_codex.py` na raiz. O perfil de teste confia apenas na pasta descartável. A definição do hook é descoberta pelo Codex e seu comando é testado separadamente.

## Evidência desta versão no macOS

Na instalação isolada e na segunda execução do setup, os 58 testes passaram. A segunda execução preservou o conteúdo e as datas dos metadados dos pacotes Python, do script instalado do plugin, da configuração gerada, das instruções personalizadas e do resultado de controle. Ambas reutilizaram a imagem existente do OpenFOAM. O teste de migração usou cópias dos sete modelos publicados de fc0c92f até e2ea455.

O app-server identificou as dez especialidades, a skill de coordenação e o hook. A consulta MCP pelo Codex retornou a ficha de PLA Basic. As consultas de campanha e fatiamento foram confrontadas com arquivos de controle pelo protocolo local. O acompanhamento reconheceu uma execução concluída, um processo que terminou com código 7 e um registro ativo cuja trava já havia sido liberada.

Documentação oficial de [instruções](https://developers.openai.com/codex/guides/agents-md/), [skills](https://developers.openai.com/codex/skills/), [plugins](https://developers.openai.com/codex/plugins/build/), [MCP](https://developers.openai.com/codex/mcp/), [hooks](https://developers.openai.com/codex/hooks/) e [tarefas agendadas](https://developers.openai.com/codex/app/automations).

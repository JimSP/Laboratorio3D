---
name: contexto-tecnico
description: Localizar implementação e dependências, conferir APIs e resumir evidências de engenharia ao investigar falhas, alterar scripts ou retomar uma campanha no Laboratório 3D.
---

# Contexto técnico sob demanda

Comece pelo resultado que precisa verificar. Recupere a entrega pelo resumo de $gerir-projetos. Na raiz do clone carregue `source ferramentas/ambiente.sh && caminhos_lab "$PWD"`. Na pasta da peça use `source ../../ferramentas/ambiente.sh && caminhos_lab "$(cd ../.. && pwd -P)"`. Localize as ferramentas com `command -v rg rtk graphify`.

| Necessidade | Ação inicial | Quando aprofundar |
|---|---|---|
| Símbolo, mensagem de erro | `rg -n -F 'is_volume' .agents/skills/geometria-3d/scripts` ou `grep -rnF` no diretório específico | Abra a função e o teste que exercita o ramo encontrado. |
| Relações entre componentes comuns | Na raiz compartilhada use `graphify query 'configurar projeto' --budget 500`. Para gerar ou renovar o índice de código use `graphify update .` na raiz com .graphifyignore conferido. | Confira os caminhos no código atual. Mantenha índices restritos à infraestrutura comum. Para código da peça pesquise diretamente em ensaios ou modelos. |
| Alterações locais | `rtk jj status` com Jujutsu ou `rtk git status` com Git. Examine o diff específico pelo sistema ativo. | Para dados estruturados, valores exatos, saídas truncadas ou erros, confira o original local. Use `rtk proxy` se a filtragem automática impedir a leitura. |
| API de biblioteca | Descubra a versão instalada pelo Python do projeto. Consulte Context7 uma vez por dúvida, resolvendo o ID oficial e buscando a operação e a versão. Envie somente nomes públicos e questões genéricas. | Compare o trecho oficial com assinatura, documentação e teste local. Quando faltar o conector ou houver divergência, use a documentação oficial e a versão instalada. |
| Registro longo | Preserve o arquivo integral em resultados. Leia os campos pertinentes pelo MCP local ou recorte por cenário e condição. | Consulte o trecho original que embasa a decisão. Guarde unidades, falhas, extremos e diferenças por cenário. |

Exemplo para decidir se o volume é utilizável. Consulte a operação is_volume de /mikedh/trimesh e execute no projeto:

```bash
./python-lab -c 'import trimesh as t, inspect; print(t.__version__); print(inspect.getsource(t.Trimesh.is_volume.fget))'
```

Para retomar, guarde objetivo, decisão, evidência com caminho e próxima ação. Exemplo de resumo interno — “Calcular volume. A malha está fechada, mas tem orientação inconsistente. Fonte em resultados/inspecao.json. Corrigir orientação numa cópia e conferir dimensões e volume.” Preserve as instruções originais e comunique ao usuário o efeito na peça em linguagem cotidiana.

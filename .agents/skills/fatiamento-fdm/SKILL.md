---
name: fatiamento-fdm
description: Fatiar localmente, comparar perfis e G-code, estimar tempo, consumo e distribuição de massa ou verificar pontes, suportes, purga e trajetórias de extrusão.
---

# Fatiamento FDM

Escolha máquina, bico, placa, material, processo e orientação conforme o projeto. Para estimar STLs em mm com perfis de fábrica BBL, use este exemplo de sintaxe com os nomes adequados ao caso

```sh
./python-lab .agents/skills/fatiamento-fdm/scripts/fatiar.py modelos/peca.stl resultados/fatia-01 \
  --maquina 'Bambu Lab A2L 0.4 nozzle' --processo '0.20mm Standard @BBL A2L' \
  --filamento 'Bambu PLA Basic @BBL A2L 0.4 nozzle' --mesa 'Textured PEI Plate'
```

Para kits passe todos os STLs antes do destino. A lista pode repetir o mesmo STL para múltiplas unidades. Confira a quantidade de objetos e mesas. Para usar um perfil exportado, substitua o nome na opção correspondente por um caminho JSON em dados/ do projeto. A herança pode referenciar perfis de fábrica BBL. Confira os parâmetros salvos e o G-code resultante. Um perfil pessoal ausente não deve ser substituído silenciosamente pelo padrão.

O script usa diretório de configuração temporário. Guarda perfis resolvidos, cópia da entrada, log, saída e estimativa.json. Identifique versão, tempos, massa total, avisos e escopo. Para 3MF com modificadores, consulte $projetos-3mf, preserve as configurações exportadas pelo usuário e confira no Studio se foram aplicadas. O exemplo com perfis de fábrica não inclui essas alterações.

Para divergências de consumo, confira a troca entre enchimento sólido e esparso e compare distâncias extrudadas por função. Em vãos examine as duas ancoragens, o sentido das linhas, o comprimento livre e as camadas vizinhas. Diferencie caminho geométrico de evidência de deposição física. Para centro de massa, exclua extrusões fora da peça, considere retrações, modos de extrusão e transformação da mesa.

Para investigar tempos, consumo, pontes, centro de massa ou alterações inesperadas de enchimento, consulte [Auditoria de trajetórias](references/trajetorias.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F3). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

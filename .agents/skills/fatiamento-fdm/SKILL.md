---
name: fatiamento-fdm
description: Comparar processos, fabricação, suportes, canais, massa, equilíbrio, inércia, custo de tempo e consumo. Examinar trajetórias G-code, G-code 3MF e lotes no Bambu Studio.
---

# Fatiamento FDM

Identifique a consequência do caminho do bico. Em `scripts/deposito.py`, use `ler` e `propriedades` para extrusão de um material, confira o referencial e separe suportes e demais auxiliares. Para equilíbrio e aceleração, leve o centro de gravidade e o tensor em g·mm² ao eixo de uso, inclua as outras massas e compare sob a mesma ação. Em movimento, confira também o percurso com $geometria-3d.

Para vãos e canais use `pontes` e `passagem`. Para rigidez leve a seção efetiva a $estruturas-fem. Para lotes confira a mesa e leve os totais de produção e unidades vendáveis a $precificacao-3d. Registre **revisão → trecho e camada → função afetada → diferença medida**.

Para escolher uma comparação consulte o [guia de ferramentas](../planejar-ensaios/references/ferramentas.md) e as fichas M03 da biblioteca local.

Ao projetar ou otimizar uma peça funcional, consulte [da perda de função à alteração de geometria](../geometria-3d/references/mecanica.md). Relacione o campo mecânico à seção crítica, à orientação do material e à trajetória real antes de recomendar o redesenho.

Para localizar limites, falhas e causas e testar correções, aplique o [ciclo de análise e redesenho](../planejar-ensaios/references/investigacao.md#funcao). Compare todas as alternativas com seus efeitos no uso e na fabricação. Aproveite os casos existentes e execute apenas as comparações que faltarem para fundamentar a proposta.

Para uma pergunta de tempo ou consumo, entregue a medida pedida na primeira frase com a quantidade correspondente. Inclua etapas e parcelas apenas quando constarem dos dados. Para comparar, mostre todas as alternativas na tabela, identifique o caminho que mudou e termine com a diferença que justifica a proposta. Use os [exemplos de decisão](../planejar-ensaios/references/respostas.md). Mantenha o JSON e os registros técnicos internos. Se faltar o modelo da impressora e o pedido for sobre uma peça real, interrompa antes de escolher um perfil e pergunte qual nome aparece na impressora. Confirme a máquina real no projeto. Para quem ainda está escolhendo a impressora, ofereça uma comparação de referência identificada como tal. Identifique a procedência de cada perfil.

Escolha máquina, bico, placa, material, processo e orientação conforme o projeto. Para estimar STLs em mm com perfis de fábrica BBL, use este exemplo de sintaxe com os nomes adequados ao caso

```sh
./python-lab .agents/skills/fatiamento-fdm/scripts/fatiar.py modelos/peca.stl resultados/fatia-01 \
  --maquina 'Bambu Lab A2L 0.4 nozzle' --processo '0.20mm Standard @BBL A2L' \
  --filamento 'Bambu PLA Basic @BBL A2L 0.4 nozzle' --mesa 'Textured PEI Plate'
```

Para kits passe todos os STLs antes do destino. A lista pode repetir o mesmo STL para múltiplas unidades. Confira a quantidade de objetos e mesas. Para usar um perfil exportado, substitua o nome na opção correspondente por um caminho JSON em dados/ do projeto. A herança pode referenciar perfis de fábrica BBL. Confira os parâmetros salvos e o G-code resultante. Se faltar um perfil pessoal, recupere a configuração solicitada ou obtenha a escolha da pessoa antes de substituí-lo.

O script usa diretório de configuração temporário. Guarda perfis resolvidos, cópia da entrada, log, saída e estimativa.json. Identifique versão, tempos, massa total, avisos e escopo. Para 3MF com modificadores, consulte $projetos-3mf, preserve as configurações exportadas pelo usuário e confira no Studio se foram aplicadas. O exemplo utiliza os perfis de fábrica originais.

Para divergências de consumo, confira a troca entre enchimento sólido e esparso e compare distâncias extrudadas por função. Em vãos examine as duas ancoragens, o sentido das linhas, o comprimento livre e as camadas vizinhas. Diferencie caminho geométrico de evidência de deposição física. Para centro de massa, exclua extrusões fora da peça, considere retrações, modos de extrusão e transformação da mesa.

Para investigar tempos, consumo, pontes, centro de massa ou alterações inesperadas de enchimento, consulte [Auditoria de trajetórias](references/trajetorias.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F3). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

## Comparação de trajetórias

```sh
./python-lab .agents/skills/fatiamento-fdm/scripts/comparar.py modelos/peca.stl resultados/lote \
  --maquina 'Bambu Lab A2L 0.4 nozzle' --filamento 'Bambu PLA Basic @BBL A2L 0.4 nozzle' \
  --mesa 'Textured PEI Plate' --processo '0.16mm Standard @BBL A2L' \
  --processo '0.20mm Standard @BBL A2L' --objetivo tempo
```

Repita --processo com nomes ou JSON em dados/. Fixe a geometria, a orientação do STL, a mesa, o material e a máquina. Para investigar uma causa, derive perfis alterando apenas o parâmetro de interesse. A comparação de perfis completos inclui todas as diferenças entre eles.

Escolha tempo, consumo ou deslocamento. Aplique --max-gramas, --max-segundos e --sem-suporte apenas quando solicitados. O filtro de suporte usa o que foi detectado no resultado. Confira avisos, pontes, qualidade e resistência antes de selecionar uma variante. O menor valor é limitado aos processos elegíveis efetivamente testados.

O arquivo comparacao.json registra estimativas totais do Studio, tempos por função, distância 3D com e sem extrusão e limpeza. A medição começa na primeira função de impressão e exclui Custom e blocos opcionais. Usa G0/G1 e arcos XY G2/G3 com centro I/J em milímetros. Calcule a massa pelo volume efetivamente extrudado e pela densidade pertinente. Obtenha o tempo com aceleração no planejador do fatiador.

Repita o comando para retomar. Cada caso concluído tem sua pasta identificada pelas entradas, binário e rotina de fatiamento. O programa verifica o manifesto antes de reutilizar o resultado. O resumo do lote reflete a última consulta. Preserve uma cópia para comparar decisões anteriores. Uma falha ou falta de candidato produz código de saída diferente de zero. Resultados parciais exigem revisão. Encaminhe o caminho estimativa do caso escolhido a $precificacao-3d.

## Da trajetória à função

Use [deposito.py](scripts/deposito.py) para inspecionar o G-code anotado do Bambu Studio de uma peça e um material. Informe o caminho, `--diametro` em mm e `--densidade` em g/cm³ do perfil efetivo. Confira a massa contra a parcela da peça no fatiamento. A integração de cordões lineares fornece massa, centro e tensor de inércia. Para converter eixos, passe `--matriz` com a transformação rígida 4×4 da mesa para a peça em JSON. Confira rótulos de purga, suporte e adesão. Identifique trechos sem classificação antes de usar os números.

Para uma ponte, examine contato nas duas extremidades de cada segmento e o vão livre. Para um canal reto, informe `--eixo X`, Y ou Z e `--canal x y z X Y Z` com cantos mínimo e máximo do prisma em mm na mesa. Inspecione a projeção dos cordões ao longo de todo o percurso, inclusive suportes. Para prever perda de pressão ou queda do cordão quente, complemente a verificação de passagem com a análise física correspondente. Verifique o fechamento no caminho real e consulte F3.

Para kits, use [producao.py](scripts/producao.py) com cada STL de um kit na ordem desejada, repetindo itens conforme a composição, seguido de destino novo em resultados, `--kits` e os mesmos quatro parâmetros de máquina, processo, filamento e mesa do fatiamento. Com `--custos` e, se aplicável, `--lucro` ou `--preco`, apresente a ficha local `producao.html` com orçamento por kit. O mapa usa retângulos externos. Confira orientação e interferência no modelo.

Para integrar cálculos e fabricação, consulte [operações e limites](../planejar-ensaios/references/fluxos.md).

Para uma consulta pontual, finalize na própria frase com o total pedido. Por exemplo, “O fatiador estima **37 minutos para as duas peças juntas**.”

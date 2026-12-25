---
name: projetos-3mf
description: Examinar projetos 3MF do Bambu Studio ou MakerWorld, placas, perfis, cores, AMS e matriz de purga. Aplicar a ferramenta Purga 50 em cópia local quando solicitada. Para STLs avulsos ou kits use fatiamento-fdm.
---

# Projetos 3MF e AMS

A partir da pasta do projeto, inspecione o arquivo entregue. A leitura é local e não executa comandos embutidos.

```sh
./python-lab .agents/skills/projetos-3mf/scripts/projeto.py dados/brutos/entrada.3mf
```

Diferencie a paleta declarada no arquivo dos carretéis presentes no AMS. Use uma leitura autorizada do Studio para confirmar a impressora, os slots e o estado da máquina. Se indisponível, registre a limitação. Preserve o perfil e os modificadores existentes. Para dimensões e posições use $geometria-3d. Não use uma malha achatada para reproduzir a impressão multicolorida.

Apenas quando solicitada a matriz de 50 mm³, use a opção abaixo para um projeto editável de PLA. Confira a matriz original antes. Identifique se a troca específica da A2L é compatível. Uma matriz personalizada por par não equivale ao ajuste uniforme.

```sh
./python-lab .agents/skills/projetos-3mf/scripts/projeto.py dados/brutos/entrada.3mf --purga-50 resultados/revisao/ajustada.3mf
```

O ajuste da macro só ocorre com a versão reconhecida da A2L, bico de 0,4 mm e dois a quatro PLAs. Preserve macros desconhecidas. A matriz no arquivo, o G-code produzido e o resultado físico são evidências diferentes. No Studio confira a mesa, o mapeamento de cores, torre, retração e volumes por transição. Nos comandos M620.10 da mesma troca não some A0 com A1. Não abra, envie, reenvie, inicie ou interrompa uma impressão por conta de uma inspeção.

Antes de adaptar um arquivo de terceiros, consulte [Matriz, macro e consumo](references/purga.md).

## Limites de operação

A inspeção local abre o arquivo sem precisar de conta ou impressora. Para verificar carretéis reais use o Bambu Studio com o equipamento pareado, acesso de rede e sessão ou modo local compatível. Confira o equipamento selecionado e a hora da leitura. Não deduza o estado do dispositivo pela paleta do arquivo. Para transferir, confira a versão fatiada, mesa, perfil, material e destino autorizados. Se a pessoa vai iniciar pelo painel, use somente uma operação de transferência que preserve esse controle. Caso ela esteja indisponível, entregue o arquivo local. Iniciar fabricação exige autorização própria. Não exponha códigos de pareamento, IPs ou tokens.

Para duas a quatro cores de um mesmo PLA, [cores.py](scripts/cores.py) recebe em `gerar` a lista de STLs, destino novo em resultados, perfis, mesa, cores hexadecimais em maiúsculas, índices por objeto a partir de 1 e matriz opcional em mm³ por transição, em ordem de linha. Use dados de calibração do projeto quando existentes. Sem matriz, mantenha os valores calculados pelo Studio. O aplicativo deve conseguir exportar 3MF com acesso gráfico. Verifique elementos, cores, perfil e matriz após reabrir. Não use a versão mínima sem geometria.

Para conferir slots com autorização, abra Dispositivo e Estado no Studio pareado. Leia o material e a cor por slot, sem sincronizar o projeto aberto. Não estime códigos hexadecimais por uma captura. Com dados exatos, `mapear(arquivo,slots)` exige correspondência única por cor e tipo. Quando houver somente informação visual, diga quais correspondências são aproximadas. Antes de qualquer envio autorizado, confira o arquivo fatiado, a máquina selecionada e a função de apenas enviar no menu do Studio. Não escolha o comando de imprimir quando o pedido for transferir. Registre o retorno do aplicativo e preserve o controle de início do usuário.

---
name: fluidos-cfd
description: Investigar escoamento de líquidos ou gases, atraso no enchimento, pressão, vazão, viscosidade, recirculação, turbulência e forças internas ou externas. Preparar e conferir malhas e análises OpenFOAM permanentes ou transientes.
---

# Dinâmica dos fluidos

Parta do que é imposto e do que responde. Identifique o fluido, densidade, temperatura, lei de viscosidade e fronteiras. Para fluido newtoniano, converta viscosidade dinâmica em cinemática por ν = μ/ρ. Separe perda de carga, obstrução geométrica, atrito, recirculação e aceleração.

| Evidência de uso | Comparação decisiva |
|---|---|
| Enche devagar, distribui mal ou exige muita pressão | Com pressão fixa, compare vazão e tempo por volume. Com vazão fixa, compare pressão requerida. Para tubo circular reto em regime laminar desenvolvido, confira Poiseuille e Reynolds antes de ampliar a simulação. |
| O efeito muda com o tempo ou a velocidade | Compare regime permanente e evolução temporal quando pertinentes. Confira balanço de massa, extremos, sensibilidade à malha e ao passo. Valide o tratamento de turbulência ou transição para o regime investigado. |
| Uma superfície recebe carga ou tende a girar | Integre pressão e tração viscosa. Transfira o campo a $estruturas-fem ou os momentos ao eixo real usando a massa de $fatiamento-fdm. |

Inspecione a seção fabricável quando a passagem for impressa. Use `fluidos.rodar` para casos preparados. Os geradores de perfil e aeronave são laminares e atendem a uma aplicação particular. Para outra geometria configure o domínio e as condições em cópia do projeto. Entregue **grandeza imposta → resposta e unidade → perda localizada → alteração comparada**.

Para escolher uma comparação consulte o [guia de ferramentas](../planejar-ensaios/references/ferramentas.md) e as fichas M05 da biblioteca local.

Para localizar limites, falhas e causas e testar correções, aplique o [ciclo de análise e redesenho](../planejar-ensaios/references/investigacao.md#funcao). Compare todas as alternativas com seus efeitos no uso e na fabricação. Aproveite os casos existentes e execute apenas as comparações que faltarem para fundamentar a proposta. Para aeronaves completas, use o [fluxo tridimensional](references/aeronave.md) com geometria, forças, momento, propriedades da peça e trajetória.

Parta de um caso local com geometria em metros, fluido, regime, eixos, área e comprimento de referência declarados. Estime os números adimensionais pertinentes. Justifique o solver, o tratamento de parede, a transição e as condições de contorno para a faixa investigada.

Para lotes, execute o coordenador localmente com ./python-lab e use subprocess.run para chamar o Docker por caso. NumPy, SciPy e a leitura dos resultados ficam no host. O contêiner fornece as ferramentas do OpenFOAM. Reutilize a imagem disponível. Para cada execução monte somente a cópia de trabalho do caso. Exemplo para verificar uma malha já gerada

```sh
docker run --rm --pull=never --network none --user "$(id -u):$(id -g)" \
  -v "$PWD/resultados/caso:/case" laboratorio3d-openfoam:bookworm checkMesh
```

Registre o ID da imagem, comandos, logs, balanço de massa e evolução da grandeza de interesse. Verifique qualidade e resolução local, distância às fronteiras e sensibilidade ao passo de tempo. Para estimar ordem de convergência, compare ao menos três resoluções sistemáticas e confira se a sequência permite a estimativa. Trate mudança de regime ou inversão da classificação como pendência de verificação.

Entregue valores com referências e faixa de validade. Para converter forças em movimento, explicite o modelo dinâmico e suas condições iniciais. O teste de cavidade do laboratório verifica a execução do solver.

Antes de definir a malha, classificar candidatos ou explicar diferenças entre solvers, consulte [Malha e convergência](references/malha-e-convergencia.md).

Para aeronaves, trajetória ou estabilidade de voo, consulte [Equilíbrio, estabilidade e lançamento](references/voo.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (N1 a N3 e A1 a A8). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

Em [scripts do projeto](../planejar-ensaios/references/recursos.md), use `laboratorio3d.fluidos.rodar(pasta, comandos, timeout)` com uma cópia local confiável do caso em resultados e uma lista de listas de argumentos OpenFOAM. Confira checkMesh, resíduos e histórico das forças. Use `integrar(centros_m, vetores_area_m2, pressao_pa, referencia_m, cisalhamento_pa)` com normais para fora do sólido. Converta pressão cinemática em Pa quando aplicável. Declare se o cisalhamento ficou ausente.

Para movimento longitudinal, use `laboratorio3d.voo.polar` com velocidades, ângulos em graus e grade de CL, CD e Cm referidos ao CG. Passe a tabela a `simular` com massa, inércia de arfagem, geometria, condições iniciais, derivadas de taxa justificadas e passo em SI conforme a assinatura. Examine toda a trajetória, variação do passo e domínio da polar. Ar parado, movimento plano e contato pela altura de referência limitam a previsão. Verifique estabilidade lateral separadamente.

Para integrar cálculos e fabricação, consulte [operações e limites](../planejar-ensaios/references/fluxos.md).

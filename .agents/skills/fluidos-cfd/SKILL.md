---
name: fluidos-cfd
description: Simular escoamento interno ou externo, pressão, vazão e forças aerodinâmicas, investigar malha, domínio e convergência no OpenFOAM.
---

# Dinâmica dos fluidos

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

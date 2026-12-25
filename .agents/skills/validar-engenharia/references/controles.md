# Controles com solução conhecida

Execute [convergencia.py](../scripts/convergencia.py) com uma pasta nova em resultados quando for necessário verificar os motores. Use a imagem local do OpenFOAM e o OpenSees instalados. Reaproveite resultados íntegros com as mesmas versões.

No canal periódico de altura 1 m, paredes imóveis e viscosidade cinemática 0,1 m²/s, a difusão da velocidade inicial sen(πy) dá amplitude exp(−0,1π²t). Em t = 1 s compare a amplitude calculada. Refine o espaço com 8, 16 e 32 células e 256 passos. Refine o tempo com 8, 16 e 32 passos e 64 células. Na barra axial de 100 mm, área 10 mm², módulo 2580 MPa e carga distribuída 10x/L N/mm, compare a ponta com 10L²/(3EA) usando 4, 8 e 16 elementos.

| Controle executado no Mac | Ordem observada | Erro fino frente à solução | GCI fino |
|---|---:|---:|---:|
| Espaço no OpenFOAM | 2,002 | 0,2691% | 0,0985% |
| Tempo no OpenFOAM | 0,947 | 1,5221% | 1,9447% |
| Barra no OpenSees | 2,000 | 0,1953% | 0,2437% |

Para refinamento de razão 2 e diferenças monotônicas decrescentes, use o logaritmo de base 2 da razão das diferenças sucessivas. O GCI usa fator 1,25 sobre a diferença relativa fina dividida por 2 elevada à ordem menos 1. Veja [NASA Glenn](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html) e N1–N3 na [biblioteca](biblioteca.md). A aplicação ao passo temporal é análoga. O GCI espacial ficou abaixo do erro total. O passo fixo também contribui. Não use o GCI como limite garantido nem transfira estes erros a outro caso. Verifique discretização, modelo físico e observáveis do problema concreto.

## Perfil simétrico de baixa velocidade

Mak, Marquet e Lesshafft, [Resolvent Analysis for Aerofoil Response to Optimal Gust](https://hermanmak.com/assets/FIV2024.pdf), seção 4 e figura 2. O controle é o arrasto estacionário de uma seção NACA 0012 rígida a Reynolds 1000 e incidência nula. A figura indica cerca de 0,11957 a 0,11958. É uma referência numérica independente, com malha e domínio diferentes.

O [caso de controle](../../fluidos-cfd/scripts/secao.py) no Mac obteve CD de 0,12024 com 96 × 40 células, passo 0,005 e tempo 8. Com 128 × 52, passo 0,004 e tempo 10 obteve 0,11992, cerca de 0,29% acima de 0,11957. A deriva da última janela no caso fino foi de 0,000082 em CD. Os três parâmetros mudaram juntos. Isto não estabelece convergência isolada de cada parâmetro.

Para Reynolds 900 e 1100 foram calculadas incidências de −4°, 0° e +4°. A 900 e +4° o método de vórtices da linha média deu CL 0,438 e o viscoso 0,206. Não use o primeiro para estimar arrasto viscoso. A grade foi propagada em dois cenários sintéticos curtos com CG a 31% da corda e derivadas de taxa nulas. O momento não foi restaurador nos dois cenários. A deriva das janelas foi usada apenas para sensibilidade. O controle não qualifica voo tridimensional nem o desempenho de um planador impresso.

## Integração com o uso

Para aeronave completa consulte [reprodução tridimensional](../../fluidos-cfd/references/aeronave.md). Para uma peça carregada use [mecanismo, propriedades e carga](../../estruturas-fem/references/pecas-fdm.md). Confira a [mesma revisão na fabricação e na análise](../../planejar-ensaios/references/investigacao.md#funcao). A repetição de um histórico mede fidelidade ao procedimento anterior. Qualificação experimental exige dados independentes na faixa relevante.

# Controles com solução conhecida

Execute [convergencia.py](../scripts/convergencia.py) com uma pasta nova em resultados quando for necessário verificar os motores. Use a imagem local do OpenFOAM e o OpenSees instalados. Reaproveite resultados íntegros com as mesmas versões.

No canal periódico de altura 1 m, paredes imóveis e viscosidade cinemática 0,1 m²/s, a difusão da velocidade inicial sen(πy) dá amplitude exp(−0,1π²t). Em t = 1 s compare a amplitude calculada. Refine o espaço com 8, 16 e 32 células e 256 passos. Refine o tempo com 8, 16 e 32 passos e 64 células. Na barra axial de 100 mm, área 10 mm², módulo 2580 MPa e carga distribuída 10x/L N/mm, compare a ponta com 10L²/(3EA) usando 4, 8 e 16 elementos.

| Controle executado no Mac | Ordem observada | Erro fino frente à solução | GCI fino |
|---|---:|---:|---:|
| Espaço no OpenFOAM | 2,002 | 0,2691% | 0,0985% |
| Tempo no OpenFOAM | 0,947 | 1,5221% | 1,9447% |
| Barra no OpenSees | 2,000 | 0,1953% | 0,2437% |

Para refinamento de razão 2 e diferenças monotônicas decrescentes, use o logaritmo de base 2 da razão das diferenças sucessivas. O GCI usa fator 1,25 sobre a diferença relativa fina dividida por 2 elevada à ordem menos 1. Veja [NASA Glenn](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html) e N1–N3 na [biblioteca](biblioteca.md). A aplicação ao passo temporal é análoga. O GCI espacial ficou abaixo do erro total. O passo fixo também contribui. Não use o GCI como limite garantido nem transfira estes erros a outro caso. Verifique discretização, modelo físico e observáveis do problema concreto.

# Como reutilizar uma pesquisa

Para cada afirmação, identifique se vem de ficha do fabricante, ensaio publicado, medição própria, simulação, inspeção de código ou hipótese. Registre a fonte, seção, revisão, grandeza, unidade, domínio de validade e o que a fonte não sustenta. Mantenha modelos, imagens pessoais, históricos de máquina e classificações dentro do projeto.

Para extrair dados de PDF em um script de ensaio use PyMuPDF, disponível como pymupdf. Confira página impressa versus índice de página, escala, eixos, unidades e legenda. Se o gráfico for vetorial, verifique os objetos de page.get_drawings() contra pontos conhecidos. Guarde hashes do original e a transformação aplicada. Dê preferência aos dados tabulados. Não distribua cópias dos artigos sem autorização.

Separe erro de discretização, incerteza dos parâmetros e inadequação do modelo. Para y = f(x), na aproximação linear local use u²(y) ≈ J Σ Jᵀ com a matriz de covariância dos parâmetros. Em comparações pareadas inclua a dependência comum. O símbolo ± de uma ficha pode não indicar desvio padrão nem intervalo de confiança. Não invente uma distribuição. Consulte [NIST TN 1297, apêndice A](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty).

Verifique resultados contra soluções analíticas ou problemas de referência. Quando as medições independentes não existirem, declare a faixa verificada e o que continua sendo previsão. Compare separadamente sensibilidade a parâmetros e evidência experimental. Veja [NASA, avaliação de validação](https://www.grc.nasa.gov/www/wind/valid/tutorial/valassess.html).

Ao encerrar uma pesquisa solicitada, preserve o registro técnico em ensaios/ do projeto. Se uma conclusão for reutilizável e a manutenção da biblioteca estiver no escopo, atualize o tópico correspondente em references/ da skill comum e seu link em SKILL.md. Registre resultados negativos e revisões que invalidaram conclusões antigas.

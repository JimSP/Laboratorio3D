# Aeronave completa e fabricação

Use o [motor de casos](../scripts/aeronave.py) no projeto. Ele escreve o domínio tridimensional de meia envergadura, executa checkMesh e simpleFoam laminar ou reinicia pimpleFoam na imagem local. Examine a adequação do regime e simetria. Eixos X para a cauda, Y para a ponta, Z para cima. O plano Y = 0 exige geometria e escoamento simétricos. Derrapagem, rolagem e instabilidades laterais exigem outro modelo.

## Geometria e controles

Para uma conferência de instalação solicitada, o controle sintético inclui fuselagem, asa e duas superfícies de cauda. Execute no projeto preparado.

```sh
./python-lab .agents/skills/fluidos-cfd/scripts/aeronave.py resultados/controle --controle --velocidade 10 --alfa 6
```

Para uma aeronave real use `--modelo` com STL fechado em mm e `--passo`, `--afastamento` em mm para triagem cartesiana ou uma malha própria NPZ. Passe velocidade em m/s, alfa em graus, `--area` da asa inteira em m², `--corda` em m e `--referencia X Z` em m. Confira recortes, incidência, volume, dutos e espessuras na malha resultante. O passo pode apagar detalhes. A malha adaptada em NPZ contém `pontos` de forma (nx+1,ny+1,nz+1,3) em m e `solido` booleano (nx,ny,nz), com meia geometria no lado positivo de Y. Preserve a grade original na reprodução.

Examine qualidade, resíduos, continuidade, médias e deriva entre janelas sucessivas das cargas. O motor espelha forças e momento de arfagem, projeta CL e CD na direção do vento e fornece Cm na referência. Compare refinamentos, domínio e `--esquema 'limitedLinearV 1'` frente a upwind. Para verificar sensibilidade temporal use outro destino, `--reiniciar resultados/controle --dt` em segundos, `--passos` e `--janela` preservando o intervalo físico. Avalie Courant e variação da resposta. Seguir [verificação numérica](malha-e-convergencia.md). Um pulso de fluido em geometria parada não simula manobra livre.

## Da deposição ao voo

Em script do projeto importe `aeronave` e `planeio` de `laboratorio3d`. Monte duas grades distintas em um dicionário com chaves m e f e valores (pontos,solido). Use `planeio.obter_polar(pasta,grades,referencia=ref,area=S,corda=c)` em resultados. A retomada verifica entradas, imagem, motor e arquivos. Reaproveite tabela equivalente com mesh, V, alpha, CL, CD, Cm e drift_CL, drift_CD, drift_Cm. Confirme mesma geometria, referência, unidades e esquema. Não combine geometrias por semelhança de nome.

A reprodução longitudinal usa 22 nós de `pontos_polar()`. A curva m interpola a polar de 10 m/s e ajusta nos pontos de 5, 8 e 12 m/s. A curva f transfere diferenças das seis incidências positivas a 10 m/s. Não é uma segunda polar inteiramente independente. Para outras faixas ou transições, amostre onde a solução muda e use uma tabela própria com o módulo voo. Nunca qualifique um voo que saiu da faixa com valores presos à borda.

Com [deposição](../../planejar-ensaios/references/investigacao.md#funcao) transforme os trajetos para os eixos do voo. Use propriedades com id, m em kg, xc e zc em m e I de arfagem em kg m². Converta massa_g por 10⁻³, cg_mm por 10⁻³ e inercia_cg_g_mm2 no índice 1,1 por 10⁻⁹. Em montagens inclua acessórios e eixos paralelos. O momento é transferido da referência ao CG por nó.

Para as derivadas por taxa use `q=planeio.amortecimento(secoes,ref,S,c,fator)`. Forneça asa, estabilizador e opcionalmente uma terceira superfície horizontal. Em cada seção informe Y, X de ataque e fuga, Z da linha média em mm e incidência em graus. Justifique o fator de escala e verifique a resolução. O método de vórtices aproxima o amortecimento, sem prever separação viscosa.

Use `voos,equilibrios=planeio.campanha(propriedades,linhas,referencia=ref,area=S,corda=c,derivadas=q)`. Na reprodução, altura 1,5 m, atitude 3°, lançamento horizontal, velocidades 8, 10 e 12 m/s. Para cada curva e velocidade há soltura nominal, ±1° de atitude, ±5°/s, ±0,1 mm no CG, ±1% na massa com inércia, amortecimento ×0,5 e ×1,5 e janela anterior. São 72 condições de sensibilidade. Adapte ao uso. Compare cenários pareados, por lançamento, com alcance, duração, recuperação, autovalores, domínio e efeito de fabricação. Mostre cada resultado e investigue inversões. Não transforme duração em objetivo sem solicitação. Consulte [estabilidade](voo.md).

## Viscosidade e estabilidade

Informe `--nu` em m²/s e `--rho` em kg/m³ conforme fluido e temperatura. Na reprodução são 1,48 × 10⁻⁵ e 1,225. Se a fonte informar viscosidade dinâmica, divida pela densidade. O relatório traz Re baseado na corda, CDfriction pela tração viscosa e CDpressao pela diferença para CD total. A pressão também responde à viscosidade. A decomposição sozinha não isola o efeito de variar o fluido. Para uma hipótese física use faixa fundamentada e condições idênticas, confira a resolução junto à parede e procure transições com A3 e A9. Mudar apenas a discretização testa erro numérico. Registre quando o modelo laminar não for aplicável.

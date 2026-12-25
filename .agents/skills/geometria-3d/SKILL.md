---
name: geometria-3d
description: Criar ou adaptar CAD paramétrico, STL, 3MF e relevos. Investigar mudanças de forma, escala, encaixe, espessura, folga, contato, interferência e trajetória de montagem ou retirada.
---

# Geometria 3D

Fixe um referencial de montagem. Separe superfícies funcionais, volume livre e regiões que podem variar. Meça a seção crítica e procure a posição de menor folga no percurso com `geometria.interferencia` e `interfaces.conferir`. Verifique o sólido exportado e os extremos dimensionais. Para cada alteração, acompanhe a região afetada até a função que ela sustenta.

Registre **seção e pose crítica → medida nominal e margem → versão exportada**. Use os resultados da montagem e da fabricação para localizar a primeira etapa em que a diferença aparece.

Para escolher uma comparação consulte o [guia de ferramentas](../planejar-ensaios/references/ferramentas.md) e as fichas M01, M02 e M03 da biblioteca local.

Para selecionar uma forma por função, consulte a [biblioteca de formas](references/formas.md). Consulte o [painel de pares ensaiados](assets/secoes.png) e a intervenção de cada seção. Compare o eixo, o engaste e a passagem útil da peça com os do par antes de aplicar o resultado. Use a busca de validar-engenharia com o mecanismo ou código. Confronte a proposta com a seção de referência. Mostre como a orientação da impressão, os limites do material e os caminhos efetivos afetam o resultado.

Ao projetar ou otimizar uma peça funcional, consulte [da perda de função à alteração de geometria](../geometria-3d/references/mecanica.md). Relacione o campo mecânico à seção crítica, à orientação do material e à trajetória real antes de recomendar o redesenho.

Para localizar fragilidades e melhorar a peça use a [investigação por mecanismo](../planejar-ensaios/references/investigacao.md#funcao). Confronte o desenho com o caminho depositado, a montagem e as cargas de uso. Experimente a correção antes de recomendar.

Se a pessoa traz apenas uma ideia, ajude a escolher a primeira medida que vai definir o desenho. Mostre onde apoiar a régua e use as unidades que ela conhece. Se já houver uma peça, use a ferramenta para medi-la. Para perguntas sobre encaixe, explique a folga por lado. Para mostrar o desenho, acione $renderizacao-3d.

Preserve o modelo paramétrico e o sistema de coordenadas. Explicite a transformação entre a peça, os eixos físicos e a mesa. Registre as unidades antes de importar STL. Para 3MF, confira unidades, instâncias e transformações da montagem antes de converter.

Use Manifold3D para operações booleanas, trimesh para analisar sólidos, meshio para intercâmbio de malhas e Mitsuba em scalar_rgb para vistas. Para STL em mm ou 3MF com unidades e instâncias, execute da raiz do projeto

```sh
./python-lab .agents/skills/geometria-3d/scripts/inspecionar.py modelos/peca.stl
```

O leitor de 3MF usa a montagem geométrica em mm. Para configuração de impressão, AMS e modificadores consulte $projetos-3mf. O volume de componentes sólidos sobrepostos usa a união geométrica. Verifique cavidades, componentes em contato e eventuais corpos auxiliares antes de interpretar a soma. Compare dimensões, componentes, orientação e volume com a intenção do desenho. Verifique também seções críticas, interferências e continuidade dos canais quando aplicável. Uma malha fechada pode conter interseções. O volume nominal só representa o sólido integral. Encaminhe dúvidas sobre a passagem do bico e material depositado ao fatiamento. Guarde versões corrigidas separadamente da entrada.

Ao revisar encaixes, montagem modular ou relevos, consulte [Montagem e uso](references/montagens.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F4). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

## Modelagem e relevo

Copie o [suporte paramétrico](assets/suporte.scad) para modelos/ antes de editar. O compilador executa OpenSCAD nativo ou o módulo WASM do setup. A alternativa WASM inclui BOSL2 e arquivos .scad vizinhos à entrada. Dependências adicionais, fontes e importação de outros formatos podem requerer o executável nativo. Use fontes confiáveis.

```sh
./python-lab .agents/skills/geometria-3d/scripts/modelar.py modelos/suporte.scad modelos/variante.stl -D largura=110
./python-lab .agents/skills/geometria-3d/scripts/relevo.py dados/brutos/mapa.png modelos/relevo.stl --largura 80 --base 2 --altura 1.5
```

O relevo forma um volume fechado com verso plano. O preto corresponde ao topo da base e o branco acrescenta a altura inteira. Os valores são em milímetros. A malha usa um vértice por pixel no topo com espaçamento uniforme e sem recorte. Use um mapa de alturas com resolução adequada à impressão. Em fotografias, brilho e profundidade física são grandezas distintas. Para gerar PNG e HTML use $renderizacao-3d.

Para modificações paramétricas em malhas, importe `laboratorio3d.geometria` em um script do projeto. Use `haste(a,b,largura,espessura)` para reforços entre pontos, `compor(base, adicionar, retirar)` para unir sólidos ou abrir canais, `transformar(malha,matriz)` e `interferencia(peca,outra,poses)` para avaliar o volume comum nas poses especificadas. Refine as posições perto do contato. Verifique fechamento e caminho real no fatiamento. Veja o [fluxo integrado](../planejar-ensaios/references/recursos.md).

Para integrar cálculos e fabricação, consulte [operações e limites](../planejar-ensaios/references/fluxos.md).

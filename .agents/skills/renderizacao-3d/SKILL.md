---
name: renderizacao-3d
description: Tornar visíveis montagem, funcionamento, região crítica, diferenças entre versões e resultados de ensaios. Gerar PNG, vistas ortográficas, cenas Blender editáveis e modelo giratório de STL ou 3MF.
---

# Renderização 3D

Escolha a vista pelo que a pessoa precisa perceber. Para uma passagem interna, abra um corte numa cópia. Para movimento, mostre a pose crítica e as vizinhas. Para distribuição de uma grandeza, sobreponha apenas campos calculados com unidade e legenda. Para mudança de forma, fixe câmera, escala e origem das versões. Una **imagem do modelo → região ou condição ensaiada → curva ou tabela → efeito no uso** com $planejar-ensaios.

Confirme unidades e posicionamento com $geometria-3d. Trabalhe na pasta do projeto. Preserve a geometria original.

```sh
./python-lab .agents/skills/renderizacao-3d/scripts/renderizar.py modelos/peca.stl resultados/vista.png --vista perspectiva --pixels 800 --amostras 64
./python-lab .agents/skills/renderizacao-3d/scripts/renderizar.py modelos/peca.stl resultados/girar.html
```

O PNG usa Mitsuba na CPU, projeção ortográfica e acabamento ilustrativo. As opções são perspectiva, frente (−Y), lado (+X) e topo (+Z). O HTML incorpora a malha e o visualizador do trimesh. Compartilhe o HTML apenas quando puder compartilhar a geometria. Para 3MF confira as transformações e os objetos auxiliares. As vistas representam a geometria. Para cores do AMS e camadas, use a leitura do dispositivo e a prévia do fatiador. Para isso consulte $projetos-3mf e $fatiamento-fdm.

## Cena Blender

Para editar uma cena, ajustar iluminação ou produzir material de apresentação, use `./python-lab .agents/skills/renderizacao-3d/scripts/cena.py modelos/peca.stl resultados/cena` com pasta de saída nova. O processo prepara peca.blend, reabre a cena gerada, confere a escala em milímetros e renderiza vista.png com Cycles na CPU. Mostre a imagem e vincule a cena editável. Preserve o CAD paramétrico como referência dimensional. Use as medidas do sólido e do fatiamento para a conferência de fabricação.

O instalador do plugin procura o aplicativo compatível e o módulo bpy. Se ambos faltarem, instala o motor em .cache/blender. Para diagnóstico execute o mesmo script com `--detectar` na sessão de trabalho. A inicialização da biblioteca pode exigir execução local com acesso aos recursos gráficos do sistema.

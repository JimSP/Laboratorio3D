---
name: renderizacao-3d
description: Produzir imagens PNG de peças e montagens STL ou 3MF com Mitsuba, vistas ortográficas e HTML interativo para girar o modelo localmente.
---

# Renderização 3D

Confirme unidades e posicionamento com $geometria-3d. Trabalhe na pasta do projeto. Preserve a geometria original.

```sh
./python-lab .agents/skills/renderizacao-3d/scripts/renderizar.py modelos/peca.stl resultados/vista.png --vista perspectiva --pixels 800 --amostras 64
./python-lab .agents/skills/renderizacao-3d/scripts/renderizar.py modelos/peca.stl resultados/girar.html
```

O PNG usa Mitsuba na CPU, projeção ortográfica e acabamento ilustrativo. As opções são perspectiva, frente (−Y), lado (+X) e topo (+Z). O HTML incorpora a malha e o visualizador do trimesh. Compartilhe o HTML apenas quando puder compartilhar a geometria. Para 3MF confira as transformações e os objetos auxiliares. As vistas representam a geometria. Para cores do AMS e camadas, use a leitura do dispositivo e a prévia do fatiador. Para isso consulte $projetos-3mf e $fatiamento-fdm.

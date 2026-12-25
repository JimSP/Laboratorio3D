---
name: geometria-3d
description: Criar ou modificar CAD paramétrico, conferir STL e 3MF, operações booleanas, dimensões, orientação e renderizações. O consumo real de trajetória cabe ao fatiamento.
---

# Geometria 3D

Preserve o modelo paramétrico e o sistema de coordenadas. Explicite a transformação entre a peça, os eixos físicos e a mesa. Registre as unidades antes de importar STL. Para 3MF, confira unidades, instâncias e transformações da montagem antes de converter.

Use Manifold3D para operações booleanas, trimesh para analisar sólidos, meshio para intercâmbio de malhas e Mitsuba em scalar_rgb para vistas. Para STL em mm ou 3MF com unidades e instâncias, execute da raiz do projeto

```sh
./python-lab .agents/skills/geometria-3d/scripts/inspecionar.py modelos/peca.stl
```

O leitor de 3MF usa a montagem geométrica em mm. Para configuração de impressão, AMS e modificadores consulte $projetos-3mf. O volume de componentes sólidos sobrepostos usa a união geométrica. Verifique cavidades, componentes em contato e eventuais corpos auxiliares antes de interpretar a soma. Compare dimensões, componentes, orientação e volume com a intenção do desenho. Verifique também seções críticas, interferências e continuidade dos canais quando aplicável. Uma malha fechada pode conter interseções. O volume nominal só representa o sólido integral. Encaminhe dúvidas sobre a passagem do bico e material depositado ao fatiamento. Guarde versões corrigidas separadamente da entrada.

Ao revisar encaixes, montagem modular ou relevos, consulte [Montagem e uso](references/montagens.md).

Para embasar uma decisão técnica, consulte só as fichas pertinentes da [biblioteca científica](../validar-engenharia/references/biblioteca.md) (F4). Confira o nível de leitura antes de atribuir uma conclusão ao artigo.

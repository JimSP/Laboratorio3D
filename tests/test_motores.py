import json
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_solido_com_furo():
    from manifold3d import Manifold
    bloco = Manifold.cube((10, 10, 10))
    furo = Manifold.cube((2, 2, 12)).translate((4, 4, -1))
    assert (bloco - furo).volume() == pytest.approx(960)


def test_render():
    import mitsuba as mi
    mi.set_variant('scalar_rgb')
    scene = mi.load_dict({
        'type': 'scene', 'integrator': {'type': 'path'},
        'sensor': {'type': 'perspective', 'fov': 45,
                   'to_world': mi.ScalarTransform4f().look_at(
                       origin=[0, 0, 4], target=[0, 0, 0], up=[0, 1, 0]),
                   'film': {'type': 'hdrfilm', 'width': 16, 'height': 16}},
        'sphere': {'type': 'sphere'}, 'light': {'type': 'constant'}
    })
    pixels = np.array(mi.render(scene, spp=4))
    assert pixels.shape == (16, 16, 3)
    assert np.isfinite(pixels).all() and pixels.std() > 0.01


@pytest.mark.parametrize("direcao", ["xy", "z"])
def test_tracao(direcao):
    import opensees.openseespy as ops
    material = json.loads((ROOT / "materiais/bambu-pla-basic-v3.json").read_text())
    E = material["mecanica"]["young_MPa"][direcao]["valor"]
    L, A, F = 100., 10., 10.  # mm, mm², N
    ops.wipe()
    try:
        ops.model('basic', '-ndm', 2, '-ndf', 2)
        ops.node(1, 0., 0.)
        ops.node(2, L, 0.)
        ops.fix(1, 1, 1)
        ops.fix(2, 0, 1)
        ops.uniaxialMaterial('Elastic', 1, E)
        ops.element('Truss', 1, 1, 2, A, 1)
        ops.timeSeries('Linear', 1)
        ops.pattern('Plain', 1, 1)
        ops.load(2, F, 0.)
        ops.constraints('Plain')
        ops.numberer('RCM')
        ops.system('UmfPack')
        ops.algorithm('Linear')
        ops.integrator('LoadControl', 1.)
        ops.analysis('Static')
        assert ops.analyze(1) == 0
        ops.reactions()
        assert ops.nodeReaction(1, 1) == pytest.approx(-F)
        assert ops.nodeDisp(2, 1) == pytest.approx(F*L/(A*E))
    finally:
        ops.wipe()

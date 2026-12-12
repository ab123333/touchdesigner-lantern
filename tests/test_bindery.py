import math
from types import SimpleNamespace

import pytest

from tdmotion.bindery_motion import BinderyMotion


def sample(face=1, scene=0, slash=-1):
    return ((.3, 1.2, .8, face), (0, 0, 0, .1), (0, 0, 0, 0),
            (51, -90, 0, 0), (slash, 1, -1, 0), (scene, 0, 0, 0),
            (face, 0, .8, 0))


def test_map_turn_and_follow_through():
    state = SimpleNamespace(x=0, y=0, face=1, clock=1, dashing=0, mode=0,
                            focus=-1, burst=0, notice=0)
    motion = BinderyMotion()
    motion.sample(3, state, 0)
    state.face = -1
    for _ in range(5):
        state.x -= 3
        data = motion.sample(3, state, 1/60)
    assert abs(data[0][3]) < 1.e-6
    assert data[6][0] > .2
    assert 0 < data[0][1] < math.pi


def test_skeleton_continuity_and_visibility():
    np = pytest.importorskip('numpy')
    from tdmotion.bindery_rig import pose
    for face in np.linspace(-1, 1, 11):
        for scene in range(4):
            palette = pose(sample(face, scene))
            assert palette.shape == (37, 3, 4) and np.isfinite(palette).all()
            assert not palette[18].any()
            assert palette[19].any() == (scene == 2)
            for j in (5, 8, 11, 14):
                for i in (j, j+1):
                    assert np.allclose(palette[i,:,3]+palette[i,:,1], palette[i+1,:,3], atol=1e-5)
    assert pose(sample(slash=.5))[18].any()


def test_shadow_paw_stays_on_handle():
    np = pytest.importorskip('numpy')
    from tdmotion.bindery_rig import pose
    for face in (-1, 1):
        data = list(sample(face, 1))
        for y in (-152, -116, -63):
            data[3] = (71, y, 1, 0)
            bones = pose(data)
            assert np.allclose(bones[16 if face > 0 else 10, :2, 3], (71*face, -y))

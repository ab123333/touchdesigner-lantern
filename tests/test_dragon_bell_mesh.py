"""Offline checks for the bronze bell, independent striker and bridge release."""
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

np = pytest.importorskip('numpy')
STORY = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook'


@pytest.fixture(scope='module')
def rig():
    # Use a local DAT namespace. Never alter the lantern room's default palette.
    module = ModuleType('dragon_bell')
    for src in ('lantern_room/model.py', 'dragon_bell/bell.py'):
        path = STORY / src
        exec(compile(path.read_text(encoding='utf8'), str(path), 'exec'), vars(module))
    module.GROUPS = module.BELL_GROUPS
    return module


def test_bell_geometry_and_screen_registration(rig):
    mesh = rig.Mesh()
    rig.build_bell(mesh)
    points, joints, ink, faces = mesh.arrays()
    assert 0 < mesh.triangles == len(faces) <= 18000
    assert np.isfinite(points).all() and np.isfinite(ink).all()
    assert faces.min() >= 0 and faces.max() < len(points)
    assert (joints[faces] == joints[faces[:, :1]]).all()
    a, b, c = points[faces].transpose(1, 0, 2)
    assert (np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-8).all()
    groups = {name: points[joints == i] for i, name in enumerate(rig.GROUPS)}
    assert set(groups) == {'belfry', 'bell', 'tongue', 'cable', 'windlass', 'pin'}
    bowl = groups['bell']
    assert (bowl[:, 0].min(), bowl[:, 0].max()) == pytest.approx((1056, 1210), abs=2.)
    assert np.ptp(bowl[:, 2]) > 140.
    for name, height in [('bell', 676.), ('tongue', 719.)]:
        p = groups[name]
        assert max(p[:, 1]+.13*p[:, 2]) == pytest.approx(height, abs=2.)
    assert groups['pin'][:, 2].min() > 66.  # clear the bridge rail
    assert points[:, 2].max() < 105.  # clear the player's plane


def pose(rig, blast):
    matrices = {name: np.eye(4) for name in rig.GROUPS}

    def place(name, d=(0, 0, 0), pivot=(0, 0, 0), r=np.eye(3)):
        joint = matrices[name]
        joint[:3, :3] = r
        joint[:3, 3] = pivot - r @ pivot + d

    rig.pose_bell(SimpleNamespace(blast=blast, clock=0.), place)
    return matrices


def test_contact_precedes_recoil_and_clapper_stays_attached(rig):
    tip = np.array((*rig._bell_point(0., 719., 0.), 1.))
    hinge = np.array((*rig._BELL_HINGE, 1.))
    pivot = np.array((*rig._bell_point(0., 538., 0.), 1.))
    for time in (-1., .27, .36, .48, .6, .85, 1.2, 2.3, 7.):
        frames = pose(rig, time)
        for mat in frames.values():
            np.testing.assert_allclose(mat[:3, :3].T @ mat[:3, :3], np.eye(3), atol=1e-6)
        np.testing.assert_allclose(frames['bell'] @ hinge, hinge)
        np.testing.assert_allclose(frames['tongue'] @ pivot, frames['bell'] @ pivot)
        if time <= .48:
            np.testing.assert_allclose(frames['bell'], np.eye(4), atol=1e-6)
    x = [(pose(rig, t)['tongue'] @ tip)[0] for t in (.27, .36, .48)]
    assert x[0] == pytest.approx(1133.) and x[0] < x[1] < x[2]
    assert x[2] > 1200.
    assert (pose(rig, .6)['bell'] @ tip)[0] > 1150.
    assert (pose(rig, 7.)['tongue'] @ tip)[0] == pytest.approx(1133., abs=.01)


def test_winch_pays_out_the_distance_the_pin_falls(rig):
    for time in (-1., .48, .78, .85, .9, 2.):
        frames = pose(rig, time)
        drop = frames['pin'][1, 3]
        if time <= .48:
            assert drop == 0.
        elif time == .85 or time >= 2.:
            assert drop == pytest.approx(29., abs=.01)
        else:
            assert 0 < drop < 29.
        pulley, barrel = frames['cable'], frames['windlass']
        assert 16.5*np.arctan2(pulley[1, 0], pulley[0, 0]) == pytest.approx(drop)
        assert -21.8*np.arctan2(barrel[2, 1], barrel[1, 1]) == pytest.approx(drop)

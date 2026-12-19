"""Geometry, openwork and mechanical registration for the sneeze bridge."""
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

np = pytest.importorskip('numpy')
STORY = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook'


@pytest.fixture(scope='module')
def fan():
    # Mirror the DAT's combined namespace without changing other chapters.
    rig = ModuleType('dragon_fan')
    for filename in ('lantern_room/model.py', 'dragon_bell/fanbridge.py'):
        src = STORY / filename
        exec(compile(src.read_text(encoding='utf8'), str(src), 'exec'), vars(rig))
    rig.GROUPS = rig.FAN_GROUPS
    return rig


@pytest.fixture(scope='module')
def geometry(fan):
    mesh = fan.Mesh()
    fan.build_fan(mesh)
    return mesh.arrays()


def frames(fan, lift=.58, blast=-1.):
    palette = {g: np.eye(4) for g in fan.GROUPS}

    def place(name, d=(0,0,0), pivot=(0,0,0), r=np.eye(3)):
        mat = palette[name]
        mat[:3, :3] = r
        mat[:3, 3] = pivot - r @ pivot + d

    fan.pose_fan(SimpleNamespace(lift=lift, blast=blast, clock=4.), place)
    return palette


def test_mesh_budget_and_clearance(fan, geometry):
    v, joints, pigment, faces = geometry
    assert len(fan.GROUPS) == len(set(fan.GROUPS))
    assert np.isfinite(v).all() and np.isfinite(pigment).all()
    assert 0 < len(faces) <= 15000
    assert set(np.unique(faces)) == set(range(len(v)))
    assert set(joints) == set(range(len(fan.GROUPS)))
    assert np.all(joints[faces] == joints[faces[:, :1]])
    a, b, c = v[faces].transpose(1, 0, 2)
    assert np.all(np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1.e-8)
    assert v[:,2].max() < 105.  # Even the trunnion caps clear the cat.
    seat = v[joints == fan.GROUPS.index('pawSeat')]
    assert min(seat[:, 1]) == pytest.approx(744., abs=.01)


def covered(tris, point):
    # Orthographic ray test through the actual triangles, not their bounds.
    a, b, c = tris[:,:,:2].transpose(1, 0, 2)

    def cross(p, q):
        return p[:,0]*q[:,1]-p[:,1]*q[:,0]

    den = cross(b-a, c-a)
    visible = abs(den) > 1.e-6
    u = cross(b-a, point-a)[visible]/den[visible]
    v = cross(point-a, c-a)[visible]/den[visible]
    return np.any((u >= -1.e-5) & (v >= -1.e-5) & (u+v <= 1.00001))


@pytest.mark.parametrize('leaf', ['fanTop', 'fanMid', 'fanBase'])
def test_descending_rays_through_three_paper_slots(fan, geometry, leaf):
    v, joints, _, faces = geometry
    tris = v[faces[joints[faces[:,0]] == fan.GROUPS.index(leaf)]]
    for x in (95., 130., 177.):
        assert not covered(tris, (316.+x,683.))
        for y in (-13., 13.):
            assert covered(tris, (316.+x,683.+y))
    assert covered(tris, (316.+67.,683.))
    assert covered(tris, (316.+202.,683.))


def test_handles_and_leaf_pivots_stay_registered(fan):
    heights = []
    for lift in (0., .58, .9, 1.):
        p = frames(fan,lift)
        for group in ('fanTop','fanMid','fanBase'):
            pivot = (316.,683.,-55.,1.)
            np.testing.assert_allclose(p[group] @ pivot, pivot)
        wheel = (264.,702.,0.,1.)
        np.testing.assert_allclose(p['fanWheel'] @ wheel, wheel)
        x, y, z, _ = p['fanTop'] @ (544.,631.,-70.,1.)
        heights.append(y+.13*z)
        if lift == .58:
            assert x == pytest.approx(436., abs=3.)
            assert heights[-1] == pytest.approx(473., abs=3.)
    assert np.all(np.diff(heights)<0.)


def test_bridge_drop_timing_linkage_and_final_lock(fan):
    for blast in (-1., 0., .15, .26, .34, .48, .60, .85, 2.):
        p = frames(fan,blast=blast)
        for mat in p.values():
            rot = mat[:3,:3]
            np.testing.assert_allclose(rot.T @ rot, np.eye(3), atol=1.e-7)
            assert np.linalg.det(rot) == pytest.approx(1.)
        for key, group, outer, inner, tip, attach in (
                ('L', 'bridgeLeft',335.,674.,654.,786.),
                ('R', 'bridgeRight',1250.,926.,946.,814.)):
            axle = (outer,774.,0.,1.)
            np.testing.assert_allclose(p[group] @ axle, axle)
            end = p[group] @ (inner,774.,0.,1.)
            if blast <= 0.:
                assert end[1] == pytest.approx(879.)
            if blast >= .48:
                np.testing.assert_allclose(end,(inner,774.,0.,1.))
            barrel = p['sleeve'+key]
            ram = p['shaft'+key]
            a = (tip,792.,79.,1.)
            b = (attach,785.,79.,1.)
            np.testing.assert_allclose(barrel @ a, p[group] @ a)
            np.testing.assert_allclose(ram @ b, p['pawSeat'] @ b)
            span = (ram @ b - barrel @ a)[:3]
            # Both tubes stay collinear and engaged, even at full drop.
            np.testing.assert_allclose(np.cross(barrel[:3,0],span),0.,atol=1.e-6)
            np.testing.assert_allclose(barrel[:3,0],ram[:3,0])
            assert 108 < np.linalg.norm(span) < 210
        if blast <= .48:
            assert p['bridgeKey'][1,3] == pytest.approx(30.)
        elif blast >= .85:
            assert p['bridgeKey'][1,3] == pytest.approx(8.)
        else:
            assert 8. < p['bridgeKey'][1,3] < 30.

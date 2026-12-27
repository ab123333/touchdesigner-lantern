"""Mechanical contacts in the same coordinates as the UE release renderer."""
from pathlib import Path
from runpy import run_path
import math

import numpy as np
import pytest


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools' / 'court'
M = run_path(str(TOOLS / 'source.py'))['load']()


@pytest.fixture
def actor():
    g = M.Pilgrimage(ROOT / 'Court/Region.npz')
    g.heading = 0.
    g.clock = 2.28
    return g


def position(frame, p):
    return frame[:, 3] + frame[:, :3] @ p


def support(g, slot, pose):
    points = g.contacts[slot]
    return np.einsum('ijk,ik->ij', points, pose[:, 1, :3]).min(1) + pose[:, 1, 3]


def capture(g, slot):
    f = g if slot == 0 else g.foes[0]
    d = np.zeros((640, 3, 4), dtype='f')
    d[28, 0, 3] = 4.2
    row = 560 if slot == 10 else 152 + 24*slot
    M.armature(d, g, f, slot, M.court_scale(slot))
    assert np.isfinite(d).all()
    return d[row:row+17]


def test_tailoring_increases_leg_reach_and_keeps_boot_centres_on_the_floor(actor):
    g = actor
    assert g.contacts.shape == (11, 17, 212, 3)
    assert len(g.treads) == 11
    g.outside = False
    # Published standing heights, in armature slot order (docs/court/assembly.png).
    heights = (2.06, 4.39, 2.33, 2.46, 2.77, 2.31, 2.41, 2.45, 2.17, 3.39, 3.79)
    for slot, height in enumerate(heights):
        f = g if not slot else g.foes[0]
        f.x = f.y = f.z = f.speed = f.travel = 0.
        f._act('idle')
        pose = capture(g, slot)
        # Use the helmet joint. The torso also carries the smith's smoke and sparks.
        head = g.contacts[slot, 2] @ pose[2, 1, :3] + pose[2, 1, 3]
        soles = support(g, slot, pose)[7:9]
        assert abs(soles).max() < .002
        assert head.max() - soles.min() == pytest.approx(height, abs=.005), slot
        assert pose[0, 1, 3] / M.court_scale(slot) > .98
        assert np.linalg.det(pose[2, :, :3]) > 0
        if slot == 0:
            assert 1.07 < pose[0, 1, 3] < 1.10


def test_sloping_terrain_keeps_the_solidity_of_each_sole(actor):
    g = actor
    points = ((.0,-680.),(-48.,-605.),(17.3,-614.),(29.47,61.7),(.74,45.5),(-4.,23.),(-6.3,22.1))
    for slot in range(11):
        f = g if not slot else g.foes[0]
        f._act('idle')
        f.speed = 0.
        supports = [np.unique(g.contacts[slot, j], axis=0) for j in (7, 8)]
        for x, z in points:
            f.x = g.x = x
            f.z = g.z = z
            f.y = g.y = M.court_floor(x, z)
            for index in range(13):
                f.heading = index*.5
                g.clock = index*.121
                pose = capture(g, slot)
                for joint, foot in zip((7, 8), supports):
                    frame = pose[joint]
                    v = foot @ frame[:, :3].T + frame[:, 3]
                    floor = [M.court_floor(u, w) for u, _, w in v]
                    error = (v[:, 1] - floor).min()
                    assert -.004 < error < .004, (slot, x, z, index, joint, error)


@pytest.mark.parametrize('role,action,pattern', [
    (0, 'heavy', None), (0, 'light', None), (0, 'dodge', None),
    (0, 'dodge', 'back'), (0, 'dead', None), (1, 'attack', 'slam'),
    (9, 'attack', 'slam'), (10, 'attack', 'slam'), (2, 'attack', 'double'),
    (6, 'attack', 'thrust'), (4, 'attack', 'sweep')
])
def test_articulated_body_and_weapon_sweep_above_the_floor(actor, role, action, pattern):
    g = actor
    g.outside = False
    f = g if role == 0 else g.foes[0]
    f.x = f.y = f.z = f.speed = 0.
    f.heading = 0.
    if role:
        f.pattern = pattern
    if pattern == 'back':
        f._dodge_yaw = math.pi
        f.locked = 0
    f._act(action, 1.)
    last = None
    for i in range(101):
        f.action_t = i*.01
        g.clock = 1.28 + i*.0075
        pose = capture(g, role)
        y = support(g, role, pose)
        assert -.006 <= min(y[:15]) <= .008
        assert y[15] >= -.002, (role, action, i, y[15])
        if last is not None:
            assert abs(pose[0, 1, 3] - last) < .052
        last = pose[0, 1, 3]


def test_plume_and_scabbard_follow_their_attachment_points_in_a_roll(actor):
    g = actor
    g._act('dodge', 1.)
    g.action_t = .48
    d = M.court_palette(g)
    for parent, row, anchor in ((152, 175, (-.226, .077, .068)), (154, 615, (.0, .332, -.053))):
        assert not np.allclose(d[row, :, :3], d[parent, :, :3])
        assert np.allclose(position(d[row], anchor), position(d[parent], anchor), atol=.0001)
    g.first = True
    g.boom = .0
    d = M.court_palette(g)
    assert not d[615].any() and not d[175].any() and not d[154].any()
    assert d[167].any() and d[168].any()


@pytest.mark.parametrize('heading', (0., 1.13, -1.89))
def test_stirrups_turn_with_the_mount_and_rider(actor, heading):
    g = actor
    g.mount = True
    g.heading = heading
    g.ride_mix = 1.
    g.canter = .71
    for i in range(14):
        g.clock += .039
        g.hooves = i*math.pi/7.
        d = M.court_palette(g)
        for sign, row in ((-1., 159), (1., 160)):
            stirrup = position(d[392], (sign*.452, -.239, .158))
            assert np.linalg.norm(d[row, :, 3] - stirrup) < .019
        assert np.isfinite(d).all()


def test_iron_treads_in_the_packed_model_support_both_boot_soles(actor):
    """Cross-check the generated metal surface against the rider's foot joints."""
    import struct

    bars = []
    with (ROOT / "Court/Kingdom.site").open("rb") as mesh:
        magic, _, batches, _ = struct.unpack("<4I", mesh.read(16))
        assert magic == 0x43414952
        for _ in range(batches):
            _, joint, material, count, indices = struct.unpack("<5i", mesh.read(20))
            if joint == 392 and material == 27:
                v = np.fromfile(mesh, "<f4", count*18).reshape(count, 18)
                bars.append(v[(abs(v[:, 1] + .345) < .00001) & (v[:, 4] > .999), :3])
            else:
                mesh.seek(count*72, 1)
            mesh.seek(indices*4, 1)
    metal = np.unique(np.vstack(bars), axis=0)
    g = actor
    g.mount = True
    g.ride_mix = 1.
    for g.heading, g.canter, g.grounded in [(0., 0., True), (1.2, .94, True), (-2., .68, False)]:
        for j in range(12):
            g.hooves = math.tau*j/12
            g.speed = 16.*g.canter
            g.vy = 3.*math.cos(g.hooves) if not g.grounded else 0.
            d = M.court_palette(g)
            body = d[392]
            for i, side in enumerate((-1., 1.)):
                tread = metal[side*metal[:, 0] > 0.]
                assert len(tread) >= 20
                foot = d[159+i]
                placed = tread @ body[:, :3].T + body[:, 3]
                in_boot = (placed - foot[:, 3]) @ foot[:, :3]
                rim = g.outsoles[0][i]
                ball = rim[(rim[:, 2] > .109) & (rim[:, 2] < .18)]
                assert len(ball) > 0
                # Even on a pitching saddle the plate spans the full ball.
                assert in_boot[:, 0].min() < ball[:, 0].min()
                assert in_boot[:, 0].max() > ball[:, 0].max()
                assert in_boot[:, 2].min() < .123 and in_boot[:, 2].max() > .171
                assert np.max(np.abs(in_boot[:, 1] - ball[:, 1].min())) < .001


def test_gait_repeat_is_idempotent_and_advances_by_travel(actor):
    g = actor
    g.speed = 4.
    g.travel = 3.5
    a = M._cadence(g, g, 1., True)
    for _ in range(8):
        assert M._cadence(g, g, 1., True) == a
    g.clock += .1
    g.z += .4
    g.travel += .4
    b = M._cadence(g, g, 1., True)
    assert (b[0] - a[0]) % 1 == pytest.approx(.4/(1.172 + .339*4.))
    assert b[2:] == pytest.approx((0., 1.))
    anchor, end = np.zeros(3), np.array((0., -.641, 0.))
    for target in (anchor, end):
        joint = M._bend(anchor, target, end, .43, .49)
        assert np.isfinite(joint).all() and np.linalg.norm(joint) == pytest.approx(.43)


def test_packed_three_level_instances_match_the_release_index():
    specimens = run_path(str(TOOLS/'specimens.py'))['specimens']
    found = {}
    doors = {}
    for name, tex, lods, points in specimens(ROOT/'Court'):
        assert all(len(near[1]) > len(far[1]) for near, far in zip(lods, lods[1:]))
        found[name] = len(points)
        if name in ('storehouse', 'gatewood', 'gateiron'):
            doors[name] = tex, points
        if name.startswith('rock'):
            vertices = lods[0][0]
            for piece in vertices[-5*54:].reshape(5, 54, 18):
                xyz = piece[:, :3]
                assert np.mean(((xyz - xyz.mean(0))*piece[:, 3:6]).sum(1)) > 0.
        if name in ('pennant', 'standard'):
            for vertices, indices in lods:
                assert np.isfinite(vertices[:, :17]).all()
                assert np.all(vertices[vertices[:, 1] >= 0., 15] == 0.)
    assert len(found) == 54
    assert {name: tex for name, (tex, _) in doors.items()} == {
        'storehouse': 11, 'gatewood': 7, 'gateiron': 27,
    }
    for name in ('gatewood', 'gateiron'):
        np.testing.assert_array_equal(doors[name][1], doors['storehouse'][1])
    assert sum(found.values()) >= 160000
    assert all(count > 0 for count in found.values())


def test_both_gable_sills_stay_above_graded_soil_and_roads_are_preserved(actor, monkeypatch):
    monkeypatch.syspath_prepend(str(TOOLS))
    from terraces import grade

    data = TOOLS / 'data'
    terrain = grade(data)
    with np.load(ROOT / 'Court/Region.npz') as live, np.load(data / 'Coast.npz') as survey:
        np.testing.assert_array_equal(live['height'], terrain['height'])
        protected = (survey['road'] <= 1.8) | (survey['slab'] <= .935)
        np.testing.assert_array_equal(live['height'][protected], survey['height'][protected])

    specimens = run_path(str(TOOLS/'specimens.py'))['specimens']
    houses = next(points for name, _, _, points in specimens(ROOT/'Court') if name == 'storehouse')
    checked = 0
    for x, base, z, angle, width, height, depth in houses.tolist():
        if not (abs(x) < 560. and -880. < z < 230.):
            continue
        for side in (-1., 1.):
            u = x + math.sin(angle) * 6.46 * depth * side
            v = z + math.cos(angle) * 6.46 * depth * side
            sill = base + .597 * height
            assert sill - M.heath_height(u, v) == pytest.approx(.157, abs=.02), (x, z, side)
            checked += 1
    assert checked == 76

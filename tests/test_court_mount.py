"""Release geometry and the mounted actor agree in metres, with +Y up."""
import math
from pathlib import Path
from runpy import run_path
import struct

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
M = run_path(str(ROOT/'tools/court/source.py'))['load']()
WORLD = ROOT/'Court/Region.npz'
LEGS = (400, 404, 408, 412)
LINES = ((397, 398, 399, 416, 417, 418), (419, 420, 421, 422, 423, 424))


@pytest.fixture(scope='module')
def mare():
    """Read the shipping binary, including its actual weight and index buffers."""
    pieces = {}
    with (WORLD.parent/'Kingdom.site').open('rb') as f:
        magic, _, count, _ = struct.unpack('<4I', f.read(16))
        assert magic == 0x43414952
        for _ in range(count):
            zone, row, mat, n, indices = struct.unpack('<5i', f.read(20))
            if row not in range(392, 425):
                f.seek(72*n+4*indices, 1)
                continue
            assert zone == 1 and (row, mat) not in pieces
            v = np.fromfile(f, '<f4', n*18).reshape(n, 18)
            faces = np.fromfile(f, '<u4', indices).reshape(-1, 3)
            assert np.isfinite(v[:, :17]).all() and faces.max() < n
            pieces[row, mat] = v, faces
    return pieces


def test_moving_coat_is_one_consistently_wound_closed_surface(mare):
    v, f = mare[392, 121]
    assert 10000 < len(v) <= 80000
    assert set(v[:, 15]) == {392, 393} | {r+i for r in LEGS for i in range(3)}
    assert np.all((v[:, 16] >= 0) & (v[:, 16] <= 1))
    assert np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1., atol=2.e-5)
    # Each directed edge occurs once and its reverse occurs once.
    edges = np.concatenate((f[:, :2], f[:, 1:3], f[:, [2, 0]])).astype(np.int64)
    a, b = edges.T
    assert np.all(a != b)
    assert len(v)-len(edges)//2+len(f) == 2
    forward = np.unique(a*len(v)+b)
    assert len(forward) == len(edges)
    np.testing.assert_array_equal(forward, np.sort(b*len(v)+a))
    # Reject a disconnected limb even if another component has a handle.
    adjacency = [[] for _ in v]
    for i, j in edges:
        adjacency[i].append(j)
    reached, stack = {0}, [0]
    while stack:
        for j in adjacency[stack.pop()]:
            if j not in reached:
                reached.add(j)
                stack.append(j)
    assert len(reached) == len(v)


def test_flexion_preserves_length_and_connected_reins(mare):
    g = M.Pilgrimage(WORLD)
    g.x, g.z, g.heading = 0., -716., -.731
    g.mount = True
    g.ride_mix = 1.
    assert all((row, 26) in mare for line in LINES for row in line)
    for g.speed in (0., 4.8, 9.38, 16.64, 19.32):
        g.canter = min(1., g.speed/14.7)
        for i in range(32):
            g.hooves = math.tau*i/32.
            g.grounded = i < 16
            g.clock = i*.069
            g.vy = 0. if g.grounded else 7.33*(1.-2.*(i-16)/15.)
            g.y = M.heath_height(g.x, g.z)
            if not g.grounded:
                g.y += (7.33**2-g.vy**2)/36.
            d = M.court_palette(g)
            for leg in LEGS:
                frames = d[leg:leg+4].astype(float)
                extent = np.linalg.norm(frames[:3, :, 1], axis=1)
                assert np.all((extent > .9) & (extent < 1.32))
                # These three lengths also locate the rest pivots in Coat.inl.
                ends = frames[:3, :, 3]-frames[:3, :, 1]*np.array([.455, .412, .346])[:, None]
                np.testing.assert_allclose(ends, frames[1:, :, 3], atol=.0001, rtol=0)
                assert np.linalg.det(frames[3, :, :3]) == pytest.approx(1., abs=1.e-5)
            for sign, rows in zip((-1., 1.), LINES):
                links = d[list(rows)].astype(float)
                start = d[394, :, 3]+d[394, :, :3]@np.array((.186*sign, -.412, .397))
                np.testing.assert_allclose(links[0, :, 3], start, atol=.0001, rtol=0)
                ends = links[:, :, 3]-links[:, :, 1]
                np.testing.assert_allclose(ends[:-1], links[1:, :, 3], atol=.0001, rtol=0)
                np.testing.assert_allclose(ends[-1], d[166, :, 3], atol=.0001, rtol=0)


def test_steel_shoes_contact_the_actual_slope_at_all_four_feet(mare):
    g = M.Pilgrimage(WORLD)
    g.mount = True
    g.ride_mix = 1.
    shoes = []
    for row in LEGS:
        v, _ = mare[row+3, 28]
        rim = v[v[:, 1] < -.1108, :3].astype(float)
        assert len(rim) > 30
        distances = np.linalg.norm(M._HOOF_RIM[:, None] - rim, axis=2)
        assert distances.min(1).max() < .00002
        shoes.append(rim)
    for g.x, g.z in ((0., -716.), (0., -672.), (5., -654.), (15., -695.),
                     (-25., -672.), (33., -642.), (20., -695.)):
        g.y = M.heath_height(g.x, g.z)
        for i in range(13+90):
            moving = i >= 13
            k = i-13 if moving else i
            g.speed = (4.8, 9.38, 16.64)[k%3] if moving else 0.
            g.canter = (.326, .7, 1.)[k%3] if moving else 0.
            g.hooves = math.tau*k*.381968 if moving else 0.
            g.heading = g.yaw = math.tau*((k//3)/30. if moving else k/13.)
            g.clock = 2.28+.071*k
            d = np.zeros((640, 3, 4), dtype='f')
            def pose(row, p, matrix):
                d[row, :, :3], d[row, :, 3] = matrix, p
            M.mount_pose(g, d, pose)
            for row, points in zip(LEGS, shoes):
                foot = d[row+3]
                q = points@foot[:, :3].T + foot[:, 3]
                diff = q[:, 1]-[M.heath_height(x, z) for x, _, z in q]
                assert diff.min() > -.001
                if not moving:
                    assert diff.min() < .001 and diff.max() < .005
                else:
                    assert diff.min() < .36


def sprint(hz, wind, cliff=False):
    g = M.Pilgrimage(WORLD)
    g.x, g.z = (-182., -715.) if cliff else (3., -691.)
    g.y = g.last_floor = M.court_floor(g.x, g.z)
    g.heading = g.yaw = g.speed = g.vy = 0.
    g.grounded = True
    g.wind_song = wind
    g.advance(1./hz, {'ride': True})
    for _ in range(int(.62*hz)):
        g.advance(1./hz, {})
    for _ in range(round(.7*hz)):
        g.advance(1./hz, {'dy': -1., 'dash': True})
    assert g.mount and g.speed > (19. if wind else 16.)
    return g


@pytest.mark.parametrize('hz', [24, 30, 60, 120])
@pytest.mark.parametrize('wind,cliff', [(False, False), (True, False), (False, True)])
def test_a_descending_road_is_not_a_cliff(hz, wind, cliff):
    """Same sprint jump on a winding grade and over a real drop west of it."""
    g = sprint(hz, wind, cliff)
    takeoff = g.y
    for i in range(2*hz):
        g.advance(1./hz, {'dy': -1., 'dash': True, 'accept': i == 0})
        if i == 0:
            assert not g.grounded
        if g.grounded:
            break
    assert g.grounded
    if cliff:
        assert g.falls == 1 and not g.mount
    else:
        assert takeoff - g.y > 5.
        assert g.mount and g.falls == 0 and g.y == pytest.approx(M.heath_height(g.x, g.z))


@pytest.mark.parametrize('hz', [24, 30, 60, 120])
@pytest.mark.parametrize('wind', [False, True])
def test_mounted_portrait_does_not_change_the_jump_or_landing(hz, wind):
    """Compare against the unpaused descent, including rider, tack and all four legs."""
    dt = 1./hz

    def state(g):
        return (g.x, g.y, g.z, g.vy, g.speed, g.heading, g.yaw, g.clock, g.hp,
                g.falls, g.mount, g.hooves, g.canter, g.grounded)

    def flight(stop_at=None):
        g = sprint(hz, wind)
        path = []
        for i in range(2*hz):
            g.advance(dt, dict(dy=-1., dash=True, accept=i == 0))
            if i == stop_at:
                assert not g.grounded
                before, frame = state(g), M.court_palette(g)
                g.advance(dt, dict(orbit=True))
                assert g.portrait is not None
                for k in range(15):
                    g.advance(dt, dict(turn=.92, dy=-.8, accept=k < 3, dodge=k == 8,
                                       use=k == 1, journal=k in (5, 9, 12)))
                    assert state(g) == before
                    pose = M.court_palette(g)
                    for rows in (slice(152, 176), slice(392, 425)):
                        if g.portrait.kind == g.portrait.HERO:
                            np.testing.assert_allclose(pose[rows], frame[rows], atol=1.e-5)
                        else:
                            assert not pose[rows].any()
                g.advance(dt, dict(orbit=True))
                assert g.portrait is None and state(g) == before
            path.append(state(g))
            if g.grounded:
                break
        assert g.grounded and g.mount and not g.falls
        return path

    uninterrupted = flight()
    for pause in (1, len(uninterrupted)//2, len(uninterrupted)-2):
        assert flight(pause) == uninterrupted

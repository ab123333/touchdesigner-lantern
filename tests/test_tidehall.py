"""Fall, turn and save using the same fixed steps as the public coast controller."""
import json
import math
from pathlib import Path
from runpy import run_path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / 'Court' / 'Region.npz'
M = run_path(str(ROOT / 'tools/court/source.py'))['load']()


@pytest.fixture
def coast(tmp_path):
    return M.Pilgrimage(WORLD, tmp_path / 'save' / 'coast.json')


def at(g, p):
    g.x, g.y, g.z = p
    g.last_floor = g.y
    g.grounded = True
    g.held.clear()
    g._broadphase()
    g.refresh()
    g.advance(1/30, {})


def frames(g, count, **buttons):
    for _ in range(count):
        g.advance(1/30, buttons)


def press(g, key='use'):
    g.advance(1/30, {key: True})
    g.advance(1/30, {})


def travel(g, key='use'):
    press(g, key)
    assert g.motion
    for _ in range(128):
        g.advance(1/30, {})
        if not g.motion:
            return
    pytest.fail('passenger still in motion')


@pytest.mark.parametrize('key', ['use', 'snap', 'torch'])
def test_turn_carries_offset_and_camera_without_drift(coast, key):
    g = coast
    at(g, (15., 74., -514.))
    assert g.focus == 370 and not g.summitable
    yaw = g.yaw
    travel(g, key)
    assert (g.x, g.y, g.z) == pytest.approx((14., 74., -513.))
    assert g.yaw == pytest.approx(yaw-math.pi/2)
    assert g.floor(14., -508., 74.1) == 74.
    assert g.floor(20., -514., 74.1) < 73.
    assert g.chapel.on_stone(g) and g.prompt == 56
    travel(g, key)
    assert (g.x, g.y, g.z, g.yaw) == pytest.approx((15., 74., -514., yaw))
    assert g.floor(20., -514., 74.1) == 74.
    assert g.floor(14., -508., 74.1) < 73.
    assert not g.falls


def test_local_leaf_freezes_passenger_and_consumes_close(coast):
    g = coast
    at(g, M.TIDE_CENTRE)
    press(g, 'journal')
    assert g.map_open and not g.atlas and g.chapel.visiting
    press(g, 'ride')
    assert g.map_open and g.atlas and not g.mount
    press(g, 'ride')
    assert not g.atlas
    g.advance(1/30, {'journal': True, 'use': True, 'snap': True})
    assert not g.motion and not g.map_open
    frames(g, 4, use=True, snap=True)
    assert g.chapel.angle == 0 and not g.motion
    frames(g, 1)
    press(g)
    frames(g, 24)
    assert 0. < g.chapel.angle < math.pi/2
    press(g, 'journal')
    before = (g.clock, g.chapel.sway, g.chapel.angle, g.yaw)
    frames(g, 45, dy=-1., guard=True)
    assert before == (g.clock, g.chapel.sway, g.chapel.angle, g.yaw)
    data = M.court_palette(g)
    assert data[556, 1, 3] == 1 and data[538, 0, 2] == 0
    assert data[556, 0, 1] == pytest.approx(g.chapel.angle)
    assert np.isfinite(data).all()
    assert np.count_nonzero(data[54:65])
    press(g, 'journal')
    frames(g, 40)
    assert g.motion is None and g.chapel.angle == pytest.approx(math.pi/2)


def test_gap_spill_retries_at_safe_platform_only(coast):
    g = coast
    g.chapel.marks = 3
    g.chapel.angle = math.pi/2
    g.ashes = 2
    home = g.spawn
    at(g, (14., 74., -520.38))
    g.yaw = math.pi
    for _ in range(45):
        frames(g, 1, dy=-1.)
        if g.falls:
            break
    assert g.falls == 1 and g.hearth == 0 and g.spawn == home
    assert abs(g.x-5.) < .08 and abs(g.y-66.) < .08 and abs(g.z+533.15) < .08
    assert g.lost_ash == (*M.TIDE_RETRY, 2) and g.ashes == 0 and g.focus == 240
    assert g.chapel.marks == 3 and g.chapel.angle == 0 and g.chapel.gate == 1
    press(g)
    assert g.ashes == 2 and not g.lost_ash
    restored = M.Pilgrimage(WORLD, g.record)
    assert (restored.x, restored.y, restored.z) == home
    assert restored.ashes == 2 and restored.chapel.marks == 3 and not restored.lost_ash
    g.respawn()
    assert (g.x, g.y, g.z) == home


@pytest.mark.parametrize('phase', [0., 1.35, 3.21, 5.8])
def test_brake_moves_the_actual_bob_to_a_safe_side(coast, phase):
    g = coast
    at(g, (14., 74., -504.77))
    g.chapel.sway = phase
    press(g, 'snap')
    frames(g, 13)
    p = g.chapel.pendulum()
    assert abs(p[0]-14.) > 4.5 and g.chapel.brake > 3.
    assert math.dist(p, M.TIDE_PIVOT) == pytest.approx(5.47)
    at(g, (14., 74., -501.))
    frames(g, 64)
    assert p == pytest.approx(g.chapel.pendulum()) and not g.bell_hits
    frames(g, 90)
    assert g.bell_hits and g.hp < g.max_hp


def test_turn_and_brake_are_on_press_not_on_hold(coast):
    g = coast
    at(g, M.TIDE_CENTRE)
    frames(g, 134, snap=True)
    assert not g.motion and g.chapel.angle == pytest.approx(math.pi/2)
    at(g, (14., 74., -505.2))
    frames(g, 174, torch=True)
    assert not g.chapel.brake and not g.chapel.lockout


def test_gate_optional_pickup_reward_and_lift_rewind(coast):
    g = coast
    at(g, M.TIDE_GONG)
    assert g.focus != 373
    bottles = g.charges
    at(g, M.TIDE_RELIC)
    assert g.focus == 372
    press(g)
    press(g)
    assert g.charges == bottles + 1 and g.chapel.marks == 2
    at(g, M.TIDE_HANDLE)
    assert g.focus == 371 and list(g.chapel.walls())
    press(g)
    frames(g, 52)
    assert g.chapel.gate == 1 and not list(g.chapel.walls())
    at(g, M.TIDE_GONG)
    press(g, 'snap')
    assert g.chapel.ring > 5 and g.ashes == 3 and g.chapel.marks == 7
    frames(g, 2)
    press(g)
    assert g.ashes == 3
    at(g, (8., 82., -534.))
    assert g.prompt == 62
    travel(g)
    assert g.chapel.hoist == 16 and g.x == 8. and g.y == 82.
    at(g, (5., 82., -534.))
    travel(g)
    assert g.y == 66. and g.chapel.hoist == 0 and g.prompt == 61
    travel(g)
    assert g.y == 82. and g.chapel.hoist == 16.
    # Return to the lower landing on foot and call the cage back.
    at(g, M.TIDE_CAGE)
    assert g.prompt == 62
    travel(g)
    assert g.y == 66. and not g.chapel.hoist
    saved = M.Pilgrimage(WORLD, g.record)
    for _ in range(2):
        saved.respawn()
        assert saved.charges == bottles+1 and saved.chapel.marks == 7 and saved.ashes == 3
        assert not saved.chapel.hoist and not saved.chapel.angle and saved.chapel.gate == 1


def test_older_saves_and_invalid_marks_are_never_upgraded_to_rewards(coast):
    g = coast
    g.ashes = 5
    g.write_progress()
    data = json.loads(g.record.read_text())
    del data['choir']
    g.record.write_text(json.dumps(data))
    legacy = M.Pilgrimage(WORLD, g.record)
    assert not legacy.chapel.marks and legacy.ashes == 5
    for invalid in [True, -1, 4, 6, 8, 7.0, '7', None]:
        g.record.write_text(json.dumps(dict(data, choir=invalid)))
        fresh = M.Pilgrimage(WORLD, g.record)
        assert fresh.ashes == 0 and not fresh.chapel.marks

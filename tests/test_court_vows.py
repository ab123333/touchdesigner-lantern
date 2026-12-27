"""Timing, pose, counterplay and reset checks for the three new duels."""
import math
from pathlib import Path
from runpy import run_path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
COURT = ROOT / 'Court'
M = run_path(str(ROOT / 'tools/court/source.py'))['load']()
trial = run_path(str(ROOT / 'tools/court/trial.py'))


def fight(role, echo=True, half=True):
    g, f = trial['seat'](M, COURT, role, echo)
    if half:
        f.hp = f.max_hp // 2
    return g, f


def until(g, check, *, limit=270, buttons=None):
    for _ in range(limit):
        if check():
            return
        g.advance(1/60, buttons or {})
    pytest.fail('missing beat')


@pytest.mark.parametrize('role, offsets, slots', [
    (1, [0., 0., .52, 0., 0.], [96, 97, 98, 99, 100]),
    (2, [0., .517, 1.034], [104, 105, 106]),
    (3, [0., .433, .433], [110, 111, 112]),
])
@pytest.mark.parametrize('hz', [24, 60])
def test_visible_marks_and_separate_hit_times(role, offsets, slots, hz):
    g, f = fight(role, False)
    v = f.duel
    hits = {}
    seen = set()
    for n in range(4*hz):
        g.advance(1/hz, {})
        if v.prepared and not seen:
            data = M.court_palette(g)
            assert data[557, 0, 0] == role and data[557, 0, 1] == 1
            assert data[557, 2, 3] == len(v.prepared)
            assert not data[557, 1, 1] and np.isfinite(data).all()
        for mark in v.prepared + v.bursts:
            if not mark.hit:
                assert mark.clock < 0
            else:
                if mark.slot in hits:
                    continue
                hits[mark.slot] = g.clock
                data = M.court_palette(g)
                assert np.isfinite(data).all()
                assert np.count_nonzero(data[slots[mark.slot]])
            seen.add(mark.slot)
        if len(hits) == len(offsets):
            break
    assert seen == set(range(len(offsets))) == set(hits)
    assert hits[0] == pytest.approx([0., 2.2, 2.25, 2.38][role], abs=.066)
    assert [hits[k]-hits[0] for k in range(len(offsets))] == pytest.approx(offsets, abs=.048)
    assert g.hp < g.max_hp and g.alive


@pytest.mark.parametrize('role', [1, 2, 3])
@pytest.mark.parametrize('key', ['snap', 'torch'])
def test_answer_on_fresh_edge_works_once_and_preserves_the_torch(role, key):
    g, f = fight(role)
    v = f.duel
    until(g, lambda: v.open)
    assert g.duelling is f and v.great and v.cue(f) == 68
    data = M.court_palette(g)
    assert data[557, 1, 1] and np.count_nonzero(data[115])
    g.advance(1/60, {key: True})
    assert v.spent and not v.open and v.breaking > 2.3
    assert not v.prepared and not v.bursts and f.action == 'hurt'
    assert g.counter > 1.1 and g.lit and v.cue(f) == 69
    assert [k for k, i in g.combat_events].count('answer') == 1
    g.advance(1/60, {})
    data = M.court_palette(g)
    assert data[557, 2, 0] and np.count_nonzero(data[119])
    assert not v.answer(g, f, 4)
    # Stage another edict within this attempt. The ring must stay spent.
    v.begin(g, f, 4, M.VOW_EDICT[role])
    until(g, lambda: f.phase01 > .6)
    assert not v.open
    g.advance(1/60, {key: True})
    assert not any(k == 'answer' for k, _ in g.combat_events)
    g.respawn()
    assert not v.spent and not v.active and not v.bursts and g.duelling is None
    assert f.hp == f.max_hp and g.chapel.marks & M.OPEN_CHOIR


@pytest.mark.parametrize('key', ['snap', 'torch'])
def test_held_early_input_does_not_arm_the_counter(key):
    g, f = fight(3)
    v = f.duel
    until(g, lambda: v.great and f.phase01 > .22)
    until(g, lambda: f.phase01 > .65, buttons={key: True})
    assert g.lit and v.open and not v.spent
    until(g, lambda: f.phase01 > .91, buttons={key: True})
    assert not v.spent and not v.open
    g.advance(1/30, {})
    g.advance(1/30, {key: True})
    assert not v.spent and g.lit


def test_not_at_half_health_and_no_echo_from_relic_alone():
    g, f = fight(1, half=False)
    g.chapel.marks = 3
    f.hp = f.max_hp//2+1
    for _ in range(12):
        g.advance(1/30, {})
    assert f.duel.active and not f.duel.second
    f.hp -= 1
    until(g, lambda: f.duel.great and f.phase01 > .54)
    assert f.duel.second and not f.duel.open
    g.advance(1/60, {'snap': True})
    assert not f.duel.spent and f.action == 'windup'


def test_stars_commit_to_the_old_ground_position():
    g, f = fight(2)
    until(g, lambda: bool(f.duel.prepared))
    first = f.duel.prepared[0]
    xy = first.x, first.z
    until(g, lambda: len(f.duel.prepared) >= 2, buttons=dict(dx=1., dash=True))
    assert (first.x, first.z) == xy
    second = f.duel.prepared[1]
    assert math.dist(xy, (second.x, second.z)) > first.radius
    assert not first.inside(g.x, g.y, g.z)


def test_quake_is_a_moving_ring_and_a_leap_clears_it():
    wave = M.Omen(4, 0, .3, 1., 8., 5., 0., .29, 6.4, 18)
    wave.clock = .4
    assert wave.inside(1., 8., 7.2)
    assert not wave.inside(1., 8., 5.4)
    assert not wave.inside(1., 8.42, 7.2)
    fire = M.Omen(3, 0, .3, 1., 8., 5., 0., .52, 6.4, 18)
    assert fire.inside(1., 8., 7.2)
    assert not fire.inside(1., 8.6, 7.2)
    assert not fire.inside(1.65, 8., 7.2)
    assert not fire.inside(1., 8., 4.9)
    fire.kind = 1
    assert fire.inside(1., 8.6, 7.2)


@pytest.mark.parametrize('mode', ['journal', 'orbit'])
def test_map_and_observation_do_not_spend_the_window(mode):
    g, f = fight(1)
    until(g, lambda: f.duel.open)
    def measure():
        return g.clock, f.phase01, tuple(o.clock for o in f.duel.prepared)
    a = measure()
    g.advance(1/30, {mode: True})
    for _ in range(12):
        g.advance(1/30, {})
    assert measure() == a and f.duel.open
    g.advance(1/30, {mode: True, 'snap': True})
    assert measure() == a and not f.duel.spent
    g.advance(1/30, {})
    g.advance(1/30, {'snap': True})
    assert f.duel.spent


def test_retreat_clears_omens_but_a_slain_actor_stays_dead():
    g, f = fight(1)
    until(g, lambda: f.duel.open)
    g.x, g.y, g.z = M.OVERLOOK
    g.last_floor = g.y
    g.advance(1/30, {})
    assert g.duelling is None and f.hp == f.max_hp and not f.duel.active
    assert not f.duel.prepared and not f.duel.bursts
    f.hp = 0
    f._act('dead', .3)
    g.scars.add(4)
    g.respawn()
    assert not f.alive


@pytest.mark.parametrize('role', [1, 2, 3])
@pytest.mark.parametrize('echo', [False, True])
def test_full_fights_playable_without_required_choir(role, echo):
    result = trial['rehearse'](M, COURT, role, 30, echo)
    assert result['enemy'] == 0 and result['player'] > 0
    assert result['events'].get('answer', 0) == int(echo)
    assert not result['deaths'] and not result['falls']

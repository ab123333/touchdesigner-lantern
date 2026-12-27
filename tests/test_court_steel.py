"""Check the combat packets and mesh topology consumed by the steel effect."""
from pathlib import Path
from runpy import run_path
import struct

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
COURT = ROOT/'Court'
TOOLS = ROOT/'tools/court'
M = run_path(str(TOOLS/'source.py'))['load']()
trial = run_path(str(TOOLS/'trial.py'))


def test_hot_steel_is_one_draw_with_independent_rings():
    found = 0
    with (COURT/'Kingdom.site').open('rb') as site:
        magic, version, batches, _ = struct.unpack('<4I', site.read(16))
        assert magic == 0x43414952 and version == 4
        for _ in range(batches):
            zone, joint, material, vertices, indices = struct.unpack('<5i', site.read(20))
            if joint != 502:
                site.seek(72*vertices + 4*indices, 1)
                continue
            assert (zone, material, vertices, indices) == (2, 3, 280, 672)
            data = np.fromfile(site, '<f4', vertices*18).reshape(28, 10, 18)
            assert np.all(data[:, :, 13] > 1.)  # Emission is carried by UV2.x.
            ix = np.fromfile(site, '<u4', indices).reshape(28, 24)
            # No triangle may stretch across chips after they separate.
            assert np.all(ix//10 == np.arange(28)[:, None])
            expected = np.array([[i, i+5, i+1, i+1, i+5, i+6] for i in range(4)])
            assert np.all((ix % 10).reshape(28, 4, 6) == expected)
            found += 1
    assert found == 1


def strength(packet):
    return float(np.linalg.norm(packet[502, 0, :3]))


def check_grip(d):
    feet = d[28, 2, :3]
    sword = d[167]
    axis = sword[:, 1]
    assert np.linalg.norm(axis) == pytest.approx(1., abs=.001)
    guard = sword[:, 3] + .48*axis
    assert 1.05 < guard[1]-feet[1] < 2.
    assert np.linalg.norm(guard-feet) < 2.2


@pytest.mark.parametrize('hz', [24, 60, 120])
def test_sustained_guard_has_an_edge_without_enemy_damage(hz):
    g, foe = trial['seat'](M, COURT, 1, True)
    reader = trial['Reader']()
    for n in range(4*hz):
        g.advance(1./hz, reader.play(g, foe) if n < 3 else {'guard': True})
        if not any(k == 'block' for k, _ in g.combat_events):
            continue
        d = M.court_palette(g)
        check_grip(d)
        assert 0.04 < d[520, 1, 2] < .47
        assert strength(d) == 0. and foe.hp == foe.max_hp
        return
    pytest.fail('no block')


@pytest.mark.parametrize('role', [1, 2, 3])
@pytest.mark.parametrize('hz', [24, 60])
def test_counter_and_answer_reach_the_renderer_once_per_contact(role, hz):
    g, foe = trial['seat'](M, COURT, role, True)
    reader = trial['Reader']()
    observed = set()
    for n in range(21*hz):
        g.advance(1./hz, reader.play(g, foe))
        events = {k for k, _ in g.combat_events}
        contacts = events & {'hit', 'answer', 'parry'}
        if not contacts:
            continue
        d = M.court_palette(g)
        assert d[521, 0, 0] == pytest.approx(g.clock, abs=.0001)
        assert strength(d) > .07
        assert np.linalg.norm(d[502, :, 3] - d[28, 2, :3]) < 8.5
        if 'parry' in contacts:
            check_grip(d)
            assert d[520, 1, 2] > .47
        if 'answer' in contacts:
            assert d[557, 1, 2] > 1.
            assert 'answer' not in observed
        observed.update(contacts)
        if not foe.alive:
            break
    assert observed == {'parry', 'hit', 'answer'}
    assert not foe.alive

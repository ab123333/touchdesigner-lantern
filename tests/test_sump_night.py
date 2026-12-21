"""NightSump input replays. Use the real stage controller without a TD process."""
import math
from pathlib import Path
from runpy import run_path

import pytest

from tdmotion import sump


ROOT = Path(__file__).resolve().parents[1]
night = run_path(str(ROOT/'touchdesigner/storybook/sump/night.py'), init_globals=vars(sump))
NightSump, VIALS = night['NightSump'], night['VIALS']
walk = run_path(str(ROOT/'tools/sump_walk.py'))['walk']


def tick(game, frames=1, **buttons):
    events = []
    for _ in range(frames):
        game.advance(1/30, buttons)
        events.extend(game.combat_events)
    return events


def test_snap_only_ignites_while_keyboard_toggles_on_press():
    game = NightSump()
    assert not game.lit and game.flame == 0
    assert tick(game, 10, snap=True).count(('ignite',-1)) == 1
    assert game.lit and game.flame == 1
    tick(game, 5)
    assert ('ignite',-1) not in tick(game, snap=True)
    assert game.lit
    tick(game, 10, torch=True)
    assert not game.lit and game.flame == 0
    tick(game)
    assert tick(game, 10, torch=True).count(('ignite',-1)) == 1
    assert game.lit and game.flame == 1
    tick(game, journal=True)
    tick(game, torch=True)
    assert game.map_open and game.lit


def test_unlit_torch_restricts_lock_and_breaks_remote_target():
    game = NightSump()
    tick(game, 35, dy=-1.)
    tick(game, lock=True)
    assert game.locked == -1
    tick(game, torch=True)
    tick(game, lock=True)
    assert game.locked >= 0
    f = game.foes[game.locked]
    assert math.hypot(f.x-game.x,f.z-game.z) > 2.5
    tick(game, torch=True)
    tick(game)
    assert not game.lit and game.locked == -1
    tick(game, 18, dy=-1.)
    tick(game, lock=True)
    assert game.locked >= 0  # Nearby patrols can still be fought in darkness.


@pytest.mark.parametrize('style,expected', [
    ('raised','block'), ('timed','parry'), ('back','hurt'),
])
def test_real_patrol_strike_against_guard(style,expected):
    game = NightSump()
    tick(game, 48, dy=-1.)
    if style == 'back':
        tick(game, look_x=math.pi/game.MOUSE_RADIANS)
    for _ in range(100):
        # A late guard responds to the release of the weapon, not the tell.
        release = any(f.action == 'attack' for f in game.foes)
        events = tick(game, guard=style != 'timed' or release)
        strikes = [i for name,i in events if name == 'strike']
        if strikes:
            break
    assert len(strikes) == 1 and (expected,strikes[0]) in events
    foe = game.foes[strikes[0]]
    if style == 'back':
        assert game.hp < game.max_hp
    else:
        assert game.hp == game.max_hp and 0 < game.stamina < game.max_stamina
        if style == 'timed':
            assert foe.action == 'hurt' and game.hit_pause > 0
        else:
            assert foe.action == 'attack' and game.hit_pause == 0


def test_short_run_key_rolls_on_release_long_hold_sprints():
    tap, run, walk_only = NightSump(), NightSump(), NightSump()
    tick(tap, 3, run_key=True)
    assert tap.action == 'idle'
    assert ('dodge',-1) in tick(tap)
    assert tap.action == 'dodge' and tap.invulnerable == 0
    tick(tap, 3)
    assert tap.invulnerable > 0
    tick(run, 16, run_key=True, dy=-1.)
    tick(walk_only, 16, dy=-1.)
    assert run.z > walk_only.z and run.stamina < walk_only.stamina
    assert ('dodge',-1) not in tick(run)
    assert run.action == 'idle'


def test_drinking_spends_one_charge_on_swallow_and_rest_refills():
    game = NightSump()
    tick(game, 48, dy=-1.)
    for _ in range(120):
        tick(game)
        if game.hp < game.max_hp and game.action == 'idle':
            break
    # Retreat to the entrance lamp after recovering from an actual hit.
    tick(game, 31, dy=1.)
    tick(game, 6, dx=-1.)
    assert game.prompt == 1 and game.charges == 1
    wounded = game.hp
    tick(game, 16, heal=True)
    assert game.action == 'drink' and game.charges == 1 and game.hp == wounded
    assert tick(game, 15, heal=True).count(('heal',-1)) == 1
    assert wounded < game.hp <= game.max_hp and game.charges == 0
    assert ('rest',-1) in tick(game, use=True)
    assert game.charges == 1 and game.hp == game.max_hp
    tick(game, 30, heal=True)
    assert game.charges == 1  # Full health cannot waste a dose.


def test_both_spur_routes_to_vials_rejoin_the_full_level():
    game = NightSump()

    def collect(index):
        assert game.prompt == 16
        assert math.dist((game.x,game.y,game.z), VIALS[index]) < .25
        assert tick(game, 2, use=True).count(('bottle',-1)) == 1
        assert index in game.vials and game.charges == 1+len(game.vials)
        assert game.prompt != 16

    for buttons in walk(game, collect=True):
        if not game.vials and game.y == -5 and abs(game.x+13) < .1 and abs(game.z-16) < .2:
            # Turn south along the service ladder landing, then retrace.
            tick(game, 26, dy=1.)
            collect(0)
            tick(game, 26, dy=-1.)
        if len(game.vials) == 1 and game.y == -10 and abs(game.x-8) < .1 and abs(game.z) < .2:
            # Follow the north drain and round its corner to the second vial.
            tick(game, 46, dy=-1.)
            tick(game, 20, dx=-1.)
            collect(1)
            tick(game, 20, dx=1.)
            tick(game, 46, dy=1.)
        tick(game, **buttons)
    assert game.vials == {0,1} and game.charges == 3
    assert game.won and game.deaths == game.falls == 0 and len(game.found) == 3

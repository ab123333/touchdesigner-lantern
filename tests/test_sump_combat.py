"""Exercise the optional patrols using the same frame inputs as TouchDesigner."""
import math
from pathlib import Path
from runpy import run_path

import pytest

from tdmotion.sump import SumpGame


walk = run_path(str(Path(__file__).resolve().parents[1] / 'tools/sump_walk.py'))['walk']
DT = 1/30


def hold(game, frames, **buttons):
    events = []
    for _ in range(frames):
        game.advance(DT, buttons)
        events.extend(game.combat_events)
    return events


def hub():
    game = SumpGame(combat=True)
    hold(game, 48, dy=-1.)
    return game


def test_optional_patrols_and_non_hostile_guide():
    baseline = SumpGame()
    hold(baseline, 15, attack=True, dodge=True, lock=True)
    assert not baseline.foes and baseline.guide is None and baseline.action == 'idle'
    game = SumpGame(combat=True)
    assert len(game.foes) == 4
    hold(game, 15, dy=-1.)
    hold(game, 6, dx=1.)
    assert game.prompt == 15
    assert ('talk', -1) in hold(game, 1, use=True)
    assert game.talk > 0
    hold(game, 190)
    assert game.talk == 0 and game.hp == game.max_hp
    hold(game, 26, heavy=True)
    assert game.guide.alive and game.guide.hp == game.guide.max_hp


def test_patrols_keep_to_their_decks_and_disengage_on_retreat():
    game = hub()
    assert any(f.action == 'chase' for f in game.foes)
    hold(game, 50, dy=1.)
    for _ in range(360):
        game.advance(DT, {})
        for f in game.foes:
            assert game.floor(f.x, f.z, f.y+.05) == f.y
            assert not any(l < f.x < r and b < f.z < t and y <= f.y < h
                           for l,r,b,t,y,h in game._walls)
    assert game.hp == game.max_hp
    assert all(f.action == 'patrol' and f.travel > 0 for f in game.foes)


def test_lock_cycles_and_strafe_faces_target_in_third_person():
    game = hub()
    hold(game, 1, wide=True)
    assert game.first
    hold(game, 1, lock=True)
    original = game.locked
    assert original >= 0 and not game.first
    hold(game, 1, cycle=True)
    assert {game.locked,original} == {0,1}
    hold(game, 12, look_x=50, turn=1.)
    f = game.foes[game.locked]
    assert game.yaw == pytest.approx(math.atan2(f.x-game.x, f.z-game.z), abs=.05)
    x,z = game.x,game.z
    hold(game, 4, dx=1.)
    assert math.hypot(game.x-x, game.z-z) > .4
    target = math.atan2(f.x-game.x, f.z-game.z)
    assert math.cos(game.heading-target) > .98 and math.cos(game.yaw-target) > .98
    hold(game, 1, lock=True)
    assert game.locked == -1


def test_shut_gate_blocks_targeting_and_damage():
    # Isolate a swing on opposite sides of the east shortcut. Both bodies
    # are in range, including when the gate blocks their sight line.
    game = SumpGame(combat=True)
    game.x,game.z,game.yaw = 5.,0.,math.pi/2
    f = game.foes[0]
    game.foes = [f]
    f.x,f.z = 6.8,0.
    f._act('recover',3.)
    hold(game, 15, lock=True,attack=True)
    assert game.locked == -1 and f.hp == f.max_hp
    game.short_e = True
    hold(game, 12)
    hold(game, 15, lock=True,attack=True)
    assert game.locked == 0 and f.hp < f.max_hp
    game.short_e = False
    hold(game, 2)
    assert game.locked == -1


@pytest.mark.parametrize('evade', [False, True])
def test_windup_allows_a_timed_dodge(evade):
    game = hub()
    events = []
    for _ in range(90):
        events.extend(hold(game, 1))
        if any(f.action == 'attack' for f in game.foes):
            break
    assert any(name == 'windup' for name,_ in events) and game.hp == game.max_hp
    hits = hold(game, 6, dodge=evade)
    assert any(name == 'strike' for name,_ in hits)
    if evade:
        assert game.action == 'dodge' and game.invulnerable > 0
        assert game.hp == game.max_hp and game.stamina < game.max_stamina
    else:
        assert game.action == 'hurt' and game.flash > 0 and game.hp < game.max_hp
    hold(game, 14)
    assert game.action == 'idle'


def test_heavy_swing_costs_more_and_hits_once_even_if_held():
    results = []
    for attack in ('attack','heavy'):
        game = hub()
        hold(game, 1, lock=True)
        hold(game, 14)
        target = game.locked
        f = game.foes[target]
        events = hold(game, 25, **{attack: True})
        assert events.count(('hit',target)) == 1
        results.append((f.max_hp-f.hp, game.max_stamina-game.stamina))
    assert all(a > b > 0 for a,b in zip(results[1],results[0]))


def test_buffered_combo_exhaustion_and_recovery():
    game = SumpGame(combat=True)
    events = []
    for n in range(3):
        events.extend(hold(game, 1, attack=True))
        events.extend(hold(game, 9 if n == 0 else 10))
        assert game.combo == n+1
    assert events.count(('light',-1)) == 3
    for _ in range(9):
        events.extend(hold(game, 1, attack=True))
        events.extend(hold(game, 14))
    assert ('empty',-1) in events and 0 <= game.stamina < 30
    hold(game, 180)
    assert game.stamina == game.max_stamina and not game.combo


def test_death_returns_to_last_lamp_and_rest_replenishes():
    game = SumpGame(combat=True)
    hold(game, 17, dy=-1.)
    hold(game, 6, dx=-1.)
    assert ('rest',-1) in hold(game, 1, use=True)
    lamp = game.spawn
    hold(game, 6, dx=1.)
    hold(game, 31, dy=-1.)
    for _ in range(600):
        hold(game, 1)
        if not game.alive:
            break
    assert game.hp == 0 and game.action == 'dead' and game.deaths == 1
    assert ('respawn',-1) in hold(game, 60)
    assert (game.x,game.y,game.z) == pytest.approx(lamp)
    assert game.hp == game.max_hp and game.falls == 0
    hold(game, 15, attack=True)
    assert game.stamina < game.max_stamina
    hold(game, 1, use=True)
    assert game.stamina == game.max_stamina


def clear_patrol(game, count):
    """Send normal input pulses between route waypoints, then face north."""
    events = []
    for frame in range(240):
        if game.kills == count and game.action == 'idle':
            break
        events.extend(hold(game, 1, lock=game.locked < 0 and game.kills < count,
                           attack=frame % 15 == 0 and game.kills < count))
    assert game.kills == count and game.locked == -1
    hold(game, 1, look_x=-game.yaw/game.MOUSE_RADIANS)
    return [i for name,i in events if name == 'kill']


@pytest.mark.parametrize('fight,night', [(False,False), (True,False), (True,True)])
def test_full_level_with_or_without_fighting(fight, night):
    if night:
        path = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/sump/night.py'
        game = run_path(str(path), init_globals={'SumpGame':SumpGame})['NightSump']()
        hold(game,1,torch=True)  # The torch extends the range of lock-on.
    else:
        game = SumpGame(combat=True)
    defeated = []
    for b in walk(game, collect=True):
        if fight:
            if not defeated and game.y == 0 and game.z >= -2.6:
                defeated.extend(clear_patrol(game, 2))
            elif len(defeated) in (2,3):
                f = game.foes[len(defeated)]
                if game.y == f.y and math.hypot(f.x-game.x,f.z-game.z) < 2.6:
                    defeated.extend(clear_patrol(game, len(defeated)+1))
        game.advance(DT,b)
    assert game.won and game.short_e and game.short_w and len(game.found) == 3
    assert game.deaths == game.falls == 0 and game.locked == -1
    assert sorted(defeated) == ([0,1,2,3] if fight else [])
    assert all(f.alive != fight for f in game.foes)


def duel(index, distance=1.2, cls=SumpGame):
    """Isolate one patrol at its normal post, facing a stationary player."""
    game = cls(combat=True)
    f = game.foes[index]
    game.foes = [f]
    game.x,game.y,game.z = f.x,f.y,f.z+distance
    game.last_floor = game.y
    game.yaw = game.heading = math.pi
    f.heading = 0.
    f._act('chase')
    return game,f


@pytest.mark.parametrize('index,style,hits', [
    (0,'double',2), (1,'slam',1), (2,'thrust',1), (3,'sweep',1),
])
def test_strikes_follow_their_tells_and_leave_recovery_time(index,style,hits):
    game,f = duel(index, 2.84 if style == 'thrust' else 1.2)
    start_z = f.z
    blows = []
    for frame in range(120):
        events = hold(game,1)
        if frame == 0:
            assert f.action == 'windup' and f.pattern == style
        if ('strike',0) in events:
            assert f.action == 'attack' and f.phase01 >= .32
            blows.append((frame/30,f.beat))
        if f.action == 'recover':
            break
    assert f.action == 'recover' and f.action_duration > 1.
    assert game.hp == game.max_hp-hits*f.damage
    assert [beat for _,beat in blows] == list(range(hits))
    assert blows[0][0] > (.7 if style != 'slam' else 1.4)
    if style == 'thrust':
        assert f.z-start_z == pytest.approx(1.18, abs=.02)
    else:
        assert f.z == start_z


@pytest.mark.parametrize('index,connects', [(1,False), (2,False), (3,True)])
def test_flanking_beats_straight_attacks_but_not_the_sweep(index, connects):
    game,f = duel(index)
    # Move sideways after the directional tell has committed to its axis.
    hold(game,1)
    while f.action == 'windup' and f.phase01 < .72:
        hold(game,1)
    game.x,game.z = f.x+1.3,f.z
    hold(game,20)
    assert (game.hp < game.max_hp) == connects


def test_dodge_has_vulnerable_startup_and_landing():
    game = SumpGame(combat=True)
    hold(game,1,dodge=True)
    assert game.action == 'dodge' and game.invulnerable == 0
    hold(game,4)
    assert game.invulnerable > 0
    hold(game,7)
    assert game.action == 'dodge' and game.invulnerable == 0
    assert not hold(game,1,attack=True)
    hold(game,5)
    assert game.action == 'idle'


def test_heavy_commitment_delays_dodge_and_resists_stagger():
    game = SumpGame(combat=True)
    hold(game,11,heavy=True)
    assert game.armored
    energy = game.stamina
    hold(game,1,dodge=True)
    assert game.action == 'heavy' and game.stamina == energy
    hold(game,10)
    assert not game.armored
    hold(game,1,dodge=True)
    assert game.action == 'dodge' and game.stamina < energy


@pytest.mark.parametrize('attack,interrupted', [('attack',False), ('heavy',True)])
def test_slam_can_be_interrupted_with_a_heavy_attack(attack,interrupted):
    game,f = duel(1)
    hold(game,27)
    assert f.armored
    for _ in range(16):
        if ('hit',0) in hold(game,1,**{attack:True}):
            break
    assert f.hp < f.max_hp and (f.action == 'hurt') == interrupted


def test_deflection_cancels_followup_and_preserves_stun():
    class Parry(SumpGame):
        def _deflect(self, i, f):
            f._act('hurt',1.)
            return True

    game,f = duel(0,cls=Parry)
    events = hold(game,45)
    assert events.count(('strike',0)) == 1 and game.hp == game.max_hp
    assert f.action == 'hurt'

"""Replay controller and normalized fingertip samples without TouchDesigner."""
import math

import pytest

from tdmotion.dragon_game import DragonGame


def fingertips(x, y, ratio):
    # Invert the actual 1280 by 720 letterbox, independently of the game.
    midpoint = .5 + (x-792.5)*720/992/1280
    gap = ratio*48/1280
    return midpoint-gap, y/992, midpoint+gap, y/992, ratio


def raise_fan(game, dt=1/60):
    for _ in range(math.ceil(6/dt)):
        if game.phase == 2:
            return
        game.advance(dt, {'use': True, 'dy': -1 if game.lift < .58 else 0})
    pytest.fail(f'Paper missed the nose at lift={game.lift}, x={game.paper_x}')


def test_first_gust_and_walk_limits():
    g = DragonGame()
    assert (g.x, g.y, g.face, g.paper_x, g.paper_y) == (183., 768., 1., 520., 602.)
    assert g.sniff == g.blast == -1. and not g.ready and not g.won
    g.advance(.25, {})
    assert not g.events
    g.advance(1/60, {'use': True})  # Tap once to step up to the wheel.
    g.advance(.80, {})
    assert g.x == 250. and g.ready and not g.gripped
    assert g.paper_x > 540. and g.paper_y < 580.
    g.advance(2., {})
    assert (g.paper_x, g.paper_y) == (520., 602.)
    g.advance(3., {'dx': 1.})
    assert g.x == 320. and g.y == DragonGame.floor(320.) and g.ready
    g.advance(1., {'dx': -1.})
    assert g.face == -1. and not g.ready and g.phase == 0
    assert g.y == 768. and g.step_cycle > 0.


@pytest.mark.parametrize('x, y', [(220, 768), (228, 768), (281.5, 771), (335, 774),
                                 (810, 774), (1380, 774), (1430, 761), (1480, 748), (1518, 748)])
def test_walk_surface(x, y):
    assert DragonGame.floor(x) == pytest.approx(y)


@pytest.mark.parametrize('fps', [15, 24, 30, 60, 120])
def test_button_replay(fps):
    g = DragonGame()
    events = []
    for _ in range(15*fps):
        if g.phase < 2:
            buttons = {'use': True, 'dy': -1. if g.lift < .58 else 0.}
        else:
            buttons = {'dx': 1.}  # Even holding right cannot cross early.
        old = g.x
        g.advance(1/fps, buttons)
        assert abs(g.x-old) <= 185./fps+1.e-6
        if 2 <= g.phase < 5:
            assert g.x == 250.
        if g.phase >= 2:
            assert not g.gripped and (g.paper_x, g.paper_y) == (735., 443.)
        events.extend(g.events)
        if g.won:
            break
    assert events == ['ready', 'grip', 'near', 'sniff', 'sneeze', 'bell', 'lock', 'win']
    assert (g.phase, g.x, g.y, g.door) == (6, 1518., 748., 1.)
    assert g.speed == 0. and 11. < g.clock < 11.5
    g.advance(.5, {'dx': -1.})
    assert not g.events and g.won and g.x == 1518.
    assert g.win_age == pytest.approx(.5)


def test_hand_auto_approach_capture_hysteresis_and_release_after_catch():
    g = DragonGame()
    g.advance(.15, {}, fingertips(420., 650., .75))
    assert g.hover and not g.gripped
    assert (g.hand_x, g.hand_y) == pytest.approx((420., 650.))
    g.advance(.5, {}, fingertips(420., 650., .22))
    assert g.x == 250. and g.gripped and g.hand_grip
    assert g.events == ['ready', 'grip']
    events = []
    for i in range(1, 101):
        # Motion is relative to the grab, even after leaving the pick area.
        t = min(i/30, 1.)
        sample = fingertips(420.+255.*t, 650.-139.2*t, .40 if i % 2 else .24)
        g.advance(1/30, {}, sample)
        events.extend(g.events)
        if g.phase == 2:
            break
        assert g.gripped
    assert events == ['near', 'sniff']
    assert g.phase == 2 and not g.hand_grip and not g.gripped
    g.advance(.1, {}, fingertips(420., 650., .8))
    assert g.sniff >= .1 and g.phase == 2
    g.advance(1.3, {})
    assert g.phase == 5 and g.events == ['sneeze', 'bell', 'lock']
    g.advance(8., {'dx': 1.})
    assert g.won and g.events == ['win']


@pytest.mark.parametrize('lost', [None, (), (.3, .3, .3, .3, float('nan')),
                                 (.2, float('inf'), .2, .3, .24)])
def test_tracking_loss_does_not_move_the_fan_or_award_a_catch(lost):
    g = DragonGame()
    g.advance(.45, {}, fingertips(420, 650, .2))
    g.advance(.6, {}, fingertips(420, 510, .2))
    held = (g.lift, g.paper_x, g.paper_y)
    assert g.gripped and g.near
    g.advance(.10, {}, lost)
    assert g.gripped and (g.lift, g.paper_x, g.paper_y) == held
    g.advance(.12, {}, lost)
    assert not g.gripped and g.events == ['release']
    assert 0. < g.lift < held[0] and g.sniff == -1.
    g.advance(.3, {}, fingertips(420, 510, .2))
    assert not g.gripped
    g.advance(.1, {}, fingertips(420, 510, .80))
    g.advance(.1, {}, fingertips(420, 510, .2))
    assert g.gripped


def test_pinch_elsewhere_and_large_tracking_jump():
    g = DragonGame()
    g.advance(.5, {}, fingertips(1100, 700, .2))
    assert g.x == 183. and not g.hover and not g.gripped
    g.advance(.5, {}, fingertips(316, 683, .2))
    assert g.gripped
    g.advance(.05, {})
    g.advance(.05, {}, fingertips(316, 425, .2))
    assert not g.gripped and not g.lift


def test_overshoot_and_weak_gust_can_be_retried():
    g = DragonGame()
    g.advance(3., {'use': True, 'dy': -1.})
    assert g.lift == 1. and g.phase == 1 and not g.near
    assert g.events.count('high') == 1 and 600. < g.paper_x < 640. and g.paper_y < 400.
    g.advance(.35, {})
    assert g.events == ['release'] and .50 < g.lift < .60
    assert not g.near and g.phase == 1
    g.advance(3., {})
    assert (g.paper_x, g.paper_y) == (520., 602.)
    g.advance(.5, {'use': True, 'dy': -1.})
    drift = []
    for _ in range(240):
        g.advance(1/60, {'use': True})
        drift.append(g.paper_x)
    assert max(drift)-min(drift) > 40. and g.sniff == -1.
    raise_fan(g)
    assert g.phase == 2


def test_lowering_from_the_mane_lands_on_the_nose():
    g = DragonGame()
    g.advance(2.5, {'use': True, 'dy': -1.})
    g.advance(.78, {'use': True, 'dy': 1.})
    assert g.lift == pytest.approx(.5788) and g.near
    g.advance(2., {'use': True})
    assert 'sniff' in g.events and 'sneeze' in g.events


def test_pause_and_mechanical_timing():
    g = DragonGame()
    raise_fan(g, 1/120)
    g.advance(0., {})
    still = vars(g).copy()
    g.advance(0., {'dx': 1., 'dy': 1., 'use': True}, fingertips(320, 720, .18))
    assert vars(g) == still and not g.events
    assert g.sniff == 0. and g.blast == -1.
    for delay, event, phase in ((.50, 'sneeze', 3), (.48, 'bell', 4), (.37, 'lock', 5)):
        g.advance(delay-.001, {'dx': 1.})
        assert not g.events and g.phase == phase-1
        g.advance(.001, {'dx': 1.})
        assert g.events == [event] and g.phase == phase and g.x == 250.
    assert g.blast == pytest.approx(.85)
    g.advance(.30, {})
    assert g.door == pytest.approx(.5)
    g.advance(.31, {})
    assert g.door == 1. and not g.won

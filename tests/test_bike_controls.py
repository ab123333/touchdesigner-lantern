"""Feed simulated CHOP channels and XINPUT_STATE to the actual campaign mapper."""
import struct
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace as NS

import pytest


BOOK = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook'
Campaign = run_path(str(BOOK / 'chapters.py'), init_globals={
    'onStart': None, 'onFrameStart': None,
})['Campaign']
BikeControls = run_path(str(BOOK / 'bike/controls.py'))['BikeControls']


@pytest.fixture
def ride():
    c = Campaign.__new__(Campaign)
    c.room = NS(shortcuts=NS(fetch=lambda _: set(), store=lambda *_: None))
    pad, keyboard = defaultdict(lambda: None), defaultdict(lambda: None)
    c.game = NS(op={'dualsense_raw': pad, 'keyboard': keyboard}.__getitem__,
                par=NS(Keyboard=True, Invertattacky=False, Jumpbutton=NS(eval=lambda: 'b2'),
                       Attackbutton=NS(eval=lambda: 'b1'), Dashbutton=NS(eval=lambda: 'b3')))
    rider = BikeControls()
    rider.xinput.poll = None

    def frame(*keys, buttons=(), ps=False, x=0., y=0., dt=1/60):
        keyboard.clear()
        keyboard.update({'k' + k: [1.] for k in keys})
        pad.clear()
        pad.update(connected=[float(ps)], lx=[x], ly=[y])
        pad.update({'b' + str(i): [1.] for i in buttons})
        return rider.read(c.game, c.buttons(), dt)

    return rider, frame


def test_keyboard_entry_jump_release_and_reload_edges(ride):
    rider, f = ride
    assert f('e') == (set(), False, False)
    assert not rider.pad
    assert f('w', 'a', 'space')[0] == {'w', 'a', ' '}
    assert f('s', 'd', 'b', 'e')[0] == {'s', 'd', 'b', 'e'}
    assert f('z')[0] == {' '}
    assert f('r', 'w') == (set(), False, True)
    assert f('r') == (set(), False, False)
    f()
    assert f('r', 'm') == (set(), True, False)


def test_ps_buttons_brake_priority_and_disconnect(ride):
    rider, f = ride
    assert not f(ps=True, buttons=[1])[0]
    assert rider.pad == 'ps'
    assert f(ps=True, buttons=[2, 8], x=-.9, y=-.4)[0] == {'a', 'w', ' '}
    assert f(ps=True, buttons=[1, 4, 7, 8], x=.8)[0] == {'d', 's', 'e', 'b'}
    assert f(ps=False, buttons=[1, 4, 7, 8], x=.8)[0] == set()
    assert not rider.pad
    assert f(ps=True, buttons=[10, 8]) == (set(), True, False)


def test_stick_direction_and_dead_zone(ride):
    _, f = ride
    assert f(ps=True, x=-.25, y=.22)[0] == set()
    assert f(ps=True, x=-.7, y=.7)[0] == {'a', 'w'}
    assert f(ps=True, x=-.25, y=.22)[0] == {'a', 'w'}
    assert f(ps=True, x=.18, y=-.14)[0] == set()
    assert f(ps=True, x=.8, y=-.8)[0] == {'d', 's'}


def test_ps_shoulders_require_a_full_hold_and_release(ride):
    rider, f = ride
    assert not rider.help
    f('q')
    assert rider.help
    f()
    assert not rider.help
    f(ps=True, buttons=[5])
    assert rider.help
    def chord():
        result = f(ps=True, buttons=[5, 6], dt=.05)
        assert rider.help
        return result
    for _ in range(18):
        assert chord() == (set(), False, False)
    f(ps=True)
    assert sum(chord()[2] for _ in range(45)) == 1
    f(ps=True)
    assert sum(chord()[2] for _ in range(21)) == 1


def test_xinput_and_same_device_on_joystick_do_not_duplicate_actions(ride):
    rider, f = ride
    state = [0, 0, 0, 0, 0]

    def poll(slot, buffer):
        if slot != 2:
            return 1167
        struct.pack_into('<IHBBhhhh', buffer, 0, 5, *state, 0, 0)
        return 0

    rider.xinput.poll = poll
    f()
    assert rider.pad == 'xbox'
    state[:] = [0x1000, 0, 255, -30000, 0]
    assert f(ps=True, buttons=[1, 10]) == ({'a', 'w', ' '}, False, False)
    state[:] = [0xC000, 100, 128, 20000, 0]
    assert f()[0] == {'s', 'b', 'e', 'd'}
    state[:] = [0x0100, 0, 0, 0, 0]
    assert not f()[0] and rider.help
    state[:] = [0x0300, 0, 0, 0, 0]
    assert sum(f(dt=.05)[2] for _ in range(32)) == 1
    assert rider.help
    state[:] = [0x0010, 0, 0, 0, 0]
    assert f() == (set(), True, False)
    assert not rider.help
    rider.xinput.poll = lambda *_: 1167
    assert f('w') == ({'w'}, False, False)
    assert not rider.pad

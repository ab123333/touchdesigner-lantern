"""Exercise the keyboard and pad adapter without a camera operator."""
import math
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest

from tdmotion.knight_game import approach, deadzone
from tdmotion.storybook import BookInput, StorybookGame


ADAPTER = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/adapter.py'


def adapter():
    return runpy.run_path(str(ADAPTER), init_globals={
        'math': math, 'approach': approach, 'deadzone': deadzone,
        'BookInput': BookInput, 'StorybookGame': StorybookGame
    })


class Channels(dict):
    def __missing__(self, name):
        return None


def test_controller_and_keyboard_never_request_pose_data():
    api = adapter()
    sample = api['read_controls']
    pad = Channels(connected=[1.], b1=[1.], b2=[1.], b4=[1.], b6=[1.], lx=[.76], ly=[1.])
    keyboard = Channels(kj=[1.], kk=[1.], kl=[1.])
    pad['b5'] = [1.]
    def named(name):
        return SimpleNamespace(eval=lambda: name)
    g = SimpleNamespace(par=SimpleNamespace(Keyboard=True, Deadzone=.15, Invertattacky=False,
                            Jumpbutton=named('b2'), Dashbutton=named('b3'), Attackbutton=named('b1')),
                        op={'dualsense_raw': pad, 'keyboard': keyboard}.__getitem__)
    controls, connected = sample(g, 10.03)
    assert connected
    assert controls.jump and controls.dash and controls.attack and controls.throw
    assert controls.move == pytest.approx((.76-.15)/.85)
    assert controls.aim == 1.
    state = api['step_book'](.01, controls, True)
    assert state['camera_tracking'] == state['pose_active'] == 0.
    pad['connected'] = [0.]
    keyboard.update(ka=[1.], kj=[1.], kv=[1.], ks=[1.])
    local, connected = sample(g, 10.1)
    assert not connected
    assert (local.move, local.aim) == (-1., -1.)
    assert local.throw and not local.attack

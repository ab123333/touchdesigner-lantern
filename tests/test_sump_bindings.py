"""Drive the real Sump input mapper and NightSump with a simulated PLAY panel."""
import sys
import time
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace as NS

import pytest

from tdmotion import sump


SITE = Path(__file__).resolve().parents[1]/'touchdesigner/storybook/sump'
NightSump = run_path(str(SITE/'night.py'), init_globals=vars(sump))['NightSump']


class Campaign:
    def buttons(self):
        return {'accept': 'z' in self.keys, '1': False, 'menu': False,
                'dx': 0., 'dy': -float('w' in self.keys)}


SumpCampaign = run_path(str(SITE/'stage.py'), init_globals={
    'UnifiedCampaign': Campaign, 'onExit': lambda: None,
})['SumpCampaign']


@pytest.fixture
def play(monkeypatch):
    # Replace only TD's operator factory and the OS window. Mouse pulses,
    # keyboard mapping, input edges and the simulation run their normal code.
    monkeypatch.setitem(sys.modules, 'td', NS(panelexecuteDAT=object()))
    campaign = SumpCampaign.__new__(SumpCampaign)
    campaign.level = NightSump()
    campaign.connected = campaign.in_sump = True
    keys, pad = defaultdict(lambda: None), defaultdict(lambda: None)
    right = NS(val=0)
    panel = NS(path='/project1/knight_game/PLAY', panel=NS(rselect=right),
               par=NS(cursor=NS(eval=lambda: 'default')))
    nodes = {'keyboard':keys, 'dualsense_raw':pad, 'PLAY':panel}

    def create(kind, name):
        storage = {}
        nodes[name] = NS(par=NS(), store=storage.__setitem__, fetch=storage.get)
        return nodes[name]

    campaign.game = NS(op=nodes.get, create=create, par=NS(Keyboard=True))
    mouse = run_path(str(SITE/'mouse.py'))['SumpMouse']
    window = NS(center=lambda view: True, position=lambda: (640,360))
    monkeypatch.setitem(mouse.__init__.__globals__, 'PlayWindow', lambda title: window)
    campaign.mouse = mouse(campaign.game)
    campaign.mouse.window = window

    def frame(*held, click=None, active=True, modifiers=(), buttons=()):
        campaign.keys = held
        keys.clear()
        keys.update({'k'+key:[1] for key in held})
        pad.clear()
        pad.update({'b'+str(index):[1] for index in buttons})
        right.val = int('right' in held)
        window.foreground = lambda: (123,640,360) if active else None
        window.api = NS(GetAsyncKeyState=lambda vk: 0x8000 if vk in modifiers else 0)
        if click:
            pulse = next(node for node in campaign.mouse.presses.values()
                         if node.par.panelvalue == click)
            pulse.store('clicked', time.monotonic())
        b = campaign.buttons()
        campaign.level.advance(1/30,b)
        return b

    return campaign, frame


@pytest.mark.parametrize('key', ['space','z'])
def test_jump_never_arms_a_roll(play,key):
    c,frame = play
    b = frame(key)
    assert b['accept'] and not b['run_key']
    assert not c.level.grounded and c.level.vy > 0
    frame()
    assert c.level.action != 'dodge'


@pytest.mark.parametrize('key', ['shift','right','x'])
def test_sprint_before_mouse_capture_and_release_without_rolling(play,key):
    c,frame = play
    for _ in range(8):
        b = frame('w',key,modifiers=(0x10,) if key == 'shift' else ())
        assert b['dash'] and not b['run_key'] and not b['guard']
    assert c.mouse.view is None and c.level.speed > 5.
    frame()
    assert c.level.action == 'idle'


def test_one_frame_right_button_in_play_only(play):
    c,frame = play
    assert not frame('w','right',active=False)['dash']
    assert not frame('w',modifiers=(0x10,),active=False)['dash']
    assert not frame('w')['dash']
    assert frame('w','right')['dash']
    assert c.level.speed > 5.
    assert not frame('w')['dash']
    assert c.level.action == 'idle'


@pytest.mark.parametrize('modifiers,expected', [((), 'light'), ((0x10,), 'light'),
                                                ((0x11,), 'heavy')])
def test_attack_after_capture_and_modifier_choice(play,modifiers,expected):
    c,frame = play
    frame(click='lselect')
    assert c.mouse.view and c.level.action == 'idle'
    frame(click='lselect',modifiers=modifiers)
    assert c.level.action == expected


@pytest.mark.parametrize('key,action', [('c','dodge'), ('y','heavy')])
def test_dedicated_actions(play,key,action):
    c,frame = play
    frame(key)
    assert c.level.action == action


@pytest.mark.parametrize('timed,result', [(False,'block'),(True,'parry')])
def test_f_guards_without_jumping(play,timed,result):
    c,frame = play
    for _ in range(48):
        frame('w')
    for _ in range(90):
        if not timed or any(f.action == 'attack' for f in c.level.foes):
            b = frame('f')
            assert b['guard'] and not b['accept']
        else:
            frame()
        if any(event == result for event,_ in c.level.combat_events):
            break
    else:
        pytest.fail(f'F did not trigger {result}')
    assert c.level.grounded and c.level.hp == c.level.max_hp


def test_controller_circle_keeps_tap_roll_and_hold_run(play):
    c,frame = play
    for _ in range(12):
        assert frame('w',buttons=(3,))['run_key']
    assert c.level.speed > 5.
    frame()
    assert c.level.action == 'idle'
    frame(buttons=(3,))
    frame()
    assert c.level.action == 'dodge'

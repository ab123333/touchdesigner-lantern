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


stage = run_path(str(SITE/'stage.py'), init_globals={
    'UnifiedCampaign': Campaign, 'onExit': lambda: None,
})
SumpCampaign = stage['SumpCampaign']
SumpRenderer = stage['SumpRenderer']


def test_coast_receives_only_finished_frames_and_keeps_input_alive_on_timeout():
    calls, rendered = [], []
    host = NS(active=True, tick=lambda sample: calls.append(sample),
              status={'phase': 2}, frame=9)
    images = iter([(9, 'old'), (11, 'new'), (11, 'new')])

    def image(wait_ms=0):
        assert wait_ms == 3
        host.frame, pixels = next(images)
        return pixels

    host.image = image
    site = SumpRenderer.__new__(SumpRenderer)
    site.host, site.seen, site.ready = host, 9, True
    site.render = NS(store=lambda key, data: rendered.append((key, data)),
                     cook=lambda force: rendered.append(force))
    site.receive()  # The writer kept the lock through the timeout.
    assert not rendered and site.seen == 9 and site.ready
    site.receive()
    site.receive()
    assert calls == [(True, 0, False)] * 3
    assert rendered == [('palette', 'new'), True]
    assert site.seen == 11 and site.ready


@pytest.fixture
def play(monkeypatch):
    # Replace only TD's operator factory and the OS window. Mouse pulses,
    # keyboard mapping, input edges and the simulation run their normal code.
    monkeypatch.setitem(sys.modules, 'td', NS(panelexecuteDAT=object()))
    campaign = SumpCampaign.__new__(SumpCampaign)
    campaign.level = NightSump()
    campaign.site = NS(ready=True)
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


@pytest.mark.parametrize('key', ['shift','right'])
def test_sprint_before_mouse_capture_and_release_without_rolling(play,key):
    c,frame = play
    for _ in range(8):
        b = frame('w',key,modifiers=(0x10,) if key == 'shift' else ())
        assert b['dash'] and not b['run_key'] and not b['guard']
    assert c.mouse.view is None and c.level.speed > 5.
    frame()
    assert c.level.action == 'idle'


@pytest.mark.parametrize('key,buttons', [('x', ()), ('', (11,))])
def test_new_coast_mount_and_map_have_priority_over_sprint(play, key, buttons):
    c, frame = play
    root = SITE.parents[2]
    runtime = run_path(str(root/'tools/court/source.py'))['load']()
    c.level = runtime.Pilgrimage(root/'Court/Region.npz')
    b = frame(key, buttons=buttons)
    assert b['ride'] and not b['dash'] and not b['cycle']
    assert c.level.mount
    frame()
    frame(key, buttons=buttons)
    assert not c.level.mount
    frame()
    frame('q')
    frame()
    page = c.level.atlas
    b = frame(key, buttons=buttons)
    assert c.level.map_open and c.level.atlas != page and not b['cycle']


def test_loading_does_not_capture_the_pointer(play):
    c, frame = play
    c.site.ready = False
    b = frame('right', click='lselect')
    assert c.mouse.view is None and not b['dash']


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


@pytest.mark.parametrize('key,combo', [('o', ()), ('', (5, 14))])
def test_coast_camera_consumes_chord_and_release_in_both_orders(play, key, combo):
    c, frame = play
    root = SITE.parents[2]
    runtime = run_path(str(root/'tools/court/source.py'))['load']()
    s = c.level = runtime.Pilgrimage(root/'Court/Region.npz')
    if combo:
        frame(buttons=(5,))
    b = frame(key, buttons=combo)
    assert b['orbit'] and not b['guard'] and not b['journal']
    assert s.portrait and s.portrait.kind == s.portrait.HERO
    assert s.portrait.pad == bool(combo)
    t = s.clock
    for _ in range(5):
        frame(key, 'w', buttons=combo)
    if combo:
        frame(buttons=(14,))  # L1 released first.
    assert s.portrait.zoom > 0 and s.portrait.kind == s.portrait.HERO
    frame()
    frame('q' if not combo else '', buttons=(14,) if combo else ())
    assert not s.map_open and s.portrait.kind == s.portrait.SCENE
    frame()
    frame(key, buttons=combo)
    assert s.portrait is None and s.clock == t and not s.map_open
    if combo:
        frame(buttons=(14,))
        assert not s.map_open
        frame()
        frame(buttons=(5, 14))
        frame(buttons=(5,))  # Touchpad released first.
        frame()
        assert s.portrait.kind == s.portrait.HERO and not s.map_open
        frame(buttons=(5, 14))
        frame(buttons=(5,))
        assert not s.map_open and s.portrait is None
    frame()
    frame('q')
    assert s.map_open and s.portrait is None

@pytest.mark.parametrize('keys, buttons', [(('g',), ()), ((), (5, 1))])
def test_white_ring_uses_ignition_chord_and_consumes_guard_interact(play, keys, buttons):
    campaign, frame = play
    root = SITE.parents[2]
    m = run_path(str(root/'tools/court/source.py'))['load']()
    seat = run_path(str(root/'tools/court/trial.py'))['seat']
    g, f = seat(m, root/'Court', m.SMITH, True)
    campaign.level = g
    f.hp = f.max_hp//2
    for _ in range(70):
        frame()
        if f.duel.open:
            break
    assert f.duel.open
    b = frame(*keys, buttons=buttons)
    assert b['torch'] and not b.get('guard') and not b.get('use')
    assert g.lit and f.duel.spent and f.action == 'hurt'
    assert ('answer', 4) in g.combat_events
    frame(*keys, buttons=buttons)
    assert ('answer', 4) not in g.combat_events


def test_real_stage_routes_simulated_snap_and_pinch_to_separate_actions(monkeypatch):
    # No HID worker or camera. Feed a moving middle finger to the real detector,
    # then operate the bridge with the distinct forefinger-pinch input.
    root = SITE.parents[2]
    m = run_path(str(root/'tools/court/source.py'))['load']()
    hand = run_path(str(root/'tests/test_sump_snap.py'))
    seat = run_path(str(root/'tools/court/trial.py'))['seat']
    patterns = {}
    runtime = run_path(str(SITE/'stage.py'), init_globals={
        'UnifiedCampaign': Campaign, 'onExit': lambda: None, 'PATTERNS': patterns,
        'op': lambda _: None, 'time': time,
    })
    assert len(patterns) == len(set(patterns.values())) == 10
    assert patterns['vow_echo'][0] > patterns['vow_now'][0]
    for priority, taps in patterns.values():
        assert priority > 0 and all(0 <= max(a, b) <= 255 and min(a, b) >= 0
                                    and milliseconds > 0 for a, b, milliseconds in taps)
    cls = runtime['SumpCampaign']
    c = cls.__new__(cls)
    c.in_sump = True
    c.game = NS(op=lambda _: NS(par=NS()), par=NS(Active=True))
    c.site = NS(ready=True, draw=lambda s: None)
    c.chime = lambda k: None
    c.mouse = NS(window=None, view=None)
    c.hand_armed = False
    c.hand = NS(read=lambda *args: None)
    pulses = []
    c.vibrate = pulses.append
    sample = [hand['OPEN']]
    tick = [0]
    c.snap = hand['SnapDetector']()

    def detect(_, now):
        tick[0] += 1
        return c.snap.update(hand['hand'](sample[0]), tick[0]/30)
    monkeypatch.setattr(c.snap, 'read', detect)
    for role, pattern in [(1, 'vow_wing'), (2, 'vow_sky'), (3, 'vow_kiln')]:
        g, f = seat(m, root/'Court', role, True)
        f.hp = f.max_hp//2
        c.level = g
        c.snap.reset()
        sample[0] = hand['OPEN']
        pulses.clear()
        for _ in range(70):
            c.update({}, 1/30)
            if f.duel.open:
                break
        assert pattern in pulses and 'vow_now' in pulses
        for location in [hand['PRESS']]*4 + [hand['FLICK']]*4:
            sample[0] = location
            c.update({}, 1/30)
        assert f.duel.spent and g.lit and pulses.count('vow_echo') == 1
    g = c.level = m.Pilgrimage(root/'Court/Region.npz')
    g.x, g.y, g.z = m.TIDE_CENTRE
    g.last_floor = g.y
    g.refresh()
    c.snap.reset()
    sample[0] = hand['OPEN']
    for gap in (.87, .74, .23, .2):
        c.update({}, 1/30, (.5, .5, .5, .5, gap))
    assert g.motion and g.motion[0] == 'capstan' and not g.chapel.brake
    for _ in range(64):
        c.update({}, 1/30, (.5, .5, .5, .5, .2))
    assert g.motion is None and g.chapel.angle > 1.56

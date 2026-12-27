"""Regression checks for the online speedometer and offline return path."""
import json
from pathlib import Path
from runpy import run_path
import sys
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

HERE = Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/bike'


@pytest.fixture
def bike(monkeypatch):
    monkeypatch.setitem(sys.modules, 'td', NS(tdError=RuntimeError))
    env = run_path(str(HERE/'stage.py'), init_globals=dict(
        SumpCampaign=object, onExit=None, MAP=3, uniform=Mock(), json=json,
        time=NS(monotonic=lambda: 42.)))
    cls = env['BikeCampaign']
    c = cls.__new__(cls)
    c.bike = NS(loaded=True, executeJavaScript=Mock(), par=NS(reload=Mock()))
    c.bike_input = NS(read=Mock(return_value=(set(), False, False)), pad='', help=False, chord_age=0.)
    c.game = NS(op=lambda _: NS(panel=NS(lselect=NS(val=0))))
    c.bike_info = NS(text='')
    c.bike_screen = Mock()
    c.bike_keys = set()
    c.island = NS(clears=6)
    c.save = NS(failed=False, sync=Mock())
    c.open_chapter = Mock()
    c.vibrate = Mock()
    c.chime = Mock()
    c.bike_load()
    c.bike_poll_at = 0.
    return c


def test_intro_and_cached_speed_cannot_grant_stamp(bike):
    c = bike
    c.bike_info.text = 'title\tLanternNYC-33-25'
    c.poll_bike(40)
    assert c.bike_ready is None
    # The release site sometimes coasts to 7 mph before the first keypress.
    c.bike_info.text = 'title\t'+c.bike_token+'7'
    c.update({}, .02)
    assert c.bike_ready and c.island.clears == 6
    c.bike_input.read.return_value = ({'w'},False,False)
    c.update({}, .02)
    c.poll_bike(43)
    assert c.island.clears == 6
    for now, mph in ((44,4),(45,5),(46,8)):
        c.bike_info.text = 'title\t'+c.bike_token+str(mph)
        c.poll_bike(now)
        assert c.island.clears == (6 if mph<5 else 7)
    c.save.sync.assert_called_once_with(c.island)
    c.chime.assert_called_once_with('win')


def test_network_error_retry_and_exit_work_without_web_renderer(bike):
    c = bike
    c.bike.loaded = False
    c.bike_info.text = 'http_status\t503'
    c.update({}, .02)
    assert c.bike_error and c.bike_ready is None
    c.bike_input.read.return_value = (set(),False,True)
    c.update({}, .02)
    c.bike.par.reload.pulse.assert_called_once()
    assert not c.bike_error
    c.bike_input.read.return_value = (set(),True,False)
    c.update({}, .02)
    c.open_chapter.assert_called_once_with(3)
    assert c.island.clears == 6


def test_jump_release_and_brake_dispatch_only_changed_keys(bike):
    c = bike
    c.bike_ready = 39.
    for keys in ({'w',' '}, {'w',' '}, {'s'}):
        c.bike_input.read.return_value = (keys,False,False)
        c.update({}, .02)
    scripts = [call.args[0] for call in c.bike.executeJavaScript.call_args_list
               if 'KeyboardEvent' in call.args[0]]
    assert len(scripts) == 2
    assert '["keydown", " ", "Space"]' in scripts[0]
    assert '["keyup", " ", "Space"]' in scripts[1]
    assert '["keyup", "w", "KeyW"]' in scripts[1]
    assert '["keydown", "s", "KeyS"]' in scripts[1]


@pytest.mark.parametrize('crash', [False, True])
def test_return_discards_only_the_ride_and_unblocks_the_camera(bike, crash):
    c = bike
    page, overlay = c.bike, c.bike_screen
    page.par.audio = NS(menuIndex=1)
    page.par.active = page.par.alwayscook = page.par.autorestart = True
    page.cook = Mock(side_effect=RuntimeError if crash else None)
    page.unload = Mock()
    page.interactMouse = Mock()
    switch = NS(par=NS(index=4))
    panel = NS(u=NS(val=.25), v=NS(val=.78))
    c.game.op = {'PLAY': NS(panel=panel), 'ct5_switch': switch}.get
    mp = Mock()
    c.stop_ride.__globals__['op'] = lambda name: mp if name == '/project1/MediaPipe' else None
    camera = c.bike_camera = NS(par=NS(Active=False))
    c.room = NS(shortcuts=Mock())
    c.models = [NS(CameraHand=Mock())]
    c.island.fair = Mock()
    c.bike_mouse = True
    c.bike_keys = {'w', ' '}

    c.stop_ride()
    c.stop_ride()
    page.executeJavaScript.assert_called_once()
    sent = page.executeJavaScript.call_args.args[0]
    assert '["keyup", "w", "KeyW"]' in sent and '["keyup", " ", "Space"]' in sent
    page.interactMouse.assert_called_once_with(.25, .78, left=False)
    assert not (c.bike_keys or c.bike_mouse or page.par.active or page.par.alwayscook
                or page.par.autorestart or page.par.audio.menuIndex or switch.par.index)
    assert c.bike is c.bike_screen is c.bike_info is c.bike_input is None
    page.cook.assert_called_once_with(force=True)
    page.unload.assert_called_once()
    overlay.unload.assert_called_once()
    assert camera.par.Active and c.bike_camera is None and c.retry_at == 54.
    mp.unstore.assert_called_once_with('hand_pose_arrived')
    c.island.fair.hand.assert_called_once_with(None)
    c.room.shortcuts.store.assert_any_call('pressed', set())
    c.room.shortcuts.store.assert_any_call('pending', set())


def test_reload_while_pedalling_releases_web_keys_before_starting_over(bike):
    c = bike
    c.bike_ready = 39.
    c.bike_pedalled = True
    c.bike_keys = {'w'}
    c.bike_input.read.return_value = (set(), False, True)
    c.update({}, .02)
    assert '["keyup", "w", "KeyW"]' in c.bike.executeJavaScript.call_args.args[0]
    assert not c.bike_keys and not c.bike_pedalled and c.bike_ready is None
    c.bike.par.reload.pulse.assert_called_once_with()

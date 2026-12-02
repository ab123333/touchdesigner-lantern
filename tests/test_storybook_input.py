"""Exercise the same camera and pad adapter embedded in the native Script CHOP."""
import json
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


def landmarks(left, right, mirrored=False):
    points = [{'x': .5, 'y': .5, 'visibility': 1.} for _ in range(33)]
    for index, (x, y) in ((11, (.57,.4)), (12,(.43,.4)), (15,left), (16,right)):
        points[index].update(x=1.-x if mirrored else x, y=y)
    return points


@pytest.mark.parametrize('mirrored', [True, False])
def test_image_landmarks_distinguish_three_gestures_with_either_mirror(mirrored):
    recognize = adapter()['pose_gestures']
    assert recognize(landmarks((.57,.18), (.43,.66), mirrored)) == (True, 1., 0., 0.)
    assert recognize(landmarks((.72,.4), (.28,.4), mirrored)) == (True, 0., 1., 0.)
    assert recognize(landmarks((.56,.68), (.44,.67), mirrored)) == (True, 0., 0., 1.)
    assert recognize(landmarks((.72,.4), (.42,.4), mirrored))[2] < .1


def test_occluded_arm_cannot_open_bridge_or_raise_from_an_invisible_wrist():
    recognize = adapter()['pose_gestures']
    pts = landmarks((.57,.18),(.29,.4))
    pts[15]['visibility'] = .12
    assert recognize(pts) == (True, 0., 0., 0.)
    pts[16]['presence'] = .2
    assert recognize(pts) == (False, 0., 0., 0.)


class Packets:
    def __init__(self):
        self.arrival = 10.
        self.points = landmarks((.57,.18), (.43,.66))

    def fetch(self, key, default):
        assert key == 'retarget_pose_arrived'
        return self.arrival

    def op(self, name):
        assert name == 'pose_results'
        return SimpleNamespace(text=json.dumps({
            'poseResults': {'landmarks': [self.points] if self.points else []},
            'resolution': {'width': 1920,'height': 1080}
        }))


def test_stale_packets_and_empty_detection_fail_closed_then_reacquire():
    camera = adapter()['CameraPose']()
    packets = Packets()
    assert camera.read(packets, 10.01)[1] == 1.
    assert camera.read(packets, 10.5) == (False, 0., 0., 0.)
    packets.arrival = 10.6
    assert camera.read(packets, 10.61)[1] == 1.
    packets.arrival = 10.7
    packets.points = []
    assert camera.read(packets, 10.71) == (False, 0., 0., 0.)


class Channels(dict):
    def __missing__(self, name):
        return None


def test_only_camera_can_operate_poses_even_with_all_former_assist_buttons_held():
    api = adapter()
    sample = api['read_controls']
    packets = Packets()
    sample.__globals__['op'] = lambda path: packets
    pad = Channels(connected=[1.], b1=[1.], b2=[1.], b4=[1.], b6=[1.], lx=[.76], ly=[1.])
    keyboard = Channels(kj=[1.], kk=[1.], kl=[1.])
    pad['b5'] = [1.]
    def named(name):
        return SimpleNamespace(eval=lambda: name)
    g = SimpleNamespace(par=SimpleNamespace(Keyboard=True, Deadzone=.15, Invertattacky=False,
                            Jumpbutton=named('b2'), Dashbutton=named('b3'), Attackbutton=named('b1')),
                        op={'dualsense_raw': pad, 'keyboard': keyboard}.__getitem__)
    controls, connected = sample(g, 10.03)
    assert connected and controls.tracked
    assert controls.jump and controls.dash and controls.attack and controls.throw
    assert controls.move == pytest.approx((.76-.15)/.85)
    assert controls.aim == 1.
    assert (controls.raised, controls.spread, controls.low) == (1., 0., 0.)
    packets.arrival = None
    for page, mask in ((0,0), (1,0), (2,0), (2,1)):
        model = sample.__globals__['_game']
        model._open_page(page)
        model.mask = mask
        controls, _ = sample(g, 10.1)
        assert not controls.tracked
        assert (controls.raised, controls.spread, controls.low) == (0., 0., 0.)
        for _ in range(30):
            numbers = api['step_book'](1/60, controls, True)
        assert numbers['pose_active'] == numbers['camera_tracking'] == numbers['pose_charge'] == 0.
        assert model.mask == mask
    pad['connected'] = [0.]
    keyboard.update(ka=[1.], kj=[1.], kv=[1.], ks=[1.])
    local, connected = sample(g, 10.1)
    assert not connected and not local.tracked
    assert (local.move, local.aim, local.raised) == (-1., -1., 0.)
    assert local.throw and not local.attack


def test_lowering_requires_both_wrists_visible_in_frame_and_below_the_shoulders():
    recognize = adapter()['pose_gestures']
    pts = landmarks((.57,.69),(.43,.40))
    assert recognize(pts)[3] == 0.
    pts[16].update(y=.71, visibility=.2)
    assert recognize(pts)[3] == 0.
    pts[16].update(y=1.1, visibility=1.)
    assert recognize(pts)[3] == 0.
    pts[16].update(y=.72)
    assert recognize(pts)[3] == 1.

"""Synthetic MediaPipe hand packets, without TD, a microphone or a camera."""
import json
import math
from types import SimpleNamespace

import pytest

from tdmotion.sump_snap import SnapDetector


# Positions in palm lengths, y positive toward the fingertips. Thumb stays
# raised while the middle fingertip slides off and folds toward the palm.
OPEN = (0., 2.08)
PRESS = (.19, 1.27)
FLICK = (-.08, .60)
INDEX = (-.48, 1.88)


def hand(tip, *, aspect=1., angle=0., sign=1, size=.15, wrist=(.5, .56),
         index=INDEX, thumb=(.20, 1.27)):
    c, s = math.cos(angle), math.sin(angle)
    points = [{'x': wrist[0], 'y': wrist[1]} for _ in range(21)]
    for i, (x, y) in {0: (0., 0.), 4: thumb, 8: index, 9: (0., 1.), 12: tip}.items():
        points[i] = dict(x=wrist[0]+size*(sign*c*x+s*y)/aspect,
                         y=wrist[1]+size*(sign*s*x-c*y))
    return points


def prepare(d, now=0., dt=1/30):
    assert not d.update(hand(OPEN), now) and d.ready
    for i in range(1, 4):
        assert not d.update(hand(PRESS), now+i*dt)
    assert d.pinched
    return now+4*dt


@pytest.mark.parametrize('fps', [15, 24, 30, 60])
@pytest.mark.parametrize('aspect,angle,sign', [(16/9, 0., 1), (4/3, 1.26, -1), (1., -2.72, 1)])
def test_snap_one_edge_per_new_open_hand(fps, aspect, angle, sign):
    d = SnapDetector()
    inputs = [OPEN]*3+[PRESS]*4+[FLICK]*3
    expected = [8]
    # A bouncing finger and a prolonged closed hand must not rearm.
    inputs += [PRESS, FLICK, FLICK]*fps
    expected.append(len(inputs)+8)
    inputs += [OPEN]*3+[PRESS]*4+[FLICK]*4
    fired = []
    for i, pos in enumerate(inputs):
        t = i/fps
        sample = hand(pos, aspect=aspect, angle=angle, sign=sign,
                      wrist=(.5+.02*math.sin(t*2), .56), size=.16+.01*math.cos(t))
        if d.update(sample, t, aspect):
            fired.append(i)
            assert d.last_snap == t and d.state == 'cooldown'
        assert not d.update(sample, t, aspect)
    assert fired == expected


def test_standard_index_pinch_and_thumb_swipe_are_not_snaps():
    d = SnapDetector()
    for i, tip in enumerate([OPEN, PRESS, PRESS, PRESS, FLICK, FLICK, OPEN]):
        index = PRESS if 1 <= i <= 3 else INDEX
        assert not d.update(hand(tip, index=index), i/30)
    t = prepare(d, 1.)
    for i in range(10):
        assert not d.update(hand(PRESS, thumb=(.95, 1.20)), t+i/30)


@pytest.mark.parametrize('poses', [
    [PRESS, PRESS, PRESS, FLICK, FLICK],                    # began already pinching
    [OPEN, PRESS, FLICK, FLICK],                            # contact for a single sample
    [OPEN, PRESS, PRESS, OPEN, OPEN],                       # ordinary pinch release
    [OPEN, PRESS, PRESS, FLICK, PRESS, FLICK, FLICK],       # one bad frame
    [OPEN, PRESS, PRESS, (.18, 1.17), (.19, 1.03), (.18, .94),
     (.18, .90), (.18, .86), (.18, .82), (.18, .77), FLICK, FLICK],
])
def test_contact_and_fast_inward_motion_are_both_required(poses):
    d = SnapDetector()
    assert not any(d.update(hand(pose), i/30) for i, pose in enumerate(poses))
    assert d.last_snap is None


def test_translating_and_rotating_the_whole_hand_does_not_fire():
    d = SnapDetector()
    now = prepare(d)
    for i in range(12):
        assert not d.update(hand(PRESS, angle=i*.15, wrist=(.46, .48+.018*i)), now+i/30)
    assert d.pinched


def test_gap_lost_tracking_or_a_different_hand_disarms_contact():
    for replacement in (None, [], hand(FLICK, size=.019), hand(FLICK, size=.29),
                        hand(FLICK, wrist=(.8, .56)), hand(FLICK, angle=1.7)):
        d = SnapDetector()
        now = prepare(d)
        assert not d.update(replacement, now)
        assert not d.update(hand(FLICK), now+.033)
        assert not d.update(hand(FLICK), now+.066)
    d = SnapDetector()
    now = prepare(d)
    assert not d.update(hand(FLICK), now+.25)
    assert not d.update(hand(FLICK), now+.29)


def test_short_dropped_frame_is_allowed_but_stale_confirmation_is_not():
    d = SnapDetector()
    now = prepare(d)
    assert not d.update(hand(FLICK), now+.033)
    assert d.update(hand(FLICK), now+.066)
    now = prepare(d, 2.)
    assert not d.update(hand(FLICK), now)
    assert not d.update(hand(FLICK), now+.23)
    d.reset()
    assert not d.visible and d.state == 'idle' and d.last_snap is None


def test_cooldown_rejects_a_second_gesture_and_does_not_arm_on_held_contact():
    d = SnapDetector()
    seq = [OPEN, PRESS, PRESS, FLICK, FLICK]
    inputs = seq+seq+[PRESS]*30+[FLICK]*3
    assert [i for i, p in enumerate(inputs) if d.update(hand(p), i/30)] == [4]
    assert not d.pinched


class Camera:
    def __init__(self):
        self.stamp = None
        self.reads = 0
        self.dat = SimpleNamespace(text='')

    def fetch(self, key, default):
        assert key == 'hand_pose_arrived'
        return self.stamp

    def op(self, name):
        assert name == 'hand_results'
        self.reads += 1
        return self.dat

    def packet(self, stamp, hands, key='gestureResults'):
        self.stamp = stamp
        self.dat.text = json.dumps({key: {'landmarks': hands},
                                    'resolution': {'width': 1280, 'height': 720}})


@pytest.mark.parametrize('key', ['gestureResults', 'handResults'])
def test_dat_reuses_packet_time_and_never_confirms_on_duplicate_render(key):
    mp, d = Camera(), SnapDetector()
    for i, tip in enumerate((OPEN, PRESS, PRESS, PRESS, FLICK, FLICK)):
        mp.packet(10+i/30, [hand(tip, aspect=16/9)], key)
        assert d.read(mp, mp.stamp+.008) == (i == 5)
        assert not d.read(mp, mp.stamp+.017)
    assert mp.reads == 6 and d.visible and d.last_snap == mp.stamp
    assert not d.read(mp, mp.stamp+.25)
    assert not d.visible and not d.pinched


def test_dat_does_not_join_the_contact_and_release_of_different_hands():
    mp, d = Camera(), SnapDetector()
    for i, tip in enumerate((OPEN, PRESS, PRESS, PRESS, FLICK, FLICK)):
        mp.packet(i/30, [hand(tip, aspect=16/9)])
        packet = json.loads(mp.dat.text)
        label = {'categoryName': 'Left' if i < 4 else 'Right', 'score': .93}
        packet['gestureResults']['handednesses'] = [[label]]
        mp.dat.text = json.dumps(packet)
        assert not d.read(mp, mp.stamp)
    assert d.last_snap is None


def test_dat_empty_frames_are_consumed_once_and_cancel_an_inflight_flick():
    mp, d = Camera(), SnapDetector()
    now = prepare(d)
    assert not d.update(hand(FLICK), now)
    mp.packet(now+.04, [])
    assert not d.read(mp, now+.05)
    assert not d.read(mp, now+.06)
    assert mp.reads == 1
    mp.packet(now+.07, [hand(FLICK, aspect=16/9)])
    assert not d.read(mp, now+.08)
    assert d.last_snap is None


def test_empty_corrupt_out_of_order_and_ambiguous_packets_fail_closed():
    mp, d = Camera(), SnapDetector()
    assert not d.read(None, 0.)
    assert not d.read(mp, 0.)
    for bad in ([], [hand(OPEN), hand(PRESS)], [None], [{}], [hand(OPEN)[:-1]]):
        now = prepare(d)
        mp.packet(now, bad)
        assert not d.read(mp, now)
        assert not d.visible
        d.reset()
    for i, bad in enumerate(('', '{', 'null', '{"handResults": 0}', '[]')):
        mp.stamp = 10.+.03*i
        mp.dat.text = bad
        assert not d.read(mp, mp.stamp)
    for value in (float('nan'), float('inf'), -.01, 1.05, 'bad', None):
        points = hand(OPEN)
        points[12]['x'] = value
        assert not d.update(points, 12.)
        assert not d.visible
        d.reset()
    now = prepare(d)
    mp.packet(now-.05, [hand(FLICK)])
    assert not d.read(mp, now)
    assert not d.pinched
    mp.packet(now+.5, [hand(OPEN)])
    assert not d.read(mp, now)
    assert not d.ready

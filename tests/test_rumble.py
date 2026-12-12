"""Exercise the actual worker and packet encoder entirely against a fake HID."""
import queue
import runpy
import threading
import zlib
from pathlib import Path

import pytest

api = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'touchdesigner/storybook/feedback.py'))
Feedback, PATTERNS = api['Feedback'], api['PATTERNS']
NAMES = """jump land hard_land dash slash break_seal throw bell grab align fit reject
bridge pin drawer lift wedge lock pull roll hide danger caught rope sleeve clear
note0 note1 note2 turn miss win cast bite catch bloom mill warp""".split()


class FakeHID:
    def __init__(self):
        self.now = 0.
        self.length = 48
        self.sent = queue.Queue()
        self.found = queue.Queue()
        self.connected = True
        self.finds = 0
        self.failure = None
        self.block = threading.Event()
        self.block.set()
        self.closes = queue.Queue()
        self.feedback = Feedback(lambda: self, clock=lambda: self.now)

    def find_controller(self):
        self.finds += 1
        result = (self.finds, self.length) if self.connected else None
        self.found.put(result)
        return result

    def send(self, handle, report):
        self.sent.put((handle, report))
        assert self.block.wait(2), "worker did not release a test write"
        if self.failure:
            failure, self.failure = self.failure, None
            if failure == 'exception':
                raise OSError('unplugged')
            return False
        return True

    def close(self, handle):
        self.closes.put(handle)

    def tick(self, ms):
        # Advance the worker's monotonic clock and wake it without sleeping.
        with self.feedback._changed:
            self.now += ms * .001
            self.feedback._changed.notify()

    def expect(self, low, high, device=1):
        handle, report = self.sent.get(timeout=1)
        assert device == handle
        assert len(report) == self.length
        offset = 3 if self.length == 78 else 1
        assert report[offset:offset+4] == bytes([3, 0, high, low])
        return report


@pytest.fixture
def hid():
    device = FakeHID()
    yield device
    device.block.set()
    feedback = device.feedback
    feedback.shutdown()
    if feedback.worker:
        feedback.worker.join(2)
        assert not feedback.worker.is_alive()


def test_catalog_has_distinct_short_patterns():
    assert set(PATTERNS) == set(NAMES)
    assert len({steps for _, steps in PATTERNS.values()}) == len(NAMES)
    for rank, steps in PATTERNS.values():
        assert 1 <= rank <= 5 and any(steps[0][:2]) and any(steps[-1][:2])
        assert sum(ms for _, _, ms in steps) <= 350
        for low, high, ms in steps:
            assert 0 <= low <= 255 and 0 <= high <= 255 and ms >= 15


@pytest.mark.parametrize('name', NAMES)
def test_usb_complete_waveform_with_timed_rests_and_no_retrigger(hid, name):
    f = hid.feedback
    assert f.play(name)
    assert not f.play(name)
    for low, high, ms in PATTERNS[name][1]:
        data = hid.expect(low, high)
        assert data[0] == 2 and f.status == 'USB'
        hid.tick(ms)
    hid.expect(0, 0)
    assert not f.play(name)
    hid.tick(100)
    assert f.play(name)


def test_bluetooth_header_motor_order_crc_and_sequence_wrap(hid):
    hid.length = 78
    f = hid.feedback
    serial = 0
    for _ in range(4):
        assert f.play('bell')
        for low, high, ms in PATTERNS['bell'][1] + ((0, 0, 130),):
            data = hid.expect(low, high)
            assert f.status == 'Bluetooth'
            assert data[:3] == bytes((0x31, (serial % 16) << 4, 0x10))
            assert int.from_bytes(data[-4:], 'little') == zlib.crc32(b'\xa2' + data[:-4])
            serial += 1
            hid.tick(ms)


def test_preempt_in_rest_and_drop_all_displaced_segments(hid):
    f = hid.feedback
    f.play('roll')
    hid.expect(42, 6)
    hid.tick(37)
    hid.expect(0, 0)
    assert f.play('note0')
    hid.expect(89, 9)
    assert not f.play('land')
    hid.tick(70)
    hid.expect(0, 0)
    hid.tick(250)
    assert f.play('jump')
    hid.expect(32, 40)


def test_scene_stop_cannot_be_overwritten_even_during_write(hid):
    f = hid.feedback
    hid.block.clear()
    f.play('caught')
    hid.expect(158, 105)
    f.stop()
    assert f.play('jump')
    hid.block.set()
    hid.expect(0, 0)
    assert hid.closes.get(timeout=1) == 1
    hid.expect(32, 40, device=2)
    f.stop()
    hid.expect(0, 0, device=2)
    assert hid.closes.get(timeout=1) == 2


@pytest.mark.parametrize('failure', ['exception', 'short_write'])
def test_disconnect_attempts_zero_and_does_not_replay_historical_cue(hid, failure):
    f = hid.feedback
    hid.failure = failure
    f.play('danger')
    hid.expect(79, 21)
    hid.expect(0, 0)
    assert hid.closes.get(timeout=1) == 1
    f.stop()
    assert f.play('grab')
    hid.expect(21, 68, device=2)


def test_shutdown_does_not_wait_for_io_and_cancels_every_tail(hid):
    f = hid.feedback
    hid.block.clear()
    f.play('lift')
    hid.expect(36, 0)
    assert f.play('bell')
    f.shutdown()
    assert not f.play('land')
    assert f.worker.is_alive()
    hid.block.set()
    hid.expect(0, 0)
    assert hid.closes.get(timeout=1) == 1
    f.worker.join(1)
    assert not f.worker.is_alive() and hid.sent.empty()


def test_skips_expired_tail_after_slow_write(hid):
    f = hid.feedback
    hid.block.clear()
    f.play('bell')
    hid.expect(35, 154)
    hid.tick(750)
    hid.block.set()
    hid.expect(0, 0)
    f.play('note0')
    hid.expect(89, 9)


def test_legacy_stop_and_single_pulse(hid):
    f = hid.feedback
    f.submit(api['STOP'])
    assert f.worker is None
    f.submit(api['SWING'])
    hid.expect(0, 20)
    f.submit(api['STOP'])
    hid.expect(0, 0)
    assert hid.closes.get(timeout=1) == 1


def test_no_device_on_first_press_does_not_queue_a_late_cue(hid):
    f = hid.feedback
    hid.connected = False
    f.play('hard_land')
    assert hid.found.get(timeout=1) is None
    f.stop()
    hid.connected = True
    assert f.play('jump')
    assert hid.found.get(timeout=1) == (2, 48)
    hid.expect(32, 40, device=2)


def test_equal_rank_replacement_cancels_original_tail(hid):
    f = hid.feedback
    f.play('dash')
    hid.expect(19, 109)
    assert f.play('slash')
    hid.expect(0, 137)
    hid.tick(25)
    hid.expect(0, 40)
    hid.tick(22)
    hid.expect(0, 0)
    hid.tick(100)
    assert f.play('grab')
    hid.expect(21, 68)


def test_inactive_backend_fails_silently():
    def unavailable():
        raise OSError('no HID interface')
    f = Feedback(unavailable)
    f.play('jump')
    f.worker.join(1)
    assert f.status == 'unavailable'
    assert not f.play('land')
    f.shutdown()

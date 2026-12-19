"""Replay and exercise the real mixer without opening audio or controller hardware."""
from pathlib import Path
import ctypes
import queue
import runpy
import struct
import threading
import time
import wave

import numpy as np
import pytest


ROOT = Path(__file__).resolve().parents[1]/'touchdesigner'/'storybook'
API = runpy.run_path(str(ROOT/'dragon_bell'/'sound.py'))
DragonSound = API['DragonSound']
RATE = DragonSound.RATE
EVENTS = 'ready grip release near high sniff sneeze bell lock win'.split()


def test_bank_and_rumble_cover_the_puzzle():
    patterns = runpy.run_path(str(ROOT/'feedback.py'))['PATTERNS']
    assert set(API['DRAGON_RUMBLE']) == set(EVENTS)
    assert set(API['DRAGON_RUMBLE'].values()) <= patterns.keys()
    bank = DragonSound.clips()
    assert set(bank) == set(EVENTS+['step'])
    regenerated = API['_dragon_cues'](RATE)
    for name, clip in bank.items():
        assert clip.dtype == np.float32 and clip.shape[1] == 2
        np.testing.assert_array_equal(clip, regenerated[name])
        assert .05 < np.max(np.abs(clip)) < .6
        assert not clip[[0, -1]].any()
    assert np.linalg.norm(bank['grip'][:, 0]) > np.linalg.norm(bank['grip'][:, 1])
    assert np.linalg.norm(bank['bell'][:, 1]) > np.linalg.norm(bank['bell'][:, 0])


def test_bridge_pin_overlaps_then_reveals_the_bell():
    bell = DragonSound.mix([(0, 'bell')])
    with_pin = DragonSound.mix([(0, 'bell'), (37, 'lock')], fps=100)
    end_pin = round(.37*RATE)+len(DragonSound.clips()['lock'])
    assert np.max(np.abs(with_pin-bell)) > .1
    np.testing.assert_array_equal(with_pin[end_pin:], bell[end_pin:])
    assert np.max(np.abs(with_pin[3*RATE:])) > .005
    assert np.max(np.abs(with_pin[5*RATE:])) < .01


def test_export_has_frame_accurate_offsets_and_clips_to_duration(tmp_path):
    path = tmp_path/'一纸惊龙.wav'
    events = [(4, 'ready'), (4, 'grip'), (42, 'high'), (58, 'sneeze')]
    DragonSound.write_mix(path, events, fps=30, duration=1.)
    with wave.open(str(path), 'rb') as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (2, 2, 44100, 44100)
        pcm = np.frombuffer(wav.readframes(RATE), dtype='<i2').reshape(-1, 2)
    offset = 4*RATE//30
    assert not pcm[:offset].any()
    bank = DragonSound.clips()
    expected = bank['grip'].copy()
    expected[:len(bank['ready'])] += bank['ready']
    np.testing.assert_allclose(pcm[offset:offset+len(expected)]/32767., np.tanh(expected), atol=1./32767.)
    assert not pcm[offset+len(expected):].any()
    assert DragonSound.mix([], duration=.5).shape == (RATE//2, 2)
    with pytest.raises(ValueError):
        DragonSound.mix(events, fps=0)


def test_missing_device_is_nonfatal_and_loading_is_silent():
    def absent(rate, block):
        raise OSError('No output')

    audio = DragonSound(None, backend=absent)
    assert audio.worker is None and audio.status == 'ready'
    assert audio.play('grip')
    audio.worker.join(2)
    assert not audio.worker.is_alive() and 'No output' in audio.status
    assert not audio.play('sneeze')
    audio.close()


class FakeStream:
    """The test chooses exactly when hardware accepts the next block."""
    def __init__(self, rate, block):
        assert (rate, block) == (RATE, DragonSound.BLOCK)
        self.data = []
        self.accept = threading.Event()
        self.sent = threading.Event()
        self.closed = threading.Event()

    def ready(self):
        return self.accept.is_set()

    def write(self, pcm):
        self.data.append(pcm)
        if len(self.data) == 32:
            self.accept.clear()
            self.sent.set()

    def pending(self):
        return False

    def close(self):
        self.closed.set()


def test_device_and_offline_mixes_match_and_reset_clears_tails():
    streams = queue.Queue()

    def make_stream(*args):
        stream = FakeStream(*args)
        streams.put(stream)
        return stream

    audio = DragonSound(None, backend=make_stream)
    try:
        audio.play('bell')
        stream = streams.get(timeout=2)
        stream.accept.set()
        assert stream.sent.wait(2)
        audio.play('lock')
        # Wait for the pending command to enter the mix before resuming.
        deadline = time.monotonic()+2
        while audio._pending and time.monotonic() < deadline:
            time.sleep(.002)
        stream.accept.set()
        assert stream.closed.wait(2) and streams.empty()
        expected = DragonSound.mix([(0, 'bell'), (32*DragonSound.BLOCK, 'lock')], fps=RATE)
        pcm = b''.join(stream.data)
        assert pcm[:len(expected)*4] == DragonSound._pcm(expected)
        assert not any(pcm[len(expected)*4:])

        audio.play('bell')
        interrupted = streams.get(timeout=2)
        audio.stop()
        audio.play('step')
        assert interrupted.closed.wait(2)
        step = streams.get(timeout=2)
        step.accept.set()
        assert step.closed.wait(2)
        assert b''.join(step.data).startswith(DragonSound._pcm(DragonSound.mix([(0, 'step')])))
    finally:
        audio.close()
        audio.worker.join(2)
    assert not audio.worker.is_alive() and not audio.play('grip')


def test_winmm_uses_one_stereo_stream_and_retains_inflight_buffers(monkeypatch):
    class WinMM:
        def __init__(self):
            self.opened = self.closed = 0
            self.prepared = []
            self.writes = []

        def waveOutOpen(self, handle, device, fmt, callback, user, flags):
            self.opened += 1
            assert device == -1 and (callback, user, flags) == (0, 0, 0)
            assert struct.unpack('<HHIIHHH', fmt) == (1, 2, RATE, RATE*4, 4, 16, 0)
            handle._obj.value = 42
            return 0

        def waveOutPrepareHeader(self, handle, ref, size):
            assert handle.value == 42
            assert size == (48 if ctypes.sizeof(ctypes.c_void_p) == 8 else 32)
            self.prepared.append(ref._obj)
            return 0

        def waveOutWrite(self, handle, ref, size):
            hdr = ref._obj
            assert hdr in self.prepared and not hdr.flags & 16
            hdr.flags |= 16
            self.writes.append(ctypes.string_at(hdr.data, hdr.size))
            return 0

        def waveOutReset(self, handle):
            for hdr in self.prepared:
                hdr.flags &= ~16

        def waveOutUnprepareHeader(self, handle, ref, size):
            assert not ref._obj.flags & 16
            self.prepared.remove(ref._obj)

        def waveOutClose(self, handle):
            assert not self.prepared
            self.closed += 1

    fake = WinMM()
    monkeypatch.setattr(ctypes, 'WinDLL', lambda name: fake, raising=False)
    out = API['_DragonWaveOut'](RATE, 8)
    blocks = [bytes([i])*32 for i in range(4)]
    for block in blocks[:3]:
        assert out.ready()
        out.write(block)
    assert out.pending() and not out.ready()
    fake.prepared[0].flags &= ~16
    assert out.ready()
    out.write(blocks[-1])
    out.close()
    assert fake.writes == blocks and fake.opened == fake.closed == 1

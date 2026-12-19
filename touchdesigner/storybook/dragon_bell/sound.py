"""One Paper Sneeze. Original cues shared by the TD scene and replay export."""
import numpy as _dragon_np
import threading as _dragon_threading


# These are names from feedback.py. Footfalls are deliberately audio only.
DRAGON_RUMBLE = {
    'ready': 'roll', 'grip': 'grab', 'release': 'sleeve', 'near': 'align',
    'high': 'miss', 'sniff': 'lift', 'sneeze': 'caught', 'bell': 'bell',
    'lock': 'bridge', 'win': 'win',
}


def _dragon_cues(rate):
    np = _dragon_np
    rng = np.random.default_rng(735443)
    bank = {}

    def seconds(duration):
        return np.arange(round(rate*duration))/rate

    def air(t, low, high):
        # Smooth edges on both sides of each band of turbulent air.
        n = 1 << (len(t)-1).bit_length()
        f = np.fft.rfftfreq(n, 1./rate)
        spectrum = np.fft.rfft(rng.standard_normal(n))
        spectrum *= (1.-np.exp(-(f/low)**4))/(1.+(f/high)**6)
        noise = np.fft.irfft(spectrum)[:len(t)]
        return noise/noise.std()

    def strike(t, freq, decay, delay=0., attack=.0014):
        u = np.maximum(t-delay, 0.)
        return np.sin(2*np.pi*freq*u)*np.exp(-u/decay)*np.minimum(1., u/attack)

    def pluck(t, freq, decay, delay=0.):
        return (strike(t, freq, decay, delay)
                + .42*strike(t, freq*2.67, decay*.46, delay)
                + .17*strike(t, freq*5.24, decay*.21, delay))

    def store(name, wave, pan, peak, room=.08):
        # Equal-power pan follows the paper from the wheel to the bell.
        angle = (pan+1.)*np.pi/4
        stereo = np.column_stack((wave*np.cos(angle), wave*np.sin(angle)))
        signal = stereo.copy()
        for delay, gain in ((.033, 1.), (.059, .68), (.112, .43), (.157, .24)):
            k = round(delay*rate)
            signal[k:] += room*gain*stereo[:-k, ::-1]
        signal[:44] *= np.linspace(0., 1., 44)[:, None]
        signal[-882:] *= np.linspace(1., 0., 882)[:, None]
        signal *= peak/np.max(np.abs(signal))
        bank[name] = signal.astype(np.float32)
        bank[name].setflags(write=False)

    # Wood pivot, papery ribs opening in quick succession, then folding back.
    t = seconds(.22)
    store('ready', pluck(t, 392., .038), -.54, .115)
    paw = air(t, 82., 322.)+.54*air(t, 680., 1480.)+.19*air(t, 1050., 3600.)
    store('step', paw*(np.exp(-t/.022)+.43*np.exp(-abs(t-.032)/.01))
          + .53*strike(t, 154., .032), 0., .078)
    for opening in (True, False):
        t = seconds(.74 if opening else .38)
        u = t/t[-1]
        sweep = np.sin(np.pi*u)**1.5
        ribs = sum(np.exp(-((u-p)/.023)**2) for p in (.08, .17, .27, .4, .56, .75))
        folds = air(t, 1150., 5600.)*(.13*sweep+.36*ribs)
        folds += air(t, 280., 1050.)*.48*sweep
        if opening:
            store('grip', folds+pluck(t, 227., .041), -.56+.27*u, .175)
        else:
            store('release', folds[::-1]+pluck(t, 284., .03, .313), -.3-.26*u, .14)

    # The alignment sounds ascend. Brushing the mane bends the pitch down.
    t = seconds(1.29)
    flutter = (.5+.5*np.sin(t*32.+2.*np.sin(t*7.)))**2
    flutter *= np.sin(np.pi*t/t[-1])**2*air(t, 650., 2740.)
    store('near', pluck(t, 659.25, .08)+pluck(t, 784., .105, .087)
          + .12*flutter, -.19, .15)
    t = seconds(.51)
    store('high', np.sin(2*np.pi*(622.*t-445.*t*t))*np.exp(-t/.098)
          + .35*air(t, 430., 2950.)*np.exp(-t/.102), -.06, .14)

    # Two catches in the breath and a short silence ahead of the blast at .50.
    t = seconds(.469)
    breath = .56*np.exp(-((t-.119)/.067)**2)+np.exp(-((t-.329)/.103)**2)
    voice = 2*np.pi*(106.*t+166.*t*t)
    store('sniff', breath*(.67*air(t, 350., 1520.)+1.75*t*air(t, 1730., 4300.)
          + .24*np.sin(voice)+.17*np.sin(3*voice)), -.08, .29)

    # The voiced onset drops into the chest. The bright second puff travels
    # toward the tower and makes space for the striker at .48.
    t = seconds(.79)
    voice = 2*np.pi*(80.*t+18.*(1.-np.exp(-t/.084)))
    chest = (np.sin(voice)+.54*np.sin(2*voice)+.33*np.sin(4*voice))*np.exp(-t/.17)
    hiss = air(t, 640., 5100.)*np.exp(-((t-.049)/.045)**2)
    puff = air(t, 120., 1350.)*np.exp(-((t-.172)/.135)**2)
    store('sneeze', .79*chest+1.23*hiss+1.08*puff,
          -.06+.43*np.minimum(t/.44, 1.), .57, .19)

    # Bronze hum, prime, tierce, quint, nominal and rim modes. Paired
    # resonances beat slowly, each with its own damping time.
    t = seconds(5.6)
    bronze = np.zeros_like(t)
    for freq, amp, decay in ((194.1, .48, 1.38), (392., .86, 1.22), (464.3, .43, .95),
                             (588.7, .32, .69), (789., .66, .91), (1055., .38, .52),
                             (1324., .29, .36), (1738., .18, .28), (2412., .21, .19)):
        bronze += amp*(strike(t, freq, decay, attack=.004)
                       + .32*strike(t, 1.0027*freq, .86*decay, attack=.008))
    hit = np.zeros_like(t)
    th = seconds(.20)
    hit[:len(th)] = .94*air(th, 770., 3900.)*np.exp(-th/.013)+pluck(th, 132., .037)
    store('bell', bronze+hit, .39, .49, .22)

    t = seconds(.68)
    pin = (.79*strike(t, 1385., .026)+.64*strike(t, 2273., .029, .044)
           + air(t, 950., 5900.)*(np.exp(-t/.018)+np.exp(-abs(t-.044)/.008)))
    wood = air(t, 93., 554.)*(np.exp(-abs(t-.092)/.029)+.66*np.exp(-abs(t-.164)/.017))
    wood += .72*strike(t, 139., .066, .087)+.47*strike(t, 277., .041, .098)
    store('lock', pin+1.31*wood, .48*np.exp(-t/.117), .37, .14)

    t = seconds(1.52)
    tune = sum(pluck(t, f, .155 if d < .383 else .295, d)
               for d, f in ((0., 392.), (.128, 523.25), (.215, 587.33),
                            (.268, 659.25), (.383, 784.)))
    store('win', tune+.49*pluck(t, 261.63, .24, .383), .19, .27, .14)
    return bank


class _DragonWaveOut:
    """One shared Windows PCM stream. Only the mixer thread touches WinMM."""

    def __init__(self, rate, block):
        import ctypes as c
        import struct

        class Header(c.Structure):
            _fields_ = [('data', c.c_void_p), ('size', c.c_uint32), ('recorded', c.c_uint32),
                        ('user', c.c_size_t), ('flags', c.c_uint32), ('loops', c.c_uint32),
                        ('next', c.c_void_p), ('reserved', c.c_size_t)]

        self.api = c.WinDLL('winmm')
        self.device = c.c_void_p()
        self.buffers = []
        self.index = 0
        fmt = struct.pack('<HHIIHHH', 1, 2, rate, rate*4, 4, 16, 0)
        # WAVE_MAPPER, CALLBACK_NULL. Poll WHDR_INQUEUE instead of calling
        # back into the TD Python interpreter from a multimedia thread.
        self._check(self.api.waveOutOpen(c.byref(self.device), -1, fmt, 0, 0, 0))
        try:
            for _ in range(3):
                data = c.create_string_buffer(block*4)
                header = Header(c.addressof(data), len(data))
                args = self.device, c.byref(header), c.sizeof(header)
                self._check(self.api.waveOutPrepareHeader(*args))
                self.buffers.append((header, data, args))
        except Exception:
            self.close()
            raise

    @staticmethod
    def _check(code):
        if code:
            raise OSError('waveOut error %s' % code)

    def pending(self):
        return any(h.flags & 16 for h, _, _ in self.buffers)

    def ready(self):
        return not (self.buffers[self.index][0].flags & 16)

    def write(self, pcm):
        _, data, args = self.buffers[self.index]
        data.raw = pcm
        self._check(self.api.waveOutWrite(*args))
        self.index = (self.index+1) % len(self.buffers)

    def close(self):
        self.api.waveOutReset(self.device)
        for _, _, args in self.buffers:
            self.api.waveOutUnprepareHeader(*args)
        self.api.waveOutClose(self.device)


class DragonSound:
    """Event-driven stereo mixer. Loading and exporting never open a device."""

    RATE = 44100
    BLOCK = 512
    _bank = None

    @classmethod
    def clips(cls):
        if cls._bank is None:
            cls._bank = _dragon_cues(cls.RATE)
        return cls._bank

    @staticmethod
    def _pcm(samples):
        return (samples*32767.).astype('<i2').tobytes()

    @classmethod
    def mix(cls, events, fps=30, duration=None):
        """Return float32 stereo for (zero-based frame, cue) pairs. Duration in seconds."""
        if fps <= 0:
            raise ValueError('fps must be positive')
        spans = [(round(frame*cls.RATE/fps), cls.clips()[name]) for frame, name in events]
        if duration is None:
            size = max((start+len(clip) for start, clip in spans), default=0)
        else:
            size = round(duration*cls.RATE)
        output = _dragon_np.zeros((size, 2), dtype=_dragon_np.float32)
        for start, clip in spans:
            if start < 0:
                raise ValueError('frames must be nonnegative')
            part = output[start:start+len(clip)]
            part += clip[:len(part)]
        return _dragon_np.tanh(output, out=output)

    @classmethod
    def write_mix(cls, path, events, fps=30, duration=None):
        import wave
        with wave.open(str(path), 'wb') as wav:
            wav.setparams((2, 2, cls.RATE, 0, 'NONE', ''))
            wav.writeframes(cls._pcm(cls.mix(events, fps, duration)))

    def __init__(self, game, backend=_DragonWaveOut):
        # Never retain a TD operator on the worker thread.
        self._backend = backend
        self._lock = _dragon_threading.Condition()
        self._pending = []
        self._reset = self._closed = False
        self.worker = None
        self.status = 'ready'
        self.clips()

    def play(self, name):
        with self._lock:
            if self._closed or name not in self._bank:
                return False
            self._pending.append(self._bank[name])
            if self.worker is None:
                self.worker = _dragon_threading.Thread(target=self._run, daemon=True, name='Dragon audio')
                self.worker.start()
            self._lock.notify()
            return True

    def stop(self):
        with self._lock:
            self._pending.clear()
            self._reset = True
            self._lock.notify()

    def close(self):
        with self._lock:
            self._closed = True
            self.stop()

    def _run(self):
        import time
        np = _dragon_np
        voices = []
        sink = None
        try:
            while True:
                with self._lock:
                    if self._closed:
                        return
                    reset, self._reset = self._reset, False
                    if reset:
                        voices.clear()
                    voices.extend(self._pending)
                    self._pending.clear()
                    if not voices and sink is None:
                        self._lock.wait()
                        continue
                if sink and (reset or (not voices and not sink.pending())):
                    sink.close()
                    sink = None
                if voices and sink is None:
                    sink = self._backend(self.RATE, self.BLOCK)
                if voices and sink.ready():
                    block = np.zeros((self.BLOCK, 2), dtype=np.float32)
                    for clip in voices:
                        piece = clip[:self.BLOCK]
                        block[:len(piece)] += piece
                    voices = [clip[self.BLOCK:] for clip in voices if len(clip) > self.BLOCK]
                    sink.write(self._pcm(np.tanh(block, out=block)))
                elif sink:
                    time.sleep(.002)
        except (AttributeError, OSError) as error:
            with self._lock:
                self.status = 'unavailable (%s)' % error
                self.close()
        finally:
            if sink:
                sink.close()

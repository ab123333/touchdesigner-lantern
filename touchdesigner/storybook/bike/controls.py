"""Map the campaign's controls to held keys in the cycling chapter."""
import ctypes as _bike_ctypes
import struct as _bike_struct


class _BikeXInput:
    """Read separate triggers and native face buttons on Windows XInput pads."""

    def __init__(self):
        self.slot = None
        self.delay = 0.
        self.state = _bike_ctypes.create_string_buffer(16)
        try:
            self.poll = _bike_ctypes.WinDLL('xinput1_4').XInputGetState
        except (AttributeError, OSError):
            self.poll = None

    def read(self, dt):
        self.delay -= dt
        if self.poll is None or self.delay > 0:
            return None
        # Probe empty slots only once a second. A connected pad is read every frame.
        for slot in range(4) if self.slot is None else (self.slot,):
            if self.poll(slot, self.state) == 0:
                self.slot = slot
                # Skip dwPacketNumber, then read wButtons, LT, RT and the left stick.
                bits, lt, rt, x, y = _bike_struct.unpack_from('<HBBhh', self.state, 4)
                return bits, lt, rt, x / 32768., -y / 32768.
        self.slot = None
        self.delay = 1.
        return None


class BikeControls:
    def __init__(self):
        self.xinput = _BikeXInput()
        self.pad = ''
        self.help = False
        self.dock_ready = False
        self.reload_held = False
        self.chord_age = 0.
        self.x = self.y = 0

    @staticmethod
    def _axis(value, previous):
        # Hysteresis prevents rapid key up/down pairs at the edge of the dead zone.
        if abs(value) > .30:
            return 1 if value > 0 else -1
        return previous if previous * value > .20 else 0

    def read(self, game, b, dt):
        """Return desired browser keys, leave request, and one-shot reload request."""
        keyboard = game.op('keyboard')

        def pressed(node, name):
            channel = node[name]
            return channel is not None and channel[0] > .5

        def key(name):
            return bool(game.par.Keyboard) and pressed(keyboard, 'k' + name)

        xbox = self.xinput.read(dt)
        if xbox is not None:
            # TD may also see this pad as a generic joystick. Its b1/b2/b10 mean
            # A/B/RS, so mixing in the DualSense bindings would fire extra actions.
            self.pad = 'xbox'
            bits, lt, rt, x, y = xbox
            x = int(key('d')) - int(key('a')) or x
            y = int(key('s')) - int(key('w')) or y
            pedal, brake = rt > 30, lt > 30
            jump = key('z') or bits & 0x1000
            dock = key('e') or bits & 0x4000
            bell = key('b') or bits & 0x8000
            self.help = key('q') or bool(bits & 0x0100)
            shift = key('x') or bits & 0x2200
            chord = bits & 0x0300 == 0x0300
            leave = key('m') or bits & 0x0010
        else:
            pad = game.op('dualsense_raw')
            self.pad = 'ps' if pressed(pad, 'connected') else ''
            def button(i):
                return bool(self.pad) and pressed(pad, 'b' + str(i))
            x, y = b.get('dx', 0), b.get('dy', 0)
            pedal, brake = button(8), button(7)
            jump, dock = b.get('accept'), b.get('use')
            bell = b.get('style') or button(4)
            self.help = bool(b.get('journal'))
            shift = b.get('dash')
            chord = button(5) and button(6)
            leave = b.get('menu')

        self.chord_age = self.chord_age + dt if chord else 0.
        reload_down = bool(b.get('reset')) or self.chord_age >= 1.
        retry = reload_down and not self.reload_held
        self.reload_held = reload_down
        # Don't dock immediately if the book was opened with E / square.
        if not dock:
            self.dock_ready = True
        if leave or retry:
            self.dock_ready = False
            self.x = self.y = 0
            return set(), bool(leave), retry and not leave

        self.x = self._axis(x, self.x)
        self.y = self._axis(y, self.y)
        # With a trigger held, diagonal steering shouldn't change the throttle.
        stop = brake or key('s') or (not pedal and self.y > 0)
        held = {'w': (pedal or self.y < 0) and not stop, 's': stop,
                'a': self.x < 0, 'd': self.x > 0,
                ' ': jump or key('space'), 'e': dock and self.dock_ready,
                'b': bell, 'Shift': shift and not chord}
        return {key for key, down in held.items() if down}, False, False

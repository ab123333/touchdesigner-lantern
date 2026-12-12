"""DualSense rumble over Windows HID, off the TouchDesigner frame thread."""
import ctypes as C
from ctypes import wintypes as W
import struct
import threading
import time
import zlib


# name -> (priority, ((low-frequency motor, high-frequency motor, milliseconds), ...)).
# A zero pair is a timed rest. Every pattern is followed by a stop report.
# Low-amplitude ambience < motion < deliberate action < result < scene outcome.
PATTERNS = {
    # School: low thumps for feet, bright cuts and a ringing decay for the bell.
    'jump':       (2, ((32, 40, 24), (0, 83, 31))),
    'land':       (2, ((69, 10, 36), (29, 0, 26))),
    'hard_land':  (3, ((158, 43, 42), (75, 10, 37), (0, 0, 26), (38, 0, 24))),
    'dash':       (3, ((19, 109, 24), (65, 79, 32), (94, 14, 35))),
    'slash':      (3, ((0, 137, 25), (0, 40, 22))),
    'break_seal': (4, ((105, 155, 30), (0, 0, 24), (87, 37, 34), (29, 0, 35))),
    'throw':      (3, ((67, 19, 23), (14, 92, 31), (0, 36, 31))),
    'bell':       (4, ((35, 154, 35), (0, 0, 38), (7, 87, 28), (0, 0, 47), (0, 44, 29))),

    # Plank and paper: click, centre notch, seat, bounce, weight settling.
    'grab':       (2, ((21, 68, 29),)),
    'align':      (3, ((0, 70, 19), (0, 0, 30), (0, 70, 19))),
    'fit':        (4, ((0, 77, 22), (0, 0, 22), (113, 43, 43))),
    'reject':     (4, ((93, 12, 37), (0, 0, 54), (93, 12, 37))),
    'bridge':     (4, ((144, 42, 53), (71, 22, 38), (0, 0, 36), (52, 9, 43))),

    # The attic: ratchet teeth, an accelerating lift and a tightening rope.
    'pin':        (3, ((39, 19, 22), (0, 0, 28), (9, 121, 24))),
    'drawer':     (2, ((35, 25, 38), (0, 0, 26), (51, 27, 38), (0, 0, 24), (68, 13, 42))),
    'lift':       (2, ((36, 0, 57), (56, 12, 52), (76, 26, 51), (89, 46, 43))),
    'wedge':      (4, ((136, 22, 39), (0, 0, 25), (12, 98, 22))),
    'lock':       (3, ((0, 91, 19), (0, 0, 21), (45, 112, 24), (33, 9, 19))),
    'pull':       (2, ((34, 12, 44), (59, 27, 42), (93, 0, 31))),

    # Night watch: cart wheels, muffled cover, heartbeat and the sleeve sweep.
    'roll':       (1, ((42, 6, 37), (0, 0, 38), (28, 13, 28))),
    'hide':       (2, ((38, 18, 34), (19, 0, 46))),
    'danger':     (2, ((79, 21, 42), (0, 0, 63), (110, 32, 54))),
    'caught':     (5, ((158, 105, 57), (0, 0, 35), (184, 49, 74), (71, 11, 52))),
    'rope':       (3, ((18, 42, 29), (33, 72, 26), (0, 0, 27), (85, 41, 25))),
    'sleeve':     (3, ((0, 54, 28), (24, 104, 39), (44, 64, 47), (25, 7, 40))),
    'clear':      (5, ((99, 32, 38), (0, 0, 45), (66, 85, 42), (0, 0, 42), (29, 130, 58))),

    # Festival chimes differ by both motor balance and number of taps.
    'note0':      (3, ((89, 9, 69),)),
    'note1':      (3, ((42, 53, 28), (0, 0, 22), (42, 53, 28))),
    'note2':      (3, ((0, 91, 20), (0, 0, 22), (0, 74, 20), (0, 0, 22), (0, 58, 20))),
    'turn':       (2, ((64, 11, 23), (0, 0, 18), (15, 56, 23))),
    'miss':       (4, ((37, 71, 39), (75, 34, 49), (95, 0, 58))),
    'win':        (5, ((34, 61, 23), (0, 0, 32), (44, 85, 24), (0, 0, 30),
                       (51, 115, 25), (0, 0, 29), (102, 135, 48), (27, 60, 40))),

    # Island interactions.
    'cast':       (3, ((0, 44, 22), (14, 80, 30), (0, 0, 62), (46, 21, 25))),
    'bite':       (4, ((23, 118, 27), (0, 0, 41), (16, 144, 29))),
    'catch':      (4, ((60, 24, 46), (115, 63, 49), (0, 0, 33), (9, 109, 34))),
    'bloom':      (4, ((6, 27, 46), (14, 59, 40), (27, 85, 45), (13, 48, 44), (0, 22, 39))),
    'mill':       (4, ((72, 26, 32), (0, 0, 55), (56, 42, 28), (0, 0, 33), (35, 73, 25))),
    'warp':       (4, ((97, 4, 38), (57, 46, 37), (16, 106, 54), (0, 0, 54), (32, 52, 28))),
}


# The original short-pulse codes remain available to older standalone scenes.
SWING = (1, 0, 20, .032)
CAST = (1, 3, 25, .040)
IMPACT = (2, 2, 24, .030)
BOSS_IMPACT = (3, 24, 46, .055)
RECOVERY_WINDOW = .046
RECOVERY = (1, 0, 13, .028)
STOP = (4, 0, 0, 0.)


def output_report(length, sequence, low, high):
    report = bytearray(length)
    bluetooth = length == 78
    offset = 3 if bluetooth else 1
    if bluetooth:
        report[:3] = bytes((0x31, (sequence & 15) << 4, 0x10))
    else:
        report[0] = 0x02
    report[offset:offset + 4] = bytes((0x03, 0, high, low))
    if bluetooth:
        struct.pack_into('<I', report, 74, zlib.crc32(b'\xA2' + report[:74]))
    return bytes(report)


class Attributes(C.Structure):
    _fields_ = [('size', W.DWORD), ('vendor', W.USHORT), ('product', W.USHORT), ('version', W.USHORT)]


class WindowsHID:
    def __init__(self):
        kernel = C.WinDLL('kernel32', use_last_error=True)
        hid = C.WinDLL('hid')
        cfg = C.WinDLL('cfgmgr32')
        ptr = C.c_void_p
        self.open_file = kernel.CreateFileW
        self.open_file.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ptr, W.DWORD, W.DWORD, W.HANDLE]
        self.open_file.restype = W.HANDLE
        self.close = kernel.CloseHandle
        self.close.argtypes = [W.HANDLE]
        self.write = kernel.WriteFile
        self.write.argtypes = [W.HANDLE, ptr, W.DWORD, C.POINTER(W.DWORD), ptr]
        self.get_guid = hid.HidD_GetHidGuid
        self.get_guid.argtypes = [ptr]
        self.get_attributes = hid.HidD_GetAttributes
        self.get_attributes.argtypes = [W.HANDLE, C.POINTER(Attributes)]
        self.get_attributes.restype = C.c_ubyte
        self.get_preparsed = hid.HidD_GetPreparsedData
        self.get_preparsed.argtypes = [W.HANDLE, C.POINTER(ptr)]
        self.get_preparsed.restype = C.c_ubyte
        self.free_preparsed = hid.HidD_FreePreparsedData
        self.free_preparsed.argtypes = [ptr]
        self.get_caps = hid.HidP_GetCaps
        self.get_caps.argtypes = [ptr, ptr]
        self.list_size = cfg.CM_Get_Device_Interface_List_SizeW
        self.list_size.argtypes = [C.POINTER(W.ULONG), ptr, W.LPCWSTR, W.ULONG]
        self.list_paths = cfg.CM_Get_Device_Interface_ListW
        self.list_paths.argtypes = [ptr, W.LPCWSTR, W.LPWSTR, W.ULONG, W.ULONG]

    def find_controller(self):
        guid = (W.DWORD * 4)()
        self.get_guid(guid)
        count = W.ULONG()
        if self.list_size(C.byref(count), guid, None, 0) or not count.value:
            return None
        paths = C.create_unicode_buffer(count.value)
        if self.list_paths(guid, None, paths, count.value, 0):
            return None
        for path in paths[:].split('\0'):
            if not path:
                continue
            handle = self.open_file(path, 0x40000000, 3, None, 3, 0, None)
            if handle in (None, C.c_void_p(-1).value):
                continue
            size = self.report_size(handle)
            if size:
                return handle, size
            self.close(handle)
        return None

    def report_size(self, handle):
        details = Attributes()
        details.size = C.sizeof(details)
        if not self.get_attributes(handle, C.byref(details)):
            return 0
        if details.vendor != 0x054c or details.product not in (0x0ce6, 0x0df2):
            return 0
        preparsed = C.c_void_p()
        if not self.get_preparsed(handle, C.byref(preparsed)):
            return 0
        caps = (W.USHORT * 32)()
        try:
            status = self.get_caps(preparsed, caps)
            # HIDP_CAPS starts with Usage, UsagePage and the input/output lengths.
            usage, page, _, size = caps[:4]
            if status == 0x00110000 and page == 1 and usage == 5:
                if 48 <= size <= 64 or size == 78:
                    return size
            return 0
        finally:
            self.free_preparsed(preparsed)

    def send(self, handle, packet):
        written = W.DWORD()
        buffer = C.create_string_buffer(packet, len(packet))
        return bool(self.write(handle, buffer, len(packet), C.byref(written), None)) and written.value == len(packet)


class Feedback:
    """One replaceable cue, no backlog. Only the worker owns or touches HID."""

    def __init__(self, backend=WindowsHID, clock=time.perf_counter):
        self._clock = clock
        self.backend = backend
        self.closed = threading.Event()
        self.worker = None
        self.previous = None
        self.status = 'idle'
        self._changed = threading.Condition()
        self._cue = None
        self._quiet_until = {}
        self._reset = False

    def play(self, name):
        return self._schedule(name, *PATTERNS[name])

    def _schedule(self, key, priority, steps):
        with self._changed:
            if self.closed.is_set():
                return False
            now = self._clock()
            if self._cue and self._cue[0] > priority and now < self._cue[3]:
                return False
            if now < self._quiet_until.get(key, 0.):
                return False
            end = now + sum(ms for _, _, ms in steps) * .001
            # Coalesce repeated input edges, including short pulses and rests.
            self._quiet_until[key] = max(now + .090, end + .022)
            self._cue = (priority, steps, now, end)
            if self.worker is None:
                self.worker = threading.Thread(target=self.run, name='DualSense feedback', daemon=True)
                self.worker.start()
            self._changed.notify()
            return True

    def stop(self):
        self._cancel(False)

    def shutdown(self):
        # No join in the TouchDesigner frame callback. The worker closes its
        # own handle after sending zero, even if an output report was in flight.
        self._cancel(True)

    def _cancel(self, closing):
        with self._changed:
            if closing:
                self.closed.set()
            self._cue = None
            self._quiet_until.clear()
            # Separate from _cue: stop followed by play still writes zero first.
            self._reset = True
            self._changed.notify()

    def submit(self, effect):
        """Legacy single-pulse interface used by earlier .toe utilities."""
        if effect == STOP:
            self.stop()
            return False
        priority, low, high, seconds = effect
        return self._schedule((priority, low, high), priority, ((low, high, seconds*1000.),))

    def update(self, hero, connected):
        previous = self.previous
        self.previous = (hero, hero.respawns, connected, hero.attack_serial,
                         hero.cast_serial, hero.hits, getattr(hero, "hits_on_boss", 0), hero.attack_time)
        if previous is None:
            return
        old_hero, old_respawns, was_connected, old_attack, old_cast, old_hits, old_boss_hits, old_time = previous
        if old_hero is not hero or old_respawns != hero.respawns or not connected:
            if was_connected:
                self.submit(STOP)
            return
        if not was_connected:
            return

        if getattr(hero, "hits_on_boss", 0) > old_boss_hits:
            self.submit(BOSS_IMPACT)
        elif hero.hits > old_hits:
            self.submit(IMPACT)
        elif hero.cast_serial > old_cast:
            self.submit(CAST)
        elif hero.attack_serial > old_attack and hero.attack_time > .145:
            # Accepted attack, while still in windup.
            self.submit(SWING)
        elif old_time > RECOVERY_WINDOW >= hero.attack_time > 0:
            # Follow the actual simulation clock so hitstop delays this cue too.
            # Shorten or skip the pulse if a slow frame consumed most of recovery.
            remaining = min(RECOVERY[3], hero.attack_time)
            if remaining >= .012:
                self.submit((*RECOVERY[:3], remaining))

    def run(self):
        try:
            hid = self.backend()
        except (AttributeError, OSError):
            self.status = 'unavailable'
            self.closed.set()
            return

        controller = None
        sequence = 0
        retry_at = 0.

        def write(low, high):
            nonlocal sequence
            handle, size = controller
            packet = output_report(size, sequence, low, high)
            sequence = (sequence + 1) & 15
            try:
                return hid.send(handle, packet)
            except OSError:
                return False

        def release(status):
            nonlocal controller, sequence
            if controller is not None:
                # Best effort on a failed write. Never resume an interrupted
                # cue on a replacement device.
                write(0, 0)
                try:
                    hid.close(controller[0])
                except OSError:
                    pass
                controller = None
                sequence = 0
            self.status = status

        def perform(cue):
            _, steps, deadline, _ = cue
            for low, high, duration_ms in steps:
                # Absolute times skip expired segments instead of replaying late
                # rumble after slow device discovery or a stalled HID call.
                deadline += duration_ms * .001
                with self._changed:
                    if self._cue is not cue:
                        return True
                    if deadline <= self._clock():
                        continue
                if not write(low, high):
                    return False
                while True:
                    with self._changed:
                        if self._cue is not cue:
                            return True
                        delay = deadline - self._clock()
                        if delay <= 0:
                            break
                        if self._clock is not time.perf_counter:
                            self._changed.wait(delay)
                            continue
                    # TD 2023 uses CPython 3.11. On Windows its sleep uses a
                    # high-resolution waitable timer. The ordinary condition
                    # timeout and GetTickCount64 round to 15.6 ms on some PCs.
                    # Poll only during playback, with the lock and GIL released.
                    time.sleep(min(.003,delay))
            return write(0, 0)

        try:
            while True:
                with self._changed:
                    while not (self._cue or self._reset or self.closed.is_set()):
                        self._changed.wait()
                    if self.closed.is_set():
                        break
                    cue = self._cue
                    reset, self._reset = self._reset, False
                if reset:
                    release('idle')
                    retry_at = 0.
                    continue

                # Neither device discovery nor WriteFile ever holds _changed.
                if controller is None and self._clock() >= retry_at:
                    try:
                        controller = hid.find_controller()
                    except OSError:
                        controller = None
                    if controller is None:
                        self.status = 'controller not found'
                        retry_at = self._clock() + .7
                    else:
                        self.status = 'Bluetooth' if controller[1] == 78 else 'USB'
                if controller is not None and not perform(cue):
                    release('disconnected')
                    retry_at = self._clock() + .7
                with self._changed:
                    if self._cue is cue:
                        self._cue = None
        finally:
            release('idle')

"""DualSense rumble over Windows HID, off the TouchDesigner frame thread."""
import ctypes as C
from ctypes import wintypes as W
from queue import Empty, Full, Queue
import struct
import threading
import time
import zlib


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
    def __init__(self, backend=WindowsHID):
        self.backend = backend
        self.mailbox = Queue(maxsize=1)
        self.closed = threading.Event()
        self.worker = None
        self.previous = None
        self.status = 'idle'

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

    def submit(self, effect):
        if self.closed.is_set():
            return
        if self.worker is None:
            if effect == STOP:
                return
            self.worker = threading.Thread(target=self.run, name='DualSense feedback', daemon=True)
            self.worker.start()
        try:
            self.mailbox.put_nowait(effect)
        except Full:
            try:
                pending = self.mailbox.get_nowait()
            except Empty:
                pending = effect
            self.mailbox.put_nowait(effect if effect[0] >= pending[0] else pending)

    def shutdown(self):
        self.submit(STOP)
        self.closed.set()
        if self.worker is not None:
            self.worker.join(.25)

    def run(self):
        try:
            hid = self.backend()
        except (AttributeError, OSError):
            self.status = 'unavailable'
            return
        controller = None
        sequence = 0
        deadline = 0.
        priority = 0
        retry_at = 0.

        def send(low, high):
            nonlocal controller, sequence
            handle, size = controller
            if not hid.send(handle, output_report(size, sequence, low, high)):
                hid.close(handle)
                controller = None
                self.status = 'disconnected'
                return False
            sequence += 1
            return True

        try:
            while not self.closed.is_set():
                now = time.monotonic()
                if deadline and now >= deadline:
                    if controller is not None:
                        send(0, 0)
                    deadline = 0.
                    priority = 0
                wait = max(0., deadline - now) if deadline else .12
                try:
                    effect = self.mailbox.get(timeout=wait)
                except Empty:
                    continue
                if effect == STOP:
                    if controller is not None:
                        if send(0, 0):
                            hid.close(controller[0])
                            controller = None
                    deadline = 0.
                    priority = 0
                    retry_at = 0.
                    self.status = 'idle'
                    continue
                rank, low, high, duration = effect
                if deadline > time.monotonic() and rank < priority:
                    continue
                if controller is None:
                    if time.monotonic() < retry_at:
                        continue
                    controller = hid.find_controller()
                    if controller is None:
                        self.status = 'controller not found'
                        retry_at = time.monotonic() + .7
                        continue
                if send(low, high):
                    self.status = 'Bluetooth' if controller[1] == 78 else 'USB'
                    deadline = time.monotonic() + duration
                    priority = rank
        finally:
            if controller is not None and send(0, 0):
                hid.close(controller[0])

"""Chapter one. Stream the city's own fly-in and own its lifetime with the ride."""
import re as _bike_re
import td as _bike_td


# Read the visible speedometer only during launch and until the stamp is earned.
# A per-load prefix prevents a previous Web Render title from granting a stamp.
_BIKE_SPEED = r"""(() => {
  const text = document.body?.innerText || '';
  const speed = text.match(/\b(\d{1,3})\s*mph\b/i);
  if (speed && document.querySelector('canvas'))
    document.title = '%s' + speed[1];
  else if (/did not load|failed to load|webgl.*unavailable/i.test(text))
    document.title = '%serror';
})()"""


def bike_events(old, new):
    events = []
    for key in sorted(old ^ new):
        code = {'Shift': 'ShiftLeft', ' ': 'Space'}.get(key, 'Key'+key.upper())
        events.append(['keydown' if key in new else 'keyup', key, code])
    return """(() => {
      const view = document.getElementById('view') || document.querySelector('canvas');
      if (!view) return;
      for (const [type,key,code] of %s)
        view.dispatchEvent(new KeyboardEvent(type,{key,code,bubbles:true,cancelable:true}));
    })()""" % json.dumps(events)


class BikeCampaign(SumpCampaign):
    def __init__(self, game):
        self.bike = None
        self.bike_camera = None
        super().__init__(game)

    def start_ride(self):
        g = self.game
        self.bike = g.op('bike_nyc')
        self.bike.par.autorestart = True
        self.bike.par.alwayscook = True
        self.bike.par.audio.menuIndex = 1
        self.bike_screen = g.op('bike_screen')
        self.bike_info = g.op('bike_status')
        self.bike_input = BikeControls()
        self.bike_keys = set()
        # Only this chapter has no camera gestures. Leave any bound parameters alone.
        source = op('/project1/MediaPipe')
        browser = source.op('webBrowser1') if source else None
        if browser and browser.par.Active.mode == ParMode.CONSTANT and browser.par.Active.eval():
            browser.par.Active = False
            self.bike_camera = browser
            source.unstore('hand_pose_arrived')
        self.retry_at = None
        self.bike_load()
        self.bike.par.active = True
        g.op('ct5_switch').par.index = 4

    def bike_load(self):
        self.bike_keys.clear()
        self.bike_mouse = False
        self.bike_start = time.monotonic()
        self.bike_token = 'LanternNYC-%d-' % int(self.bike_start*1000)
        self.bike_poll_at = self.bike_start + .65
        self.bike_ready = None
        self.bike_pedalled = False
        self.bike_error = False
        uniform(self.bike_screen, 0, 1, 0, 0, int(self.island.clears & 1))
        uniform(self.bike_screen, 1, 0, 0, 0, 0)

    def release_bike_controls(self):
        if self.bike is None:
            return
        try:
            if self.bike_keys:
                self.bike.executeJavaScript(bike_events(self.bike_keys, set()))
            if self.bike_mouse:
                panel = self.game.op('PLAY').panel
                self.bike.interactMouse(panel.u.val, panel.v.val, left=False)
        except _bike_td.tdError:
            pass
        self.bike_keys.clear()
        self.bike_mouse = False

    def stop_ride(self):
        page = self.bike
        if page is None:
            return
        self.release_bike_controls()
        self.game.op('ct5_switch').par.index = 0
        # Switching TOPs removes demand. Apply shutdown while the client is still
        # reachable, including when the page is mid-download. Never stop a shared
        # cef_tdminion by name: the gesture camera owns a separate one.
        page.par.autorestart = False
        page.par.alwayscook = False
        page.par.audio.menuIndex = 0
        page.par.active = False
        # A renderer can disappear between deactivation and the last cook.
        # Release the composited frame even if CEF has already quit.
        for release in (lambda: page.cook(force=True), page.unload, self.bike_screen.unload):
            try:
                release()
            except _bike_td.tdError:
                pass
        self.bike = self.bike_info = self.bike_screen = self.bike_input = None
        self.bike_ready = None
        self.bike_pedalled = self.bike_error = False
        self.bike_token = ''
        if self.bike_camera:
            op('/project1/MediaPipe').unstore('hand_pose_arrived')
            self.bike_camera.par.Active = True
            self.bike_camera = None
            self.retry_at = time.monotonic() + 12.
        self.hand = self.models[0].CameraHand()
        self.island.fair.hand(None)
        self.room.shortcuts.store('pending', set())
        self.room.shortcuts.store('pressed', set())

    def open_chapter(self, target, cleared=False):
        leaving = self.bike is not None and target != 0
        if leaving:
            self.stop_ride()
        super().open_chapter(target, cleared)
        if leaving or target == 0:
            # Bypass the flip to the retired school. Its actor still supplies
            # the shared cat skeleton and its module supplies the camera reader.
            self.progress = 1.
            self.display.par.vec0valuex = 1.
            self.game.op('previous_page').par.index = target
            self.blocked = True
            if target == 0 and self.bike is None:
                self.start_ride()

    def poll_bike(self, now):
        if now < self.bike_poll_at:
            return
        if self.bike_ready is not None and (self.island.clears & 1 or not self.bike_pedalled):
            return
        self.bike_poll_at = now + .5
        text = self.bike_info.text
        speed = _bike_re.search(self.bike_token + r'(\d{1,3})\b', text)
        if speed and self.bike.loaded:
            self.bike_error = False
            if self.bike_ready is None:
                self.bike_ready = now
            # The starting animation can roll above 5 mph before the rider
            # touches a control. Only count a new sample after a pedal input.
            if self.bike_pedalled and int(speed[1]) >= 5 and not self.island.clears & 1:
                self.island.clears |= 1
                self.save.sync(self.island)
                self.vibrate('clear')
                self.chime('win')
            if self.island.clears & 1 or not self.bike_pedalled:
                return
        self.bike_error = bool(self.bike_token+'error' in text or
                               _bike_re.search(r'(?:http_status\t[45]\d\d|error_code\t-\d+)', text))
        if self.bike.loaded:
            self.bike.executeJavaScript(_BIKE_SPEED % (self.bike_token, self.bike_token))

    def update(self, b, dt, hand=None):
        if self.bike is None:
            return super().update(b, dt, hand)
        controls = self.bike_input
        keys, leave, retry = controls.read(self.game, b, dt)
        if leave:
            self.open_chapter(MAP)
            return
        if retry:
            self.release_bike_controls()
            self.bike_load()
            self.bike.par.reload.pulse()
        now = time.monotonic()
        if self.save.failed:
            self.save.sync(self.island)
        try:
            self.poll_bike(now)
            if self.bike_ready is not None and self.bike.loaded:
                panel = self.game.op('PLAY').panel
                left = bool(panel.lselect.val)
                if left or self.bike_mouse:
                    self.bike.interactMouse(panel.u.val, panel.v.val, left=left)
                self.bike_mouse = left
                if keys != self.bike_keys:
                    self.bike.executeJavaScript(bike_events(self.bike_keys, keys))
                    if controls.pad == 'ps':
                        if ' ' in self.bike_keys - keys:
                            self.vibrate('jump')
                        for key, cue in (('b','bell'), ('s','land'), ('e','grab')):
                            if key in keys - self.bike_keys:
                                self.vibrate(cue)
                    self.bike_keys = keys
                    if 'w' in keys and not self.bike_pedalled:
                        self.bike_pedalled = True
                        self.bike_token += 'ride-'
            elif self.bike_ready is not None:
                self.bike_load()
        except _bike_td.tdError:
            # CEF can restart between reading loaded and dispatching a key.
            self.bike_keys.clear()
            self.bike_ready = None
            self.bike_error = True
        age = now - self.bike_start
        state = 0 if self.bike_ready is not None else 3 if self.bike_error else 2 if age>110 else 1
        layout = {'ps':1, 'xbox':2}.get(controls.pad, 0)
        uniform(self.bike_screen, 0, state, layout, int(controls.help), self.island.clears & 1)
        uniform(self.bike_screen, 1, age if state else 0., min(1.,controls.chord_age),
                int(self.bike_ready is not None and now-self.bike_ready < 7.),
                int(getattr(self.island,'return_light',0)==31))


_sump_exit = onExit
def onExit():
    try:
        if _campaign is not None and _campaign.bike is not None:
            _campaign.stop_ride()
    finally:
        _sump_exit()

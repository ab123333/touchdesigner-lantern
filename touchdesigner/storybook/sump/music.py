"""Continuous score for the island, its chapters and modal excursions."""
import math


class IslandMusic:
    def __init__(self):
        self.percent = 40
        self.previous = None
        self.distance_gain = None

    def advance(self, sample, length, distance, dt):
        # Follow the decoder, not scene time. An unopened file or a jump in
        # the TD timeline is not a loop. Count only a tail-to-head wrap.
        if length > 0 and 0 <= sample <= length:
            phase = sample / length
            if self.previous is not None and self.previous > .9 and phase < .1:
                self.percent = min(100, self.percent + 1)
            self.previous = phase

        # Units are island artwork pixels, independent of camera zoom. Keep
        # a quiet bed at the far shore. Off the island use the full base gain.
        target = 1. if distance is None else .16 + .84 / (1. + (distance / 320.) ** 2)
        if self.distance_gain is None or abs(target - self.distance_gain) < .0001:
            self.distance_gain = target
        else:
            self.distance_gain += (target - self.distance_gain) * -math.expm1(-dt / .15)
        return (self.percent / 100.) * self.distance_gain

import json
from pathlib import Path
import time


class MusicMenu:
    """A local volume limit, independent of the per-session score and album."""

    def __init__(self, folder, default=1.):
        self.path = Path(folder) / '.runtime/music.json'
        self.limit = min(100, max(0, round(100*default)))
        self.muted = False
        try:
            saved = json.loads(self.path.read_text(encoding='utf8'))
            if isinstance(saved, dict) and type(saved.get('limit')) is int:
                self.limit = min(100, max(0, saved['limit']))
                self.muted = saved.get('muted') is True
        except (OSError, ValueError):
            pass
        self.dirty = False
        self.visible = self.drag = self.left = self.pad_mode = False
        self.held = set()
        self.direction = self.repeat_at = 0

    def save(self):
        if not self.dirty:
            return
        temp = self.path.with_suffix('.tmp')
        try:
            self.path.parent.mkdir(exist_ok=True, parents=True)
            temp.write_text(json.dumps(dict(limit=self.limit, muted=self.muted)), encoding='utf8')
            temp.replace(self.path)
            self.dirty = False
        except OSError:
            pass  # The in-session setting is usable in a read-only folder.

    @property
    def volume(self):
        return 0. if self.muted else self.limit / 100.

    @staticmethod
    def hit(x, y):
        if 151 <= y <= 213:
            if 57 <= x <= 115: return 1
            if 589 <= x <= 647: return 2
            if 128 <= x <= 576: return 5
        if 58 <= x <= 194 and 228 <= y <= 276: return 3
        if 540 <= x <= 650 and 34 <= y <= 78: return 4
        return 0

    def adjust(self, now, x, y, left, pressed, taps):
        hover = self.hit(x, y)
        click = hover if left and not self.left else 0
        self.left = left
        self.drag = left and (self.drag or click == 5)
        if click == 4:
            self.visible = False
            return hover
        old = (self.limit, self.muted)
        if click == 3 or taps & {'0', 'b4'}:
            if not self.limit:
                self.limit, self.muted = 100, False
            else:
                self.muted = not self.muted
        direction = int(bool(pressed & {'right','b6'}) or (left and hover == 2))
        direction -= int(bool(pressed & {'left','b5'}) or (left and hover == 1))
        step = int(bool(taps & {'right','b6'}) or click == 2)
        step -= int(bool(taps & {'left','b5'}) or click == 1)
        if self.drag:
            self.limit = min(100, max(0, round((x-146.)/4.12)))
            self.muted = False
        elif step or (direction and direction == self.direction and now >= self.repeat_at):
            self.limit = min(100, max(0, self.limit + (step or direction)))
            self.muted = False
            self.repeat_at = now + (.35 if step else .045)
        self.direction = direction
        self.dirty |= old != (self.limit, self.muted)
        return hover

    def poll(self, campaign):
        keys = campaign.room.shortcuts
        taps = set(keys.fetch('pending'))
        pad = campaign.game.op('dualsense_raw')
        buttons = set()
        if not campaign.race.running and pad['connected'][0] > .5:
            buttons = {key for key in ('b9','b4','b5','b6')
                       if pad[key] is not None and pad[key][0] > .5}
        taps.update(buttons - self.held)
        self.held = buttons
        was_open = self.visible
        if taps & {'f2','b9'}:
            self.visible = not was_open
            self.pad_mode = 'b9' in taps
            self.direction = 0
            self.drag = False
            self.left = bool(campaign.mouse.panel.panel.lselect.val)
            if self.visible:
                if hasattr(campaign, 'release_bike_controls'):
                    campaign.release_bike_controls()
                _feedback.stop()
        if not (was_open or self.visible):
            return False

        # Keep cursor clicks and keyboard shortcuts out of the underlying scene.
        keys.store('pending', set())
        campaign.mouse.release()
        campaign.last = time.monotonic()
        if self.visible:
            pressed = set(keys.fetch('pressed')) | buttons
            panel = campaign.mouse.panel.panel
            hover = self.adjust(campaign.last, panel.u.val*1280-288, (1-panel.v.val)*720-174,
                                bool(panel.lselect.val), pressed, taps)
            if self.dirty:
                campaign.music.par.volume = self.volume
            current = round(100*self.volume*campaign.music_mix.par.gain.eval())
            hud = campaign.game.op('music_panel')
            uniform(hud, 0, self.limit, campaign.score.percent, current, int(not self.volume))
            uniform(hud, 1, hover, int(self.pad_mode))
        if self.visible != was_open:
            campaign.game.op('music_switch').par.index = int(self.visible)
            if not self.visible:
                self.save()
        return True

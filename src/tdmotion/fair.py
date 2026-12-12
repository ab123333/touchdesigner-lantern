"""Three playable stalls and the island's stamp book. Uses the existing 5-value CameraHand."""
import json
import math
import os
import tempfile
import time
from pathlib import Path


class Fair:
    WALK, BELLS, PETALS, LIGHTS, BOOK = range(5)
    PLAY, SHOW, MISS, WON = range(4)
    MELODIES = ((0, 2, 1), (1, 0, 2, 0, 1))
    HEIGHTS = (.67, .30, .83)
    # Horizontal stick traverses a row, vertical stick changes category.
    ROWS = ((0, 1, 2), (9, 10, 11), (3, 4, 5), (6, 7, 8))

    def __init__(self):
        self.seals = 0
        self.night = False
        self.dusk = 0.
        self.sound = True
        self.trail = -1
        self.attempt = 0
        self.open(self.WALK)

    def open(self, mode):
        self.mode = mode
        self.state = self.SHOW if mode == self.BELLS else self.PLAY
        self.time = self.timer = self.flash = self.mistake = 0.
        self.axis = [0, 0]
        self.row = 1
        self.lane = self.round = self.count = 0
        self.light = -1
        self.signal = None
        self.grip = self.armed = self.drag = self.visible = False
        self.hx = self.hy = .5
        self.hover = -1
        self.turns = [1, 2, 3]
        self.spin = [float(v) for v in self.turns]
        self.level = [.04] * 3
        self.lit = 0
        self.fresh = False

    @property
    def destination(self):
        return self.ROWS[self.row][self.lane]

    @property
    def melody(self):
        seq = self.MELODIES[self.round]
        return tuple((n + self.attempt) % 3 for n in seq)

    def event(self, lane, sound):
        self.light, self.signal, self.flash = lane, sound, .39

    def choose(self, dx, dy):
        for n, v in enumerate((dx, dy)):
            direction = 1 if v > .53 else -1 if v < -.53 else 0
            if direction and self.axis[n] != direction:
                if n == 0 and not self.drag:
                    self.lane = (self.lane + direction) % 3
                elif n == 1 and self.mode == self.BOOK:
                    self.row = (self.row + direction) % 4
                self.signal = 'tick'
            if direction or abs(v) < .25:
                self.axis[n] = direction

    def hand(self, sample):
        # Losing a hand is cancellation, never a release or confirmation.
        self.visible = sample is not None
        if not self.visible:
            self.armed = self.grip = False
            if self.drag == 'hand':
                self.drag = False
            self.hover = -1
            return False, False
        tx, ty, ix, iy, ratio = sample
        self.hx, self.hy = (tx+ix)*.5, (ty+iy)*.5
        self.hover = 0 if self.hx < .405 else 2 if self.hx > .595 else 1
        if ratio >= .55:
            released = self.grip
            self.armed, self.grip = True, False
            return False, released
        if ratio <= .31 and self.armed:
            self.grip, self.armed = True, False
            return True, False
        return False, False

    def win(self):
        bit = 1 << (self.mode-1)
        self.fresh = not self.seals & bit
        self.seals |= bit
        if self.fresh and self.seals == 7:
            self.night = True
        self.timer, self.state = 0., self.WON
        self.signal = 'win'

    def bells(self, press):
        if self.state == self.MISS:
            if self.timer >= .75:
                self.timer, self.state = 0., self.SHOW
            return
        if self.state == self.SHOW:
            if self.timer >= .55 + self.count * .63:
                if self.count == len(self.melody):
                    self.timer, self.count, self.state = 0., 0, self.PLAY
                else:
                    n = self.melody[self.count]
                    self.event(n, 'note'+str(n))
                    self.count += 1
            return
        if not press:
            return
        if self.lane != self.melody[self.count]:
            self.event(self.lane, 'miss')
            self.state, self.timer, self.count = self.MISS, 0., 0
            return
        self.event(self.lane, 'note'+str(self.lane))
        self.count += 1
        if self.count == len(self.melody):
            if self.round == 1:
                self.attempt = (self.attempt+1) % 3
                self.win()
            else:
                self.state, self.round, self.count, self.timer = self.SHOW, 1, 0, -.24

    def petals(self, dt, press):
        if press:
            self.event(self.lane, 'turn')
            for i in range(3):
                if abs(i-self.lane) <= 1:
                    self.turns[i] += 1
        for i in range(3):
            self.spin[i] += (self.turns[i]-self.spin[i])*(1.-math.exp(-dt*17.))
        if all(n % 4 == 0 for n in self.turns) and max(n-s for n,s in zip(self.turns,self.spin)) < .05:
            self.win()

    def lights(self, dt, held, press, pinch, released, dy):
        i = self.lane
        if self.lit & (1 << i):
            return
        if not self.drag:
            if pinch:
                self.drag = 'hand'
                self.origin = self.hy
                self.start = self.level[i]
            elif press:
                self.drag = 'key'
        if not self.drag:
            self.level[i] = max(.04, self.level[i]-dt*.65)
            return
        if self.drag == 'hand':
            h = self.start+(self.origin-self.hy)*3.3
            drop = released
        else:
            h = self.level[i]+dt*(-dy*.67 if abs(dy)>.3 else .46)
            drop = not held
        self.level[i] = min(1., max(.04, h))
        if drop:
            self.drag = False
            if abs(self.level[i]-self.HEIGHTS[i]) <= .113:
                self.lit |= 1 << i
                self.level[i] = self.HEIGHTS[i]
                self.event(i, 'note'+str(i))
                if self.lit == 7:
                    self.win()
                else:
                    self.lane = next(k for k in range(3) if not self.lit & (1 << k))
            else:
                self.mistake = .65
                self.event(i, 'miss')

    def update(self, b, edges, dt, sample=None):
        self.signal = None
        self.time += dt
        self.timer += dt
        self.flash = max(0., self.flash-dt)
        self.mistake = max(0., self.mistake-dt)
        pinch, released = self.hand(sample)
        accept = bool({'use','accept'} & edges)
        if 'menu' in edges or 'journal' in edges or (self.state == self.WON and
                (self.timer > 2.5 or (self.timer > .38 and (accept or pinch)))):
            self.open(self.WALK)
            return
        if self.state == self.WON:
            return
        if self.mode == self.BOOK:
            self.choose(b.get('dx',0.), b.get('dy',0.))
            if 'dash' in edges and self.seals == 7:
                self.night = not self.night
                self.signal = 'turn'
            if accept:
                self.trail = self.destination if self.trail != self.destination else -1
                self.open(self.WALK)
            return
        if 'reset' in edges or 'dash' in edges:
            level = self.round if self.mode == self.BELLS and 'dash' in edges else 0
            self.open(self.mode)
            self.round = level
            return
        self.choose(b.get('dx',0.), 0.)
        if pinch and not self.drag:
            self.lane = self.hover
        if self.mode == self.BELLS:
            self.bells(accept or pinch)
        elif self.mode == self.PETALS:
            self.petals(dt, accept or pinch)
        elif self.mode == self.LIGHTS:
            self.lights(dt, b.get('use') or b.get('accept'), accept, pinch, released, b.get('dy',0.))

    def channels(self):
        values = (self.count,self.round,len(self.melody),self.timer)
        if self.mode == self.PETALS:
            values = (*self.spin, sum(1<<i for i,n in enumerate(self.turns) if n%4 == 0))
        elif self.mode == self.LIGHTS:
            values = (*self.level, self.lit)
        elif self.mode == self.BOOK:
            values = (self.row,self.destination,self.trail,0)
        return ((self.mode,self.lane,self.time,self.seals), values,
                (self.state,self.light,self.flash,self.mistake),
                (self.hx,self.hy,int(self.grip),self.hover))


class TravelSave:
    """Only completed objectives and preferences survive a cold start."""
    def __init__(self, filename, island):
        self.path = Path(filename)
        self.failed = False
        self.last = None
        self.retry_at = 0.
        self.pending = None
        self.pending_data = None
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(data,dict) or data.get('version') != 1:
                return
            for field,limit in (('clears',7), ('stamps',63), ('seals',7)):
                v = data.get(field)
                if type(v) is not int or not 0 <= v <= limit:
                    return
            island.clears, island.stamps = data['clears'], data['stamps']
            f = island.fair
            f.seals = data['seals']
            f.night = f.seals == 7 and data.get('night') is True
            f.dusk = float(f.night)
            f.sound = data.get('sound') is not False
        except (OSError, ValueError):
            pass
        finally:
            self.last = self.snapshot(island)

    @staticmethod
    def snapshot(a):
        return dict(version=1, clears=a.clears, stamps=a.stamps, seals=a.fair.seals,
                    night=a.fair.night, sound=a.fair.sound)

    def sync(self, a, force=False):
        data = self.snapshot(a)
        if data == self.last and not self.pending:
            self.failed = False
            return
        if not force and time.monotonic() < self.retry_at:
            return
        try:
            self.path.parent.mkdir(exist_ok=True, parents=True)
            if self.pending is None:
                fd, name = tempfile.mkstemp(prefix='album-',suffix='.tmp',dir=self.path.parent)
                os.close(fd)
                self.pending = Path(name)
            if data != self.pending_data or not self.pending.exists():
                self.pending_data = None
                self.pending.write_text(json.dumps(data),encoding='utf-8')
                self.pending_data = data
            # On Windows antivirus/indexers may temporarily hold either file.
            # Retry the same file later without stalling the animation thread.
            os.replace(self.pending, self.path)
            self.last = data
            self.pending = self.pending_data = None
            self.retry_at = 0.
            self.failed = False
        except OSError:
            self.failed = True
            self.retry_at = time.monotonic()+.45

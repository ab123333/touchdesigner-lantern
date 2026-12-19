"""One Paper Sneeze. Simulation in the 1585 x 992 illustration's coordinates.

Phases 0 approach, 1 fan, 2 caught, 3 sneeze, 4 bell, 5 cross, 6 won.
The host supplies elapsed seconds and reads one frame's ordered events from
game.events. No wall clock, TD state, sound or device access is needed here.
"""
import math


class DragonGame:
    WHEEL = 250.
    TARGET = .58
    TRAVEL = 240.  # Illustration pixels of hand motion per full fan sweep.
    SCALE = 720./992.
    MARGIN = (1280.-1585.*SCALE)/2.

    def __init__(self):
        self.x, self.y = 183., 768.
        self.face = 1.
        self.speed = self.step_cycle = self.clock = 0.
        self.phase = 0
        self.events = []
        self.win_age = self.lift = self.door = 0.
        self.sniff = self.blast = -1.
        self.paper_x, self.paper_y = 520., 602.
        self.gripped = self.hand_grip = self.hover = self.near = False
        self.hand_x = self.hand_y = -1.
        self._docking = self._wait_open = False
        self._grip_origin = self._loss = 0.
        self._last_hand = (0., 0.)
        self._flight = self._mane = 0.
        self._tease = 0.
        self._high = False

    @property
    def ready(self):
        return self.phase == 1

    @property
    def won(self):
        return self.phase == 6

    @staticmethod
    def _ease(t):
        t = min(1., max(0., t))
        return t*t*(3.-2.*t)

    @classmethod
    def floor(cls, x):
        return 768.+6.*cls._ease((x-228.)/107.)-26.*cls._ease((x-1380.)/100.)

    @classmethod
    def _sample(cls, hand):
        if hand is None or len(hand) != 5 or not all(math.isfinite(v) for v in hand):
            return None
        tx, ty, ix, iy, ratio = hand
        if ratio < 0. or not all(0. <= v <= 1. for v in (tx, ty, ix, iy)):
            return None
        return ((640.*(tx+ix)-cls.MARGIN)/cls.SCALE, 496.*(ty+iy), ratio)

    def _pinch(self, dt, sample, manual):
        if sample is None:
            self.hand_x = self.hand_y = -1.
            self.hover = False
            self._loss += dt
            if self.hand_grip and (manual or self._loss >= .15-1.e-9):
                self.hand_grip = False
                self._wait_open = True
            return

        x, y, ratio = sample
        self.hand_x, self.hand_y = x, y
        # A generous fan-shaped pick area includes the wheel and all three
        # blades. Once caught, the fingers can climb beyond the top blade.
        self.hover = (225. <= x <= 622. and 413. <= y <= 824.
                      and math.hypot(x-316., y-683.) < 341.)
        if self.hand_grip and self._loss and math.dist((x, y), self._last_hand) > 170.:
            self.hand_grip = False
            self._wait_open = True
        self._loss = 0.
        self._last_hand = x, y
        if ratio >= .55:
            self.hand_grip = self._wait_open = False
        elif manual:
            self.hand_grip = False
            self._wait_open = True
        elif ratio <= .35 and self.hover and not self._wait_open and not self.hand_grip:
            self.hand_grip = True
            self._grip_origin = y+self.lift*self.TRAVEL

    def _walk(self, dt, dx, using):
        old = self.x
        if self.phase < 2:
            if using:
                self._docking = True
            elif dx:
                self._docking = False
            if self._docking:
                gap = self.WHEEL-self.x
                self.x += max(-185.*dt, min(185.*dt, gap))
                self._docking = self.x != self.WHEEL
            else:
                self.x = max(82., min(320., self.x+dx*175.*dt))
            if 210. <= self.x <= 335.:
                if self.phase == 0:
                    self.events.append('ready')
                self.phase = 1
            else:
                self.phase = 0
        elif self.phase == 5:
            self.x = max(82., min(1518., self.x+dx*175.*dt))
            if self.x >= 1518.:
                self.phase = 6
                self.events.append('win')

        self.y = self.floor(self.x)
        self.speed = (self.x-old)/dt
        if self.speed:
            self.face = math.copysign(1., self.speed)
            self.step_cycle += math.tau*abs(self.x-old)/92.
        if using and self.ready and not self._docking:
            self.face = 1.
        if self.won:
            self.speed = 0.

    def _fan(self, dt, dy, using):
        grip = self.ready and using
        if grip != self.gripped:
            self.events.append('grip' if grip else 'release')
            self.gripped = grip
        if self.hand_grip and self._loss:
            # Preserve the pose on a dropped camera packet. Do not award a
            # catch or move the paper from stale finger coordinates.
            return
        if grip:
            self._tease = 2.
            if self.hand_grip:
                goal = min(1., max(0., (self._grip_origin-self.hand_y)/self.TRAVEL))
                self.lift += (goal-self.lift)*(1.-math.exp(-12.*dt))
            else:
                self.lift = min(1., max(0., self.lift-.54*dy*dt))
        else:
            self.lift *= math.exp(-1.75*dt)

        # Wider exit band keeps a noisy hand from retriggering the cue.
        near = grip and abs(self.lift-self.TARGET) <= (.135 if self.near else .11)
        if near and not self.near:
            self.events.append('near')
        self.near = near
        high = self._ease((self.lift-.715)/.25)
        self._mane += (high-self._mane)*(1.-math.exp(-6.*dt))

        if near:
            goal = 1.
        elif grip:
            goal = .62*self._ease(self.lift/.47)-.18*high
            if self.lift < self.TARGET-.11:
                # A weak gust cannot sustain the paper between breaths.
                goal *= .58+.42*math.sin(2.1*self.clock)
        elif self.ready and self._tease < 1.8:
            # One unprompted gust shows what the fan can do at the wheel.
            self._tease += dt
            goal = .19*math.sin(math.pi*self._tease/1.8)**2
        else:
            goal = 0.

        # Inhalation changes drift speed, never the validity of the angle.
        # Passing quickly through the band is not enough to solve the puzzle.
        drift = .40+.10*math.sin(self.clock*3.4)
        self._flight += max(-.58*dt, min(drift*dt, goal-self._flight))
        t = self._flight
        if t > .82:
            u = (t-.82)/.18
            t = .82+.18*(u+u*u-u*u*u)
        flutter = math.sin(math.pi*t)*math.sin(self.clock*6.3)
        self.paper_x = 520.+215.*t
        y = 602.-159.*t-20.*math.sin(math.tau*t)+3.4*flutter
        mane_y = 370.+4.*math.sin(self.clock*3.7)
        self.paper_y = y+(mane_y-y)*self._mane*self._ease(t/.44)
        if self.lift < .74:
            self._high = False
        if grip and not self._high and self.lift > .80 and self.paper_y < 410.:
            self._high = True
            self.events.append('high')

        if near and self._flight >= 1.-1.e-9:
            self.phase = 2
            self.sniff = 0.
            self.paper_x, self.paper_y = 735., 443.
            self.gripped = self.hand_grip = self.hover = self.near = False
            self.hand_x = self.hand_y = -1.
            self.events.append('sniff')

    def _sequence(self, dt):
        self.lift *= math.exp(-1.75*dt)
        self.sniff += dt
        if self.sniff < .50-1.e-9:
            return
        self.blast = max(0., self.sniff-.50)
        if self.phase == 2:
            self.phase = 3
            self.events.append('sneeze')
        if self.phase == 3 and self.blast >= .48-1.e-9:
            self.phase = 4
            self.events.append('bell')
        if self.phase == 4 and self.blast >= .85-1.e-9:
            self.phase = 5
            self.events.append('lock')
        self.door = self._ease((self.blast-.85)/.60)

    def advance(self, dt, buttons, hand=None):
        """Advance by seconds. Pass zero to pause. Axes are right and down positive."""
        self.events = []
        if not math.isfinite(dt) or dt <= 0.:
            return
        if self.won:
            self.win_age += dt
            self.clock += dt
            return
        sample = self._sample(hand)
        dx = min(1., max(-1., buttons.get('dx', 0.)))
        dy = min(1., max(-1., buttons.get('dy', 0.)))
        manual = bool(buttons.get('use'))
        # Small substeps keep timings and hand filtering independent of the
        # render rate. Accumulate all crossed events, even on a slow frame.
        count = max(1, math.ceil(dt*120.-1.e-9))
        step = dt/count
        for _ in range(count):
            self.clock += step
            if self.phase < 2:
                self._pinch(step, sample, manual)
                using = manual or self.hand_grip
                self._walk(step, dx, using)
                self._fan(step, dy, using)
            else:
                self._walk(step, dx, False)
                if self.won:
                    break
                self._sequence(step)

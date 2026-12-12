"""Screen-space picking for the two side-view wooden bridges. Runs once per input sample."""
import math


class PlankPuzzle:
    def __init__(self, attic=False):
        self.attic = attic
        self.count = 2 if attic else 1
        self.home = ((388., 245.), (672., 272.)) if attic else ((532., 293.),)
        self.slots = ((483.5, 490.), (574.5, 490.)) if attic else ((0., 613.),)
        self.pos = list(self.home)
        self.angle = [0.]*self.count
        self.active = self.manual = self.closed = self.armed = self.aligned = False
        self.cursor = self.home[0]
        self.held = self.hover = self.recent = -1
        self.mask = self.visible = 0
        self.flash = self.error = self.loss = 0.
        self.age = 0.
        self.event = None

    @property
    def complete(self):
        return self.mask == (1 << self.count)-1

    def start(self, x):
        if self.active or self.complete:
            return
        if not self.attic:
            pan = 3.03*math.tanh(.42*(x+.82))
            self.slots = ((640.+(5.325-pan)*1280./10.6, 613.),)
        self.active = True

    def _cancel(self):
        self.held = self.hover = -1
        self.closed = self.armed = self.aligned = False
        self.visible = 0

    def _target(self, i):
        x,y = self.pos[i]
        a,b = self.slots[i]
        return abs(x-a) <= (41. if self.attic else 56.) and abs(y-b) <= 39.

    def _hover(self):
        x,y = self.cursor
        candidates = [(math.hypot(x-px,y-py), i) for i,(px,py) in enumerate(self.pos)
                      if not self.mask & (1<<i) and abs(x-px) <= (57 if self.attic else 103)
                      and abs(y-py)<=39]
        return min(candidates)[1] if candidates else -1

    def _sample(self, dt, buttons, hand):
        if self.manual:
            # The left stick is only borrowed while the character is on the safe ledge.
            dx,dy = buttons.get('dx',0.),buttons.get('dy',0.)
            ds = dt*390./max(1.,math.hypot(dx,dy))
            x,y = self.cursor
            self.cursor = max(20.,min(1260.,x+dx*ds)), max(154.,min(686.,y+dy*ds))
            return .15 if buttons.get('use') else .8
        if hand is None or not all(math.isfinite(v) for v in hand):
            self.loss += dt
            self.visible = 0
            self.armed = False
            if self.loss >= .13:
                self._cancel()
            return None
        tx,ty,ix,iy,ratio = hand
        # An open hand after a tracking gap can never silently drop a board into a slot.
        if self.loss and self.held >= 0 and ratio >= .55:
            self._cancel()
        if self.loss and self.held>=0 and math.hypot(640*(tx+ix)-self.cursor[0],360*(ty+iy)-self.cursor[1])>135:
            self._cancel()
        self.loss = 0.
        target = (640.*(tx+ix),360.*(ty+iy))
        k = 1.-math.exp(-34.*dt) if self.visible else 1.
        self.cursor = tuple(v+(w-v)*k for v,w in zip(self.cursor,target))
        return ratio

    def update(self, dt, buttons, edges, hand):
        self.event = None
        self.flash = max(0.,self.flash-dt)
        self.error = max(0.,self.error-dt)
        if not self.active:
            return
        self.age += dt
        if 'journal' in edges:
            self._cancel()
            self.manual = not self.manual
            self.cursor = self.home[next(i for i in range(self.count) if not self.mask & (1<<i))]
            self.loss = 0.
        for i in range(self.count):
            if self.mask & (1<<i) or i==self.held:
                continue
            k = 1.-math.exp(-dt*13.)
            self.pos[i] = tuple(p+(h-p)*k for p,h in zip(self.pos[i],self.home[i]))
            self.angle[i] *= 1.-k
        ratio = self._sample(dt,buttons,hand)
        if ratio is None:
            return
        self.hover = self._hover()
        x,y = self.cursor
        if ratio >= .55:
            if self.held >= 0:
                i = self.held
                # Match what was green on the preceding frame, not the midpoint of
                # the fingers as they spread apart to release the object.
                if self.aligned:
                    self.pos[i] = self.slots[i]
                    self.angle[i] = 0.
                    self.mask |= 1<<i
                    self.recent,self.flash = i,.5
                    self.event = 'bridge' if self.complete else 'fit'
                    self.active = not self.complete
                else:
                    self.event,self.error = 'reject',.65
                self.held = self.hover = -1
                self.aligned = False
            self.armed,self.closed = True,False
        elif ratio <= .31 and self.armed:
            self.closed,self.armed = True,False
            if self.hover>=0:
                self.held = self.hover
                px,py = self.pos[self.held]
                self.offset = px-x,py-y
                self.event = 'grab'
        if self.held>=0:
            i = self.held
            ox,oy = self.offset
            px = max(95.,min(1185.,x+ox))
            py = max(170.,min(679.,y+oy))
            tilt = max(-.18,min(.18,(px-self.pos[i][0])*.011))
            self.pos[i] = (px,py)
            good = self._target(i)
            self.angle[i] += ((0. if good else tilt)-self.angle[i])*(1.-math.exp(-dt*16.))
            if good and not self.aligned:
                self.event = 'align'
            self.aligned = good
        self.visible = 2 if self.closed else 1 if self.armed else 3

    def prompt(self):
        if self.error>0 and self.held<0:
            return 69
        if self.held>=0:
            if self.manual:
                return 74 if self.aligned else 73
            return 68 if self.aligned else 67 if self.attic else 66
        if self.manual:
            return 72 if self.hover>=0 else 71
        return 65 if self.hover>=0 and self.armed else 70 if self.visible==3 else 64

    def uniforms(self):
        return ((int(self.active),self.mask,self.held,self.hover),
                (*self.pos[0],*self.pos[-1]),
                (*self.slots[0],int(self.aligned),self.error),
                (*self.cursor,self.visible,int(self.manual)),
                (self.angle[0],self.angle[-1],self.flash,self.recent))

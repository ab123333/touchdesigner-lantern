"""Overworld navigation and optional discoveries, in the illustration's own coordinates."""
import math
from .fair import Fair

# The same nodes anchor the prompts, walking lanes and return spawns.
STOPS = ((231,565),(836,323),(1467,518),(338,807),(836,813),(1350,806),
         (218,176),(1440,184),(836,577), (495,250), (1165,250), (1075,740))
# Ground footprints and shoreline follow the uncluttered hand-painted island.
OBSTACLES = ((196,412,181,129),(835,220,176,78),(836,484,190,79),
             (1342,449,46,78),(1597,449,48,78),(324,759,60,46),
             (208,137,36,26),(1440,145,34,25),(1355,788,32,19),
             (495,195,62,36),(1165,195,62,36),(1075,685,62,36))
SHORE = ((75,202),(138,640),(218,788),(340,836),(485,820),(578,824),
         (694,787),(803,774),(804,841),(868,841),(869,774),(987,774),
         (1116,840),(1283,822),(1400,812),(1482,755),(1560,642),(1575,292))


def ground(x,y):
    x = min(1560.,max(113.,x))
    y = max(78.,y)
    for a,b,rx,ry in OBSTACLES:
        nx,ny = (x-a)/rx,(y-b)/ry
        if nx*nx+ny*ny<1.:
            # Resolve along the surface normal, so diagonal movement slides along scenery.
            k = (1.-nx*nx-ny*ny)/max(.00001,2*((nx/rx)**2+(ny/ry)**2))
            x,y = x+k*nx/rx,y+k*ny/ry
    if 659<x<1010 and 72<y<282:
        if x<709: x=659.
        elif x>960: x=1010.
        else: y=282.
    for (a,b),(c,d) in zip(SHORE,SHORE[1:]):
        if a<=x<=c:
            y=min(y,b+(d-b)*(x-a)/(c-a))
            break
    return x,y


class Island:
    def __init__(self):
        self.fair = Fair()
        self.x, self.y = STOPS[0]
        self.face = 1
        self.walk = self.clock = self.speed = self.action = self.gauge = 0.
        self.stamps = self.clears = self.note = 0
        self.notice = self.burst = self.cooldown = self.dashing = 0.
        self.focus = 0
        self.zoom = 0.
        self.cx, self.cy = 836.,470.5
        self.overview = True
        self.first_walk = True
        self.mode = 0
        self.rotor = 0.

    def arrive(self, level, cleared):
        self.x,self.y = STOPS[level]
        self.focus = level
        self.mode = self.speed = self.notice = self.dashing = self.action = self.gauge = 0
        if cleared:
            self.clears |= 1 << level
            self.reward(18 if self.clears != 7 else 19)
        self.follow(1.)

    def say(self,n,seconds=1.6):
        self.note, self.notice = n, seconds

    def reward(self,n):
        self.burst = 1.45
        self.say(n,2.1)

    def stamp(self,index):
        self.stamps |= 1 << index
        self.reward(17 if self.stamps & 7 == 7 and index < 3 else 11+index)
        self.mode = self.gauge = self.action = 0

    def follow(self,dt):
        z = self.zoom
        hw,hh = 836.-265.*z,470.5-149.31*z
        k = 1.-math.exp(-dt*6.5)
        self.cx += (self.x-self.cx)*k
        self.cy += (self.y-self.cy)*k
        self.cx = min(1672.-hw,max(hw,self.cx))
        self.cy = min(941.-hh,max(hh,self.cy))

    def update(self,b,edges,dt,hand=None):
        self.clock += dt
        self.rotor += dt*(2.8 if self.stamps & 1 else 1.35 if self.focus==3 else .52)
        self.burst = max(0., self.burst-dt)
        self.notice = max(0.,self.notice-dt)
        self.cooldown = max(0.,self.cooldown-dt)
        f = self.fair
        f.signal = None
        f.dusk += (float(f.night)-f.dusk)*(1.-math.exp(-dt*2.1))
        if f.mode:
            won = f.state == f.WON
            f.update(b,edges,dt,hand)
            if won and not f.mode:
                self.reward(60 if f.seals < 7 else 61)
            return
        if 'journal' in edges:
            f.open(f.BOOK)
            f.signal = 'turn'
            self.dashing = self.speed = 0.
            return
        if 'wide' in edges or 'menu' in edges:
            self.first_walk = False
            self.overview = not self.overview
        self.zoom += ((0. if self.overview or self.clock<1.45 else 1.)-self.zoom)*(1.-math.exp(-dt*3.1))
        mx,my = b.get('dx',0.),b.get('dy',0.)
        length = math.hypot(mx,my)
        if length > 1.:
            mx,my = mx/length,my/length
        if length>.15 and 'dash' in edges and self.cooldown<=0.:
            self.dashing,self.cooldown = .17,.54
        self.dashing = max(0.,self.dashing-dt)
        oldx,oldy = self.x,self.y
        if length>.15:
            if self.first_walk:
                self.overview = self.first_walk = False
            if abs(mx)>.12:
                self.face = 1 if mx>0 else -1
            # Bound the integration step so sprinting never skips a fork.
            steps = max(1,math.ceil(dt*90))
            distance = (504 if self.dashing else 218)*dt/steps
            for _ in range(steps):
                x,y = self.x+mx*distance,self.y+my*distance
                self.x,self.y = ground(x,y)
        travel = math.hypot(self.x-oldx,self.y-oldy)
        self.walk += travel*.073
        self.speed = min(1.,travel/max(.01,dt*150))
        self.follow(dt)
        distances = [math.hypot(self.x-x,self.y-y) for x,y in STOPS]
        i = distances.index(min(distances))
        if distances[i] > (99 if i<3 else 78):
            i = -1
        if self.y>=375 and math.hypot(self.x-836,self.y-397)<68:
            i=8
        if i != self.focus:
            f.hand(None)
            self.focus,self.action,self.gauge,self.mode,self.notice = i,0.,0.,0,0.
        # Each place needs its own open-hand sample. Carrying a closed hand
        # through a stop must never spend a stamp or trigger the fast-travel loop.
        pinch,_ = f.hand(hand if i >= 3 else None)
        press = bool({'accept','use'} & edges) or pinch
        held = b.get('use') or b.get('accept') or f.grip
        if i < 0:
            return
        if f.trail == i:
            f.trail = -1
        if i < 3:
            if press:
                return i
            return
        if i>=9:
            if press:
                f.open(i-8)
                f.signal = 'turn'
                self.dashing = self.speed = 0.
            return
        if self.stamps & (1 << (i-3)):
            if press and i in (3,4,5) and self.stamps&7 == 7:
                self.x,self.y = STOPS[3+(i-2)%3]
                self.focus = 3+(i-2)%3
                self.reward(20)
            elif press:
                self.reward(11+i-3)
            return
        self.action += dt
        if i==3:
            self.gauge = .5+.5*math.sin(self.action*3.15-1.57)
            if press:
                if .32<=self.gauge<=.68:
                    self.stamp(0)
                else:
                    self.say(9,.48)
        elif i==4:
            if not self.mode and press:
                self.mode,self.action = 1,0.
            elif self.mode:
                self.gauge = min(1.,self.action/1.45)
                if self.action>2.55 or (press and self.action<1.45):
                    self.mode,self.gauge = 0,0.
                    self.say(10,.78)
                elif press:
                    self.stamp(1)
        elif i==5:
            self.gauge = min(1.,max(0.,self.gauge+(dt*.74 if held else -dt*.55)))
            if self.gauge>=1.:
                self.stamp(2)
        elif press:
            self.stamp(i-3)

    def prompt(self):
        if self.notice:
            return self.note
        i = self.focus
        if i<0:
            return 0
        if i<3:
            return i+1
        if i>=9:
            return 57+i-9
        if self.stamps & (1 << (i-3)):
            return 21 if i<=5 and self.stamps&7==7 else 22
        if i==4 and self.mode:
            return 24 if self.gauge>=1. else 23
        return (4,5,6,7,8,25)[i-3]

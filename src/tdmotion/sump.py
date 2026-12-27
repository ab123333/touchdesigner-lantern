"""Sump. Original traversal greybox. Metres, Y up, +Z north, yaw clockwise."""
import math

# Walkable panels: x limits, z limits and surface height. The narrow west
# crossing deliberately has one missing segment. The two shaft floors move.
PANELS = [
    (-3,3,-15.9,-4,0), (-4,4,-4,4,0),
    (-9.4,-4,-1.32,1.32,0),(-16,-10.6,-1.32,1.32,0),
    (-24,-16,-4,2.5,0),(-24,-21,2.5,4.5,0),
    (-2,2,4,13.8,0),(-3.8,3.8,18.2,20,0),
    (-4,-2.2,13.8,18.2,0),(2.2,4,13.8,18.2,0),
    (4,14,-2,2,0),(14,22,-6,-3.35,0),(14,22,-1.75,3.5,0),
    (14,15.1,-3.35,-1.75,0),(16.9,22,-3.35,-1.75,0),
    (-23,-17,2.5,6,-5),(-22,-18,6,12,-5),(-24,-16,12,20,-5),
    (-16,-4,14.55,17.45,-5),
    (-4,-2.2,12,20,-5),(2.2,4,12,20,-5),(-2.2,2.2,12,13.8,-5),
    (-2.2,2.2,18.2,20,-5),(4,14,14,18,-5),
    (14,16.2,12,20,-5),(19.8,22,12,20,-5),
    (16.2,19.8,12,14.2,-5),(16.2,19.8,17.8,20,-5),
    (14,22,12,20,-10),(16,20,4,12,-10),
    (14,22,-5,4,-10),(4,14,-1.65,1.65,-10),(-4,4,-4,4,-10),
    (-2,2,-7.8,-4,-10),(-4,-2.2,-13,-7.8,-10),(2.2,4,-13,-7.8,-10),
    (-2.2,2.2,-13,-12.2,-10),
    (-2.2,2.2,-18,-12.2,-15),(-4,-2.2,-13,-7.8,-15),(2.2,4,-13,-7.8,-15),
    # Optional branches lead to tool cases.
    (-3.5,3.5,-23,-18,-15),(-13,-10,17.45,21,-5),(7.5,10.5,-5,-1.65,-10),
    # Across the broken pipe, the service ladder reconnects behind the west patrol.
    (-14.3,-11.7,1.32,7.95,0), (-14.3,-11.7,8,14.55,-5),
    # Walk around the outside of the east barrel after falling through its grate.
    (13.2,15.6,4,12,-10),
    # North drain, joining the pool to the far side of the two-valve gate.
    (6.7,9.3,1.65,5.7,-10), (-1.3,9.3,5.7,8.3,-10), (-1.3,1.3,4,5.7,-10)
]
# Walls shared by physics and mesh. x0,x1,z0,z1,bottom,top.
WALLS=[]
def wall(x0,x1,z0,z1,y,h=4.45):
    WALLS.append((x0,x1,z0,z1,y,y+h))
def hallway(x,z0,z1,y,width=4.0,h=4.45):
    for side in (-1,1):
        a=x+side*(width/2.+.2)
        wall(a-.2,a+.2,z0,z1,y,h)
hallway(0,-15.9,-4,0,6,6)
wall(-3,3,-16.3,-15.9,0,6)
hallway(-20,5.8,12,-5)
hallway(18,4,12,-10)
hallway(0,-18,-12.2,-15,4.4)
hallway(0,-7.8,-4,-10)
for a,b in ((-24,-16),(14,22)):
    wall(a,b,20,20.5,-10 if a>0 else -5,12)
wall(-24.5,-24,-4,20,-6,11)
wall(22,22.5,-6,20,-11,16)
wall(-24,-16,-4.4,-4,0)
wall(14,22,-6.5,-6,-10,15)
wall(14,22,3.5,3.9,0)
wall(-22,-18,2.05,2.5,-5,5)
wall(-3.5,3.5,-23.5,-23,-15)
wall(-4,4,20,20.45,-5,10)
for x in (-4.25,4.25):
    for z in (-4.25,4.25):
        wall(x-.53,x+.53,z-.53,z+.53,-13,21)
# Side walls bound the gate corridors, including the back route.
for z in (-2.2,2.2):
    wall(4,8.9,z-.18,z+.18,0,4.35)
for z in (13.8,18.2):
    wall(4,12,z-.18,z+.18,-5)
for z in (-1.85,1.85):
    wall(10.5,14,z-.18,z+.18,-10)
hallway(0,4,8.8,0)
# Keep both ladder approaches open at their junctions. The back stop is
# below the upper floor and the descent travels on its north side.
hallway(-13,1.32,7.95,0,2.6,1.25)
hallway(-13,8,14.55,-5,2.6,1.25)
wall(-14.3,-11.7,7.65,8,-5,4.45)
# A narrow service walk shares the outside wall of the east barrel.
# Solid partitions prevent sprint-jumps into the drain before the valves.
wall(12.8,13.2,4,12,-10)
wall(9.3,9.7,1.65,8.7,-10)
wall(9.7,10.5,1.67,2.03,-10)
wall(10.5,10.9,-5.4,-2.03,-10)
wall(-1.7,9.3,8.3,8.7,-10)
wall(-1.7,-1.3,4,8.3,-10)
wall(1.3,1.7,4,5.7,-10)
wall(1.7,6.7,5.3,5.7,-10)
wall(6.3,6.7,1.65,5.3,-10)
# Interactions and pivot data, indexed by group. Gate IDs also index blockers.
EAST=math.pi/2
FIXTURES=[
    ('wheel',1,-20,-5,17.6,0),('wheel',2,19.6,-10,0,EAST),
    ('lever',3,1.2,0,8,0),('lever',4,8,0,1.22,EAST),
    ('gate',5,0,0,5.8,0),('gate',6,5.8,0,0,EAST),
    ('gate',7,6,-5,16,EAST),('gate',8,12,-10,0,EAST),
    ('gate',9,0,-15,-16.45,0),('lift',10,0,-5,16,0),
    ('lift',11,0,-10,-10,0),('grate',12,18,-5,16,0),
    ('cache',13,-22.6,0,-2.7,0),('cache',14,-11.5,-5,20,0),('cache',15,9,-10,-4,0),
    ('rest',16,-1.9,0,-7.4,0),('rest',17,-2.9,-5,13.3,0),('rest',18,20.8,-10,13.8,0)
]
LADDERS=[((-20,0,1.5),(-20,-5,5)), ((16,0,-4),(16,-10,-2.6)),
         ((-13,0,7),(-13,-5,9.5))]
LADDER_PLANES=(2.98,-2.48,8.42)
# Moving decks, ordered by upper and lower stops.
SHAFTS={10:(0,16,0,-5),11:(0,-10,-10,-15)}


def _turn_toward(current, target, amount):
    return current + max(-amount, min(amount, math.remainder(target-current, math.tau)))


class _Fighter:
    """The renderer can sample either a player or an NPC on the same action clock."""
    def _body(self, hp):
        self.hp = self.max_hp = hp
        self.flash = 0.
        self._act('idle')

    def _act(self, name, seconds=0.):
        self.action, self.action_duration = name, seconds
        self.action_t = 0.

    @property
    def alive(self):
        return self.hp > 0

    @property
    def phase01(self):
        return min(1., self.action_t/self.action_duration) if self.action_duration else 0.


class _Warden(_Fighter):
    # Swing duration, recovery, half angle, fraction of the tell that tracks.
    MOVES = {'double': (.34, 1.20, .96, .54),
             'slam': ( .57, 1.68, .76, .63),
             'thrust': (.48, 1.30, .48, .47),
             'sweep': (.60, 1.55, 2.65, .30)}
    # Bounds are inset from each walkable panel. None crosses a lift or grate.
    def __init__(self, name, x, y, z, limits, reach, windup, hp, damage, pattern='double'):
        self.pattern = pattern
        self.swing, self.recovery, self.arc, self.tracking = self.MOVES[pattern]
        self.name, self.home, self.bounds = name, (x, y, z), limits
        self.reach, self.windup, self.damage = reach, windup, damage
        self._body(hp)
        self.place()

    def place(self):
        self.beat = 0
        self.x, self.y, self.z = self.home
        self.heading = math.pi if self.z < 4. or self.y == -5. else 0.
        self.travel = self.speed = self.lost = 0.
        self.direction = -1 if self.heading else 1
        self._act('patrol')

    @property
    def armored(self):
        return (self.pattern in ('slam','sweep') and
                ((self.action == 'windup' and self.phase01 >= self.tracking) or
                 (self.action == 'attack' and self.phase01 < .42)))

    def walk(self, x, z, speed, dt):
        left, right, south, north = self.bounds
        dx = min(right, max(left, x))-self.x
        dz = min(north, max(south, z))-self.z
        dist = math.hypot(dx, dz)
        if dist < .01:
            return
        step = min(dist, speed*dt)
        self.heading = _turn_toward(self.heading, math.atan2(dx, dz), 9.*dt)
        self.x += step*dx/dist
        self.z += step*dz/dist
        self.speed = step/dt
        self.travel += step


def _patrols():
    hub = (-3.34, 3.34, -3.13, 3.1)
    return [
        _Warden('巡铃', -1.95, 0., 1.6, hub, 1.9, .74, 66, 11, 'double'),
        _Warden('测压', 2.35, 0., .2, hub, 2., 1.30, 78, 25, 'slam'),
        _Warden('封流', -20., -5., 12.5, (-21.45,-18.55,7.,16.4), 2.15, .82, 96, 21, 'thrust'),
        _Warden('清淤', 18., -10., 7.5, (16.55,19.45,3.5,11.65), 2.1, .96, 88, 18, 'sweep'),
    ]


class SumpGame(_Fighter):
    MOUSE_RADIANS = .0032
    # The release campaign continues past the original traversal test's door.
    walls = WALLS
    panels = PANELS

    def __init__(self, combat=False):
        self.x,self.y,self.z=self.spawn=(0.,0.,-10.)
        self.yaw,self.pitch,self.heading=0.,.355,0.
        self.clock=self.speed=self.travel=self.vy=0.
        self.falls=self.notice=self.prompt=0
        self.toast=0.
        self.events=[]
        self.west=self.east=self.short_w=self.short_e=self.door=self.won=False
        self.broken=self.map_open=self.first=False
        self.mouse_active=False
        self.boom=4.85
        self.camera_clock=0.
        self.found=set()
        self.held=set()
        self.motion=self.focus=None
        self.lifts={10:-5.,11:-10.}
        self.anim=[0.]*20
        self.grounded=True
        self.last_floor=0.
        self.coyote=.09
        self.combat = combat
        self.foes = _patrols() if combat else []
        self.guide = None
        if combat:
            self.guide = _Warden('听水师', 1.85, 0., -7.2, None, 0., 0., 1, 0)
            self.guide._act('idle')
        self.combat_events = []
        self.deaths = self.kills = 0
        self.locked = -1
        self._recover()
        self.refresh()

    @property
    def region(self):
        x,y,z=self.x,self.y,self.z
        if y<-12.5:return 13 if z<-13 else 12
        if -14.6<x<-11.4 and 1.32<z<14.55:return 3
        if y < -7.5 and 4<z<12:return 9 if x>12 else 11
        if x<-16:
            if z>11:return 5
            if z>5.4:return 4
            return 3
        if z>11:
            if x>14:return 8
            if x>4:return 7
            return 5 if x<-4 else 6
        if z>4 and x>14:return 9
        if y < -7.5:
            return 10 if x>13 else 12 if z<-5 else 11
        if z>4:return 6
        if x<-4:return 2
        return 0 if z<-4 and x<4 else 1

    def say(self,code,sound):
        self.events.append(sound)
        self.notice=code
        self.toast=1.55

    def respawn(self,fall=False):
        if self.motion and self.motion[0] in ('lift','call'):
            self.lifts[self.motion[5]]=self.motion[6]
        self.x,self.y,self.z=self.spawn
        self.last_floor=self.y
        self.motion=None
        self.vy=self.speed=self.heading=self.yaw=0.
        self.pitch=.355
        self.grounded=True
        self.coyote=.09
        self.falls+=int(fall)
        if self.combat:
            self._recover()
            self._cue('respawn')
        self.say(4 if fall else 5,'miss' if fall else 'turn')
        self.refresh()

    def solids(self):
        if self.guide is not None:
            yield (1.55,2.15,-7.5,-6.9,0,1.65)
        for kind,i,x,y,z,a in FIXTURES:
            if kind=='gate' and self.anim[i]<.52:
                w,d=(.18,2.35) if a else (2.35,.18)
                yield (x-w,x+w,z-d,z+d,y,y+4)
            if kind in ('wheel','lever','rest'):
                r=.43 if kind=='wheel' else .31
                yield (x-r,x+r,z-r,z+r,y,y+1.6)
        # Do not allow the south lift to bypass the valve lock.
        if not self.west or not self.east:
            yield (-2.1,2.1,-5.6,-5.25,-10,-5.5)

    def at(self,x,y,z,r=1.92):
        return abs(y-self.y)<1.05 and math.hypot(x-self.x,z-self.z)<=r

    def refresh(self):
        choices=[]
        def offer(i,code,x,y,z,r=1.95,weight=0.):
            if self.at(x,y,z,r):
                choices.append((math.hypot(self.x-x,self.z-z)+weight,code,i))
        if self.won:
            self.prompt,self.focus=14,None
            return
        if self.grounded and not self.motion and self.alive:
            if self.guide is not None:
                offer(31,15,self.guide.x,self.guide.y,self.guide.z,2.05)
            for k,i,x,y,z,a in FIXTURES:
                if i in (1,2) and not (self.west if i==1 else self.east):
                    offer(i,4,x,y,z,2.45)
                if i in (3,4) and not (self.short_w if i==3 else self.short_e):
                    offer(i,5,x,y,z,2.07)
                if 5<=i<=8 and self.anim[i]<.5:
                    if i==5 and self.z>z or i==6 and self.x>x:continue
                    offer(i,6 if i<7 else i+3,x,y,z,2.6)
                if i==9 and not self.door:offer(i,12,x,y,z,2.3)
                if k=='rest':offer(i,1,x,y,z,1.85)
                if k=='cache' and i not in self.found:offer(i,9,x,y,z,1.75)
            for j,(top,low) in enumerate(LADDERS):
                offer(20+j,3,*top,1.85)
                offer(20+j,2,*low,1.95)
            for i,(x,z,upper,lower) in SHAFTS.items():
                for y in (upper,lower):
                    onboard=max(abs(self.x-x),abs(self.z-z))<=2.2
                    if abs(self.lifts[i]-y)<.2 and onboard:offer(i,7,x,y,z,3.15)
                    elif abs(self.lifts[i]-y)>1:offer(i,8,x,y,z,3.65,.7)
            if self.door:offer(30,13,0,-15,-19.8,2.55)
        _,self.prompt,self.focus=min(choices,default=(0,0,None))

    def move_to(self,target,kind,seconds,i=0):
        if self.combat:
            self._lock(-1)
            self._act('idle')
            self._queued = None
        self.motion=[kind,0.,seconds,(self.x,self.y,self.z),target,i,self.lifts.get(i,0.)]
        self.speed=self.vy=0.

    def use(self):
        i=self.focus
        if i is None:return
        if self.prompt==1:
            self.spawn=(self.x,self.y,self.z)
            if self.combat:
                self._recover()
                self.invulnerable = 1.3
                self._cue('rest')
            self.say(1,'win')
        elif self.prompt in (2,3):
            self.move_to(LADDERS[i-20][self.prompt==3],'climb',2.65 if i==21 else 1.65,i)
            self.events.append('turn')
        elif self.prompt==4:
            if i==1:self.west=True
            else:self.east=True
            self.say(2,'note2')
        elif self.prompt==5:
            if i==3:self.short_w=True
            else:self.short_e=True
            self.say(3,'turn')
        elif self.prompt in (7,8):
            x,z,a,b=SHAFTS[i]
            dest=b if abs(self.lifts[i]-a)<.3 else a
            self.move_to((x,dest,z),'lift' if self.prompt==7 else 'call',1.9,i)
            self.events.append('turn')
        elif self.prompt==9:
            self.found.add(i)
            self.say(6,'note1')
        elif self.prompt==12:
            self.door=True
            self.events.append('turn')
        elif self.prompt==13:
            self.won=True
            self._lock(-1)
            self.say(0,'win')
        elif self.prompt==15:
            self.talk = 0. if self.talk > 0. else 6.
            self._cue('talk', sound='note0')
        else:self.events.append('miss')

    def move_machine(self,dt):
        m=self.motion
        kind,_,duration,start,target,i,source=m
        m[1]+=dt
        u=min(1.,m[1]/duration)
        k=u*u*(3.-2.*u)
        if kind in ('lift','call'):
            self.lifts[i]=source+(target[1]-source)*k
        if kind!='call':
            a=k
            if kind=='climb':
                # Approach the ladder, traverse vertically, step off at the landing.
                x,y,z=LADDERS[i-20][0]
                dz=LADDER_PLANES[i-20]
                a=max(0.,min(1.,(u-.17)/.66))
                plane=(x,dz)
                f=min(1.,u/.17)
                g=max(0.,(u-.83)/.17)
                self.x,self.z=[p+(v-p)*f+(q-v)*g for p,q,v in zip((start[0],start[2]),(target[0],target[2]),plane)]
                self.heading=math.pi
            else:
                if kind=='fall':a=u*u
                self.x=start[0]+(target[0]-start[0])*k
                self.z=start[2]+(target[2]-start[2])*k
            self.y=start[1]+(target[1]-start[1])*a
        if u>=1:
            self.motion=None
            self.grounded=True
            self.last_floor=self.y
            self.coyote=.09
            if kind in ('lift','call'):self.say(7,'note0')
            else:self.events.append('tick')

    def floor(self,x,z,limit):
        h=-100.
        for l,r,b,t,y in self.panels:
            if l-.04<=x<=r+.04 and b-.04<=z<=t+.04 and h<y<=limit:h=y
        for i,(cx,cz,_,_) in SHAFTS.items():
            if max(abs(x-cx),abs(z-cz))<=2.25 and h<self.lifts[i]<=limit:h=self.lifts[i]
        if not self.broken and max(abs(x-18.),abs(z-16.))<1.85 and -5.<=limit:h=max(h,-5.)
        return h

    def _cue(self, name, index=-1, sound=None):
        self.combat_events.append((name, index))
        if sound:
            self.events.append(sound)

    def _recover(self):
        # Progress, including defeated patrols, survives the return to a lamp.
        self._body(100)
        self.stamina = self.max_stamina = 100.
        self.talk = self.invulnerable = self._rest_delay = 0.
        self.combo = self._chain = 0
        self._queued = None
        self._lock(-1)
        for f in self.foes:
            if f.alive:
                f.place()
                f.hp = f.max_hp
                f.flash = 0.

    def _visible(self, f):
        """Clip the sight line against solid walls, closed gates and fittings."""
        if abs(f.y-self.y) > 1.35:
            return False
        eye = min(self.y, f.y)+1.1
        dx, dz = f.x-self.x, f.z-self.z
        for l,r,b,t,y,h in self._walls:
            if not y < eye < h:
                continue
            if (self.x < l and f.x < l or self.x > r and f.x > r or
                    self.z < b and f.z < b or self.z > t and f.z > t):
                continue
            start, end = 0., 1.
            for origin, delta, lower, upper in ((self.x,dx,l,r), (self.z,dz,b,t)):
                if abs(delta) > 1.e-8:
                    a, b = (lower-origin)/delta, (upper-origin)/delta
                    start, end = max(start,min(a,b)), min(end,max(a,b))
            if start <= end:
                return False
        return True

    def _lock(self, index):
        if self.locked == index:
            return
        self.locked = index
        if index >= 0:
            self.first = False
            self._cue('lock', index, 'tick')
        else:
            self._cue('unlock')

    def _candidates(self):
        options = []
        for i,f in enumerate(self.foes):
            dx, dz = f.x-self.x, f.z-self.z
            distance = math.hypot(dx,dz)
            if f.alive and distance < 10.5 and self._visible(f):
                bearing = math.atan2(dx,dz)
                delta = abs(math.remainder(bearing-self.yaw, math.tau))
                options.append((distance+delta*2.5, i))
        return options

    def _aim(self, dt, edges):
        if 'lock' in edges and self.locked >= 0:
            self._lock(-1)
        elif 'lock' in edges or 'cycle' in edges:
            options = self._candidates()
            order = [i for _,i in options]
            if self.locked in order:
                self._lock(order[(order.index(self.locked)+1) % len(order)])
            elif options:
                self._lock(min(options)[1])
        if self.locked >= 0:
            f = self.foes[self.locked]
            dx, dz = f.x-self.x, f.z-self.z
            if not f.alive or math.hypot(dx,dz) > 13. or not self._visible(f):
                self._lock(-1)
                return
            self.first = False
            bearing = math.atan2(dx,dz)
            self.yaw = _turn_toward(self.yaw, bearing, 6.*dt)
            self.pitch += (.31-self.pitch)*(1.-math.exp(-4.*dt))
            self.heading = _turn_toward(self.heading, bearing, 20.*dt)

    def _spend(self, cost):
        if self.stamina < cost:
            self._cue('empty')
            return False
        self.stamina -= cost
        self._rest_delay = .65
        return True

    @property
    def armored(self):
        return self.action == 'heavy' and .32 <= self.phase01 < .64

    def _swing(self, heavy):
        if not self._spend(27. if heavy else 14.):
            return
        self.combo = 0 if heavy else (self.combo % 3)+1
        self._chain = 0.
        self._act('heavy' if heavy else 'light', .86 if heavy else (.55 if self.combo == 3 else .44))
        if self.locked < 0:
            self.heading = self.yaw
        self._cue(self.action, self.locked, 'turn' if heavy else 'tick')

    def _sweep(self):
        heavy = self.action == 'heavy'
        reach, angle = (2.65,.91) if heavy else (2.25,1.20)
        damage = 48 if heavy else (23,26,37)[self.combo-1]
        for i,f in enumerate(self.foes):
            dx, dz = f.x-self.x, f.z-self.z
            distance = math.hypot(dx, dz)
            if not f.alive or distance > reach:
                continue
            if dx*math.sin(self.heading)+dz*math.cos(self.heading) < distance*math.cos(angle):
                continue
            if not self._visible(f):
                continue
            f.hp = max(0, f.hp-damage)
            f.flash = 1.
            f.speed = 0.
            self._cue('hit',i,'note1')
            if f.alive:
                if f.armored and not heavy and self.combo < 3:
                    self._cue('armor',i)
                else:
                    f._act('hurt', .52 if heavy else .30)
            else:
                self.kills += 1
                f._act('dead', .85)
                self._cue('kill',i,'win')
                if i == self.locked:
                    self._lock(-1)

    def _deflect(self, i, f):
        """Called only on valid contact. The presenter can supply a guard."""
        return False

    def _struck(self, i, f):
        self._cue('strike',i)
        dx, dz = self.x-f.x, self.z-f.z
        distance = math.hypot(dx,dz)
        if (not self.alive or self.invulnerable > 0. or self.motion or
                (f.y == 0. and self.z < -4.) or
                distance > f.reach or self.y-f.y > .8 or not self._visible(f)):
            return
        if dx*math.sin(f.heading)+dz*math.cos(f.heading) < distance*math.cos(f.arc):
            return
        if self._deflect(i, f):
            return
        self.hp = max(0, self.hp-f.damage)
        self.flash = 1.
        self.invulnerable = .44
        self.combo = 0
        self._queued = None
        self._cue('hurt',i,'miss')
        if self.alive and self.armored:
            self._cue('armor',-1)
        elif self.alive:
            self._act('hurt', .32)
        else:
            self._lock(-1)
            self._act('dead', 1.8)
            self.deaths += 1
            self.speed = 0.
            self._cue('death',i)


    def _enemy_step(self, i, f, dt):
        f.speed = 0.
        f.flash = max(0., f.flash-dt*5.5)
        before = f.phase01
        f.action_t += dt
        if not f.alive:
            return
        dx, dz = self.x-f.x, self.z-f.z
        distance = math.hypot(dx,dz)
        bearing = math.atan2(dx,dz)
        if f.action == 'attack':
            if f.pattern == 'thrust' and before < .32:
                # Lunge along the telegraphed axis. Never home after release.
                distance_step = min(1.18*(min(f.phase01,.32)-before)/.32,
                                    max(0.,distance-.79))
                heading = f.heading
                f.walk(f.x+distance_step*math.sin(heading),
                       f.z+distance_step*math.cos(heading), 12., dt)
                f.heading = heading
            if before < .32 <= f.phase01:
                self._struck(i,f)
                if f.action != 'attack':
                    return
            if f.phase01 >= 1.:
                if f.pattern == 'double' and not f.beat and self.alive:
                    f.beat = 1
                    f._act('windup',.29)
                    self._cue('windup',i)
                else:
                    f._act('recover',f.recovery)
            return
        if f.action in ('hurt', 'recover'):
            if f.phase01 >= 1.:
                f._act('chase')
            return
        # No pursuing through doors, into the entrance, or onto a moving deck.
        safe = f.y == 0. and self.z < -4.
        left,right,south,north = f.bounds
        off_deck = math.hypot(max(left-self.x, self.x-right, 0.),
                              max(south-self.z, self.z-north, 0.))
        seen = (self.alive and not self.motion and not safe and distance < 8. and
                off_deck < f.reach-.32 and self._visible(f))
        f.lost = 0. if seen else f.lost+dt
        if f.action == 'windup':
            if f.lost > .32:
                f._act('return')
            elif f.phase01 >= 1.:
                f._act('attack',f.swing)
            elif f.phase01 < f.tracking:
                f.heading = _turn_toward(f.heading,bearing,6.*dt)
            return
        if f.action == 'chase':
            if f.lost > .5:
                f._act('return')
            elif not seen:
                return
        elif seen and distance < 6.6:
            front = dx*math.sin(f.heading)+dz*math.cos(f.heading)
            if distance < 3.35 or front > .22*distance:
                f._act('chase')
        if f.action == 'chase':
            f.heading = _turn_toward(f.heading,bearing,9.*dt)
            if distance <= f.reach+(.83 if f.pattern == 'thrust' else -.32):
                f.beat = 0
                f._act('windup',f.windup)
                self._cue('windup',i)
            else:
                # Keep the hub pair from collapsing into a single silhouette.
                tx, tz = self.x, self.z
                for other in self.foes:
                    if other is not f and other.alive and other.y == f.y:
                        x, z = f.x-other.x, f.z-other.z
                        gap = math.hypot(x,z)
                        if 0. < gap < 1.3:
                            tx += (1.3-gap)*3.*x/gap
                            tz += (1.3-gap)*3.*z/gap
                f.walk(tx,tz,2.15+.11*i,dt)
        elif f.action == 'return':
            x, _, z = f.home
            f.walk(x,z,1.65,dt)
            if math.hypot(f.x-x,f.z-z) < .04:
                f._act('patrol')
        else:
            target = f.bounds[3 if f.direction > 0 else 2]
            f.walk(f.home[0], target, .72, dt)
            if abs(f.z-target) < .05:
                f.direction = -f.direction

    def _combat_step(self, dt, b, edges):
        self.talk = max(0.,self.talk-dt)
        self.guide.action_t += dt
        self.guide.heading = _turn_toward(self.guide.heading,
            math.atan2(self.x-self.guide.x,self.z-self.guide.z) if self.talk else math.pi, 4.*dt)
        self.flash = max(0.,self.flash-5.5*dt)
        self.invulnerable = max(0.,self.invulnerable-dt)
        self._rest_delay = max(0.,self._rest_delay-dt)
        if not self.alive:
            self.action_t += dt
            if self.phase01 >= 1.:
                self.respawn()
                self.invulnerable = 1.6
            return
        if self.action == 'idle':
            self._chain = max(0.,self._chain-dt)
            if not self._chain:
                self.combo = 0
            if self._rest_delay <= 0.:
                self.stamina = min(self.max_stamina,self.stamina+26.*dt)
        if not self.motion:
            self._aim(dt,edges)
            attacking = self.action in ('light','heavy')
            if self.grounded and not self.talk:
                cancel = .82 if self.action == 'heavy' else .66 if self.combo == 3 else .56
                if 'dodge' in edges and (self.action == 'idle' or attacking and self.phase01 >= cancel):
                    if self._spend(20.):
                        self._queued = None
                        self.combo = 0
                        self._act('dodge',.54)
                        dx, dz = b.get('dx',0.), -b.get('dy',0.)
                        self._dodge_yaw = self.yaw + (math.atan2(dx,dz) if dx or dz else math.pi)
                        self._cue('dodge', sound='turn')
                elif 'attack' in edges or 'heavy' in edges:
                    if self.action == 'idle':
                        self._swing('heavy' in edges)
                    elif attacking and self.phase01 >= (.55 if self.action == 'heavy' else .28):
                        self._queued = 'heavy' in edges
        before = self.phase01
        self.action_t += dt
        if self.action == 'dodge' and before < .08 <= self.phase01:
            # A short startup precedes the safe roll. Feet plant unprotected.
            self.invulnerable = max(self.invulnerable, .31-self.action_t)
        if self.action in ('light','heavy'):
            if before < (.53 if self.action == 'heavy' else .40) <= self.phase01:
                self._sweep()
        if self.phase01 >= 1.:
            self._chain = .55 if self.action == 'light' else 0.
            self._act('idle')
            if self._queued is not None:
                heavy, self._queued = self._queued, None
                self._swing(heavy)
        for i, f in enumerate(self.foes):
            self._enemy_step(i,f,dt)


    def look(self,x,y):
        if self.locked >= 0:
            return
        self.yaw+=x
        self.pitch=max(-.48,min(.96,self.pitch+y))

    def step(self,dt,b,edges):
        self.clock+=dt
        self.toast=max(0.,self.toast-dt)
        for i,goal in enumerate((self.west,self.east,self.short_w,self.short_e,
               self.short_w,self.short_e,self.west,self.west and self.east,self.door),1):
            self.anim[i]=min(float(goal),self.anim[i]+dt*(1.45 if i<5 else 1.96))
        self.anim[12]=min(float(self.broken),self.anim[12]+dt*1.25)
        if self.won:return
        if self.combat:
            dead = not self.alive
            self._combat_step(dt,b,edges)
            if dead or not self.alive:
                return
        self.look(b.get('turn',0.)*2.28*dt,b.get('pitch',0.)*1.56*dt)
        if self.motion:
            self.move_machine(dt)
            return
        if 'accept' in edges and self.coyote>0. and self.action == 'idle':
            self.vy=7.33 if getattr(self,'mount',False) else 6.18
            self.coyote=0.
            self.grounded=False
            self.events.append('tick')
        right,forward=b.get('dx',0.),-b.get('dy',0.)
        run=6.65 if b.get('dash') else 4.6
        if self.combat:
            if self.action == 'dodge':
                direction = self._dodge_yaw-self.yaw
                right, forward = math.sin(direction), math.cos(direction)
                run = 9.4*max(0.,1.-self.phase01/.84)
            elif self.action == 'hurt':
                run = 0.
            elif self.action != 'idle':
                run = .9
            elif getattr(self,'mount',False):
                run=self.horse_speed
            elif b.get('dash') and (right or forward):
                if self.stamina > dt*11.:
                    self.stamina -= dt*11.
                    self._rest_delay = .45
                else:
                    run = 4.6
        c,s=math.cos(self.yaw),math.sin(self.yaw)
        amt=run*dt/max(1.,math.hypot(right,forward))
        vx=(right*c+forward*s)*amt
        vz=(forward*c-right*s)*amt
        oldx,oldz=self.x,self.z
        def blocked(x,z):
            for l,r,d,t,y,h in self._walls:
                if self.y+.14<h and self.y+1.4>y and l-.265<x<r+.265 and d-.265<z<t+.265:return True
            return False
        if not blocked(oldx+vx,oldz):self.x+=vx
        if not blocked(self.x,oldz+vz):self.z+=vz
        dist=math.hypot(self.x-oldx,self.z-oldz)
        self.speed=dist/dt
        if dist>1e-6:
            self.travel+=dist
            self.talk=0.
        if dist>1e-6 and self.locked < 0 and self.action in ('idle','dodge'):
            facing=math.atan2(self.x-oldx,self.z-oldz)
            turn=math.remainder(facing-self.heading,math.tau)
            self.heading+=max(-20.*dt,min(20.*dt,turn))
        support=self.floor(self.x,self.z,self.y+.065)
        self.vy-=18.*dt
        self.y+=self.vy*dt
        self.grounded=self.y<=support and self.vy<=0.
        self.coyote=max(0.,self.coyote-dt)
        if (self.broken and self.last_floor==-5. and self.y<-5.08 and
                max(abs(self.x-18.),abs(self.z-16.))<1.83):
            self.move_to((18.,-10.,16.),'fall',.75,12)
            self.events.append('turn')
            return
        if self.y<self.last_floor-2.45:
            self.respawn(True)
            return
        if self.grounded:
            if self.vy<-4.:self.events.append('tick')
            self.last_floor=self.y=support
            self.vy=0.
            self.coyote=.105
            if self.y==-5. and not self.broken and max(abs(self.x-18.),abs(self.z-16.))<1.65:
                self.broken=True
                self.move_to((18.,-10.,16.),'fall',.84,12)
                self.say(8,'miss')

    def advance(self,dt,buttons):
        self.events=[]
        self.combat_events=[]
        axes=('dx','dy','turn','pitch','look_x','look_y')
        down={k for k,v in buttons.items() if v and k not in axes}
        edges=down-self.held
        self.held=down
        if 'journal' in edges and self.alive:self.map_open=not self.map_open
        if 'wide' in edges and self.locked < 0:self.first=not self.first
        if 'reset' in edges and not self.won and self.alive:
            self.respawn()
            self.map_open=False
        if self.map_open:return
        if 'use' in edges and not self.motion and self.action == 'idle':self.use()
        # Mouse reports displacement per rendered frame. Only stick/key rates
        # belong in the fixed-size physics steps.
        if self.alive and not self.won and not edges.intersection(('reset','journal','restart')):
            self.look(buttons.get('look_x',0.)*self.MOUSE_RADIANS,
                      buttons.get('look_y',0.)*self.MOUSE_RADIANS)
        if dt>0.:
            self._walls=self.walls+list(self.solids())
            n=max(1,math.ceil(dt*90))
            for j in range(n):self.step(dt/n,buttons,edges if not j else frozenset())
        self.refresh()

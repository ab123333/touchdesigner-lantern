"""Bell foundry below the old valve hall. The diagram and the mesh share these metres."""
import math

# East descent, rear anvil, west return and the low copy of the threshold.
# The gap after 2 and after 8 needs a jump. Every other step can be walked off.
STEPS = (
    (-3.5,3.5,-23.,-18.,-15.),
    # Keep a landing before each steam jet. The higher slab should be
    # behind the shoulder camera's sight line when waiting for a safe gap.
    (3.5,7.4,-22.94,-20.,-16.65),
    (5.6,9.4,-28.1,-22.94,-18.35),
    (6.1,9.85,-33.15,-30.55,-19.95),
    (5.65,9.8,-37.4,-33.15,-21.6),
    (1.45,8.,-40.45,-37.4,-23.25),
    (-3.,1.45,-38.18,-37.4,-24.9),   # narrow stone lip beside the rotten plank
    (-8.,-3.,-40.45,-37.4,-26.45),
    (-9.7,-6.2,-37.4,-32.8,-28.),
    (-9.7,-5.6,-30.45,-26.3,-29.55),
    (-9.7,-4.,-26.3,-21.8,-31.2),
    (-4.,3.5,-25.,-19.8,-32.75),
    (-5.65,5.65,-37.2,-25.,-32.75),
)
CRACKS = ((-1.21,1.21,-27.36,-23.,-15.),(-3.,1.45,-40.45,-38.18,-24.9))
JET_SITES = ((7.5,-18.35,-26.44),(-7.91,-28.,-34.64))
ANVIL = (3.56,-23.25,-39.98)
WINCH = (2.55,-32.75,-22.)
ROPE = ((-2.32,-15.,-22.06),(-2.32,-32.75,-23.82))
BELL = (0.,-32.75,-36.45)
LURE = (0.,-15.,-26.54)
WHEEL_CENTRES = ((-20.,-2.18,19.43),(21.42,-7.14,.04))
CHAMBER = (
    (-22.58,-17.42,18.97,20.,-5.,.4),(20.96,22.,-2.52,2.6,-10.,-4.51),
    (-10.95,-10.35,-41.7,-19.5,-38.,-6.),(10.35,10.95,-41.7,-19.5,-38.,-6.),
    (-10.35,10.35,-41.7,-41.05,-38.,-6.),
    (-10.35,-3.45,-19.8,-19.28,-38.,-6.),(3.45,10.35,-19.8,-19.28,-38.,-6.),
    (-3.45,3.45,-19.8,-19.28,-38.,-15.65),
    (-5.94,-5.65,-37.2,-25.,-35.,-30.52),(5.65,5.94,-37.2,-25.,-35.,-29.55),
    (-5.94,5.94,-37.64,-37.2,-35.,-29.),
    (-5.65,-2.28,-25.18,-24.84,-33.,-29.15),(2.28,5.65,-25.18,-24.84,-33.,-29.15),
)
# This is the old traversal test's blind end. Retain it for SumpGame only.
FOUNDRY_WALLS = [w for w in WALLS if w[:4] != (-3.5,3.5,-23.5,-23)]+list(CHAMBER)
# Keep static, crumbling and moving surfaces separate for collision and drawing.
FOUNDRY_PANELS = PANELS+list(STEPS[1:])


def jet_state(index, clock):
    """Return projected pressure and time to burst. West has a delayed second shot."""
    period = 4.9 if index else 4.1
    phase = (clock+1.2*index)%period
    intervals = ((.0,.69),(1.27,1.86)) if index else ((.0,1.02),)
    for start,end in intervals:
        if start <= phase < end:
            return 1.,0.
        if phase < start:
            return 0.,start-phase
    return 0.,period-phase


FOUNDRY_RESTS=((0.,-15.,-20.57),(4.75,-23.25,-38.84),(1.27,-32.75,-22.22))

class BellFoundry(NightSump):
    """Extend the valve route without changing the standalone traversal test."""
    walls = FOUNDRY_WALLS
    panels = FOUNDRY_PANELS

    def __init__(self):
        self.relics = self.camp = 0
        self.fracture = [-1., -1.]
        self.spins = [0.,0.]
        self.treasure = self.link = self.countering = False
        self.reinforced = False
        self.counter = self.seal_age = self.stagger = self.jet_wait = 0.
        self.ringing = self.wave = -1.
        self.impact = (0.,0.)
        self.pulse_hit = False
        self.boss_beat = 0
        self.last_vent = -1
        super().__init__()
        self.foes.append(_Warden('铸钟人',0.,-32.75,-32.8,(-4.76,4.76,-35.6,-26.),
                                 2.84,1.48,228,27,'slam'))
        self.boss.heading = 0.
        self.boss.direction = 1

    @property
    def boss(self):
        return self.foes[4]

    @property
    def in_foundry(self):
        return self.z < -18. and self.y < -13.

    @property
    def region(self):
        if self.in_foundry:
            return 14 if self.y > -22.6 else 15 if self.y > -26.7 else 16 if self.y > -31.9 else 17
        return super().region

    def _recover(self):
        super()._recover()
        self.charges += int(self.treasure)
        self.wave = -1.
        self.counter = self.stagger = 0.
        self.countering = False
        self.boss_beat = 0
        if len(self.foes)>4:
            self.boss.heading = 0.
            self.boss.direction = 1
            self._pattern(self.boss)

    def _pattern(self,f):
        # The smith forgives a greedy follow-up once. Under half health the
        # long raised hammer is followed by a much quicker pair of reversals.
        enraged=f.hp*2 <= f.max_hp
        order=('slam','double','sweep','double') if enraged else ('slam','sweep','double')
        f.pattern=order[self.boss_beat%len(order)]
        f.swing,f.recovery,f.arc,f.tracking=f.MOVES[f.pattern]
        f.windup,f.damage,f.reach={'slam':(1.46,30,2.84),'sweep':(1.05,24,2.62),
                                   'double':(.77,15,2.47)}[f.pattern]
        if enraged:
            f.windup*=.89
            f.recovery*=.84

    def _enemy_step(self,i,f,dt):
        if i!=4:return super()._enemy_step(i,f,dt)
        if not self.link or self.y > -31.38:
            f.speed=0.
            return
        act=f.action
        super()._enemy_step(i,f,dt)
        if f.action=='chase' and act in ('recover','hurt'):
            self.boss_beat+=1
            self._pattern(f)

    def _struck(self,i,f):
        super()._struck(i,f)
        if i==4 and f.pattern=='slam' and f.action=='attack' and f.alive:
            self.impact=(f.x+1.14*math.sin(f.heading),f.z+1.14*math.cos(f.heading))
            self.wave=0.
            self.pulse_hit=False
            self._cue('hammer',4,'note0')

    def _deflect(self,i,f):
        if not super()._deflect(i,f):return False
        self.counter=.94 if self.parry>.5 else .72
        return True

    def _swing(self,heavy):
        super()._swing(heavy)
        self.countering=heavy and self.action=='heavy' and self.counter>0.
        if self.countering:
            self.counter=0.
            self.action_duration=.61
            self._cue('counter',self.locked,'note2')

    def _sweep(self):
        alive=[f.hp for f in self.foes]
        # A light cut flashes on the armour but cannot cancel a committed
        # downswing. Only a true stagger or timed parry breaks the smith's rhythm.
        motion=(self.boss.action,self.boss.action_t,self.boss.action_duration)
        committed={i:(f.action,f.action_t,f.action_duration)
                   for i,f in enumerate(self.foes) if hasattr(f,'duel')}
        super()._sweep()
        for i,f in enumerate(self.foes):
            if f.hp>=alive[i] or not f.alive:continue
            if i in committed:
                f.duel.wounded(self,f,i,committed[i])
            elif i==4:
                # Repeated light slashes cannot keep the heavy smith stun-locked.
                self.stagger+= (3.2 if self.countering else 1.65 if self.action=='heavy' else .72)
                if self.stagger>=3.2:
                    self.stagger=0.
                    f._act('hurt',1.32)
                    self._cue('stagger',i,'note1')
                elif f.action=='hurt' and motion[0] in ('attack','windup','recover'):
                    f.action,f.action_t,f.action_duration=motion
                    self._cue('armor',i)
            if self.countering:
                f.hp=max(0,f.hp-28)
                if not f.alive:
                    self.kills+=1
                    f._act('dead',.85)
                    if self.locked==i:self._lock(-1)
                    self._cue('kill',i,'win')
                elif i!=4 and i not in committed:f._act('hurt',1.06)
        if not self.boss.alive:self.wave=-1.

    def solids(self):
        yield from super().solids()
        if self.seal_age<.52:
            yield (-2.29,2.29,-25.18,-24.84,-33.,-29.15)
        for x,y,z in (ANVIL,WINCH):
            yield (x-.27,x+.27,z-.28,z+.28,y,y+1.5)
        # The suspended bell above the pit and the casting mould at the very bottom.
        yield (-1.95,1.95,-33.16,-29.26,-23.,-17.2)
        yield (-.91,.91,-37.23,-36.18,-32.8,-29.1)

    def floor(self,x,z,limit):
        height=super().floor(x,z,limit)
        for i,(l,r,b,t,y) in enumerate(CRACKS):
            if (self.fracture[i]<1. and l-.04<=x<=r+.04 and b-.04<=z<=t+.04
                    and height<y<=limit):
                height=y
        return height

    def refresh(self):
        super().refresh()
        # The old "walk out" trigger is now the threshold to the deeper foundry.
        if self.focus==30:self.prompt,self.focus=0,None
        if self.won or not self.in_foundry:return
        if not self.alive or self.motion or not self.grounded:return
        if not self.treasure and self.at(*LURE,1.37):
            self.prompt,self.focus=17,120
        elif self.at(*ANVIL,1.89):
            self.prompt,self.focus=(24 if len(self.found)==3 and not self.reinforced else 18),121
        elif self.at(*WINCH,1.98):
            self.prompt,self.focus=(1 if self.link else 19),122
        elif self.seal_age>=1. and self.at(*ROPE[0],1.49):
            self.prompt,self.focus=20,123
        elif self.seal_age>=1. and self.at(*ROPE[1],1.48):
            self.prompt,self.focus=21,124
        elif self.at(*BELL,2.24):
            self.prompt,self.focus=(22 if self.boss.alive else 23),125
        if self.ringing>=0.:self.prompt,self.focus=0,None

    def _light(self,index,automatic=False):
        self.camp=index
        self.spawn=FOUNDRY_RESTS[index-1]
        if not automatic:
            self._recover()
            self.invulnerable=1.28
            self._cue('rest')
        self.say(9+index,'turn')

    def use(self):
        if self.focus==120:
            self.charges+=1
            self.treasure=True
            self.heal_flash=1.
            self.say(13,'note2')
        elif self.focus==121:
            self._light(2)
            if not self.reinforced and len(self.found)==3:
                self.reinforced=True
                self.fracture[1]=-1.
                self.say(16,'note2')
        elif self.focus==122:
            self.link=True
            self._light(3)
        elif self.focus in (123,124):
            # A chain stage latches to both landings. The return is voluntary.
            self.move_to(ROPE[0 if self.focus==124 else 1],'chain',3.45,123)
            self.events.append('turn')
        elif self.focus==125:
            if self.boss.alive:self.say(14,'miss')
            else:
                self.ringing=0.
                self._lock(-1)
                self.speed=0.
                self.heading=math.atan2(BELL[0]-self.x,BELL[2]-self.z)
                self._act('heavy',.81)
                self._cue('heavy',4,'turn')
        elif self.focus!=30:super().use()

    def respawn(self,fall=False):
        self.fracture=[-1.,-1.]
        self.jet_wait=0.
        self.ringing=-1.
        super().respawn(fall)
        if self.spawn[1]>=-10.:
            self.camp=0
        if self.camp:
            self.yaw=self.heading=(math.pi if self.camp!=2 else -math.pi/2)
            self.pitch=.49
            self.invulnerable=1.55
            self.boom=2.8
            if fall:self.say(9,'miss')

    def _burn(self,amount,kind):
        if self.invulnerable or not self.alive:return
        self.hp=max(0,self.hp-amount)
        self.invulnerable=.72
        self.flash=1.
        self.combo,self._queued=0,None
        self._cue(kind,-1,'miss')
        if self.alive:self._act('hurt',.36)
        else:
            self._lock(-1)
            self._act('dead',1.8)
            self.deaths+=1
            self.speed=0.
            self._cue('death')

    def _hazards(self,dt):
        if not self.camp and self.door and self.y==-15. and self.z<=-19.34:
            self._light(1,True)
        for i,(l,r,b,t,y) in enumerate(CRACKS):
            if i==1 and self.reinforced:continue
            if self.fracture[i]<0. and self.grounded and self.y==y and l<self.x<r and b<self.z<t:
                self.fracture[i]=0.
                self._cue('crack',i,'note0' if self.relics&1 else 'tick')
            if self.fracture[i]>=0.:
                self.fracture[i]=min(2.,self.fracture[i]+dt/(1.24 if i==0 else 1.48))
        self.jet_wait=max(0.,self.jet_wait-dt)
        self.last_vent=-1
        for i,(x,y,z) in enumerate(JET_SITES):
            if abs(self.x-x)>3.15 or abs(self.y-y)>2.05 or abs(self.z-z)>4.05:continue
            self.last_vent=i
            active,wait=jet_state(i,self.clock)
            if (active and self.jet_wait<=0. and abs(self.z-z)<.49 and
                abs(self.x-x)<2.32 and -.21<self.y-y<1.42 and not self.invulnerable):
                self._burn(28,'steam')
                self.jet_wait=1.15
                self.say(15,'tick')
        if self.wave>=0.:
            self.wave+=dt
            r=(self.wave-.32)*5.5
            if r>6.5:self.wave=-1.
            elif (not self.pulse_hit and r>=0. and abs(self.y+32.75)<.32 and
                  self.z< -25.12 and abs(math.hypot(self.x-self.impact[0],self.z-self.impact[1])-r)<.30):
                self.pulse_hit=True
                self._burn(18,'shock')

    def advance(self,dt,buttons):
        if (self.prompt==23 and self.lit and buttons.get('snap') and
                not self.map_open and not self.motion and self.ringing<0.):
            buttons=dict(buttons,use=True)
        super().advance(dt,buttons)

    def step(self,dt,b,edges):
        if self.won:return
        if self.ringing>=0.:
            self.clock+=dt
            if self.ringing<.43<=self.ringing+dt:self._cue('ring',4,'note2')
            self.ringing+=dt
            self.action_t+=dt
            if self.action=='heavy' and self.phase01>=1.:self._act('idle')
            if self.ringing>=1.38:
                self.won=True
                self.say(0,'win')
                self.refresh()
            return
        self.seal_age=min(1.,self.seal_age+dt*1.4) if self.link else 0.
        self.counter=max(0.,self.counter-dt)
        if self.action!='heavy':self.countering=False
        if self.action=='dodge':self.counter=0.
        super().step(dt,b,edges)
        for i in range(2):
            self.spins[i]=(self.spins[i]+(.72+.16*i)*self.anim[i+1]*dt)%math.tau
        if self.alive and not self.motion and self.in_foundry:self._hazards(dt)
        else:self.last_vent=-1

    def move_machine(self,dt):
        m=self.motion
        super().move_machine(dt)
        if m[0]=='chain':
            # Approach the chain before travelling vertically, step off at the top.
            u=min(1.,m[1]/m[2])
            v=min(1.,max(0.,(u-.1)/.8))
            for attr,p,q,r in zip(('x','z'),(m[3][0],m[3][2]),(m[4][0],m[4][2]),(-2.32,-23.51)):
                setattr(self,attr,p+(r-p)*min(1.,u/.1)+(q-r)*max(0.,(u-.9)/.1))
            self.y=m[3][1]+(m[4][1]-m[3][1])*v*v*(3.-2.*v)
            if u>=1:self.last_floor=self.y=m[4][1]

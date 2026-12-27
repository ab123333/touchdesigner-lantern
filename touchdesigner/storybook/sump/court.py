"""The open approach to the bell. Uses the existing combat, interaction and input clocks."""
import math


class AshenCourt(BellFoundry):
    def __init__(self):
        self.outside=False
        self.brand=0
        self.winch=False
        self.pilgrim=False
        self.draw_age=self.grille=0.
        self.gale=self.hush=self.spark_wait=0.
        self.collapse=-1.
        self.ashes=self.bond=0
        self.lost_ash=None
        self.scars=set()
        self.chimes=0
        self.rested=-1
        self.wake=0.
        self.sign_time=0.
        self.last_region=-1
        self.bell_hits=0
        self.hazard_delay=0.
        self.passage=0.
        self.rise=0.
        self.first_lock=-1.
        self.last_fall=False
        self.endless=0.
        self.lunge=0
        self.pilgrim_steps=0.
        self.reached=set()
        self._safe_foot=None
        self.anchor=None
        self.road_visit=0
        self.exit_open=False
        self.bell_time=0.
        self.hush_index=-1
        self.flash_tip=0.
        super().__init__()
        self.cellar=(self.foes,self.guide)
        def warden(title,x,z,box,reach,pause,hp,force,pattern):
            return _Warden(title,x,court_floor(x,z),z,box,reach,pause,hp,force,pattern)
        self.foes=[
          warden('巡道者',5.81,35.4,(1.2,10.4,29.5,41.2),2.23,.849,73,14,'double'),
          warden('葬礼执旗者',41.,71.,(36.,46.,67.,76.),2.32,.851,92,21,'thrust'),
          warden('东庭持誓者',46.,103.,(43.6,50.4,99.1,109.21),2.67,.846,146,19,'sweep'),
          warden('守灯者',-48.,94.4,(-52.,-42.,92.4,98.15),2.26,.83,84,18,'double'),
          warden('失冠的摄政王',.0,184.+2.6,(-5.9,5.64,183.9,193.81),3.16,1.58,264,31,'slam'),
          warden('长槊侍从',-24.,56.,(-28.,-19.,52.,59.4),2.12,.98,78,17,'thrust'),
          warden('王路守卫',-2.,117.,(-6.05,1.6,112.5,121.),2.43,1.19,118,28,'slam')]
        self.guide=warden('留灯的行脚僧',HIGHLAND_MENDICANT[0],HIGHLAND_MENDICANT[2],None,0.,0.,1,0,'double')
        self.guide._act('idle')
        self.outside=True
        self.walls=list(highland_barriers())
        self.panels=[]
        self.spawn=(0.,court_floor(0.,.0),.0)
        self._safe_foot=self.spawn
        self._walls=self.walls+list(self.solids())
        self.x,self.y,self.z=self.spawn
        self.last_floor=self.y
        self.pitch=.079
        self.boom=4.93
        self._recover()
        self.refresh()
        self.last_region=self.region

    @property
    def region(self):
        if not self.outside:return super().region
        if self.z>177.:return 25
        if self.z>151.:return 24
        if self.z>125.:return 23
        if self.x< -31. and self.z>81.:return 20
        if self.x>31. and self.z>90.:return 21
        if self.z>101.:return 22
        if self.z>46.:return 19
        return 18

    def tip(self,code,sound='turn',seconds=2.27):
        self.say(code,sound)
        self.toast=seconds

    @property
    def hand_bell(self):
        if not self.outside:return -1
        best,which=8.4,-1
        for j,(i,t,_,_) in enumerate(BELL_SWINGS):
            x,y,z=across_span(i,t)
            gap=math.hypot(self.x-x,self.z-z)
            if gap<best and abs(self.y-y)<3.2:best,which=gap,j
        return which

    def _recover(self):
        super()._recover()
        # Permanent tempering survives both floors of the court.
        self.hp=self.max_hp=100+15*self.bond
        self.stamina=self.max_stamina=100.+8.*self.bond
        self.charges+=1+int(self.pilgrim)+self.bond//2
        if self.outside:
            self.collapse=-1.
            self.hazard_delay=0.
            self.hush=0.
            self.hush_index=-1
            self.boss_beat=0
            for i,f in enumerate(self.foes):
                if i in self.scars:continue
                f.place()
                f.hp=f.max_hp
                f.heading=math.pi
                f.direction=-1
                f.flash=.0
            self._pattern(self.boss)

    def _pattern(self,f):
        super()._pattern(f)
        if not self.outside:return
        enraged=f.hp<=f.max_hp*.54
        cycle=('slam','thrust','double','sweep','slam','double') if enraged else ('slam','sweep','double','thrust')
        f.pattern=cycle[self.boss_beat%len(cycle)]
        f.swing,f.recovery,f.arc,f.tracking=f.MOVES[f.pattern]
        f.windup,f.damage,f.reach={'slam':(1.51,33,3.08),'thrust':(.91,21,2.65),
                                  'double':(.78,16,2.57),'sweep':(1.23,24,2.93)}[f.pattern]
        if enraged:
            f.windup*=.9
            f.recovery*=.85

    def _enemy_step(self,i,f,dt):
        if not self.outside:return super()._enemy_step(i,f,dt)
        a=f.action
        ox,oz=f.x,f.z
        # Far silhouettes hold their posts. Keep a retreat and a death ticking.
        if f.alive and a=='patrol' and math.hypot(f.x-self.x,f.z-self.z)>26.:
            f.speed=0.
            return
        SumpGame._enemy_step(self,i,f,dt)
        if f.alive:
            if i==4 and a in ('recover','hurt') and f.action=='chase':
                self.boss_beat+=1
                self._pattern(f)
            if i==2 and a=='recover' and f.action=='chase':
                self.lunge+=1
                f.pattern=('sweep','thrust','double')[self.lunge%3]
                f.swing,f.recovery,f.arc,f.tracking=f.MOVES[f.pattern]
                f.windup=.84 if f.pattern!='sweep' else 1.21
            height=court_floor(f.x,f.z,self.draw_age>=1.)
            if abs(height-f.y)>.33 or any(l-.17<f.x<r+.17 and b-.17<f.z<t+.17 and y-1.<height<h
                     for l,r,b,t,y,h in self._walls if l-1.<f.x<r+1.):
                f.x,f.z=ox,oz
                f.direction=-f.direction
            else:f.y=height

    def _aim(self,dt,edges):
        if not self.outside:return super()._aim(dt,edges)
        SumpGame._aim(self,dt,edges)
        if self.locked>=0:
            f=self.foes[self.locked]
            slope=math.atan2(self.y-f.y,4.6+math.hypot(f.x-self.x,f.z-self.z))
            self.pitch+=(slope-.086-(.12 if self.locked==4 else 0.))*(1.-math.exp(-3.6*dt))

    def _candidates(self):
        return SumpGame._candidates(self) if self.outside else super()._candidates()

    def _sweep(self):
        old=[f.hp for f in self.foes]
        super()._sweep()
        for i,(hp,f) in enumerate(zip(old,self.foes)):
            if f.hp>=hp:continue
            if f.alive and self.bond:
                f.hp=max(0,f.hp-self.bond*(6 if self.action=='heavy' else 3))
                if not f.alive:
                    f._act('dead',.85)
                    if self.locked==i:self._lock(-1)
                    self.kills+=1
                    self._cue('kill',i,'win')
            if not f.alive:
                self.ashes+=4 if i==4 else 2 if i==2 else 1
                if self.outside and i in (2,4):self.scars.add(i)
                if self.outside and i==2:self.tip(34,'win')
                if self.outside and i==4:
                    self.wave=-1.
                    self.tip(32,'win',3.4)

    def floor(self,x,z,limit):
        if not self.outside:return super().floor(x,z,limit)
        y=court_floor(x,z,self.draw_age>=1.,self.collapse)
        return y if y<=limit+.017 else -99.

    def solids(self):
        if not self.outside:
            yield from super().solids()
            return
        if self.grille<.62:yield (-2.43,2.43,125.71,126.33,55.,69.)
        if self.boss.alive:yield (-4.06,4.06,197.72,198.28,75.,89.)
        for i,t,_,_ in BELL_SWINGS:
            a,b,w=SPANS[i]
            offset=1.094/math.hypot(b[0]-a[0],b[2]-a[2])
            for s in (-1.,1.):
                for station in (t-offset,t+offset):
                    x,y,z=across_span(i,station,s*(w+.233))
                    yield x-.233,x+.233,z-.233,z+.233,y-.4,y+5.17
        if self.draw_age<1.:
            for f in (.311,.689):
                x,y,z=across_span(5,f)
                yield x-1.82,x+1.82,z-.26,z+.26,y-.4,y+12.2

    def _lost(self):
        if self.ashes and self._safe_foot:
            self.lost_ash=(*self._safe_foot,self.ashes)
            self.ashes=0

    def respawn(self,fall=False):
        died=not self.alive
        if fall or died:self._lost()
        super().respawn(fall)
        self._safe_foot=self.spawn
        self.wake=.8
        if self.outside:
            self.pitch=.126
            self.boom=4.87
            self.invulnerable=1.39
            self._cue('return')
            if fall or died:
                self.tip(26 if self.lost_ash else 27,'miss')
                self.last_fall=fall

    def refresh(self):
        if not self.outside:super().refresh()
        else:self.prompt,self.focus=0,None
        if self.won or not self.alive or self.motion or not self.grounded:return
        if self.lost_ash and self.at(*self.lost_ash[:3],1.58):
            self.prompt,self.focus=33,240
            return
        if not self.outside:return
        if self.at(*HIGHLAND_MENDICANT,2.28):
            self.prompt,self.focus=25,211
            return
        for i,p in enumerate(HIGHLAND_CAMPS):
            if self.at(*p,2.28):
                self.prompt,self.focus=(26 if self.ashes>=3 and self.bond<3 else 24),200+i
                return
        if not (self.brand&1) and self.at(*HIGHLAND_SEALS[0],2.64):
            self.prompt,self.focus=27 if self.lit else 28,212
        elif not (self.brand&2) and self.at(*HIGHLAND_SEALS[1],2.56):
            self.prompt,self.focus=29 if not self.foes[2].alive else 30,213
        elif not self.winch and self.at(*HIGHLAND_WINCH,2.21):
            self.prompt,self.focus=31,214
        elif self.at(*HIGHLAND_GATE,3.29) and self.brand!=3:
            self.prompt,self.focus=32,215
        elif not self.pilgrim and self.at(*PILGRIM_CHARM,2.38):
            self.prompt,self.focus=34,216
        elif self.at(*HIGHLAND_CRYPT,3.27):
            self.prompt,self.focus=(35 if self.boss.alive else 36),217
        elif self.pilgrim and self.at(4.72,80.,193.63,2.36) and not self.boss.alive:
            self.prompt,self.focus=37,218

    def use(self):
        i=self.focus
        if i==240 and self.lost_ash:
            self.ashes+=self.lost_ash[3]
            self.lost_ash=None
            self.tip(28,'note2')
            return
        if not self.outside:return super().use()
        if i is None:return
        if 200<=i<=203:
            self.rested=i-200
            if self.ashes>=3 and self.bond<3:
                self.bond+=1
                self.ashes-=3
                self.tip(19,'note2')
            else:self.tip(18,'turn')
            self.spawn=(self.x,self.y,self.z)
            self._recover()
            self.invulnerable=1.67
            self._cue('rest')
        elif i==211:
            self.talk=0. if self.talk>0. else 7.
            self._cue('talk',sound='note0')
        elif i==212:
            if self.lit:
                self.brand|=1
                self.ashes+=1
                self.tip(20,'note2')
                self._cue('ignite')
            else:self.tip(22,'tick')
        elif i==213:
            if self.foes[2].alive:self.tip(23,'miss')
            else:
                self.brand|=2
                self.tip(21,'note2')
                self._cue('ignite')
        elif i==214:
            self.winch=True
            self.tip(24,'note1')
            self._cue('hammer')
        elif i==215:self.tip(25,'miss')
        elif i==216:
            self.charges+=1
            self.pilgrim=True
            self.tip(31,'note2',3.7)
            self._cue('bottle')
        elif i in (217,218):
            if self.boss.alive:self.tip(29,'miss')
            elif self.brand==3:self._descend(i==218)
        if i in (212,213) and self.brand==3:
            self.tip(30,'win',3.)
        self.refresh()

    def _descend(self,shortcut):
        """The last marker unlocks an alternate entrance halfway down the cathedral."""
        self._lock(-1)
        self.outside=False
        self.foes,self.guide=self.cellar
        self.walls=FOUNDRY_WALLS
        self.panels=FOUNDRY_PANELS
        self.wake=1.
        self.lost_ash=None
        self.lit=False
        self.flame=0.
        self.map_open=self.first=False
        self.spawn=(0.,0.,-10.)
        self._safe_foot=self.spawn
        if shortcut:
            self.east=self.west=self.door=self.broken=True
            self.short_e=self.short_w=True
            self.anim[1:10]=[1.]*9
            self.anim[12]=1.
            self.spawn=(-.04,-15.,-20.78)
            self.camp=1
        self._walls=self.walls+list(self.solids())
        self.respawn()
        self.last_region=self.region
        self.sign_time=.0
        self.tip(35 if shortcut else 36,'turn',3.5)

    def _perils(self,dt):
        self.hazard_delay=max(0.,self.hazard_delay-dt)
        self.hush=max(0.,self.hush-dt)
        if self.hush<=0.:
            self.hush_index=-1
            self.bell_time+=dt
        for j,(i,t,tempo,phase) in enumerate(BELL_SWINGS):
            x,y,z=bell_position(j,self.bell_time)
            if abs(self.x-x)<.91 and abs(self.z-z)<.91 and self.y-.26<y<self.y+2.04:
                if self.hazard_delay<=0. and self.invulnerable<=0.:
                    self.bell_hits+=1
                    self._burn(32,'hammer')
                    self.hazard_delay=1.14
                    self.tip(37,'miss',1.64)
        if self.collapse<0.:
            t,lateral=on_span(4,self.x,self.z)
            if self.grounded and NORTH_CHASM[0]<t<NORTH_CHASM[1] and abs(lateral)<2.48:
                self.collapse=0.
                self._cue('crack',-1,'tick')
        else:self.collapse=min(2.,self.collapse+dt)
        if self.wave>=0.:
            self.wave+=dt
            r=(self.wave-.29)*6.2
            if r>7.2:self.wave=-1.
            elif (not self.pulse_hit and r>=0. and self.grounded and
                  abs(math.hypot(self.x-self.impact[0],self.z-self.impact[1])-r)<.334):
                self.pulse_hit=True
                self._burn(21,'shock')

    def step(self,dt,b,edges):
        ox,oy,oz=self.x,self.y,self.z
        last_ground=self.grounded
        before=self.falls
        self.wake=max(0.,self.wake-dt)
        self.sign_time+=dt
        self.spark_wait=max(.0,self.spark_wait-dt)
        if self.outside:
            if self.winch:self.draw_age=min(1.,self.draw_age+dt*.473)
            if self.brand==3:self.grille=min(1.,self.grille+dt*.58)
            if not self.boss.alive:self.rise=min(1.,self.rise+dt*.78)
        super().step(dt,b,edges)
        if self.region!=self.last_region and self.alive:
            self.sign_time=0.
            self.last_region=self.region
        if self.won or not self.alive or self.motion:return
        if self.outside:
            if last_ground and not self.grounded and self.vy<=0. and self.falls==before:
                # Keep the boot on a downward slope. Never magnetise it over a chasm.
                height=court_floor(self.x,self.z,self.draw_age>=1.,self.collapse)
                if (-.194 if getattr(self,'mount',False) else -.088)<=height-oy<=.093:
                    self.y=self.last_floor=height
                    self.grounded=True
                    self.vy=.0
                    self.coyote=.105
                elif height>oy+.093:
                    self.x,self.y,self.z=ox,oy,oz
                    self.grounded=True
                    self.vy=.0
            self._perils(dt)
        if self.grounded:
            if self.outside:
                if heath_height(self.x,self.z)>=self.y-.24 and self.y>15.48:
                    # Pick a stable dry patch, clear of the broken edge.
                    if min(heath_height(self.x+q,self.z+r) for q,r in
                           ((.53,.0),(-.53,.0),(.0,.53),(.0,-.53)))>=self.y-.67:
                        self._safe_foot=(self.x,self.y,self.z)
            elif all(not (l<=self.x<=r and lo<=self.z<=hi and abs(self.y-h)<.2)
                     for l,r,lo,hi,h in CRACKS):
                self._safe_foot=(self.x,self.y,self.z)

    def advance(self,dt,buttons):
        was_active=self.alive and not (self.map_open or self.won or buttons.get('journal') or self.motion)
        near=self.hand_bell if self.outside and was_active else -1
        spark=buttons.get('snap') or (buttons.get('torch') and 'torch' not in self.held)
        if self.outside and was_active and buttons.get('snap') and self.focus==212:
            self.lit=True
            buttons=dict(buttons,use=True)
        if near>=0 and spark and self.spark_wait>0.:
            # Still honour the button edge on cooldown without dousing the torch.
            self.lit=True
            buttons=dict(buttons,snap=True)
        before=self.travel
        super().advance(dt,buttons)
        if self.outside:
            self.pilgrim_steps+=max(0.,self.travel-before)
            if near>=0 and spark and self.spark_wait<=0. and self.alive:
                _,_,tempo,phase=BELL_SWINGS[near]
                phi=(self.bell_time*tempo+phase)%math.pi
                self.bell_time+=(math.pi*.5-phi)/tempo
                self.hush_index=near
                self.hush=2.11
                self.spark_wait=3.1
                self.lit=True
                self._cue('parry',-1,'note2')
                self.tip(38,'note1',1.54)

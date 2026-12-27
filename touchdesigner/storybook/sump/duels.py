"""Three vows broken at the coast. No clocks or collision live in the renderer.

A windup turns only until its lock fraction. A close hit lands at .32 of
the release. An edict leaves independent world-space traces. Its cast can be
answered by one chime per attempt. A player may always evade it on foot.
"""
import math
from collections import namedtuple

REGENT,EATER,SMITH=1,2,3
# Melee pose, anticipation, release, recovery, range, half angle, turn through,
# contact damage, advance along committed axis, second beat.
_Stroke=namedtuple('_Stroke','form wind swing rest reach arc track damage drive next')
VOW_MOVES={
    # The crozier sets a line, then swings back across it from the other hand.
    'salute': _Stroke('thrust',1.03,.59,1.23,3.61,.374,.492,24,2.78,''),
    'reap':   _Stroke('double',.883,.51,.0,3.34,1.597,.546,18,.424,'crook'),
    'crook':  _Stroke('double',.43,.597,1.35,3.5,1.804,.237,21,.217,''),
    'edict':  _Stroke('sweep',1.281,.75,1.58,3.762,2.534,.334,29,.336,''),
    'skewer': _Stroke('thrust',.926,.569,.0,3.582,.35,.426,22,2.91,'back'),
    'back':   _Stroke('double',.636,.53,1.327,3.51,2.063,.407,20,.35,''),
    'lance':  _Stroke('thrust',1.342,.663,1.36,8.47,.0,.45,0,.0,''),
    'crown':  _Stroke('thrust',1.934,.751,1.57,8.47,.0,.344,0,.0,''),
    # Rock the sickle across a wide stance. Slip sideways before the return.
    'bite':   _Stroke('sweep',1.168,.656,1.22,3.291,2.352,.486,24,.417,''),
    'hook':   _Stroke('double',.756,.493,.0,3.069,1.84,.519,16,.493,'rake'),
    'rake':   _Stroke('double',.631,.651,1.38,3.307,2.272,.526,21,.457,''),
    'eclipse':_Stroke('thrust',.95,.616,1.034,2.894,.574,.517,26,3.239,''),
    'sickle': _Stroke('sweep',1.098,.618,.0,3.52,2.741,.373,21,.363,'fang'),
    'fang':   _Stroke('thrust',.623,.581,1.39,2.927,.46,.218,20,1.326,''),
    'comet':  _Stroke('sweep',1.449,.644,1.27,10.41,.0,.461,0,.0,''),
    'riven':  _Stroke('sweep',1.976,.807,1.374,11.91,.0,.394,0,.0,''),
    # The smith pivots around the head of the hammer. Forging a second temper
    # opens three flues and puts a delayed second front behind the first.
    'forge':  _Stroke('slam',1.487,.74,1.488,3.227,.81,.592,30,.417,''),
    'shove':  _Stroke('double',.838,.554,.0,2.553,1.633,.529,15,.589,'hew'),
    'hew':    _Stroke('slam',.802,.651,1.651,3.04,.974,.43,24,.61,''),
    'anvil':  _Stroke('sweep',1.169,.703,1.489,2.784,2.29,.408,24,.324,''),
    'resound':_Stroke('slam',1.512,.78,1.867,3.312,.892,.536,32,.537,''),
    'flue':   _Stroke('slam',1.463,.693,1.421,7.96,.0,.368,0,.0,''),
    'kiln':   _Stroke('slam',2.123,.776,1.669,9.816,.0,.324,0,.0,'')
}
VOW_EDICT=('','crown','riven','kiln')
VOW_SPELLS=('lance','crown','comet','riven','flue','kiln')
VOW_BACK=('crook','back','rake')
VOW_CUES={'lance':61,'crown':62,'comet':63,'riven':63,'flue':64,'kiln':64,
          'forge':65,'resound':66,'salute':67,'skewer':67,'eclipse':67}
VOW_POISE=(0.,4.26,3.66,4.34)
VOW_START=(0.,8.844,10.12,8.36)
VOW_SPEED=(0.,2.83,3.46,2.52)
VOW_BODY=(0.,498,437,523)


def vow_floor(g,x,z):
    return court_floor(x,z,g.draw_age>=1.,g.collapse) if g.outside else -32.75


def vow_clear(g,x,z,y,r=.0):
    return not any(a-r<x<b+r and c-r<z<d+r and lo-1.32<y<hi-.139
                   for a,b,c,d,lo,hi in g._walls if a-1.<x<b+1.)


def vow_smooth(u):
    u=min(1.,max(.0,u))
    return u*u*(3.-2.*u)


class Omen:
    """Cast once in local metres. The exact same axes feed the visible inlay."""
    def __init__(self,kind,slot,lead,x,y,z,angle,radius,length,damage,slope=.0):
        self.kind,self.slot=kind,slot
        self.x,self.y,self.z=x,y,z
        self.angle=angle
        self.si,self.co=math.sin(angle),math.cos(angle)
        self.radius,self.length,self.slope=radius,length,slope
        self.damage=damage
        self.clock=-lead
        self.lead=lead
        self.hit=False
        self.span=(.651,.704,.862,1.367)[kind-1]

    @property
    def wave(self):
        return min(self.length,max(0.,self.clock)*5.5)

    @property
    def warning(self):
        return min(1.,1.+self.clock/self.lead)

    def inside(self,x,y,z):
        a,b=x-self.x,z-self.z
        if self.kind==4:
            return abs(math.hypot(a,b)-self.wave)<self.radius and -.23<y-self.y<.345
        if self.kind==EATER:
            return a*a+b*b<self.radius**2 and -.37<y-self.y<1.921
        t=a*self.si+b*self.co
        s=a*self.co-b*self.si
        # Scalding seams are jumpable. Dropping sword points are not.
        return (.0<=t<=self.length and abs(s)<self.radius and
                -.447<y-self.y-t*self.slope<(1.914 if self.kind==REGENT else .532))

    def advance(self,g,dt):
        before=self.clock
        self.clock+=dt
        if self.clock>=self.span:return False
        if self.clock<.0 or self.hit:return True
        if before<0.:
            # A single muted knock per beat, not a rumble for every point.
            if self.slot==0 or self.kind==EATER:
                g._cue(('rain','meteor','vent','wave')[self.kind-1],-1,'tick')
        if self.kind!=4:self.hit=True
        if g.motion or not g.alive:return False
        if self.inside(g.x,g.y,g.z):
            self.hit=True
            g._burn(self.damage,'shock' if self.kind==4 else 'sear')
        return True


class Vow:
    def __init__(self,role,actor):
        self.role=role
        actor.duel=self
        actor.hp=actor.max_hp=VOW_BODY[role]
        self.reset(actor)

    def reset(self,f):
        self.active=False
        self.second=False
        self.raised=False
        self.spent=False
        self.open=False
        self.stance=self.grace=self.breaking=self.age=.0
        self.turn=self.step_side=0
        self.move=''
        self.bursts=[]
        self.prepared=[]
        self.target=None
        self.blind=self.stalk=self.invocation=self.stride=.0
        self.delayed=.0
        self.intro=.0
        self.reposition=.0
        self.followup=''
        self.echo=.0
        self.can_echo=False
        self.readies=0
        f.heading=.0 if self.role==SMITH else math.pi
        f.beat=0
        f.speed=.0

    @property
    def spell(self):
        return self.move in VOW_SPELLS

    @property
    def great(self):
        return self.move==VOW_EDICT[self.role]

    @property
    def rise(self):
        return vow_smooth(self.age/1.231) if self.second else .0

    def sync(self,f,g):
        # Only a disappearing ring can be caught. Empty casts neither spend
        # the chime nor allow a held button to fire again on the next frame.
        self.open=bool(self.active and self.great and f.alive and g.alive and
                       not self.spent and g.chapel.marks&OPEN_CHOIR and
                       f.action=='windup' and .46<=f.phase01<=.885)

    def answer(self,g,f,i):
        self.sync(f,g)
        if not self.open or g.motion or g.action in ('dead','drink','hurt'):return False
        self.spent=True
        self.open=False
        self.stance=self.grace=.0
        self.prepared.clear()
        self.bursts.clear()
        self.echo=1.284
        self.breaking=2.36
        f.flash=.864
        f._act('hurt',self.breaking)
        self.raised=False
        self.reposition=.0
        self.followup=''
        g.counter=1.23
        g.invulnerable=max(.251,g.invulnerable)
        g.stagger=.0
        g._cue('answer',i,'note2')
        g.tip(68,'note1',1.851)
        return True

    def cue(self,f):
        if self.echo>.01:return 69
        if self.open:return 68
        if self.breaking>.163:return 69
        if any(o.kind==4 for o in self.bursts):return 66 if self.move=='resound' else 65
        if f.action in ('windup','attack') or self.bursts:
            if self.great and f.action=='windup' and f.phase01<.46 and not self.spent and self.can_echo:
                return 70
            return VOW_CUES.get(self.move,0)
        return 0

    def step_to(self,g,f,dx,dz,dt,snap=False):
        left,right,bottom,top=f.bounds
        a,b=f.x,f.z
        x=max(left,min(right,a+dx))
        z=max(bottom,min(top,b+dz))
        # A locked thrust goes past a sidestep but never through the target.
        if snap and (x-g.x)**2+(z-g.z)**2<.918**2 and (g.x-a)*dx+(g.z-b)*dz>.0:return
        y=vow_floor(g,x,z)
        if abs(y-f.y)>.369 or not vow_clear(g,x,z,y,.292):return
        f.x,f.y,f.z=x,y,z
        travelled=math.hypot(x-a,z-b)
        f.travel+=travelled
        f.speed=travelled/max(dt,.0001)

    def begin(self,g,f,i,move):
        spec=VOW_MOVES[move]
        self.move=move
        f.pattern=spec.form
        f.beat=int(move in VOW_BACK)
        f.swing,f.recovery,f.reach=spec.swing,spec.rest,spec.reach
        f.windup,f.damage,f.arc,f.tracking=spec.wind,spec.damage,spec.arc,spec.track
        f._act('windup',spec.wind)
        f.speed=.0
        self.stride=.0
        self.open=False
        self.prepared.clear()
        self.reposition=.0
        self.followup=''
        self.can_echo=bool(g.chapel.marks&OPEN_CHOIR)
        if self.great:
            self.invocation=8.13
            self.readies+=1
            g._cue(('','wings','eclipse','casting')[self.role],i,'note0')
        else:g._cue('windup',i,'turn' if self.spell else None)
        self.target=None

    def choose(self,f,distance,bearing):
        # A punishable read depends on the last exchange and spacing. The
        # second beat of each pair is timed independently of player motion.
        close=distance<(3.401 if self.role==REGENT else 3.14 if self.role==EATER else 2.91)
        if self.second and self.invocation<=0.:
            return VOW_EDICT[self.role]
        if close:
            cycle=(('reap','edict','salute','reap'),('hook','bite','hook','eclipse'),
                   ('forge','shove','anvil','forge'))[self.role-1]
            if self.second:
                cycle=(('skewer','edict','reap','skewer'),('sickle','hook','bite','sickle'),
                       ('resound','shove','anvil','resound'))[self.role-1]
            choice=cycle[self.turn%len(cycle)]
            if abs(bearing)>1.678:choice=('edict','bite','anvil')[self.role-1]
            self.turn+=1
            return choice
        if self.role==SMITH and distance<3.588:return 'resound' if self.second else 'forge'
        long_form=('lance','comet','flue')[self.role-1]
        near_form=('skewer' if self.second else 'salute','eclipse','flue')[self.role-1]
        if distance>5.47:
            if self.move==long_form or self.delayed>0. or distance>VOW_MOVES[long_form].reach:return ''
            self.delayed=4.629
            return long_form
        if self.role==SMITH:
            if self.delayed>0. or self.move=='flue':return ''
            self.delayed=4.621
        return near_form

    def wounded(self,g,f,i,motion):
        # Damage always lands. Only a completed poise break interrupts the
        # close pattern. The voluntary path through the chapel grants a way
        # to silence one major cast, even while the armour is intact.
        if not self.active:self.active=True
        if motion[0]=='chase' and self.reposition>.0:
            # Chasing the sidestep is rewarded. Neither an unfinished
            # retreat nor its follow-up survives a well-placed hit.
            self.reposition=.0
            self.followup=''
            self.turn+=1
        self.grace=3.41
        if self.breaking>0. or motion[0]=='hurt':
            self.stance=min(VOW_POISE[self.role]*.41,self.stance+.31)
        else:self.stance+=3.24 if g.countering else 1.693 if g.action=='heavy' else .691
        if self.stance>=VOW_POISE[self.role] and not (self.great and motion[0]=='windup'):
            self.stance=.0
            self.breaking=1.47 if self.role!=SMITH else 1.62
            self.prepared.clear()
            self.open=False
            self.raised=False
            f._act('hurt',self.breaking)
            g._cue('stagger',i,'note1')
        elif motion[0] in ('attack','windup','recover','hurt'):
            # Never shorten an earned stagger with the first counter.
            f.action,f.action_t,f.action_duration=motion
            if motion[0] not in ('recover','hurt'):g._cue('armor',i)
        elif f.action=='hurt':f.action_duration=.182
        self.stance=min(self.stance,VOW_POISE[self.role])
        g.stagger=3.2*self.stance/VOW_POISE[self.role]

    def seam(self,g,f,slot,offset,spread,delay):
        angle=f.heading+spread
        a,b=math.sin(angle),math.cos(angle)
        royal=self.role==REGENT
        start=.379 if royal else .24
        x=f.x+b*offset+a*start
        z=f.z-a*offset+b*start
        w=(.387 if self.great else .534) if royal else (.618 if self.great else .787)
        if not vow_clear(g,x,z,f.y,.017):return
        y=vow_floor(g,x,z)
        length=.0
        slope=.0
        if abs(y-f.y)>.358:return
        # Fit length to the real wall and the sampled paving, including the
        # cross slope of the king's approach. A seam cannot pierce the gate.
        for j in range(1,int(f.reach/.18)+1):
            t=j*.18
            px,pz=x+a*t,z+b*t
            if not royal and (not -5.49<px<5.49 or not -37.08<pz< -25.031):break
            h=vow_floor(g,px,pz)
            if abs(h-y-t*slope)>.251 or not vow_clear(g,px,pz,h,.094):break
            length=t
            slope=(h-y)/t
        if length<.84:return
        # Initial placement is the telegraph, not the strike. Do not steer
        # it after commitment. The middle sword falls after the outward pair.
        lead=max(.24,f.windup-f.action_t)+.32*f.swing+delay
        self.prepared.append(Omen(self.role,slot,lead,x,y,z,angle,w,length,
                                  (29 if royal else 27) if self.great else 21,slope))

    def aim(self,g,f):
        """Place the traces as soon as target tracking stops."""
        if not self.spell:return
        if self.role==EATER:
            count=3 if self.great else 1
            n=len(self.prepared)
            if n==count or f.phase01<(.291+.263*n if self.great else .355):return
            x,z=g.x,g.z
            y=vow_floor(g,x,z)
            if abs(y-f.y)>.883 or not g._visible(f):return
            lead=(f.windup-f.action_t)+f.swing*.32+.517*n
            self.prepared.append(Omen(EATER,n,lead,x,y,z,n*2.094,1.553 if self.great else 1.791,
                                      .0,25 if self.great else 22))
        elif not self.target and f.phase01>=f.tracking:
            self.target=(g.x,g.z)
            if self.role==REGENT:
                if self.great:
                    for j in (-2,-1,1,2,0):
                        self.seam(g,f,j+2,j*.407,j*.242,.534 if j==0 else .0)
                else:self.seam(g,f,0,.0,.0,.0)
            else:
                self.seam(g,f,0,.0,.0,.0)
                if self.great:
                    for j in (-1,1):self.seam(g,f,(j+3)//2,j*2.618,.0,.433)

    def impact(self,g,f,i):
        if self.spell:
            for o in self.prepared:
                if o.clock>=-.027:
                    # Quantisation of the windup and release to physics ticks
                    # must not cause a delayed first beat or an early hit.
                    o.clock=-.000001
                    o.advance(g,.000001)
            self.bursts.extend(self.prepared)
            self.prepared=[]
            g._cue('release',i,'note0')
            return
        # A direct parry cancels the hammer echo, including its second front.
        SumpGame._struck(g,i,f)
        if f.action!='attack':
            if f.action=='hurt':
                self.breaking=f.action_duration
                g.counter=max(.95,g.counter)
                self.stance=0.
                g.stagger=.0
            self.open=False
            return
        if self.move in ('forge','resound'):
            x=f.x+1.42*math.sin(f.heading)
            z=f.z+1.42*math.cos(f.heading)
            for j,lead in enumerate((.33,1.153) if self.move=='resound' else (.33,)):
                self.bursts.append(Omen(4,j,lead,x,f.y,z,.0,.296,6.464,18))
            g._cue('hammer',i,'note0')

    def step(self,g,i,f,dt):
        f.speed=.0
        f.flash=max(.0,f.flash-dt*5.5)
        old=f.phase01
        f.action_t+=dt
        if not f.alive:
            if self.active:
                self.active=False
                self.open=False
                self.prepared.clear()
                self.bursts.clear()
                g.stagger=.0
                if g.duelling is f:g.duelling=None
            return
        if not g.alive:return
        if self.role==SMITH and (not g.link or g.y> -30.83 and not self.active):return
        dx,dz=g.x-f.x,g.z-f.z
        gap=math.hypot(dx,dz)
        if gap>29. and not self.active:return
        a,b,c,d=f.bounds
        out=math.hypot(max(a-g.x,g.x-b,.0),max(c-g.z,g.z-d,.0))
        facing=math.atan2(dx,dz)
        legal=not g.motion and out<(3.19 if self.active else 2.13)
        if self.role==SMITH:legal=legal and g.z< -24.717 and g.y<=-30.83
        if self.role==REGENT:legal=legal and g.z>181.785
        visible=legal and gap<(14.17 if self.active else VOW_START[self.role]) and g._visible(f)
        if not self.active:
            if not visible:
                if f.action!='patrol':f._act('patrol')
                return
            self.active=True
            f._act('chase')
            self.stalk=.384
        g.duelling=f
        self.blind=.0 if visible else self.blind+dt
        if self.blind>1.77 or gap>23.:
            self.open=False
            self.bursts.clear()
            self.prepared.clear()
            if g.duelling is f:g.duelling=None
            if f.action!='return':f._act('return')
            if gap>26. or math.hypot(f.x-f.home[0],f.z-f.home[2])<.058 or f.action_t>5.61:
                f.place()
                f.hp=f.max_hp
                self.reset(f)
                g.stagger=.0
            else:
                f.walk(f.home[0],f.home[2],3.1,dt)
                f.y=vow_floor(g,f.x,f.z)
            return
        if f.action=='return':f._act('chase')
        g.combat_hold=1.81
        self.age+=dt
        self.invocation=max(.0,self.invocation-dt)
        self.delayed=max(.0,self.delayed-dt)
        self.stalk=max(.0,self.stalk-dt)
        self.breaking=max(.0,self.breaking-dt)
        self.echo=max(.0,self.echo-dt)
        self.intro=max(.0,self.intro-dt)
        self.grace=max(.0,self.grace-dt)
        if self.grace<=0.:self.stance=max(.0,self.stance-dt*.484)
        g.stagger=self.stance*3.2/VOW_POISE[self.role]
        self.bursts=[o for o in self.bursts if o.advance(g,dt)]
        if not g.alive:return
        # Take the vow on the first free beat below half health. Do not
        # truncate an earned riposte or erase an attack already in flight.
        if (not self.second and f.hp*2<=f.max_hp and visible and f.action not in ('attack','hurt')
              and (f.action!='recover' or f.phase01>=.72)):
            self.second=True
            self.raised=True
            self.age=.0
            self.intro=2.716
            self.turn=0
            self.stance=.0
            self.begin(g,f,i,VOW_EDICT[self.role])
            return
        for o in self.prepared:o.clock=min(-.000001,o.clock+dt)
        if f.action=='attack':
            spec=VOW_MOVES[self.move]
            if spec.drive and old<.32:
                step=spec.drive*(vow_smooth(f.phase01/.32)-vow_smooth(old/.32))
                self.step_to(g,f,math.sin(f.heading)*step,math.cos(f.heading)*step,dt,True)
            if old<.32<=f.phase01:self.impact(g,f,i)
            if f.action!='attack':return
            if f.phase01>=1.:
                if spec.next and visible and gap<5.73:self.begin(g,f,i,spec.next)
                else:
                    self.raised=False
                    f._act('recover',f.recovery or 1.073)
            return
        if f.action in ('hurt','recover'):
            if f.phase01>=1.:
                f._act('chase')
                # Reset the feet after a missed attack instead of snapping
                # to another windup amid the previous weapon's follow-through.
                self.stalk=.28 if self.role!=EATER else .428
                self.step_side=1-2*(self.turn%2)
                # Answer a close punish by taking a step across the line,
                # a retreat to cast, or a committed planted hammer. Only
                # begin the turn once the entire punish window has elapsed.
                if gap<3.41 and (self.turn%2==1 or self.turn==0 and self.second):
                    if self.role==REGENT:
                        self.stalk=self.reposition=.642
                        self.followup='skewer' if self.second else 'salute'
                    elif self.role==EATER:
                        self.stalk=self.reposition=.829
                        self.followup='sickle' if self.second else 'comet'
                    elif self.role==SMITH and self.second:
                        self.stalk=.414
                        self.followup='resound'
            return
        if f.action=='windup':
            if self.blind>.44 and not self.prepared and not self.great:
                f._act('chase');self.open=False;return
            if f.phase01<f.tracking:
                f.heading=_turn_toward(f.heading,facing,(5.281 if self.role==SMITH else 6.92)*dt)
            if self.move=='rake' and f.phase01<.664:
                slip=1.217*vow_smooth(f.phase01/.664)
                self.step_to(g,f,math.cos(f.heading)*(slip-self.stride),
                             -math.sin(f.heading)*(slip-self.stride),dt,True)
                self.stride=slip
            self.sync(f,g)
            if self.open and not (.46<=old<=.885):g._cue('listen',i,'tick')
            if f.phase01>=1.:
                f._act('attack',f.swing)
                return
            if visible:self.aim(g,f)
            return
        if not visible:return
        if f.action!='chase':f._act('chase')
        f.heading=_turn_toward(f.heading,facing,6.71*dt)
        angle=math.remainder(facing-f.heading,math.tau)
        if self.stalk>0. and self.reposition>0.:
            r=1.-self.stalk/self.reposition
            if self.role==REGENT:
                cross=3.641*self.step_side
                forward=-1.083 if gap<2.98 else .0
            else:
                cross=1.517*self.step_side
                forward=-4.83 if gap<6.3 else .0
            speed=dt*math.sin(math.pi*r)*1.376
            a,b=math.sin(f.heading),math.cos(f.heading)
            self.step_to(g,f,(cross*b+forward*a)*speed,(-cross*a+forward*b)*speed,dt)
            return
        if self.stalk<=.0 and (abs(angle)<.466 or gap<2.86 and abs(angle)>1.678):
            move=''
            if self.followup and not (self.second and self.invocation<=0.):
                spec=VOW_MOVES[self.followup]
                if gap<spec.reach+spec.drive and (self.followup!='sickle' or gap<3.3):
                    move=self.followup
                    self.turn+=1
                self.followup=''
            if not move:move=self.choose(f,gap,angle)
            if move:
                self.begin(g,f,i,move)
                return
        approach=VOW_SPEED[self.role]*dt
        if gap>3.373:tx,tz=dx/gap,dz/gap
        elif gap<1.2:tx,tz=-math.sin(f.heading),-math.cos(f.heading)
        else:
            amount=(.987 if self.role==EATER else .483)*self.step_side
            tx,tz=amount*math.cos(f.heading),-amount*math.sin(f.heading)
        self.step_to(g,f,tx*approach,tz*approach,dt)

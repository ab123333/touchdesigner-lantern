"""Torch, sword, hero IK, and the shared night encounter data texture."""
import math
import numpy as np


VIALS=((-13.,-5.,12.),(5.,-10.,7.))


class NightSump(SumpGame):
    def __init__(self):
        self.vials=set()
        super().__init__(combat=True)
        self.lit=False
        self.flame=self.ignite=self.gesture=self.tired=self.lock_mix=0.

    def _recover(self):
        super()._recover()
        self.charges=1+len(self.vials)
        self.defending=False
        self.guard_age=self.parry=self.heal_flash=self.hit_pause=0.
        self.sprint_hold=None

    def refresh(self):
        super().refresh()
        if self.prompt or not self.alive or self.motion or not self.grounded:return
        for j,point in enumerate(VIALS):
            if j not in self.vials and self.at(*point,1.5):
                self.prompt,self.focus=16,50+j

    def use(self):
        if self.prompt==16:
            self.vials.add(self.focus-50)
            self.charges+=1
            self.heal_flash=1.
            self._cue('bottle',sound='note2')
        else:
            super().use()

    def _candidates(self):
        choices=super()._candidates()
        if self.lit:return choices
        return [(k,j) for k,j in choices if math.hypot(
            self.foes[j].x-self.x,self.foes[j].z-self.z)<2.4]

    def _aim(self,dt,edges):
        if not self.lit and self.locked>=0:
            f=self.foes[self.locked]
            if math.hypot(f.x-self.x,f.z-self.z)>2.5:self._lock(-1)
        super()._aim(dt,edges)

    def _deflect(self,i,f):
        if not self.defending or self.action!='idle':return False
        angle=math.atan2(f.x-self.x,f.z-self.z)
        if abs(math.remainder(angle-self.heading,math.tau))>1.18:return False
        perfect=self.guard_age<=.16
        if not self._spend(6. if perfect else 1.6*f.damage):
            self.stamina=0.
            self._rest_delay=.95
            self.defending=False
            self._cue('break',i)
            return False
        if perfect:
            f._act('hurt',1.12)
            f.flash=.95
            self.invulnerable=.24
        self.parry=1. if perfect else .35
        self._cue('parry' if perfect else 'block',i,'note2' if perfect else 'tick')
        return True

    def _combat_step(self,dt,b,edges):
        # Guard faces the target (or free camera) and leaves the back open.
        self.defending=bool(b.get('guard') and self.action=='idle' and self.grounded
                            and self.alive and not self.motion and not self.talk and
                            not edges.intersection(('attack','heavy','dodge','accept','heal')))
        self.guard_age=self.guard_age+dt if self.defending else 0.
        if self.defending:self._rest_delay=max(self._rest_delay,.08)
        if ('heal' in edges and self.charges and self.hp<self.max_hp and self.grounded
                and self.action=='idle' and self.alive and not self.motion and not self.talk):
            self._act('drink',.94)
        if self.action=='drink' and self.action_t<.58<=self.action_t+dt:
            self.hp=min(self.max_hp,self.hp+48)
            self.charges-=1
            self.heal_flash=1.
            self._cue('heal',sound='turn')
        super()._combat_step(dt,b,edges)

    def step(self,dt,b,edges):
        if self.defending or self.action=='drink':
            b=dict(b,dx=.39*b.get('dx',0.),dy=.39*b.get('dy',0.),dash=False)
        super().step(dt,b,edges)
        if self.defending and self.action=='idle' and self.locked<0:self.heading=self.yaw

    def advance(self,dt,buttons):
        toggle=buttons.get('torch') and 'torch' not in self.held
        free=self.alive and not (self.map_open or self.won or buttons.get('journal'))
        if not free or self.motion or buttons.get('accept'):
            self.sprint_hold=None
        elif buttons.get('run_key'):
            if 'run_key' not in self.held:self.sprint_hold=0.
            if self.sprint_hold is not None:
                self.sprint_hold+=dt
                if self.sprint_hold>=.18:buttons=dict(buttons,dash=True)
        elif self.sprint_hold is not None:
            if self.sprint_hold<.18:buttons=dict(buttons,dodge=True)
            self.sprint_hold=None
        self.parry=max(0.,self.parry-4.*dt)
        self.heal_flash=max(0.,self.heal_flash-1.8*dt)
        pause=min(dt,self.hit_pause)
        self.hit_pause-=pause
        super().advance(dt-.9*pause,buttons)
        if any(k in ('parry','hit','kill','hurt') for k,_ in self.combat_events):
            self.hit_pause=.066 if self.action=='heavy' or self.parry else .036
        self.lock_mix+=((self.locked>=0)-self.lock_mix)*(1.-math.exp(-11.*dt))
        if not free or self.map_open or not self.alive:return
        self.ignite=max(0.,self.ignite-dt)
        self.tired=max(0.,self.tired-dt)
        if any(k=='empty' for k,_ in self.combat_events):self.tired=.52
        if buttons.get('snap') or toggle:
            was_lit=self.lit
            self.lit=True if buttons.get('snap') else not self.lit
            if not was_lit and self.lit:
                self.ignite=1.
                self.combat_events.append(('ignite',-1))
        self.flame=max(0.,min(1.,self.flame+dt*(5.8 if self.lit else -4.)))


def build_equipment(m):
    for k in (25,26,27):
        m.rod(k,(0,-.092,0),(0,.094,0),.104,'51fbb2',8)
        for y in (-.095,.087):m.rod(k,(0,y,0),(0,y+.023,0),.117,'d09448',8)
        m.rod(k,(0,.096,0),(0,.15,0),.043,'8e5c36',8)
        m.rod(k,(0,.145,0),(0,.173,0),.058,'ffcf65',8)
    # The pivot of each tool is the grip, in metres. The basket continues
    # to render with blackened kindling while the fire is out.
    def band(y,h,r,color):
        m.rod(20,(0,y,0),(0,y+h,0),r,color,10)
    band(-.29,.88,.042,'78442b')
    band(-.32,.07,.057,'d99343')
    for y in (-.15,.12,.21,.31,.42):band(y,.028,.053,'b06a34')
    band(.5,.16,.072,'3f2b29')
    band(.54,.052,.116,'e7a356')
    band(.58,.18,.099,'392320')
    for i in range(6):
        u=i*math.tau/6
        x,z=math.cos(u),math.sin(u)
        m.rod(20,(.072*x,.55,.072*z),(.155*x,.81,.155*z),.018,'a56937',5)
        m.rod(20,(.04*x,.61,.04*z),(.086*x,.79+.025*(i%3),.086*z),.046,'51362d',6)
    band(.704,.035,.142,'ecab57')
    for j in range(3):
        # Pointed flame tongues with a bent spine, animated in the vertex shader.
        vs=[(r*math.cos(i*math.pi/4.),v,r*math.sin(i*math.pi/4.))
            for v,r in ((0.,.073),(.14,.16),(.29,.122),(.44,.052),(.62,.001)) for i in range(8)]
        fs=[(k+i,k+(i+1)%8,k+8+(i+1)%8,k+8+i) for k in range(0,32,8) for i in range(8)]
        m.part(22+j,vs,fs,'ffd378')
    # Double-bevelled, broad, notched iron blade with an amber fuller.
    m.rod(21,(0,-.26,0),(0,.19,0),.042,'573225')
    m.rod(21,(0,-.32,0),(0,-.24,0),.071,'ffba52')
    m.box(21,(0,.155,0),(.43,.066,.087),'c58141')
    for k in (-1,1):
        m.rod(21,(k*.18,.15,0),(k*.224,.225,0),.036,'ffce61',5)
        m.box(21,(0,.55,k*.043),(.021,.62,.009),'e6a24d')
        m.part(21,[(0,.17,k*.044),(.094,.17,0),(.086,1.02,0),(0,1.26,0),
                   (0,1.01,k*.042),(-.086,1.02,0),(-.094,.17,0)],
               [(0,1,2,4),(2,3,4),(0,4,5,6),(4,3,5)],'b5d4dc')


def _turn(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((c,0,s),(0,1,0),(-s,0,c)))


def _tilt(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((1,0,0),(0,c,-s),(0,s,c)))


def _unit(v):
    return v/max(.00001,float(np.linalg.norm(v)))


def _arm(bones,index,wrist,guide):
    # Solve the two arm segments in model space. The original bind mesh
    # uses unit length along local Y for each link.
    a=bones[index,:,3]
    axis=_unit(wrist-a)
    bend=_unit(guide-axis*(axis@guide))
    mid=(a+wrist)*.5+bend*math.sqrt(max(8.,24**2-.25*np.sum((a-wrist)**2)))
    for j,start,end in ((index,a,mid),(index+1,mid,wrist)):
        y=end-start
        x=_unit(np.array([y[1],-y[0],0.]))
        if x@x<.5:x=np.array([1.,0.,0.])
        bones[j,:,:3]=np.column_stack((x,y,_unit(np.cross(x,y))))
        bones[j,:,3]=start
    bones[index+2,:,3]=wrist


def pose_equipment(data,g,bones):
    # Rotate the body, both grips and their tools together during a roll.
    t=g.clock
    phase=g.phase01
    roll=phase if g.action=='dodge' else 0.
    fall=phase if g.action=='dead' else 0.
    yaw=_turn(g.heading)
    root=np.array((g.x,g.y,g.z))
    if roll:
        travel=_turn(g._dodge_yaw)
        body=travel@_tilt(roll*math.tau)@travel.T@yaw
    else:
        body=yaw@_tilt(-fall*1.46)
    local=_turn(-.73)
    pivot=np.array((0.,.78,0.))
    base=root+pivot-body@pivot
    base[1]+=.075*math.sin(roll*math.pi)-.46*fall
    data[37,:,:3]=body@local
    # Remove the carried book. It shares the left paw with the torch.
    bones[17:20]=0.
    swing=g.action in ('light','heavy')
    heavy=g.action=='heavy'
    reverse=-1. if g.combo==2 else 1.
    # Centre the arc on the same instant as the hit test. Heavy attacks
    # travel down from overhead, while alternating cuts sweep horizontally.
    impact=.53 if heavy else .40
    sweep=min(1.,max(0.,.5+(phase-impact)/.43))
    sweep=sweep*sweep*(3.-2.*sweep)
    power=math.sin(math.pi*phase)**.55 if swing else 0.
    angle=1.01+((.22-.53*sweep if heavy else reverse*(1.4-2.8*sweep)) -1.01)*power
    elevation=.81+power*((-.32+3.6*sweep if heavy else 1.43+.32*sweep)-.81)
    if g.defending:
        angle=-1.39
        elevation=.98-.36*g.parry
    # Shift weight onto the front foot, returning to guard after contact.
    if swing:base+=yaw[:,2]*(.29 if heavy else .12)*power
    data[37,:,3]=base
    blade=_turn(angle)@_tilt(elevation)
    bob=.025*math.sin(g.travel*4.)+.012*math.sin(t*2.7)
    right=np.array((.43+(.25*math.sin(angle)-.21)*power,.61-bob+.32*power,
                    .27+.42*power*math.cos(angle)))
    if g.defending:right=np.array((.38,.76,.56-.12*g.parry))
    drinking=g.action=='drink'
    if drinking:
        sip=math.sin(math.pi*phase)
        right=np.array((.38-.22*sip,.61+.43*sip,.29+.19*sip))
    left=np.array((-.53-.06*power,.87+bob+.12*g.ignite,.31+.055*math.cos(t*2)))
    for i,w,side in ((8,left,-1),(14,right,1)):
        _arm(bones,i,local.T@w/.0094,local.T@np.array([.44*side,-1.,-.4]))
    handle=_turn(-1.04)@_tilt(.24+.04*math.sin(t*3.))
    origin=base+body@left
    edge=base+body@right
    handle=body@handle
    blade=body@blade
    # In first person keep the torch on the edge of the view, including
    # when looking away from the direction of travel.
    close=data[28,0,3]<1.43
    if close:
        view=_turn(data[28,1,0])@_tilt(data[28,1,1])
        origin=data[28,0,:3]+view@np.array([-.94,-.90,1.13])
        edge=data[28,0,:3]+view@np.array([.56,-.62,.85])
        handle=view@_turn(-.8)@_tilt(.15)*.68
        blade=view@_turn(angle)@_tilt(elevation)*.81
    data[20,:,:3],data[20,:,3]=handle,origin
    if drinking:
        data[27,:,:3],data[27,:,3]=body@_tilt(-1.96*sip),edge
    else:
        data[21,:,:3],data[21,:,3]=blade,edge
    for j,pos in enumerate(VIALS):
        if j not in g.vials:
            data[25+j,:,:3]=_turn(t*1.85)*1.65
            data[25+j,:,3]=np.array(pos)+np.array([0.,.48+.08*math.sin(t*2.7),0.])
    foot=origin+handle[:,1]*.737
    flicker=.95+.044*math.sin(t*22.)+.032*math.sin(t*35.)+.037*math.cos(t*13.)
    strength=g.flame*(flicker+.38*g.ignite**3)
    for j in range(3):
        k=22+j
        skew=(-1,1,0)[j]
        height=(.61,.76,1.08)[j]+.09*math.sin(17.*t+3*j)
        data[k,:,:3]=_turn(1.9*j)@np.diag([.68 if skew else .89,height,.78])*strength
        if close:data[k,:,:3]*=.67
        data[k,:,3]=foot+np.array([skew*.084,.0,skew*.04])
    data[31,0]=(*foot,strength)
    data[31,1]=g.lit,g.gesture,g.ignite,g.flame
    data[31,2]=g.guide.x,g.guide.y,g.guide.z,g.talk
    data[32,0]=g.hp/g.max_hp,g.stamina/g.max_stamina,g.flash,fall
    data[32,1]=g.locked+1,g.tired,g.kills,roll
    data[32,2]=power,g.alive,g.first,g.action=='dead'
    data[39,0]=g.defending,g.parry,g.heal_flash,g.charges
    data[39,1]=len(g.vials)+1,0 in g.vials,1 in g.vials,drinking
    for i,e in enumerate(g.foes):
        slot=33+i if i<4 else 119
        data[slot,0]=e.x,e.y,e.z,e.hp/e.max_hp
        data[slot,1]=e.flash,e.phase01,e.action=='windup',e.action=='attack'
        data[slot,2]=e.alive,e.action in ('chase','attack','windup','recover','hurt'),0.,0.
    # Cull distant occluders before sending the nearest wall slabs to the GPU.
    walls=[]
    for l,r,b,d,low,high in g.walls+list(g.solids()):
        if not low-.5<foot[1]<high+.5:continue
        distance=max(l-foot[0],0.,foot[0]-r)**2+max(b-foot[2],0.,foot[2]-d)**2
        if .01<distance<64.:walls.append((distance,(l,low,b),(r,high,d)))
    data[38,0,0]=min(12,len(walls))
    for k,(_,lo,hi) in enumerate(sorted(walls)[:12],96):
        data[k,0,:3],data[k,1,:3]=lo,hi

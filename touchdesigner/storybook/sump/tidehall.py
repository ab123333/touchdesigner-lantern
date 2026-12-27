"""A suspended crossing north of the tide mirror. All dimensions are metres.

The player and the moving gallery use the same angle, pivot and time base.
This module is also imported by the offline masons for pier and floor locations.
"""
import math

TIDE_CENTRE=(14.,74.,-514.)
TIDE_HANDLE=(14.,74.,-495.)
TIDE_RELIC=(14.,74.,-526.8)
TIDE_GONG=(14.,82.,-534.)
TIDE_CAGE=(5.,66.,-534.)
TIDE_RETRY=(5.,66.,-533.15)
TIDE_PIVOT=(14.,80.24,-501.)
TIDE_BELL=(14.,125.,-514.)
# Only these milestones persist. Always approach the nave on an east-west deck.
NORTH_CHAIN, SOUTH_CHIME, OPEN_CHOIR=1,2,4
# xmin, xmax, zmin, zmax, height. Stair bases are kept out of the top balcony.
TIDE_LANDS=((2.6,7.4,-536.4,-531.6,66.),
            (2.6,7.04,-516.4,-511.6,74.),(20.96,25.4,-516.4,-511.6,74.),
            (12.27,15.73,-507.04,-497.,74.),(11.45,16.55,-497.,-492.5,74.),
            (11.7,16.3,-528.95,-523.06,74.),
            (7.01,25.4,-536.4,-531.6,82.),
            (10.22,17.78,-539.94,-536.4,82.))
# First two climbs lead west to east then south to north. Last climb returns south.
TIDE_FLIGHTS=((( -9.,59.92,-534.),(2.6,66.,-534.),2.06,34),
              ((5.,66.,-531.6),(5.,74.,-516.4),1.916,44),
              ((23.,74.,-516.4),(23.,82.,-531.6),1.916,44))
# Radius and elevation of the principal masonry and piers, also used for occlusion.
TIDE_PIERS=((-.82,-529.,2.59,125.),(28.82,-529.,2.59,134.),
            (-.82,-514.,2.32,111.),(28.82,-514.,2.32,115.),
            (-.82,-499.,2.74,135.),(28.82,-499.,2.74,127.),
            (5.,-504.,1.61,102.),(23.,-504.,1.61,102.),
            (7.,-494.6,2.12,109.),(21.,-494.6,2.12,109.))
TIDE_LAMPS=((-8.51,60.21,-536.23),(-8.51,60.21,-531.76),(3.01,74.13,-512.05),
            (24.97,74.13,-512.05),(24.85,82.05,-535.86),(16.02,74.18,-493.04),
            (11.98,74.18,-493.04),(12.18,74.1,-528.11),(15.82,74.1,-528.11))
TIDE_MACHINES=(370,371,372,373,374,375)
TIDE_EXIT=(23.,74.52,-517.64)
TIDE_STOPS=((3.03,-536.23),(6.97,-536.23),(3.03,-531.77),(6.97,-531.77))

def tide_near(x,z):
    return -11.5<x<34. and -540.<z< -489.

def tide_ramp(x,z,a,b,w):
    u,v=b[0]-a[0],b[2]-a[2]
    t=((x-a[0])*u+(z-a[2])*v)/(u*u+v*v)
    if not -.0003<=t<=1.0003:return -99.
    if abs((x-a[0])*v-(z-a[2])*u)>(w+.014)*math.hypot(u,v):return -99.
    return a[1]+(b[1]-a[1])*t

def tide_floor(x,z,limit,angle,hoist):
    h=-99.
    for l,r,b,t,y in TIDE_LANDS:
        if l-.012<=x<=r+.012 and b-.012<=z<=t+.012 and y<=limit:h=max(h,y)
    for a,b,w,n in TIDE_FLIGHTS:
        y=tide_ramp(x,z,a,b,w)
        if h<y<=limit:h=y
    if max(abs(x-5.),abs(z+534.))<=2.043 and 66.+hoist<=limit:h=max(h,66.+hoist)
    if limit>=74.:
        u,v=x-14.,z+514.
        c,s=math.cos(angle),math.sin(angle)
        if (u*u+v*v<=2.53**2 or
                (abs(c*u+s*v)<=7.004 and abs(c*v-s*u)<=1.41)):
            h=max(h,74.)
    return h

def tide_bounds():
    for x,z,r,top in TIDE_PIERS:
        for dx,dz in ((r*.9,r*.51),(r*.51,r*.9),(r*.731,r*.731)):
            yield (x-dx,x+dx,z-dz,z+dz,47.,top)
    for x,z in TIDE_STOPS:
        yield (x-.14,x+.14,z-.14,z+.14,60.,89.)
    for x in (7.39,20.61):
        yield (x-.89,x+.89,-501.97,-500.03,48.,84.65)
    # Lamp plinths, anchor stanchions, diagonal braces on the nave piers.
    for x,y,z in TIDE_LAMPS:
        yield x-.283,x+.283,z-.285,z+.285,y-.46,y+1.21
    for x in (12.66,15.34):yield x-.26,x+.26,-539.21,-538.37,81.96,86.95
    for x in (11.,17.):yield x-.574,x+.574,-495.31,-493.8,48.,84.4
    for x in (6.63,21.37):yield x-1.17,x+1.17,-510.48,-508.14,47.,80.82
    yield 7.56,9.54,-535.01,-532.99,47.,72.29
    for x in (11.77,16.23):yield x-.656,x+.656,-539.58,-538.831,82.,84.2
    for x,z,h,w in ((5.,-534.,65.8,1.89),(5.,-514.,73.8,1.67),
                    (23.,-534.,81.8,1.92),(23.,-514.,73.8,1.67),
                    (14.,-495.,73.8,1.86),(14.,-526.8,73.8,1.6),
                    (14.,-514.,73.8,1.87)):
        yield x-w,x+w,z-w,z+w,45.,h
    # A plinth on each approach is low enough to see over, the mechanisms
    # themselves have separate collision at the back edge of the platforms.
    yield 13.42,14.58,-494.5,-493.81,73.96,76.1
    yield 13.32,14.68,-528.3,-527.22,73.96,75.25
    yield 13.39,14.61,-539.33,-538.37,81.96,84.71
    # The pull handle is below knee level. Keep the camera free over it.
    for x in (20.78,25.22):
        yield (x-.343,x+.343,-518.16,-517.12,54.,82.44)

def tide_camera_bounds():
    # An elevated deck is not a wall for the player on top of it.
    for x,y in ((5.,63.33),(23.,71.32)):
        for i in range(-8,9):
            base=y-2.07+3.83*math.sqrt(max(0.,1.-(i/8.43)**2))
            yield x-1.48,x+1.48,-524.522+i,-523.478+i,base-.11,base+.71
    for a,b,c,d,y in TIDE_LANDS:yield a,b,c,d,y-.56,y-.08
    for a,b,w,n in TIDE_FLIGHTS:
        for k in range(0,n,2):
            p=[v+(q-v)*k/n for v,q in zip(a,b)]
            t=[v+(q-v)*(k+2)/n for v,q in zip(a,b)]
            dx=w if p[0]==t[0] else .0
            dz=w if p[2]==t[2] else .0
            yield (min(p[0],t[0])-dx,max(p[0],t[0])+dx,
                   min(p[2],t[2])-dz,max(p[2],t[2])+dz,p[1]-.57,t[1]-.091)

def _tide_smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)

class TideHall:
    """Ephemeral movement is rewound at a fire, never the rewards."""
    def __init__(self):
        self.marks=0
        self.reset()

    def reset(self):
        self.angle=self.hoist=self.ring=0.
        self.gate=float(bool(self.marks&NORTH_CHAIN))
        self.sway=self.brake=self.lockout=self.bruise=0.
        self.show=0.
        self.visiting=False

    @property
    def swing(self):
        return math.sin(self.sway)*1.065

    def pendulum(self,u=1.):
        # Arm length measured to the centre of the cast bronze weight.
        a=self.swing
        return (14.+5.47*u*math.sin(a),80.24-5.47*u*math.cos(a),-501.)

    def occluders(self):
        # Keep the near plane outside the links and the weight. Trace the
        # angled arm in small sections so an open lane remains on each side.
        for k in range(12):
            x,y,z=self.pendulum((k+.5)/12.)
            w=.394
            yield x-w,x+w,z-.199,z+.199,y-w,y+w
        x,y,z=self.pendulum()
        yield x-.79,x+.79,z-.79,z+.79,y-.92,y+.92
        y=74.52+5.55*_tide_smooth(self.gate)
        yield 20.82,25.18,-517.89,-517.27,y-.26,y+4.643
        h=66.+self.hoist
        yield 2.958,7.042,-536.042,-531.958,h-.294,h-.046
        # The fore and aft ends must not clip the eye during an underside view.
        for k in (-5.8,-3.6,-1.3,1.3,3.6,5.8):
            a=14.+k*math.cos(self.angle)
            b=-514.+k*math.sin(self.angle)
            yield a-1.31,a+1.31,b-1.31,b+1.31,73.35,73.973

    def walls(self):
        if self.gate<.644:yield (20.83,25.17,-517.8,-517.48,73.,78.)
        # The two side walls prevent skipping the locked gate on the stairs.
        if self.gate<.644:
            for x in (20.86,25.14):
                yield (x-.15,x+.15,-520.,-514.74,73.,78.7)

    def on_stone(self,g):
        if not tide_near(g.x,g.z):return False
        return abs(g.y-tide_floor(g.x,g.z,g.y+.18,self.angle,self.hoist))<.15

    def refresh(self,g):
        if not tide_near(g.x,g.z):return
        if g.at(*TIDE_CENTRE,1.97):
            g.prompt,g.focus=(55 if self.angle<.7 else 56),370
        elif g.at(*TIDE_HANDLE,2.01) and not self.marks&NORTH_CHAIN:
            g.prompt,g.focus=57,371
        elif g.at(*TIDE_RELIC,1.91) and not self.marks&SOUTH_CHIME:
            g.prompt,g.focus=58,372
        elif (self.marks&NORTH_CHAIN and not self.marks&OPEN_CHOIR
              and g.at(*TIDE_GONG,2.37)):
            g.prompt,g.focus=59,373
        elif self.marks&OPEN_CHOIR and abs(g.z+534.)<=1.84:
            if abs(g.y-82.)<.23 and 3.25<=g.x<=8.78:
                g.prompt,g.focus=(60 if self.hoist>15.94 else 62),374
            elif abs(g.y-66.)<.23 and abs(g.x-5.)<1.84:
                g.prompt,g.focus=(61 if self.hoist<.06 else 62),375
        if g.focus is None and not self.marks&NORTH_CHAIN and g.at(23.,74.,-516.,2.11):
            g.prompt,g.focus=63,376

    def interact(self,g,i):
        if i==370:
            # Lock to the deck before starts. Keep the passenger's local
            # horizontal offset and facing all the way through the quarter turn.
            dest=1 if self.angle<.7 else 0
            g.move_to(TIDE_CENTRE,'capstan',1.83,dest)
            g.motion[6]=(self.angle,g.heading)
            g._cue('gear',-1,'note0')
        elif i==371 and not self.marks&NORTH_CHAIN:
            self.marks|=NORTH_CHAIN
            g.tip(63,'note1',3.34)
            g._cue('gear')
        elif i==372 and not self.marks&SOUTH_CHIME:
            self.marks|=SOUTH_CHIME
            g.charges+=1
            g.tip(64,'note2',3.04)
            g._cue('bottle')
        elif i==373 and self.marks&NORTH_CHAIN and not self.marks&OPEN_CHOIR:
            self.marks|=OPEN_CHOIR
            self.ring=5.86
            g.ashes+=3
            g.tip(65,'win',4.71)
            g._cue('ring')
        elif i in (374,375) and self.marks&OPEN_CHOIR:
            aboard=g.prompt!=62
            up=(i==375)==aboard
            g.move_to((5.,82. if up else 66.,-534.),'choir' if aboard else 'recall',3.86 if aboard else 2.5)
            g.motion[6]=self.hoist
            g._cue('gear',-1,'note0')
        else:return
        g._save_due=True
        g.refresh()

    def move(self,g,dt):
        m=g.motion
        kind,_,duration,start,target,i,source=m
        m[1]+=dt
        u=min(1.,m[1]/duration)
        if kind=='capstan':
            angle,heading=source
            old_angle=self.angle
            self.angle=angle+(i*math.pi*.5-angle)*_tide_smooth(u)
            delta=self.angle-angle
            x,z=start[0]-14.,start[2]+514.
            c,s=math.cos(delta),math.sin(delta)
            g.x,g.z=14.+x*c-z*s,-514.+x*s+z*c
            g.heading=heading-delta
            g.yaw-=self.angle-old_angle
            g.y=74.
        else:
            aboard=kind=='choir'
            approach=.19 if aboard else .0
            self.hoist=source+(target[1]-66.-source)*_tide_smooth((u-approach)/(1.-approach))
            if aboard:
                t=_tide_smooth(u/approach)
                g.x=start[0]+(target[0]-start[0])*t
                g.z=start[2]+(target[2]-start[2])*t
                g.y=66.+self.hoist
        if u>=1.:
            g.motion=None
            g.grounded=True
            g.last_floor=g.y
            g.coyote=.1
            g._cue('gear',-1,'note1')
            if kind=='recall':g.tip(56,'note1')
            if kind=='capstan':
                # The new direction is also readable from the inlaid compass.
                g.tip(66 if i else 67,'tick',2.41)

    def brake_zone(self,g):
        return abs(g.x-14.)<2.4 and -506.64<g.z< -495.6 and abs(g.y-74.)<1.37

    def step(self,g,dt,spark):
        self.gate=min(1.,self.gate+dt*.618) if self.marks&NORTH_CHAIN else 0.
        self.bruise=max(.0,self.bruise-dt)
        self.ring=max(0.,self.ring-dt)
        self.lockout=max(0.,self.lockout-dt)
        self.show=max(0.,self.show-dt)
        inside=tide_near(g.x,g.z) and g.y>62.53
        if inside and not self.visiting:self.show=3.48
        self.visiting=inside
        if spark and self.brake_zone(g) and self.lockout<=0. and g.alive:
            self.brake=3.72
            self.lockout=5.04
            self.target=math.floor(self.sway/math.pi)*math.pi+math.pi/2.
            self.start=self.sway
            g._cue('parry',-1,'note2')
            g.tip(38,'note1',1.72)
        if self.brake>0.:
            self.brake=max(0.,self.brake-dt)
            self.sway=self.start+(self.target-self.start)*_tide_smooth((3.72-self.brake)/.36)
        else:self.sway=(self.sway+dt*2.08)%math.tau
        if not inside or not self.brake_zone(g) or g.motion or not g.alive:return
        x,y,z=self.pendulum()
        if (not self.brake and self.bruise<=0. and math.hypot(g.x-x,g.z+501.)<1.17
                and g.y-.66<y<g.y+2.3 and g.invulnerable<=0.):
            self.bruise=1.13
            g.bell_hits+=1
            g._burn(28,'hammer')
            g.tip(37,'miss',1.4)

    def cue(self,g):
        if not -27.<g.x<35. or not -544.<g.z< -488.:return 0
        if g.y<62.35:
            if g.x<1. and abs(g.z+534.)<6.:return 51
            return 0
        if g.focus==370:
            if self.angle>.7:return 0 if self.marks&NORTH_CHAIN else 53
            if self.marks&NORTH_CHAIN and not self.marks&OPEN_CHOIR:return 59
            return 52
        if g.focus in (372,373,374,375):return 0
        if g.focus==371:return 0
        if self.brake_zone(g):return 54 if self.brake else 29 if self.lockout else 53
        if abs(g.x-14.)<2.6 and -529.<g.z< -518.:
            if g.z< -523. or not self.marks&SOUTH_CHIME:return 55
            return 0
        if self.marks&NORTH_CHAIN and g.z> -501. and g.y>73.7:return 60
        if g.focus==376:return 56
        if g.y>81.:
            if self.marks&OPEN_CHOIR:return 57
            if g.x>8. and g.z< -531.:return 71
        if g.x<8.21 and g.y<75. and not self.marks&OPEN_CHOIR:return 58
        if g.x>19.49 and g.y>73. and not self.marks&OPEN_CHOIR:return 59 if self.marks&NORTH_CHAIN else 56
        return 0


def show_tidehall(g,d,set_pose):
    """The deep nave is visible through the arches from the very first frame."""
    v=g.chapel
    active=bool(v.marks&OPEN_CHOIR)
    d[556,0]=v.marks,v.angle,v.brake,v.show
    d[556,1]=*TIDE_CENTRE,float(v.visiting)
    d[556,2]=v.lockout,v.hoist,v.gate,v.ring
    set_pose(54,TIDE_CENTRE,_cy(-v.angle))
    set_pose(55,TIDE_CENTRE,_cy(3.*v.angle))
    set_pose(56,TIDE_PIVOT,_cz(v.swing))
    set_pose(57,np.asarray(TIDE_EXIT)+(0.,5.55*_cease(v.gate),0.))
    set_pose(58,(5.,66.+v.hoist,-534.))
    for k,(x,z) in enumerate(TIDE_STOPS):
        set_pose(59+k,(x+(5.-x)*.169,66.+v.hoist+.063,z),np.diag((1.,21.719-v.hoist,1.)))
    set_pose(63,(5.,87.8,-534.),_cz(v.hoist/.58))
    set_pose(64,(14.,75.,-494.21),_cz(5.36*_cease(v.gate)))
    if not v.marks&SOUTH_CHIME:
        set_pose(65,(14.,75.56+.071*math.sin(g.clock*2.4),-527.81),_cy(g.clock*.9))
    if v.marks&NORTH_CHAIN:set_pose(66,(14.,75.,-494.21))
    if active:set_pose(67,(14.,83.43,-538.85),_cz(.43*g.clock))
    # Two axes, a damped clapper, and an astrolabe with a cut-out moon.
    t=5.86-v.ring
    a=(v.ring/5.86)**1.5
    yoke=_cz(.32*math.sin(4.1*t)*a)
    set_pose(68,TIDE_BELL,yoke)
    set_pose(69,np.asarray(TIDE_BELL)+yoke@np.array((.0,-6.38,.0)),
             yoke@_cz(-.71*math.sin(6.28*t)*a))
    set_pose(70,(14.,115.,-511.6),_cy(-.093)@_cz(.036*g.clock+(.732*_cease(t/2.31) if active else .0)))
    if active:set_pose(71,(14.,115.,-511.6),_cy(-.093)@_cz(.036*g.clock+.732*_cease(t/2.31)))
    if v.brake>0.:set_pose(72,TIDE_PIVOT,_cz(v.swing))
    set_pose(73,(14.,74.,-514.),_cy(-v.angle))
    if v.marks&NORTH_CHAIN:set_pose(74,(23.,76.52+5.55*_cease(v.gate),-517.64))

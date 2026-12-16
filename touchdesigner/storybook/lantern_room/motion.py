"""Matrices are shared by the live GPU palette and the glTF preview animation."""
import math
import numpy as np
if 'GROUPS' not in globals():
    if __package__:
        from .model import GROUPS,turns
    else:
        from model import GROUPS,turns

def room_pose(game,scenery=True):
    ident=np.eye(3)
    both=np.zeros((len(GROUPS),3,4),dtype='f')
    both[:,:,:3]=ident
    def place(name,d=(0,0,0),pivot=(0,0,0),r=ident):
        p=np.asarray(pivot,dtype=float)
        sub=both[GROUPS.index(name)]
        sub[:,:3]=r
        sub[:,3]=p-r@p+d
        return sub
    def ease(t):
        t=min(1.,max(0.,t))
        return t*t*(3-2*t)
    def vec(a):return np.asarray(a,dtype=float)
    def length(a):return math.sqrt(float(a@a))
    def direction(a):return a/max(.000001,length(a))
    def rotate_between(a,b):
        a,b=direction(a),direction(b)
        x,y,z=np.cross(a,b)
        k=np.array(((0,-z,y),(z,0,-x),(-y,x,0)))
        return ident+k+(k@k)/max(.0001,1.+a@b)
    def arm(side,s,e,w,target):
        # The elbow lies on the intersection of the two spheres of reach.
        # Project the resting elbow onto the bend plane to keep the pole stable.
        s,e,w=map(vec,(s,e,w))
        shift=vec((0,0,57.*drop if side=='L' else 0.))
        delta=target-s-shift
        l=length(delta)
        u=direction(delta)
        upper=length(e-s)
        offset=(upper**2-length(w-e)**2+l*l)/(2*l)
        radius=math.sqrt(max(0.,upper**2-offset**2))
        v=direction((e-s)-u*((e-s)@u))
        joint=s+offset*u+radius*v
        place('arm'+side,shift,s,rotate_between(e-s,joint-s))
        place('fore'+side,shift+joint-e,e,rotate_between(w-e,target-joint-shift))

    t=game.clock
    sin,cos=math.sin,math.cos
    rise=game.tray-478.
    breath=sin(t*1.8)
    phase=game.phase
    if scenery:
        place('fire',(0,0,0),(117,606,-230),np.diag((1.,1+.125*sin(9*t)+.073*cos(19*t),1.)))
    place('body',(0,0,0),(402,631,-251),np.diag((1.+.004*breath,1.+.008*breath,1.)))
    turn=.154*math.tanh((game.x-550)/360)+.021*sin(1.6*t)
    bow=.042*cos(t*1.44)+.08*math.tanh((game.y-390)/180)
    h=place('head',(0,-3.1*breath,0),(440,273,-230),turns((bow,turn,.023*sin(t*1.42))))
    def inherit(key,origin,rot):
        p=vec(origin)
        sub=both[GROUPS.index(key)]
        sub[:,:3]=h[:,:3]@rot
        sub[:,3]=h[:,3]+h[:,:3]@(p-rot@p)
    inherit('beard',(450,256,-190),turns((.026*sin(2.3*t),0,.037*cos(2.1*t))))
    blink=1.-.948*ease(1-abs((t+.71)%4.27-1.38)/.114)
    inherit('eyes',(474,224,-197),np.diag((1.,blink,1.)))
    # Ring and fist travel together. Wind down the pendulum during shadow aim.
    drop=ease((game.lamp_y-245.)/90.)*ease((game.lamp_x-302.)/53.) if phase>=6 else 0.
    off=vec((game.lamp_x-302,game.lamp_y-300,170.*drop))
    swing=(.049 if phase<5 else .008)*sin(t*2.6)
    place('lantern',off,(301,192,-28),turns((.024*cos(t*2.6),0,swing)))
    place('fist',off)
    arm('L',(285,334,-234),(185,342,-155),(206,190,-65),vec((206,190,-65))+off)
    lift=vec((0,rise,0))
    place('palm',lift)
    arm('R',(537,345,-235),(512,557,-177),(594,555,-60),vec((594,555,-60))+lift)
    place('tray',lift)
    ring=math.exp(-4.*game.hold)*sin(game.hold*32) if phase==3 else 0.
    place('bell',lift+(0,3.*ring,0),(685,477,-35),turns((0,0,.21*ring)))
    for i,travel in enumerate((170.,132.,69.)):
        u=(game.drawer-.135*i)/.72
        f=ease(u/.93)+.028*sin(math.pi*min(1.,max(0.,(u-.69)/.31)))
        place('drawer'+str(i),(travel*(1-f),0,-12.*(1-f)))
    place('pin',(25*ease(game.drawer*4),-32*ease(game.drawer*5),0),(185,600,91),turns((0,0,-.42*ease(game.drawer*4))))
    for i in range(2):
        if not game.planks.mask&(1<<i):
            key='plank'+str(i)
            if getattr(game.planks,'active',False):
                # Register the solid board at the same screen midpoint as the fingers.
                px,py=game.planks.pos[i]
                x=483.5+91*i
                z=226. if i==game.planks.held else 179.
                place(key,(px-x,py-488.-.15*z,z),(x,488,0),turns((0,0,game.planks.angle[i])))
            else:
                both[GROUPS.index(key)]=0.
    push=ease((game.lamp_x-302.)/53.)
    place('wedge',(-18.*push,14.*push,0))
    place('drum',(0,0,0),(990,391,-50),turns((rise*.061+game.grab*4.8+game.drawer*2.,0,0)))
    if not scenery:
        return both
    place('boltLow',(-27.*ease((game.lamp_y-210.)/80.) if phase>=6 else 0.,0,0))
    place('boltHigh',(0,19.*game.grab,0))
    for name,sign in [('doorL',-1),('doorR',1)]:
        place(name,(sign*47.*ease((game.grab-.47)/.53),0,0))
    return both

"""Bookbinder: model-space skeletal pose palette for the TD GLSL MAT.
Axes: Y up, Z toward the player. Each matrix maps bone-local to model space.
"""
from math import sin, cos, pi, sqrt
import numpy as np


def vec(x,y,z):
    return np.array((x,y,z),dtype=float)


def yaw(a):
    c,s=cos(a),sin(a)
    return np.array(((c,0,s),(0,1,0),(-s,0,c)))


def roll(a):
    c,s=cos(a),sin(a)
    return np.array(((c,-s,0),(s,c,0),(0,0,1)))


def pitch(a):
    c,s=cos(a),sin(a)
    return np.array(((1,0,0),(0,c,-s),(0,s,c)))


def norm(v):
    return v/max(1e-6,sqrt(v@v))


def blend(a,b,t):
    return a+(b-a)*t


def pose(data):
    (time,phase,run,face),(air,rise,land,lean),(look,crouch,push,fear),\
        (gx,gy,reach,tug),(slash,direction,wake,cast),(scene,joy,bounce,hurt),\
        (trail,dash,drag,stop)=data
    bones=np.zeros((37,3,4),dtype='f')
    identity=np.eye(3)
    def place(i,o,m=identity):
        bones[i,:,:3]=m
        bones[i,:,3]=o
    def link(i,a,b):
        y=b-a
        x=norm(vec(y[1],-y[0],0))
        if x@x<.5:x=vec(1,0,0)
        z=norm(np.cross(x,y))
        place(i,a,np.column_stack((x,y,z)))
    def chain(i,a,b,guide,span):
        axis=norm(b-a)
        offset=norm(guide-axis*(guide@axis))
        mid=(a+b)*.5+offset*sqrt(max(1.,span*span-.25*((a-b)@(a-b))))
        link(i,a,mid)
        link(i+1,mid,b)
    def smooth(v):
        v=min(1.,max(0.,v))
        return v*v*(3.-2.*v)
    drive=run*(1.-air)
    swing=sin(phase)
    squash=sin(pi*land)+1.55*crouch
    breath=sin(3.6*time)*(1.-run)
    attack=smooth(slash/.27)*(1.-smooth((slash-.62)/.38))
    arc=1.25-2.01*smooth((slash-.10)/.70)+direction*1.44
    toss=sin(pi*cast)
    heading=face*(.81+.24*run+.16*push)
    base=yaw(heading)
    hip=vec(-face*stop*5,40-11*squash+4*abs(swing)*drive-6*dash+bounce,0)
    place(0,hip,base)
    spine=roll(-face*(lean+.20*attack+.26*crouch-.16*hurt))
    torso=spine@yaw(heading+.14*swing*drive)
    torso[:,1]*=1+.038*breath-.065*squash
    place(1,hip,torso)
    neck=hip+torso@vec(0,47,0)
    head=neck+spine@vec(3*face,37-2*dash-2*squash,2)
    rotation=roll(-face*(lean*.41+.048*drive*swing+.12*fear-.08*joy))@yaw(face*(.56+.22*run+.24*reach))@pitch(-.10*look-.08*rise-.06*joy+.06*crouch)
    if scene==3:
        rotation*=1.105
        head[1]+=3
    place(2,head,rotation)
    blink=1.-.965*max(0.,1.-abs((time+.88)%3.57-.12)/.104)
    for i,d in ((3,-1),(4,1)):
        place(i,head+rotation@vec(18*d,1,37),rotation@yaw(d*.33)@np.diag([1.,blink*(1.+.12*fear-.18*joy),1.]))
    target=vec(gx*face,-gy+bounce,27)
    wrist=neck
    for i,d in ((5,-1),(11,1)):
        # Two-link knees track the planted ankle. The heel rolls up in recovery.
        root=hip+base@vec(d*12,2,0)
        f=swing*d
        recovery=max(0.,cos(phase)*d)
        extent=43 if scene==0 else 33
        step=blend(np.arcsin(f)*2/pi,f,smooth(recovery/.52))
        ankle=vec(face*step*extent*drive,11+recovery*drive*22+bounce,0)+base@vec(d*15,0,d*(6+attack*13+crouch*8)*(1-drive))
        ankle=blend(ankle,vec((d*25-6)*face,17+max(0.,d*rise)*19+bounce,-d*10),air)
        ankle=blend(ankle,vec((d*32-10)*face,20+d*6+bounce,-d*10),dash)
        chain(i,root,ankle,base@vec(d*.32,0,1),19)
        place(i+2,ankle,base@yaw(d*.14)@pitch(.48*recovery*drive-.28*f*drive+.35*dash+.22*air))
        shoulder=hip+torso@vec(22*d,34,0)
        near=(1-d*face)*.5
        away=shoulder+vec(face*(18-19*drive*swing*d),-22+10*abs(swing)*drive,7)
        away=blend(away,shoulder+vec(29*face,15*rise,5),air)
        away=blend(away,shoulder+vec(-29*face,-15,3),dash)
        if scene==2:away=blend(away,vec(face*(44+swing*run*6),72-breath,20),.90)
        away=blend(away,target,reach)
        away=blend(away,shoulder+vec(50*face,20,36),toss)
        away=blend(away,shoulder+vec(face*48*cos(arc),48*sin(arc),60),attack)
        # Slip the book onto the hip when both paws are needed.
        book=hip+vec(-face*(24+6*run+7*push),14-3*drive*swing,31)
        grip=book+vec(-4*face,4,13)
        grip=blend(grip,target+vec(-7*face,-12,8),push)
        paw=blend(away,grip,near)
        chain(i+3,shoulder,paw,vec(-face*.6,-1,.32),22)
        place(i+5,paw)
        wrist=paw if (d==1)==(face>=0.) else wrist
    place(17,book,roll(face*(.31+.12*drive*swing+.22*dash))@yaw(-.22*face))
    if .001<slash<.999:
        place(18,wrist+vec(0,0,6),roll(face*(arc-pi/2))*.99*smooth(slash/.16)*smooth((1.-slash)/.17))
    if scene==2:place(19,blend(wrist,hip+vec(-face*32,34,45),push))
    # Each station inherits the preceding one. Apply inverse bind translation.
    for start,n,step in ((20,10,13),(31,5,17)):
        pos=hip+vec(-10*trail,0,-16) if start==20 else neck+vec(-19*trail,0,-19)
        for k in range(n+1):
            u=k/n
            if start==20:
                bend=1.90-2.60*u+.49*drag*u+.21*sin(time*3.-3*u)+.18*drive*cos(phase-3*u)
                orient=yaw(-1.57*(1.-trail))@roll(bend)
            else:
                bend=1.95-.32*drag+.38*sin(6*time-.93*k)+.12*rise
                orient=yaw(-1.57*(1.-trail))@roll(bend)
            place(start+k,pos-orient[:,1]*(k*step),orient)
            pos=pos+orient[:,1]*step
    return bones

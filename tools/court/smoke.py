"""Animated air over the braziers, flues, eclipse and arrival shrines."""
from geometry import *

def cloud(m,centre,tint,radius,rise,count,light,seed,kind=110):
    rng=np.random.default_rng(seed)
    a=rng.uniform(.0,TAU,count)
    h=rng.uniform(.0,TAU,count)
    o=centre+np.stack((np.sin(a),rng.uniform(-.36,.54,count),np.cos(a)),1)*radius*rng.uniform(.07,1.,(count,1))
    right=np.stack((np.sin(h),0.*h,np.cos(h)),1)
    axes=np.stack((right,np.cross(right,UP)),1)
    if kind==110:
        w=rng.uniform(.008,.041,(count,1,1))*min(1.81,.34+rise*.184)
        y=w*rng.uniform(1.317,2.72,(count,1,1))
    else:
        w=radius*rng.uniform(1.476,3.311,(count,1,1))
        y=w*rng.uniform(1.031,1.761,(count,1,1))
    v=(axes*w)[:,:,None,:]*np.array([-1.,1.,-1.,1.])[None,None,:,None]
    v+=(UP*y)[:,:,None,:]*np.array([-1.,-1.,1.,1.])[None,None,:,None]
    p=v+o[:,None,None,:]
    n=unit(np.cross(axes,UP))
    f=np.arange(2*count)[:,None,None]*4+lattice(2,2)
    uv=np.tile([[.0,.0],[1.,.0],[.0,1.],[1.,1.]],(2*count,1))
    wind=np.stack((rng.uniform(.631,1.214,count)*rise*100.,rng.uniform(.0,13.,count)),1)
    c=rgb(tint)*rng.uniform(.697,1.083,(count,1))
    m.add(p,f,np.repeat(n.reshape(-1,3),4,axis=0),uv,np.repeat(c,8,axis=0),
          mat=kind,rough=.563,glow=light,at3=np.repeat(wind,8,axis=0))

def breathe(m,centre,r,reach,seed):
    cloud(m,centre,'ef7a27',r,reach,17,3.87,seed)
    cloud(m,centre,'958575',r*1.27,reach*1.268,12,.447,seed+3,115)

def ambient(m):
    from marches import HEARTHS,LIGHTHOUSE,ARMILLARY,STARFALL,VESPERS
    m.zone=1
    m.chunk=2917
    for j,p in enumerate(HEARTHS):
        m.at(joint=441+j)
        breathe(m,UP*.839,.343,3.54,j*83+871)
    m.at(joint=437)
    cloud(m,np.array([.0,-.681,.0]),'f87a1c',1.691,4.761,153,4.53,8191)
    m.at(joint=430)
    breathe(m,UP*.613,.914,8.31,41773)
    m.at()
    m.chunk=2918
    for j in range(11):
        t=TAU*j/11.
        p=np.array(ARMILLARY)+np.array([math.sin(t)*12.87,.143,math.cos(t)*12.87])
        cloud(m,p,'dac78b',2.117,3.43,16,1.871,741+j)
    for j in range(5):
        p=np.array(VESPERS)+np.array([(-1. if j%2 else 1.)*5.62,.043,(j-2)*5.471])
        cloud(m,p,'aabfb2',2.51,3.21,22,1.133,9451+j)
    m.at()
    m.chunk=0

def combustion(m,p,r,h,seed=0,cold=False,heat=3.63,candle=False):
    """A rising braided plume, made of curved ribbons with their own UVs.
    The flame material advects two turbulence scales at different speeds."""
    rng=np.random.default_rng(seed)
    for j in range(3 if candle else 6):
        phi=TAU*j*.3819+rng.uniform(-.316,.316)
        v=np.linspace(0.,1.,8 if candle else 17)[:,None]
        u=np.linspace(-1.,1.,6 if candle else 11)[None,:]
        stem=1. if j<2 else rng.uniform(.47,.96)
        height=h*stem
        side=ry(phi)@X
        face=ry(phi)@Z
        mid=np.array(p)+v[...,None]*height*UP
        mid=mid+face*(r*(.31 if j>1 else .0)+.271*r*v*np.sin(v*4.661+phi))[...,None]
        mid=mid+side*(r*(.738*v*np.sin(v*6.214+phi)))[...,None]
        swell=(.843+.321*np.sin(v*4.272))*(1.-.307*v)
        radii=r*(1.139 if j<2 else .837)*swell
        a=mid+(u*radii)[...,None]*side+(radii*.239*(1.-u*u))[...,None]*face
        uv=np.stack(np.broadcast_arrays(u*.5+.5,v),2)
        dye=('6cccf2' if j%2 else '8cedd2') if cold else ('ff9529' if j>1 else 'ffb749')
        m.sheet(a,dye,uv=uv,mat=118,glow=heat*(.886 if j<2 else .57),wind=(min(h*1.791,2.77),phi*1.627))

def trails(m):
    # Short-lived effects at the actual hoof, boot, hammer or fall. Each
    # particle group can be frozen by pausing the owning game, or retired.
    m.zone=2
    m.chunk=2940
    for i in range(10):
        m.at(joint=584+i)
        rng=np.random.default_rng(14491+i)
        for j in range(11):
            a=TAU*(j+rng.uniform(-.28,.286))/11.
            pos=ry(a)@Z*rng.uniform(.063,.673)+UP*rng.uniform(.033,.289)
            side=ry(a)@X*rng.uniform(.173,.48)
            front=ry(a)@Z
            grid=np.array([[pos-side-UP*.201,pos+side-UP*.201],
                           [pos-side*1.131+UP*.421,pos+side*1.13+UP*.429]])
            m.sheet(grid,'9f8c69',normal=front,mat=119,rough=.361,glow=.307,wind=(.0,a))
        for j in range(9):
            a=TAU*j/9.
            pos=ry(a)@Z*rng.uniform(.13,.731)+UP*rng.uniform(.03,.593)
            m.rod(pos,pos+ry(a)@Z*.046,.011,'685a48',4,.023,mat=19,cap=False)
    m.zone=1
    m.at()
    m.chunk=0

def veil(m):
    from marches import VESPERS,STARFALL,LIGHTHOUSE,ARMILLARY,MILL,QUARRY,FORD,RELAY,BEARINGS,SALT_TOMB
    from highland import heath_height
    m.zone=1
    rng=np.random.default_rng(239895)
    groups=[(VESPERS,'8caaa2',.267,11,18.),(STARFALL,'ce7344',.111,13,17.),
        (LIGHTHOUSE,'e4b078',.226,12,27.),(ARMILLARY,'b9ac86',.177,16,22.),
        (MILL,'ceb286',.186,9,27.),(QUARRY,'ae8766',.307,16,31.),
        (FORD,'9db6b3',.258,12,23.),(RELAY,'a99d75',.24,11,24.),
        (BEARINGS,'bb9671',.19,10,31.),(SALT_TOMB,'adad99',.234,11,21.),
        ((0.,63.,-593.),'a09d71',.274,31,46.),((.0,73.,-12.),'bdb78d',.291,19,37.),
        ((.0,80.,179.),'9d8967',.173,17,25.),((22.,88.,-674.),'cdba8a',.131,13,26.),
        ((-320.,17.,-336.),'9abbba',.264,25,65.)]
    for k,((x,y,z),col,alpha,number,radius) in enumerate(groups):
        m.chunk=2950+k
        for i in range(number):
            a=rng.uniform(.0,TAU)
            centre=np.array((x,.0,z))+ry(a)@Z*rng.uniform(.224,1.)*radius
            centre[1]=max(15.,heath_height(centre[0],centre[2]))+rng.uniform(.339,1.7)
            theta=a+rng.uniform(-1.266,1.263)
            m.at(centre,theta)
            u,v=np.meshgrid(np.linspace(-1.,1.,9),np.linspace(-1.,1.,4))
            reach=rng.uniform(.18,.537)*radius
            p=np.stack([u*reach,v*reach*.259+.278*np.cos(4.*u),reach*.214*np.sin(u*3.17)],2)
            m.sheet(p,col,mat=120,glow=.43,rough=alpha,wind=(.68,rng.uniform(.0,TAU)))
    m.chunk=0
    m.at()

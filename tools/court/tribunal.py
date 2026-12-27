"""Physical surrounds at the three thresholds. Beyond the old road, one
machine is successively worn as a crown, broken into an orbit and melted.
"""
from vestments import *
from highland import court_floor
from marches import STARFALL
from smoke import cloud,combustion
from sanctuary import fire

def coronet(m,k):
    """Scorched, pierced, two-sided order of the feather above a closed gate."""
    for r,t,dye in ((2.11,.137,COAL),(2.012,.064,INLAY),(1.89,.048,TARNISH),
                    (1.672,.041,WARM),(1.527,.081,COAL),(1.479,.031,IVORY)):
        m.torus((.0,.0,.0),r,t,dye,FACE,n=86,k=6,**(INNER if dye==IVORY else RIM))
    for i in range(37):
        theta=i*TAU/37.
        u=rz(theta)
        v=u@UP
        s=1. if i<19 else -1.
        if i not in (6,7,12,13,16,21,23,29,30):
            h=(1.354+.647*math.cos(theta)+.37*math.sin(41.17*theta))*(.63 if i%2 else 1.)
            with socket(m,v*2.01,u@ry(.043*s)):
                m.rod((.0,.0,.0),(.0,h,.0),.14,WARM,5,.004,**RIM)
                m.rod((.0,.0,-.119),(.0,.874*h,-.016),.017,IVORY,5,.006,**INNER)
        m.rod(v*1.527,v*2.067,.033,INLAY,7,**WIRE)
        m.ball(v*1.799,(.07,.064,.09),GOLD if i%4 else IVORY,9,**INNER)
    # A blade broken at the throat hangs upside down in the open centre.
    m.rod((.0,1.91,.0),(.0,-1.37,.0),.054,IVORY,6,.017,**WIRE)
    for s in (-1.,1.):
        m.path([(s*1.67,.21,.0),(s*.946,.179,-.146),
                (s*.41,-.143,-.211),(.0,-1.323,.0)],
               [.133,.081,.094,.015],WARM,7,**WIRE)
        quill(m,1.418,s*.574,.241,s*.37,'98764b',.462,.12,True)
    iris(m,(.0,.04,-.29),.637,8,True,False)


def crown_path(m,k):
    # Tufts are still visible in the broad missing sections. Each tile
    # follows all four sampled ground heights. Preserve the actual shore
    # heights and keep the central fighting lane clear of raised fittings.
    rng=np.random.default_rng(359)
    m.chunk=871
    m.at()
    courses=[]
    tints=[]
    x0,z0=.0,188.052
    for r,width,count in ((1.51,.57,14),(2.17,.437,19),(4.49,.531,34),
                          (5.022,.393,41),(6.631,.686,48),(7.362,.573,53)):
        for j in range(count):
            a=TAU*(j+.5)/count+.031*r
            d=.477*TAU/count
            if rng.random()<.118 or r>5. and (abs(math.sin(a))<.216 or .7<math.sin(a)<.942):continue
            corners=[]
            for t,u in ((a+d,r),(a+d,r+width),(a-d,r+width),(a-d,r)):
                x=x0+math.sin(t)*u
                z=z0+math.cos(t)*u
                y=court_floor(x,z)
                corners.append((x,y+.032+rng.uniform(-.008,.006),z))
            p=np.array(corners)
            # Upward winding is expressed in X,Z rather than image space.
            if np.cross(p[1]-p[0],p[2]-p[0])[1]>0:p=p[::-1]
            c=p.mean(0)
            top=c+(p-c)*.934
            courses.append([p-UP*.174,p-UP*.031,top])
            tint=rgb(('68625b','8b8779','665d55','858279')[j%4])*rng.uniform(.87,1.08)
            tints.append(np.array([tint*.69,tint*.833,tint])[:,None,:])
            if j%4==0:
                m.dress([c-UP*.006],(.117,.071,.117),WARM,[ry(.77-a)],cut=.016,**RIM)
    flagstones(m,courses,tints,2,1.132,rough=.809,depth=.883)
    for s in (-1,1):
        for j in range(7):
            a=math.pi*(j+.217)/7
            x=s*math.sin(a)*6.97
            z=z0+6.97*math.cos(a)
            y=court_floor(x,z)
            with socket(m,(x,y+.043,z),ry(a*s)):
                m.dress([(.0,.0,.0)],(.224,.035,.33),BLUE,[ry(.587)],cut=.01,**SHELL)
                m.box((.0,.014,.0),(.103,.014,.216),GOLD,ry(.587),**RIM)


def nave(m,k):
    m.zone=1
    m.at()
    crown_path(m,k)
    for side in (-1.,1.):
        m.chunk=872+int(side>0.)
        x=side*7.681
        z=194.532
        # Both corners have a full reverse side. The return hugs the wall,
        # leaving the moulding, ash cache and secret stair unobstructed.
        m.at((x,79.61,z),ry(PI+.523*side))
        pillar(m,.0,-9.,.0,1.341,10.171,'817c72',False)
        sill(m,(.0,1.473,.0),3.291,.762,3.036)
        votary(m,k['haven'],(.0,1.827,.0),.0,side,2.021,side<0.)
        for sign in (-1.,1.):
            pillar(m,sign*2.046,-6.,-.64,.497,14.3,MARBLE,True)
            needle(m,sign*2.046,8.016,-.64,.597,3.81,BLUE)
            m.rod((sign*2.04,7.34,-.711),(sign*2.04,7.34,.462),.074,WARM,9,**RIM)
            rag(m,sign*2.046,7.34,.416,1.137,5.66,sign,'66302d')
            for n in range(3):
                staff(m,(sign*(1.119+.121*n),1.831,.541+.281*n),-sign*(.13+.219*n),
                      -.31+.38*n,1.214+.64*n,n==1)
        arch(m,.0,8.081,-.641,1.968,3.389,.631,1.31,STONE,n=15)
        pillar(m,.0,10.908,-.667,.687,2.23,STONE,False)
        needle(m,.0,12.82,-.667,1.097,5.48,TARNISH)
        for n in (-1.,1.):
            vigil(m,(n*.66,1.871,.829),int(78+side*48+n*13),5,n)
        m.lamp((.0,3.21,1.326),54.,7.42,(.408,.589,1.) if side<0. else (1.,.441,.193))
        m.at()
        # Trumpet-shaped braziers and a vented coping down each outer edge.
        for j in range(2):
            x=side*(9.66+.76*j)
            z=190.083-3.519*j
            y=court_floor(x,z)
            with socket(m,(x,y-.069,z),ry(.4*side)):
                size=.841 if j==0 else .64
                with socket(m,(0.,.0,.0),s=size):
                    bronze(m,k,'urn','837055',.71,1.92)
                    m.torus(UP*1.831,.773,.064,GOLD,n=26,**WIRE)
                    m.torus(UP*.974,.322,.021,GOLD,n=21,**RIM)
                    fire(m,.0,1.71,.0,1.19,cold=side<0.,seed=int(side*15+j+17))
                    m.lamp((0.,2.14,.0),43.,6.7,(.187,.592,1.) if side<0. else (1.,.462,.178))
                for n in range(3):staff(m,(.717,.0,-.366+.41*n),(.171*n+.15)*side,.14,1.779+.6*n,n==1)
        # A wrought bridge over the gate carries the bearings of the sun.
        for depth in (194.999,196.149):
            path=np.array([(side*x,y,depth) for x,y in [(9.83,90.71),(7.53,90.024),
                (5.01,89.485),(3.617,88.687),(1.268,87.781),(.0,87.681)]])
            m.path(path,.172,BLUE,8,**SHELL)
            m.path(path-UP*.151,.037,INLAY,6,**RIM)
        chain(m,(side*7.84,91.104,194.86),(side*1.489,90.03,195.37),.092,1.74)
        chain(m,(side*7.84,89.278,194.86),(side*1.933,88.07,195.37),.131,2.84)
        rag(m,side*4.33,89.131,194.991,1.64,6.291,side,'69252b')
        m.rod((side*4.331,89.138,194.99),(side*4.33,89.1,196.28),.071,COAL,7,**RUST)
    m.chunk=874
    m.at()
    m.rod((.0,88.29,194.38),(.0,88.29,197.381),.313,BLUE,n=14,**SHELL)
    m.lamp((.0,88.37,193.86),152.,11.191,(1.,.544,.181))
    m.at(joint=144)
    coronet(m,k)
    m.at()
    m.chunk=0

def split_sky(m,k):
    """A meteor storm held in the mouth of the giant fossil. The ribbons
    of dust stay high enough to run behind and frame the figure from afar."""
    m.zone=1
    m.chunk=876
    rng=np.random.default_rng(1303)
    m.at(STARFALL)
    # A petrified chain of planets passes through the old fossil teeth.
    for side in (-1.,1.):
        low=np.array((side*11.82,1.116,7.77))
        high=np.array((side*6.16,14.92,13.16))
        with socket(m,(side*13.36,-1.06,12.9),ry(PI+side*.641)):
            for i in range(5):
                p=((i-2.)*1.54,.0,rng.uniform(-1.,1.))
                with socket(m,p,rz(rng.uniform(-.39,.39))):
                    h=rng.uniform(5.311,14.302)
                    m.rod((-1.,-2.,.0),(.0,h,.0),1.567,'403943',7,.04,mat=19,tile=2.32)
                    m.path([(-.719,.0,.96),(-.554,.36*h,.795),(-.12,.595*h,.617),
                            (-.326,.81*h,.269),(-.013,h,.027)],
                           [.052,.026,.054,.012,.003],AQUA,5,**INNER)
        chain(m,low,high,.181,1.07)
        chain(m,low,high+X*side*.847,.096,3.33)
        for i in range(9):
            p=low+(high-low)*i/9.
            m.rod(p,p+X*(.731*side),.326,BLUE,7,.06,**RUST)
            if i%3==2:
                m.torus(p,.537,.062,WARM,FACE,n=17,**RIM)
                with socket(m,p):
                    combustion(m,(.0,-.381,.0),.324,.834,41+i,True,2.67,True)
        # The meeting of old orange fissures and blue light under the jaw.
        for j,x in enumerate((4.242,9.187)):
            with socket(m,(x*side,.0,15.739-2.61*j),ry(PI+.229*side)):
                if j==0:
                    with socket(m,(.0,-.131,.0),s=1.27):
                        bronze(m,k,'urn','61574b',.54,1.81)
                        fire(m,.0,1.583,.0,1.581,True,341+int(side))
                        m.lamp((.0,2.461,.0),39.,8.447,(.17,.491,.89))
                else:
                    iron(m,k,2,p=(.0,.483,.0),scale=.907)
                cloud(m,UP*.595,'76ccc8',1.167,4.135,26,1.768,42+int(side)+14*j)
    # One bearing on the fixed fossil and two independent bands. Large
    # stones use the native fracture mesh, smaller particles are true shards.
    m.chunk=877
    for j in range(2):
        m.at(joint=145+j)
        for i in range(36 if j==0 else 27):
            a=TAU*(i+rng.uniform(-.29,.29))/(36 if j==0 else 27)
            axis=ry(a)
            v=axis@Z
            p=v*rng.uniform(7.413,8.69)+UP*rng.uniform(-.763,.763)
            if i%11==0:
                with socket(m,p,rx(i*1.87)@rz(j*2.31)):
                    size=rng.uniform(.454,.774)
                    iron(m,k,1+j,scale=size,dye='594333',glow=3.381)
                    for tilt in (.37,-.34):m.torus((.0,.0,.0),size*1.181,.026,INLAY,rz(tilt),n=20,**RIM)
            else:
                size=rng.uniform(.092,.412)
                m.rod(p-X*size*.58,p+axis@X*size*1.416,size,'654838',6,.113*size,mat=19,tile=.971)
                m.rod(p,p+axis@X*size*1.865,size*.191,AQUA,5,.007,**LIGHT)
            if i%4!=2:
                t=a-np.linspace(.0,rng.uniform(.067,.301),11)
                curve=p[1]*UP+(np.cos(t)[:,None]*Z+np.sin(t)[:,None]*X)*math.hypot(p[0],p[2])
                m.path(curve,np.linspace(.043,.002,len(t)),AQUA if j==0 else 'd79054',4,**INNER)
                cloud(m,p,'a7ffff' if j==0 else 'ff9938',.434,1.372,9,1.461,317+i+j*97)
    m.at()


def pulley(m,s):
    m.dress([(.0,.0,.0)],(.856,.928,.411),DARK,cut=.087,**SHELL)
    for a in (-1.,1.):
        m.rod((a*.314,.0,-.219),(a*.446,.0,.48),.074,INLAY,8,**RUST)
        m.torus((a*.31,.0,.314),.176,.053,INLAY,ry(PI*.5)@FACE,n=14,**RIM)
    m.rod((-.614,.0,.316),(.614,.0,.316),.089,COAL,10,**SHELL)
    m.rod((-.243,.0,.316),(.243,.0,.316),.291,BLUE,14,**WIRE)
    for a in (-.194,.194):
        m.torus((a,.0,.316),.299,.039,GOLD,ry(PI*.5)@FACE,18,**RIM)
    chain(m,(s*.053,-.163,.556),(s*.053,-3.014,.592),.087,fine=True)


def louvre(m,k,sign,j):
    # Furnace lintel and piping stay flush with the interior collision wall.
    m.dress([(.0,1.16,-.06)],(2.273,2.41,.21),'271c1c',cut=.09,mat=19)
    for i in range(-3,4):
        x=.294*i
        m.rod((x,.023,.121),(x,1.811+.14*math.cos(i),.121),.047,COAL,8,**RUST)
        m.rod((x,.213,.076),(x,1.727+.139*math.cos(i),.076),.033,'dc4514',7,.022,**INNER)
        if not i%2:combustion(m,np.array((x,.382,.15)),.097,.539+.142*(i%3),i+792,False,2.614,True)
    for y in (.132,.346,1.264,1.751):
        m.dress([(0.,y,.14)],(2.369,.127,.132),'502f20',cut=.021,**RUST)
        studs(m,(.0,y,.219),Z,[(n*.314,.0,.0) for n in range(-3,4)],.031)
    for a in (-1.,1.):
        m.rod((a*1.134,.0,.0),(a*1.134,3.177,.0),.137,'81432c',10,**SHELL)
        for y in (.61,1.56,2.113):m.torus((a*1.134,y,.0),.144,.031,INLAY,n=12,**WIRE)
    arch(m,.0,1.56,.038,1.014,.731,.213,.373,STONE,n=11)
    m.lamp((.0,.84,.261),4.3,3.664,(1.,.161,.039))
    cloud(m,np.array((.0,.462,.163)),'faba41',.277,1.514,8,2.8,int(sign+67+j*27))


def furnaces(m,k):
    m.zone=0
    m.chunk=879
    # Counterweights flank, but never mask, the bell. Leave the moving
    # chain and the two passages up to the original crossing unobstructed.
    for s in (-1.,1.):
        m.at((s*2.59,-32.75,-37.057))
        for a in (-1.,1.):
            u=s*.739*a
            m.rod((u,-.391,.0),(u,5.831,.0),.139,COAL,12,**RUST)
            for h in (.11,.42,1.139,2.71,3.42,4.311):
                m.torus((u,h,.0),.162,.036,'bc7736',n=17,**SHELL)
        m.dress([(.0,4.314,.0)],(1.889,.42,.81),TARNISH,cut=.051,**RUST)
        with socket(m,(.0,4.571,.0)):pulley(m,s)
        m.dress([(.0,.44,.0)],(1.136,1.273,.577),DARK,cut=.092,**RUST)
        for h in (.27,.74,1.041):
            m.dress([(.0,h,.0)],(1.211,.14,.636),WARM,cut=.021,**SHELL)
        m.lamp((.0,1.256,.928),14.72,4.84,(1.,.247,.046))
        for j,z in enumerate((-34.61,-30.9,-27.19)):
            m.at((s*5.531,-32.75,z),-s*PI*.5)
            louvre(m,k,s,j)
        m.at((s*5.41,-28.836,-31.))
        for x in (.0,-.226):
            m.rod((s*x,.211,-6.),(s*x,.211,5.91),.117,'64331b',11,**RUST)
        for z in (-5.47,-3.692,-1.713,1.741,3.714,5.47):
            m.torus((-.117*s,.212,z),.231,.032,GOLD,FACE,16,**WIRE)
        m.at(joint=147 if s<0 else 148)
        bronze(m,k,'weight','924626',.627,.71)
        for h,r in ((.0,.928),(.229,.801),(-.167,.923),(-.21,.821)):
            m.torus((.0,h,.0),r,.034,'ff6f22',n=22,k=4,**INNER)
        # Free-moving shroud and divided rollers. Sparks follow the
        # counterweight rather than remaining at its starting location.
        cloud(m,UP*(-.429),'ff7836',.419,1.826,23,3.17,881+int(s))
        m.at(joint=149 if s<0 else 150)
        cog(m,(.0,.0,.0),.799,.129,27,COAL,7)
        for r,t,c in ((.491,.069,WARM),(.677,.018,LAVA),(.601,.014,COAL)):
            m.torus((.0,.0,.069),r,t,c,FACE,32,**(LIGHT if c==LAVA else RIM))
    m.at()
    m.chunk=0


def tribunal(m,k):
    nave(m,k)
    split_sky(m,k)
    furnaces(m,k)

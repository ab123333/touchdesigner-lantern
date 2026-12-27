"""The quiet half of the tidehall. Dedicated to two keepers of the old tide.

The same pin-feather, bent wick and broken shaft turn up in the three arenas.
All details are free-standing solids, folded cloth or sculpted reliefs.
"""
from choir import *
from sanctuary import photogrammetry


def vigil(m,point,seed,n=7,side=1.,tone='ff9e39',scale=1.):
    """Individual tin cups with fallen wax, runnels, crooked wicks and tapers."""
    rng=np.random.default_rng(seed)
    with socket(m,point,s=scale):
        for j in range(n):
            p=ry(j*2.4)@Z*math.sqrt(j)*.171
            with socket(m,p,ry(rng.uniform(0.,TAU))):
                h=rng.uniform(.118,.396)*(1. if j%3 else 1.53)
                r=rng.uniform(.043,.065)
                m.rod(-.007*UP,.017*UP,r*1.52,'634634',9,**RUST)
                m.torus(UP*.016,r*1.379,.009,WARM,n=12,k=4,**WIRE)
                m.rod(.017*UP,UP*h,r,'bfac89',11,r*.953,mat=2,tile=.47,rough=.49)
                for l in range(3):
                    d=ry(2.094*l)@Z
                    t=rng.uniform(.08,h)
                    m.path([r*d*.908+UP*t,r*d+UP*(.72*h+t*.28),r*.866*d+UP*(h+.009),
                            r*.39*d+UP*(h+.003)], [.007,.012,.013,.002],'e7ccb5',4,mat=2,tile=.4)
                m.rod(UP*h,UP*(h+.058)+X*.008,.006,COAL,5,**RUST)
                if j==n-1:continue
                m.path([UP*(h+v)+Z*z*side for v,z in [(.031,.0),(.054,.0),(.091,.013),(.153,.051)]],
                       [.01,.023,.02,.001],tone,6,mat=3,glow=6.13)
                m.ball(UP*(h+.058),(.014,.026,.014),'fff4c3',6,mat=3,glow=8.76)


def quill(m,rise,reach,width,lean,material,torn=.0,glow=.0,gilt=False):
    """A folded flight feather with a hollow centre, cut shoulders and two faces."""
    a,b=np.meshgrid(np.array([-1.,-.87,-.22,.0,.23,.85,1.]),np.linspace(0.,1.,16))
    d=np.sin(PI*(b**.91))**.737
    d[-1]=0.
    torn_edge=np.maximum(0.,np.sin(39.*b+3.812*lean+4.371*a))**4
    s=width*a*(.017+d*(1.-torn*abs(a)*torn_edge))
    u=b+.078*abs(a)*d
    xx=reach*(u-.233*u*(1.-u))+s*math.cos(lean)
    yy=rise*u-s*math.sin(lean)
    zz=-width*(.45*a*a+.58*abs(a)-.41)*d+.336*width*b*b
    front=np.stack((xx,yy,zz),axis=2)
    back=front.copy()
    back[:,:,2]-=.066*width+.243*width*d*(1.-a*a)
    col=rgb(material)*(.667+.36*b+.093*np.sin(46.*b+abs(a)*.5))[...,None]
    col[:,0]=col[:,-1]=rgb(INLAY if gilt else MARBLE)*.89
    kw=WIRE if gilt else BONE
    n=unit(np.cross(np.gradient(front,axis=1),np.gradient(front,axis=0)))
    m.sheet(front,col.reshape(-1,3),(.274,1.04),normal=n,glow=glow,**kw)
    m.sheet(back,col.reshape(-1,3)*.86,(.274,1.04),normal=-n,**kw)
    for j in (0,-1):m.sheet(np.stack((front[:,j],back[:,j])),material,(.72,.027),**kw)
    m.path(front[:,3],.055*width*(1.3-b[:,0]),INLAY if gilt else FROST,n=5,glow=glow,**kw)


def votary(m,root,centre,angle,side,scale,fallen=False):
    """A stone saint, two folded wings, tall niche and a notched aureole."""
    p,f,n,uv,t,flip=photogrammetry(root,'gothic_statue')
    with socket(m,centre,ry(angle),scale):
        m.add(p,f,n,uv,'d3c8ae',t,flip,mat=12,rough=.751,depth=.83)
        for sign in (-1.,1.):
            with socket(m,(sign*.285,.876,-.294),ry(sign*.227)):
                for j in range(9):
                    bend=.421+.144*j
                    height=1.84-j*.131
                    width=.143+.017*j
                    if (j in (0,1,2) and sign==side and fallen) or j==5 and sign<0.:height*=.497
                    with socket(m,(.0,-j*.039,-.021*j),ry(-.075*sign*j)):
                        quill(m,height*math.cos(.47*bend),sign*(.53+.071*j),width,
                              sign*bend*.5,'a49c88' if j%2 else 'c1c3b9',.52)
        for r,tone,d in ((.488,INLAY,.034),(.427,COAL,.041),(.329,'ffe3a8',.013)):
            m.torus((.0,1.431,-.144),r,d,tone,FACE,n=36,glow=1.51 if r<.4 else .0,**WIRE)
        for k in range(17):
            v=rz(k*.233-1.864)@UP
            length=.62+.142*(k%2)+(.214 if k==8 else .0)
            m.rod(1.431*UP+v*.463-.144*Z,1.431*UP+v*length-.144*Z,.032,WARM,n=6,r2=.002,**WIRE)


def staff(m,p,tilt,angle,length=1.68,bent=False):
    with socket(m,p,ry(angle)@rz(tilt)):
        m.rod(UP*-.13,UP*length,.022,'5c3f33',8,.031,tile=.74,**TIMBER)
        m.rod(UP*(length-.39),UP*(length+.014),.043,COAL,9,**RUST)
        for h in (-.382,-.271,-.104,-.051,.0):
            m.torus(UP*(length+h),.046,.007,INLAY,n=9,k=4,**WIRE)
        for s in (-1.,1.):
            m.path([UP*(length+t)+X*s*v for v,t in ((.025,-.11),(.092,.014),(.142,.066),(.173,.233))],
                   [.023,.033,.021,.004],WARM,5,**RUST)
        if not bent:
            m.rod(UP*length,UP*(length+.344),.076,FROST,5,.004,**WIRE)
        else:
            m.rod(UP*length,UP*(length+.133)+X*.066,.073,BLUE,5,.033,**RUST)


def sill(m,centre,w,h,d):
    with socket(m,centre):
        m.dress([(0.,.0,.0)],(w,h,d),'796e5e',cut=min(h*.21,.128),mat=1,tile=2.317)
        m.dress([(0.,h*.319,.0)],(w+.121,.116,d+.119),MARBLE,cut=.028,mat=2)
        m.box((.0,h*.088,.0),(w+.068,.076,d+.073),INLAY,**RUST)


def fasteners(m,k):
    # The windows are mortised between levels. Gold loops around the wheel
    # bear on two fixed roller forks in the upper diagonal braces.
    m.at()
    m.chunk=840
    for side in (-1.,1.):
        x=14.+14.82*side
        for j in range(2):
            with socket(m,(x,0.,-521.5+15.*j),ry(PI*.5)):
                for y,w,h,d in [(77.06,14.64,.94,2.12),(85.37,14.76,.84,1.48),
                                (92.37,14.7,.68,1.61)]:
                    sill(m,(0.,y,0.),w,h,d)
                for a in (-4.76,-3.21,3.21,4.76):
                    m.rod((a,77.,.0),(a,85.66,.0),.28,MARBLE,9,**BONE)
                    needle(m,a,85.73,.0,.36,3.85,BLUE)
                for a in (-3.1,3.1):
                    arch(m,a,77.08,.0,2.66,3.841,.631,.966,STONE,n=11)
                    chain(m,(a,80.97,.0),(.0,83.43,.0),.164,.351)
                for a in (-1.,1.):
                    m.rod((.0,77.49,.0),(.0,80.89,.0),.24,FROST,10,**BONE)
                    m.rod((a*2.715,83.43,.0),(a*3.11,83.43,.0),.198,WARM,8,**RUST)
        with socket(m,(14.,115.,-511.6),ry(-.093)):
            for phi in (.392,-.613):
                p=rz(phi*side)@(X*side*17.925)
                with socket(m,p,rz(phi*side)):
                    for s in (-1.,1.):
                        m.rod((-side*.841,0.,s*.89),(side*.78,0.,s*.89),.223,BLUE,9,**RUST)
                        q=(-side*.52,.0,s*.634)
                        m.torus(q,.362,.113,WARM,FACE,18,**WIRE)
                    m.rod((.864*side,.0,-1.28),(.864*side,.0,1.28),.412,COAL,10,**RUST)
                m.rod(p+.896*Z,side*14.74*X+UP*(-19.09)+.72*Z,.261,TARNISH,10,**RUST)
                m.rod(p-.891*Z,side*14.74*X+UP*(-18.94)-6.18*Z,.327,BLUE,10,**RUST)
    m.chunk=841
    for s in (-1.,1.):
        pillar(m,14.+3.*s,49.,-494.61,.571,33.71,STONE,False)
        m.rod((14.+3.*s,82.59,-494.77),(14.+3.*s,89.51,-494.77),.167,WARM,9,**RUST)
        m.rod((14.+3.*s,89.41,-494.77),(14.+5.17*s,89.41,-494.77),.198,COAL,9,**RUST)
        arch(m,14.+4.88*s,73.7,-494.61,1.614,3.034,.396,1.26,MARBLE,n=10)
        rag(m,14.+4.871*s,81.99,-495.57,1.83,10.43,s,'425e60')
        chain(m,(14.+5.61*s,98.54,-494.65),(14.+2.86*s,93.51,-494.57),.138,.37)
    sill(m,(14.,82.248,-494.61),13.38,.91,2.21)
    sill(m,(14.,93.6,-494.62),12.43,.66,1.16)
    m.rod((14.,82.29,-494.5),(14.,84.75,-494.5),.28,TARNISH,12,**RUST)
    # Suspended clerestory underneath the pendulum dial.
    for s in (-1.,1.):
        m.rod((14.+1.61*s,82.56,-501.),(14.+2.591*s,82.56,-501.),.161,INLAY,9,**RUST)
        chain(m,(14.+1.21*s,83.79,-501.),(14.+2.691*s,84.0,-501.),.089,.213)
    m.rod((14.,84.09,-501.),(14.,86.46,-501.),.162,WARM,10,**WIRE)

def litany(m,k):
    root=k['haven']
    m.zone=1
    fasteners(m,k)
    for s in (-1,1):
        m.chunk=845+s
        m.at()
        x=14.+s*7.37
        z=-509.31
        # Two wardens face the crossing. Their feathers graze the railing,
        # but even at 45 degrees the bridge clears both pedestals below.
        pillar(m,x,48.,z,1.17,25.16,'867f74',False)
        sill(m,(x,73.681,z),2.76,1.283,2.671)
        x0=14.+s*9.
        m.rod((x0,65.,-514.07),(x,73.854,z),.441,MARBLE,8,**SALT)
        votary(m,root,(x,74.32,z),PI+s*.735,s,1.66,s>0.)
        with socket(m,(x,74.316,z),ry(PI+s*.735)):
            for sign in (-1.,1.):
                m.rod((sign*.71,.0,-.47),(sign*.85,5.81,-.35),.051,COAL,8,**RUST)
                m.rod((sign*.85,5.71,-.35),(sign*.858,6.448,-.35),.099,WARM,8,.005,**WIRE)
                rag(m,sign*.832,5.14,-.364,.641,3.41,sign,'8d372f')
            for j in (-.7,.48):
                vigil(m,(j,.014,.746),67+s*13+int(j*10.),5,s)
            m.lamp((.0,1.348,1.413),34.,6.12,(1.,.465,.131))
        for a,sign in ((5.,-1.),(23.,1.)):
            with socket(m,(a+sign*2.269,74.,-514.+s*1.216),ry(-PI*.5*sign)):
                m.dress([(.0,.038,.0)],(1.26,.222,.687),FROST,cut=.047,**SALT)
                vigil(m,(.0,.149,.0),135+s+int(a),4,s)
                staff(m,(s*.411,.138,-.104),s*.154,.216,1.583,s==sign)
        # Warm discarded offerings on the upper crossing. A torn banner
        # returns under the ledge rather than crossing the player's view.
        with socket(m,(14.+s*2.23,82.,-539.11),ry(s*-.216)):
            m.dress([(.0,.036,.0)],(1.7,.188,.916),MARBLE,cut=.047,**BONE)
            vigil(m,(.0,.131,.0),831+s,10,s)
            for j in range(3):
                staff(m,(s*(.474+j*.1),.061,-.24+j*.163),s*(-.072-.135*j),-.432,
                      1.136+.467*j,j!=1)
        vigil(m,(14.+s*.875,74.,-494.17),61+s,5,s)
        vigil(m,(14.+s*.924,74.,-527.98),47+s,7,s,tone='bbeaf5')
        m.lamp((14.+s*1.21,83.148,-537.692),15.,4.96)
        rag(m,14.+s*3.3,81.66,-531.236,2.29,6.141,s,'782627')
        rag(m,14.+s*1.644,73.46,-529.,.921,4.357,s,'2f646c')
        # Ridge of copper pipes under the hanging altar balcony.
        for j in range(6):
            px=14.+s*(1.54+j*.397)
            h=3.08+1.71*math.sin(.68*j+.185)+.43*j
            m.rod((px,81.52-h,-533.146),(px,81.69,-533.146),.17,BLUE,9,**RUST)
            m.torus((px,81.611-h,-533.146),.181,.023,INLAY,n=11,**WIRE)
        m.chunk=847
        # A little scarring in the dressed blocks alongside the missing span.
        rng=np.random.default_rng(233+s)
        for j in range(19):
            x=14.+s*rng.uniform(1.017,2.087)
            p=(x,74.0,-523.07-rng.uniform(.09,1.273))
            size=rng.uniform(.03,.125)
            m.dress([p],(size*2.,size*.87,size*1.33),
                    '9d9985' if j%3 else '464945',[ry(j*2.55)@rz(.134*j)],cut=.17*size,**SALT)
        with socket(m,(14.+s*1.689,74.028,-524.87),ry(PI*.5+.173*s)):
            staff(m,(0,.0,.0),PI*.5,-.008,1.328,True)
        # Moulded fascia mechanically connects the rubble ends to the pier.
        for i in range(5):
            x=14.+s*(.24+.448*i)
            w=rng.uniform(.17,.86)
            m.dress([(x,73.49-w*.5,-523.22)],(.416,w,.593),MARBLE,cut=.04,weather=.74,**BONE)
    m.chunk=848
    m.at()
    # Scattered knocks and wax mark the side to turn at the lift and gate.
    for x,y,z in ((3.65,66.,-536.29),(6.32,66.,-536.29),(16.09,74.,-496.42),(11.79,74.,-496.52)):
        vigil(m,(x,y,z),int(abs(x*z)),4,scale=.744)
    m.at()
    m.chunk=0

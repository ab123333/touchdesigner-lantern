"""The crown of the pass. Pointed rib vaults, lanterns, cracked piers and failing viaducts."""
from landscape import *
from filigree import socket,studs,stud,cog,braid,pierced_leaf,FACE

STONE='a89d89'
COLD='878787'
EDGE='c6b9a5'
DARK='685f55'
ORE='605246'
BRASS='cc9a56'
GLOW='ffd795'
RED='7f2e26'
SHALE='454649'
BRONZE=dict(mat=3,metal=.76,rough=.43,depth=.56)
IRON=dict(mat=3,metal=.64,rough=.56)
MOSS=dict(mat=11,rough=.82,depth=1.32)


def arch(m,x,y,z,w,rise,thick,depth,dye=STONE,tex=2,ribs=True,full=True,n=12):
    """Two intersecting arcs cut to meet in a pointed crown."""
    for sign in (-1.,1.):
        t=np.linspace(0.,1.18,n+1)
        xx=1.-(1.-np.cos(t))/(1.-math.cos(1.18))
        yy=np.sin(t)/math.sin(1.18)
        path=np.stack([x+w*sign*xx,y+rise*yy,np.full_like(xx,z)],1)
        out=unit(np.stack((sign*np.gradient(yy)*rise,-np.gradient(xx)*w,yy*0),1))
        outer=path+out*thick
        outer[-1,0]=x
        outer[-1,1]+=.18*thick
        front=np.stack((path,outer),0)-Z*depth*.5
        back=front+Z*depth
        uvs=(1.42*rise/3.5,thick/3.5)
        m.sheet(front,dye,uvs,normal=-Z,mat=tex)
        if full:
            m.sheet(back,dye,uvs,normal=Z,mat=tex)
            m.sheet(np.stack((front[1],back[1]),0),dye,(uvs[0],depth/3.5),normal=out,mat=tex)
        m.sheet(np.stack((front[0],back[0]),0),dye,(uvs[0],depth/3.5),normal=-out,mat=tex)
        if ribs:
            m.path(path+out*.1*thick-Z*.5*depth,thick*.143,EDGE,6,mat=2)
            m.path(path+out*.79*thick-Z*.514*depth,thick*.08,DARK,6,mat=2)
            m.path(path+out*.962*thick-Z*.506*depth,thick*.097,EDGE,6,mat=2)
            m.path(path+out*.126*thick+Z*.5*depth,thick*.103,STONE,5,mat=1)


def pillar(m,x,y,z,r,h,dye=STONE,rich=True):
    """Slightly battered shaft and a turned foot. The fillets follow the
    actual taper. Raised acanthus lobes return on all four sides."""
    origin=np.array([x,y,z])
    scale=min(r,h*.231)
    foot=min(.868*r,h*.183)
    shoulder=h-scale*1.217
    q=42 if rich else 24 if r>.36 else 16
    def broken(p,i,a):
        strength=.007 if rich else .014
        p[:,0]+=strength*r*(np.sin(7*a+i*.37+z)+np.cos(5*a+3*x))
        p[:,2]+=strength*r*(np.cos(7*a+i*.29+x)+np.sin(5*a+1.81*z))
        return p
    m.profile([(y-.96,r*1.301),(y+.197*foot,r*1.318),(y+.26*foot,r*1.29),
               (y+.32*foot,r*1.18),(y+.717*foot,r*1.162),(y+.859*foot,r*1.138),
               (y+foot,r),(y+foot+.069*scale,.987*r),(y+shoulder,.874*r),
               (y+shoulder+.092*scale,.907*r),(y+h-.91*scale,.936*r),
               (y+h-scale*.694,r*.988),(y+h-scale*.433,r*1.104),
               (y+h-scale*.261,r*1.126),(y+h-scale*.207,r*1.167),(y+h,r*1.171)],
              dye,q,x,z,mat=1,tile=3.137,warp=broken)
    m.dress((x,y+h+.012,z),(2.461*r,.287*r,2.461*r),EDGE,cut=.063*r,weather=.23,mat=2)
    for u,w,t in ((foot*.371,1.182,.052),(foot*.773,1.135,.064),(shoulder+.054*scale,.917,.071)):
        m.torus(origin+UP*u,w*r,r*t,COLD if u<.71*foot else EDGE,n=q,k=6,mat=2)
    if not rich:
        if r>.336:
            m.profile([(y+foot*.864,r*1.096),(y+foot*.921,r*1.147),(y+foot*1.16,r*1.117),
                       (y+foot*1.223,r*.987)],EDGE,q,x,z,mat=2,tile=2.103)
        return
    for i,a in enumerate(np.arange(8)*PI/4.):
        v=ry(a)@Z
        b=ry(a)@X
        p=origin+v*.983*r+UP*foot
        end=origin+.872*r*v+UP*(shoulder+.014*scale)
        m.rod(p,end,.103*r,EDGE if i%2 else COLD,10,.089*r,cap=False,tile=1.75,mat=2)
        m.profile([(p[1]-.076*scale,.162*r),(p[1]+.027*scale,.173*r),(p[1]+.148*scale,.15*r),
                   (p[1]+.211*scale,.103*r)],EDGE,10,p[0],p[2],mat=2,tile=1.45)
        m.torus(p+UP*.041*scale,.163*r,.022*r,ORE,n=11,k=5,**BRONZE)
        if i%2==0:
            # Two diverging veins at the base shelter a small hanging bead.
            center=p+UP*.243*scale
            for sign in (-1,1):
                ctrl=np.array([[.061,.0,.012],[.089,.178,.036],[.204,.33,.061],
                               [.247,.55,.053],[.151,.702,.062],[.038,.738,.086]])
                m.path(center+scale*ctrl[:,1:2]*UP+sign*r*ctrl[:,:1]*b+r*(.009+ctrl[:,2:])*v,
                       np.linspace(.053,.019,len(ctrl))*r,EDGE,5,mat=2)
            m.ball(center+UP*scale*.582+v*.083*r,(.105*r,.134*scale,.105*r),BRASS,8,**BRONZE)
        anchor=origin+UP*(shoulder+.084*scale)+v*.918*r
        pierced_leaf(m,anchor,UP*.921*scale+v*.216*r,b*.291*r,v*.247*r,EDGE,rib=(i%2==1))
    m.torus(origin+UP*(h-.238*scale),r*1.147,r*.041,BRASS,n=q,k=6,**BRONZE)


def lancet(m,x,y,z,r,h,detail=True,lit=True):
    m.box((x,y+h*.5,z),(r*1.91,h,.098), '242324',mat=8)
    m.box((x,y+h,z),(1.33*r,1.33*r,.095),'28262a',rz(PI/4),mat=8)
    for s in (-1,1):
        m.box((x+s*r,y+h*.5,z-.088),(r*.235,h+.13,r*.255),EDGE,mat=2)
    if detail:
        arch(m,x,y+h,z-.097,r,.986*r,.18*r,.296*r,STONE,2,False,False,6)
        for s in (-1,0,1):
            m.box((x+r*.55*s,y+.51*h,z-.067),(.23*r,(.78 if s==0 else .65)*h,.061),GLOW if lit else '645d49',glow=3.15 if lit else .11,mat=3)
            if s==0:continue
            m.box((x+s*r*.286,y+.51*h,z-.197),(.118*r,h,.158*r),COLD,mat=1)
        m.box((x,y+.048*h,z-.181),(r*2.61,h*.08,.514*r),STONE,mat=2)


def needle(m,x,y,z,r,h,roof=SHALE):
    m.profile([(y,r*1.14),(y+h*.051,r*1.01),(y+.102*h,r*.839),(y+h*.92,r*.079),
               (y+h,.014)],roof,9,x,z,tile=3.3,mat=8,rough=.49)
    if h<3.:return
    for a in np.arange(6)*TAU/6.:
        v=np.array((math.sin(a),0.,math.cos(a)))
        p=np.array((x,y,z))
        m.path([p+v*r*1.18,p+v*r*.915+UP*h*.097,p+UP*h*.962+v*.056*r],
               [.065*r,.047*r,.016*r],DARK,4,mat=3,metal=.38)
    m.rod((x,y+h*.86,z),(x,y+h*1.106,z),r*.061,BRASS,5,.005,cap=False,**BRONZE)


def lantern(m,x,y,z,r,h,detail=True,ruin=False,bright=True):
    # Square lower keep with a cut pinnacle, tabernacle recesses and four turrets.
    m.box((x,y+h*.45,z),(r*1.84,h*1.11,r*1.84),COLD,tile=4.36,mat=1)
    for k,t in enumerate((.219,.635,.835,.976)):
        m.box((x,y+h*t,z),(r*(2.14 if k!=1 else 2.01),r*.171,r*2.11),STONE,tile=3.42,mat=2)
    for s in (-1.,1.):
        for k in (-1.,1.):
            u,v=x+s*r*.927,z+k*r*.927
            m.box((u,y+h*.495,v),(.301*r,h*1.042,.324*r),STONE,tile=3.73,mat=10)
            if ruin and s==k:continue
            m.profile([(y+h*.793,r*.193),(y+h*.855,r*.285),(y+h*1.019,r*.185),(y+h*1.061,.217*r),
                       (y+h*1.102,.181*r),(y+h*1.23,.018)],DARK,6,u,v,tile=2.,mat=8)
        if detail:
            lancet(m,x+s*r*.416,y+.693*h,z-.938*r,.198*r,.121*h,True,bright)
            lancet(m,x+s*.491*r,y+.363*h,z-.944*r,.28*r,.197*h,True,False)
            m.box((x+s*.938*r,y+.721*h,z),(.13*r,.15*h,.51*r),DARK,mat=8)
    if not ruin:
        needle(m,x,y+h,z,r*1.08,.413*h)
    else:
        for i in range(5):
            m.box((x+r*(i-2)*.396,y+h,z-.809*r),(.392*r,.119*h*(1.+.65*math.cos(i)),.38*r),DARK,mat=11)


def king_bell(m,x,y,z,r,loose=False):
    # The rolled lip returns to a real inner wall and a crown with a suspension
    # eye. The casting has two pale parting lines and a worn lower inscription.
    with socket(m,(x,y,z),s=r):
        order=[(1.535,.024),(1.509,.309),(1.414,.431),(1.299,.487),
               (1.036,.532),(.741,.576),(.393,.652),(.261,.733),(.107,.833),
               (.039,.861),(-.013,.903),(-.022,.953),(-.007,.991),
               (.021,1.),(.06,.997),(.103,.967),(.154,.903),(.238,.841),
               (.311,.802),(.489,.737),(.771,.682),(1.043,.628),(1.239,.604),
               (1.421,.581),(1.492,.56),(1.589,.493),(1.644,.416),(1.687,.267),
               (1.709,.111),(1.714,.024)]
        def pits(q,i,a):
            # Stronger oxidation at the waist. Keep the striking rim smooth.
            k=.0017*np.cos(a*9.+i*.479)*np.sin(5.*a)+.0013*np.cos(16*a+i*.273)
            q[:,0]+=k*np.sin(a);q[:,2]+=k*np.cos(a)
            return q
        m.profile(order,'927452',64,tile=1.38,warp=pits,**BRONZE)
        for a in (0.,PI):
            pts=[UP*j+ry(a)@Z*w for j,w in order[14:28]]
            m.path(pts,.009,'937851',6,**BRONZE)
        for h,w,t in ((.034,1.,.014),(.112,.956,.021),(.262,.831,.017),(.324,.803,.022),
                      (.527,.734,.015),(1.144,.621,.012),(1.236,.61,.026),(1.293,.604,.021),
                      (1.488,.565,.021),(1.596,.487,.018)):
            m.torus(UP*h,w,t,'cfaa72',n=60,k=7,**BRONZE)
        for j in range(18):
            a=TAU*j/18
            v=ry(a)@Z;u=ry(a)@X
            p=UP*.429+v*.774
            m.path([p-UP*.083+v*.027,p+u*.066,p+UP*.081-v*.03,p-u*.066,p-UP*.083+v*.027],
                   .0112,'c09a64',5,**BRONZE)
            if not j%3:
                with socket(m,v*.693+UP*.816,ry(a)@rx(-.174)):
                    m.torus((.0,.0,.0),.136,.017,BRASS,FACE,22,6,**BRONZE)
                    stud(m,(.0,.0,-.018),Z,.057,'ad9c73')
                    m.path([-.142*X,UP*.13,UP*.298,X*.02+UP*.11,.143*X],
                           [.009,.019,.024,.019,.009],BRASS,6,**BRONZE)
                for s in (-1.,1.):
                    pierced_leaf(m,v*.611+UP*1.196+u*.18*s,-UP*.463+v*.046+u*.09*s,
                                 u*.079,v*.067,'96a079',True,False)
            else:stud(m,p-v*.018,v,.027,'668073',7)
        for s in (-1.,1.):
            m.torus((.185*s,1.747,.0),.172,.051,BRASS,FACE,21,7,**BRONZE)
        m.rod(UP*1.465,UP*1.981,.129,ORE,15,**IRON)
        m.torus(UP*1.492,.171,.044,ORE,FACE,22,7,**IRON)
        if not loose:
            with socket(m,UP*1.5):pendulum(m)


def pendulum(m):
    """All distances measured from the clapper eye, inside the bell."""
    m.rod(UP*.097,UP*-1.624,.046,'615449',14,.069,**IRON)
    m.torus(-UP*.105,.11,.03,BRASS,rz(PI/2),22,7,**BRONZE)
    m.profile([(-1.837,.042),(-1.806,.097),(-1.737,.149),(-1.673,.173),
               (-1.536,.153),(-1.471,.084),(-1.434,.065)],BRASS,26,**BRONZE)
    for y in (-1.741,-1.684,-1.464,-1.283,-.167):
        m.torus(UP*y,.164 if y<-1.57 else .081,.016,'aa8255',n=23,k=6,**BRONZE)
    m.torus(-UP*1.904,.093,.028,ORE,FACE,24,6,**IRON)


def rose(m,x,y,z,r):
    m.rod((x,y,z+.13),(x,y,z-.24),r,'241d1a',32,mat=8)
    for i in (1.,.874,.38,.211):
        m.torus((x,y,z-.281),i*r,r*(.045 if i==1 else .028),EDGE,rx(PI/2),44,6,mat=2)
    for a in np.arange(12)*PI/6:
        u,v=math.sin(a),math.cos(a)
        m.rod((x+u*r*.391,y+v*r*.391,z-.31),(x+u*r*.851,y+v*r*.851,z-.31),.021*r,STONE,6,cap=False,mat=2)
        m.rod((x+u*r*.587,y+v*r*.587,z-.293),(x+u*r*.787,y+v*r*.787,z-.293),.056*r,'e2a74b',6,cap=False,mat=3,glow=1.45)
        m.torus((x+u*r*.686,y+v*r*.686,z-.31),.145*r,.018*r,EDGE,rx(PI/2),12,5,mat=2)


def rag(m,x,y,z,w,h,side=1.,dye=RED):
    """Individually cut and laced standards. Holes are in the surface, and the
    fasteners and the cloth have the same anchor positions at every wind speed."""
    seed=int(abs(x*913+y*73+z*78+w*613+h*31+side*114))%4294967295
    rng=np.random.default_rng(seed)
    a,b=(41,68) if w>1.65 else (27,52) if w>1.1 else (19,35)
    u,v=np.meshgrid(np.linspace(-1.,1.,a),np.linspace(.0,1.,b))
    phase=2.173*side+seed*.217%TAU
    fray=1.-.201*abs(u)**1.283-.17*np.exp(-((u+.43)/.045)**2)-.206*np.exp(-((u-.289)/.084)**2)
    fray-=.052*(1.+np.sin(47.97*u+phase))+.024*np.sin(u*93.427+phase)
    drop=h*v*(1.-(1.-fray)*v**2.7)
    fold=np.sin(u*10.34+phase-v*4.813)+.374*np.sin(24.*u+v*1.637+phase)
    curve=v**1.59
    dz=(.047*fold+.077*v*np.sin(4.83*v+u*2.91+phase))*np.minimum(1.,v*14.)
    # Make the cloth bow away from the support at the wall.
    face=1. if z>.15 else -1.
    q=np.stack((x+w*(.5*u+side*(.24*curve+.037*v*fold)),
                y-drop+w*.021*np.sin(u*7.+v)*v,
                z+w*face*(.057*curve+dz+.118*v)),2)
    tint=rgb(dye)*(.918-.288*v+.081*fold+.033*np.sin(31*u))[...,None]
    rr=np.hypot(u,(v-.269)*4.22)
    border=(abs(abs(u)-.892)<max(.031,.86/a))|(abs(v-.093)<.019)
    pattern=(abs(rr-.476)<.069)|(abs(rr-.156)<.068)
    pattern|=(abs(u)<.056)&(v>.116)&(v<.617)
    pattern|=(abs(abs(u)-.732+1.412*(v-.362))<.057)&(v>.379)&(v<.817)
    tint[border|pattern]=rgb('cc9f61')
    tint[v<.027]=rgb('513d2d')
    holes=np.zeros_like(v,dtype=bool)
    for _ in range(11 if w>1.1 else 6):
        a0=rng.uniform(-1.,1.);b0=rng.uniform(.406,1.1)
        holes|=((u-a0+side*.253*(v-b0))/rng.uniform(.017,.052))**2+((v-b0)/rng.uniform(.012,.068))**2<1.
    n,du=grid_normal(q)
    f=lattice(a,b)
    uv=np.stack((u*w*.413,v*h*.835),axis=2)
    wind=np.stack((np.minimum(w*.782,1.19)*v**1.48,phase+u+v*.44),axis=2)
    m.add(q,f[~holes.ravel()[f].any(axis=1)],n,uv,tint.reshape(-1,3),du,mat=116,
          at3=wind.reshape(-1,2),rough=.873)
    c=np.array([x,y,z])
    rod=min(.058,.026*w+.016)
    m.rod(c-X*w*.587,c+X*w*.587,rod,ORE,11,tile=1.16,**IRON)
    for k in (-1.,1.):
        m.ball(c+X*k*w*.594,(rod*1.88,rod*1.487,rod*1.487),BRASS,10,**BRONZE)
    for k in range(7 if w>1.26 else 5):
        u=k/(6. if w>1.26 else 4.)
        m.torus(c+X*w*(u-.5)*.934,rod*1.16,rod*.414,BRASS,rz(PI/2),11,5,**BRONZE)
    m.rod(c,c+UP*.121-Z*face*min(w*.71,1.11),rod*1.13,ORE,8,**IRON)


def belfry(m):
    m.chunk=80
    m.at((0.,80.,206.),mat=1)
    m.box((0.,-25.,10.),(51.,47.,36.),COLD,tile=6.7)
    m.box((0.,4.,6.9),(34.,12.,13.),COLD,tile=5.18)
    arch(m,0,7.1,-.06,4.,5.8,1.33,3.43)
    m.box((0,4.,-1.31),(7.97,8.56,.81),'24211e',mat=7)
    rose(m,0.,16.,-.94,4.15)
    # A great gap between the twin keeps frames one bronze bell.
    for s in (-1,1):
        m.box((s*10.,17.6,4.81),(7.73,31.5,12.),COLD,tile=5.96)
        lantern(m,s*12.72,-1.,.2,4.31,35.78 if s<0 else 40.61)
        lantern(m,s*20.7,-8.6,7.29,3.57,36.1 if s<0 else 29.18,True,s==1)
        lantern(m,s*18.,-7.,-4.,2.37,24.1,True,s<0)
        lantern(m,s*8.44,21.,-.541,1.114,11.71,False)
        pillar(m,s*6.72,9.,-1.,.941,20.1,DARK)
        rag(m,s*9.88,20.137,-4.21,2.42,13.,s)
        for q in (.0,5.,9.):
            arch(m,s*16.11,10.,q,4.52,6.38,.773,.93,COLD,1,False,True)
        for q in range(6):
            a=s*(23.+q*5.18)
            lantern(m,a,-24.,9.+math.sin(q*3.)*5.,2.13,23.+6.*math.cos(q*1.7),False,q%3==0)
            if q<5:arch(m,a+s*2.55,-6.,8.,2.81,4.51,.93,2.9,DARK,1,False)
    m.box((0.,14.9,4.97),(14.,10.6,11.59),STONE,mat=10,tile=5.6)
    arch(m,0.,29.,-.31,6.48,8.7,1.828,4.27,EDGE,10)
    arch(m,0.,29.,6.61,6.48,8.7,1.828,2.7,COLD,1,False)
    m.box((0.,33.45,-.102),(9.98,.91,.971),ORE,mat=7)
    king_bell(m,0.,25.,0.,4.46)
    needle(m,0.,38.21,.04,1.34,9.77)
    lantern(m,3.51,7.1,22.8,5.,43.,False)
    for j in range(9):
        lantern(m,-24.+j*6.9,-2.,23.+math.cos(4.*j)*8.3,2.74,33.2+math.sin(j*2.7)*14.2,False,j%3==0)
    m.at()
    m.chunk=0

def gate(m,x,y,z,w,h,main=False):
    m.at((x,y,z))
    for s in (-1,1):
        pillar(m,s*w,-1.2,.0,.754,h*.56+1.2)
        if main:
            lantern(m,s*(w+2.881),-12.,.0,2.154,h+13.51,True,s<0)
            rag(m,s*(w+1.68),h*.692,-2.31,1.42,6.57,s)
        else:
            rag(m,s*w,h*.47,-.81,.962,3.86,s)
            m.box((s*(w+1.22),2.77,.0),(1.843,10.77,3.44),COLD,mat=1)
    arch(m,.0,h*.565,0.,w,h*.4,.882,1.46,STONE,2,True)
    m.box((0,h*.979,0.),(.711,.813,1.713),EDGE,ry(.0)@rz(.3),mat=10)
    m.torus((0,h*.979,-1.),.476,.063,BRASS,rx(PI/2),26,6,**BRONZE)
    if main:
        for s in (-1,1):
            m.box((s*(w+6.65),.481,.0),(5.553,10.673,3.89),STONE,mat=1)
    m.at()


def draw_span(m,index):
    a,b,w=SPANS[index]
    dx,dy,dz=np.array(b[:3])-a[:3]
    length=math.hypot(dx,dz)
    angle=math.atan2(dx,dz)
    incline=-math.atan2(dy,length)
    full=math.hypot(length,dy)
    m.chunk=130+index
    slope=ry(angle)@rx(incline)
    m.at(a[:3],slope,mat=1)
    rng=np.random.default_rng(index+127)
    intervals=[(.0,1.)]
    if index in (0,4):
        gap=WEST_CHASM if index==0 else NORTH_CHASM
        intervals=[(.0,gap[0]),(gap[1],1.)]
    if index==5:
        # The central span is a drawbridge made from two separate leaves.
        intervals=[(.0,.311),(.689,1.)]
    for start,stop in intervals:
        h=(stop-start)*full
        mid=(start+stop)*.5*full
        m.box((0,-.713,mid),(w*1.904,1.124,h),DARK,mat=11,tile=3.7)
        m.box((0,-.342,mid),(w*1.989,.432,h),COLD,mat=1,tile=2.62)
        steps=int(math.ceil(h/.91))
        pos=[];size=[];dyes=[]
        for j in range(steps):
            z=start*full+h*(j+.5)/steps
            cols=4 if j%2 else 5
            for k in range(cols):
                u=(k+.5)*2.*w/cols-w
                pos.append((u,-.124,z))
                size.append((2.*w/cols-.011,rng.uniform(.214,.257),h/steps-.015))
                dyes.append(rgb(STONE)*rng.uniform(.71,1.12))
        m.boxes(pos,size,np.array(dyes),mat=0,tile=2.84)
        for s in (-1,1):
            m.box((s*w,-.317,mid),(.238,.38,h),EDGE,mat=2)
            pos=[];size=[]
            for j in range(steps):
                if rng.random()<.43:continue
                ht=rng.uniform(.23,.68)
                z=start*full+h*(j+.5)/steps
                pos.append((s*w,ht*.5-.121,z))
                size.append((.297,ht,h/steps-.036))
            m.boxes(pos,size,DARK,mat=11)
        if h>6.:
            for s in (-1.,1.):
                for z in (start*full+.85,stop*full-.85):
                    m.box((s*w,.42,z),(.461,1.31,.461),STONE,mat=1)
                    m.box((s*w,1.11,z),(.533,.156,.533),EDGE,mat=2)
                    if index==5:
                        m.rod((s*w,1.154,z),(s*w,2.62,z),.11,ORE,6,.036,cap=False,**IRON)
    # Vaulted masonry continues all the way to the water.
    count=5 if index==5 else 2
    for j in range(count+1):
        top=np.array(across_span(index,j/count))
        m.at(top,angle)
        if j==1 and index in (0,4):continue
        m.box((0.,-26.83,.0),(w*1.74,51.53,1.93),COLD,mat=1,tile=4.24)
        for s in (-1.,1.):
            pillar(m,s*w*.862,-43.,0.,.73,41.7,COLD,False)
    if index not in (0,4):
        for j in range(count):
            pos=across_span(index,(j+.5)/count)
            m.at(pos,ry(angle+PI*.5))
            width=.5*length/count
            arch(m,0.,-width-1.171,0.,width,width,.74,w*1.613,STONE,1,False)
    for j,(span,t,tempo,phase) in enumerate(BELL_SWINGS):
        if span!=index:continue
        m.at(across_span(index,t),angle)
        # Straddle the swept volume. A single central post would overlap the
        # waist of the bell just as it crossed the edge of the bridge.
        for side in (-1.,1.):
            x=side*(w+.233)
            for end in (-1.,1.):
                pillar(m,x,-.827,1.094*end,.231,5.98,COLD,False)
                m.dress((x,4.977,1.094*end),(.53,.284,.551),ORE,cut=.042,**IRON)
                stud(m,(x,4.977,1.377*end),end*Z,.071,BRASS)
            m.dress((x,5.24,.0),(.653,.376,2.93),EDGE,cut=.066,weather=.19,mat=2)
        arch(m,0.,5.387,0.,w+.233,2.19,.441,.618,STONE,2,False)
        m.dress((0.,5.275,.0),((w+.32)*2.,.49,.49),DARK,cut=.057,weather=.146,mat=7)
        m.box((0.,.012,0.),(w*1.79,.044,.13),BRASS,**BRONZE)
        from ironworks import span_bell
        span_bell(m,j)
    if index==4:
        m.at(joint=40,mat=11)
        mid,width=full*(NORTH_CHASM[0]+NORTH_CHASM[1])*.5,full*(NORTH_CHASM[1]-NORTH_CHASM[0])
        m.box((0.,-.186,.0),(w*2.,.35,width),'856246')
        for i in range(7):
            m.box(((i-3)*w*.28,.003,.0),(.42,.026,width),'583c2c',rz(.02),mat=7)
    if index==5:
        reach=.189*full
        for j in range(2):
            m.at(joint=41+j)
            from ironworks import bridge_leaf
            bridge_leaf(m,w,reach)
    m.at()
    m.chunk=0


def viaducts(m):
    for s in (-1.,1.):
        m.at((s*63.,67.,172.),s*.337)
        m.chunk=82+int(s)
        for j in range(-3,7):
            x=j*12.1*s
            gap=(j+int(s))%5==0
            h=11.11 if not gap else 7.22
            pillar(m,x,-56.,0.,1.414,h+56.,COLD,False)
            if gap:continue
            m.box((x,7.48,0.),(2.81,7.8,4.21),COLD,mat=1,tile=5.44)
            arch(m,x+s*6.05,1.04,0.,6.06,8.63,1.155,3.181,STONE,1,False,True,10)
            m.box((x+s*6.05,10.75,0.),(12.13,2.16,4.35),COLD,mat=1,tile=3.3)
            if j%3==0:lantern(m,x,10.7,0.,2.39,11.+1.74*j,False,j%2==0)
        for j in range(8):
            m.at((s*(92.+12.*math.sin(j*3.74)),12.,21.+17.43*j))
            lantern(m,0.,-11.,.0,5.+j*.37,51.+14.*math.sin(j*7.8),False,j%2==1)
        m.at((s*28.,29.,94.),s*1.31)
        for j in range(5):
            x=11.28*(j-2)
            pillar(m,x,-22.,.0,1.581,36.+9.*math.cos(j),COLD,False)
            if j==4:continue
            arch(m,x+5.64,6.,.0,5.64,7.82,1.272,3.21,COLD,1,False)
    m.at();m.chunk=0


def roadside(m):
    # The western kirk is open to the sky. The opposite keep holds the other vigil.
    for i,(x,y,z) in enumerate(HIGHLAND_SEALS):
        m.chunk=100+i
        m.at((x,y,z),0.)
        for s in (-1,1):
            for j in range(4):
                h=(4.,5.6,5.6,6.)[j] if s<0 and i==0 else 5.6
                pillar(m,s*4.61,-1.09,3.23*j-5.26,.436,h+1.09,STONE,j%2==0)
                if j<3 and h>5.:
                    m.at((x+s*4.61,y,z+3.23*j-3.655),PI/2)
                    arch(m,0.,5.66,.0,1.64,2.53,.538,.83)
                    m.at((x,y,z))
        arch(m,0.,6.,4.45,4.67,6.3,.92,1.64)
        if i:
            lantern(m,7.6,-7.,2.51,2.97,27.21,True)
            lantern(m,-6.81,-8.3,5.7,2.56,18.21,True,True)
        else:
            lantern(m,-8.1,-12.,2.6,3.41,21.8,True,True)
        for s in (-1,1):rag(m,s*4.61,5.72,-5.75,1.386,3.18,s)
    # Isolated remnants on the pilgrim road.
    m.chunk=104
    for x,z,h in WANDERING_PILLARS:
        y=heath_height(x,z)
        m.at((x,y,z),ry(.0)@rz(.053*math.sin(x)))
        pillar(m,0.,-.7,0.,.527,h+.7,COLD,h>4.)
        if h>5.:
            rag(m,.51,h-.17,-.67,1.48,h*.64)
    m.at()
    m.chunk=0


def high_court(m):
    m.zone=1
    belfry(m)
    viaducts(m)
    for i in range(len(SPANS)):draw_span(m,i)
    for x,z,az,w,h in HIGHLAND_GATES:
        gate(m,x,heath_height(x,z),z,w,h,z>0.)
    roadside(m)
    m.at()
    m.chunk=0

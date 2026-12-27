"""Coastal workshop scenes. All pieces are three-dimensional open assemblies."""
from filigree import *
from joinery import winding
from marches import *
from highland import heath_height

OAK='73513a'
ELM='936c46'
COAL='423629'
RUST='89543a'
MOSS='75714c'
MARL='b9ad97'


def barrel(m,r=.31,h=.831,covered=True):
    # Separate coopered staves, iron hoops and a recessed bung.
    with socket(m,(.0,.0,.0),s=h):
        s=r/h
        t=np.linspace(0.,1.,8)
        w=s*(.839+.147*np.sin(PI*t))
        for i in range(16):
            a=TAU*(i+.5)/16.
            theta=np.linspace(a-.191,a+.191,4)
            v=np.outer(np.sin(theta),X)+np.outer(np.cos(theta),Z)
            tint=(OAK,ELM,'7f5f4b','776044')[(i*7)%4]
            q=t[:,None,None]*UP+w[:,None,None]*v
            m.sheet(q,tint,uv=metric_uv(q,.971,h),normal=v,**WOOD)
            if not covered:
                inner=q-.043*v
                m.sheet(inner,COAL,uv=metric_uv(inner,.97,h),normal=-v,**WOOD)
                m.sheet(np.stack([q[-1],inner[-1]]),tint,(.18,.046),normal=UP,**WOOD)
        for y in (.046,.284,.733,.949):
            v=s*(.839+.147*math.sin(PI*y))
            m.profile([(y-.031,v),(y-.028,v+.024),(y+.024,v+.024),(y+.033,v)],
                      FERROUS,32,**AGED)
            if y>.72:
                for j in range(5):
                    d=ry(j*TAU/5)@Z
                    stud(m,UP*y+d*(v+.024),d,.015)
        if covered:
            m.rod(UP*.939,UP*.987,s*.819,OAK,28,tile=.731,**WOOD)
            m.rod(UP*.986+X*s*.42,UP*1.014+X*s*.42,.049,COAL,11,**WOOD)
        else:m.rod(UP*.0,UP*.112,s*.845,COAL,23,**WOOD)


def wagon_rim(m,r=.5,ore=False):
    with socket(m,(.0,.0,.0),s=r):
        turn=rz(PI/2)
        m.torus((.0,.0,.0),.911,.081,FERROUS if ore else OAK,turn,44,8,**(AGED if ore else WOOD))
        for side in (-1.,1.):
            m.torus(X*side*.059,.969,.027,ALLOY,turn,44,6,**AGED)
        with socket(m,(0.,0.,0.),turn):
            m.profile([(-.104,.891),(-.097,.987),(-.059,1.),(.053,1.),(.093,.989),(.1,.912)],
                      FERROUS,42,tile=1.984,**AGED)
        spoke=7 if ore else 11
        for j in range(spoke):
            angle=TAU*j/spoke
            ray=rx(angle)@UP
            m.rod(ray*.144,ray*.901,.069 if ore else .051,OAK if not ore else RUST,8,
                  .059 if ore else .039,**(WOOD if not ore else AGED))
        m.rod(-X*.296,X*.296,.197,OAK,18,**WOOD)
        for side in (-1.,1.):
            q=X*side
            m.torus(q*.178,.194,.037,FERROUS,turn,19,7,**AGED)
            stud(m,q*.284,q,.124,ALLOY,8)
            studs(m,q*.092,q,[rx(j*TAU/spoke)@UP*.919 for j in range(spoke)],.044,FERROUS)


def crate(m,w=1.1,h=.791,d=.849):
    for side in (-1.,1.):
        m.dress([(side*w*.476,h*(j+.5)/4.,0.) for j in range(4)],
                (.073,h*.247,d),ELM,cut=.009,weather=.12,**WOOD)
        m.dress([(.0,h*(j+.5)/4.,side*d*.451) for j in range(4)],
                (w-.046,h*.246,.067),OAK,cut=.009,weather=.12,**WOOD)
        m.dress((.0,h*.51,side*d*.51),(.101,math.hypot(w*.733,h*.842),.041),COAL,
                rz(side*math.atan2(w*.733,h*.842)),cut=.01,**WOOD)
    m.dress([((j-2.)*w/5.,h-.023,0.) for j in range(5)],(w*.193,.044,d),ELM,cut=.006,**WOOD)
    for x in (-.39*w,.39*w):
        m.dress((x,h+.016,.0),(.081,.044,d*1.04),FERROUS,cut=.007,**AGED)
        for s in (-1.,1.):
            m.dress((x,h*.5,s*d*.506),(.081,h,.036),FERROUS,cut=.006,**AGED)
            studs(m,(x,0.,s*(d*.506+.019)),s*Z,[(.0,k*h,.0) for k in (.073,.276,.748,.927)],.019)


def ore_heap(m,p,w,d,seed,count):
    # Fractured chunks are built individually, with naturally split planes
    # and small ochre inclusions embedded on their exposed faces.
    rng=np.random.default_rng(seed)
    for j in range(count):
        t=rng.random()*TAU
        amp=math.sqrt((j+.31)/count)
        x,z=amp*math.sin(t)*w,amp*math.cos(t)*d
        size=rng.uniform(.088,.257)*(1.-.216*amp)
        y=.046+.221*(1.-amp)-size*.34
        with socket(m,np.array(p)+(x,y,z),ry(t)@rx(rng.uniform(-1.,1.))):
            colour=('914934','8f6a41','5b5046','4c4340','92502c')[j%5]
            def facet(q,k,t):
                rip=rng.uniform(.77,1.14,len(q))
                rip[-1]=rip[0]
                q[:,0]*=rip;q[:,2]*=rip
                return q
            m.profile([(-.61*size,.12*size),(-.31*size,.947*size),(.33*size,.938*size),
                       (.72*size,.639*size),(.86*size,.031*size)],colour,7,
                      mat=19,tile=.644,warp=facet,depth=1.16)
            if j%4==0:
                m.path([(0.,size*.31,size*.908),(.226*size,.52*size,.809*size),
                        (.37*size,.61*size,.74*size)],.014,BRASS,5,**GILT)


def wagon(m,ore=False):
    length=.784 if ore else 1.163
    w=.559 if ore else .732
    r=.319 if ore else .561
    base=r+.163
    for s in (-1.,1.):
        z=s*length*(.664 if ore else .71)
        m.rod((-w-.291,r,z),(w+.291,r,z),.075,FERROUS,13,**AGED)
        for k in (-1.,1.):
            with socket(m,(k*(w+.124),r,z)):wagon_rim(m,r,ore)
            m.dress((k*w*.747,r+.049,z),(.179,.219,.257),COAL,cut=.031,**WOOD)
        m.dress((s*w*.711,base-.052,.0),(.141,.126,2.*length+.112),COAL,cut=.018,**WOOD)
    m.dress([(0.,base+.034,(j-4)*length*.221) for j in range(9)],(w*1.934,.076,.217*length),
            OAK,cut=.011,weather=.13,**WOOD)
    n=4 if ore else 3
    for sign in (-1.,1.):
        for j in range(n):
            h=base+.149+j*.179
            a=.267 if ore else .078
            m.dress((sign*(w+.179*j*math.sin(a)),h,.0),(.063,.177,2.*length),ELM if j%2 else OAK,
                    rz(-sign*a),cut=.011,weather=.127,**WOOD)
            m.dress((.0,h,sign*length),((w+.179*j*math.sin(a))*2.04,.176,.079),
                    OAK,cut=.011,weather=.151,**WOOD)
        for j in (-.882,.0,.882):
            a=.267 if ore else .078
            mid=w+.062+.092*(n-1)*math.sin(a)
            m.dress((sign*mid,base+.047+.089*n,length*j),
                    (.063,.186*n+.142,.087),FERROUS,rz(-sign*a),cut=.012,**AGED)
            for k in range(n):
                stud(m,(sign*(w+.093+k*.169*math.sin(a)),base+.156+.166*k,length*j),
                     X*sign,.021,ALLOY)
    if ore:
        ore_heap(m,(.0,base+.671,.0),.557,.711,1628,69)
    else:
        for s in (-1.,1.):
            m.rod((s*.594,base,-.907),(s*.463,.089,-3.448),.069,OAK,9,.049,**WOOD)
            for y,z in ((.107,-3.361),(.131,-3.239)):
                m.torus((s*.467,y,z),.069,.015,FERROUS,FACE@rz(.22),14,6,**AGED)
        with socket(m,(-.179,base+.084,.48),ry(.197)):crate(m,.949,.873,.887)
        with socket(m,(.38,base+.071,-.437)):barrel(m,.287,1.046)
        with socket(m,(-.289,base+.083,-.441),ry(-.09)):crate(m,.551,.737,.77)
        for z in (-.415,.54):
            braid(m,[(-.869,base+.117,z),(-.753,base+.808,z),(-.491,base+1.031,z),
                     (.257,base+1.123,z),(.603,base+1.107,z),(.862,base+.168,z)],.026,.197)

def punt(m):
    """A stranded, clinker-built skiff. Keel, garboards, strakes, inwales,
    thwarts and frame timbers all follow the same fair lines."""
    def hull(t,w,sign=1.,gap=.0):
        bulge=(1.-.927*abs(t)**2.22)**.77
        width=(.269+.483*np.sqrt(.031+w)+.086*w)*bulge
        return np.stack((sign*(width+gap),.127+.28*t*t+.767*w+.18*t*t*w,
                         2.474*t+.179*t*w),axis=-1)
    t=np.linspace(-1.,1.,33)
    # A low beach cradle carries the underside just above the ground.
    for z in (-1.521,1.433):
        m.dress((.0,.024,z),(1.581,.381,.391),COAL,cut=.061,weather=.26,**WOOD)
        for side in (-1.,1.):
            m.dress((side*.562,.276,z),(.183,.514,.352),OAK,
                    rz(-.476*side),cut=.029,weather=.133,**WOOD)
    m.path(np.stack((.0*t,.081+.261*t*t,2.521*t),1),.093,COAL,8,tile=1.43,**WOOD)
    m.sheet(np.stack((hull(t,.0,-1),hull(t,.0))),ELM,normal=-UP,tiling=(3.18,.413),**WOOD)
    for j in range(5):
        offset=(j-2)*.11
        q=hull(t,.014)
        a=q.copy();b=q.copy()
        a[:,0]*=(offset-.054)*2.771;b[:,0]*=(offset+.054)*2.771
        a[:,1]+=.037;b[:,1]+=.037
        m.sheet(np.stack((a,b)),OAK,normal=UP,tiling=(3.677,.115),**WOOD)
    for s in (-1.,1.):
        for j in range(6):
            u=j/6.
            v=(j+1)/6.
            point=hull(t,u,s,.014);end=hull(t,v,s,.021)
            p=np.stack((point,hull(t,.43*u+.57*v,s,.023),end))
            c=(COAL,'705244','8a654b','846246','ad8457','61473b')[j]
            m.sheet(p,c,uv=metric_uv(p,1.246),**WOOD)
            # Continue the timber around its exposed upper edge and inside.
            inner=p-X*s*.048
            m.sheet(inner,COAL if j<2 else OAK,uv=metric_uv(inner,1.55),**WOOD)
            m.sheet(np.stack((p[-1],inner[-1])),'aa8056',(3.1,.06),normal=UP,**WOOD)
            m.path(end,.019,COAL,5,tile=1.193,**WOOD)
            studs(m,(.0,.0,.0),X*s,p[1,2:-2:3]+X*s*.003,.017,FERROUS,7)
        # Warped oak ribs turned down to the keel, with an iron rail.
        for u in np.linspace(-.916,.916,10):
            points=hull(np.full(9,u),np.linspace(.0,.971,9),s,-.04)
            m.path(points,.047,OAK,7,**WOOD)
            m.rod(points[0],points[0]*[0.,1.,1.],.053,OAK,6,**WOOD)
        m.path(hull(t,1.,s),.057,'b49162',9,**WOOD)
        m.path(hull(t,.83,s,.038),.026,COPPER_GREEN,7,**AGED)
        m.path([Z*s*2.371+UP*.311,Z*s*2.562+UP*.682,Z*s*2.637+UP*1.186,Z*s*2.731+UP*1.499],
               [.076,.142,.107,.032],OAK,12,**WOOD)
        m.torus(Z*s*2.721+UP*1.028,.108,.027,FERROUS,rz(.5*PI),17,6,**AGED)
        for y in (.933,1.033,1.124):
            m.torus(Z*s*2.617+UP*y,.129,.018,ALLOY,n=16,k=5,**AGED)
    for z in (-1.286,.038,1.134):
        p=hull(np.array([z/2.621]),.72)[0]
        m.dress((.0,p[1],z),(1.944*p[0],.094,.286),ELM,cut=.018,weather=.156,**WOOD)
        for s in (-1,1):
            stud(m,(p[0]*.832*s,p[1]+.046,z),UP,.024,FERROUS)
    # A mismatched pair of oars with leather collars and lofted paddle blades.
    for side in (-1,1):
        with socket(m,(.13*side,.826,.058*side),ry(.257*side)@rx(-.006*side)@rz(.07)):
            m.rod((.0,.0,-1.597),(.0,.0,.868),.029,OAK,10,.042,**WOOD)
            for z in (-1.408,-.661,-.47,.779):
                m.torus(Z*z,.044,.012,ALLOY,FACE,14,6,**AGED)
            m.rod(-Z*.684,-Z*.458,.047,COAL,11,mat=6)
            with socket(m,Z*.792,rx(PI/2)):
                m.profile([(.0,.047,.039),(.138,.069,.033),(.511,.133,.021),
                           (.841,.145,.019),(.91,.109,.019),(.949,.027,.013)],
                          ELM,14,mat=7,tile=.811)
    braid(m,[(0.,1.033,2.721),(.066,.67,2.869),(.262,.116,3.016),
             (.823,.021,2.761),(1.029,.016,2.204),(1.129,.03,1.906)],.039,.218)
    theta=np.linspace(0.,TAU*3.78,181)
    r=.104+.00657*theta
    m.path(np.stack((1.202+r*np.cos(theta),.029+.009*np.sin(theta*3.47),
                     1.647+r*np.sin(theta)),1),.027,ELM,7,tile=.356,**WOOD)


def pike(m,h=2.567):
    m.rod(-UP*.271,UP*h,.039,'503226',11,.028,tile=1.264,**WOOD)
    with socket(m,UP*h):
        m.profile([(-.318,.042),(-.241,.048),(-.168,.043),(-.034,.067),(.0,.048),
                   (.106,.126,.031),(.218,.143,.039),(.344,.091,.037),(.617,.002,.003)],
                  '838788',10,tile=.527,**AGED)
        for y in (-.277,-.249,-.216,-.051):
            m.torus(UP*y,.047,.012,ALLOY,n=14,k=6,**GILT)
        for sign in (-1.,1.):
            p=Z*.032*sign
            m.path([p-UP*.106,p+UP*.043,p+UP*.263,UP*.588],
                   [.011,.018,.012,.002],ALLOY,5,**GILT)
            m.path([UP*.021,X*sign*.157-UP*.071,X*sign*.219+UP*.105],
                   [.038,.031,.002],FERROUS,8,**AGED)
        braid(m,[(.0,-.167,.0),(.053,-.197,-.06),(.039,-.316,-.097),
                 (.137,-.391,-.063),(.224,-.558,-.112)],.026,.133,tone='97392e')


def escutcheon(m,p,turn):
    with socket(m,p,turn):
        # Bowed three-ply kite shield with a return and back strap.
        u,t=np.meshgrid(np.linspace(-1.,1.,17),np.linspace(0.,1.,17))
        width=.483*(.083+.918*t**.679)*(1.-.113*t**9)
        q=np.stack((u*width,1.23*t+.047*(1.-u*u)*t,-.151*(1.-u*u)*np.sin(t*2.1)),2)
        inner=q+Z*.081
        m.sheet(q,'68342b',(1.,1.25),mat=6)
        m.sheet(inner,OAK,(.92,1.33),**WOOD)
        for a,b in ((q[:,0],inner[:,0]),(q[:,-1],inner[:,-1]),(q[-1],inner[-1]),(q[0],inner[0])):
            m.sheet(np.stack([a,b]),FERROUS,(.947,.073),**AGED)
            m.path(a,.036,ALLOY,7,**GILT)
        for i in (2,8,14):m.path(q[:,i],.022,ALLOY if i==8 else COPPER,6,**GILT)
        p=q[10,8]
        m.torus(p,.179,.027,ALLOY,FACE,31,7,**GILT)
        m.ball(p,(.15,.152,.113),FERROUS,16,**AGED)
        studs(m,(.0,.0,-.019),-Z,q[2:-1:2,2],.024,ALLOY)
        studs(m,(.0,.0,-.019),-Z,q[2:-1:2,-3],.024,ALLOY)
        for y in (.532,.963):
            m.path([(-.196,y,.017),(-.094,y,.147),(.123,y,.134),(.192,y,.023)],.039,COAL,7,mat=6)


def rack(m):
    for s in (-1.,1.):
        m.dress((s*1.274,.678,.0),(.184,1.862,.184),COAL,rz(-.062*s),cut=.023,**WOOD)
        m.rod((s*1.171,.0,-.536),(s*1.261,1.137,.0),.085,OAK,8,**WOOD)
        for y in (.293,1.293):
            m.torus((s*1.3,y,.0),.136,.031,FERROUS,n=13,k=6,**AGED)
    for y in (.286,1.31):
        m.dress((.0,y,.0),(2.866,.159,.176),OAK,cut=.026,weather=.19,**WOOD)
        studs(m,(.0,y,-.089),-Z,[(i*1.312,.0,.0) for i in (-1.,1.)],.047)
    for j in range(6):
        x=(j-2.41)*.416
        with socket(m,(x,.0,-.347),rz(.088*math.sin(j*4.4))@rx(.168)):
            if j!=3:
                pike(m,1.874+.844*math.sin(j*4.326)**2)
            else:
                m.rod(-UP*.043,UP*1.57,.044,ELM,8,**WOOD)
                for i in (-1.,.0,1.):
                    m.rod((i*.019,1.54,.0),(i*.037,1.684-.046*i,.0),.021,ELM,5,.003,**WOOD)
        m.torus((x,1.317,-.103),.091,.013,ALLOY,n=15,k=6,**GILT)
    escutcheon(m,(-.681,-.122,-.773),rz(.117)@rx(.282))
    escutcheon(m,(.257,-.12,-.697),ry(.416)@rx(.21))
    escutcheon(m,(.783,-.18,.648),ry(3.211)@rx(.282))

def workyards(m,bounds):
    """Keep the landmarks on the shoulder of each road and retain the actual
    lane for riding, dodging and the approach to the collectible."""
    def here(centre,x,z,turn=.0):
        u=centre[0]+x;v=centre[2]+z
        m.at((u,heath_height(u,v)-.026,v),turn)
    def solid(x,z,w,h,d):
        a,b,c=m.loc((x,.0,z))
        w0,_,d0=np.abs(m.spin)@np.array([w,0.,d])*.5*m.scale
        bounds.append((a-w0,a+w0,c-d0,c+d0,b-.432,b+h*m.scale))

    m.zone=1
    m.chunk=3110
    # Leave the path from the tumulus open, including both shafts.
    here(RELAY,-9.9,-5.25,1.69)
    wagon(m)
    oil_lamp(m,(.937,1.577,-.917),bracket=(.703,1.219,-.831),strength=29.)
    oil_lamp(m,(-.86,1.443,1.315),bracket=(-.653,1.241,1.143),strength=17.3)
    solid(.0,.0,1.823,1.54,2.341)
    for s in (-1.,1.):
        with socket(m,(s*.564,.0,-2.226)):
            solid(.0,.0,.123,.63,2.17)
    here(RELAY,-7.57,-5.49)
    barrel(m,.404,1.062,False)
    solid(0.,0.,.731,1.06,.731)
    here(RELAY,-7.941,-4.368,.423)
    crate(m,.734,.618,.73)
    solid(0.,0.,.733,.62,.733)
    m.chunk=3111
    here(QUARRY,6.133,-1.219,-.064)
    wagon(m,True)
    oil_lamp(m,(-.731,1.473,-.698),bracket=(-.571,1.182,-.693),strength=23.7)
    solid(0.,0.,1.377,1.253,1.761)
    # Two longer rails, cross ties and a pile of spilled ore.
    for s in (-1.,1.):
        m.dress((s*.683,.034,-.633),(.091,.119,5.082),FERROUS,cut=.015,**AGED)
    for i in range(8):
        m.dress((.0,-.032,.948-i*.563),(1.899,.139,.177),COAL,cut=.021,weather=.096,**WOOD)
    ore_heap(m,(-1.052,.0,-.713),.661,.516,735,31)
    here(QUARRY,8.043,-2.216,.118)
    crate(m,1.063,.981,1.017)
    with socket(m,(-.139,.982,.046),ry(.273)):barrel(m,.31,.64,True)
    solid(0.,0.,1.011,1.417,.991)
    m.chunk=3112
    here(BEARINGS,-5.846,.123,.132)
    rack(m)
    oil_lamp(m,(1.427,1.449,-.356),bracket=(1.242,1.487,.0),strength=14.)
    solid(0.,-.146,2.649,2.086,1.111)
    # Outside the pikeman's approach from the north gate.
    here(BEARINGS,10.84,-2.23,PI+.62)
    with socket(m,(.0,.0,.0),s=.741):rack(m)
    solid(0.,-.117,2.,1.63,.831)
    m.chunk=3113
    here(FORD,-7.321,-4.718,PI*.5+.017)
    punt(m)
    oil_lamp(m,(.0,1.599,2.517),"ffc473",bracket=(.0,1.359,2.677),strength=33.)
    oil_lamp(m,(-.036,1.317,-2.017),"8daf9f",bracket=(.0,1.257,-2.641),strength=16.)
    solid(.0,.0,1.427,1.016,3.553)
    for s in (-1.,1.):solid(.0,s*2.121,.738,1.027,.968)
    here(FORD,-4.174,-5.716,-.317)
    barrel(m,.347,.86)
    solid(.0,.0,.654,.86,.654)
    m.chunk=3114
    # The windmill has an entrance facing the grain yard away from the blades.
    here(WINDMILL,.0,4.897,PI)
    # Reveal lies against the tapered wall, the door face clears even the
    # footprint course. Both jambs return to the wall rather than to thin air.
    for s in (-1.,1.):
        m.dress((s*1.192,1.482,.508),(.322,3.167,1.343),'7c7264',cut=.042,weather=.156,mat=11)
    m.dress((.0,1.633,.423),(2.12,3.154,.908),'3e3027',cut=.031,**WOOD)
    m.dress((.0,3.227,.527),(2.841,.224,1.516),'908274',cut=.053,weather=.174,mat=11)
    # Curved, individually cut leaves in a riveted stone surround.
    for j in range(11):
        x=(j-5)*.191
        height=2.171+.861*math.sqrt(max(.0,1.-(x/1.067)**2))
        m.dress((x,height*.5-.127,-.083),(.187,height+.274,.184),OAK if j%2 else ELM,
                cut=.014,weather=.108,**WOOD)
    for s in (-1.,1.):
        m.dress((s*1.194,1.071,-.121),(.302,2.572,.497),MARL,cut=.035,weather=.223,mat=2)
        for y in (.453,1.962):
            m.dress((s*.623,y,-.21),(1.193,.137,.066),FERROUS,cut=.022,**AGED)
            studs(m,(s*.62,y,-.247),-Z,[(k*.167,.0,.0) for k in (-2,-1,0,1,2)],.031)
            m.rod((s*1.091,y-.17,-.207),(s*1.091,y+.17,-.207),.078,FERROUS,12,**AGED)
        p=np.array([.188*s,1.137,-.227])
        m.dress(p,(.177,.307,.106),FERROUS,rz(.042*s),cut=.029,**AGED)
        stud(m,p-Z*.068,-Z,.046)
        m.torus(p-UP*.065-Z*.095,.09,.019,ALLOY,FACE,20,7,**GILT)
    for k in range(15):
        a=(k+.5)*PI/15.
        m.dress(UP*2.243+rz(a)@X*1.171-Z*.127,(.344 if k!=7 else .461,.247,.471),
                MARL,rz(a),cut=.037,weather=.161,mat=2)
    m.dress((.0,.023,-.273),(2.722,.212,.833),'94907f',cut=.059,weather=.221,mat=11)
    solid(0.,.204,2.59,3.147,1.376)
    oil_lamp(m,(1.409,2.222,-.563),bracket=(1.3,2.643,.0),strength=21.)
    for i,(x,z) in enumerate(((-1.937,4.616),(-2.822,4.453),(2.024,4.749))):
        here(WINDMILL,x,z)
        barrel(m,.367,.917,i==0)
        solid(0.,0.,.683,.912,.683)
    m.at()
    m.chunk=0


def bucket(m):
    # Joint 614. Local origin at the top pulley, a four-point bridle physically
    # passes through each eye of the suspended, slatted ore tub.
    m.at(joint=614)
    p=-UP*7.74
    m.rod(p-UP*.81,p-UP*.77,1.128,OAK,32,**WOOD)
    for q in range(22):
        a=q*TAU/22.
        v=ry(a)@Z
        m.dress(p+v*1.154,(.311,1.521,.089),ELM if q%3 else OAK,ry(a)@rx(.109),
                cut=.019,weather=.14,**WOOD)
        stud(m,p+v*1.252+UP*.483,v,.041,FERROUS)
    for h in (-.669,-.497,.427,.621):
        m.torus(p+UP*h,1.187+.119*h,.041,ALLOY if h<0. else FERROUS,I,43,7,**AGED)
    for j in range(4):
        a=j*PI*.5
        v=ry(a)@Z
        m.torus(p+v*1.195+UP*.753,.123,.041,FERROUS,ry(a)@rz(PI*.5),19,6,**AGED)
        braid(m,[p+v*1.166+UP*.829,p+v*.701+UP*1.358,p+UP*2.519],
              .042,.263,3,'786249')
    m.torus(p+UP*2.523,.163,.038,ALLOY,FACE,24,6,**GILT)
    braid(m,[p+UP*2.641,-UP*.073],.058,.33,3,'806348')
    ore_heap(m,p+UP*.463,1.052,1.012,511,119)
    m.rod(p+UP*.333,p+UP*.462,1.102,'7c4b37',27,mat=19)
    m.at()

def oil_lamp(m,p,colour='ffb35a',iron=COPPER_GREEN,bracket=None,strength=23.):
    """Caged glass shade, cap and a real attachment, with one local warm pool."""
    p=np.asarray(p)
    if bracket is not None:
        bracket=np.asarray(bracket)
        m.rod(p+UP*.284,bracket,.027,FERROUS,11,**AGED)
    with socket(m,p):
        m.profile([(-.251,.013),(-.224,.092),(-.203,.113),(-.167,.129),(-.144,.115),
                   (-.138,.043)],iron,20,**AGED)
        m.profile([(.134,.081),(.14,.124),(.154,.143),(.176,.129),(.236,.059),(.257,.022)],
                  iron,20,**AGED)
        m.torus((0.,.257,.0),.062,.014,ALLOY,FACE,18,6,**GILT)
        m.profile([(-.147,.041),(-.126,.076),(-.077,.094),(.073,.094),
                   (.128,.069),(.15,.036)],colour,18,mat=3,rough=.31,glow=4.17)
        for h in (-.136,.021,.122):
            m.torus(UP*h,.106,.009,ALLOY,I,18,6,**GILT)
        for j in range(6):
            v=ry(j*TAU/6)@Z*.11
            m.rod(v-UP*.163,v+UP*.166,.008,FERROUS,7,**AGED)
        m.lamp((.0,.02,.0),strength,5.82,tuple((rgb(colour)/255.)**1.81))


def stela(m,h,seed,zone=0):
    """A dressed run of imperfect memorial slabs with three different
    crowns, a recessed metal roundel, vertical cracks and a fluted return."""
    rng=np.random.default_rng(1727+seed+zone*129)
    w=rng.uniform(.284,.371)
    d=rng.uniform(.126,.174)
    kind=seed%4
    a=np.linspace(-1.,1.,17)
    if kind==0:rise=.273*np.sqrt(np.maximum(.0,1.-a*a))
    elif kind==1:rise=.347*(1.-abs(a)**.74)
    elif kind==2:rise=.209*(1.-a*a)-.047*np.sin(PI*2.41*a)
    else:rise=np.maximum(.0,.317-.506*abs(a))+.064*(abs(a)>.79)
    rise+=rng.uniform(-.026,.027,len(a))
    if seed%3==2:rise[(a>.449)]-=rng.uniform(.081,.174,(a>.449).sum())
    # The front and back share chipped corners and an unbroken bevel.
    shade=(MARL,'938c7c','9e947b','83827a')[kind]
    tint=rgb(shade)*rng.uniform(.814,1.111)
    ym=h-.239
    arc=np.stack((w*a,ym+rise,a*.0),1)
    corners=np.vstack(([-w,-.446,.0],arc,[w,-.446,.0],[-w,-.446,.0]))
    edge=corners*np.array([.891,.989,1.])+UP*.004
    loops=np.stack([edge-d*Z,corners-(d-.043)*Z,corners+(d-.043)*Z,edge+d*Z])
    m.sheet(loops,tint,uv=metric_uv(loops,1.293),mat=11)
    for side in (-1.,1.):
        line=edge[1:-2]+d*Z*side
        bottom=line*[1.,.0,1.]-UP*.437
        q=np.stack([bottom,line])
        m.sheet(q,tint,normal=Z*side,uv=q[:,:,:2]/1.779,mat=10)
        m.path(line-UP*.043,.019,MARL,5,mat=2)
        if side>0.:
            # Long broken chase on the back reflects subsidence into the soil.
            x=rng.uniform(-.125,.125)
            pts=np.stack((x+rng.normal(.0,.046,8),np.linspace(.319,ym*.883,8),np.full(8,d)),1)
            m.path(pts,[.004,.009,.011,.008,.005,.007,.005,.001],COAL,4,mat=19)
    m.dress((.0,.037,.0),(w*2.39,.331,d*2.72),shade,cut=.047,weather=.224,mat=11)
    for sign in (-1.,1.):
        x=sign*w*.818
        m.rod((x,.139,-d),(x,ym-.036,-d),.024,MARL,7,.017,tile=1.356,mat=2)
        m.dress((x,.207,-d),(.086,.166,.1),MARL,cut=.017,mat=2)
    p=UP*(ym-.16)-d*Z
    m.rod(p+Z*.031,p-Z*.012,.176,FERROUS,22,**AGED)
    m.torus(p-Z*.019,.163,.018,ALLOY,FACE,26,6,**GILT)
    m.torus(p-Z*.023,.111,.006,COPPER_GREEN,FACE,18,5,**GILT)
    arms=3+kind
    for j in range(arms):
        v=rz(TAU*j/arms)@UP
        m.rod(p-Z*.033,p-Z*.033+v*.134,.021,ALLOY,6,.004,**GILT)
    stud(m,p-Z*.036,-Z,.047,'877964',8)
    if h>1.17:
        # A list of punched days, in irregular groups, worn away at the base.
        pts=[];width=[];col=[]
        for j,y in enumerate(np.arange(.366,h-.737,.103)):
            for i in (-1,1):
                if rng.random()<.26:continue
                pts.append((.096*i,y,-d-.003))
                width.append((rng.uniform(.049,.135),.015,.013))
                col.append(rgb('635546') if j%4 else rgb('9c7041'))
        if pts:m.boxes(pts,width,np.array(col),tile=.667,mat=3,rough=.69)
    if seed%4==0:
        with socket(m,(.0,.187,-d-.04),rx(-.144)):
            for i in (-1,0,1):
                pierced_leaf(m,(.0,.0,.0),X*i*.176+UP*.211-Z*.148,X*.074,Z*-.082,MOSS,False,False)


def memorial(m,centre,h,seed):
    """Additional individual offerings for the closer graves."""
    if seed%5:return
    for k in (0,1):
        x=-.148+.173*k
        z=-.351
        t=.111+.089*((seed+k)%3)
        m.rod((x,-.061,z),(x,t,z),.041,'b3a484',11,.039,mat=2,tile=.373)
        m.rod((x,t,z),(x+.008,t+.043,z),.004,OBSIDIAN,6,mat=19)
        if k==0 and seed%2:
            m.ball((x+.004,t+.049,z),(.016,.036,.016),'ffd38c',8,mat=3,glow=2.681)

"""The Rain Coast landmarks. Mesh and physical clearances are generated together."""
from minster import *
from marches import *
from stonework import vault_panel,weathered
from sanctuary import marker,fire

ALABASTER='c7baa4'
VERDIGRIS='496260'
SALT='b0ad99'
WINE='842d23'
STEEL='605954'
AMBER='eeb85c'
ENAMEL='446b68'
KILN='7b6552'

def solid(bounds,p,w,h,d):
    x,y,z=p
    bounds.append((x-w*.5,x+w*.5,z-d*.5,z+d*.5,y-.44,y+h))

def stone_drum(m,x,y,z,r,h,tint=STONE,n=14):
    m.profile([(y-.48,r),(y+h*.36,r),(y+h*.78,r*.953),(y+h,r*.968)],tint,n,x,z,
              tile=3.88,mat=11,depth=1.28)
    m.rod((x,y+h-.036,z),(x,y+h+.024,z),r*.971,tint,n,mat=0,tile=4.)

def iron_circle(m,r,c=BRASS,kind=0):
    # Hollow calibrated rings, with true gaps between the four meridians.
    m.torus((0,0,0),r,.032*r,c,I,64,7,**BRONZE)
    m.torus((0,0,0),r*.943,.009*r,'ffe3a0',I,54,5,mat=3,metal=.57,glow=.58)
    for j in range(48):
        a=j*TAU/48.
        big=j%6==0
        p=ry(a)@np.array((0.,0.,r))
        m.box(p,(r*(.023 if big else .009),r*.049,r*(.183 if big else .102)),c,ry(a),**BRONZE)
        if big:m.ball(p*1.074,(.046*r,)*3,'b7f7e8' if kind else 'ffcf69',8,mat=3,glow=2.18)
    if kind:
        for s in (-1.,1.):
            m.rod((s*.073*r,0.,0.),(s*.952*r,0.,0.),r*.019,c,10,cap=True,**BRONZE)
            m.rod((s*.65*r,0.,0.),(s*.96*r,0.,0.),r*.062,ORE,10,r*.013,cap=True,**IRON)

def rosette(m,x,y,z,r):
    # Open quatrefoils, no opaque backing. The sky is visible from both aisles.
    turn=rx(PI/2)
    for i,dye in ((1.,COLD),(.89,EDGE),(.33,ALABASTER),(.238,BRASS)):
        m.torus((x,y,z),i*r,(.106 if i==1. else .029)*r,dye,turn,42,7,mat=2)
    for i in range(10):
        a=TAU*i/10.
        p=np.array((math.sin(a),math.cos(a),0.))
        q=np.array((x,y,z))
        m.torus(q+p*r*.648,.199*r,.035*r,ALABASTER,turn,16,6,mat=2)
        m.rod(q+p*r*.315,q+p*r*.478,r*.048,STONE,6,cap=False,mat=2)

def shell(m,kit,bounds,centre,s=1.):
    # The limestone nave is flanked by two bell courts. Four passable portals
    # make the ruin work as a crossroads, with no funnel through the south door.
    X0,Y0,Z0=centre
    home=np.array(centre)
    m.zone=1;m.chunk=2401
    rng=np.random.default_rng(2073)
    def door(x,y,z,a,j,scale=1.):
        dep=(2.36,1.16,.66)[j]*scale
        half=(6.05,3.59,1.85)[j]*scale
        gap=(4.235,2.065,1.1415)[j]*scale
        spring=(5.71,3.1,1.041)[j]*scale
        pos=home+(x,y,z)
        m.at(pos+ry(a)@Z*dep*.5,a,scale)
        vault_panel(m,kit,j)
        if y<1.6:
            for k in (-1,1):
                p=pos+ry(a)@X*(half+gap)*.5*k
                w,d=(half-gap,dep) if abs(math.sin(a))<.5 else (dep,half-gap)
                solid(bounds,p,w,spring+3.,d)
        m.at(home)
    def block(x,z,w,d,height,top=.0):
        m.box((x,(height+top-.73)*.5,z),(w,height-top+.73,d),SALT,mat=1,tile=3.5)
        if top<1.8:solid(bounds,home+(x,0.,z),w,height,d)
        m.box((x,height-.061,z),(w+.26,.24,d+.24),COLD,mat=2,tile=2.43)
    for f in (-1.,1.):
        z=15.4*f
        door(0.,-.26,z,0.,1,1.214)
        for k in (-1.,1.):
            block(5.8*k,z,3.12,1.57,12.16 if f<0 or k>0 else 8.8)
            for i in range(4):
                q=k*(3.61+i*.94)
                h=12.93+.825*math.sin(i*2.1+k)
                m.box((q,h-.62,z),(.91,1.83,1.47),ALABASTER,rz(.04*math.sin(q)),mat=11)
            lancet(m,k*5.77,3.34,z-.83,.62,2.91,True,False)
            if f<0:rag(m,k*5.53,10.8,z-.919,1.65,4.63,k,ENAMEL)
        if f<0:
            # Masonry returned around a real circular opening.
            for k in (-1,1):
                m.box((k*3.48,10.48,z),(1.8,5.84,1.28),SALT,mat=1)
                m.box((k*2.32,13.245,z),(1.44,1.6,1.23),STONE,rz(k*-.5),mat=2)
            m.box((0.,13.82,z),(6.79,1.28,1.37),SALT,mat=1)
            rosette(m,0.,10.39,z-.43,2.59)
            arch(m,0.,11.44,z,5.1,5.38,.84,1.46,SALT,1,True)
            needle(m,0.,16.95,z,.319,2.91)
        else:
            rosette(m,0.,10.,z-.22,2.39)
            arch(m,0.,11.01,z,5.4,5.74,1.,1.19,EDGE,1,True)
        for k in (-1,1):
            # Eroded piers and a broken attached chapel give the back its own silhouette.
            x=k*7.41
            high=15.41+f*2.12-k*1.91
            pillar(m,x,-.24,z,.879,high,SALT)
            needle(m,x,high-.2,z,1.13,4.19)
            solid(bounds,home+(x,0,z),1.94,high,1.94)
    for k in (-1.,1.):
        for j in range(-1,2):
            z=j*7.18
            door(7.42*k,-.16,z,k*PI/2,1)
            if int(k)+j!=1 and j!=1:
                door(7.42*k,6.25,z,k*PI/2,1)
            for s in (-1.,1.):
                if j<1 and s==1:continue
                x=7.42*k;h=8.18+3.73*math.sin(z+k)*.66
                pillar(m,x,-.35,z+3.59*s,.64,h,STONE,False)
                solid(bounds,home+(x,0.,z+3.59*s),1.37,h,1.37)
        for f in (-1.,1.):
            block(7.41*k,13.037*f,1.44,4.47,8.3+f*1.42)
            pillar(m,4.67*k,.0,12.83*f,.523,9.18,EDGE,True)
            solid(bounds,home+(4.67*k,0.,12.83*f),1.19,9.,1.19)
        # A separate arcade wall outside the nave. The bells are in the
        # covered walk, between the two rows, not in a solid tower.
        for j in range(-1,2):
            door(15.92*k,-.19,j*7.18,k*PI/2,1)
        for j in (-1,1):
            h=14.+9.*(j==k)
            lantern(m,13.23*k,-.77,12.77*j,2.04,h,True,j!=k)
            solid(bounds,home+(13.23*k,0.,12.77*j),4.61,h,4.53)
        for j in range(3):
            p=home+np.array((11.81*k,6.56,-10.77+j*7.18))
            m.at(p)
            arch(m,0.,0.,0.,4.143,3.86,.51,.93,STONE,1,False)
            m.at(home)
        # Hanging ironwork, weights and moving bells are individual meshes.
        x,y,z=ORACLES[int(k>0)]
        m.at((x,y,z))
        m.box((0.,5.84,0.),(7.96,.514,.57),'503727',mat=7)
        for dx in (-.23,.23):
            m.rod((dx,3.85,.0),(dx,5.91,.0),.061,ORE,7,**IRON)
        j=int(k>0)
        r=1.01 if not j else .811
        m.at(joint=425+j)
        king_bell(m,.0,-1.98,0.,r,True)
        m.rod((.0,-1.98+1.786*r,.0),(.0,.0,.0),.108,ORE,16,**IRON)
        m.at(joint=606+j)
        with socket(m,(0.,0.,0.),s=r):pendulum(m)
        hook=-1.973*r
        fall=1.17+(.365 if j else .0)
        t=np.linspace(0.,1.,23)
        pts=np.stack((.054*np.sin(5.43*t),hook-fall*t,.041*np.sin(8.63*t)),1)
        braid(m,pts,.036,.199,tone='b49057')
        lower=pts[-1]
        m.torus(lower-UP*.126,.151,.025,BRASS,FACE,38,8,**BRONZE)
        m.torus(lower-UP*.126,.119,.009,'a4bf8d',FACE,38,6,**BRONZE)
        for pt in (pts[0],pts[-1]):
            for a in (-.039,.0,.039):m.torus(pt+a*UP,.043,.014,BRASS,I,13,5,**BRONZE)
        for s in (-1,1):
            m.path([lower+UP*.008,lower+s*X*.061-UP*.126,
                    lower+s*X*.026-UP*.233,lower-UP*.259],.011,'6c6652',6,**BRONZE)
        m.at((x,y,z))
        stone_drum(m,0.,-.73,.0,1.79,.711,ALABASTER)
        m.torus((0.,.046,0.),1.675,.052,'82dbc5',I,36,5,mat=3,glow=1.39)
        m.lamp((0.,3.13,-.736),16.,6.,(.56,.89,.91))
        m.at(joint=427+int(k>0))
        fire(m,0.,.11,.0,.84,True,986)
        m.at(home)
    # Broken flints and trampled floor follow the base of the walls.
    m.at(home)
    rubble=[];rot=[];size=[]
    for j in range(310):
        x,z=rng.uniform(-18.,18.),rng.uniform(-19.,19.)
        if min(abs(abs(x)-7.43),abs(abs(z)-15.4),abs(abs(x)-15.93))>1.9:continue
        if abs(x)<3.61 or abs(z)<2.4:continue
        w=rng.uniform(.13,.671)
        rubble.append((x,w*.065,z));rot.append(ry(rng.random()*6)@rx(rng.uniform(-.55,.55)))
        size.append((w*1.25,w*.59,w))
    m.boxes(rubble,size,'aba292',rot,tile=1.66,mat=11)
    for j in range(-13,14):
        for k in (-1,0,1):
            if rng.random()<.24:continue
            m.box((k*1.21,-.129,j*1.12),(1.19,.288,1.084),SALT,ry(rng.normal()*.037),mat=0)
    m.at(home)
    for u,v in ((-4.,-8.),(4.,8.),(.0,-17.),(-10.,7.),(10.,-7.),(-1.,16.)):
        m.lamp((u,4.1,v),61.,10.,(.881,.776,.516))
    m.at()
    m.chunk=0

def smelter(m,bounds):
    home=np.array(LIGHTHOUSE)
    rng=np.random.default_rng(518)
    m.zone=1;m.chunk=2402
    m.at(home)
    # Eight tapered pilasters around an open core. A floor-sized hole remains
    # clear around the real moving deck. The spiral can be climbed instead.
    for i in range(8):
        a=TAU*(i+.5)/8.
        x,z=4.868*math.sin(a),4.868*math.cos(a)
        m.profile([(-1.84,1.325),(.87,1.195),(1.06,1.13),(5.47,.988),
                   (26.13,.825),(34.1,.684),(37.6,.716),(38.84,1.146)],KILN,9,x,z,mat=1,tile=4.1)
        solid(bounds,home+(x,0.,z),1.861,38.82,1.86)
        for h in (1.,6.1,17.4,27.89,35.31):
            m.torus((x,h,z),.975-.0074*h,.102,STEEL,I,12,5,**IRON)
        for h in (.0,13.,26.):
            an=a-PI/8
            m.at(home+ry(an)@Z*4.43,an)
            arch(m,.0,h+6.06,.0,1.94,3.38,.762,1.59,STONE,1,False)
        m.at(home)
        if i%2==0:
            m.rod((x*.65,.03,z*.65),(x*.65,39.12,z*.65),.084,ORE,8,**IRON)
            rag(m,x,35.06,z,1.95,11.8,1.,WINE)
    # Exposed masonry bands draw an unbroken cylinder around narrow slots.
    for y in (10.1,23.1,36.1):
        p=5.61-y*.023
        for sign in (-1.,1.):
            m.profile([(y-.41,p+sign*.61),(y+.35,p+sign*.81),(y+.72,p+sign*.66),
                      (y+2.21,p+sign*.61),(y+2.73,p+sign*.71)],KILN,36,mat=1,tile=4.6)
        m.torus((0.,y+.57,0.),p+.683,.189,BRASS,I,40,6,**BRONZE)
    # Weathered exterior helical catwalk, three complete 13 m rotations.
    # The same analytic surface is used for collision in Pilgrimage.floor.
    a=np.linspace(0.,TAU*3.,361)
    y=a*13./TAU
    def spiral(r,dy=0.):
        return np.stack((r*np.sin(a),y+dy,-r*np.cos(a)),1)
    inner=spiral(6.06);outer=spiral(8.94)
    st=np.stack(np.broadcast_arrays(a[None,:]*2.06,np.array([[0.],[.84]])),2)
    m.sheet(np.stack((inner,outer)),'c1ad8b',uv=st,normal=UP,mat=9)
    for r in (6.06,8.94):
        m.sheet(np.stack((spiral(r,-.424),spiral(r))),DARK,tiling=(46.,.26),mat=2)
    m.sheet(np.stack((inner,outer))-.424*UP,DARK,uv=st,normal=-UP,mat=1)
    m.path(spiral(8.88,.89)[8:-6],.073,BRASS,6,**BRONZE)
    m.path(spiral(8.88,.39)[8:-6],.041,ORE,5,**IRON)
    for i in range(8,355,5):
        p=outer[i]
        m.rod(p-.37*UP,p+.96*UP,.067,ORE,6,cap=False,**IRON)
        if i%10==8:
            m.rod(p-.266*UP,inner[i]-.286*UP,.134,STEEL,6,cap=False,**IRON)
            v=inner[i].copy();v[1]-=2.14;v[::2]*=.778
            m.rod(v,p-.366*UP,.141,KILN,6,cap=False,mat=7)
    for i,q in enumerate((0.,PI/2,PI,3*PI/2)):
        m.at(home+ry(q)@Z*4.53,q)
        rag(m,0.,9.29,1.,1.32,4.13,1.,WINE)
    m.at(home)
    # Circular crown leaves the 2.28 m lift socket open; south landing meets
    # the last turn of the ramp tangentially.
    for y,n in ((0.,UP),(-.64,-UP)):
        a=np.linspace(0.,TAU,51)
        ring=np.stack((np.sin(a),a*0.,np.cos(a)),1)
        v=np.stack((ring*2.182,ring*6.31))+UP*(LIFT_TOP+y)
        m.sheet(v,EDGE,(11.,1.61),normal=n,mat=0)
    m.box((1.,LIFT_TOP-.286,-7.24),(2.22,.57,3.59),EDGE,mat=2)
    m.torus((0.,38.71,.0),6.23,.395,STONE,I,53,8,mat=1)
    m.torus((0.,38.32,.0),6.11,.107,BRASS,I,53,6,**BRONZE)
    for j in range(20):
        a=TAU*j/20.
        if abs(a-PI)<.48:continue
        x,z=6.11*math.sin(a),6.11*math.cos(a)
        m.box((x,39.58,z),(.74,1.18,.61),SALT,ry(a),mat=1)
        solid(bounds,home+(x,39.,z),.73,1.18,.68)
        if j%4==0:needle(m,x,40.14,z,.54,3.45)
    m.at(WATCH_FIRE)
    marker(m)
    for k in (-1.,1.):
        pillar(m,k*2.8,-.34,0.,.416,6.65,STONE)
        needle(m,k*2.8,6.16,.0,.81,3.9)
        solid(bounds,np.array(WATCH_FIRE)+(k*2.8,0.,0.),.91,7.,.91)
    arch(m,.0,6.35,0.,2.815,3.63,.61,.85,STONE,1)
    m.torus((0.,4.81,0.),1.92,.146,BRASS,rx(PI/2),48,8,**BRONZE)
    solid(bounds,WATCH_FIRE,.76,1.42,.76)
    m.at(joint=430)
    fire(m,0.,1.39,.0,2.17,False,2614)
    iron_circle(m,1.64)
    m.at(WATCH_FIRE)
    m.lamp((.0,2.18,.0),147.,14.,key=430)
    # Opposed shutters cover the empty well. They slide under the flagstones.
    for i,sgn in enumerate((-1.,1.)):
        m.at(joint=460+i)
        for j in range(12):
            off=sgn*(.094+j*.182)
            w=math.sqrt(max(.01,2.19**2-off**2))
            m.box((off,-.101,.0),(.178,.195,2.*w),STEEL,**IRON)
            m.box((off,-.004,.0),(.143,.008,.591),BRASS,**BRONZE)
    m.at(joint=429)
    m.rod((0.,-.59,0.),(0.,.0,0.),2.19,KILN,36,mat=7,tile=2.)
    for r in (.921,1.21,1.994):
        m.torus((0.,.004,0.),r,.053,BRASS,I,32,6,**BRONZE)
    for j in range(4):
        a=TAU*(j+.5)/4.
        p=np.array((math.sin(a),0.,math.cos(a)))
        m.box(p*1.33-.089*UP,(.26,.204,3.15),ORE,ry(a),**IRON)
        m.rod(p*2.,p*2.+UP*1.078,.078,STEEL,8,**IRON)
        m.ball(p*2.+UP*1.066,(.13,)*3,'ffd282',9,mat=3,glow=2.63)
    m.at(home)
    m.lamp((0.,2.3,0.),25.,6.6)
    for s in (-1.,1.):
        for h in (4.,17.,30.):
            m.lamp((s*1.31,h,-4.81),32.,8.1)
            fire(m,s*1.31,h-.13,-4.76,.61,False,41+int(h+s))
            m.rod((s*1.84,h-.46,-4.48),(s*1.3,h,-4.81),.081,ORE,6,**IRON)
    m.at()
    m.chunk=0

def mill(m,bounds):
    x,y,z=WINDMILL
    m.chunk=2403
    m.at(WINDMILL)
    m.profile([(-1.7,4.86),(.82,4.76),(1.21,4.31),(9.41,3.68),(10.24,3.97),
               (14.94,3.41),(15.6,3.74)],SALT,25,mat=1,tile=3.7)
    solid(bounds,WINDMILL,8.11,16.,8.11)
    for j in range(12):
        a=TAU*j/12
        q=ry(a)@np.array([0.,0.,4.426])
        m.rod(q-.48*UP,q*.804+15.39*UP,.198,ORE,7,cap=False,mat=7)
        m.at(np.array(WINDMILL)+q*.865,a)
        if j%2==0:lancet(m,0.,7.39,.0,.474,1.71,True,j==6)
        m.at(WINDMILL)
        p=ry(a)@Z
        m.rod(p*3.951+UP*7.3,p*5.4+UP*9.25,.129,'624331',6,mat=7)
        m.box(p*4.658+UP*9.26,(2.49,.315,1.64),DARK,ry(a),mat=7)
        m.rod(p*5.39+UP*9.34,p*5.39+UP*10.4,.063,ORE,6,**IRON)
    for h,d in ((9.4,5.4),(10.41,5.39),(15.23,3.77),(15.47,3.845)):
        m.torus((0.,h,0.),d,.064 if h<14. else .161,ORE,I,24,6,**IRON)
    needle(m,.0,15.37,.0,3.96,7.12)
    m.rod((0.,13.5,-3.29),(0.,13.5,-6.49),.445,KILN,12,mat=7)
    m.at(joint=431)
    m.rod((0.,0.,.0),(0.,0.,-.84),.74,ORE,13,**IRON)
    m.torus((0.,0.,-.89),.594,.111,BRASS,rx(PI/2),19,6,**BRONZE)
    for s in range(4):
        turn=rz(s*PI/2)
        m.at((0.,0.,0.),turn,joint=431)
        # Turn each whole spar about its axle. Only the cloth flutters.
        for a in (-.17,2.041):
            m.box((a,6.22,-.391),(.116,10.81,.15),DARK,mat=7)
        m.box((.0,5.8,.0),(.33,11.6,.28),'644739',mat=7)
        for j in range(9):
            m.box((.917,3.55+j*.927,-.381),(2.48,.076,.094),BRASS,mat=7)
        a,b=np.meshgrid(np.linspace(-.06,1.97,9),np.linspace(3.49,11.51,41))
        q=np.stack((a,b,-.46-.18*np.sin(a*1.61)*np.sin(b*PI/.932)),2)
        fabric=np.tile(rgb(WINE),(*a.shape,1))
        fabric[:,[0,-1]]=rgb('d69050')
        fabric[[4,5,33,34]]=rgb('c98846')
        cloth=np.stack((.75*np.sin(1.5*a),b*.61),2)
        m.sheet(q,fabric.reshape(-1,3),(1.02,4.23),mat=5,at3=cloth.reshape(-1,2))
    from joinery import brake
    brake(m,WIND_BRAKE)
    solid(bounds,np.array(WIND_BRAKE)+(-.037,.0,.066),1.148,1.83,1.346)
    m.at()
    m.chunk=0

def clockwork(m,bounds):
    m.chunk=2404
    m.at(ARMILLARY)
    # An open instrument above a ring of human-scale sight lines. A rider fits
    # through the centre without being forced to choose an objective.
    for j in range(12):
        a=SIGHT_PIERS[j]
        p=np.array([math.sin(a),0.,math.cos(a)])
        pos=p*13.9
        h=11.4 if j%3!=1 else 19.61
        pillar(m,pos[0],-.46,pos[2],.787,h+.46,STONE,j%3==1)
        solid(bounds,pos+ARMILLARY,1.66,h,1.66)
        if j%3==1:
            m.ball(pos+UP*(h+.32),(.87,)*3,VERDIGRIS,12,**BRONZE)
            m.rod(pos+UP*h,pos+UP*(h+3.),.25,BRASS,9,.012,**BRONZE)
            m.rod(pos+UP*(h-1.2),pos*.864+UP*19.2,.24,BRASS,9,**BRONZE)
            rag(m,pos[0],h-.768,pos[2]-.912,1.36,5.96,1.,ENAMEL)
        else:
            needle(m,pos[0],h,pos[2],.718,3.1)
        gap=(SIGHT_PIERS[(j+1)%12]-a)%TAU
        m.at(np.array(ARMILLARY)+ry(a+gap*.5)@Z*(13.9*math.cos(gap*.5)),a+gap*.5)
        if j not in (0,2,6,11):
            arch(m,.0,8.62,.0,13.9*math.sin(gap*.5),2.73,.53,.939,STONE,2,False)
        m.at(ARMILLARY)
        m.box((p[0]*6.51,.014,p[2]*6.51),(.13,.043,8.18),BRASS,ry(a),**BRONZE)
    for r in (1.87,2.31,7.33,9.98,11.04):
        m.torus((0.,.011,.0),r,.069,BRASS,n=64,k=5,**BRONZE)
    axis=UP*19.2
    for r in (11.841,12.107,12.479):m.torus(axis,r,.124,BRASS,I,107,8,**BRONZE)
    for j in range(12):
        ray=ry(TAU*j/12)@Z
        m.rod(axis+ray*11.729,axis+ray*12.614,.121,STEEL,10,**IRON)
    m.lamp((.0,16.27,.0),327.,18.)
    for s in (-1.,1.):
        m.rod(axis+s*X*10.16,axis+s*X*12.259,.146,BRASS,18,**BRONZE)
        m.torus(axis+s*X*11.781,.398,.096,STEEL,rz(PI/2),29,8,**IRON)
    for j,r in enumerate(ORBIT_RADII):
        m.at(joint=432+j)
        iron_circle(m,r,ENAMEL if j==1 else BRASS)
        for side in (-1.,1.):
            a=(Z if not j%2 else X)*side
            end=ORBIT_RADII[j+1] if j<2 else 1.36
            m.rod(a*r,a*end,.14,STEEL,16,**IRON)
            for h in (.801*r,.845*r,.897*r,r,.098*r+end):
                m.torus(a*h,.189,.064,BRASS,FACE if not j%2 else rz(PI/2),22,7,**BRONZE)
    m.ball((.0,.0,.0),(1.517,)*3,'ffbe4a',42,mat=3,glow=3.171)
    for j in range(3):
        m.torus((.0,.0,.0),1.716+.093*j,.073,BRASS,rx(j*.613)@rz(j*.841),47,6,**BRONZE)
    from joinery import diopter
    for i,p in enumerate((VESPERS,LIGHTHOUSE)):
        a=math.atan2(p[0]-ARMILLARY[0],p[2]-ARMILLARY[2])
        pos=np.array(ARMILLARY)+ry(a)@Z*6.1
        m.at(pos,a)
        for s in (-1.,1.):solid(bounds,pos+ry(a)@X*s*.833,.288,3.14,.288)
        diopter(m,(.0,2.54,.0),i)
    m.at()
    m.chunk=0

def ring_tomb(m,bounds,rng):
    home=np.array(STARFALL)
    m.chunk=2405
    m.at(home)
    for j in range(17):
        if j in (0,4,8,9,12,13):continue
        a=TAU*j/17.
        p=ry(a)@Z*17.1
        r=rng.uniform(.88,1.62)
        h=rng.uniform(5.,17.)
        m.at(home+p,ry(a)@rx(.089))
        m.profile([(-2.,r*1.26),(.4,r*1.19),(1.1,r),(h*.67,.823*r),(h,.734*r),(h+1.34,.069)],
                  '4c4949',7,mat=19,tile=3.6)
        for k in [1.17,2.22,h*.7]:
            m.torus((0.,k,0.),r*(.836 if k>2.3 else .968),.086,BRASS,I,9,5,**BRONZE)
        solid(bounds,home+p,2.05*r,h,2.05*r)
    m.at(home)
    for r in (4.41,7.71,11.35,15.76):m.torus((0.,-.031,0.),r,.105,DARK,n=64,k=5,mat=4)
    # Paired horns of burnt iron above the headland.
    for side in (-1.,1.):
        u=np.linspace(-1.17,1.32,38)
        points=np.stack((10.87*side*np.cos(u),12.74+13.75*np.sin(u),13.56-2.36*np.sin(u)),1)
        m.path(points,np.linspace(1.89,.058,len(points)),DARK,12,mat=19)
        m.path(points-Z*.081,np.linspace(1.824,.013,len(points)),BRASS,11,**BRONZE)
        solid(bounds,home+points[0],3.6,6.,3.61)
    m.at(joint=437)
    for j in range(4):
        m.torus((0.,0.,0.),2.38+j*.37,.048,'ff4719',rz(1.56*j)@rx(.33*j),39,5,mat=3,glow=6.12)
    m.at(home)
    m.lamp((.0,9.,12.),138.,16.,(1.,.232,.048),437)
    m.at()
    m.chunk=0

def conduit(m,bounds,kit):
    # A raised waterway crosses the continent. Every bay has a clear span,
    # even where the lower arches meet the salt marsh.
    m.zone=1
    top=89.
    for j in range(-14,18):
        if j in (-11,-6,-3,1,2,3,4,10,16):continue
        x=12.1*j+4.451;z=-244.
        m.chunk=2430+j//4
        foot=heath_height(x,z)
        if foot>top-13.:continue
        m.at((x,top-11.58,z+1.18))
        vault_panel(m,kit,0)
        m.at((x,top,z))
        m.box((0.,.21,0.),(12.12,.456,3.84),SALT,mat=1)
        for side in (-1.,1.):
            m.box((0.,.98,side*1.684),(12.12,1.22,.41),STONE,mat=2)
        m.at((x+6.05,top,z))
        foot=heath_height(x+6.05,z)
        depth=top-foot
        if depth<=4.:continue
        # Adjacent end piers give a grounded silhouette at the broken bays.
        for sign in (-1,1):
            if sign<0 and j-1 not in (-15,-11,-6,-3,1,2,3,4,10,16):continue
            px=x+6.05*sign;yy=heath_height(px,z)
            height=top-yy-5.
            m.at((px,yy,z))
            m.box((0.,height*.5-3.2,0.),(3.43,height+6.4,3.58),STONE,mat=1,tile=5.42)
            m.box((0.,height-3.24,0.),(4.21,1.287,4.25),EDGE,mat=2,tile=2.65)
            m.profile([(-7.6,3.04),(1.75,2.786),(height*.821,2.132),(height*.976,1.686)],
                      COLD,8,mat=11,tile=4.821)
            solid(bounds,(px,yy-6.,z),5.,height+6.,5.)
            if (j+1)%5==0:
                m.at((px,top+1.52,z))
                lantern(m,0.,-.42,.0,1.57,7.6,False)
        if depth>28.:
            m.at((x,top-23.13,z+1.18))
            vault_panel(m,kit,0)
    m.at();m.chunk=0

def headstones(m,bounds,rng):
    from wayside import stela,memorial
    for j,(centre,n) in enumerate(((TUMULUS,79),(SALT_TOMB,24),(BEARINGS,16))):
        m.chunk=2450+j
        u,y,v=centre
        a=rng.random(n)*TAU
        d=rng.uniform(5.,22.,n)
        for k in range(n):
            x,z=u+d[k]*math.sin(a[k]),v+d[k]*math.cos(a[k])
            if abs(u-x)<3. or abs(v-z)<3.:continue
            if min(math.hypot(x-q,z-p) for q,_,p in (*RELIC_SITES,*HEARTHS))<2.08:continue
            y=heath_height(x,z)
            h=rng.uniform(.97,2.73)
            m.at((x,y,z),ry(.61*rng.normal())@rz(.19*rng.normal()))
            stela(m,h,k,j)
            memorial(m,centre,h,k)
            solid(bounds,(x,y,z),.63,h,.37)
        if j==0:
            y=heath_height(u-7.,v+9.)
            m.at((u-7.,y,v+9.))
            pillar(m,0.,-.41,0.,1.4,17.33,ALABASTER)
            m.torus((.0,20.1,0.),3.09,.41,STONE,rx(PI*.5),32,8,mat=11)
            solid(bounds,(u-7.,y,v+9.),3.24,19.,3.24)
        if j==1:
            m.at(np.array(centre)-Z*5.13)
            for s in (-1.,1.):
                m.profile([(-.53,.44),(2.36,.389),(7.7,.224),(11.43,.018)],ORE,9,5.*s,0.,mat=7)
                rag(m,5.*s,8.74,-.18,4.1,6.2,s,'e7daba')
                solid(bounds,(u+5.*s,centre[1],v-5.13),.81,8.,.81)
    m.chunk=0;m.at()

def outposts(m,bounds,kit,rng):
    for j,(location,height) in enumerate(((RELAY,22.),(QUARRY,19.),(BEARINGS,26.),(FORD,14.))):
        u,y,v=location
        m.chunk=2460+j
        # A linked vocabulary of watch fires, wind markers, and small shelters.
        m.at((u,y-.51,v+5.06))
        vault_panel(m,kit,0)
        for s in (-1,1):
            x,z=u+5.17*s,v+3.92
            solid(bounds,(x,y,z),1.823,11.,2.36)
            m.at((x,y,z))
            pillar(m,.0,-1.3,-1.36,.72,10.9,ALABASTER,False)
            solid(bounds,(x,y,z-1.36),1.57,9.6,1.57)
            rag(m,.0,9.14,-2.18,1.87,4.89,s,ENAMEL if j%2 else RED)
        x,z=u+(-9.66 if j in (1,2,3) else 9.46),v+6.54
        # Preserve interaction space next to the foci and the camp.
        if j==1:x,z=u+10.71,v+10.23
        if j==3:x,z=u+8.51,v+8.61
        if j==0:x,z=u-9.32,v+7.2
        y=heath_height(x,z)
        m.at((x,y,z))
        lantern(m,0.,-1.61,0.,2.47,height,True,j%2==1,False)
        solid(bounds,(x,y,z),5.36,height,5.36)
        m.at((u,location[1],v+4.01))
        m.box((.0,11.24,.0),(12.98,.62,3.33),STONE,mat=2)
        for k in range(7):
            m.box(((k-3)*1.94,11.91,.11),(.924,.796,2.6),SALT,mat=11)
        if j==1:
            # Suspended ore cage and a triangulated lifting jib.
            m.at((u+10.7,location[1],v-4.39))
            m.box((0.,5.68,0.),(.43,12.3,.515),'684e39',mat=7)
            m.box((-3.73,11.41,0.),(9.64,.64,.515),'644534',mat=7)
            m.rod((-8.,11.41,0.),(.0,5.,0.),.279,'654739',8,mat=7)
            from wayside import bucket
            m.rod((-7.,11.41,-.411),(-7.,11.41,.411),.127,STEEL,17,**IRON)
            for side in (-1.,1.):
                m.torus((-7.,11.41,.29*side),.347,.097,BRASS,FACE,27,7,**IRON)
                m.rod((-7.,11.41,.26*side),(-7.,11.41,.32*side),.36,STEEL,23,**IRON)
            bucket(m)
            solid(bounds,(u+10.7,location[1],v-4.39),.51,11.,.52)
    m.at();m.chunk=0

def embers(m,bounds,kit):
    from votive import coals,token
    # Found sites grow a column of warm light. Unvisited ones have only embers.
    for i,p in enumerate(HEARTHS):
        m.chunk=2470+i
        m.at(p)
        solid(bounds,p,.883,.83,.881)
        m.profile([(-.44,.779),(.12,.81),(.24,.69),(.512,.59),(.573,.665),(.65,.67)],
                  COLD,42,mat=2,tile=2.3)
        m.rod((.0,.605,.0),(.0,.655,.0),.657,'6b331c',42,mat=3,glow=.61)
        for ring in (.839,1.131):
            m.torus((.0,.071,.0),ring,.051,BRASS,I,57,8,**BRONZE)
        coals(m,i)
        m.lamp((.0,1.35,.0),46.,8.,key=441+i)
        m.at(joint=441+i)
        fire(m,.0,.688,.0,1.12,False,58+i)
        m.torus((0.,2.119,0.),.32,.024,'ffd68a',rx(PI/2),22,5,mat=3,glow=4.37)
        m.rod((.0,1.476,.0),(.0,2.617,.0),.025,'ffc455',7,mat=3,glow=4.)
    for k,p in enumerate(RELIC_SITES):
        m.chunk=2480+k
        m.at(p)
        marker(m)
        solid(bounds,p,.681,1.4,.684)
        m.lamp((.217,2.247,-.59),6.43,2.78,(1.,.742,.337),key=451+k)
        m.at(joint=451+k)
        token(m,k)
    m.at()
    m.chunk=0

def passmarks(m,bounds,rng):
    # Broken gate at spawn. Keep the horizon between the two columns unobscured.
    x,y,z=OVERLOOK
    m.chunk=2491
    for s in (-1.,1.):
        x=s*5.65
        m.at((x,y,z+2.469))
        h=5.19+2.37*s
        pillar(m,.0,-.281,.0,.821,h,STONE,True)
        solid(bounds,(x,y,z+2.469),1.674,h,1.674)
        if s>0:
            rag(m,-.347,h-.364,-1.118,2.35,5.13,-1.,WINE)
            m.torus((0.,h+.796,.0),.911,.171,SALT,rx(PI/2),28,6,mat=1)
        for j in range(3):
            m.box((s*(.65+j*.76),.23,.43),(.754,1.15,1.18),DARK,ry(rng.normal()*.26),mat=11)
    # Worn mile markers rhythmically hint at the route without projecting UI into the world.
    for j,(name,width,line) in enumerate(COAST_ROADS):
        for i,(a,b) in enumerate(zip(line,line[1:])):
            if (j+i)%2 and j!=0:continue
            length=math.dist(a,b)
            if length<27.:continue
            dx,dz=b[0]-a[0],b[2]-a[2]
            d=math.hypot(dx,dz)
            s=(-1. if (i+j)%3 else 1.)*(width*1.1+1.26)
            x,z=(a[0]+b[0])*.5+s*dz/d,(a[2]+b[2])*.5-s*dx/d
            y=heath_height(x,z)
            if y<15.7:continue
            m.chunk=2492+j
            m.at((x,y,z),math.atan2(dx,dz))
            height=rng.uniform(1.7,4.351)
            m.profile([(-1.4,.426),(.3,.437),(.46,.349),(height-.311,.211),(height,.111),(height+.376,.017)],
                      DARK,6,mat=11,tile=2.31)
            m.torus((.0,height-.173,.0),.262,.043,'ffd186',rx(PI/2),12,5,mat=3,glow=1.84)
            if (i+j)%3==0:rag(m,.0,height-.43,-.221,.762,1.581,1.,WINE)
            solid(bounds,(x,y,z),.622,height,.624)
    m.at();m.chunk=0

def landmarks(m,kit,bounds):
    rng=np.random.default_rng(39214)
    m.zone=1;m.at()
    shell(m,kit,bounds,VESPERS)
    smelter(m,bounds)
    mill(m,bounds)
    clockwork(m,bounds)
    ring_tomb(m,bounds,rng)
    conduit(m,bounds,kit)
    headstones(m,bounds,rng)
    outposts(m,bounds,kit,rng)
    embers(m,bounds,kit)
    from wayside import workyards
    workyards(m,bounds)
    passmarks(m,bounds,rng)
    m.at();m.chunk=0

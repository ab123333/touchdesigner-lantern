"""Furniture for the coastal observatory and the abandoned convoy approach."""
from reaches import *
from survey import sample
from geometry import rgb

def creeper(m,p,rng,height,side=1.,count=5):
    """Pendulous salt vines anchored to a cornice. Each leaf has a faceted keel."""
    points=[];faces=[];dyes=[];breeze=[]
    ochre=np.array([[107,86,32],[148,92,37],[100,94,48],[55,59,31],[95,79,28],[130,107,46]],float)
    for k in range(count):
        x,y,z=p
        start=np.array([x+rng.uniform(-.54,.54),y,z])
        h=rng.uniform(.46,1.2)*height
        n=max(5,int(h*3.9))
        strand=[]
        for j,a in enumerate(np.linspace(.0,1.,n)):
            q=start+np.array([side*(.29*math.sin(a*9.+k)+a*.23),-h*a,.14*math.cos(a*4.+k)])
            strand.append(q)
            for s in (-1.,1.):
                if rng.random()<.17:continue
                spread=rng.uniform(.14,.444)*(.65+.35*(1.-a))
                axis=ry(.433*s)@np.array([s*spread,-.772*spread,-.068])
                v0=q-Z*.16
                stem=v0+axis*.51-Z*.064
                width=spread*.38
                c=ochre[rng.integers(0,len(ochre))]*rng.uniform(.79,1.34)
                k0=len(points)
                points.extend((v0,stem+UP*width,stem-Z*.071,stem-UP*width,v0+axis))
                faces.extend(((k0,k0+1,k0+2),(k0,k0+2,k0+3),(k0+1,k0+4,k0+2),(k0+2,k0+4,k0+3)))
                dyes.extend((c*.69,c,c*1.13,c*.785,c*1.09))
                breeze.extend([(w,j*.81+q[0]) for w in (0.,.092,.063,.119,.225)])
        m.path(strand,np.linspace(.031,.012,n),'474125',4,mat=7)
    v=np.array(points)
    if len(v):
        n=np.broadcast_to(-Z+.25*UP,v.shape)
        m.add(v,np.array(faces),n,v[:,:2]*2.1,np.array(dyes),mat=5,at3=np.array(breeze))

def stanchion(m,bounds,x,y,z,h,s,rng):
    m.at((x,y,z))
    bottom=heath_height(x,z)-y-1.6
    m.box((0.,(h+bottom)*.5,0.),(1.87,h-bottom,2.66),STONE,mat=1)
    m.box((.0,h-1.41,.0),(2.43,.44,3.1),COLD,mat=2)
    m.box((.0,h-.64,.0),(2.04,1.26,2.77),EDGE,mat=11)
    m.box((.0,h,.0),(2.46,.19,3.23),EDGE,mat=2)
    solid(bounds,(x,bottom+y,z),1.92,h-bottom+.15,2.64)
    for k in (-1.,1.):
        u=k*.881
        pillar(m,u,bottom,-1.16,.241,h-bottom-.242,SALT,False)
        needle(m,u,h,-1.16,.392,2.77+1.34*rng.random())
        needle(m,u,h,1.19,.317,2.76)
    # Carved pinnacles, open niche, pierced canopy and a pendant brass plumb.
    m.at((x,y+h,z))
    for k in (-1.,1.):
        for f in (-1.,1.):pillar(m,k*.672,.73,f*.672,.167,1.91,SHELLSTONE,False)
    m.box((.0,2.84,.0),(1.818,.31,1.818),IRONSLATE,mat=2)
    needle(m,.0,2.97,.0,.961,rng.uniform(3.15,5.41))
    m.rod((.0,2.745,.0),(.0,.42,.0),.031,BRASS,7,**BRONZE)
    m.profile([(.39,.011),(.74,.282),(1.46,.314),(1.88,.079)],VERDIGRIS,9,mat=3,metal=.531)
    m.torus((.0,.842,.0),.32,.054,BRASS,n=12,**BRONZE)
    m.at((x,y,z))
    if s:
        lancet(m,.0,h-7.31,-1.38,.68,4.539,True,False)
        for f in (-1.,1.):m.rod((f*.73,h-7.56,-1.713),(f*.73,h-1.68,-1.713),.066,BRASS,7,**BRONZE)
        rag(m,.0,h-1.456,-1.84,1.44,5.832,s,VERDIGRIS if s>0 else WINE)
    creeper(m,(s*.53,h-.092,-1.688),rng,rng.uniform(1.64,4.14),s or 1,4)
    m.at()

SHELLSTONE='bfad8e'
IRONSLATE='646158'

def pavement(m,rng):
    # Actual individual low-profile paving aligned to the sampled ground plane.
    # Leave more exposed heath between the two ends of the approach.
    m.at()
    from geometry import flagstones
    layers=[];tints=[]
    def slab(x,z,length,width,a,dye,depth):
        ring=[]
        for dx,dz in ((-1,-.71),(-.83,-1),(.74,-1),(1,-.79),(1,.87),(.79,1),(-.83,1),(-1,.74)):
            u=.503*width*dx*rng.uniform(.864,1.014)
            v=.503*length*dz*rng.uniform(.896,1.04)
            xx=x+u*math.cos(a)+v*math.sin(a)
            zz=z-u*math.sin(a)+v*math.cos(a)
            ring.append((xx,heath_height(xx,zz)+depth,zz))
        # The lip is lightly chipped rather than extruding the top texture.
        q=np.array(ring)
        inward=(np.array([x,.0,z])-q)*np.array([1.,0.,1.])
        chips=.5+.5*np.sin(q[:,0]*83.+q[:,2]*49.)
        edge=q+inward*(.051+.036*chips[:,None])
        layers.append([q-.27*UP,q-.038*UP,
                       q+.027*inward-(.011+.009*chips[:,None])*UP,edge])
        tints.append(np.array([.41,.638,.871,1.023])[:,None,None]*dye)
    for k in range(46):
        z=-614.1+k*.948
        centre=16.-35.*(z+625.)/57.
        for j in range(-3,4):
            if rng.random()>(.65 if -602.<z< -582. else .33):continue
            u=j*1.064+rng.uniform(-.17,.172)
            x=centre+u
            if abs(z+592.)<3.43 and abs(x+4.26)>4.78:continue
            slab(x,z,.83,1.022,rng.uniform(-.19,.153),rgb('867d6f')*rng.uniform(.64,1.24),rng.uniform(.018,.077))
    for k in range(86):
        a=rng.random()*TAU
        r=rng.uniform(1.21,5.71)
        slab(-3.51+r*math.sin(a),-706.+r*math.cos(a),rng.uniform(.28,.68),rng.uniform(.41,.86),a,
             rgb('9f8c79')*rng.uniform(.69,1.16),rng.uniform(.018,.062))
    flagstones(m,layers,tints,11,1.934,rough=.841,depth=1.32)

def wreckage(m,bounds,rng,terrain):
    # Splintered limestone spreads downwind of missing wall sections.
    points=[];sizes=[];rots=[];tints=[]
    for x,z,r,count in ((-33.,-593.,7.6,148),(8.,-598.,8.6,176),(27.,-589.,7.93,184),
               (-32.,-611.,10.,76),(-19.,-595.,4.33,115),(-9.,-605.,4.79,95),(17.,-613.,8.78,115),
               (-4.,-576.,3.24,53),(-49.,-558.,6.1,69),(29.,-551.,6.36,52),
               (-8.6,-706.,5.39,72),(11.,-705.,6.31,91),(6.32,-689.,4.16,56)):
        u,v=rng.normal(size=(2,count))
        u=x+u*r*.454;v=z+v*r*.41
        dist=sample(terrain['road'],u,v)
        dx,dz=u-x,v-z
        radius=np.hypot(dx,dz)/r
        keep=(dist>1.821)&(radius<1.07)
        for i in np.flatnonzero(keep):
            xx,zz=u[i],v[i]
            if abs(zz+553.)<3. and -53.<xx< -20.:continue
            if abs(zz+547.)<3. and .0<xx<33.:continue
            if abs(zz+592.)<2.77 and abs(xx+4.26)<6.1:continue
            q=(.211+.871*rng.random()**2)*max(.176,1.-radius[i])*(1. if dist[i]>3.36 else .281)
            w,d=q*rng.uniform(.74,1.433),q*rng.uniform(.391,.996)
            h=q*rng.uniform(.217,.758)
            y=heath_height(xx,zz)
            rot=ry(rng.uniform(-.51,.51)+rng.integers(0,3)*PI*.5)@rx(rng.uniform(-.65,.71))@rz(rng.uniform(-.34,.34))
            points.append((xx,y+.034*q,zz));sizes.append((w,h,d));rots.append(rot)
            tints.append(rgb(SALT if i%4 else DARK)*rng.uniform(.511,1.03))
            if h>.68:solid(bounds,(xx,y-.26,zz),w*.81,h*.84,d*.81)
    m.boxes(points,sizes,np.array(tints),rots,tile=2.36,mat=1)

def bower(m,kit,bounds,rng):
    # An open loggia screens the right tower. Each bay remains passable.
    for k,(x,z,az,scale) in enumerate(((-19.65,-603.55,-.37,.85),(-25.481,-607.798,-.37,1.04),
            (-33.64,-611.17,-.37,1.03),(15.67,-604.1,.273,.807),(32.7,-611.3,.277,.945))):
        y=heath_height(x,z)-1.49
        m.at((x,y+1.79,z),az,scale)
        vault_panel(m,kit,5)
        for s in (-1.,1.):
            q=m.loc((4.396*s,.0,-.948))
            m.box((4.396*s,-1.96,-.948),(1.919,4.01,1.843),STONE,mat=1)
            solid(bounds,(q[0],q[1]-4.14,q[2]),2.11*scale,10.5*scale,2.063*scale)
            pillar(m,4.396*s,-2.,-1.74,.562,12.53,IRONSLATE)
            needle(m,4.396*s,10.58,-1.74,.787,(4.83 if s<0 else 2.763))
            if k%2:rag(m,4.396*s,9.3,-2.576,1.416,5.9,s,WINE)
        m.box((.0,10.641,-.914),(10.74,.43,2.113),SHELLSTONE,mat=11)
        for j in range(-4,5):
            if (k+j)%5==0:continue
            h=(.468+.146*math.cos(2.3*j))*(1.+.8*(j%2))
            m.box((j*1.11,10.79+h*.5,-1.),(1.06,h,1.052),STONE,rz(.02*j),mat=2)
        creeper(m,(rng.uniform(-3.1,2.4),10.84,-2.06),rng,3.8,1.,6)
    m.at()

def lanterns(m,bounds,rng):
    # A three-lantern chain leads the rider to the gate opening and the
    # opposite pair continue towards the west stair, off the main route.
    for j,(x,z,h) in enumerate(((-1.7,-610.,3.8),(12.84,-610.,4.2),(-11.556,-589.,3.14),
                         (4.15,-597.,4.4),(-22.51,-574.,3.2),(-27.,-561.,2.61),
                         (23.65,-621.,2.43),(6.32,-623.,2.28))):
        y=heath_height(x,z)
        m.at((x,y,z))
        m.profile([(-.93,.731),(.185,.661),(.4,.48),(.491,.383),(.61,.331),
                   (h-.674,.196),(h-.551,.386),(h-.422,.46)],'8a7861',10,mat=11,tile=2.76)
        solid(bounds,(x,y-.72,z),.86,h+1.,.86)
        for a in np.arange(5)*TAU/5.:
            v=ry(a)@Z
            m.rod(v*.43+UP*(h-.43),v*.301+UP*(h+.512),.035,ORE,n=6,**IRON)
        m.ball((.0,h,.0),(.184,.323,.184),'ffb744',n=10,glow=5.34,mat=3)
        m.profile([(h+.451,.431),(h+.497,.471),(h+.69,.14),(h+.871,.014)],ORE,9,**BRONZE)
        m.lamp((.0,h,.0),87.,4.66,(1.,.511,.187))
        if j in (1,3,6):rag(m,.0,h-.782,-.417,.695,h-.91,1.-2.*(j==1),ENAMEL)
    m.at()

def detail_pass(m,kit,bounds,terrain):
    rng=np.random.default_rng(434222)
    m.zone=1;m.at()
    m.chunk=2691
    bower(m,kit,bounds,rng)
    # Hide the pier junctions while keeping the missing bay exposed from both sides.
    for u,height,s in ((-48.842,19.15,1.),(-40.22,18.67,0.),(-29.51,17.23,-1.),
             (-24.913,19.01,1.),(-13.289,22.35,-1.),(4.651,22.35,1.),(18.22,20.6,0.),(29.55,19.08,-1.)):
        m.chunk=2692+(u>0.)
        stanchion(m,bounds,u,85.37-height,-594.396,height,s,rng)
    # Slightly crumbled, planted returns above the approach.
    m.chunk=2694
    for x in (-50.,-42.33,-28.7,-23.,-16.4,5.62,11.62,25.17,30.):
        creeper(m,(x,85.28,-594.419),rng,4.566,1.,8)
        creeper(m,(x,85.16,-589.54),rng,3.74,-1.,6)
    m.at()
    m.chunk=2695
    lanterns(m,bounds,rng)
    m.chunk=2696
    wreckage(m,bounds,rng,terrain)
    m.chunk=2697
    pavement(m,rng)
    m.at()
    m.chunk=0

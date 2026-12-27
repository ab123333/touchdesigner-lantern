"""Locally authored interactions and what remains around them.

The handbell hanging under a rib, sockets for the eclipse, pilings of the
sunken town and the mill's wheel train are measured in the game's metre frame.
Nothing mounted on a working mechanism is attached to a screen or the camera.
"""
from reaches import *
from sanctuary import relic
from smoke import combustion,cloud
from survey import sample

TORN='785f45'
PALE='d0bb96'
FERRIC='794e39'
BRIGHT='d09745'
TIN='776f61'
DROSS='383128'
BURNT='372b28'
OLD='5d4031'
LIMESTONE='a79980'
FORGED=dict(mat=28,metal=.691,rough=.578,depth=.928)
PATINA=dict(mat=27,metal=.798,rough=.552,depth=.646)
CLOTH=dict(mat=23,rough=.819,depth=1.22)
SLATE=dict(mat=2,rough=.824,depth=1.127)

def links(m,points,r=.048,wire=.012,dye=TIN,n=9,mesh=3):
    track=np.asarray(points,dtype=float)
    dist=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(track,axis=0),axis=1))]
    count=max(2,round(dist[-1]/(1.414*r)))
    steps=np.linspace(.0,dist[-1],count)
    pts=np.stack([np.interp(steps,dist,k) for k in track.T],1)
    axis=unit(np.gradient(pts,axis=0))
    across=unit(np.cross(axis,np.where((np.abs(axis[:,0])>.73)[:,None],Z,X)))
    ortho=unit(np.cross(across,axis))
    # Split the chain in alternate perpendicular rings.
    even=(np.arange(count)%2==0)[:,None]
    width=np.where(even,across,ortho)
    normal=np.where(even,ortho,across)
    phi=np.linspace(.0,TAU,n+1)[None,:,None,None]
    theta=np.linspace(.0,TAU,6)[None,None,:,None]
    loop=np.cos(phi)*axis[:,None,None]+np.sin(phi)*width[:,None,None]
    normals=np.cos(theta)*loop+np.sin(theta)*normal[:,None,None]
    p=pts[:,None,None]+r*loop+wire*normals
    uv=np.stack(np.meshgrid(np.linspace(.0,.18,6),np.linspace(.0,.582,n+1)),2)
    m.add(p,lattice(6,n+1)+np.arange(count)[:,None,None]*6*(n+1),normals,
          np.tile(uv,(count,1,1)),dye,mat=mesh,metal=.694,rough=.557,depth=.716)

def arcade(m,start,end,reach,r,hue=STONE):
    start,end=np.asarray(start),np.asarray(end)
    k=np.linspace(.0,1.,32)
    line=start+np.outer(k,end-start)+np.outer(reach*np.sin(k*PI)**.681,UP)
    m.path(line,r,hue,10,**SLATE)
    side=unit(np.cross(end-start,UP))
    for sign in (-1.,1.):
        m.path(line+(side*sign-UP)*r*.719,r*.434,EDGE,7,**SLATE)
    for j in (4,9,13,17,21,28):
        m.rod(line[j-1],line[j],r*1.22,TIN,9,mat=10,tile=1.818)
        m.ball(line[j]-UP*r,(r*.677,r,r*.677),SALT,7,**SLATE)

def candles(m,where,groups,rng,scale=1.):
    """Streams of wax and low drifts of burnt-out tapers on the paving."""
    x,y,z=where
    m.rod((x,y-.018,z),(x,y+.019,z),.558*scale,'715944',17,.548*scale,**FORGED)
    for j in range(groups):
        a=TAU*j/1.618
        q=np.array(where)+(ry(a)@Z*.134*math.sqrt(j)*scale)+UP*.017
        h=rng.uniform(.123,.477)*scale
        r=rng.uniform(.027,.076)*scale
        wick=q+UP*h
        m.rod(q,wick,r,PALE if j%3 else '95734f',9,r*.91,tile=.319,mat=24)
        m.rod(wick,wick+UP*.037,.006,'27201c',4,mat=7)
        if j%3!=1:
            wax=wick+ry(a)@Z*(r*.936)
            m.rod(wax,wax-UP*h*.649,.009,PALE,5,.016,mat=25)
        if j in (0,2,3,6,9,11):
            combustion(m,wick,.036,.137*scale,531+j,False,3.67,True)
            m.ball(wick+UP*.026,(.015,.031,.015),'ffbd53',6,mat=3,glow=3.2)
    m.lamp((x,y+.52*scale,z),5.47*scale,3.81*scale,(1.,.464,.193))

def rose_window(m,rear):
    # A circular ring sits on the crown of the arch and is tied into the
    # external pilasters at spring height with spokes and broken spandrels.
    z=15.4 if rear else -15.4
    center=np.array([0.,10. if rear else 10.39,z])
    r=2.439 if rear else 2.6
    for side in (-1.,1.):
        m.torus(center+Z*.641*side,r+.032,.27,LIMESTONE,rx(PI*.5),59,9,**SLATE)
        m.torus(center+Z*.887*side,r-.126,.083,PALE,rx(PI*.5),51,6,mat=10)
        for j in range(16):
            theta=j*TAU/16.
            v=rz(theta)@UP
            p=center+Z*side*.792+v*(r+.167)
            m.box(p,(.713,.346,.427),GRANITE if j%3 else STONE,rz(theta),mat=2,tile=1.64)
        for s in (-1.,1.):
            if rear:
                for i,h in enumerate((7.96,8.49,9.073,9.578,10.115,10.562,11.034,11.459,11.889)):
                    span=math.sqrt(max(.0,(r+.031)**2-(h-10.)**2))
                    if i==7 and s<0:continue
                    w=4.613-span
                    m.box((s*(span+w*.5),h,z+.317*side),(w,.567,.828),LIMESTONE,
                          rz(.018*math.sin(i*3.41)),mat=1,tile=3.42)
            m.rod((s*4.362,1.251,z+.788*side),(s*4.362,11.91,z+.788*side),
                  .351,GRANITE,14,.259,tile=3.21,mat=10)
            for h in (3.844,7.913,8.273,11.762):
                m.box((s*4.371,h,z+.84*side),(.736,.281,1.074),SALT,mat=2)
            for j in range(5):
                p=center+(s*(2.799+j*.316),-.722+.233*j,side*.846)
                m.rod(p-UP*.711,p+UP*1.491,.103,SALT,8,.079,mat=2,tile=1.86)
            m.rod((s*1.274,12.144,z+.316*side),(s*3.211,14.01,z+.316*side),
                  .281,STONE,8,.194,mat=1)
        m.box((.0,7.724,z+side*.494),(8.637,.417,1.292),STONE,mat=2,tile=3.)
    for i in range(-3,4):
        if i in (-2,1) and rear:continue
        h=13.19+.731*math.cos(i*.682)
        m.box((i*.813,h,z),(.846,.863,1.27),SALT,rz(.033*i),mat=11)
        if i%2==0:m.rod((i*.813,h,z),(i*.773,h+.97,z),.214,STONE,7,.033,mat=2)

GRANITE='938e84'

def nave(m,bounds,haven):
    home=np.array(VESPERS)
    rng=np.random.default_rng(5221)
    m.zone=1
    m.chunk=2981
    m.at(home)
    for rear in (False,True):rose_window(m,rear)
    for j,dz in enumerate((-10.77,-3.59,3.59,10.77)):
        # A vault bay is still open to the sky where its southern rib fell.
        if j!=1:arcade(m,(-7.421,9.19,dz),(7.42,9.19,dz),6.82,.262)
        if j<3 and j!=1:
            arcade(m,(-7.422,9.04,dz),(7.42,9.04,dz+7.18),7.037,.164)
            arcade(m,(7.422,9.04,dz),(-7.42,9.04,dz+7.18),7.037,.164)
            m.ball((.0,16.032,dz+3.59),(.511,.693,.514),LIMESTONE,11,**SLATE)
        for s in (-1.,1.):
            x=6.821*s
            pillar(m,x,-.089,dz,.535,9.281,GRANITE)
            for sign in (-1.,1.):
                pillar(m,x-.341*s,-.11,dz+sign*.312,.184,8.776,LIMESTONE,False)
            solid(bounds,home+(x,.0,dz),1.149,9.28,1.219)
            for k in (1.,2.,3.):
                q=np.array((x-.223*s,.0,dz))+.391*X*s*math.cos(k)
                m.box(q+UP*(2.341+k*.28),(.743,.195,1.08),LIMESTONE,ry(k*.093),mat=2)
            candles(m,(x-s*.797,.0,dz-.286),8,rng,.913)
            if j in (0,3):
                p=np.array([x-.932*s,.0,dz])
                m.profile([(-.111,.89),(.216,.878),(.33,.726),(1.137,.713),(1.26,.834),(1.396,.813)],LIMESTONE,9,
                          p[0],p[2],tile=2.71,**SLATE)
                solid(bounds,home+p,1.47,1.423,1.481)
                relic(m,haven,'gothic_statue',12,1.39,home+p+UP*1.398,s*PI*.5,'b0a38b')
                m.at(home)
            # A few leaning, split pew ends are still attached to the wall.
            if j in (1,2):
                p=np.array((x-s*1.826,.0,dz))
                m.box(p+UP*.483,(2.419,.166,.642),TORN,rz(.037*s),mat=7,tile=1.833)
                m.box(p+UP*.754+Z*.276,(2.321,.509,.08),OLD,rx(.211),mat=7)
                for t in (-1.,1.):
                    m.box(p+UP*.181+X*t*.937,(.245,.731,.641),OLD,rz(.136*s*t),mat=7)
                    q=p+X*1.136*t+Z*.297
                    m.rod(q+UP*.116,q+UP*1.098,.074,DROSS,8,.131,mat=7)
                    m.ball(q+UP*1.137,(.136,.17,.136),BRASS,8,**FORGED)
                solid(bounds,home+p,2.263,.89,.678)
                if j==2:
                    candles(m,(p[0]+.591*s,.571,p[2]-.07),5,rng,.523)
    for x,dz in ((.0,7.18),(.0,-7.18)):
        p=np.array((x,10.3,dz))
        links(m,[p-UP*.121,p+UP*5.911],.084,.019)
        for j in range(3):
            a=j*TAU/3.
            links(m,[p,ry(a)@Z*1.916+p-UP*1.736],.053,.011)
        for r in (1.816,1.98):
            m.torus(p-UP*1.736,r,.073,TORN,I,39,6,**FORGED)
        for k in range(12):
            a=TAU*k/12.
            q=p+ry(a)@Z*1.898-UP*1.739
            m.rod(q,q+UP*.341,.056,PALE,8,mat=25)
            combustion(m,q+UP*.276,.086,.314,823+k,False,4.,True)
            m.rod(q,q-UP*.43,.097,OLD,7,.012,**FORGED)
        m.lamp(p-UP*1.437,77.,10.,(1.,.534,.229))
    # Worn central processional carpet. Cut-outs expose the road stones.
    u,v=np.meshgrid(np.linspace(-1.,1.,39),np.linspace(-1.,1.,161))
    p=np.stack((u*1.273+.068*np.sin(v*7.71),.039+.013*np.sin(13.*u+23.*v),
                v*12.67+.113*np.sin(17.74*u)),2)
    trim=(abs(abs(u)-.836)<.039)|(abs(abs(u)-.667)<.023)
    knot=(abs(np.cos(v*61.)-np.cos(u*7.61))<.17)&(abs(u)<.65)
    c=np.where((knot|trim)[...,None],rgb('977a49'),rgb('532823'))
    n,t=grid_normal(p)
    f=lattice(u.shape[1],u.shape[0])
    keep=(rng.random(u.shape)>.07*abs(u)**4)&(abs(v)<.931+.057*rng.random(u.shape))
    for i in range(26):
        keep&=((u-rng.uniform(-1.,1.))/.093)**2+((v-rng.uniform(-1.,1.))/.043)**2>1.
    m.add(p,f[keep.ravel()[f].all(axis=1)],n,np.stack((u*.91,v*7.18),2),c.reshape(-1,3),tan=t,**CLOTH)
    m.at()
    m.chunk=0

def dial(m,centre,radii,seed,broken=False):
    """Cut arcuate tiles on a staggered polar bond. The same centre cut
    marks both astronomers' instruments but the eclipse has buckled."""
    m.at(centre)
    rng=np.random.default_rng(seed)
    size=111
    floor='66554a' if broken else 'ac9d87'
    for i,(inner,outer) in enumerate(zip(radii,radii[1:])):
        div=max(9,round(TAU*(inner+outer)*.5/(1.322 if broken else 1.714)))
        angles=(np.arange(div+1)+rng.uniform(-.42,.42)+rng.uniform(-.087,.087,div+1))*TAU/div
        angles[-1]=angles[0]+TAU
        skipped=rng.random(div)<(.27 if broken else .091)
        rows=[]
        for j,(a,b) in enumerate(zip(angles,angles[1:])):
            if skipped[j]:continue
            r=np.linspace(inner+.025,outer-.022,4)[:,None]
            u=np.linspace(a+.013/outer,b-.017/outer,6)[None,:]
            d=rng.uniform(.034,.087) if broken else rng.uniform(.014,.043)
            if broken:d+=rng.uniform(-.037,.058)
            h=d+.011*np.sin(u*27.+r*.62)+(.019 if broken else .008)*rng.normal(size=(4,6))
            p=np.stack((r*np.sin(u),h,r*np.cos(u)),2)
            p[:,:,[0,2]]+=rng.uniform(-.017,.017,(4,6,2))
            rows.append(p)
        if not rows:continue
        for p in rows:
            col=rgb(floor)*rng.uniform(.738,1.116)
            m.sheet(p,col,normal=UP,uv=p[:,:,[0,2]]/(2.18 if broken else 3.16),
                    mat=19 if broken else (8 if i%3 else 0),depth=1.19,rough=.692)
            boundary=np.concatenate((p[0],p[1:,-1],p[-1,-2::-1],p[-2::-1,0]))
            u=boundary.copy()
            u[:,1]=-0.086
            m.sheet(np.stack((u,boundary)),col*.637,(1.71,.09),mat=19 if broken else 2)
    m.at()

def fall(m,bounds):
    m.zone=1
    m.chunk=2982
    site=np.array(STARFALL)
    rng=np.random.default_rng(77991)
    dial(m,site,[.23,1.41,2.483,3.471,4.291,4.568,5.765,6.712,7.531,7.911,9.175,
                10.351,11.166,11.743,12.662,13.881,14.843,15.48,16.66],887,True)
    m.at(site)
    # Glowing faults from the first impact. Fractures stop short of the foot
    # of the outer pylons and splay into tributaries, never a perfect circle.
    for i in range(19):
        a=i*TAU/19.+rng.uniform(-.115,.12)
        q=ry(a)@Z
        side=ry(a)@X
        steps=np.arange(rng.integers(13,26))
        spread=np.cumsum(rng.uniform(-.231,.233,len(steps)))
        dist=np.linspace(rng.uniform(2.7,7.9),rng.uniform(12.3,17.2),len(steps))
        axis=dist[:,None]*q+UP*.059+spread[:,None]*side
        m.path(axis,np.linspace(.049,.014,len(axis)),BURNT,5,mat=19)
        m.path(axis+.022*UP,np.linspace(.029,.006,len(axis)),'bc4d1e',4,mat=3,glow=1.227)
        if i%2==0:
            cut=axis[6]
            curl=np.column_stack([np.linspace(.0,1.461,7),np.zeros(7),np.linspace(.0,.617,7)])
            curl[:,0]+=np.sin(np.arange(7)*2.)*.141
            m.path(cut+curl@ry(a).T,np.linspace(.018,.004,7),'ca5d19',4,mat=3,glow=.981)
    # Broken iron bindings around a pair of enormous fossil jaws.
    for s in (-1.,1.):
        def spine(a):return np.array([s*10.87*math.cos(a),12.74+13.75*math.sin(a),13.56-2.36*math.sin(a)])
        for i,a in enumerate(np.linspace(-1.131,1.225,19)):
            p=spine(a)
            side=unit(spine(a+.03)-spine(a-.03))
            up=unit(np.cross(side,Z))
            r=1.951-(a+1.17)*.72
            spin=np.column_stack((up,side,np.cross(up,side)))
            def radial(theta):return spin@np.array([math.sin(theta),.0,math.cos(theta)])
            m.torus(p,r,.092,BRASS if i%4==1 else TIN,spin,23,7,**FORGED)
            if i%2==1:m.torus(p+side*.213,r-.044,.048,BRASS,spin,23,6,**FORGED)
            for j in range(9):
                v=radial(TAU*j/9.)
                m.ball(p+v*r,(.111,.09,.092),FERRIC,7,**FORGED)
            if i%2==1 or a<-.861:continue
            for j in range(4):
                t=-2.62+j*.636
                v=radial(t)
                base=p+v*r
                length=(1.36+.531*math.sin((i+j)*1.917))*r
                q=np.stack([base-.211*v,base+.231*v,base+(.667*v+.073*side)*length,
                            base+(.871*v+.357*side)*length,base+(.913*v+.79*side)*length])
                m.path(q,np.array([.212,.253,.131,.061,.003])*r,'433b38',7,mat=19,depth=1.427)
                m.path(q+Z*.031,np.array([.042,.058,.037,.019,.002])*r,'86544a',5,mat=3,metal=.6)
        # A torn shackle visibly hangs from the higher prong on the left.
        start=spine(.082 if s<0 else .548)
        end=spine(-.933 if s<0 else -.371)
        u=np.linspace(.0,1.,21)[:,None]
        p=start+(end-start)*u+np.sin(u*PI)*np.array([s*3.914,-4.371,-2.63])
        links(m,p,.216,.043,DROSS,11,28)
        links(m,[p[11],p[11]-UP*3.973+Z*.421],.143,.036,TIN,8,28)
        # Five burnt, tapering slats make the upper half of the broken crown.
        for k in range(9):
            a=-.833+.241*k
            u=np.linspace(a,a+.213,13)
            p=np.array([spine(t) for t in u])
            v=unit(np.cross(np.gradient(p,axis=0),Z))*s
            rr=(1.981-.721*(u+1.17))[:,None]
            m.path(p-rr*Z-.013*v,rr[:,0]*.039,'ec722a',6,mat=3,glow=1.32)
    # Burn scars and loose chips along three sides, no damage to the central
    # space used to sidestep the expanding ring.
    rng=np.random.default_rng(40539)
    for i in range(17):
        if i in (0,4,8,9,12,13):continue
        a=i*TAU/17.
        base=ry(a)@Z*17.1
        for h in (.372,.629,1.387,2.711,3.119):
            m.torus(base+UP*h,1.16-h*.072,.072,TIN,I,15,6,**FORGED)
        for j in range(7):
            theta=j*.8976
            v=ry(theta)@Z
            p=base+v*1.05
            m.rod(p-UP*.317,p+UP*rng.uniform(1.51,4.11)+v*.547,.339,'443c39',7,.036,mat=19)
        for j in range(17):
            q=base+ry(rng.random()*TAU)@Z*rng.uniform(.51,3.641)
            s=rng.uniform(.087,.529)
            m.rod(q-UP*.413,q+UP*s*.731+X*.214,s,'4d4140',6,s*.26,mat=19,depth=1.28)
        if i%3:
            combustion(m,base-Z*.924,.312,.79,310+i,False,2.344)
            m.lamp(base-Z*1.573+UP*1.167,28.,5.17,(1.,.233,.061))
    # A revolving ring of fallen masonry follows the actual star's lifetime.
    m.at(joint=437)
    for i in range(49):
        a=i*TAU/49.
        origin=ry(a)@Z*rng.uniform(3.44,5.28)+UP*rng.uniform(-1.121,1.113)
        s=rng.uniform(.041,.411)
        m.rod(origin+UP*s,origin+ry(a)@X*s*2.411,s*.73,'56423c',6,.017,mat=19,depth=1.211)
        if i%4==1:cloud(m,origin,'ff471a',.163,.869,8,4.86,510+i)
    m.at()
    m.chunk=0

def capstan(m,point,r,spin):
    """Turn the axis of the drum, teeth and spokes as a single rotating unit."""
    m.rod(point-Z*.173,point+Z*.173,r*.278,FERRIC,13,**FORGED)
    m.torus(point,r,.061,BRASS,I if spin else rx(PI*.5),31,6,**FORGED)
    m.torus(point,r*.787,.046,TIN,I if spin else rx(PI*.5),29,5,**PATINA)
    for j in range(24):
        a=j*TAU/24.
        rot=ry(a) if spin else rz(a)
        axis=rot@(Z if spin else UP)
        m.box(point+axis*r*1.083,(r*.176,.131,.127) if not spin else (r*.17,.144,.096),
              TIN,rot,**FORGED)
        if j%3==0:
            m.rod(point+axis*.036,point+axis*(r*.983),.043,BRASS,7,.028,**FORGED)
            m.ball(point+Z*.02+axis*(r*.798),(.053,.056,.061),OLD,7,**PATINA)

def winch(m):
    m.zone=1
    m.chunk=2983
    tower=np.array(LIGHTHOUSE)
    # A narrow, open headframe. An overhead drum at the top responds to the
    # cable payout. The return guide carries a slab counterweight in opposition.
    for j in range(4):
        a=(j+.5)*PI*.5
        q=ry(a)@Z
        m.at(tower,ry(a))
        for t in (-1.,1.):
            m.rod((t*.239,38.64,3.13),(t*.239,43.581,3.13),.086,OLD,7,mat=7)
            m.rod((t*.243,42.861,3.13),(t*.243,43.689,1.817),.062,TIN,6,**FORGED)
            m.box((t*.238,43.644,2.527),(.138,.241,2.323),OLD,rx(.087),mat=7)
            for k in range(8):
                m.box((t*.235,39.158+k*.531,3.121),(.243,.073,.276),FERRIC,mat=28,metal=.667)
        for y in (39.06,40.78,42.48,43.411):
            m.rod((-.333,y,3.13),(.334,y,3.13),.069,TIN,7,**FORGED)
        m.rod((.0,44.241,1.836),(.0,44.241,3.91),.029,OLD,7,mat=7)
        m.rod((.0,2.61,3.996),(.0,43.961,3.996),.033,BRASS,7,**FORGED)
        # Five centring rings on the wall guides, well outside the 2.18 m socket.
        for k in range(6):
            y=2.9+6.716*k
            m.box((.0,y,3.839),(.847,.317,1.017),OLD,mat=7)
            for s in (-1.,1.):
                m.rod((s*.401,y-.751,4.694),(s*.241,y,3.317),.054,TIN,6,**FORGED)
        m.at(joint=594+j)
        m.rod((.0,.0,.0),(.0,1.,.0),.029,'915f39',7,cap=False,mat=7,tile=.61)
        m.at(joint=598+j)
        capstan(m,np.zeros(3),.482,False)
        m.at(joint=602+j)
        m.profile([(-1.366,.207),(-1.097,.319),(-.496,.289),(.0,.364),(.99,.311),
                   (1.19,.331),(1.314,.167)],DROSS,9,tile=1.31,**FORGED)
        for k in range(5):m.torus((.0,-1.113+k*.528,.0),.336,.047,TIN,I,12,5,**FORGED)
        # Below the cable, all corner posts are attached to the real moving
        # deck. Their perforated copper hoods surround the old signal lights.
        m.at(az=a,joint=429)
        for h,r in ((.067,.226),(.247,.138),(.333,.103),(.91,.123),(.987,.176),(1.239,.154),(1.373,.071)):
            m.torus((.0,h,2.),r,.026,BRASS,I,18,6,**FORGED)
        m.profile([(1.22,.18),(1.321,.174),(1.416,.057),(1.47,.039)],TIN,13,z=2.,**FORGED)
        for k in range(7):
            v=ry(k*TAU/7.)@Z
            m.rod(Z*2.+v*.146+UP*.968,Z*2.+v*.129+UP*1.274,.017,FERRIC,6,**FORGED)
            m.rod(Z*2.+v*.091+UP*.07,Z*2.+v*.057+UP*.967,.021,BRASS,6,**PATINA)
        m.torus((.0,1.503,2.),.071,.018,TIN,rx(PI*.5),12,6,**FORGED)
    m.at(joint=429)
    for i in range(52):
        a=TAU*i/52.
        d=ry(a)
        v=d@Z
        m.box(v*1.719+UP*.014,(.046,.046,.349),BRASS if i%4 else TIN,d,**PATINA)
        m.box(v*2.147-UP*.314,(.214,.321,.111),TIN if i%2 else OLD,d,**FORGED)
        if not i%4:m.ball(v*1.498+UP*.031,(.044,.035,.043),TIN,6,**PATINA)
    m.at(tower)
    for i in range(36):
        a=TAU*i/36.
        d=ry(a)
        q=d@Z
        m.box(q*2.354+UP*.041,(.332,.081,.342),OLD,d,mat=2,rough=.77)
        if i%4==0:m.rod(q*2.236+UP*.09,q*2.753+UP*.027,.029,BRASS,6,**FORGED)
        # Projecting stone brackets under the helical stair, on the real slope.
        for k in range(3):
            if i<6 and k==0:continue
            b=i*TAU/36.+TAU*k
            spin=ry(-b)
            v=spin@(-Z)
            height=13.*b/TAU
            p=v*8.86+UP*height
            m.box(p-v*.813-UP*.541,(.29,.312,1.883),LIMESTONE,spin,mat=2)
            m.rod(p-UP*.541-v*.11,p-v*3.849-UP*2.491,.139,OLD,7,.253,mat=7,tile=1.72)
            m.box(p-v*.116-UP*.49,(.532,.319,.667),TIN,spin,**FORGED)
            if i%3==0:
                m.rod(p-UP*.361,p+UP*1.286,.085,TIN,8,.047,**FORGED)
                m.ball(p+UP*1.294,(.127,.17,.132),BRASS,7,**PATINA)
                m.rod(p+UP*1.132,p+UP*1.597,.082,OLD,7,.017,**FORGED)
    m.at()
    m.chunk=0

def strikers(m):
    """Hammered gong bosses, turned yokes and old bell cords. The clapper
    and the surrounding socket rotate together with each struck bell."""
    m.zone=1
    m.chunk=2984
    for i,p in enumerate(ORACLES):
        m.at(p)
        for s in (-1.,1.):
            x=3.837*s
            m.box((x,5.817,0.),(.411,.677,.773),OLD,mat=7)
            links(m,[(x,5.73,.0),(x*.71,4.541,.0),(s*.63,4.648,.0)],.066,.017,FERRIC)
            m.rod((x,4.391,.0),(x*.638,5.791,.0),.137,TORN,7,mat=7)
        for h in (4.691,5.481,5.839):
            m.rod((-.58,h,.0),(.58,h,.0),.116,TIN,9,**FORGED)
        m.at(joint=425+i)
        m.rod((-.173,.0,0.),(.173,.0,0.),.193,OLD,11,**FORGED)
        for j in range(11):
            k=TAU*j/11.
            v=ry(k)@Z
            m.rod(UP*-.106+v*.193,UP*-.613+v*.334,.037,TIN,6,.019,**FORGED)
        m.at(p)
        for angle in np.arange(19)*TAU/19:
            q=ry(angle)@Z
            m.box(q*1.393+UP*.019,(.054,.058,.376),BRASS,ry(angle),**PATINA)
    m.at()
    m.chunk=0

def traces(m,bounds,haven,surface):
    nave(m,bounds,haven)
    strikers(m)
    winch(m)
    fall(m,bounds)
    m.zone=1
    m.chunk=2985
    dial(m,ARMILLARY,[.1,.981,1.62,2.481,3.001,3.58,4.879,6.11,7.131,8.963,9.891,11.017,12.413,13.17],6133)
    m.chunk=0

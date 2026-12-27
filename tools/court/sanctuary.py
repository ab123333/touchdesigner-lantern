"""World furniture, shrine flames and animated machine parts."""
from minster import *


@lru_cache(8)
def photogrammetry(root,name):
    import trimesh
    path=Path(root)/name/(name+'.gltf')
    geo=trimesh.load(str(path),force='scene',process=False).to_geometry()
    p=np.asarray(geo.vertices,dtype='f')
    normal=np.asarray(geo.vertex_normals,dtype='f')
    uv=np.asarray(geo.visual.uv,dtype='f').copy()
    uv[:,1]=1.-uv[:,1]
    faces=np.asarray(geo.faces)
    # Recover a local tangent frame from the real UV differentials.
    a,b,c=faces.T
    u=uv[b]-uv[a];v=uv[c]-uv[a]
    f=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    factor=np.sign(f)/np.maximum(.0000001,abs(f))
    edge1=p[b]-p[a];edge2=p[c]-p[a]
    du=(edge1*v[:,1:2]-edge2*u[:,1:2])*factor[:,None]
    dv=(edge2*u[:,:1]-edge1*v[:,:1])*factor[:,None]
    t=np.zeros_like(p);bvec=np.zeros_like(p)
    for k in faces.T:
        np.add.at(t,k,du);np.add.at(bvec,k,dv)
    t=unit(t-normal*(t*normal).sum(1)[:,None])
    bad=np.linalg.norm(t,axis=1)<.73
    t[bad]=tangent(normal[bad])
    flip=np.sum(np.cross(normal,t)*bvec,1)<0.
    p-=(p.max(0)+p.min(0))*.5
    p[:,1]-=p[:,1].min()
    return p,faces,normal,uv,t,flip


def relic(m,root,name,index,scale,base,az,tint):
    m.at(base,az,scale,mat=index)
    p,f,n,uv,t,flip=photogrammetry(root,name)
    m.add(p,f,n,uv,tint,t,flip,rough=.741,depth=.83)
    m.at()


def fire(m,x=0.,y=0.,z=0.,s=1.,cold=False,seed=82):
    from smoke import combustion,cloud
    centre=np.array((x,y,z))
    combustion(m,centre-UP*.091*s,.413*s,.981*s,seed,cold,3.714)
    cloud(m,centre+UP*.21*s,'94e3fd' if cold else 'ff9745',.253*s,1.31*s,15,3.841,seed)

def door_leaf(m,width,height):
    from ironworks import royal_door
    royal_door(m,width,height,width>5.)


def marker(m):
    from votive import altar
    altar(m)


def votives(m,root):
    m.zone=1;m.chunk=86
    for i,(x,y,z) in enumerate(HIGHLAND_CAMPS):
        y=heath_height(x,z)
        relic(m,root,'stone_fire_pit',16,.941,(x,y-.106,z),i*.73,'efd9c5')
        m.at((x,y,z))
        # Ash nest and bronze pilgrim stave, visible from both directions.
        m.rod((0.,.05,.0),(0.,1.731,.16),.046,BRASS,9,**BRONZE)
        m.torus((0.,1.498,.14),.217,.031,BRASS,rx(PI/2),20,6,**BRONZE)
        m.torus((0.,1.498,.14),.171,.017,'fac16a',rx(PI/2),20,6,mat=3,glow=2.74)
        m.lamp((.0,1.14,.0),34.,6.8)
        fire(m,0.,.265,0.,.913,seed=i+38)
    for i,(x,y,z) in enumerate(HIGHLAND_SEALS):
        relic(m,root,'gothic_statue',12,2.535,(x,y+.34,z+3.55),PI,'bdb298')
        m.at((x,y,z))
        m.box((0.,-.177,3.65),(4.2,1.38,2.96),COLD,mat=2)
        marker(m)
        from ironworks import seal_device,iris
        seal_device(m,bool(i))
        for s in (-1,1):
            m.lamp((s*.65,2.04,1.96),15.,6.1,(1.,.453,.142) if i==0 else (.34,.622,1.))
        m.lamp((.0,2.194,.0),54.,9.,(1.,.531,.11) if i==0 else (.28,.74,1.),key=45+i)
        m.at(joint=635+i)
        iris(m,bool(i))
        m.at(joint=45+i)
        fire(m,y=1.36,s=1.73,cold=bool(i),seed=i+102)
        m.rod((0.,1.42,0.),(0.,12.4,0.),.052,'68ccd9' if i else 'ffe291',6,.006,mat=3,glow=5.)
    from ironworks import crossroad_winch
    crossroad_winch(m,HIGHLAND_WINCH)
    # The 365th metre is marked by three copper staves and one light.
    x,y,z=PILGRIM_CHARM
    m.at((x,heath_height(x,z),z))
    marker(m)
    for s in (-1,1,0):
        m.rod((s*.351,.143,0.),(s*.477,2.14-.36*abs(s),.0),.061,BRASS,6,.015,**BRONZE)
    m.lamp((0.,1.71,0.),32.,5.68,(.364,.831,1.))
    m.at(joint=51)
    fire(m,y=1.38,s=.731,cold=True)
    m.at(joint=53)
    marker(m);fire(m,y=1.38,cold=True)
    m.at(joint=43);door_leaf(m,4.39,6.98)
    m.at(joint=44);door_leaf(m,6.42,7.3)
    for s in (-1.,1.):
        m.at((.0,80.,193.))
        m.lamp((s*4.21,6.,5.16),525.,16.,(.887,.374,.155))
        m.lamp((s*8.1,10.8,2.9),394.,19.,(.34,.45,.63))
        relic(m,root,'gothic_statue',12,2.26,(s*5.21,79.76,197.74),PI+s*.277,'c8baa6')
        for x,y,z in (HIGHLAND_GATE,HIGHLAND_CRYPT):
            m.at((x+1.761*s,y,z-1.21))
            marker(m);fire(m,y=1.415,s=.86)
            m.lamp((.0,2.018,-.44),61.1,7.4)
    m.at();m.chunk=0
    m.lamp((-3.58,83.67,182.71),271.,13.2,(.414,.579,.869))


def effects(m):
    m.zone=2;m.chunk=0
    m.at(joint=500)
    for k in range(2):
        m.torus((0.,.0,0.),1.-k*.07,.019 if not k else .01,'ffc17a' if k else 'ff681c',n=71,k=5,mat=3,glow=6.6)
    m.at(joint=501)
    m.torus((.0,.53,0.),.231,.018,'94e7bb',rx(PI/2),18,6,mat=3,glow=4.2)
    fire(m,s=.69,cold=True)
    m.at(joint=502)
    rng=np.random.default_rng(633)
    for j in range(28):
        q=unit(rng.normal(size=3))
        m.rod(q*.07,q*rng.uniform(.11,.46),.012,'ffd497',4,.003,cap=False,mat=3,glow=9.4)
    m.zone=0
    for j in range(2):
        m.at(joint=503+j)
        for k in range(24):
            v=rng.uniform((0.,-.42,-.279),(0.,.42,.279))
            end=v+rng.uniform((3.2,-.24,-.19),(4.83,.24,.19))
            m.path([v,.5*(v+end)+UP*rng.normal()*.16,end],[.064,.026,.002],
                   'e88833' if k%3 else 'ffe195',4,mat=3,glow=3.31,wind=(-2.1,3.14*k))
        m.at(joint=505+j)
        m.box((0.,.0,.0),(4.68,.019,.26),'ff7a32',mat=3,glow=1.72)
    m.zone=1
    # Wind lifts a few leaves around actual crowns. Each of six groups has a
    # different wind phase. They stay in the valley as the traveller moves.
    for n in range(6):
        m.at(joint=510+n)
        for i,(x,z,r) in enumerate(HIGHLAND_TREES):
            y=heath_height(x,z)
            for k in range(4):
                a=rng.uniform(0.,TAU)
                s=rng.uniform(.037,.092)
                v=rng.uniform((-4.6,.55,-3.8),(4.6,6.5,4.3))+[x,y,z]
                t=rx(a)@ry(.73*a)@rz(.12+.4*k)
                shape=np.array([(0,-.62,0),(-.22,-.28,.075),(0,.05,-.012),(.26,-.24,.053),
                                (-.203,.24,.086),(.13,.33,.094),(.052,.61,.12)])
                f=[[0,1,2],[0,2,3],[1,2,4],[2,3,5],[4,2,6],[2,5,6]]
                c=('bc6621','d28e30','d9a541','916225')[k]
                m.add(v+s*shape@t.T,f,np.tile(t[:,2],(len(shape),1)),(shape[:,:2]+1.)*.17,
                      c,mat=5,glow=.256,wind=(1.67,.63*n+a))
                if i%2==0:
                    m.rod(v+s*t@shape[0],v+s*t@np.array([-.053,-.82,.0]),s*.014,
                          '845032',3,cap=False,mat=5,wind=(1.67,.63*n+a))
    m.at()

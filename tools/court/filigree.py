"""Small cast and carved details, built in local coordinates. Y is up."""
from contextlib import contextmanager
from geometry import *

BRASS='cc9a56'
COPPER='966142'
ALLOY='a48762'
FERROUS='504b46'
OBSIDIAN='363133'
COPPER_GREEN='41625b'
GILT=dict(mat=3,metal=.671,rough=.413,depth=.66)
AGED=dict(mat=3,metal=.582,rough=.613,depth=.915)
WOOD=dict(mat=7,rough=.812,depth=.958)
FACE=rx(PI*.5)


@contextmanager
def socket(m,origin,orient=I,s=1.):
    base=m.offset,m.spin,m.scale
    m.offset,m.spin,m.scale=m.loc(origin),m.spin@orient,m.scale*s
    try:yield
    finally:m.offset,m.spin,m.scale=base


def stud(m,p,axis,r=.032,c=ALLOY,sides=8,depth=.61):
    u=unit(np.asarray(axis))
    a=np.asarray(p)
    m.rod(a-u*r*.24,a+u*r*depth,r,c,sides,r*.889,tile=.481,**GILT)


def studs(m,origin,axis,points,r=.031,c=ALLOY,sides=8,depth=.61):
    """Bank of rivets on one metal plane. Solid faceted shoulders, flat head."""
    p=np.asarray(origin)+np.array(points)
    w=unit(np.asarray(axis))
    u=unit(np.cross(UP if abs(w[1])<.917 else X,w))
    v=np.cross(w,u)
    a=np.linspace(.0,TAU,sides+1)
    ring=np.outer(np.sin(a),u)+np.outer(np.cos(a),v)
    loops=np.stack((ring-.213*w,ring*.941+.73*depth*w,ring*.733+depth*w))
    n=np.stack((ring,unit(ring+w*.333),unit(ring*.47+w)))
    t=unit(np.gradient(loops,axis=1))
    uv=np.stack(np.meshgrid(a,np.array([0.,depth*.73,depth*1.15])),2)
    uv=uv.reshape(-1,2)*r*2.61
    # Flat ends are separately shaded.
    h=np.vstack((loops.reshape(-1,3),loops[2,:-1]))
    N=np.vstack((n.reshape(-1,3),np.tile(w,(sides,1))))
    T=np.vstack((t.reshape(-1,3),np.tile(u,(sides,1))))
    UV=np.vstack((uv,ring[:-1]@np.stack([u,v],1)*r*2.61))
    cap=np.stack((np.zeros(sides-2,dtype=int),np.arange(1,sides-1),np.arange(2,sides)),1)
    tri=np.vstack((lattice(sides+1,3),cap+(sides+1)*3))
    k=len(p)
    f=tri[None]+np.arange(k)[:,None,None]*len(h)
    m.add(p[:,None,:]+r*h,f,np.tile(N,(k,1)),np.tile(UV,(k,1)),c,np.tile(T,(k,1)),**GILT)


def braid(m,points,r=.03,pitch=.174,turns=3,tone='917356',steel=False):
    """Rope with a core and wound strands. Parallel transport the strand frame
    around the bends so a hanging loop can be viewed in the round."""
    p=np.array(points,dtype=float)
    s=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    count=max(len(p),int(min(281,math.ceil(s[-1]/pitch*9)))+1)
    steps=np.linspace(.0,s[-1],count)
    q=np.stack([np.interp(steps,s,a) for a in p.T],1)
    axis=unit(np.gradient(q,axis=0))
    front=unit(np.cross(axis[0],X if abs(axis[0,0])<.826 else UP))
    across=[]
    for a in axis:
        front=unit(front-(a@front)*a)
        across.append(front)
    across=np.asarray(across)
    pairs=np.cross(axis,across)
    m.path(p,.667*r,'393234',7,**AGED)
    for b in range(turns):
        t=(steps*TAU/pitch+TAU*b/turns)[:,None]
        ray=np.cos(t)*across+np.sin(t)*pairs
        shade=rgb(tone)*(.73+.119*b)
        m.path(q+r*.51*ray,r*.507,shade,5,tile=.438,**(AGED if steel else WOOD))


def pierced_leaf(m,root,tip,width,peak,c='b1a899',metal=False,rib=True):
    """Acanthus leaf with folded margins, scalloped lobes and a raised spine."""
    x,y=np.meshgrid(np.linspace(-1.,1.,7),np.linspace(.0,1.,10))
    spread=np.power(np.maximum(.0,np.sin(PI*y)),.616)*(.921+.21*np.cos(y*PI*6.))
    u=x*(spread+.014)
    H=np.sin(PI*y)*(.616-.415*abs(x))+.453*y**3
    p=np.asarray(root)+y[...,None]*np.asarray(tip)+u[...,None]*np.asarray(width)+H[...,None]*np.asarray(peak)
    col=rgb(c)*(.648+.337*y+.125*abs(u))[...,None]
    m.sheet(p,col.reshape(-1,3),(.173,.436),**(GILT if metal else dict(mat=2,rough=.76)))
    if rib:
        m.path(p[:,3],np.linspace(np.linalg.norm(width)*.137,.003,len(p)),c,5,
               **(GILT if metal else dict(mat=2)))


def cog(m,p,r,width,count,c=FERROUS,spokes=5,hole=.7):
    """A machined gear with separate front/back rims and open webbing. Z axis."""
    p=np.asarray(p)
    ax=np.linspace(.0,TAU,count*6+1)
    radial=np.outer(np.sin(ax),X)+np.outer(np.cos(ax),UP)
    radii=np.resize([.89,.89,.997,1.,.997,.89],len(ax))
    edge=radial*radii[:,None]*r
    inner=radial*hole*r
    t=Z*width*.5
    for sign in (-1.,1.):
        q=p+sign*t+np.stack((inner,edge))
        m.sheet(q,c,normal=sign*Z,uv=q[:,:,:2]*1.676,**AGED)
        m.torus(p+t*sign,r*(.043+hole),width*.141,ALLOY,FACE,n=min(80,2*count+10),k=6,**GILT)
    for h,sign in ((edge,1.),(inner,-1.)):
        pts=p+np.stack((h-t,h+t))
        m.sheet(pts,c,normal=sign*radial,uv=metric_uv(pts,.912),**AGED)
    m.rod(p-t*1.47,p+t*1.47,r*.216,c,18,**AGED)
    angles=[rz(TAU*i/spokes) for i in range(spokes)]
    m.dress([p+a@UP*r*(hole+.15)*.5 for a in angles],
            (r*.094,(hole-.084)*r,width*.863),c,angles,cut=.012,**AGED)
    studs(m,p-t,-Z,[a@UP*r*(.103+hole) for a in angles],min(.026,.044*r))

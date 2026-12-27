"""Architecture of the choir. The sun is west of its diagonal spire pair.

All large shapes are read against the sky, the bronze has a return wall, and
both faces of the window can be visited. Nothing is flattened to the horizon.
"""
from geometry import *
from filigree import socket,studs,cog,pierced_leaf,FACE
from minster import pillar,arch,needle,rag
from stonework import normals
from tidehall import TIDE_PIERS,TIDE_BELL

FROST='b0b6ad'
TARNISH='486760'
BLUE='324948'
MARBLE='9e9b8d'
COAL='3c3737'
WARM='cea366'
MOSS='696e5d'
INLAY='dfb96f'
WIRE=dict(mat=3,metal=.72,rough=.38,depth=.61)
RUST=dict(mat=3,metal=.69,rough=.69,depth=.844)
BONE=dict(mat=2,rough=.813,depth=.927)
HOT=dict(mat=3,metal=.41,rough=.38,depth=.19,glow=3.1)
SALT=dict(mat=1,rough=.762,depth=1.2)

def bronze(m,kit,name,tint,patina=.68,tile=1.38):
    """Split only the texture meridian. The exterior and inside are continuous."""
    v=kit[name+'_p'].astype('d')
    f=kit[name+'_f']
    norm=normals(v,f)
    t=v[f]
    a=np.arctan2(t[:,:,0],t[:,:,2])
    a=a[:,:1]+(a-a[:,:1]+PI)%TAU-PI
    # At a polar cap use the middle longitude of the real edge.
    poles=np.linalg.norm(t[:,:,(0,2)],axis=2)<.00001
    a[poles]=(np.where(poles,.0,a).sum(axis=1)*.5).repeat(3).reshape(a.shape)[poles]
    radius=np.linalg.norm(v[:,(0,2)],axis=1).max()
    uv=np.stack((a*radius*m.scale/tile,t[:,:,1]*m.scale/tile),2)
    phi=np.arctan2(v[:,0],v[:,2])
    tang=np.stack((np.cos(phi),np.zeros_like(phi),-np.sin(phi)),axis=1)
    mask=kit['patina']
    u=((.13+phi/TAU)%1.*mask.shape[1]).astype(int)
    h=((v[:,1].max()-v[:,1])/np.ptp(v[:,1])*(mask.shape[0]-1)).astype(int)
    stain=np.clip(mask[h,u]*.81+kit[name+'_noise']*.83+.173,0.,1.)[:,None]*patina
    c=rgb(tint)*(1.-stain)+rgb('40806e')*stain
    c*=.86+.087*norm[:,1:2]+.124*kit[name+'_noise'][:,None]
    ind=f.ravel()
    m.add(v[ind],np.arange(len(ind)).reshape(-1,3),norm[ind],uv,c[ind],tan=tang[ind],
          mat=3,rough=.46,metal=.772,depth=.88)

def cut(m,kit,name,dye,mat=1,tile=3.16,metal=.0):
    p,f=kit[name+'_p'],kit[name+'_f']
    t=p[f]
    n=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
    tangent0=tangent(n)
    # Split the arch jambs, soffit and reveals, with consistent texel density.
    u,v=(np.sum(t*axis[:,None],axis=2) for axis in (tangent0,np.cross(n,tangent0)))
    uv=np.stack((u,v),2)*m.scale/tile
    c=rgb(dye)*(.92+.28*kit[name+'_noise']+np.zeros(len(p)))[:,None]
    keep=np.linalg.norm(n,axis=1)>.71
    m.add(t[keep],np.arange(3*sum(keep)).reshape(-1,3),n[keep].repeat(3,axis=0),
          uv[keep],c[f[keep].ravel()],tan=tangent0[keep].repeat(3,axis=0),mat=mat,
          metal=metal,rough=.51 if metal>.1 else .783,depth=.89)

def chain(m,a,b,r,sag=0.,dye='5d5040',fine=False):
    """Individual interlocked links along a sagging cable. Vertical is legal."""
    a,b=np.asarray(a),np.asarray(b)
    length=math.dist(a,b)
    t=np.linspace(.0,1.,89)[:,None]
    line=a+(b-a)*t-4.*sag*UP*t*(1.-t)
    s=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    count=max(2,int(round(s[-1]/(r*2.61))))
    p=np.array([np.interp(np.linspace(.0,s[-1],count+1),s,q) for q in line.T]).T
    along=unit(np.diff(p,axis=0))
    along0=unit(b-a)
    ref=unit(np.cross(along0,UP if abs(along0[1])<.86 else Z))
    mid=(p[1:]+p[:-1])*.5
    span=unit(np.cross(along,ref))
    span[1::2]=ref
    ax=np.linspace(0.,TAU,15 if fine else 11)[None,:,None]
    radial=np.sin(ax)*along[:,None]+np.cos(ax)*span[:,None]
    lateral=np.cross(along,span)
    ring=(mid[:,None]+r*radial+np.sin(ax)*along[:,None]*r*.84)
    beta=np.linspace(0.,TAU,7 if fine else 5)[None,None,:,None]
    normal=unit(radial)[:,:,None]*np.cos(beta)+lateral[:,None,None]*np.sin(beta)
    xyz=ring[:,:,None]+r*.265*normal
    l,w=xyz.shape[1:3]
    f=lattice(w,l)[None,:,:]+np.arange(count)[:,None,None]*w*l
    values=np.stack(np.meshgrid(np.linspace(0,.311,w),np.linspace(0.,1.6,l)),2)
    m.add(xyz,f,normal,np.tile(values,(count,1,1)),dye,**RUST)

def iris(m,p,r,n=12,inner=True,teal=False):
    """Openwork window. Gold wires enclose convex faceted glass leaves."""
    p=np.asarray(p)
    shades=['326c68','7ec7bd','b2d9bd','2d525a'] if teal else ['64332b','e99440','e7b45d','a44821']
    for d,t,c in [(1.,.047,FROST),(.914,.037,COAL),(.88,.012,INLAY),(.339,.023,INLAY)]:
        m.torus(p,r*d,t*r,c,FACE,n=54,k=7,**(BONE if c==FROST else WIRE))
    for i in range(n):
        u=rz(i*TAU/n)
        radial,side=u@UP,u@X
        a=np.linspace(.0,TAU,17)[:,None]
        pts=p+r*(.61+.263*np.cos(a))*radial+r*.141*(10./n)*np.sin(a)*side
        m.path(pts,.017*r,COAL,n=6,**RUST)
        m.path(pts-Z*.014*r,.008*r,WARM,n=5,**WIRE)
        centre=p+r*.612*radial
        for sign in (-1.,1.):
            peak=centre+sign*Z*.059*r
            glass=np.stack((pts[:-1],pts[1:],np.broadcast_to(peak,(16,3))),1)
            nor=unit(np.cross(glass[:,1]-glass[:,0],peak-glass[:,0]))
            if nor[0,2]*sign<.0:nor=-nor
            uv=np.stack((glass@side,glass@radial),2)*m.scale
            colour=np.array([rgb(shades[((j//4)+(i%2))%4]) for j in range(16)]).repeat(3,axis=0)
            m.add(glass,np.arange(48).reshape(-1,3),nor.repeat(3,axis=0),uv,colour,
                  mat=122,rough=.26,glow=1.09 if teal else 1.28,depth=.31)
        m.rod(p+radial*r*.874,p+radial*r*.961,.027*r,WARM,6,**WIRE)
    if inner:
        m.torus(p,.241*r,.036*r,INLAY,FACE,n=28,k=6,**WIRE)
        m.ball(p,(.172*r,.172*r,.128*r),'98f9da' if teal else 'ffac48',14,**HOT)
        for i in range(8):
            v=rz(i*PI*.25)@UP
            m.rod(p+v*.197*r,p+v*.352*r,r*.018,WARM,6,**WIRE)

def carillon(m,k):
    # Hollow bronze envelope and the raised moulding that records its broken tide.
    m.zone=1
    m.at(joint=68)
    bronze(m,k,'bronze','ad8050',.93,2.81)
    for h,r,t in [(-17.81,9.36,.128),(-16.,7.57,.08),(-14.41,6.89,.161),
                  (-7.32,5.54,.119),(-5.52,5.77,.138),(-4.24,4.61,.103)]:
        m.torus((0,h,0),r,t,WARM,I,n=100,k=6,**WIRE)
    # Hollow cast ribs span the rough pitted body. Keep the angular spacing
    # independent of the UV seam and highlight just four dedicatory crests.
    for i in range(28):
        a=i*TAU/28
        d=ry(a)
        with socket(m,(0.,0.,0.),d):
            m.path([(0,-5.67,5.66),(0,-6.7,5.41),(0,-7.72,5.31),
                    (0,-10.86,5.6),(0,-13.5,6.23),(0,-14.29,6.69)],
                    [.24,.164,.109,.089,.156,.23],WARM,7,**WIRE)
            for sign in (-1,1):
                m.path([(0,-7.81,5.34),(sign*.231,-8.77,5.38),
                        (sign*.49,-9.03,5.43),(sign*.67,-9.53,5.46),
                        (sign*.47,-10.37,5.56),(0.,-11.39,5.821)],.049,INLAY,n=5,**WIRE)
            m.dress([(0.,-15.1,7.067)],[(.49,.68,.15)],INLAY,
                    [rx(-.412)@rz(PI*.25)],cut=.07,**WIRE)
            if not i%7:
                with socket(m,(.0,-10.91,5.85),ry(PI)@rx(.238)):
                    iris(m,(.0,.0,.0),1.94,10,True,True)
            elif i%7 in (2,3,4,5):
                m.ball((.0,-9.45,5.498),(.143,.352,.12),'ffee96',8,**HOT)
    for sign in (-1.,1.):
        m.torus((sign*1.81,-2.75,.0),1.26,.476,MOSS,FACE,28,10,**RUST)
        m.path([(sign*4.3,-4.91,.0),(sign*2.89,-2.95,.0),(sign*2.46,-1.02,.0),(sign*.22,-.31,.0)],
               [.61,.44,.67,.91],TARNISH,n=9,**WIRE)
    m.rod((.0,-3.64,.0),(.0,.0,.0),1.11,COAL,20,1.36,**RUST)
    m.rod((.0,.0,-3.81),(.0,.0,3.81),.724,WARM,16,**WIRE)
    m.at(joint=69)
    m.rod((0.,1.74,0.),(0.,-12.77,0.),.341,COAL,16,**RUST)
    with socket(m,(0.,-12.04,.0),s=2.33):bronze(m,k,'weight','cfa568',.47,1.63)
    for h in (-12.04,-10.57,-7.18,-4.1):
        m.torus((.0,h,.0),2.08 if h==-12.04 else .45,.139,INLAY,n=28,**WIRE)
    chain(m,(.0,-14.2,.0),(.0,-18.85,.0),.34)
    m.ball((.0,-19.31,.0),(.57,.96,.57),'ffbd5a',14,**HOT)
    m.at(joint=70)
    cut(m,k,'diadem',INLAY,3,2.61,.7)
    for r,t,c in [(17.93,.39,INLAY),(17.24,.26,COAL),(16.83,.14,WARM),
                  (14.52,.34,TARNISH),(14.,.12,INLAY),(13.76,.118,'f1a74f')]:
        m.torus((0,0,0),r,t,c,FACE,n=144,k=8,**(HOT if r==13.76 else WIRE))
    for j in range(32):
        a=rz(j*TAU/32.)
        m.torus(a@UP*15.81,1.1,.143,WARM,FACE,n=22,k=6,**WIRE)
        v=(a@UP)
        if j%4==0:
            iris(m,v*15.8,1.36,8,True,True)
        else:
            m.rod(v*15.83-.28*Z,v*15.83+.28*Z,.213,'ffbd6f',9,**HOT)
        u=rz((j+.5)*TAU/32.)@UP
        m.rod(u*14.38,u*17.86,.105,WARM,7,**WIRE)
    m.at(joint=71)
    m.torus((0,0,.0),17.48,.126,'b9ffe7',FACE,n=120,k=6,**HOT)
    for j in range(32):
        v=rz((j+.5)*TAU/32.)@UP
        m.rod(v*14.51,v*17.12,.091,'a1ffe4',7,**HOT)
    m.at()

def reliquary(m,kit):
    """Transverse yoke, paired gallery piers and the broken clerestory."""
    m.zone=1
    m.at()
    m.chunk=813
    carillon(m,kit)
    m.chunk=814
    rng=np.random.default_rng(571)
    for idx,(x,z,r,top) in enumerate(TIDE_PIERS):
        m.chunk=814+idx//2
        m.at()
        # Stepped waterline, octagonal bundled shafts and high projecting ledges.
        peak=top-(14.31 if idx<6 else 8.4)
        pillar(m,x,47.,z,r*.94,peak-47.,'77776c',False)
        for y in (61.2,72.71,81.77,92.64,peak-.92):
            if y>peak-.28:continue
            m.profile([(y-1.33,r*.78),(y-.512,r*1.06),(y-.36,r*1.12),
                       (y-.29,r*.96),(y,r*1.13),(y+.31,r*1.13),(y+.39,r*.86)],
                      FROST,12,x,z,tile=2.83,**BONE)
            m.torus((x,y-.13,z),1.13*r,.086,WARM,n=24,k=5,**RUST)
        for j in range(8):
            v=ry(j*PI/4.)@Z
            mid=np.array((x,0,z))+v*r*.837
            m.rod(mid+56*UP,mid+UP*(peak+.55),r*.123,'999388',8,.086*r,2.33,**BONE)
            if j%2:
                needle(m,mid[0],peak-.5,mid[2],.234*r,3.82+(top-peak)*.21,TARNISH)
        needle(m,x,peak-.36,z,r*1.16,top-peak,BLUE)
        if idx<6:
            for j in range(4):
                with socket(m,(x,83.09,z),ry(j*PI*.5)):
                    arch(m,0,4.,-r*.84,r*.409,r*.753,.235,.42,'949484',2,False)
                    for s in (-1,1):
                        q=(s*r*.424,.0,-r*.86)
                        m.rod(q,np.asarray(q)+UP*4.21,.133,MARBLE,6,**BONE)
                    m.rod((0.,1.21,-r*.832),(0.,4.74,-r*.832),.077,'ebae55',6,**HOT)
    m.at()
    # Keep the foreground open for a clean, asymmetric silhouette from the rim.
    for side in (-1.,1.):
        m.chunk=820+int(side)
        x=14.+14.82*side
        for j in range(2):
            with socket(m,(x,0.,-521.5+j*15.),ry(PI/2.)):
                for y,rise in ((64.,7.55),(77.,8.37),(88.5,8.74)):
                    arch(m,0.,y,.0,6.49,rise,.984,2.07,MARBLE,n=15)
                for i in range(4):
                    with socket(m,((i-1.5)*3.21,85.76,.32)):
                        cut(m,kit,'arcade_loft',FROST)
                for k in range(25):
                    h=92.66+rng.uniform(-.04,.258)
                    m.box(((k-12)*.57,h,0.),(.56,.53,1.99),MARBLE,mat=11)
                for k in (-1.,1.):
                    needle(m,k*5.01,92.91,.0,.61,5.22,MOSS)
                iris(m,(0.,83.43,.0),2.72,10,True,j>0)
        # True opposing arches share imposts, apex blocks and the yoke.
        for depth in (-517.08,-510.92):
            root=np.array((x,94.17,depth))
            arm=np.array((14.,124.98,depth))
            t=np.linspace(.0,1.,22)[:,None]
            path=(1.-t)**2*root+2.*t*(1.-t)*np.array((x,118.1,depth))+t*t*arm
            for offset,size,dye in [(-1.39,.168,WARM),(-.75,.441,BLUE),(0.,.982,MARBLE),(1.13,.28,FROST)]:
                m.path(path+offset*side*X,size,dye,9,tile=3.222,mat=2 if dye!=WARM else 3)
            m.rod((x,87.,depth),(x,96.28,depth),1.147,'83867b',10,**SALT)
            m.rod((14.,125.,depth),(14.,127.13,depth),1.44,COAL,10,**RUST)
            m.torus((14.,125.,depth),1.17,.393,WARM,FACE,n=32,k=7,**WIRE)
        for z in (-529.,-499.):
            top=next(q[-1] for q in TIDE_PIERS if abs(q[0]-x)<.1 and q[1]==z)-12.
            anchor=(14.,126.,-517. if z< -514. else -511.)
            chain(m,(x,top,z),anchor,.346,4.61)
            chain(m,(x,top-8.,z),(x,96.,-514.),.167,5.672)
            # Split, stitched pennants occupy a different depth to the ribs.
            with socket(m,(x,top-6.,z-1.87)):
                rag(m,.0,.0,.0,1.84,13.14,side,'893c30' if z< -514. else '3a7070')
    m.at()
    m.chunk=822
    m.box((14.,126.12,-514.),(3.502,1.764,9.66),COAL,mat=3)
    for z in (-517.,-511.):
        needle(m,14.,126.53,z,1.67,11.78,TARNISH)
    # Northern apse windows and an oversized rear rose filter the sea light.
    for y,h in ((61.08,9.8),(77.29,10.86),(92.7,9.24)):
        arch(m,14.,y,-494.6,6.7,h,1.12,1.82,FROST,n=18)
    for i in range(4):
        m.at((14.+(i-1.5)*3.21,82.7,-494.19))
        cut(m,kit,'arcade_loft',MARBLE)
    m.at()
    iris(m,(14.,89.46,-494.45),4.993,16,True,True)
    chain(m,(7.,101.,-494.6),(21.,101.,-494.6),.19,3.9)
    m.at()
    m.chunk=0

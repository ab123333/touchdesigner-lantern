"""Cairn import for Grape mesh assets. One kit, multiple stone and glyph finishes."""
from landscape import *


def normals(points,faces):
    a,b,c=points[faces].transpose(1,0,2)
    face=np.cross(b-a,c-a)
    n=np.zeros_like(points)
    for k in faces.T:np.add.at(n,k,face)
    normal=unit(n)
    normal[np.linalg.norm(normal,axis=1)<.4]=UP
    return normal


def weathered(m,kit,key,dye,texture,size=1.,rough=.82):
    v,f=kit[key+'_p'],kit[key+'_f']
    n=normals(v,f)
    # Cylindrical facets on trunks are vertical. Use the bark's fissures for grain.
    branch=key.startswith('tree')
    if branch:
        h=v[:,1]
        uv=np.stack((v[:,0]*1.57+v[:,2]*.79,h*.747),1)
        light=np.clip((h+.31)*.11+.61,.43,1.15)
    else:
        uv=np.stack((v[:,0]+.24*v[:,1],v[:,2]-v[:,1]*.467),1)*size/1.8
        light=np.clip(.83+.21*n[:,1]+.128*v[:,1],.48,1.06)
    m.add(v,f,n,uv,rgb(dye)*light[:,None],mat=texture,rough=rough,depth=1.05)


def vault_panel(m,kit,variety):
    key='arcade%d'%variety
    v=kit[key+'_p'];f=kit[key+'_f']
    a,b,c=v[f].transpose(1,0,2)
    normal=unit(np.cross(b-a,c-a))
    # A continuous metre-scale unwrap of the Grape boundary avoids the old
    # y + x projection collapsing along one half of the arch.
    box=np.abs(normal[:,2])>.75
    contour=v[::2,:2]
    stations=np.repeat(np.r_[0.,np.cumsum(np.linalg.norm(np.diff(contour,axis=0),axis=1))],2)
    for front in (True,False):
        mask=box==front
        idx=f[mask].ravel()
        p=v[idx]
        ix=np.arange(len(p)).reshape(-1,3)
        n=np.repeat(normal[mask],3,0)
        if front:
            uv=p[:,:2]*m.scale/3.52
            tang=np.tile(X,(len(p),1))
            flip=n[:,2]<.0
        else:
            uv=np.stack((p[:,2],stations[idx]),1)*m.scale/2.86
            tang=np.tile(Z,(len(p),1))
            vstep=np.cross(n,tang)
            tri=p.reshape(-1,3,3)
            s=stations[idx].reshape(-1,3)
            e=(tri[:,1]-tri[:,0])*(s[:,1]-s[:,0])[:,None]+(tri[:,2]-tri[:,0])*(s[:,2]-s[:,0])[:,None]
            flip=(vstep*np.repeat(e,3,0)).sum(1)<.0
        m.add(p,ix,n,uv,'918674' if front else 'ada48e',tang,flip,mat=1 if front else 2,depth=1.15)
    # The salt gate has a different spring height and number of divisions.
    start=np.flatnonzero(contour[:,1]>.001)[0]
    end=start+np.flatnonzero(contour[start:,1]<.001)[0]
    voussoirs(m,contour[start:end],-v[:,2].min())


def voussoirs(m,curve,depth):
    """Independent keystones and two continuous mouldings on each return."""
    rng=np.random.default_rng(4461+int(np.linalg.norm(m.offset)*371.))
    a,b=curve[:-1],curve[1:]
    q=b-a
    sweep=unit(q)
    w=np.linalg.norm(q,axis=1)
    width=.066+.116*abs(curve[0,0])
    t=min(.48*width,.087+.051*depth)
    large=np.zeros(len(w));large[len(w)//2]=1.
    across=np.stack((-sweep[:,1],sweep[:,0]),1)
    p=np.column_stack(((a+b)*.5+across*width*.488,np.zeros(len(w))))
    rot=[rz(math.atan2(y,x)) for x,y in sweep]
    d=np.column_stack((w*1.041,width*(rng.uniform(.893,1.103,len(w))+.397*large),
                       t*(rng.uniform(.937,1.28,len(w))+.379*large)))
    colours=rgb('beb097')*rng.uniform(.79,1.12,(len(w),1))
    for z,sign in ((.0,1.),(-depth,-1.)):
        # Keystones are set slightly proud of the inner edge on both faces.
        pts=p+Z*(z+sign*t*.146)
        m.dress(pts,d,colours,rot,cut=t*.121,tile=1.632,weather=.124,mat=2)
        edge=unit(np.gradient(curve,axis=0))
        v=np.stack((-edge[:,1],edge[:,0]),1)
        for scale,r,dye in ((1.147,.31,'7d786a'),(.073,.253,'897b69')):
            line=curve+v*width*scale
            m.path(np.column_stack((line,np.full(len(line),z+sign*t*.317))),t*r,dye,7,tile=1.517,mat=2)
        for side in (-1.,1.):
            x=side*(-curve[0,0]+.576*width)
            y=curve[0,1]
            m.dress((x,.5*y,z),(width,y+.033,t),'908575',cut=t*.163,mat=2)
            for h in (y-.021,.133):
                m.dress((x,h,z),(1.38*width,.614*width,t*1.932),'ac9f89',cut=t*.243,mat=2)


def flanks(m,kit):
    m.zone=1
    m.at()
    for j in range(2 if land._COAST_GRID is None else 0):
        q=kit['crag%d'%j]
        p=q[:,:,:3].copy()
        gully,spur,joint,scree=q[:,:,3:].transpose(2,0,1)
        n,t=grid_normal(p)
        if np.mean(n[:,:,1])<0.:n*=-1
        uv=np.stack((p[:,:,2]+.42*p[:,:,0],p[:,:,1]+.18*p[:,:,0]),2)/7.46
        light=np.clip(.88+.23*spur-.38*gully-.21*joint+.14*scree,.4,1.)
        m.chunk=302+j
        m.sheet(p,(rgb('7c8079')*light[:,:,None]).reshape(-1,3),uv=uv,normal=n,mat=4,depth=1.23)
    rng=np.random.default_rng(15617)
    # Grape's eroded bedrock sits beneath high-traffic embankments. Clip the
    # candidates to a clear margin around the authored path and rest points.
    rows=rng.uniform((-66.,-10.),(64.,203.),(1799,2))
    dist=trails(*rows.T)
    keep=(dist>3.45)&(dist<7.44)
    for u,v,r in HIGHLAND_TREES:keep&=np.hypot(rows[:,0]-u,rows[:,1]-v)>1.+r
    for u,_,v in (*HIGHLAND_CAMPS,*HIGHLAND_SEALS,HIGHLAND_WINCH,HIGHLAND_MENDICANT,PILGRIM_CHARM):
        keep&=np.hypot(rows[:,0]-u,rows[:,1]-v)>2.231
    rows=rows[keep]
    expected=0
    for j,(x,z) in enumerate(rows[:69]):
        y=heath_height(x,z)
        if y<48.:continue
        scale=rng.uniform(.321,.893)
        key='tor%d'%(j%9 if j<24 else j%4)
        m.chunk=312+math.floor(z/32.)
        m.at((x,y-.055,z),ry(rng.uniform(0,TAU))@rz(rng.uniform(-.277,.214)),scale)
        weathered(m,kit,key,'98897c',20,scale)
        expected+=1
    # Orient bedding lines across the cliffs and bury the rocks at the cliff foot.
    towers=61 if land._COAST_GRID is None else 0
    for j in range(towers):
        side=1. if j%2 else -1.
        z=-3.2+3.747*j
        x=(91.+rng.uniform(-7.,5.))*side
        h=heath_height(0,z)
        m.chunk=327+int(z/35.)
        scale=rng.uniform(5.6,12.6)
        m.at((x,29.+rng.uniform(0.,7.1),z),ry(rng.random()*PI)@rz(.13*side),scale)
        weathered(m,kit,'tor%d'%(j%4),'767a77',19,scale*.36)
    print('Grape rocks',expected+towers,flush=True)
    m.at()
    m.chunk=0


def arcades(m,kit):
    m.zone=1
    for j,s in enumerate((-1.,1.)):
        m.chunk=362+j
        turn=s*.337
        for i in (-3,-2,0,1,2,4,5):
            # A lower layer of older round arches supports the newer pointed gallery.
            p=np.array((s*63.,67.,172.))
            centre=ry(turn)@np.array((12.1*s*(i+.5),-9.9,1.18))
            m.at(p+centre,turn)
            vault_panel(m,kit,0)
        for k in range(4):
            m.at((s*(15.57+k*7.177),72.14,194.31),PI)
            vault_panel(m,kit,1)
        for k in range(3):
            m.at((s*(6.43+k*3.698),77.72,196.18),PI)
            vault_panel(m,kit,2)
    m.at()
    m.chunk=0


def roadside_trees(m,kit):
    from autumn import foliage,necropolis
    rng=np.random.default_rng(9981)
    m.zone=1
    for i,(x,z,r) in enumerate(HIGHLAND_TREES):
        m.chunk=203+i
        ty=i%3+(0 if r>.69 else 3)
        m.at((x,heath_height(x,z)-.041,z),rng.uniform(.0,TAU),r,mat=7)
        weathered(m,kit,'tree%d'%ty,'614a39',7)
        # Avoid thick foliage near the player. Individual drying leaves follow
        # physical terminal stations. Hollow trees expose the branching structure.
        if i in (2,6,10,13,16):continue
        sites=kit['buds%d'%ty]
        if i in (4,8,11,19):sites=sites[::3]
        foliage(m,sites.tolist(),rng,count=13 if ty<3 else 11)
    m.at()
    m.chunk=0
    necropolis(m,rng)
    m.at()

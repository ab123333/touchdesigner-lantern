"""Sewn construction for three orders. Bind cloth, hem, darning, inlay and
tassels to the same curvilinear coordinates. +Z goes into the wearer's back.
The raised couching thread follows the pleats, even at the free corners.
"""
from regalia import *

def collar(a):
    if not a.hero:return
    a.focus(1,25)
    w=a.suit.chest
    rng=a.rng
    dye=rgb(a.suit.fur)
    t=np.linspace(.606,TAU-.606,95)[None,:]
    u=np.linspace(.0,1.,13)[:,None]
    def ridge(t,u):
        sin,cos=np.sin(t),np.cos(t)
        l=1.+.29*u+.045*np.sin(PI*u)
        x=sin*(.246+.066*np.abs(sin))*l*w*.862
        y=.469+.026*np.sin(PI*u)-.151*u**1.629-.041*cos+.008*np.cos(6.*t+u)
        z=cos*(.174+.063*u)*w-.016+.014*np.sin(8.*t+u)
        return np.stack((x,y,z),-1)
    tone=dye*(.728-.301*u+.071*np.sin(21.*t+4.*u))[...,None]
    a.m.sheet(ridge(t,u),tone.reshape(-1,3),(.918,.416),rough=.931)
    # A dense undercoat with clumped locks and longer, much finer guard hairs.
    # The tip of each strand is free to ripple, its root stays in the hide.
    clusters=371
    bundle=5
    t=np.repeat(rng.uniform(.637,TAU-.637,clusters),bundle)[:,None]
    u=np.repeat(rng.uniform(.0,.907,clusters),bundle)[:,None]
    light=np.repeat(rng.uniform(.691,1.042,clusters),bundle)[:,None]
    length=np.repeat(rng.uniform(.086,.214,clusters),bundle)[:,None]
    swirl=np.repeat(rng.normal(size=clusters),bundle)[:,None]
    varying=rng.normal(size=(len(t),1))
    t+=varying*.024
    u+=rng.uniform(-.052,.052,t.shape)
    main=(np.arange(len(t))[:,None]%bundle==0)
    extent=length*(1.+.107*varying)
    width=rng.uniform(.0017,.0046,t.shape)+main*.0047
    k=np.linspace(0.,1.,7)[None,:]
    start=ridge(t,np.clip(u,0.,1.))
    r=extent*(.591-.376*u)*np.sin(1.971*k)+.031*k+.007
    d=extent*(.184*k+.829*k**1.534)-.019*np.sin(k*5.)
    phase=t+.236*k*np.sin(3.*t)+.091*swirl*k+.052*varying*k
    x=r*np.sin(phase)+.048*k*(swirl+.241*varying)
    y=-d+.011*np.cos(13.*k+8.*t)+.018
    z=r*np.cos(phase)*.751-.017*k
    mid=start+np.stack((x,y,z),2)
    side=unit(np.stack((np.cos(phase),.12*np.sin(k*3.+t),-np.sin(phase)),2))
    direction=unit(np.stack((np.sin(phase),.613-k*.434+t*.0,np.cos(phase)),2))
    width*=rng.uniform(.71,1.29,t.shape)
    taper=(.044+.823*(1.-k)+.494*np.sin(PI*k))**1.117
    half=width[...,None]*taper[...,None]
    p=np.stack((mid-half*side,mid+.397*half*direction,mid+half*side),axis=2)
    n=unit(direction[:,:,None,:]+side[:,:,None,:]*np.linspace(-.466,.466,3)[None,None,:,None])
    base=(.523+.487*k+.091*np.sin(k*7.72))*(light+.063*varying)
    c=base[...,None,None]*dye*np.array([.869,1.061,.914])[None,None,:,None]
    uv=np.broadcast_to(np.stack(np.meshgrid(np.linspace(.0,1.,3),k.ravel()),2),p.shape[:-1]+(2,))
    wind=np.stack((.179*k*k*np.ones_like(t),t*3.549+k*.621),2)
    ids=lattice(3,7)[None,:,:]+np.arange(len(t))[:,None,None]*21
    a.m.add(p,ids,n,uv,c.reshape(-1,3),np.broadcast_to(side[:,:,None,:],n.shape),mat=112,rough=.938,depth=.416,
            at3=np.repeat(wind.reshape(-1,2),3,axis=0))

def mantle(a):
    collar(a)
    if a.ash:return
    m=a.m
    a.focus(17,109)
    rng=a.rng
    width=(.257,.235) if a.hero else (.282,.334) if a.stag else (.294,.301)
    base=np.array(rgb(a.w))
    hem=rgb(a.g)
    shade=rgb(a.suit.lining)
    def pleat(u,v):
        u,v=np.broadcast_arrays(u,v)
        span=width[0]+width[1]*(v+.111*np.sin(PI*v))
        x=u*span+.017*np.sin(7.1*u+v*3.)+.017*v*v*np.sin(5.*u-7.*v)
        y=-1.185*v-(.032+.046*np.sin(v*PI))*(1.-u*u)+.008*np.cos(7.*u+4.*v)
        # Coarse pipe pleats with shallower, offset secondary folds. The two
        # vertical edges wrap around, instead of ending at the rib cage.
        freq=22.32*u+.814*np.sin(6.*u+1.62*v)+1.06*np.sin(3.219*v-1.68*u)
        folds=(.017+.023*v)*np.cos(freq)+.011*np.sin(1.934*freq+1.097*v)+.006*np.sin(58.*u-v*6.715)
        z=.123*u*u-.038+folds+.022*np.sin(5.45*u-4.*v)-.054*np.sin(v*PI)
        return np.stack((x,y,z),axis=-1)
    # A comb of worn, irregular rents. Remove triangles at the bottom and
    # in the field, keeping the holes physically open to light.
    def hemline(u):
        first=.972 if a.hero else 1.073 if a.stag else 1.015
        v=first-.075*u*u+.044*np.sin(u*8.531)+.017*np.sin(u*19.92)+.029*np.cos(27.1*u)
        for x,r,h in [(-.811,.011,.197),(-.482,.016,.108),(-.251,.019,.053),
                       (.173,.034,.099),(.429,.014,.201),(.83,.051,.098)]:
            v=v-h*np.exp(-((u-x)/r)**2)
        return v+.014*np.sin(u*167.)+.009*np.cos(u*259.)
    w,h=(145,74) if a.name in ORDERS else (83,48)
    u=np.linspace(-1.,1.,w)[None,:]
    v=np.linspace(0.,1.,h)[:,None]
    s=v*hemline(u)
    if a.star:
        s-=v**6*.104*(1.+np.sin(u*24.))
    s+=.0038*np.sin(u*127.+14.*v)*v
    q=pleat(u,s)
    un=u+0.*s
    n,t=grid_normal(q)
    # The exterior faces the follow camera. Keep the tangent convention of
    # the jacquard continuous on both sides of each pleat.
    if n[h//2,w//2,2]>0:n=-n
    fold=np.cos(u*24.49+1.31*np.sin(u*5.-v*4.))
    worn=np.clip(.219+.159*fold+.081*np.sin(u*36.-v*1.7)+.291*v*v,.0,1.)
    c=base+(shade-base)*worn[...,None]
    c*=.86+.197*np.sin(PI*v)[...,None]+.083*fold[...,None]
    trim=(np.abs(u)>.886)&(np.abs(u)<.933)
    band=(np.abs(un)>.633)&(np.abs(un)<.73)&(s<.884)
    c=np.where(trim[...,None],c*.477+.36*hem,c)
    c=np.where(band[...,None],c*.79+.35*shade,c)
    dust=np.clip((s-.68)*.94+.047*np.sin(un*36.+v*39.),0.,.381)
    c=c*(1.-dust[...,None])+rgb('604d34')*dust[...,None]
    uv=np.stack((.5+.5*un,s),2)
    attrs=np.stack((s,un),2).reshape(-1,2)
    face=lattice(w,h)
    rows,cols=np.divmod(face[:,0],w)
    uv0=un.ravel()[face].mean(1)
    sv=s.ravel()[face].mean(1)
    hole=np.zeros(len(face),dtype=bool)
    for j in range(14 if a.hero else 22 if a.stag else 36):
        x=rng.uniform(-.957,.957)
        y=rng.uniform(.554,.981)
        r=rng.uniform(.004,.036)
        length=rng.uniform(.021,.113)
        hole|=((uv0-x+.018*np.sin(38.*sv))/r)**2+((sv-y)/length)**2<1.
    if a.star:
        for j in range(-4,5):
            hole|=(abs(uv0-j*.217-.014*np.sin(sv*8.+1.31*j))<.016+.016*sv)&(sv>.275+.146*math.cos(j*2.8))
    m.add(q,face[~hole],n,uv,c.reshape(-1,3),t,flip=np.zeros(w*h,dtype='u1'),
          rough=.881,depth=.681,at3=attrs)
    def stitch(x,y,r=.003,tone='b39052',light=.019):
        u,v=np.broadcast_arrays(x,y)
        line=pleat(u,v)-Z*(.003+r*.439)
        m.path(line,r,tone,4,rough=.469,metal=.441,depth=.43,glow=light,
               at3=np.repeat(np.stack((v,u),1),5,axis=0))
    # Each order bears a separate armorial device on the actual cloth.
    angle=np.linspace(.0,TAU,103)
    y=.407 if a.hero else .351
    if not a.star:
        for j,r in enumerate((.154,.193,.326,.353)):
            x=r*np.sin(angle)
            v=y+.334*r*np.cos(angle)
            stitch(x,v,.0025 if j%2 else .0043,a.g if j%2 else 'a77e45')
        for j in range(11 if a.hero else 17):
            p=TAU*j/(11 if a.hero else 17)
            k=np.linspace(.0,1.,17)
            f=.19+.146*np.sin(PI*k)
            alpha=p+.158*np.sin(TAU*k)
            stitch(f*np.sin(alpha),y+.334*f*np.cos(alpha),.003,a.g)
        for sign in (-1.,1.):
            v=np.linspace(.031,.829,83)
            for u0 in (.893,.942):stitch(sign*u0,v,.0029,a.g)
            stitch(sign*(.71+.04*np.sin(v*62.)),v,.0026,CLAY)
            k=np.linspace(.0,1.,32)
            for j in range(5):
                y0=y+.107+j*.05
                x=sign*(.013+(.149+j*.036)*k+.041*np.sin(k*PI))
                stitch(x,y0+.012*k-.094*k*k,.003 if j<2 else .0025,a.g)
        stitch(0.,np.linspace(y-.23,y+.353,94),.0041,a.g)
    else:
        for j,r in enumerate((.213,.32)):
            stitch(r*np.sin(angle),.228+.311*r*np.cos(angle),.0043,a.g)
    # Split fibres and dangling cords sewn in the last intact row.
    for i in range(104):
        x=rng.uniform(-.99,.99)
        index=round((x+1.)*.5*(w-1))
        x=un[-1,index];y=s[-1,index]
        k=np.linspace(.0,1.,6)
        end=min(1.112,y+rng.uniform(.012,.126))
        xx=x+k*rng.uniform(-.024,.024)
        yy=y-.028+(end-y+.028)*k
        line=pleat(xx,yy)-Z*.012*k[:,None]
        m.path(line,np.linspace(.0046,.00027,6),a.w if i%6 else '937453',3,rough=.89,depth=.516,
               at3=np.repeat(np.stack((yy,xx),1),4,axis=0))

def vestment(a):
    # The regent's cope wraps both shoulders. It separates at the front
    # rather than intersecting the floating censer or the swing of the bell.
    a.focus(1,23)
    m=a.m
    w=a.suit.chest
    for layer in (1,0):
        t=np.linspace(.411-.12*layer,TAU-.411+.12*layer,101)[None,:]
        s=np.linspace(.0,1.,23)[:,None]
        sign=np.where(np.sin(t)>0,1.,-1.)
        high=(.149+.051*np.cos(4.*t))*(1.-s)**2
        hem=.141*(1.+np.cos(t))+.036*np.cos(t*7.58+layer)
        y=.494+.048*np.sin(s*PI)-s*(.223+.139*layer+hem)+high
        g=.021*np.sin(18.*t+1.217*s)+.011*np.cos(31.*t-.87*s)
        span=.153+.271*(1.-(1.-s)**3)-.041*layer*s+g
        x=np.sin(t)*span*w
        z=np.cos(t)*(.219+.101*s+g)*w-.023-.029*layer*np.sin(t)**2
        p=np.stack([x,y,z],2)
        tint=rgb('263833' if layer else '31514b')*(.821+.167*np.cos(t*13.942+s)+.087*np.sin(t*26.179-s))[...,None]
        tint[-2:]=.47*rgb(a.g)
        m.sheet(p,tint.reshape(-1,3),(2.71,1.12),rough=.864,depth=.814)
        for k in (0,100):a.rib(p[:,k],.0097,a.g,n=5,mat=27,**BRASS)
        for k in (-1,-3):a.rib(p[k],.0061,a.g,n=5,mat=27,**BRASS)
        for j in range(2,99,4):
            bead=p[-1,j]+unit(p[-1,j]-.341*UP)*.016
            a.rib([p[-1,j],bead,bead-UP*.036],[.013,.009,.011],a.g,n=5,mat=27,**BRASS)
            m.ball(bead-UP*.044,(.011,.021,.011),PALE,7,mat=27,**RIM)
    a.focus(1)
    for s in (-1.,1.):
        p=np.array([s*.17,.391,.308])
        a.mark(p,.051,ry(.33*s),8)
        for j in range(5):
            q=p+UP*(.074+.028*j)+X*s*.009*j
            a.rib([p,q-X*s*.06+Z*.028,q+X*s*.033-Z*.063],[.007,.009,.001],steps=13)

def trim(a):
    if a.stag:vestment(a)
    # Small overlapping rings stretch across the throat and both gaps at
    # the inner elbow. A shared mesh and continuous uv per ring, no alpha card.
    a.focus(2)
    m=a.m
    if not (a.hero or a.stag):return
    centers=[];normals=[];twist=[];lights=[]
    rng=a.rng
    for j in range(6):
        for phi in np.linspace(.97,TAU-.97,41)+.035*(j%2):
            h=.077-.018*j+.047*math.cos(phi)-.018*math.cos(phi*3.+.27*j)
            v=circle(phi)
            c=np.array([.141+.003*j,1.,.167+.006*j])*v+UP*h
            n=unit(v+.649*stem(phi)*(1. if j%2 else -1.))
            centers.append(c);normals.append(n);lights.append(.729+rng.random()*.341)
    n=np.array(normals)
    u=unit(np.cross(n,UP))
    w=unit(np.cross(n,u))
    q=np.linspace(.0,TAU,10)[None,:,None,None]
    t=np.linspace(.0,TAU,5)[None,None,:,None]
    v=u[:,None,None,:]*np.cos(q)+w[:,None,None,:]*np.sin(q)
    axis=unit(v*np.cos(t)+n[:,None,None,:]*np.sin(t))
    p=np.array(centers)[:,None,None,:]+.0113*v+.0031*axis
    f=lattice(5,10)+np.arange(len(n))[:,None,None]*50
    c=rgb('897966')*np.array(lights)[:,None]
    m.add(p,f,axis,p[:,:,:,[0,1]]*1.6,np.repeat(c,50,axis=0),**BRASS)

"""Heightfield, cobbles, autumn heath, rock strata and horizon. All world units are metres."""
import highland as land
from highland import *
from geometry import *
import os
import json

SOIL=17
GROUND_TINT='c8c2a7'
GESTURE_STEP=HEATH_STEP


def draw_sky(m):
    m.zone=3;m.at(mat=101)
    a=np.linspace(-math.pi,math.pi,181)[None,:]
    b=np.linspace(-math.pi*.496,math.pi*.496,96)[:,None]
    x,y,z=np.broadcast_arrays(np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b))
    d=np.stack((x,y,z),2)
    st=np.stack(np.broadcast_arrays(.64+a/TAU,np.clip(.5-b/(PI*1.4),.001,.498)),2)
    m.sheet(d*(3490. if land._COAST_GRID is not None else 1750.),'ffffff',normal=-d,uv=st)
    m.zone=1


def trails(x,z,include_spans=True):
    dist=np.full_like(x,200.,dtype='f')
    spans=SPANS[:-1] if include_spans else ()
    for a,b,*_ in ROAD_EDGES+spans:
        u,v=b[0]-a[0],b[2]-a[2]
        t=np.clip(((x-a[0])*u+(z-a[2])*v)/(u*u+v*v),0.,1.)
        dist=np.minimum(dist,np.hypot(x-a[0]-u*t,z-a[2]-v*t))
    return dist


def soil_uv(p):
    return p[...,[0,2]]/5.72


def grade(x,z):
    y=heath_height(x,z)
    t=np.array((.12,heath_height(x+.06,z)-heath_height(x-.06,z),0.))
    b=np.array((0.,heath_height(x,z+.06)-heath_height(x,z-.06),.12))
    n=unit(np.cross(b,t));right=unit(t)
    return np.column_stack((right,n,np.cross(right,n)))


class Heath:
    def __init__(self):
        self.i0,self.j0=-195,-56
        if land._COAST_GRID is not None:self.i0,self.j0=-200,-60
        self.x,self.z=np.meshgrid(np.arange(self.i0,1-self.i0)*HEATH_STEP,
                                  np.arange(self.j0,571 if self.i0==-200 else 569)*HEATH_STEP)
        self.h=np.array([land._heath_height(x,z) for x,z in zip(self.x.ravel().tolist(),self.z.ravel().tolist())]).reshape(self.x.shape)
        self.v=np.stack((self.x,self.h,self.z),2)
        self.n,self.t=grid_normal(self.v)
        self.moss=trails(self.x,self.z)
        self.track=np.maximum(.22,1.27+.16*np.sin(self.z*1.7)+.11*np.cos(self.x*2.3))
        self.fertile=(self.moss>self.track+.59)&(self.n[:,:,1]>.835)&(self.h>42.)
        for a,b,w in SPANS[:-1]:
            u,v=b[0]-a[0],b[2]-a[2]
            t=np.clip(((self.x-a[0])*u+(self.z-a[2])*v)/(u*u+v*v),0.,1.)
            self.fertile&=np.hypot(self.x-a[0]-u*t,self.z-a[2]-v*t)>w+.3
        for x,y,z in (*HIGHLAND_CAMPS,*HIGHLAND_SEALS,HIGHLAND_WINCH,HIGHLAND_MENDICANT):
            self.fertile&=np.hypot(self.x-x,self.z-z)>1.
        # Give a thin fringe to the paths without grass crossing the joint.
        self.patch=np.clip(.47+.22*np.sin(self.x*.77+.31*self.z)+.21*np.cos(self.z*.95)+.11*np.sin(self.x*2.21)*np.cos(self.z*1.57),.05,.96)

    def cell(self,x,z):
        return np.rint(z/HEATH_STEP).astype(int)-self.j0,np.rint(x/HEATH_STEP).astype(int)-self.i0

    def sample(self,x,z,field):
        u=x/HEATH_STEP-self.i0;v=z/HEATH_STEP-self.j0
        i=np.floor(u).astype(int);j=np.floor(v).astype(int)
        a,b=u-i,v-j
        if field.ndim==3:a,b=a[:,None],b[:,None]
        c=np.maximum(a+b-1.,0.)
        return field[j,i]*(1.-a-b+c)+field[j,i+1]*(a-c)+field[j+1,i]*(b-c)+field[j+1,i+1]*c

    def mesh(self,m):
        m.at(mat=17);m.zone=1
        h,w=self.x.shape
        f=lattice(w,h)
        vs=self.v.reshape(-1,3)
        normal=self.n.reshape(-1,3)
        tan=self.t.reshape(-1,3)
        pos=vs[f].mean(1)
        a,b,c=vs[f].transpose(1,0,2)
        N=unit(np.cross(b-a,c-a))
        tx=N[:,1]
        edge=np.clip((self.moss-self.track+.77)/1.42,0.,1.).ravel()
        # Continuous dirt shoulder. The grass shader samples the same UVs and tint.
        ground=rgb('e6c998')+edge[:,None]*(rgb(GROUND_TINT)-rgb('e6c998'))
        tiles=np.where(tx<.667,19,17)
        # Keep the rendered, byte-quantised vertex tint and actual face class
        # for every triangle. Nearest-grid eligibility alone can put blades
        # over the next triangle's exposed cliff lip.
        self.ground_rgb=np.clip(ground,0,255).astype('u1').reshape(h,w,3)/255.
        self.soil_faces=(tiles==17).reshape(h-1,w-1,2)
        code=(pos[:,0]/48.).astype(int)+12*(pos[:,2]/38.).astype(int)
        for k in np.unique(code):
            m.chunk=int(k)
            for section,tint in ((17,GROUND_TINT),(19,'8e8579')):
                faces=f[(tiles==section)&(code==k)&(pos[:,1]>2.21)]
                sub,ix=np.unique(faces.ravel(),return_inverse=True)
                if len(sub)<3:continue
                p=vs[sub].copy();n=normal[sub];t=tan[sub]
                uv=soil_uv(p)
                if section==19:
                    uv=np.stack((p[:,0]*.82+.56*p[:,2],-p[:,1]+.29*p[:,0]),1)/6.46
                    tint=rgb(tint)[None,:]*np.clip((p[:,1:2]-8.)/44.,.49,1.)
                else:tint=ground[sub]
                m.add(p,ix.reshape(-1,3),n,uv,tint,t,np.ones(len(p)),mat=section,rough=.84,depth=1.08)
        m.chunk=0

    def heath(self,m,kit):
        m.at(mat=100);m.zone=1
        rng=np.random.default_rng(751)
        sites=kit['grass']
        family=kit['mother']
        p=sites[:,[0,2]]
        shades=255*np.sqrt(np.clip(sites[:,6:9],.0,.86))
        size=(.413+.09*sites[:,9])*sites[:,4].clip(.47,1.337)
        index=np.repeat(np.arange(len(p)),rng.integers(7,14,len(p)))
        a=rng.uniform(0,TAU,len(index))
        offset=rng.rayleigh(.117,len(index))
        x=p[index,0]+np.cos(a)*offset
        z=p[index,1]+np.sin(a)*offset
        i,j=self.cell(x,z)
        u=x/HEATH_STEP-self.i0
        v=z/HEATH_STEP-self.j0
        left,back=np.floor(u).astype(int),np.floor(v).astype(int)
        second=((u-left)+(v-back)>1.).astype(int)
        angle=unit(self.sample(x,z,self.n))[:,1]
        ok=self.fertile[i,j]&self.soil_faces[back,left,second]&(angle>.804)
        # A surviving daughter must still have a visible mother. Do this
        # before the per-blade expansion, not by nearest-neighbour matching.
        present=np.bincount(index[ok],minlength=len(family))>0
        ok&=present[family[index]]
        x,z,index,a=x[ok],z[ok],index[ok],a[ok]
        occupied=np.unique(index)
        parents=int((family[occupied]==occupied).sum())
        assert parents and np.isin(family[occupied],occupied).all()
        feet=self.sample(x,z,self.h)
        near=unit(self.sample(x,z,self.n))
        xyz=np.column_stack((x,feet-.021,z))
        h=size[index]*rng.uniform(.54,1.26,len(x))
        side=rng.uniform(.008,.017,len(x))
        bend=h*rng.uniform(.13,.65,len(x))
        head=np.column_stack((bend*np.cos(a)+.21*h,h,bend*np.sin(a)))
        mid=head*.59;mid[:,0]-=.069*h;mid[:,1]+=.051*h
        flat=side[:,None]*np.column_stack((-np.sin(a),np.zeros(len(x)),np.cos(a)))
        blades=np.stack((xyz-flat,xyz+flat,xyz+mid-.67*flat,xyz+mid+.67*flat,xyz+head),1)
        patch=shades[index]*rng.uniform(.73,1.06,(len(x),1))
        color=patch[:,None,:]*np.array([.61,.61,.86,.86,1.19])[None,:,None]
        blade=unit(np.column_stack((-np.cos(a),rng.uniform(.57,1.48,len(x)),-np.sin(a))))
        mat=np.broadcast_to(soil_uv(xyz)[:,None,:],(len(x),5,2))
        # Blade normals are already in the vertex buffer. Use the free UV
        # channels for the real RGB interpolated at this blade's foot. Wind
        # phase is evaluated from root coordinates in the vertex shader.
        soil=self.sample(x,z,self.ground_rgb)
        wave=np.empty((len(x),5,2))
        wave[:,:,0]=(0.,0.,.58,.58,1.)
        wave[:,:,1]=soil[:,0:1]
        cells=np.floor((x+80.)/24)+15*np.floor((z+24.)/24)
        for k in np.unique(cells):
            m.chunk=int(k)
            at=cells==k
            def repeat(val):return np.repeat(val[at],5,axis=0)
            f=np.array([[0,2,1],[1,2,3],[2,4,3]])+np.arange(at.sum())[:,None,None]*5
            m.add(blades[at],f,repeat(blade),mat[at],color[at].reshape(-1,3),
                  at1=repeat(near[:,[2,0]]),at2=wave[at].reshape(-1,2),at3=repeat(soil[:,1:3]))
        m.chunk=0
        m.stats['heath']={'mothers':parents,'recruits':len(occupied)-parents,'blades':len(x),
                          'families_without_parent':int((~present[family[occupied]]).sum()),
                          'ground_normal_y_min':round(float(near[:,1].min()),4),'travel_clearance':round(float(self.moss[i[ok],j[ok]].min()),3),
                          'bounds':np.round(np.array([xyz.min(0),xyz.max(0)]),2).tolist()}
        print(m.stats['heath'],flush=True)

def broken_paving(m):
    m.at(mat=9);m.zone=1
    rng=np.random.default_rng(120)
    p=[];d=[];rot=[];dye=[]
    for i,(a,b) in enumerate(ROAD_EDGES):
        dx,dz=b[0]-a[0],b[2]-a[2]
        length=math.hypot(dx,dz)
        az=math.atan2(dx,dz)
        for off in np.arange(.33,length,.537):
            worn=.5+.35*math.cos(1.04*off+i)
            for q in (-1,0,1):
                if rng.random()>.31+worn*.62-abs(q)*.12:continue
                lateral=.732*q+rng.normal()*.095
                x=a[0]+(dx*off+dz*lateral)/length
                z=a[2]+(dz*off-dx*lateral)/length
                y=heath_height(x,z)
                if y<45.:continue
                p.append((x,y-.121+rng.random()*.047,z))
                d.append((rng.uniform(.418,.79),.187,rng.uniform(.339,.541)))
                rot.append(grade(x,z)@ry(az+rng.normal()*.062)@rx(.051*rng.normal()))
                dye.append(rgb('978a77')*rng.uniform(.71,1.04))
    m.boxes(p,d,np.array(dye),rot,tile=1.74,depth=1.21,mat=2)
    # Gravel on the verge. Canted and buried, leaving a camera-height silhouette.
    q=rng.uniform((-69,-11),(69,205),(50000,2))
    dist=trails(*q.T)
    q=q[(dist>.96)&(dist<2.71)][:1960]
    pos=np.array([(x,heath_height(x,z),z) for x,z in q])
    angle=[ry(a)@rx(.28*math.sin(a*4.6))@rz(.59*math.cos(a*3.7)) for a in rng.uniform(0,TAU,len(q))]
    size=rng.uniform((.044,.022,.059),(.28,.127,.18),pos.shape)
    m.boxes(pos,size,rgb('aca390')*rng.uniform(.53,1.11,(len(pos),1)),angle,tile=1.36,mat=20)


def crags(m,p,s,rot,c,mat=19,n=9,tile=5.,seed=726):
    if len(p)==0:return
    p,s=np.asarray(p),np.broadcast_to(s,np.shape(p))
    rng=np.random.default_rng(seed)
    phi=np.linspace(0.,TAU,n+1)
    radii=rng.uniform(.761,1.156,(len(p),1,n+1))
    amplitudes=np.array([.955,1.,.878,.744,.573,.01])
    radii=radii*rng.uniform(.924,1.074,(len(p),6,n+1))*amplitudes[None,:,None]
    y=np.array([-1.,-.35,.421,.77,.932,.963])[None,:,None]+rng.uniform(-.045,.045,radii.shape)
    q=np.stack((radii*np.sin(phi),y,radii*np.cos(phi)),3)
    q[:,:,-1]=q[:,:,0]
    q*=s[:,None,None,:]
    # Unwrap the shoulder by actual surface distance. The former lat-long
    # projection squeezed the final band into a needle and left a pinhole.
    # Keep a broad chipped plateau with its own mapping in local stone axes.
    axes=np.asarray(rot)
    local=q.copy()
    q=np.einsum('nhwc,nrc->nhwr',q,axes)+p[:,None,None,:]
    shade=rng.uniform(.65,1.1,(len(p),1,1,1))*np.clip(.83+.28*y[:,:,:,None],.59,1.13)
    shade[:,:,-1]=shade[:,:,0]
    side=q[:,:4]
    v,u=np.gradient(side,axis=(1,2))
    u[:,:,0]=u[:,:,-1]=.5*(u[:,:,0]+u[:,:,-1])
    normal=unit(np.cross(u,v))
    dx=np.linalg.norm(np.diff(side,axis=2),axis=3).mean(axis=1)
    dy=np.linalg.norm(np.diff(side,axis=1),axis=3).mean(axis=2)
    tx=np.cumsum(np.pad(dx,((0,0),(1,0))),axis=1)
    ty=np.cumsum(np.pad(dy,((0,0),(1,0))),axis=1)
    uv=np.stack(np.broadcast_arrays(tx[:,None,:],ty[:,:,None]),3)/tile
    bias=np.mod(p[:,[0,2]]*.753,1.)
    uv+=bias[:,None,None]
    f=lattice(n+1,4)+np.arange(len(p))[:,None,None]*(n+1)*4
    m.add(side,f,normal,uv,(shade[:,:4]*rgb(c)).reshape(-1,3),u,mat=mat,depth=1.18)
    # Cap triangles have the same rim coordinates but a separate tangent
    # plane. A single centre vertex seals each boulder from the top.
    centre=np.zeros((len(p),1,3))
    centre[:,0,1]=s[:,1]*.996
    cap=np.concatenate((local[:,3:5,:n].reshape(len(p),2*n,3),centre),axis=1)
    upper=np.einsum('nwc,nrc->nwr',cap,axes)+p[:,None,:]
    capUV=cap[:,:,[0,2]]/tile+bias[:,None]
    i=np.arange(n)
    j=(i+1)%n
    tris=np.vstack((np.stack((i,j,i+n),1),np.stack((j,j+n,i+n),1),
                    np.stack((i+n,j+n,np.full(n,2*n)),1)))
    tris=tris+np.arange(len(p))[:,None,None]*(2*n+1)
    grad=unit(np.cross(q[:,4,:n]-q[:,3,:n],u[:,3,:n]))
    up=axes[:,:,1]
    grad=np.where(np.sum(grad*up[:,None],2,keepdims=True)<0.,-grad,grad)
    centreN=up[:,None]
    cn=np.concatenate((unit(grad+.83*normal[:,3,:n]),unit(grad+1.3*centreN),centreN),axis=1)
    col=np.concatenate((shade[:,3:5,:n].reshape(len(p),2*n,1),
                        shade[:,5,:n].mean(axis=1,keepdims=True)),axis=1)*rgb(c)
    tan=np.broadcast_to(axes[:,None,:,0],upper.shape)
    m.add(upper,tris,cn,capUV,col.reshape(-1,3),tan,np.ones(upper.shape[:2],dtype='u1').ravel(),
          mat=mat,depth=1.18)


def headlands(m):
    m.at(mat=19);m.zone=1
    rng=np.random.default_rng(718)
    # Tors, sea stacks and slate splinters form a skirt under the entire route.
    for index,road in enumerate(LANDS):
        m.chunk=index+20
        pts=[];size=[];rot=[]
        for a,b in zip(road,road[1:]):
            u,v=b[0]-a[0],b[2]-a[2]
            length=math.hypot(u,v)
            for side in (-1,1):
                for i in np.arange(0.,length,1.67):
                    span=(a[3]+(b[3]-a[3])*i/length+rng.uniform(-.46,2.2))*side
                    x,z=a[0]+(i*u+span*v)/length,a[2]+(i*v-span*u)/length
                    if trails(np.array([x]),np.array([z]))[0]<4.3:continue
                    top=min(a[1]+(b[1]-a[1])*i/length+rng.uniform(-1.,1.33),heath_height(x,z)+rng.uniform(.4,3.3))
                    top=max(15.,top)
                    half=top*.51
                    pts.append((x,top-half,z))
                    size.append((rng.uniform(1.18,3.53),half,rng.uniform(1.47,3.4)))
                    rot.append(ry(rng.uniform(0,TAU))@rx(rng.uniform(-.064,.051)))
        crags(m,pts,size,rot,'998c79',19,9,6.12,index)
    m.chunk=0
    # Scarps beyond the ravine. Leave the low sun a gap between the needles.
    for layer in range(3 if land._COAST_GRID is None else 0):
        m.chunk=100+layer
        pts=[];size=[];rot=[]
        count=(81,94,131)[layer]
        for a in np.arange(count)*TAU/count:
            x=math.sin(a)*(135.+layer*71.+rng.uniform(0,29))
            z=93.+math.cos(a)*(191.+layer*79.+rng.uniform(-28,33))
            top=rng.uniform(37.,74.)+layer*14.+17.*math.sin(a*7.4+layer)
            if -.54<math.atan2(x,z)<.371 and z>0.:top*=.57
            width=rng.uniform(14.2,39.)*(1.+layer*.41)
            pts.append((x,top*.39,z))
            size.append((width,.612*top,width*.973))
            rot.append(ry(rng.uniform(.0,TAU))@rx(.096*rng.normal())@rz(.091*rng.normal()))
        crags(m,pts,size,rot,'526061',4,17,12.,layer+170)
    m.chunk=0
    # Tumbled stone on the shoulders, hand-sized chips to waist-high strata.
    xy=rng.uniform((-68,-12),(68,209),(25000,2))
    dist=trails(*xy.T)
    xy=xy[(dist>3.14)&(dist<14.)]
    rocks=np.array([(x,heath_height(x,z)-.12,z) for x,z in xy])
    rocks=rocks[rocks[:,1]>42.][:819]
    widths=rng.uniform(.175,.771,len(rocks))
    sizes=rng.uniform([.79,.39,.64],[1.36,.875,1.19],rocks.shape)*widths[:,None]
    rot=[ry(a)@rx(.29*math.cos(a)) for a in rng.uniform(0,TAU,len(rocks))]
    crags(m,rocks,sizes,rot,'918570',20,7,2.82)
    if land._COAST_GRID is not None:return
    # Lake beneath the gorge.
    m.at(mat=8)
    m.box((0,14.,81.),(700.,2.,700.),'334245',rough=.24,depth=.62,tile=26.)

"""Portable procedural mesh writer for Cairn. Metres, Y up, +Z into the valley.

An object can either be static or bound to a rigid joint in TouchDesigner's pose.
There is no camera-dependent baking. Normals and tangent handedness follow UVs.
"""
import struct
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np

TAU=math.tau
PI=math.pi
UP=np.array((0.,1.,0.))
X=np.array((1.,0.,0.))
Z=np.array((0.,0.,1.))
I=np.eye(3)


def unit(a):
    return a/np.maximum(1.e-9,np.linalg.norm(a,axis=-1,keepdims=True))


def rx(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((1.,0.,0.),(0.,c,-s),(0.,s,c)))


def ry(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((c,0.,s),(0.,1.,0.),(-s,0.,c)))


def rz(a):
    c,s=math.cos(a),math.sin(a)
    return np.array(((c,-s,0.),(s,c,0.),(0.,0.,1.)))


@lru_cache(128)
def lattice(w,h):
    # one vertex per corner, shared within a smooth sheet
    a=(np.arange(h-1)[:,None]*w+np.arange(w-1)).ravel()
    return np.stack([a,a+w,a+1,a+1,a+w,a+w+1],1).reshape(-1,3)


@lru_cache(640)
def rgb(c):
    return np.array(tuple(bytes.fromhex(c)),dtype='f') if isinstance(c,str) else np.array(c,dtype='f')


def color(c):
    return rgb(c) if isinstance(c,(str,tuple)) else np.asarray(c)


def dims(a,n):
    return np.broadcast_to(a,(n,2))


def tangent(n):
    k=np.zeros_like(n)
    k[:,0]=1.
    k[np.abs(n[:,0])>.9]=Z
    return unit(k-n*np.sum(k*n,1,keepdims=True))


def metric_uv(p,tile=1.,scale=1.):
    """Unwrap a spindle or a bent tube using metres instead of row indices.

    Keep meridians aligned through steps in the radius. The longest parallel
    supplies the U distribution, including any elliptical sections. V includes
    the distance travelled around shoulders, lips and undercuts.
    """
    steps=np.linalg.norm(np.diff(p,axis=1),axis=2)
    longest=steps[steps.sum(axis=1).argmax()]
    length=np.linalg.norm(np.diff(p,axis=0),axis=2).mean(axis=1)
    u=np.r_[0.,np.cumsum(longest)]*scale/tile
    v=np.r_[0.,np.cumsum(length)]*scale/tile
    return np.stack(np.meshgrid(u,v),axis=-1)


def grid_normal(grid):
    v,u=np.gradient(grid,axis=(0,1))
    t=unit(u)
    n=unit(np.cross(v,u))
    return n,t


@lru_cache(1)
def dressed_solid():
    signs=np.array([[i,j,k] for i in (-1.,1.) for j in (-1.,1.) for k in (-1.,1.)])
    corners=np.repeat(signs,3,0)
    axes=np.tile(I,(8,1))
    v=corners*(.64+.36*axes)
    indices=[];out=[];along=[]
    for i in (-1,0,1):
        for j in (-1,0,1):
            for k in (-1,0,1):
                if i==j==k==0:continue
                n=unit(np.array([i,j,k],dtype=float))
                dots=v@n
                ix=np.flatnonzero(abs(dots-dots.max())<1e-6)
                u=unit(np.cross(UP if abs(n[1])<.99 else Z,n))
                w=np.cross(n,u)
                ix=ix[np.argsort(np.arctan2(v[ix]@w,v[ix]@u))]
                for a in range(1,len(ix)-1):
                    indices.extend((ix[0],ix[a],ix[a+1]))
                    out.extend((n,n,n))
                    along.extend((u,u,u))
    assert len(indices)==44*3
    return corners,axes,np.array(indices),np.array(out),np.array(along)


class Model:
    def __init__(self):
        self.revision=3
        self.parts=defaultdict(list)
        self.lamps=[]
        self.zone=1
        self.joint=0
        self.chunk=0
        self.material=2
        self.offset=np.zeros(3)
        self.spin=I
        self.scale=1.
        self.options={}
        self.stats={}

    def at(self,pos=(0,0,0),az=0.,scale=1.,mat=None,joint=0):
        self.offset=np.array(pos)
        self.spin=ry(az) if np.isscalar(az) else az
        self.scale=scale
        self.joint=joint
        if mat is not None:self.material=mat
        return self

    def lamp(self,p,watt,radius,dye=(1.,.431,.158),key=0):
        self.lamps.append((*self.loc(p),*dye,watt,radius,self.zone,key))

    def loc(self,v):
        return np.asarray(v)*self.scale@self.spin.T+self.offset

    def add(self,p,f,n,uv,c='b7ab93',tan=None,flip=None,mat=None,rough=.68,metal=.0,glow=.0,depth=.85,
            wind=(0.,0.),at1=None,at2=None,at3=None,simple=False):
        p=np.asarray(p).reshape(-1,3)
        n=unit(np.asarray(n).reshape(-1,3))
        f=np.asarray(f).reshape(-1,3).astype('i')
        L=len(p)
        uv=np.asarray(uv).reshape(-1,2)
        if tan is None:tan=tangent(n)
        else:
            # Project the tangent back onto the actual shading plane. Tangents
            # from a curved UV seam must be orthogonal for grazed normal maps.
            tan=np.asarray(tan).reshape(-1,3)
            tan=unit(tan-n*np.sum(n*tan,axis=1,keepdims=True))
            bad=np.sum(tan*tan,axis=1)<.5
            if bad.any():tan[bad]=tangent(n[bad])
        # Orient each triangle by its actual exterior, including mirrored parts.
        if not simple:
            i,j,k=f.T
            normal=np.cross(p[j]-p[i],p[k]-p[i])
            inv=np.sum(normal*(n[i]+n[j]+n[k]),1)>0.
            f[inv]=f[inv,::-1]
        buf=np.empty((L,18),dtype='<f')
        buf[:,:3]=self.loc(p)
        buf[:,3:6]=n@self.spin.T
        buf[:,6:9]=tan@self.spin.T
        buf[:,9:11]=uv
        buf[:,11:13]=at1 if at1 is not None else (rough,metal)
        buf[:,13]=glow
        buf[:,14]=depth
        if at2 is not None:buf[:,13:15]=at2
        buf[:,15:17]=at3 if at3 is not None else wind
        u=buf.view('uint8')
        u[:,68:71]=np.clip(color(c),0,255)
        u[:,71]=0 if flip is None else flip
        self.parts[self.zone,self.joint,self.material if mat==None else mat,self.chunk].append((buf,f))

    def sheet(self,p,c,tiling=(1,1),normal=None,uv=None,**kw):
        p=np.asarray(p)
        h,w=p.shape[:2]
        n,u=grid_normal(p)
        if normal is not None:n=np.broadcast_to(normal,p.shape)
        if uv is None:uv=np.stack(np.meshgrid(np.linspace(0,tiling[0],w),np.linspace(0,tiling[1],h)),2)
        if np.allclose(p[:,0],p[:,-1],atol=1.e-6,rtol=0.):
            u[:,0]=u[:,-1]=unit(u[:,0]+u[:,-1])
        flip=(np.sum(np.cross(n,u)*np.gradient(p,axis=0),2)<0).ravel()
        self.add(p,lattice(w,h),n,uv,c,u,flip,**kw)

    def box(self,p,d,c='b7ab93',r=None,tile=2.8,**kw):
        self.boxes(np.array([p]),np.array([d]),c,None if r is None else np.array([r]),tile=tile,**kw)

    def boxes(self,p,d,c='b7ab93',rot=None,tile=2.8,**kw):
        p=np.asarray(p,dtype='f').reshape(-1,3)
        if not len(p):return
        d=np.broadcast_to(np.array(d,dtype='f'),p.shape)
        cnt=len(p)
        rows=np.array([[[1,-1,1],[1,-1,-1],[1,1,1],[1,1,-1]],
                       [[-1,-1,-1],[-1,-1,1],[-1,1,-1],[-1,1,1]],
                       [[-1,1,1],[1,1,1],[-1,1,-1],[1,1,-1]],
                       [[-1,-1,-1],[1,-1,-1],[-1,-1,1],[1,-1,1]],
                       [[-1,-1,1],[1,-1,1],[-1,1,1],[1,1,1]],
                       [[1,-1,-1],[-1,-1,-1],[1,1,-1],[-1,1,-1]]],dtype='f')
        norm=np.repeat((X,-X,UP,-UP,Z,-Z),4,axis=0)
        u=(rows[:,1]-rows[:,0])*.5
        v=(rows[:,2]-rows[:,0])*.5
        n=np.broadcast_to(norm,(cnt,24,3))
        t=np.broadcast_to(np.repeat(u,4,0),n.shape)
        pts=rows.reshape(24,3)*d[:,None,:]*.5
        if rot is not None:
            rn=np.asarray(rot).reshape(-1,3,3).transpose(0,2,1)
            pts,n,t=pts@rn,n@rn,t@rn
        pts+=p[:,None,:]
        uv=np.zeros((cnt,6,4,2),dtype='f')
        uv[:,:,1::2,0]=np.abs(d@u.T)[:,:,None]*self.scale/tile
        uv[:,:,2:,1]=np.abs(d@v.T)[:,:,None]*self.scale/tile
        f=(np.arange(cnt*6)[:,None,None]*4+lattice(2,2)).reshape(-1,3)
        if color(c).ndim==2:c=np.repeat(c,24,axis=0)
        self.add(pts,f,n,uv,c,t,**kw)

    def dress(self,p,d,c='b7ab93',rot=None,cut=.038,tile=2.16,weather=.0,**kw):
        """A solid with six dressed faces, twelve chamfers and eight hip cuts.

        Use shared corners for the topology but split normals on the arrises.
        Vertex perturbation is deterministic, and matched on every adjoining
        face so that a damaged corner cannot open a hole at close range.
        """
        p=np.asarray(p,dtype=float).reshape(-1,3)
        size=np.broadcast_to(d,p.shape)*.5
        size=np.asarray(size,dtype=float)
        count=len(p)
        if not count:return
        b=np.minimum(np.broadcast_to(cut,(count,)),.62*size.min(axis=1))
        # A signed corner has three alternatives, with just one full axis.
        s,axes,f,fn,along=dressed_solid()
        xyz=s[None]*(size[:,None,:]-b[:,None,None]*(1.-axes[None]))
        if weather:
            key=np.sum(p*[3.751,7.112,14.29],axis=-1)
            seed=np.arange(8)[None,:,None]*37.721+key[:,None,None]+np.array([7.,63.,88.])
            noise=np.sin(1792.18*np.sin(seed))
            xyz+=np.repeat(noise,3,1)*b[:,None,None]*weather
        # Project each face on its own basis, translating by a stable local
        # offset so neighbouring stones cannot repeat the same chip pattern.
        tri=xyz[:,f,:]
        norm=np.broadcast_to(fn,tri.shape)
        tan=np.broadcast_to(along,tri.shape)
        uv=np.stack([np.sum(tri*tan,2),np.sum(tri*np.cross(norm,tan),2)],2)*self.scale/tile
        uv+=np.mod(p[:,None,:2]*[.733,.426]+p[:,None,2:]*.731,1.)
        if rot is not None:
            orient=np.asarray(rot).reshape(-1,3,3).transpose(0,2,1)
            tri,norm,tan=tri@orient,norm@orient,tan@orient
        if color(c).ndim==2:c=np.repeat(c,len(f),axis=0)
        self.add(tri+p[:,None,:],np.arange(count*len(f)).reshape(-1,3),norm,uv,c,tan,**kw)

    def rod(self,a,b,r,c='aea08b',n=9,r2=None,tile=1.3,cap=True,**kw):
        r2=r if r2 is None else r2
        a,b=np.asarray(a),np.asarray(b)
        axis=b-a
        h=float(np.linalg.norm(axis))
        if h<1.e-6:return
        k=axis/h
        u=unit(np.cross(k,UP if abs(k[1])<.97 else Z))
        v=np.cross(k,u)
        phi=np.linspace(0,TAU,n+1)[:,None]
        ring=u*np.cos(phi)+v*np.sin(phi)
        q=np.array([a+r*ring,b+r2*ring])
        normals=unit(ring+k*(r-r2)/h)
        self.sheet(q,c,(TAU*max(r,r2)*self.scale/tile,math.hypot(h,r-r2)*self.scale/tile),normals,**kw)
        if cap:
            tri=np.stack([np.zeros(n-2,dtype=int),np.arange(1,n-1),np.arange(2,n)],1)
            for j in (0,1):
                self.add(q[j,:-1],tri,np.tile(k*(j*2-1),(n,1)),ring[:-1]@np.stack((u,v),1)*(r if j==0 else r2)*self.scale/tile,c,np.tile(u,(n,1)),**kw)

    def profile(self,rings,c,n=20,x=0.,z=0.,tile=1.,warp=None,**kw):
        # Rings are (height, X radius, optional Z radius, Z offset, X offset).
        p=[]
        a=np.linspace(0,TAU,n+1)
        for i,row in enumerate(rings):
            y,w=row[:2];d=row[2] if len(row)>2 else w
            q=np.stack((x+w*np.sin(a)+(row[4] if len(row)>4 else 0.),np.full_like(a,y),z+d*np.cos(a)+(row[3] if len(row)>3 else 0.)),1)
            if warp is not None:q=warp(q,i,a)
            p.append(q)
        p=np.array(p)
        norm,t=grid_normal(p)
        if np.mean((p[:,:,0]-x)*norm[:,:,0]+(p[:,:,2]-z)*norm[:,:,2])<0:norm*=-1.
        norm[:,0]=norm[:,-1]=unit(norm[:,0]+norm[:,-1])
        self.sheet(p,c,normal=norm,uv=metric_uv(p,tile,self.scale),**kw)

    def ball(self,p,size,c,n=12,tile=1.,**kw):
        w,h,d=size
        a=np.linspace(-PI*.498,PI*.498,n//2+2)
        self.profile([(p[1]+h*math.sin(u),w*math.cos(u),d*math.cos(u)) for u in a],c,n,p[0],p[2],tile=tile,**kw)

    def path(self,points,r,c,n=7,tile=1.,**kw):
        pts=np.array(points,dtype='f')
        rr=np.broadcast_to(r,(len(pts),))
        if len(pts)<2 or rr.max()<=0:return
        axis=unit(np.gradient(pts,axis=0))
        front=unit(np.cross(axis[0],X if abs(axis[0,0])<.85 else Z))
        tangents=[]
        for u in axis:
            front=unit(front-u*(u@front))
            tangents.append(front)
        phi=np.linspace(0,TAU,n+1)[None,:,None]
        ring=np.array(tangents)[:,None,:]*np.cos(phi)+np.cross(axis,tangents)[:,None,:]*np.sin(phi)
        p=pts[:,None,:]+rr[:,None,None]*ring
        self.sheet(p,c,normal=ring,uv=metric_uv(p,tile,self.scale),**kw)

    def torus(self,p,r,t,c,orient=I,n=24,k=6,**kw):
        a=np.linspace(0,TAU,n+1)[:,None,None]
        b=np.linspace(0,TAU,k+1)[None,:,None]
        ray=X*np.sin(a)+Z*np.cos(a)
        norm=(ray*np.cos(b)+UP*np.sin(b))@orient.T
        self.sheet(np.asarray(p)+r*(ray@orient.T)+t*norm,c,(TAU*t*self.scale,TAU*r*self.scale),norm,**kw)

    def write(self,dest,extensions=()):
        # Preserve each independent layer's sorted batch order. Equal material
        # IDs in separate chambers must never share a giant culling bound.
        layers=(self,*extensions)
        assert all(m.revision==self.revision for m in layers)
        passes=sum(len(m.parts) for m in layers)
        lights=sum(len(m.lamps) for m in layers)
        nt=nv=0
        counts=defaultdict(int)
        with Path(dest).open('wb') as file:
            file.write(struct.pack('<4I',0x43414952,self.revision,passes,lights))
            for (zone,joint,texture,chunk),sections in (p for layer in layers for p in sorted(layer.parts.items())):
                pts=np.vstack([p for p,f in sections])
                assert np.isfinite(pts[:,:17]).all(),(zone,joint,texture,chunk)
                off=0;ids=[]
                for v,i in sections:
                    ids.append(i+off);off+=len(v)
                faces=np.vstack(ids).astype('<u4')
                assert faces.max()<len(pts)
                file.write(struct.pack('<5i',zone,joint,texture,len(pts),faces.size))
                file.write(pts.tobytes())
                file.write(faces.tobytes())
                nt+=len(faces);nv+=len(pts);counts[zone]+=len(faces)
            for layer in layers:
                for f in layer.lamps:file.write(struct.pack('<8fii',*f))
        print('scene',passes,'batches',lights,'lights',nv,'vertices',nt,'triangles',dict(counts),flush=True)


def flagstones(m,rows,shades,mat,tile,**kw):
    """Bevelled paving with one developed edge band and a separate crown.

    rows is stone x course x corner x xyz, ordered from the buried foot
    toward the bevel. Use local metric UVs to retain contact detail in FP16.
    The cap shares positions, not UVs, with the lip of the edge band.
    """
    p=np.asarray(rows,dtype='d')
    colors=np.broadcast_to(np.asarray(shades),p.shape)
    count,h,n,_=p.shape
    rim=np.concatenate((p,p[:,:,:1]),2)
    dv,du=np.gradient(rim,axis=(1,2))
    du[:,:,0]=du[:,:,-1]=(du[:,:,0]+du[:,:,-1])*.5
    normal=unit(np.cross(dv,du))
    run=np.linalg.norm(np.diff(rim,axis=2),axis=3).mean(axis=1)
    climb=np.linalg.norm(np.diff(rim,axis=1),axis=3).mean(axis=2)
    u=np.cumsum(np.pad(run,((0,0),(1,0))),axis=1)
    v=np.cumsum(np.pad(climb,((0,0),(1,0))),axis=1)
    uv=np.stack(np.broadcast_arrays(u[:,None,:],v[:,:,None]),3)/tile
    # Vary the stone sample, but never move the seam across a face.
    top=p[:,-1]
    centre=top.mean(axis=1,keepdims=True)
    origin=np.mod(centre[:,:,[0,2]]@np.array([[.731,.593],[.346,-.827]]),1.)
    uv+=origin[:,None]
    indices=lattice(n+1,h)+np.arange(count)[:,None,None]*h*(n+1)
    flip=np.sum(np.cross(normal,du)*dv,axis=-1)<0
    tints=np.concatenate((colors,colors[:,:,:1]),2)
    m.add(rim,indices,normal,uv,tints.reshape(-1,3),du,flip.ravel(),mat,**kw)
    # A fan follows the slope without the diagonal seam of a long triangle.
    delta=top-centre
    plane=unit(np.cross(np.roll(delta,-1,axis=1),delta).sum(axis=1))
    assert (plane[:,1]>0.).all()
    tangent=unit(X-plane*plane[:,:1])
    along=np.cross(tangent,plane)
    pos=np.concatenate((top,centre),axis=1)
    tex=np.stack([np.sum((pos-centre)*axis[:,None],axis=2) for axis in (tangent,along)],2)
    tex=tex/tile+origin
    i=np.arange(n)
    tris=np.stack((i,(i+1)%n,np.full(n,n)),1)+np.arange(count)[:,None,None]*(n+1)
    shade=colors[:,-1]
    shade=np.concatenate((shade,shade.mean(axis=1,keepdims=True)*1.042),axis=1)
    tan=np.broadcast_to(tangent[:,None],pos.shape)
    m.add(pos,tris,np.broadcast_to(plane[:,None],pos.shape),tex,shade.reshape(-1,3),
          tan,np.ones(count*(n+1),dtype='u1'),mat,**kw)

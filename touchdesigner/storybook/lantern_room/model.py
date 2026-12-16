"""Solid geometry for the lantern room. Coordinates in stage units, +Y down, +Z towards audience."""
from math import sin, cos, tau, pi, sqrt
import numpy as np

# Palette indices also identify materials with special lighting.
GROUPS = ('room','fire','body','head','beard','eyes','armL','foreL','fist','lantern',
          'armR','foreR','palm','case','drawer0','drawer1','drawer2','pin','tray','bell',
          'plank0','plank1','shelf','wedge','drum','screen','boltLow','boltHigh',
          'doorL','doorR','doorLight')
# Keep all 31 palette addresses. The illustrated keeper still has pose matrices
# for the head and eyes, but only the arms and props need geometry on stage.
PAPER_WARDEN = frozenset(('body','head','beard','eyes'))
PAPER_GROUPS = PAPER_WARDEN | frozenset(('room','fire','screen','boltLow','boltHigh',
                                         'doorL','doorR','doorLight'))
def turns(rot):
    x,y,z=rot
    a,b,c,d,e,f=cos(x),sin(x),cos(y),sin(y),cos(z),sin(z)
    return np.array([[e*c,e*d*b-f*a,e*d*a+f*b],[f*c,f*d*b+e*a,f*d*a-e*b],[-d,c*b,c*a]])

def surround(rows,n,closed=False,caps=True):
    faces=[]
    for j in range(rows if closed else rows-1):
        a,b=j*n,((j+1)%rows)*n
        for i in range(n):
            k=(i+1)%n
            faces.append((a+i,b+i,b+k,a+k))
    if not closed and caps:
        faces.extend([list(range(n)),list(reversed(range((rows-1)*n,rows*n)))])
    return faces

class Mesh:
    def __init__(self):
        self.parts=[]
        self.triangles=0

    def mesh(self,g,verts,faces,c):
        if g not in GROUPS:
            raise ValueError('Unregistered room joint '+str(g))
        color,emit=c if isinstance(c,tuple) else (c,0.)
        rgb=tuple(v/255. for v in bytes.fromhex(color.lstrip('#')))
        faces=list(faces)
        self.parts.append((g,np.asarray(verts,dtype=float),faces,(*rgb,float(emit))))
        self.triangles+=sum(len(f)-2 for f in faces)

    def box(self,g,center,size,c,bevel=0.,rot=(0,0,0)):
        half=np.array(size)*.5
        b=max(0.,min(bevel,min(half)*.92))
        pts=[]; faces=[]; ix={}
        for k in range(3):
            for side in (-1,1):
                face=[]
                for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    s=[0,0,0]
                    s[k],s[(k+1)%3],s[(k+2)%3]=side,u,v*side
                    key=(tuple(s),k if b else 0)
                    if key not in ix:
                        ix[key]=len(pts)
                        r=half-b
                        r[k]+=b
                        pts.append(r*s)
                    face.append(ix[key])
                faces.append(face)
        if b:
            for s,k in ix:
                if k==0:
                    abc=[ix[(s,t)] for t in range(3)]
                    faces.append(abc if s[0]*s[1]*s[2]>0 else abc[::-1])
                if s[k]<0:continue
                z=list(s);z[k]=-1
                u,v=(k+1)%3,(k+2)%3
                face=[ix[(s,u)],ix[(s,v)],ix[(tuple(z),v)],ix[(tuple(z),u)]]
                faces.append(face if s[u]*s[v]<0 else face[::-1])
        self.mesh(g,np.asarray(pts)@turns(rot).T+center,faces,c)

    def egg(self,g,center,radii,c,rot=(0,0,0),n=12,rings=8,taper=0.):
        p=[]
        for j in range(rings+1):
            t=pi*(j/rings-.5)
            u=sin(t);r=max(.0005,cos(t))*(1.-taper*u)
            for i in range(n):
                a=tau*i/n
                p.append((r*cos(a),u,r*sin(a)))
        self.mesh(g,(np.array(p)*radii)@turns(rot).T+center,surround(rings+1,n),c)

    def lathe(self,g,center,profile,c,n=16):
        p=[(cos(tau*i/n)*r,y,sin(tau*i/n)*r) for y,r in profile for i in range(n)]
        self.mesh(g,np.array(p)+center,surround(len(profile),n),c)

    def torus(self,g,center,R,r,c,axis='z',n=20,k=6):
        p=[]
        for i in range(n):
            a=tau*i/n
            for j in range(k):
                b=tau*j/k
                rad=R+r*cos(b)
                x,y,z=rad*cos(a),rad*sin(a),r*sin(b)
                p.append({'z':(x,y,z),'y':(y,z,x),'x':(z,x,y)}[axis])
        self.mesh(g,np.asarray(p)+center,surround(n,k,True),c)

    def rod(self,g,a,b,r,c,r2=None,n=10):
        self.path(g,[a,b],[r,r if r2 is None else r2],c,n)

    def path(self,g,points,r,c,n=8):
        points=np.asarray(points,float)
        if np.isscalar(r):r=[r]*len(points)
        pts=[]
        u=None
        for i,p in enumerate(points):
            w=points[min(i+1,len(points)-1)]-points[max(i-1,0)]
            w=w/max(np.linalg.norm(w),1.e-10)
            if u is None or abs(u@w)>.99:
                u=np.eye(3)[np.argmin(abs(w))]
            u=u-(w@u)*w
            u=u/max(np.linalg.norm(u),1.e-10)
            v=np.cross(u,w)
            pts.extend(p+r[i]*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n))
        self.mesh(g,pts,surround(len(points),n),c)

    def arrays(self):
        pts=[];ids=[];inks=[];tri=[];start=0
        for name,v,f,rgba in self.parts:
            pts.append(v)
            ids.extend([GROUPS.index(name)]*len(v))
            inks.extend([rgba]*len(v))
            tri.extend((start+face[0],start+face[i],start+face[i+1]) for face in f for i in range(1,len(face)-1))
            start+=len(v)
        return np.vstack(pts).astype('f'),np.asarray(ids,'i'),np.array(inks,'f'),np.array(tri,'i')

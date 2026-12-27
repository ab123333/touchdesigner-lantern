"""Highland inset, open foothills, tidal lakes and the distant sea stacks."""
import numpy as np
import math
from pathlib import Path
from survey import sample,land
from marches import *
from geometry import *
from landscape import crags,soil_uv

def load_coast(root):
    from terraces import grade
    surface=grade(root)
    land.install_coast(surface['height'])
    return surface

def region(m,surface):
    h=surface['height']
    z,x=np.mgrid[0:len(h),0:len(h)]
    x=x*COAST_STEP+COAST_ORIGIN[0]
    z=z*COAST_STEP+COAST_ORIGIN[2]
    road=surface['road']
    g=surface['grit']
    slope=surface['slope']
    tiles=surface['slab']
    detail=.21*np.sin(x*.774-z*.517)+.14*np.cos(.349*z+.472*x)+.13*g
    road=np.minimum(road,tiles+1.76)+detail
    area=np.stack((x,h,z),2)
    n,t=grid_normal(area)
    # Match the fine mesh at all four boundaries. Discard only the inset itself.
    # Even under the waterline the same triangles define the shore and feet.
    mask=(abs(x[:-1,:-1]+1.)<80.)&(z[:-1,:-1]>=-24.)&(z[:-1,:-1]<228.)
    m.zone=1
    m.at(mat=102)
    for j in range(0,576,64):
        for i in range(0,576,64):
            sl=np.s_[j:j+65,i:i+65]
            skip=mask[j:j+64,i:i+64]
            p=area[sl].copy()
            count=65*65
            m.chunk=2100+(j//64)*9+i//64
            tri=lattice(65,65)[~skip.ravel().repeat(2)]
            if len(tri):m.add(p,tri,n[sl],soil_uv(p),'ffffff',t[sl],np.ones(count),
                  at1=np.stack((road[sl],slope[sl]),2).reshape(-1,2),
                  at2=np.stack((h[sl]/5.72,surface['wet'][sl]),2).reshape(-1,2))
            if h[sl].min()>15.13:continue
            p[:,:,1]=TIDE
            m.sheet(p,'ffffff',normal=UP,uv=p[:,:,[0,2]]/6.3,mat=104,
                    at1=np.stack((TIDE-h[sl],g[sl]),2).reshape(-1,2))
    m.chunk=2201
    # Four large water reaches past the coastline. No camera-facing walls.
    for a,b,c,d in ((-1840.,1840.,256.,1680.),(-1840.,1840.,-2130.,-896.),
                    (-1840.,-576.,-896.,256.),(576.,1840.,-896.,256.)):
        x,z=np.meshgrid(np.linspace(a,b,19),np.linspace(c,d,19))
        p=np.stack((x,np.full_like(x,TIDE),z),2)
        m.sheet(p,'ffffff',normal=UP,uv=np.stack((x,z),2)/6.3,mat=104,
                at1=np.tile((24.,1.),(x.size,1)))
    m.at()
    m.chunk=0

def hinterland(m,root):
    # Both the forward and rear escarpments are 3D terrain. The two systems
    # meet beneath the water, never at an exposed vertical boundary.
    m.zone=1
    m.at()
    with np.load(root/'Archipelago.npz',allow_pickle=False) as art:
        for i,row in enumerate(art['masses']):
            m.chunk=2301+i
            a=art['mass%d'%i]
            p=a[:,:,:3].astype(float)
            n,_=grid_normal(p)
            if n[:,:,1].mean()<0.:n*=-1.
            rock=rgb(('6b6861','68645f','686966','6d6964')[i%4])
            tint=np.maximum(.264,a[:,:,3:4])*rock
            shelf=np.clip((n[:,:,1:2]-.332)*1.842,0.,1.)*a[:,:,4:]
            tint+=shelf*rgb('898377')*(1. if i<9 else .472)
            rim=np.clip((p[:,:,1:2]-15.)/8.,.0,1.)
            tint*=.559+.441*rim
            x,y,z=p.transpose(2,0,1)
            uv=np.stack((x*.764-.53*z,y+.37*z+.289*x),axis=2)/12.41
            m.sheet(p,tint.reshape(-1,3),uv=uv,normal=n,mat=113,depth=1.32)
    m.at()
    m.chunk=0

def coast_bounds(root):
    with np.load(root/'Wilds.npz') as f:
        return list(map(tuple,f['bounds'].tolist()))

def armour_support(root):
    """Local support maps for rigid joint contacts against the ground.
    Keep extrema of the rigid armour, weapons and footwear across a
    near-uniform sphere plus finer sampling along the axis of a roll."""
    import json
    t=np.arange(148)
    y=(2.*t+1.)/len(t)-1.
    r=np.sqrt(1.-y*y)
    a=2.39996323*t
    directions=np.stack((r*np.sin(a),y,r*np.cos(a)),1)
    t=np.arange(64)*np.pi/32.
    directions=np.vstack((directions,np.stack((t*.0,np.cos(t),np.sin(t)),1))).astype('f')
    support=np.empty((11,17,len(directions),3),dtype='<f4')
    seen=set()
    for family in ('Regalia','Watchmen'):
        roster=json.loads((root/(family+'.json')).read_text(encoding='utf8'))
        with np.load(root/(family+'.npz'),allow_pickle=False) as parts:
            for role,character in roster.items():
                p=parts[role+'_p']
                base=character['base']
                slot=10 if base==560 else (base-152)//24
                seen.add(slot)
                for joint in range(17):
                    points=np.vstack([p[lo:hi,:3] for _,k,_,_,lo,hi,_,_ in character['groups'] if k==base+joint])
                    # Chunking limits transient memory on builders with long
                    # ribbons, and avoids a large temporary BLAS product.
                    for i in range(0,len(directions),32):
                        v=directions[i:i+32]
                        dots=np.einsum('ik,jk->ji',points,v)
                        support[slot,joint,i:i+len(v)]=points[dots.argmax(1)]
    assert len(seen)==11 and np.isfinite(support).all()
    return support


def camera_bounds(root):
    """Take the reach of tall dressings from their rendered first LOD.
    Keep these hulls out of footing, combat and NPC line-of-sight tests.
    Split the paired doors at the ends of the building, and taper spires
    in stages so a lens can pass above a shaft beside its narrow finial.
    """
    from specimens import specimens
    boxes=[]
    def box(p):
        lo=p.min(0)
        hi=p.max(0)
        boxes.append((lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]))
    for key,_,levels,instances in specimens(root):
        if key not in ('fleche','lantern','censer','urn','gatewood'):continue
        v=levels[0][0][:,:3]
        if key=='gatewood':
            groups=(v[v[:,2]<0.],v[v[:,2]>=0.])
        elif key in ('fleche','lantern'):
            band=(v[:,1]-v[:,1].min())/np.ptp(v[:,1])
            groups=(v[band<=.43],v[(band>.37)&(band<=.76)],v[band>.69])
        else:groups=(v,)
        for x,y,z,theta,w,h,d in instances:
            if abs(x)>601. or z< -761. or z>441.:continue
            transform=ry(float(theta))*np.array([w,h,d])
            for group in groups:
                box(group@transform.T+(x,y,z))
    # The winding frame, chimney tops and lit brazier project above the
    # rail and the pedestal that block the player on the east watch.
    x,y,z=LIGHTHOUSE
    y+=LIFT_TOP
    for j in range(4):
        a=(j+.5)*math.pi*.5
        u,v=x+3.13*math.sin(a),z+3.13*math.cos(a)
        boxes.append((u-.302,u+.302,v-.302,v+.302,y-.35,y+4.73))
    for j in range(0,20,4):
        a=j*math.tau/20.
        u,v=x+6.11*math.sin(a),z+6.11*math.cos(a)
        boxes.append((u-.435,u+.435,v-.435,v+.435,y+1.04,y+4.96))
    x,y,z=WATCH_FIRE
    boxes.append((x-.504,x+.504,z-.504,z+.504,y+1.05,y+3.17))
    result=np.asarray(boxes,dtype='<f4')
    assert np.isfinite(result).all() and (result[:,1::2]>result[:,::2]).all()
    return result

def save_region(root,data,barriers):
    h=data['height']
    assert h.shape==(577,577) and len(barriers)>0
    p=np.array(barriers,dtype='<f4')
    assert np.isfinite(p).all() and (p[:,1::2]>p[:,::2]).all()
    tmp=root/'Region.next.npz'
    np.savez_compressed(tmp,height=h.astype('<f4'),bounds=p,contacts=armour_support(root),
                        camera_bounds=camera_bounds(root),revision=np.asarray([4],dtype='i'))
    tmp.replace(root/'Region.npz')
    print('collision',h.shape,len(barriers),'volumes',flush=True)

def strand(m,surface):
    """Cut ribbons out of the real shoreline of each terrain triangle.
    The wet edge and the uppermost wash follow the same faces as the floor.
    No vertical ocean wall or full-screen water overlay."""
    bed=surface['height']
    j,i=np.mgrid[:bed.shape[0],:bed.shape[1]]
    points=np.stack((COAST_ORIGIN[0]+i*COAST_STEP,bed,COAST_ORIGIN[2]+j*COAST_STEP),2)
    triangles=points.reshape(-1,3)[lattice(bed.shape[1],bed.shape[0])]
    l=triangles[:,:,1]
    cross=(l.min(axis=1)<TIDE)&(l.max(axis=1)>=TIDE)
    coast=triangles[cross]
    # Consistent winding along both banks. Widen corners with a slight
    # overlap, especially near a narrow channel with only one wet corner.
    end=np.roll(coast,-1,axis=1)
    above=coast[:,:,1]>=TIDE
    next_up=np.roll(above,-1,axis=1)
    delta=end-coast
    t=(TIDE-coast[:,:,1])/np.where(above==next_up,1.,delta[:,:,1])
    hit=coast+delta*t[:,:,None]
    a=hit[above&~next_up]
    b=hit[next_up&~above]
    keep=np.linalg.norm(a-b,axis=1)>.027
    a,b=a[keep],b[keep]
    along=unit(b-a)
    outward=unit(np.cross(along,UP))
    mid=.5*(a+b)
    wet=sample(bed,mid[:,0]+outward[:,0]*.35,mid[:,2]+outward[:,2]*.35)
    outward[wet>TIDE]*=-1.
    k=.921+.312*np.cos(mid[:,0]*.174-mid[:,2]*.22)
    width=outward*k[:,None]
    a-=along*(.117*k)[:,None]
    b+=along*(.117*k)[:,None]
    # Texture axes are shared between neighbouring wavelets, with a metre
    # of foam on the first line and a thinner, intermittent break behind it.
    m.zone=1
    m.at()
    for ring in (0,1):
        ix=np.arange(len(a))
        if ring:ix=ix[np.sin(mid[:,2]*.741-mid[:,0]*.212)>.089]
        s=mid[ix]
        p=np.stack((a[ix],b[ix]),1)
        side=width[ix,None,:]
        line=(1.45+.261*np.sin(s[:,2]*.457+s[:,0]*.139))[:,None,None] if ring else -.193
        u=np.stack((p+side*line,p+side*(line+(.953 if ring else 1.622))),1)
        u[:,:,:,1]=TIDE+.026+.017*ring
        uv=np.stack((u[:,:,:,0]*.442+u[:,:,:,2]*.283,np.broadcast_to(
            np.array([.0,1.])[None,:,None],u.shape[:3])),3)
        step=np.stack((s[:,0]*0.,s[:,0]*.119+s[:,2]*.157+ring*2.371),1)
        m.chunk=2368+ring
        m.add(u,lattice(2,2)+np.arange(len(u))[:,None,None]*4,np.tile(UP,(len(u)*4,1)),
             uv,'b7d2c1' if not ring else '7f9c97',np.tile(X,(len(u)*4,1)),
             at3=np.repeat(step,4,axis=0),mat=117)
    m.chunk=0
    print('Sea foam',len(a),'segments',round(np.linalg.norm(a-b,axis=1).sum()),'m')

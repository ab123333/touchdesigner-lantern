"""Metre-scale 3D vegetation and rock field. Near and distant models share roots.
The three tree LODs all follow the same Grape skeleton and attachment stations.
Each entry is a native UE hierarchical mesh instance, never a flat impostor.
"""
import numpy as np
from pathlib import Path
import json
import sys
from survey import sample,COAST_ORIGIN,COAST_SIZE,land
from marches import *
from geometry import *
from stonework import normals
from landscape import trails

def stem(m,wood,level):
    ids=np.array(wood[:,4],int)
    order=wood[:,5]
    # Keep every fork and root on the near silhouette. At distance only the
    # trunk and main forks need to bridge the masses of leaves.
    select=(ids>=0)&(order!=0)&(order<=4-level)&(wood[:,3]>(.006,.026,.101)[level])
    if level==1:select|=(ids>=0)&(order==4)&(wood[:,3]>.058)
    if level==2:select&=(order<=1)
    ids=ids[select]
    A=wood[ids,:3];B=wood[select,:3]
    W=unit(B-A)
    U=unit(np.cross(W,np.where((abs(W[:,1])>.88)[:,None],Z,UP)))
    V=unit(np.cross(U,W))
    sides=(10,5,3)[level]
    t=np.linspace(0,TAU,sides+1)[None,:,None]
    n=U[:,None]*np.cos(t)+V[:,None]*np.sin(t)
    base=np.minimum(wood[ids,3]*1.084,wood[select,3]*1.62)[:,None,None]
    tip=wood[select,3,None,None]
    bottom=A[:,None]+n*base-W[:,None]*base*.291
    top=B[:,None]+n*tip+W[:,None]*tip*.238
    v=np.stack((bottom,top),1)
    ix=lattice(sides+1,2)[None]+np.arange(len(ids))[:,None,None]*2*(sides+1)
    arc=t*.5*(base+tip)*.71
    rise=np.linalg.norm(top-bottom,axis=2)
    stations=np.stack((.0*rise,rise),1)+A[:,1,None,None]
    uv=np.stack(np.broadcast_arrays(arc[:,None,:,0],stations*.533),3)
    tint=rgb('604e40')[None,None,None,:]*np.clip(.77+.052*v[...,1:2],.64,1.15)
    tan=unit(-U[:,None]*np.sin(t)+V[:,None]*np.cos(t))
    m.add(v,ix,np.broadcast_to(n[:,None],v.shape),uv,tint.reshape(-1,3),
          np.broadcast_to(tan[:,None],v.shape),mat=7,rough=.86)

def leaf_bunch(m,cloud,idx,level,rng):
    spruce=idx>=6
    hue=rgb(('bb913c','cfa34c','d0ac58','ae5324','954d29','ca6b2c','445039','555838','46492b')[idx])
    # Irregular, solid little vaults of leaves follow every clump of twigs.
    pos=[]
    radius=[]
    for p in cloud:
        if pos and np.min(np.linalg.norm(np.asarray(pos)-p,axis=1))<(.646 if spruce else .889):continue
        pos.append(p)
        radius.append(rng.uniform(.82,1.36))
    pos=np.asarray(pos)
    size=np.asarray(radius)[:,None]
    if level==2:
        keep=[]
        for i,p in enumerate(pos):
            if keep and np.min(np.linalg.norm(pos[keep]-p,axis=1))<(1.49 if spruce else 1.847):continue
            keep.append(i)
        pos=pos[keep];size=size[keep]*1.27
    n=(8,6,5)[level]
    bands=(5,4,4)[level]
    a=np.linspace(0.,TAU,n+1)[None,None,:]
    y=np.linspace(-1.,1.,bands)[None,:,None]
    u=np.sqrt(np.maximum(.012,1.-y*y))
    if spruce:u=np.clip(1.18-y*.82,.09,1.22)*u
    d=rng.uniform(.682,1.21,(len(pos),bands,n+1))
    d[:,:,-1]=d[:,:,0]
    lobes=np.stack(np.broadcast_arrays(np.sin(a)*d*u,y*d,np.cos(a)*u*d),axis=-1)
    size=size*np.array((.978,1.42,.92) if spruce else (1.427,.831,1.215))
    # Irregular overlapping, inclined crowns. The trunk-facing gaps let the
    # branching structure and sky remain visible from underneath.
    lobes[...,1]+=(lobes[...,0]*rng.uniform(-.44,.44,(len(pos),1,1))
                   +lobes[...,2]*rng.uniform(-.42,.42,(len(pos),1,1)))
    points=pos[:,None,None,:]+lobes*size[:,None,None,:]
    normal=unit(lobes+.42*UP)
    # Orient the two layers of crown apertures by their own azimuth. A
    # single planar UV across an entire tree elongates leaves at the sides.
    length=np.linalg.norm(np.diff(points,axis=2),axis=-1).mean(axis=1)
    height=np.linalg.norm(np.diff(points,axis=1),axis=-1).mean(axis=2)
    h0=rng.uniform(.0,4.,(len(pos),1,1))
    us=np.cumsum(np.pad(length,((0,0),(1,0))),1)[:,None,:]
    vs=np.cumsum(np.pad(height,((0,0),(1,0))),1)[:,:,None]
    uv=np.stack(np.broadcast_arrays(us+h0,vs+.34*h0),3)*(.932 if level<2 else .681)
    mask=np.repeat(lattice(n+1,bands)[None,:,:],len(pos),0)
    mask+=np.arange(len(pos))[:,None,None]*bands*(n+1)
    tint=hue*np.clip(.73+.024*pos[:,1,None,None,None]+.21*y[...,None],.54,1.18)*rng.uniform(.817,1.09,(len(pos),bands,n+1,1))
    wind=np.stack([points[...,1]*.112,points[...,2]*.517+points[...,0]*.419],-1)
    m.add(points,mask,normal,uv,tint.reshape(-1,3),mat=7,metal=1.,at3=wind.reshape(-1,2),depth=.39,glow=.036)
    if level!=0:return
    # Paired leaflets share a physical twig with the tip cluster. Thin
    # spray branches use exactly the same local gust as their own leaves.
    mul=6 if spruce else 7
    ids=np.repeat(np.arange(len(pos)),mul)
    a=np.arange(len(ids))*2.399+.041*idx
    radial=unit(np.column_stack((np.sin(a),rng.uniform(-.77,.53,len(a)),np.cos(a))))
    limb=radial*size[ids]*rng.uniform(.867,1.217,(len(ids),1))
    foot=pos[ids]+.144*limb
    reach=limb*.914
    end=foot+reach
    up=unit(np.cross(radial,UP))
    across=unit(np.cross(up,radial))
    t=np.linspace(0.,TAU,4)[None,:,None]
    n=up[:,None]*np.sin(t)+across[:,None]*np.cos(t)
    shaft=np.stack((foot[:,None]+n*.019,end[:,None]+n*.0046),1)
    faces=lattice(4,2)[None]+np.arange(len(ids))[:,None,None]*8
    uv=np.broadcast_to(np.array([[[0.,.0],[.03,.0],[.06,.0],[.09,.0]],
                                 [[0.,.45],[.03,.45],[.06,.45],[.09,.45]]]),shaft.shape[:-1]+(2,))
    out_wind=np.stack([end[:,1]*.104,end[:,0]*.419+end[:,2]*.517],1)
    m.add(shaft,faces,np.broadcast_to(n[:,None],shaft.shape),uv,'5b4938',mat=7,
          at3=np.repeat(out_wind,8,axis=0))
    count=6 if spruce else 7
    ii=np.repeat(np.arange(len(ids)),count)
    k=np.arange(len(ii))%count
    f=(.537+.461*k/(count-1))[:,None]
    p=foot[ii]+f*reach[ii]
    direction=unit(radial[ii]*.842+up[ii]*np.where(k[:,None]%2==0,.92,-.92)+
                   UP*rng.uniform(-.424,.322,(len(ii),1)))
    dx=direction*rng.uniform(.143,.292,(len(ii),1))
    width=unit(np.cross(UP,direction))*rng.uniform(.05,.098,(len(ii),1))*(.354 if spruce else 1.)
    t=np.array([.0,.344,.696,1.])[None,:,None,None]
    u=np.array([-1.,.0,1.])[None,None,:,None]
    v=p[:,None,None]+t*dx[:,None,None]+width[:,None,None]*u*(.014+np.sin(t*PI))
    v+=(.057*np.sin(t*PI)-.037*t*t+u*u*.021*np.sin(t*PI))*UP
    mid=unit(np.cross(np.gradient(v,axis=1),np.gradient(v,axis=2)))
    mid*=np.where(mid[...,1:2]>.0,1.,-1.)
    n=unit(mid*.74+radial[ii,None,None]*.451+UP*.244)
    tint=hue*rng.uniform(.691,1.19,(len(ii),1,1,1))*(.764+.236*t+.113*(1.-u*u))
    uv=np.broadcast_to(np.concatenate(np.broadcast_arrays(.5+.5*u,t),3),v.shape[:-1]+(2,))
    faces=lattice(3,4)[None]+np.arange(len(ii))[:,None,None]*12
    m.add(v,faces,n,uv,tint.reshape(-1,3),mat=7,metal=.5,depth=.21,glow=.092,
          at3=np.repeat(out_wind[ii],12,axis=0))


def flatten(m):
    assert len(m.parts)==1
    parts=next(iter(m.parts.values()))
    v=np.concatenate([x for x,f in parts],axis=0)
    d=np.cumsum([0]+[len(x) for x,f in parts])[:-1]
    f=np.vstack([ix+off for (_,ix),off in zip(parts,d)]).astype('<u4')
    assert np.isfinite(v[:,:17]).all() and (f<len(v)).all()
    return v,f

def tree(data,key,level):
    from heartwood import form_tree,elder
    m=Model()
    wood,cloud=form_tree(data['limb%d'%key],data['tip%d'%key],key)
    elder(m,wood,key,level)
    stem(m,wood,level)
    leaf_bunch(m,cloud,key,level,np.random.default_rng(key*341+77))
    return flatten(m)

def pebble(data,key,l):
    m=Model()
    if l==0:
        v=data['tor%d_p'%key]
        f=data['tor%d_f'%key]
    else:
        # Reproject a coarse UV sphere onto the support of the weathered mesh.
        base=data['tor%d_p'%key]
        n=12 if l==1 else 6
        a=np.linspace(.0,TAU,n+1)[None,:];b=np.linspace(-1.51,1.51,1+n//2)[:,None]
        d=np.stack(np.broadcast_arrays(np.cos(b)*np.cos(a),np.sin(b),np.cos(b)*np.sin(a)),2)
        f=lattice(n+1,len(b))
        center=(base.min(0)+base.max(0))*.5
        dist=base-center
        ids=np.argmax(d.reshape(-1,3)@unit(dist).T,1)
        v=base[ids]
    norm=normals(v,f)
    uv=np.column_stack((v[:,0]+v[:,1]*.27,v[:,2]-.573*v[:,1]))*1.13
    stone=rgb(('7c756a','777366','747062','706963','847762','7a756f')[key])
    # Darken the capillary band just above the ground contact.
    high=np.clip(.402+v[:,1:2]*1.71,.0,1.)
    shade=.771+.146*high+.093*norm[:,1:2]+.048*np.sin(v[:,0:1]*7.3+v[:,2:3]*5.71)
    tint=stone*shade+(1.-high)*np.array([1.,7.,.0])
    m.add(v,f,norm,uv,tint,mat=113,depth=1.24,at1=(.736,1.))
    if l==0:
        # Each spall is cut from the same source hull. Anchor it in the
        # parent on slopes so the ledge never gains floating satellites.
        rng=np.random.default_rng(47542+key*47)
        u=np.linspace(.0,TAU,9)[None,:]
        b=np.linspace(-1.559,1.559,6)[:,None]
        aim=np.stack(np.broadcast_arrays(np.sin(u)*np.cos(b),np.sin(b),np.cos(u)*np.cos(b)),2)
        ids=np.argmax(aim.reshape(-1,3)@unit(v).T,1)
        for j in range(5):
            angle=TAU*(j*.2+.041*key)+rng.uniform(-.26,.26)
            ray=ry(angle)@Z
            anchor=v[np.argmax(v@ray-1.45*abs(v[:,1]-.126))]
            piece=v[ids]*rng.uniform(.097,.247)*np.array([1.14,.849,.932])
            piece=piece@ry(angle+rng.uniform(-.537,.537)).T+anchor-ray*.061
            p=lattice(9,len(b))
            q=piece[p]
            area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)
            p=p[area>1.e-7,::-1].copy()
            n=normals(piece,p)
            assert np.mean(((piece-piece.mean(0))*n).sum(1))>0.
            m.add(piece,p,n,piece[:,[0,2]],stone*(.71+.089*n[:,1:2]),mat=113,depth=1.24,at1=(.736,1.))
    return flatten(m)

def plants(data,sur):
    rng=np.random.default_rng(71128)
    q=data['trees']
    x,y,z,s,angle,kind=q[:,:6].T
    keep=(rng.random(len(q))<.419+.136*np.cos(x*.043+z*.216))
    # Cut natural lanes between groves. Prevent individual crowns from masking
    # the first sight of the gnomon or either shoulder of the main crossing.
    keep&=(np.abs(x+.09*(z+710.))>13.)|(z< -752.)|(z> -616.)
    keep&=(np.abs(x)>89.)|(z< -26.)
    keep&=(np.abs(z+244.)>11.)|(x< -174.)|(x>228.)
    keep&=(np.abs(x+319.)>29.)|(np.abs(z+282.)>35.)
    keep&=sample(sur['road'],x,z)>3.35
    keep&=(x< -58.)|(x>41.)|(z< -615.)|(z> -538.)
    candidates=np.flatnonzero(keep)
    chosen=[]
    used=set()
    for i in candidates:
        v=math.floor(x[i]/4.3),math.floor(z[i]/4.3)
        if v in used:continue
        used.add(v)
        chosen.append(i)
    keep=np.array(chosen)
    # Actual, tilted island bases. Collision uses the same stem radii.
    scale=s[keep]*rng.uniform(.749,1.2,len(keep))
    crop=kind[keep].astype(int)
    p=np.column_stack((x[keep],y[keep]-.089,z[keep],angle[keep],scale,scale,scale))
    # Trees retained by the old toll wall. They flank both skylines but never
    # occupy a through lane. Choose grown skeletons by their sun-exposed side.
    accents=np.array([(-19.,-681.,1.193,0),(-13.,-674.,.847,3),(-12.,-663.,.48,5),
        (-34.,-662.,1.12,2),(34.2,-686.,1.109,0),(39.,-692.,.916,4),(32.6,-681.,.61,6),
        (35.,-655.,.992,5),(48.,-647.,1.27,0),(-29.,-628.,1.17,3),
        (-26.,-623.,.88,6),(-21.,-621.,.675,1),(-11.,-611.,1.088,0),(-15.,-619.,.41,4),
        (33.,-619.,1.142,0),(15.63,-611.6,.921,4),(11.,-614.,.631,3),
        (-54.2,-610.7,1.297,0),(-39.55,-577.,.865,4),(14.8,-583.3,.771,1),
        (11.4,-587.2,.391,8),(23.,-566.,.771,4),(33.65,-561.,.965,0),
        (-37.,-562.,.649,4),(-39.,-540.,.898,0),(-2.,-562.,.677,3)])
    a,b,c,d=accents[sample(sur['road'],*accents[:,:2].T)>2.54].T
    tops=sample(sur['height'],a,b)
    p=np.vstack((p,np.column_stack((a,tops-.162,b,rng.random(len(a))*TAU,c,c,c))))
    crop=np.concatenate((crop,d.astype(int)))
    # Root stems on the final grade and leave both gables in plain view.
    keep=sample(sur['yards'],p[:,0],p[:,2])>2.04*p[:,4]+.832
    p,crop=p[keep],crop[keep]
    p[:,1]=sample(sur['height'],p[:,0],p[:,2])-.126
    bounds=[]
    for u,h,v,_,r,_,_ in p:
        rad=.43*r
        bounds.append([u-rad,u+rad,v-rad,v+rad,h-.65,h+7.*r])
    return p,crop,bounds

def stones(data,sur):
    rnd=np.random.default_rng(49386)
    # Dense scree lines grow near cuts and outcrops. Hand-sized fragments also
    # spill along road shoulders. Exclude door swings, crossings and fire basins.
    x,z=rnd.uniform([-558.,-876.],[558.,231.],(57772,2)).T
    h=sample(sur['height'],x,z)
    dist=sample(sur['road'],x,z)
    grade=sample(sur['slope'],x,z)
    phase=sample(sur['grit'],x,z)
    pick=(dist>.96)&(sample(sur['slab'],x,z)>1.91)&((abs(x)>87.)|(z< -27.))&(h>12.2)
    mask=rnd.random(len(x))<(.044+.36*(grade>.52)+.088*(abs(phase)>.93)+.34*(dist<3.2))
    mask&=((abs(z+244.)>6.1)|(x< -170.)|(x>232.))
    mask&=(x< -54.)|(x>38.)|(z< -610.)|(z> -542.)
    ix=pick&mask
    x,h,z,dist,grade=x[ix],h[ix],z[ix],dist[ix],grade[ix]
    r=rnd.uniform(.28,1.86,len(x))*(.551+grade*.43)
    r=np.where((grade>.63)&(dist>8.4),r*2.8,r)
    r=np.minimum(r,(dist-.21)*.43)
    r=np.where((grade<.41)&(dist<4.),np.minimum(r,.304),r)
    kind=rnd.integers(0,6,len(x))
    valid=sample(sur['yards'],x,z)>1.082*r+1.24
    x,h,z,r,kind=x[valid],h[valid],z[valid],r[valid],kind[valid]
    y=h-.183*r
    # The tor prototypes are centred at the weathering origin.
    q=np.column_stack((x,y,z,rnd.random(len(x))*TAU,r,r*rnd.uniform(.713,1.68,len(x)),r))
    bounds=[]
    for (u,e,v,a,rx,ry,rz),k in zip(q,kind):
        yy=float(data['tor%d_p'%k][:,1].max())*ry
        if yy<.447:continue
        rad=rx*.827
        bounds.append((u-rad,u+rad,v-rad,v+rad,e-ry,e+yy*.93))
    return q,kind,bounds

def stands(folder):
    def read(name):
        with np.load(folder/(name+'.npz'),allow_pickle=False) as file:
            return {k:file[k] for k in file.files}
    grove=read('Orchard')
    salt=read('Salt')
    for k in ('limb0','tip0'):grove[k]=salt[k]
    from terraces import grade
    surface=grade(folder)
    from rootbed import RootBed
    bed=RootBed()
    kit=read('grape')
    for j in (0,1,2):
        for ext in ('_p','_f'):kit['tor%d'%j+ext]=salt['talus%d'%j+ext]
    out=folder/'World.stands'
    stats={}
    shapes=[]
    temp=out.with_suffix('.stands.tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<3I',0x444E5453,1,15))
        for label,mesh,data,where,mat,num in (('tree',tree,grove,plants,105,9),('rock',pebble,kit,stones,113,6)):
            pos,kind,bounds=where(data,surface)
            shapes.extend(bounds)
            if label=='tree':trees=pos
            print(label,len(pos),'instances',len(bounds),'colliders',flush=True)
            stats[label]={'instances':len(pos),'blocking':len(bounds),'lods':[]}
            for k in range(num):
                p=pos[kind==k]
                assert np.isfinite(p).all() and len(p)>0
                f.write(struct.pack('<3I',mat,3,len(p)))
                triangles=[]
                for l in range(3):
                    v,ix=mesh(data,k,l)
                    if l==0:bed.reserve(label+str(k),v,p)
                    triangles.append(len(ix))
                    f.write(struct.pack('<2I',len(v),ix.size))
                    f.write(v.astype('<f4',copy=False).tobytes())
                    f.write(ix.tobytes())
                stats[label]['lods'].append(triangles)
                f.write(np.array(p,'<f4').tobytes())
        from lapidary import cloister,append_order,undergrowth
        from banks import shores
        colonies,contacts=shores(folder,surface,trees)
        with np.load(folder/'Splits.npz',allow_pickle=False) as bank:
            for key,places in colonies.items():
                if key.startswith(('ledge','rim')):
                    bed.reserve(key,bank[key+'0v'],places)
        herbs=undergrowth(folder,surface,trees,bed.seal(.192))
        groups=[('Cut',cloister(folder,surface)),('Herbs',herbs),('Splits',colonies)]
        shapes.extend(contacts)
        from dominion import dominion
        districts,hulls=dominion(folder,surface)
        shapes.extend(hulls)
        groups.append(('Dominion',districts))
        append_order(f,folder,groups,stats)
    temp.replace(out)
    np.savez_compressed(folder/'Wilds.npz',bounds=np.array(shapes,dtype='<f4'))
    out.with_suffix('.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
    print('stands',out.stat().st_size,'bytes',stats['tree']['lods'][0],stats['rock']['lods'][0])

if __name__=='__main__':stands(Path(sys.argv[1]))

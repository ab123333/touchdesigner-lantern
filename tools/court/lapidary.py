"""Place distinct architectural orders, with the same numeric anchors as the game."""
from marches import *
from highland import HIGHLAND_CAMPS,heath_height,install_coast
from geometry import ry,TAU,PI,UP,X,Z
from survey import sample
from collections import defaultdict
from pathlib import Path
import numpy as np
import math
import struct
import json

def cloister(folder,sur):
    install_coast(sur['height'])
    rows=defaultdict(list)
    def put(key,p,theta=0.,sx=1.,sy=None,sz=None):
        rows[key].append((*p,theta,sx,sy if sy else sx,sz if sz else sx))
    def trimline(x,y,z,a,n,w=1.,sy=None):
        for k in range(n):
            v=ry(a)@X*(2.4*w*(k-(n-1.)*.5))
            put('choir',v+(x,y,z),a,w,sy or w,w)
    with np.load(folder/'Salt.npz') as kit:
        height,n=kit['drum_size']
    n=int(n)
    for cx,cy,cz,r,ruin in ((-43.21,72.81,-603.61,.854,False),
                            (24.6,69.34,-602.87,.863,True)):
        base=np.array((cx,cy,cz))
        def around(key,h,radius,s,theta,sy=None):
            po=base+(ry(theta)@Z*radius+h*UP)*r
            put(key,po,theta+PI,s*r,(sy or s)*r,s*r)
        for j in range(n):
            az=j*TAU/n
            a=az+.5*TAU/n
            around('lantern',height*.271,6.801,.815,az,1.774)
            around('window',height*.386,6.014,.906,a,1.491)
            around('window',height*.797,5.941,.623,a,.695)
            around('glory',height*.228,6.128,.477,a)
            # Alternating frieze lengths follow the actual radius. The
            # piers intersect the cornices rather than leaving gaps.
            for y,radius in ((height*.348,6.333),(height*.747,6.284),(height-.133,6.719)):
                for k in (-1.,1.):
                    around('choir',y,radius,math.tan(PI/(n*2))*radius/1.196,a+k*PI/(n*2))
            if not ruin or j not in (2,3,4):
                around('window',height+.03,6.46,.947,a,.814)
                around('lantern',height-.23,6.433,.396,az,.666)
            for k in (-1.,1.):around('support',height-2.01,6.396,.95,az+k*.138)
    x,y,z=SALT_LENS
    for sign in (-1.,1.):
        az=0. if sign<0 else PI
        depth=z+sign*2.156
        trimline(x,84.16,depth,az,8,.947,.704)
        for mid,span in ((-40.19,24.08),(-19.68,12.43),(18.61,27.31)):
            num=round(span/2.4)
            trimline(mid,84.574,depth,az,num,span/(num*2.4),.747)
        put('glory',(x,82.016,depth+sign*.421),az,.783)
        for side in (-1.,1.):
            xp=x+7.581*side
            put('lantern',(xp,65.168,depth+sign*.649),az,.674,1.608,.634)
            put('window',(x+6.43*side,76.317,depth+sign*.086),az,.542,.965,.774)
        for u in (-49.1,-40.136,-30.138,-24.481,-15.231,6.22,18.68,30.38):
            put('support',(u,82.692,depth+sign*.11),az,1.42,1.56,1.19)
            if sign>0:put('lantern',(u,70.32,depth+.274),az,.61,1.27,.727)
    for x,z,r in ((-50.,-566.86,1.),(30.,-572.,1.)):
        h=parapet_height(x,z,89.)
        for s in (-1.,1.):
            for k in (-1.,1.):
                put('lantern',(x+s*1.91,h-13.22,z+k*4.516),-s*PI*.5,.514,.924,.479)
    # The outer court has a finer hand and thinner mullions.
    x,y,z=VESPERS
    for side in (-1.,1.):
        a=-PI*.5*side
        for dz in (-14.424,-10.77,-3.59,3.59,10.77,14.424):
            put('lantern',(x+7.428*side,y,z+dz),a,.791,1.184 if abs(dz)>12. else .919,.841)
            if abs(dz)<11.:
                put('lantern',(x+16.387*side,y,z+dz),a,.594,.948,.67)
        for j in range(-1,2):
            if j+side!=1 and j!=1:
                put('window',(x+8.06*side,27.294,z+j*7.18),a,1.182,.728,.936)
        put('window',(x+5.83*side,y+1.33,z-16.211),.0,.676,1.14,.631)
        put('lantern',(x+7.78*side,y-.053,z-16.184),.0,.766,1.394,.739)
        put('glory',(x+13.23*side,29.747,z-14.771),.0,.551)
        trimline(x+5.674*side,y+12.018,z-16.241,.0,2,.752)
    put('glory',(x,31.42,z-16.621),.0,1.05)
    put('glory',(x,31.05,z+16.613),PI,.98)
    # Light-station piers, watercourse and cliff approach. No additions
    # inside the climbable helical channel or the counterweight shaft.
    for k in range(8):
        a=k*TAU/8.
        for h in (3.181,16.18,29.17):
            v=np.array(LIGHTHOUSE)+UP*h+ry(a)@Z*4.952
            put('window',v,a+PI,.772,1.057,.716)
        put('lantern',np.array(LIGHTHOUSE)+ry(a+PI/8)@Z*5.142+UP*25.783,a+PI+PI/8,.425,.915,.448)
    for j in range(-14,18):
        if j in (-11,-6,-3,1,2,3,4,10,16):continue
        x,z=12.1*j+4.451,-244.
        foot=float(sample(sur['height'],np.array(x),np.array(z)))
        if foot>76.:continue
        for side in (-1.,1.):
            a=0. if side<0 else PI
            p=z+side*1.871
            trimline(x,89.236,p,a,4,1.262,.811)
            for sign in (-1,1):
                if sign<0 and j-1 not in (-15,-11,-6,-3,1,2,3,4,10,16):continue
                px=x+sign*6.05
                h=heath_height(px,z)-.14
                if h>=74.:continue
                num=max(1,round((84.-h)/24.))
                pitch=(84.1-h)/num
                for k in range(num):
                    put('lantern',(px,h+k*pitch,p+side*.24),a,.923,pitch/14.9,.913)
    for k,pos in enumerate(HEARTHS+HIGHLAND_CAMPS):
        x,y,z=pos
        for i in (-1.,1.):
            u,v=x+.756*i,z+.436
            put('urn',(u,heath_height(u,v)-.053,v),i*.611,.531,.633,.568)
    for j,(x,y,z) in enumerate(RELIC_SITES):
        for k in range(3):
            a=(k-1.)*.531+j*1.241
            u,v=x+1.21*math.sin(a),z+1.21*math.cos(a)
            put('urn',(u,heath_height(u,v)-.05,v),a+PI,.616,.428+.211*k,.613)
    # Only attach orders to the two real piers, not to the open courtyard.
    for s in (-1.,1.):
        for y in (82.66,94.19,104.52):
            put('window',(s*7.993,y,204.717),.0,.91,1.091,.88)
        put('lantern',(s*6.967,80.07,204.252),.0,.742,1.719,.885)
        put('lantern',(s*13.084,80.07,201.983),.0,1.13,2.336,1.137)
        put('window',(s*18.,82.1,199.656),.0,.873,.881,.854)
        put('glory',(s*10.21,105.277,202.648),.0,.684)
    put('glory',(0.,96.,204.422),.0,1.371)
    trimline(.0,100.079,204.973,.0,6,.973,1.)
    return rows

def append_order(stream,root,classes,stats):
    # All placements are external veneers, non-blocking seedlings, or on top
    # of already surveyed plinths. No trigger, wall or prop colliders live here.
    total=0
    for filename,items in classes:
        book=json.loads((root/(filename+'.json')).read_text(encoding='utf8'))
        with np.load(root/(filename+'.npz'),allow_pickle=False) as kit:
            for key,cat in book.items():
                p=np.array(items[key],dtype='<f4')
                assert p.ndim==2 and p.shape[1]==7 and 0<len(p)<=32000,key
                assert np.isfinite(p).all() and p[:,4:].min()>0.,key
                stream.write(struct.pack('<3I',cat['material'],3,len(p)))
                triangles=[]
                for l in range(3):
                    v=kit[key+str(l)+'v'];ix=kit[key+str(l)+'f']
                    assert v.shape[1]==18 and ix.shape[1]==3 and ix.max()<len(v)
                    assert np.isfinite(v[:,:17]).all()
                    triangles.append(len(ix))
                    stream.write(struct.pack('<2I',len(v),ix.size))
                    stream.write(v.astype('<f4',copy=False).tobytes())
                    stream.write(ix.astype('<u4',copy=False).tobytes())
                stream.write(p.tobytes())
                total+=1
                stats[key]=dict(instances=len(p),lods=triangles)
                print(key,len(p),triangles,flush=True)
    stream.seek(8)
    stream.write(struct.pack('<I',15+total))

def seed_around_stone(points,primary,bed,kind,locate,soil,radius):
    # A displaced mother takes its shoots to the nearest suitable pocket of
    # soil. Children retain their bearing if possible, otherwise turn around
    # their own mother. The random stream of the other species is unaffected.
    from scipy.spatial import cKDTree
    x,y,z,angle=points[:,:4].T
    ix=np.flatnonzero(primary)
    source=ix[np.cumsum(primary)-1]
    def exposed(a,b):
        return bed.open(np.asarray(a,dtype='f4').astype(float),
                        np.asarray(b,dtype='f4').astype(float))
    clear=exposed(x,z)
    displaced=~clear
    oldx=x.copy()
    oldz=z.copy()
    humidity=sample(soil,x,z)
    anchors=ix[clear[ix]]
    neighbours=cKDTree(points[anchors][:,[0,2]])
    def try_at(ids,u,v,mother):
        valid=exposed(u,v)
        if not valid.any():return
        ids,u,v=ids[valid],u[valid],v[valid]
        elevation,ok,_=locate(u,v,kind)
        ok&=np.abs(humidity[ids]-sample(soil,u,v))<.24
        if mother:
            nearest=neighbours.query(np.column_stack((u,v)),k=1)[0]
            ok&=nearest>.82*radius
        idx=ids[ok]
        x[idx],y[idx],z[idx]=u[ok],elevation[ok],v[ok]
        clear[idx]=True
    for j in range(47):
        ids=ix[~clear[ix]]
        if not len(ids):break
        azimuth=angle[ids]+j*2.39996323
        shift=.521+.119*j+.00238*j*j
        try_at(ids,x[ids]+np.sin(azimuth)*shift,z[ids]+np.cos(azimuth)*shift,True)
    dx=oldx-oldx[source]
    dz=oldz-oldz[source]
    clear[~primary&displaced[source]]=False
    for j in range(10):
        ids=np.flatnonzero(~clear&~primary&clear[source])
        if not len(ids):break
        a=j*2.39996323
        c,s=np.cos(a),np.sin(a)
        try_at(ids,x[source[ids]]+dx[ids]*c+dz[ids]*s,z[source[ids]]-dx[ids]*s+dz[ids]*c,False)
    assert clear[source[clear]].all()
    assert exposed(x[clear],z[clear]).all()
    return clear,int(np.count_nonzero(clear&displaced))

def undergrowth(folder,sur,trees,bed):
    """Recruit seedlings into clumps at their own heights, not the parent's.

    A chance for each mother is determined by shade, weather and trail distance.
    Keep grouped ground cover off stone, out of the tower and away from lifts.
    """
    rng=np.random.default_rng(63491)
    rows=defaultdict(list)
    spec=json.loads((folder/'Salt.json').read_text())['parameters']
    humid=float(spec['tree_band'])
    hill=sur['height']
    def locate(x,z,kind):
        h=sample(hill,x,z)
        road=sample(sur['road'],x,z)
        sl=sample(sur['slope'],x,z)
        p=(h>15.237)&(sl<(.373 if kind=='shingle' else .569))
        p&=(abs(x)>83.)|(z< -28.)|(z>226.)
        p&=(np.abs(z+244.)>5.)|(x< -172.)|(x>225.)
        p&=(sample(sur['slab'],x,z)>(.357 if kind=='shingle' else .629))
        p&=(abs(x+319.)>24.)|(abs(z+282.)>19.)
        p&=(abs(x-321.)>10.)|(abs(z+284.)>10.)
        p&=(np.abs(z+592.)>3.6)|(x< -54.)|(x>36.)
        if kind in ('briar','sumac','fern'):
            p&=road>1.58
            p&=np.hypot(x+4.,z+592.)>8.
            p&=(np.abs(x)>2.74)|(z< -716.)|(z> -535.)
        elif kind=='shingle':p&=road>-.62
        else:p&=road>.573
        return h,p,road
    # Stream banks, corridors, tree drip lines and areas of broken light.
    x,z=rng.uniform((-555.,-870.),(554.,232.),(205000,2)).T
    t=np.repeat(trees,10,axis=0)
    az=rng.random(len(t))*TAU
    r=rng.uniform(.847,5.343,len(t))*t[:,4]
    a=t[:,0]+np.sin(az)*r
    b=t[:,2]+np.cos(az)*r
    # Strengthen the shoulder line along the descent without introducing a
    # new collision plane. No plants at the optical bench or the starting fire.
    u,v=rng.uniform((-46.,-727.),(48.,-515.),(9793,2)).T
    near=np.hypot(u,v+710.)>4.
    x=np.concatenate((x,u[near],a))
    z=np.concatenate((z,v[near],b))
    shade=np.arange(len(x))>=len(x)-len(t)
    soil=sample(sur['wet'],x,z)
    shelf=sample(sur['road'],x,z)
    edge=np.exp(-abs(shelf-2.11)*.489)
    wet=soil*humid
    pattern=(np.sin(.122*x+.226*z)+.83*np.cos(.317*x-.081*z)+1.83)/3.66
    # More than one potential type on a site, but no dense overlapping mothers.
    options=[
        ('briar',.046+.219*shade+.083*edge+.108*(wet>.531),2,1.21,.718),
        ('sumac',.036+.171*shade+.049*edge+.047*(wet<.274),2,1.02,.761),
        ('fern',.039+.23*shade+.112*edge+.21*(wet>.592),4,.81,.924),
        ('agaric',.411*shade*(.154+wet)+.009*(wet>.61),2,.503,.957),
        ('asphodel',.022+.077*(wet>.442)+.149*edge,5,.512,.887),
        ('cress',.011+.081*(wet<.417)+.147*edge,5,.493,.787),
        ('shingle',.042+.629*edge+.113*(shelf<.743),4,1.132,.951),
    ]
    claimed=np.zeros(len(x),bool)
    report={}
    for kind,prob,litter,radius,scale in options:
        local=prob*(.137+.899*pattern)
        # Offset the cohorts of amber and pale flowers.
        if kind in ('sumac','cress'):local=prob*(1.016-.941*pattern)
        ok=(rng.random(len(x))<local)&(~claimed | (kind=='shingle'))
        ids=np.flatnonzero(ok)
        _,valid,_=locate(x[ids],z[ids],kind)
        ids=ids[valid]
        if kind!='shingle':claimed[ids]=True
        # Instancing accepts at most 32,000 placements per species. Random
        # thinning acts on complete families before testing individual shoots.
        count=min(len(ids),32000//(litter+1))
        ids=rng.choice(ids,count,replace=False)
        spread=rng.uniform(.439,1.,(count,1))*radius
        phase=rng.uniform(0.,TAU,(count,1))+np.arange(litter+1)[None,:]*2.399
        distance=spread*rng.uniform(.651,1.412,phase.shape)*np.sqrt(np.arange(litter+1)[None,:])
        xp=(x[ids,None]+distance*np.sin(phase)).ravel()
        zp=(z[ids,None]+distance*np.cos(phase)).ravel()
        yp,valid,road=locate(xp,zp,kind)
        valid&=(distance.ravel()==0.)|(rng.random(len(xp))<.769)
        assert valid[::litter+1].all()
        xp,yp,zp=xp[valid],yp[valid],zp[valid]
        size=rng.uniform(.531,1.236,len(xp))*scale
        size*=np.where(distance.ravel()[valid]==.0,1.18,.914)
        if kind=='shingle':
            size*=np.where(road[valid]<.57,.449,.913)
        if kind in ('sumac','briar'):
            size*=np.clip(.459+road[valid]*.098,.582,1.)
        phi=rng.random(len(xp))*TAU
        # Embed roots individually. The stone model has a recessed skirt.
        rows[kind]=np.column_stack((xp,yp,zp,phi,size,size*rng.uniform(.871,1.284,len(xp)),size))
        # Do this only after all random draws. A rock added at one end of the
        # road must not rearrange every subsequent family elsewhere.
        primary=distance.ravel()[valid]==0.
        keep=np.ones(len(xp),bool)
        moved=0
        if kind!='shingle':
            keep,moved=seed_around_stone(rows[kind],primary,bed,kind,locate,sur['wet'],radius)
        rows[kind]=rows[kind][keep]
        u,w=rows[kind][:,[0,2]].T
        report[kind]=dict(mothers=int((primary&keep).sum()),children=int((~primary&keep).sum()),
            stone_exclusions=int((~keep).sum()),resettled=moved,
            approach=int(((abs(u)<39.)&(w>-720.)&(w<-520.)).sum()))
    (folder/'Recruitment.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    return rows

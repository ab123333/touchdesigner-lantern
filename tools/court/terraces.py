"""Cut small shoulders for mainland buildings in the shared Grape heightfield.

Do this before planting and collision baking. The original survey, roads,
playable ritual pads and the inset highland remain fixed.
"""
import math

import numpy as np

from survey import sample
from marches import (MILL,VESPERS,STARFALL,ARMILLARY,LIGHTHOUSE,QUARRY,RELAY,
                     BEARINGS,SALT_LENS,SALT_TOMB,FORD,SHELF,TUMULUS,WILD_FOES,RELIC_SITES,HEARTHS,COAST_NODES,
                     COAST_STEP,COAST_ORIGIN)


def yards(sur):
    rng=np.random.default_rng(311277)
    cells=[]
    zones=[
        # Horizontal arcs measured clockwise from north. The west-facing
        # angle of the forge and the south-facing port leave the road open.
        (MILL,1.824,3.85,22.,42.,7,.64,1.31),
        (MILL,.33,.891,21.,29.,3,.81,1.24),
        (VESPERS,1.8,2.533,27.,44.,7,.818,1.23),
        (VESPERS,4.23,5.407,26.,51.,8,.994,1.747),
        (STARFALL,4.61,5.891,38.,64.,6,1.41,2.59),
        (ARMILLARY,.43,1.02,26.,57.,7,1.04,1.978),
        (LIGHTHOUSE,.394,1.049,20.,30.,5,1.026,1.719),
        (LIGHTHOUSE,3.823,4.521,21.,35.,4,.93,1.4),
        (QUARRY,.893,2.153,22.,45.,9,1.079,1.711),
        (QUARRY,4.356,5.666,25.,42.,8,.827,1.446),
        (RELAY,.438,1.263,17.,44.,6,.872,1.425),
        (BEARINGS,1.239,2.331,18.,45.,7,.951,1.639),
        (SALT_LENS,.631,1.33,56.,84.,9,1.276,2.282),
        (SALT_LENS,4.195,4.997,67.,94.,12,1.333,2.352),
        (SALT_LENS,.621,.998,103.,157.,11,1.287,2.937),
        (SALT_LENS,5.231,5.908,94.,146.,12,1.417,2.183),
        ((0.,73.,121.),1.099,1.907,112.,145.,14,1.661,3.427),
        ((0.,73.,153.),4.419,5.513,121.,161.,11,1.293,3.183),
        (SALT_TOMB,4.28,6.07,29.,56.,5,.83,1.36),
        (FORD,1.086,2.846,21.,41.,4,.838,1.681),
        (SHELF,2.128,3.73,25.,57.,6,.834,1.737),
        (TUMULUS,3.987,5.717,31.,60.,5,1.139,1.847),
        (VESPERS,.16,1.249,39.,66.,5,.971,1.376)]
    used=[]
    for region,(focus,first,last,low,high,quota,s0,s1) in enumerate(zones):
        n=618
        radius=rng.uniform(low,high,n)
        az=rng.uniform(first,last,n)
        xs=focus[0]+np.sin(az)*radius
        zs=focus[2]+np.cos(az)*radius
        roads=sample(sur['road'],xs,zs)
        sites=sample(sur['slab'],xs,zs)
        h=sample(sur['height'],xs,zs)
        grade=sample(sur['slope'],xs,zs)
        k=0
        for x,z,y,rd,mark,g in zip(xs,zs,h,roads,sites,grade):
            if k>=quota:break
            # The first tower anchors a group, with secondary towers at intervals.
            tower=k in (0,3,7,9)
            scale=rng.uniform(s0,s1) if tower else rng.uniform(s0,s1)*.743
            if focus==MILL:scale*=.83
            scale=max(.843,scale) if tower else min(1.643,max(.927,scale))
            r=(4.16 if tower else 7.14)*scale
            if rd<r+4.81 or mark<r+3.61 or g>(.708 if tower else .491):continue
            if y<(14.89 if tower else 16.13):continue
            if abs(x)<86.+r and z> -41.-r:continue
            if abs(x)<66.+r and -626.-r<z< -538.+r:continue
            if abs(z+244.)<r+9.:continue
            if any((x-cx)**2+(z-cz)**2<(r+d+.611)**2 for cx,cz,d in used):continue
            if any((x-a)**2+(z-b)**2<(r+max(rx,rz)+4.)**2 for a,b,rx,rz,*_ in WILD_FOES):continue
            if any((x-a)**2+(z-b)**2<(r+8.81)**2 for a,_,b in RELIC_SITES+HEARTHS+COAST_NODES):continue
            if any((x-a)**2+(z-b)**2<(r+6.)**2 for a,b in ((-320.,-330.),(354.,-252.))):continue
            if tower:
                a=rng.uniform(-.51,.51)
                sy=scale*rng.uniform(.814,1.283)
            else:
                # Run the ridge along the local contour. Reject a cliff
                # instead of stretching the sill to reach a buried gable.
                run=scale*6.51
                depths=sample(sur['height'],x+run*np.array([0.,0.,-1.,1.]),
                             z+run*np.array([-1.,1.,0.,0.])).reshape(2,2)
                option=np.max(abs(depths-y),axis=1).argmin()
                if np.max(abs(depths[option]-y))>1.557 or depths[option].min()<15.6:continue
                a=float(option)*math.pi*.5
                sy=min(1.714,max(1.093,scale*rng.uniform(.867,1.218)))
            used.append((x,z,r))
            k+=1
            cells.append((region,k,tower,x,y,z,a,scale,sy))
    return cells


def grade(folder):
    with np.load(folder/'Coast.npz',allow_pickle=False) as source:
        sur={name:source[name].astype('f') for name in source.files}
    h=sur['height']
    old=h.copy()
    roads=sur['road']
    pad=sur['slab'].copy()
    lots=yards(sur)
    # Each axis-aligned land house has a working frontage on both gables.
    # Separate the width of the hard packing from the weed-free doorstep.
    z,x=np.mgrid[:len(h),:len(h)]
    x=x*COAST_STEP+COAST_ORIGIN[0]
    z=z*COAST_STEP+COAST_ORIGIN[2]
    reserve=np.full_like(h,64.)
    priority=np.zeros_like(h)
    for _,_,tower,u,y,v,a,w,sy in lots:
        r=w*8.+11.
        box=np.s_[np.searchsorted(z[:,0],v-r):np.searchsorted(z[:,0],v+r),
                  np.searchsorted(x[0],u-r):np.searchsorted(x[0],u+r)]
        dx,dz=abs(x[box]-u),abs(z[box]-v)
        if tower:
            radius=np.hypot(dx,dz)-w*4.04
            reserve[box]=np.minimum(reserve[box],radius)
            continue
        if a:dx,dz=dz,dx
        radius=np.maximum(dx-w*3.78,dz-w*6.512)
        doorway=np.maximum(dx-w*1.58,dz-w*6.512-2.25)
        reserve[box]=np.minimum(reserve[box],np.minimum(radius,doorway))
        # Keep the full 2 m interpolation footprint under each jamb.
        ramp=np.clip((7.41-radius)/5.17,0.,1.)
        protect=np.clip(np.minimum(roads[box]-1.8,pad[box]-.935)/1.88,0.,1.)
        blend=np.minimum(ramp,protect)
        blend=blend*blend*(3.-2.*blend)
        use=blend>priority[box]
        h[box][use]=(old[box]+(y-old[box])*blend)[use]
        priority[box][use]=blend[use]
    changed=old!=h
    assert not np.any(changed&((roads<=1.8)|(pad<=.935)))
    assert not np.any(changed&(abs(x)<=80.)&(z>=-24.)&(z<=228.))
    # Only recompute surface derivatives on the new aprons and their one-ring.
    touched=changed.copy()
    for axis in (0,1):
        for sign in (-1,1):touched|=np.roll(changed,sign,axis)
    slope=np.arctan(np.hypot(*np.gradient(h,COAST_STEP)))
    sur['slope'][touched]=slope[touched]
    sur['slab']=np.minimum(pad,reserve)
    sur['settlements']=lots
    sur['yards']=reserve
    return sur


if __name__=='__main__':
    from pathlib import Path
    import sys
    data=grade(Path(sys.argv[1]))
    for _,_,tower,x,y,z,a,w,sy in data['settlements']:
        if tower:continue
        for sign in (-1,1):
            u=x+math.sin(a)*6.46*w*sign
            v=z+math.cos(a)*6.46*w*sign
            height=sample(data['height'],u,v)
            assert abs(height-y)<.02,(x,z,height,y)
    print('Mainland sites',len(data['settlements']),'storehouses',sum(not p[2] for p in data['settlements']))

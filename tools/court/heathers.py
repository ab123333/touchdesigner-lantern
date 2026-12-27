"""Assemble turf from the newly grown Grape families on the final triangle mesh."""
from pathlib import Path
import numpy as np
import json
import sys
import struct
from survey import sample,COAST_ORIGIN

HUE=np.array([.599,.414,.447])
GRID=72
SIZE=16
def settle_turf(sur,bed,u,v,x,z,take,mother):
    """Recover turf in adjoining soil without adding grass inside the rocks.

    Patches remain in their original 16 m cell, so wetness, cohort and
    streaming ownership stay local. Test the positions as sent to the engine.
    """
    def open_roots(a,b):
        # Candidate offsets start in double precision. Round them through
        # the destination dtype before packing to avoid a sub-mm boundary flip.
        q=np.rint((a.astype(x.dtype,copy=False)-u)*4095.).astype('f4')
        r=np.rint((b.astype(z.dtype,copy=False)-v)*4095.).astype('f4')
        return bed.open((u+q/4095.).astype(float),(v+r/4095.).astype(float))
    clear=open_roots(x,z)
    blocked=take&~clear
    affected=take&(blocked|blocked[mother])
    ids=np.flatnonzero(affected)
    if not len(ids):return 0
    phase=x*.716+z*1.13
    oldx=x[ids].copy()
    oldz=z[ids].copy()
    def offsets(indices,angles,radii):
        if not len(indices):return
        az=angles+phase[indices,None]
        a=x[indices,None]+radii*np.sin(az)
        b=z[indices,None]+radii*np.cos(az)
        ok=open_roots(a,b)&(a>=u)&(a<u+SIZE)&(b>=v)&(b<v+SIZE)
        ii,jj=np.where(ok)
        if not len(ii):return
        # Reject the first candidate on a stair, road or shore, even if
        # access to the original parent had already been tested there.
        r,t=a[ii,jj],b[ii,jj]
        valid=(sample(sur['height'],r,t)>15.49)&(sample(sur['slope'],r,t)<.618)
        valid&=(sample(sur['road'],r,t)>.99)&(sample(sur['slab'],r,t)>.45)
        valid&=(abs(r)>80.1)|(t< -24.1)|(t>228.1)
        ok[ii,jj]=valid
        chosen=np.flatnonzero(ok.any(axis=1))
        k=indices[chosen]
        col=ok[chosen].argmax(axis=1)
        x[k]=a[chosen,col]
        z[k]=b[chosen,col]
        clear[k]=True
    # Try to move the entire family first, then turn individual shoots
    # back towards the mother where they would otherwise penetrate a rock.
    parents=ids[mother[ids]==ids]
    shifts=np.arange(14)
    offsets(parents,2.39996323*shifts,.449+.184*shifts)
    dx=np.zeros_like(x)
    dz=np.zeros_like(z)
    dx[ids]=x[ids]-oldx
    dz[ids]=z[ids]-oldz
    kids=ids[(mother[ids]!=ids)&clear[mother[ids]]]
    x[kids]+=dx[mother[kids]]
    z[kids]+=dz[mother[kids]]
    clear[kids]=False
    turns=np.arange(8)
    offsets(kids,2.39996323*turns,.124*turns)
    take&=clear&clear[mother]
    assert open_roots(x[take],z[take]).all()
    return int(take[ids].sum())

def distribute(folder,dest):
    from terraces import grade
    sur=grade(folder)
    from rootbed import grass_bed
    bed=grass_bed(folder)
    with np.load(folder/'Orchard.npz') as f:groups=[f['family%d'%i] for i in range(24)]
    h=sur['height']
    sl=sur['slope']
    road=sur['road']
    pad=sur['slab']
    wet=sur['wet']
    g=sur['grit']
    rng=np.random.default_rng(50171)
    stats={'founders':0,'children':0,'cells':0,'families_without_parent':0,'by_meadow':[0,0,0],'near_gate':0}
    stats['stone_exclusions']=stats['resettled']=0
    dtype=np.dtype([('loc','<u2',(2,)),('dye','u1',(3,)),('size','u1')])
    # An eight-byte root, and a shared precise triangle lattice (no image sprites).
    temp=dest.with_suffix('.clumps.tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<4I',0x54465554,1,GRID,SIZE))
        f.write(h.astype('<f4').tobytes())
        for j in range(GRID):
            for i in range(GRID):
                u=COAST_ORIGIN[0]+i*SIZE
                v=COAST_ORIGIN[2]+j*SIZE
                if (h[8*j:8*j+9,8*i:8*i+9].max()<15.2 or (-80<=u<80 and -24<=v<224)):
                    f.write(struct.pack('<i',0));continue
                wetness=wet[j*8+4,i*8+4]
                kind=0 if wetness>.603 else 2 if (u>174. and v> -508.) or wetness<.32 else 1
                group=groups[kind*8+rng.integers(8)]
                mother=group[:,7].astype(int)
                soils=group[:,6].astype(int)
                axes=group[:,:2]
                if rng.random()<.5:axes=axes[:,::-1]
                x,z=np.where(rng.random(2)<.5,axes,SIZE-axes).T
                x=x+u;z=z+v
                plant=(sample(h,x,z)>15.49)&(sample(sl,x,z)<.618)
                plant&=(sample(road,x,z)>.99)&(sample(pad,x,z)>.45)
                plant&=(abs(x)>80.1)|(z< -24.1)|(z>228.1)
                vigor=np.clip(.924-.623*sample(sl,x,z)+.416*(sample(wet,x,z)-.5)
                              +.211*np.sin(.382*x+.7*z)+.164*np.cos(.864*x-.531*z)
                              -.092*sample(g,x,z),.064,.99)
                # The parent's habitat and correlated patch vigour determine family survival.
                parent_ok=plant&(rng.random(len(x))<vigor*.88)
                take=plant&parent_ok[mother]
                take|=parent_ok&(mother==np.arange(len(x)))
                # Preserve the random sequence of every unaffected family.
                original=np.flatnonzero(take)
                variations=rng.uniform(.87,1.13,(len(original),1))
                stats['resettled']+=settle_turf(sur,bed,u,v,x,z,take,mother)
                assert take[mother[take]].all()
                n=int(take.sum())
                stats['stone_exclusions']+=len(original)-n
                f.write(struct.pack('<i',n))
                if n==0:continue
                idx=np.nonzero(take)[0]
                parents=int((mother[idx]==idx).sum())
                stats['cells']+=1
                stats['founders']+=parents
                stats['children']+=n-parents
                stats['by_meadow'][kind]+=n
                if u<=0.<u+16 and v<=-692.<v+16:stats['near_gate']=n
                data=np.zeros(n,dtype=dtype)
                data['loc']=np.rint(np.stack((x[idx]-u,z[idx]-v),1)*4095.).astype('<u2')
                color=group[idx,3:6]*variations[take[original]]
                data['dye']=np.round(255.*np.sqrt(np.clip(color,0.,1.))).astype('u1')
                size=group[idx,2]*HUE[soils[idx]]*(.775+.29*vigor[idx])
                data['size']=np.rint(np.clip(253.*size,29.,255.)).astype('u1')
                f.write(data.tobytes())
    stats['roots']=stats['founders']+stats['children']
    stats['blades']=stats['roots']*8
    stats['bytes']=temp.stat().st_size
    print(stats)
    assert stats['founders']>80000 and stats['children']>stats['founders']
    temp.replace(dest)
    (folder/'Grass.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    folder=Path(sys.argv[1])
    distribute(folder,folder/'World.clumps')

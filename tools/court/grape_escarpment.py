"""Faulted basalt shelves of the surrounding strait. Fresh Grape heightfields.

The horizon is a succession of open, broken, eroded rock masses. The edges of
every island terminate below sea level. They do not touch the playable lattice.
"""
from pathlib import Path
import numpy as np
import math
import sys
import json
import grape as g

def ease(h):
    x=np.clip(h,0.,1.)
    return x*x*(3.-2.*x)

def cut(i,width,depth,relief,weather,tilt):
    # Sampling is approximately 2-4 m between neighbouring ridges. The smaller
    # fields make closer basalt knees at the foot of the larger islands.
    rng=np.random.default_rng(5681+i*7493)
    near=i>=9
    u,v=np.meshgrid(np.linspace(-1.,1.,145 if near else 233),np.linspace(-1.,1.,69 if near else 117))
    x,z=width*.5*u,depth*.5*v
    area=[float(width),float(depth)]
    origin=[-width*.5,0.,-depth*.5]
    def noise(key,span,octaves=5):
        step=max(width/(x.shape[1]-1),depth/(x.shape[0]-1))
        span=max(span,step*2.26)
        octaves=min(octaves,1+int(math.log2(span/(step*2.19))))
        r=g.generateHeightField(g.HeightFieldNoiseOptions(
            width=x.shape[1],height=x.shape[0],sizeMeters=area,origin=origin,
            seed=72351+379*i+key,wavelengthMeters=span,amplitudeMeters=1.,
            octaves=octaves,gain=.539))
        n=r.elevation.image.squeeze().astype('f')
        return (n-n.mean())/max(1.e-5,n.std())
    main=noise(0,width*.333,4)
    detail=noise(3,width*.099,5)
    cracks=noise(6,width*.031,4)
    stones=noise(9,width*.017,2)
    # A small number of linked, laterally shifted summits with offset toes.
    # Heights change independently on both sides of a major strike-slip fault.
    p=u+.023*main+.017*detail
    q=v+.12*np.sin(u*5.461+i)+.104*main+.026*detail
    skyline=np.zeros_like(p)
    j=int(rng.integers(5,8))
    shift=rng.uniform(-.32,.32)
    alpha=rng.uniform(1.29,2.67)
    for e in range(j+1):
        t=(e+.56)/j
        center=t*1.93-.972+rng.uniform(-.142,.113)
        high=rng.uniform(.466,.921)*(1.-.431*abs(center-shift))
        if e==j//2:high=1.06
        horizontal=np.where(p<center,rng.uniform(.12,.32),rng.uniform(.145,.399))
        shoulder=q-rng.uniform(-.26,.34)
        a=(p-center+shoulder*rng.uniform(-.123,.11))/horizontal
        b=shoulder/np.where(shoulder<.0,rng.uniform(.422,.812),rng.uniform(.38,.78))
        # Tall rock at the centre, softer talus at the feet.
        axis=(abs(a)**alpha+abs(b)**alpha)**(1./alpha)
        dome=(1.-ease((axis-.075)*1.34)*.531)*np.exp(-axis**1.77)
        skyline=np.maximum(skyline,high*dome)
    # Folded terraces versus taller transverse splits. V-shaped couloirs
    # branch off the backbone and are blocked by shelves at other elevations.
    broken=np.abs(detail*.417+.24*main+.177*cracks)
    ridges=(.74*main+.216*cracks+.154*stones)
    high=(.197+.64*skyline+.054*ridges-.098*broken)
    shear=.32*main+1.71*p+.24*detail
    shatter=.56*np.sin(4.37*shear+.086*z+i*.67)+.173*cracks
    high+=.094*ease(shatter+.4)*(.164+skyline)
    gutter=ease((.236-abs(detail+.257*cracks))*4.)
    high-=gutter*skyline*.103
    apron=ease((1.-abs(p))/.226)*ease((1.-abs(v))/.327)
    apron*=ease((1.-abs(u))/.112)
    high*=apron
    h=relief*high
    # Run loose material transport separately from the hard overlying rock cap.
    src=g.makeHeightFieldFromArray(np.ascontiguousarray(h,'f'),sizeMeters=area,origin=origin)
    t=g.kits.terrain
    collapsed=t.thermalErode(src,t.ThermalErosionOptions(maximumIterations=15,
                  reposeAngleRadians=.761,transportFraction=.391))
    relaxed=collapsed.terrain.elevation.image.squeeze()
    mantle=1.-ease(high*2.49-.146)
    h=(.89-.69*mantle)*h+(.11+.69*mantle)*relaxed
    # Expose oblique slate beds with weathered lips. Lines follow real
    # elevation and deposit thickness rather than repeating around the coast.
    slope=rng.uniform(-.316,.317)
    bedsize=rng.uniform(7.6,16.4)
    bed=(h*.92+slope*x+tilt*z*.064+main*.82+detail*1.29)/bedsize
    sharp=np.sin(6.283*bed)
    ledge=np.tanh(sharp*3.24)
    layers=(.7*ledge-.39*sharp)
    h+=ease(high*2.)*(.12*bedsize*layers+np.clip(weather*21.,.4,1.53)*stones)
    h-=17.
    h=np.minimum(h,(np.minimum(1.-abs(u),1.-abs(v))*.125*width*7.-12.))
    cap=np.clip(h/relief,0.,1.)
    # Move vertices off the regular lattice to reveal actual overhangs.
    x=x+cap*(.041*width*np.sin(i*1.163)+3.576*detail+2.928*layers)
    z=z+cap*(.149*depth*np.cos(i*.836)+5.381*main+2.41*layers)
    shadow=.816-.261*gutter+.078*detail+.112*layers+.067*cracks+.085*stones
    # A broken rim of pale feldspar on upward-facing strata.
    salt=ease((cap-.329+.104*detail+.04*stones)*3.411)
    return np.stack((x,h,z,shadow,salt),2).astype('f'),int(collapsed.iterations)

def archipelago(folder):
    style=json.loads((folder/'Salt.json').read_text())['parameters']
    # x,z,yaw, length, cross section, height, in metres
    masses=[(-507.,493.,-.34,741.,412.,268.),(492.,562.,.43,605.,416.,292.),
        (-901.,-120.,1.28,630.,387.,277.),(937.,-317.,1.73,776.,401.,337.),
        (-881.,-1093.,.93,462.,308.,284.),(259.,-1276.,.197,746.,371.,231.),
        (-298.,-1217.,-.654,361.,226.,243.),(732.,-1036.,.124,313.,248.,174.),
        (12.,734.,.14,889.,431.,304.),
        (-293.,361.,.314,314.,162.,153.),(-156.,448.,-.27,386.,161.,122.),
        (396.,393.,-.124,329.,172.,191.),(187.,491.,-.361,363.,166.,146.),
        (-712.,-282.,1.517,324.,163.,187.),(-821.,-411.,1.961,443.,175.,212.),
        (732.,-387.,1.179,366.,193.,142.),(719.,-63.,1.917,403.,146.,211.),
        (79.,-1046.,.141,417.,179.,213.),(-186.,-1072.,-.38,406.,159.,161.),
        (516.,-1013.,-.072,295.,137.,97.),(-528.,-1071.,.713,316.,151.,133.)]
    archive={'masses':np.array(masses,dtype='f')}
    stats=[]
    for i,(cx,cz,a,width,depth,relief) in enumerate(masses):
        p,steps=cut(i,width,depth,relief,style['weather'],style['tilt'])
        assert np.isfinite(p).all()
        assert max(p[0,:,1].max(),p[-1,:,1].max(),p[:,0,1].max(),p[:,-1,1].max())<2.
        ca,sa=math.cos(a),math.sin(a)
        x,z=p[:,:,0].copy(),p[:,:,2].copy()
        p[:,:,0]=cx+ca*x-sa*z
        p[:,:,2]=cz+sa*x+ca*z
        # Keep all non-walkable stone offshore of the exploration lattice.
        edge=np.maximum(abs(p[:,:,0])-576.,np.maximum(-896.-p[:,:,2],p[:,:,2]-256.))
        p[:,:,1]=np.minimum(p[:,:,1],(edge-8.)*1.38)
        assert not ((edge<.0)&(p[:,:,1]>10.)).any()
        archive['mass%d'%i]=p
        stats.append(dict(vertices=p.shape[0]*p.shape[1],peak=round(float(p[:,:,1].max()),3),iterations=steps))
    np.savez_compressed(folder/'Archipelago.npz',**archive)
    (folder/'Archipelago.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
    print('Basalt masses',len(stats),'samples',sum(s['vertices'] for s in stats),'elevations',[s['peak'] for s in stats])

if __name__=='__main__':archipelago(Path(sys.argv[2]))

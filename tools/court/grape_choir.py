"""Native sources of the suspended choir. Y is up, metres.

From a Grape checkout run
python scripts/grapy_dev.py run -- <absolute path to this script> <output.npz>
An existing installation can use bin/grapy.cmd with the same two arguments.
The game needs the resulting data, not the authoring environment.
"""
from __future__ import annotations
import sys
import math
import numpy as np
from pathlib import Path
import grape as g

sys.path.insert(0,str(Path(__file__).parent))
from grape_court import detail, catalog, stats

def casting():
    # Exterior from lip up to the eye. The mouth curls back inward.
    # A closed annulus avoids a biscuit-thin rim when seen from underneath.
    profile=[
        (-3.4,0.),(-3.4,1.74),(-3.5,2.63),(-3.75,3.42),(-4.06,4.30),
        (-4.86,4.96),(-5.24,5.24),(-5.36,5.66),(-5.61,5.82),
        (-5.76,5.82),(-6.02,5.55),(-6.28,5.33),(-6.97,5.30),
        (-7.12,5.55),(-7.42,5.53),(-7.61,5.28),(-8.74,5.35),
        (-10.84,5.58),(-12.15,5.82),(-13.48,6.22),(-14.14,6.49),
        (-14.26,6.83),(-14.45,6.88),(-14.55,6.71),(-15.72,7.27),
        (-15.79,7.49),(-15.96,7.51),(-16.14,7.49),(-16.92,8.15),
        (-17.36,8.84),(-17.45,9.21),(-17.59,9.38),(-17.77,9.4),
        (-18.11,9.13),(-18.33,8.76),(-18.35,8.14),(-18.18,7.66),
        (-17.12,7.13),(-15.84,6.49),(-14.07,5.75),(-12.63,5.21),
        (-10.67,4.78),(-8.09,4.55),(-6.68,4.47),(-5.97,4.33),
        (-5.01,3.65),(-4.71,2.53),(-4.67,0.)]
    # Build from the inner crown so face winding follows the outward normal.
    raw=g.revolveProfile(profile[::-1],segments=112,u_repeats=12,v_tile_m=3.6)
    detail('bronze',raw)
    catalog['bronze_profile']=np.asarray(profile,'f')
    paths=[
      ('stoup',[(0.,0.),(0.,.38),(.12,.44),(.21,.42),(.26,.25),(.74,.12),(.93,.23),(1.,.41),
                (1.11,.47),(1.21,.63),(1.31,.66),(1.44,.61),(1.45,.55),(1.28,.51),(1.15,.32),(1.14,0.)]),
      ('weight',[(-1.14,0.),(-1.12,.14),(-.83,.26),(-.72,.47),(-.65,.42),(-.45,.67),(-.23,.76),
                (-.17,.88),(.0,.91),(.07,.83),(.21,.77),(.62,.54),(.87,.21),(1.04,.13),(1.07,0.)]),
      ('mount',[(0.,0.),(.0,.82),(.24,.89),(.34,.86),(.46,.68),(.73,.64),(.82,.76),(.94,.69),
                (1.06,.54),(1.72,.50),(1.83,.641),(1.87,.665),(2.03,.618),(2.1,.71),(2.17,.701),(2.2,0.)])]
    for key,profile in paths:
        detail(key,g.revolveProfile(profile,segments=36,v_tile_m=.866,u_repeats=3))
    for name in ('bronze','stoup','weight','mount'):
        # Verify the casting and the two hidden return walls are watertight.
        tri=catalog[name+'_f']
        pairs=np.sort(np.vstack([tri[:,(i,(i+1)%3)] for i in range(3)]),axis=1)
        u,counts=np.unique(pairs,axis=0,return_counts=True)
        assert min(counts)==max(counts)==2,name

def openings():
    kit=g.kits.buildings
    for name,args in [
        ('dusk',(4.001,4.16,2.92,1.178,5.16,7.97,.34)),
        ('choir',(6.26,7.45,4.22,1.611,8.31,12.63,.653)),
        ('loft',(2.47,4.4,1.97,.575,3.21,6.94,.255)),
        ('cell',(8.62,10.,6.3,2.18,12.78,18.8,.942))]:
        w,y,r,d,a,h,t=args
        arch=kit.buildArchOpening(kit.ArchOpeningOptions(width=w,spring_height=y,rise=r,depth=d,
                wall_width=a,wall_height=h,ring_width=t,segments=32))
        detail('arcade_'+name,arch.geometry)
    # The carved wheel uses original bronze radial leaves, extruded from
    # both sides, with individual tip fractures and open negative spaces.
    pts=[];faces=[]
    for j in range(64):
        theta=j*math.tau/64
        length=(3.47 if not j%8 else 2.46 if not j%4 else 1.71 if not j%2 else .76)
        n=len(pts)
        for k in range(7):
            t=k/6.
            a=theta+.026*t*t
            span=(1.-t)**.711*.39+.04
            radius=17.61+t*length
            x,y=radius*math.sin(a),radius*math.cos(a)
            for u,v in [(1.,.0),(.0,1.),(-1.,.0),(.0,-1.)]:
                pts.append((x+span*u*math.cos(a),y-span*u*math.sin(a),v*span*.55))
        for k in range(6):
            for l in range(4):
                a=n+4*k+l
                b=n+4*k+(l+1)%4
                faces.append((a,b,b+4,a+4))
        faces.extend(((n+3,n+2,n+1,n),(n+24,n+25,n+26,n+27)))
    wheel=g.Detail()
    wheel.appendIndexedPolygons(np.asarray(pts,dtype='d'),[f[::-1] for f in faces])
    detail('diadem',wheel)

if __name__=='__main__':
    output=Path(sys.argv[1])
    if output.exists():raise FileExistsError(output)
    casting()
    openings()
    opts=g.kits.surfaces.WeatherMaskOptions(blobs=152,streaks=56)
    catalog['patina']=np.asarray(g.kits.surfaces.weatherMask(384,73119,opts),'f').reshape(384,384)
    assert np.ptp(catalog['patina'])>.32
    for key,p in list(catalog.items()):
        if key.endswith('_p'):
            catalog[key[:-2]+'_noise']=np.asarray(g.sampleFbm3D(
                np.asarray(p,dtype='d',order='C'),seed=4369,scale=1.44,octaves=4),'f').reshape(-1)
    np.savez_compressed(output,**catalog)
    print('native archive',output.name,output.stat().st_size)

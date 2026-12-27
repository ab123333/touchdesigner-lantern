"""Native Grape metalwork and meteorites for the three coast encounters.

Run in Grape with python scripts/grapy_dev.py run -- <this file> <output.npz>.
No other model or example data is loaded.
"""
import sys
import math
from pathlib import Path
import numpy as np
import grape as g
sys.path.insert(0,str(Path(__file__).parent))
from grape_court import detail,catalog

def rock():
    stones=g.kits.rocks
    for i in range(3):
        o=stones.RockOptions()
        o.seed=58107+293*i
        o.edge_length=(.151,.193,.227)[i]
        o.weather.erosion_depth=(.028,.037,.056)[i]
        o.layer_strength=.451
        o.layer_normal=np.array([.361,1.,-.196+i*.25])
        o.moss.coverage=.0
        o.soil.thickness=.0
        o.max_points=16000
        o.grain_relief=.022
        q=stones.generateRock(np.zeros(3),np.array([2.337,2.6,1.968]),o)
        detail('iron%d'%i,q)
        p=catalog['iron%d_p'%i]
        p-=(p.max(0)+p.min(0))*.5
        p/=np.ptp(p,axis=0)*.5
        p[:,1]*=(1.,1.418,.817)[i]

def furnace():
    # Vents have a curved lip and a deep throat, right through the trunnion.
    for name,profile,segments in [
        ('stack',[(-.32,0.),(-.31,.143),(-.243,.203),(-.144,.236),(-.069,.246),
                  (-.064,.265),(.0,.258),(.033,.241),(.284,.192),(.294,.213),(.342,.21),
                  (.352,.183),(.44,.174),(.61,.143),(.65,.15),(.666,.198),(.711,.214),
                  (.733,.198),(.751,.147),(.744,.121),(.696,.108),(.661,.097),(.344,.112),(.331,.0)],32),
        ('orb',[(-.33,.0),(-.311,.133),(-.278,.164),(-.168,.249),(-.113,.277),(-.114,.298),
                (-.087,.301),(-.06,.318),(.0,.319),(.03,.311),(.043,.29),(.19,.239),
                (.244,.17),(.294,.139),(.331,.071),(.348,.03),(.353,.0)],28),
        ('urn',[(0.,0.),(.0,.61),(.041,.644),(.121,.61),(.133,.581),(.219,.601),
                (.271,.572),(.338,.511),(.394,.477),(.867,.289),(.921,.308),(.967,.331),
                (1.144,.311),(1.18,.374),(1.231,.411),(1.301,.451),(1.419,.621),
                (1.714,.81),(1.738,.842),(1.802,.844),(1.826,.742),(1.718,.721),
                (1.534,.522),(1.407,.0)],36)]:
        detail(name,g.revolveProfile(profile,segments=segments,v_tile_m=.541,u_repeats=3))
        tri=catalog[name+'_f']
        pairs=np.sort(np.vstack([tri[:,(i,(i+1)%3)] for i in range(3)]),axis=1)
        _,counts=np.unique(pairs,axis=0,return_counts=True)
        assert min(counts)==max(counts)==2

def quillon():
    # A tapered raised spine is relieved on both sides. Seven cross sections
    # near the wing shoulders keep the negative spaces readable at full span.
    rows=44
    for j in range(3):
        p=[];f=[]
        for u in np.linspace(.0,1.,rows):
            width=.139+.029*j
            flare=(1.-u)**.61*min(1.,.616+1.194*u)+.595*math.exp(-192.*(u-.26)**2)
            width=width*flare*(1.-.29*math.exp(-413.*(u-.159)**2))+.0017
            ridge=.012+.042*math.sin(math.pi*(u+.15)*.846)**.63
            x=(.177+.194*j)*u**2-.613*u*(1.-u)**2
            y=u*(2.496-.374*j)
            z=-.216*u**1.771
            p.extend((x+width*s,y,z+ridge*a) for s,a in [
                (-1.,.0),(-.911,.416),(-.383,.52),(-.23,.31),(.0,1.),
                (.23,.31),(.383,.52),(.911,.416),(1.,.0),(.71,-.339),
                (.0,-.882),(-.71,-.339)])
        w=len(p)//rows
        for i in range(rows-1):
            for n in range(w):
                a=i*w+n;b=i*w+(n+1)%w
                f.append((a,b,b+w,a+w))
        for i in (0,rows-1):
            mid=len(p)
            p.append(tuple(np.array(p)[i*w:(i+1)*w].mean(0)))
            for a in range(w):
                cap=(mid,i*w+(a+1)%w,i*w+a)
                f.append(cap if not i else cap[::-1])
        raw=g.Detail()
        raw.appendIndexedPolygons(np.array(p,dtype='d'),f)
        detail('wing%d'%j,raw)

if __name__=='__main__':
    path=Path(sys.argv[1])
    if path.exists():raise FileExistsError(path)
    quillon()
    furnace()
    rock()
    for name,p in list(catalog.items()):
        if name.endswith('_p'):
            catalog[name[:-2]+'_noise']=np.asarray(g.sampleFbm3D(
                np.ascontiguousarray(p,dtype='d'),seed=9137,scale=6.73,octaves=5),'f').reshape(-1)
    np.savez_compressed(path,**catalog)
    print('archive',path.stat().st_size)

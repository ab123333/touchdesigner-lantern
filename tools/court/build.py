"""Bake the physical world to the release renderer's binary mesh stream."""
from pathlib import Path
import sys
import time
import json
import argparse
import source
sys.path.insert(0,str(source.SUMP))
from landscape import Model,Heath,draw_sky,headlands,broken_paving
from minster import high_court
from sanctuary import votives,effects
from stonework import flanks,arcades,roadside_trees
import numpy as np
from catacomb import crypt
from harness import build_suit


def bind_regalia(m,root):
    """Preserve the material and rig boundaries that Grape validated."""
    for family in ('Regalia','Watchmen'):
        roster=json.loads((root/(family+'.json')).read_text(encoding='utf8'))
        with np.load(root/(family+'.npz'),allow_pickle=False) as parts:
            for role,character in roster.items():
                v,f=parts[role+'_p'],parts[role+'_f']
                for zone,joint,mat,chunk,lo,hi,i,j in character['groups']:
                    assert 0<=f[i:j].min() and f[i:j].max()<hi-lo
                    m.parts[zone,joint,mat,chunk].append((v[lo:hi],f[i:j]))

def choir_layers(haven, archive_root):
    from basilica import reliquary
    from choir import platform
    from cloister import litany
    from vestments import vestments
    from omens import omens
    from tribunal import tribunal
    from vigil import vaults
    kit={'haven':haven}
    for key in ('Choir','Vows','Vigil'):
        with np.load(archive_root/(key+'.npz'),allow_pickle=False) as parts:
            kit.update(dict(parts))
    for add in (reliquary,platform,litany,vestments,omens,tribunal,vaults):
        layer=Model()
        layer.revision=4
        add(layer,kit)
        yield layer


def bake(dest,haven,prototypes,open_coast=False):
    with np.load(prototypes,allow_pickle=False) as archive:
        kit={key:archive[key] for key in archive.files}
    start=time.perf_counter()
    m=Model()
    if open_coast:
        from coast import load_coast,region,hinterland,coast_bounds,save_region,strand
        data=load_coast(dest.parent)
        m.revision=4
        region(m,data)
        strand(m,data)
        hinterland(m,dest.parent)
        from thresholds import stores
        stores(m,data)
        barriers=coast_bounds(dest.parent)
        from reaches import landmarks
        landmarks(m,kit,barriers)
        from customs import customs
        customs(m,dest.parent,barriers,data)
        from vestiges import traces
        traces(m,barriers,haven,data)
        from palfrey import horse
        horse(m)
        from ravens import covey
        covey(m)
        from oldroad import oldroad
        oldroad(m,data)
        from smoke import ambient,veil,trails
        ambient(m)
        veil(m)
        trails(m)
        save_region(dest.parent,data,barriers)
    draw_sky(m)
    a=Heath()
    a.mesh(m)
    a.heath(m,kit)
    headlands(m)
    broken_paving(m)
    high_court(m)
    flanks(m,kit)
    arcades(m,kit)
    roadside_trees(m,kit)
    print('Highland ready',round(time.perf_counter()-start,2),flush=True)
    votives(m,haven)
    crypt(m,haven)
    print('Cathedral ready',round(time.perf_counter()-start,2),flush=True)
    effects(m)
    for i,role in enumerate(('exile','regent','warden','warden','vigil','warden','warden','warden','friar','smith')):
        if open_coast:continue
        build_suit(m,role,i)
    if open_coast:bind_regalia(m,dest.parent)
    dest.parent.mkdir(parents=True,exist_ok=True)
    m.write(dest,choir_layers(haven,dest.parent) if open_coast else ())
    print(str(dest),dest.stat().st_size,'bytes',round(time.perf_counter()-start,2),'s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--haven',type=Path,default=Path('haven'))
    p.add_argument('--grape',type=Path,required=True)
    p.add_argument('--coast',action='store_true')
    args=p.parse_args()
    bake(args.dest,args.haven,args.grape,args.coast)

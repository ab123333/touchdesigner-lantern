"""Build from an empty metre grid with Grape's native field, grading and erosion APIs.
Run via scripts/grapy_dev.py run -- <this file> <output directory>.
"""
import sys
import json
from pathlib import Path
import numpy as np
import grape as g
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'touchdesigner/storybook/sump'))
from marches import *

t=g.kits.terrain
dim=COAST_SIZE//COAST_STEP+1
east=COAST_ORIGIN[0]+COAST_STEP*np.arange(dim)
north=COAST_ORIGIN[2]+COAST_STEP*np.arange(dim)
x,z=np.meshgrid(east,north)
size=[float(COAST_SIZE)]*2
origin=list(COAST_ORIGIN)

def data(field):
    return field.image.squeeze().astype('f',copy=True)

def make(h):
    return g.makeHeightFieldFromArray(np.asarray(h,dtype='f',order='C'),sizeMeters=size,origin=origin)

def noise(seed,amp,span,octaves):
    n=g.generateHeightField(g.HeightFieldNoiseOptions(width=dim,height=dim,sizeMeters=size,origin=origin,
        seed=seed,wavelengthMeters=span,amplitudeMeters=amp,octaves=octaves,gain=.48))
    return data(n.elevation)

def step(d):
    t=np.clip(d,0.,1.)
    return t*t*(3.-2.*t)

def seed_field():
    rng=noise(3663,1.,230.,5)
    grit=noise(736,1.,56.,4)
    wet=noise(3947,1.,123.,3)
    rng/=rng.std()
    grit/=grit.std()
    wet/=wet.std()
    def dome(u,v,w,d):
        return np.exp(-((x-u)/w)**2-((z-v)/d)**2)
    # A glacial cirque east, a set of salt flats west, and the saddle between.
    h=(53.+3.35*rng+1.26*grit+3.01*np.sin(x*.013+z*.018)
       +35.*dome(-38.,-747.,252.,153.)-31.*dome(221.,-722.,143.,121.)
       +34.*dome(-117.,-808.,82.,98.)+19.*dome(-317.,-667.,78.,117.)
       -53.*dome(-289.,-292.,204.,162.)-21.*dome(-405.,-421.,97.,199.)
       -14.*dome(-120.,-414.,112.,128.)+18.*dome(-385.,-213.,73.,88.)
       +26.*dome(-321.,-19.,169.,139.)+18.*dome(-129.,-81.,135.,130.)
       +26.*dome(90.,-42.,171.,235.)+40.*dome(342.,-217.,153.,165.)
       +36.*dome(360.,-115.,128.,118.)+14.*dome(222.,-322.,146.,139.)
       +15.*dome(275.,-584.,108.,119.)-33.*dome(442.,-548.,71.,197.)
       +10.*dome(74.,-511.,85.,134.)-14.*dome(-6.,-407.,89.,121.))
    # Coastal cliffs and an asymmetric massif with two eroded shoulders.
    crags=np.clip((np.abs(x)-324.)/108.,0.,1.)+dome(237.,-165.,78.,108.)+dome(-325.,-72.,97.,67.)
    h+=crags*(9.*rng+3.2*grit+19.*dome(436.,-220.,92.,176.))
    d=(abs(x/532.)**3.7+abs((z+320.)/561.)**3.7)**(1./3.7)
    sea=step((d+.039*wet+.018*grit-.855)/.19)
    h=h*(1.-sea)+(3.+1.86*grit)*sea
    h=np.minimum(h,8.+1.45*np.minimum(575.-abs(x),575.-abs(z+320.)))
    # The pass is a flooded fault, cut into this coast, not a sealed arena.
    cut=step((np.maximum(z-16.,0.)+9.*wet)/89.)*step((213.-np.abs(x)+18.*rng)/85.)
    h=h*(1.-cut)+cut*(5.+2.7*grit)
    # Grape thermally relaxes the broken basalt before the old roads are graded.
    result=t.thermalErode(make(np.maximum(h,-9.)),t.ThermalErosionOptions(
        maximumIterations=13,reposeAngleRadians=.61,transportFraction=.36))
    return result.terrain,grit,wet,dict(iterations=result.iterations,converged=result.converged)

def grade_result(source,**kwargs):
    result=t.gradeTerrain(source,**kwargs)
    if not result.accepted or result.diagnosticCount or result.terrain is None:
        print('grading diagnostics',result.accepted,result.diagnosticCount,flush=True)
        for d in result.diagnostics[:12]:
            print(d.code,d.constraintId,d.otherConstraintId,d.worldXZ,d.measured,d.limit,flush=True)
        raise RuntimeError('unresolved land conflict')
    print('graded m2',round(result.affectedAreaSquareMeters),'cut',round(result.cutCubicMeters),
          'fill',round(result.fillCubicMeters),flush=True)
    return result.terrain

def engineered(source):
    ways=[];basements=[]
    for i,(name,width,road) in enumerate(COAST_ROADS):
        # Flatten the arms of shared junctions before submitting hard constraints.
        # Neighbouring profiles agree exactly at common grade points.
        line=[]
        for j,p in enumerate(road):
            shared=p in (LONG_FORK,SHELF,GAP_W,GAP_E,SUMMIT,OVERLOOK,MILL,QUARRY,ARMILLARY,FORD,RELAY,BEARINGS,TUMULUS,VESPERS,LIGHTHOUSE)
            def throat(q):
                d=math.dist(p[::2],q[::2])
                u=min(11.5/d,.38)
                return (p[0]+u*(q[0]-p[0]),p[1],p[2]+u*(q[2]-p[2]))
            if shared and j>0 and road[j-1][1]!=p[1]:line.append(throat(road[j-1]))
            line.append(p)
            if shared and j+1<len(road) and road[j+1][1]!=p[1]:line.append(throat(road[j+1]))
        ways.append(t.RoadCorridorConstraint(id='path_'+name,centerline=line,halfWidthMeters=width+1.,
                     transitionMeters=22.+width*2.,maximumLongitudinalGrade=.47,priority=50-i))
    for name,(u,y,v),a,b,s in HEARTH_PADS:
        basements.append(t.PlatformConstraint(id='pad_'+name,footprint=[(u-a,v-b),(u+a,v-b),(u+a,v+b),(u-a,v+b)],
                       planeOrigin=[u,y,v],transitionMeters=s,priority=100))
    source=grade_result(source,roads=ways)
    return grade_result(source,platforms=basements)

def distance_fields():
    road=np.full_like(x,99.,dtype='f')
    pad=np.full_like(x,99.,dtype='f')
    for name,width,line in COAST_ROADS:
        for (u,_,v),(r,_,s) in zip(line,line[1:]):
            sl=np.s_[np.searchsorted(north,min(v,s)-42.):np.searchsorted(north,max(v,s)+42.),
                     np.searchsorted(east,min(u,r)-42.):np.searchsorted(east,max(u,r)+42.)]
            dx=x[sl]-u;dz=z[sl]-v
            a=r-u;b=s-v
            f=np.clip((dx*a+dz*b)/(a*a+b*b),0.,1.)
            road[sl]=np.minimum(road[sl],np.hypot(dx-f*a,dz-f*b)-.52*width)
    for name,(u,h,v),a,b,s in HEARTH_PADS:
        pad=np.minimum(pad,np.maximum(abs(x-u)-a,abs(z-v)-b))
    return road,pad

def generate(dest):
    dest.mkdir(parents=True,exist_ok=True)
    source,grit,wet,stats=seed_field()
    surface=engineered(source)
    h=data(surface.elevation)
    road,pad=distance_fields()
    # The fine pass mesh occupies this exact rectangular opening in the coarse grid.
    # Banks meet it at the south, west and east. No height samples are duplicated.
    # Stabilise cuts at junctions. Pin the entire road and pad surfaces plus
    # their shoulders, while relaxing sharp changes in Grape's transition bands.
    fix=step(np.minimum(road-1.3,pad-.8)/5.)
    raw=h.copy()
    for iteration in range(19):
        mid=(np.roll(h,1,0)+np.roll(h,-1,0)+np.roll(h,1,1)+np.roll(h,-1,1))*.25
        h=raw+(mid-raw)*fix
    # Keep the two headlands substantial until they meet the sea. Protect every
    # approach that crosses the fault, including the two west/east high roads.
    finger=step((z+6.-.38*abs(x)+.73*grit)/17.)*step((92.-np.abs(x)+4.*wet)/27.)
    inlet=step((z-82.+3.*wet)/37.)*step((207.-abs(x)+4.*wet)/110.)
    rift=np.maximum(finger,inlet)*step(np.minimum(road-4.,pad-1.)/12.)
    h=h*(1.-rift)+np.minimum(5.+1.24*grit,h)*rift
    # A narrow seaward edge outside the island remains below the tide line.
    surface=make(h)
    analysis=t.analyzeTerrain(surface,t.TerrainAnalysisOptions(scalesMeters=[0.,4.]))
    slope=data(analysis.scales[0].slopeRadians)
    drainage=t.analyzeDrainage(surface)
    catch=data(drainage.contributingArea)
    moisture=np.clip(.36+.11*wet+.077*np.log1p(catch/8.)-.0023*(h-46.)-.29*slope,.05,.99)
    mask=(np.abs(x)>80.)|(z< -24.)|(z>228.)
    eligible=(h>15.4)&mask
    # Verify road centrelines and shore. Kept separate from any renderer code.
    stats.update(min_m=round(float(h.min()),3),max_m=round(float(h.max()),3),dry_m2=int(eligible.sum())*4,
        gentle_m2=int((eligible&(slope<.50)).sum())*4,area_m2=COAST_SIZE**2,
        road_m=sum(field_road_lengths().values()),alignments=len(COAST_ROADS),pads=len(HEARTH_PADS))
    print(stats,flush=True)
    assert np.isfinite(h).all() and stats['gentle_m2']>480000
    np.savez_compressed(dest/'Coast.npz',height=h.astype('<f4'),road=road.astype('<f2'),slab=pad.astype('<f2'),
                         slope=slope.astype('<f2'),wet=moisture.astype('<f2'),grit=grit.astype('<f2'))
    (dest/'Coast.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':generate(Path(sys.argv[1]))

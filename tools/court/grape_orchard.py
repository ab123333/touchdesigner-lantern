"""Generate only new grass families and wind-pruned trees, using native Grape.
No baked landscape inputs beyond the authored numeric survey from grape_coast.
"""
import math
import json
import numpy as np
import sys
from pathlib import Path
import grape as g
from grape_authoring.communities import CommunitySpecies,CommunityPatch,planCommunities,planWoodland
from grape_authoring.vegetation_style import vegetationStyle
sys.path.insert(0,str(Path(__file__).resolve().parent))
from survey import sample,COAST_ORIGIN

def polygon(x,z,a,b):
    q=g.PolygonWithHoles()
    q.outer=[(x-a,z-b),(x+a,z-b),(x+a,z+b),(x-a,z+b)]
    return q

def families(kit):
    # 12 independent, 16 m square surveys per habitat. Keep parent IDs to cull
    # whole families at the final road and shoreline boundaries.
    types=[
        CommunitySpecies('reed',(.244,.228),.55,.17,(.103,.165,.045),(.268,.245,.06),
            layer='ground',growth_form='sedge',moisture_optimum=.75,floor_affinity=(.89,.61,.71)),
        CommunitySpecies('bent',(.253,.223),.38,.18,(.17,.163,.044),(.43,.292,.095),
            layer='ground',growth_form='grass',moisture_optimum=.35,floor_affinity=(.61,.7,.99)),
        CommunitySpecies('rust',(.241,.252),.43,.185,(.107,.155,.058),(.458,.161,.05),
            layer='ground',growth_form='grass',moisture_optimum=.46,floor_affinity=(.61,.8,.93))]
    n=0;m=0
    records=[]
    for j in range(3):
        for i in range(8):
            k=i+8*j
            rng=np.random.default_rng(8653+493*k)
            x,z=rng.uniform(0.,16.,(2,4707))
            keep=rng.random(len(x))<.82+.237*np.sin(x*1.17+1.14*z)+.15*np.cos(z*2.48)
            sites=np.column_stack((x[keep],x[keep]*0.,z[keep]))
            probs=[(.81,.16,.03),(.17,.68,.15),(.06,.24,.7)][j]
            patch=CommunityPatch('turf',polygon(8.,8.,8.,8.),layer='ground',target_coverage=.84,
                season_progress=(.54,.84,.9)[j],correlation_m=3.66,individual_variation=.146,
                species_weights=tuple((sp.key,p) for sp,p in zip(types,probs)))
            plan=planCommunities(types,[patch],candidate_sites={'turf':sites},seed=151+j*494+i,
                                cell_size_m=.398,layout_only=True,wind_xz=(.34,.27))
            plan.requireDensity()
            plants=plan.plants
            parent=np.array([p.mother_index for p in plants],dtype='i')
            assert np.all(parent[parent]==parent)
            mothers=int((parent==np.arange(len(plants))).sum())
            assert 20<mothers<len(plants)
            values=np.array([[p.position[0],p.position[2],p.scale[1],*p.foliage_rgb,
                              ('reed','bent','rust').index(p.species),p.mother_index] for p in plants],dtype='f')
            kit['family%d'%k]=values
            n+=len(plants)
            m+=mothers
            records.append([k,len(plants),mothers])
    print(n,'individuals',m,'mothers',flush=True)
    return records

def wood(kit):
    props=g.kits.props
    for i in range(9):
        fan=i//3
        opts=props.TreeStructureOptions(height=(12.1,9.68,14.87)[fan],trunk_radius=(.43,.57,.47)[fan],
            crown_radius=(4.79,4.7,2.98)[fan],crown_start=(.31,.42,.24)[fan],
            leaders=2 if i%3 else 1,primary_count=(10,8,11)[fan],lateral_count=2,twig_count=1,
            root_count=5,root_forks=1,primary_arch=.19,branch_variation=.261,asymmetry=.179,
            trunk_lean=(.129,.073,.043)[fan],leaf_sites_per_twig=2,
            crown_profile=[[.81,.98,.85,.72,.21],[.46,.81,1.,.85,.39],[1.,.85,.68,.33,.13]][fan])
        sk=props.growTreeStructure(seed=5329+i*891,options=opts)
        stations=sk.stations
        # Sample attachment topology before reducing straight segments. No cards.
        kit['limb%d'%i]=np.array([[*s.position,s.radius,s.parent,s.order] for s in stations],dtype='f')
        kit['tip%d'%i]=np.array([stations[s.station].position for s in sk.leaf_sites],dtype='f')
        assert len(sk.leaf_sites)>6

def woods(kit,coast):
    # Shelter in the lee of ridges. Avoid the sight lines at the overlook,
    # shrine fronts, alternative approaches and the western salt flat.
    catalog=[CommunitySpecies(k,(r,r*.94),h,spacing,summer,autumn,layer='canopy',
                              stem_radius_m=.39,moisture_optimum=wet) for k,r,h,spacing,summer,autumn,wet in [
        ('silver',4.1,12.,4.2,(.151,.211,.083),(.397,.272,.054),.68),
        ('bronze',4.,10.,4.4,(.113,.151,.052),(.46,.116,.039),.49),
        ('spire',3.,14.,3.6,(.056,.081,.042),(.074,.10,.066),.39)]]
    islands=((-79,-693,43,38),(59,-626,41,42),(-227,-612,62,39),(-177,-731,74,32),
        (154,-681,53,38),(-329,-578,38,62),(-287,-524,47,30),(-147,-527,63,59),
        (117,-509,43,67),(300,-581,73,44),(338,-483,42,61),(236,-501,42,38),
        (-5,-462,48,27),(84,-339,35,66),(-62,-315,56,41),(-134,-372,62,28),
        (-338,-228,51,59),(-426,-391,44,52),(-387,-168,58,74),(-229,-165,73,40),
        (-145,-62,46,59),(220,-218,69,56),(122,-123,46,71),(422,-335,58,72),
        (353,-136,64,53),(227,2,63,62),(346,7,79,52),(-334,50,72,47),
        (-408,-34,50,63),(-47,-159,39,53),(413,-653,30,56),(82,-800,39,34))
    out=[];mothers=0
    for j,(u,v,a,b) in enumerate(islands):
        rng=np.random.default_rng(34432+j*31)
        x,z=rng.uniform(-1.,1.,(2,int(a*b/.98)))
        test=x*x+z*z<.89+.17*np.sin(x*5.+6.*z)
        x=u+a*x[test];z=v+b*z[test]
        y=sample(coast['height'],x,z)
        ok=(y>16.)&(sample(coast['slope'],x,z)<.554)&(sample(coast['road'],x,z)>3.2)&(sample(coast['slab'],x,z)>1.25)
        ok&=(np.abs(x)>81.)|(z< -25.)
        if ok.sum()<24:continue
        sites=np.column_stack((x[ok],y[ok],z[ok]))
        group=planWoodland(catalog,polygon(u,v,a,b),season_progress=.83,layout_only=True,
            cell_size_m=3.79,seed=991+j*837,candidate_sites={'canopy':sites},wind_xz=(.267,.14))
        group.requireDensity()
        for i,p in enumerate(group.plants):
            if p.mother_index is None or p.mother_index==i:mothers+=1
            k=['silver','bronze','spire'].index(p.species)*3+int(rng.integers(3))
            out.append([*p.position,float(np.clip(p.scale[1],.63,1.3)),rng.random()*math.tau,
                        k,*p.foliage_rgb,j,i,-1 if p.mother_index is None else p.mother_index])
    print('woodland',len(out),'tree sites',mothers,'founders',flush=True)
    kit['trees']=np.array(out,dtype='f')
    assert len(out)>300
    return dict(groves=len(islands),trees=len(out),founders=mothers)

def run(dest):
    kit={}
    with np.load(dest/'Coast.npz') as src:
        coast={k:src[k].astype('f') for k in src.files}
    with vegetationStyle(False):
        wood(kit)
        report=woods(kit,coast)
        report['patches']=families(kit)
    np.savez_compressed(dest/'Orchard.npz',**kit)
    (dest/'Orchard.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':run(Path(sys.argv[1]))

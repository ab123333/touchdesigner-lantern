"""Cook Grape prototypes, real arches, habitat colonies and distant relief for Cairn.

From the Grape worktree run python scripts/grapy_dev.py run -- <this file> <output.npz>.
The result is plain numeric data without a dependency on Grape in the installed game.
"""
from pathlib import Path
import sys
import json
import numpy as np
import grape as g
from grape_authoring.communities import CommunitySpecies, CommunityPatch, planCommunities
from grape_authoring.ecology_shot import EcologyShot
from grape_authoring.rock_face import RockFace
from grape_authoring.vegetation_style import vegetationStyle
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'touchdesigner/storybook/sump'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from landscape import Heath, HIGHLAND_TREES
from highland import HIGHLAND_SEALS, HIGHLAND_GATES, HIGHLAND_CAMPS

catalog={}
stats={}


def ear_clip(face,coords):
    """Concave jamb and voussoir contours must not be filled across their opening."""
    if len(face)<=4:
        return [(face[0],u,v) for u,v in zip(face[1:],face[2:])]
    v=coords[face].astype('d')
    normal=np.cross(v,np.roll(v,-1,axis=0)).sum(0)
    q=np.delete(v,np.argmax(abs(normal)),axis=1)
    area=(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum()
    orient=1. if area>0. else -1.
    left=list(range(len(face)))
    result=[]
    def signed(i,j,k):
        a,b=q[j]-q[i];c,d=q[k]-q[i]
        return (a*d-b*c)*orient
    while len(left)>3:
        for u,j in enumerate(left):
            i=left[u-1];k=left[(u+1)%len(left)]
            if signed(i,j,k)<1.e-10:continue
            if any(min(signed(i,j,x),signed(j,k,x),signed(k,i,x))>=-1.e-11
                   for x in left if x not in (i,j,k)):continue
            result.append((face[i],face[j],face[k]))
            left.pop(u)
            break
        else:raise ValueError(('non-simple arch contour',len(face),left))
    result.append(tuple(face[t] for t in left))
    return result


def detail(prefix,d):
    p=np.asarray(d.pointPositions()).reshape(-1,3)
    keys={point:i for i,point in enumerate(d.pointOffsets())}
    faces=[]
    for prim in d.primOffsets():
        face=[keys[k] for k in d.primPoints(prim)]
        faces.extend(ear_clip(face,p))
    f=np.array(faces,dtype='i')
    assert len(f)>12 and np.isfinite(p).all() and f.min()>=0 and f.max()<len(p)
    if prefix.startswith('arcade'):
        xyz=p[f]
        cross=(xyz[:,:,0].min(1)<0)&(xyz[:,:,0].max(1)>0)
        assert np.all(xyz[cross,:,1].min(1)>1.0),prefix
    catalog[prefix+'_p']=p.astype('f')
    catalog[prefix+'_f']=f
    stats[prefix]=dict(vertices=len(p),triangles=len(f),
                       bounds=np.round([p.min(0),p.max(0)],3).tolist())
    print(prefix,stats[prefix],flush=True)


def rock_assets():
    rocks=g.kits.rocks
    for i in range(9):
        opts=rocks.RockOptions()
        opts.seed=2407+i*127
        opts.edge_length=.255 if i<4 else .165
        opts.weather.erosion_depth=.072 if i%3 else .043
        opts.layer_strength=.372
        opts.layer_normal=np.array([.12*np.cos(i),1.,.15*np.sin(i)])
        opts.moss.coverage=.29
        opts.soil.thickness=.013
        opts.grain_relief=.016
        opts.max_points=1600 if i<4 else 4800
        height=1.25+.29*np.cos(i*2.41)
        d=rocks.generateRock(np.zeros(3),np.array([2.5,height,1.7+.3*np.sin(i)]),opts)
        detail('tor%d'%i,d)
    # Crest and dipping toe run along the sides of the gorge, never across the deck.
    for i,sign in enumerate((-1.,1.)):
        x,z=np.meshgrid(np.linspace(71.,149.,78)*sign,np.linspace(-36.,245.,287))
        ridge=(119.+10.*np.sin(z*.057)+5.23*np.sin(.142*z))
        crest=np.column_stack((ridge[:,0]*sign,z[:,0]))[::13].copy()
        cap=79.+np.sin(z*.044)*10.+3.13*np.cos(z*.162)
        h=cap-np.clip(ridge-np.abs(x),0.,52.)*1.45-np.maximum(np.abs(x)-ridge,0.)*.33
        review=EcologyShot({'rock_face'})
        area=RockFace(width_m=47.,spacing_m=14.,relief_m=12.,side=int(sign))
        data=review.rock_face(area,x,z,h,crest,seed=i+395,crest_heights=cap[::13,0])
        stats['face%d'%i]=review.report()
        catalog['crag%d'%i]=np.stack([x,data['elevation'],z,data['gully'],data['spur'],data['joint'],data['talus']],2).astype('f')


def groves():
    props=g.kits.props
    for i in range(6):
        major=i<3
        options=props.TreeStructureOptions(height=8.78 if major else 7.97,crown_radius=3.21 if major else 2.96,
            trunk_radius=.467 if major else .393,crown_start=.347,trunk_lean=.058,root_count=8,
            leaders=2 if i%3 else 3,primary_count=20 if major else 13,primary_arch=.16,
            lateral_count=4 if major else 3,twig_count=3 if major else 2,
            leaf_sites_per_twig=2,asymmetry=.193,branch_variation=.264,crown_profile=[.46,.93,1.,.805,.283])
        skeleton=props.growTreeStructure(seed=1848+i*53,options=options)
        sites=skeleton.leaf_sites
        stations=skeleton.stations
        cloud=np.array([stations[leaf.station].position for leaf in sites],dtype='f').reshape(-1,3)
        wood=props.makeTreeStructureWood(skeleton,trunk_sides=9 if major else 6)
        assert len(cloud)>12
        detail('tree%d'%i,wood)
        catalog['buds%d'%i]=cloud
        stats['tree%d'%i].update(attachment_sites=len(sites),stations=len(stations))


def arcades():
    b=g.kits.buildings
    for i,(span,spring,rise,thick,width,high,ring) in enumerate((
            (8.47,5.71,4.61,2.36,12.1,11.58,.721),(4.13,3.1,2.19,1.16,7.18,6.44,.373),
            (2.283,1.041,1.671,.66,3.7,3.5,.192))):
        component=b.buildArchOpening(b.ArchOpeningOptions(width=span,spring_height=spring,rise=rise,depth=thick,
             wall_width=width,wall_height=high,ring_width=ring,segments=27))
        detail('arcade%d'%i,component.geometry)


def colony():
    field=Heath()
    rng=np.random.default_rng(16218)
    rows,cols=np.where(field.fertile)
    x=field.x[rows,cols]+rng.uniform(-.135,.135,len(rows))
    z=field.z[rows,cols]+rng.uniform(-.135,.135,len(rows))
    y=field.sample(x,z,field.h)
    shade=np.zeros(len(x))
    for u,v,r in HIGHLAND_TREES:
        shade=np.maximum(shade,np.exp(-((x-u)**2+(z-v)**2)/((r*3.17)**2)))
    wet=.5+.35*np.cos(z*.213+x*.129)-.003*(y-64.)
    allow=field.patch[rows,cols]*1.38+.12*wet-.18*shade
    keep=(rng.random(len(x))<allow)&(shade<.941)
    for u,v,az,w,h in HIGHLAND_GATES:
        keep&=(np.abs(x-u)>w+4.)|(np.abs(z-v)>2.3)
    sites=np.column_stack((x[keep],y[keep],z[keep]))
    region=g.PolygonWithHoles()
    region.outer=[(-70.,-19.),(70.,-19.),(70.,221.),(-70.,221.)]
    palette=[
        CommunitySpecies('straw',(.25,.236),.415,.189,(.144,.136,.038),(.397,.281,.088),
                         layer='ground',growth_form='grass',floor_affinity=(.29,.56,.99)),
        CommunitySpecies('sedge',(.296,.24),.479,.205,(.104,.175,.061),(.228,.228,.086),
                         layer='ground',growth_form='sedge',floor_affinity=(.87,.54,.5))]
    patch=CommunityPatch('pass',region,layer='ground',target_coverage=.79,season_progress=.932,
                         correlation_m=5.81,individual_variation=.17,species_weights=(('straw',.745),('sedge',.255)))
    plan=planCommunities(palette,[patch],candidate_sites={'pass':sites},seed=896,cell_size_m=.423,
                         layout_only=True,wind_xz=(.43,.16))
    plan.requireDensity()
    p=plan.plants
    root=np.array([plant.mother_index for plant in p],dtype='i')
    assert np.array_equal(root[root],root)
    mothers=np.where(root==np.arange(len(p)))[0]
    assert 300<len(mothers)<len(p)
    catalog['grass']=np.array([[*plant.position,*plant.scale,*plant.foliage_rgb,plant.species=='sedge'] for plant in p],dtype='f')
    catalog['mother']=root
    stats['ground']=dict(eligible=int(field.fertile.sum()),habitat_area_m2=float(field.fertile.sum())*.16,
                         candidates=len(sites),mothers=len(mothers),children=len(p)-len(mothers),
                         coverage=[str(r) for r in plan.coverage])
    print('grass',stats['ground'],flush=True)


def create(out):
    out.parent.mkdir(parents=True,exist_ok=True)
    with vegetationStyle(False):
        arcades()
        rock_assets()
        groves()
        colony()
    np.savez_compressed(out,**catalog)
    out.with_suffix('.json').write_text(json.dumps(stats,indent=2,default=str),encoding='utf8')
    print('Grape court written',out)


if __name__=='__main__':create(Path(sys.argv[1]))

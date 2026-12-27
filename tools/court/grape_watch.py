"""Grape generator for the salt customs and sea cliffs.
Reads the five publisher screenshots through the reference APIs. Only statistical
measurements are retained. No depth field, mask, image or sample mesh is shipped.
"""
from pathlib import Path
import os
import sys
import json
import argparse
import math
from screen_read import measure,np,g
from grape_court import catalog,detail,stats
from marches import CAUSEWAY
from grape_authoring.rock_face import RockFace

def summarize(data):
    c=data['views']
    mist,fort,cliff,rays,leaves=[c[str(j)] for j in (7,4,1,0,3)]
    def structure(frame,i):return frame['features'][i]
    def tier(frame,i):return frame['bands'][i]
    def density(frame,i):return structure(frame,i)['edges']
    front=structure(fort,0)
    far=structure(fort,2)
    post=structure(fort,1)
    vertical=far['width_depth_height'][2]/far['width_depth_height'][0]
    thin=post['width_depth_height'][0]/post['width_depth_height'][2]
    d=front['inverse']
    aperture=float(np.clip(.72+d[2]-d[1],.72,.91))
    openings=int(np.clip(round(6+40*density(fort,1)),8,14))
    # Relative depth differs by panel. Never convert it to metres by itself.
    separation=tier(mist,2)['inverse']-tier(mist,1)['inverse']
    layering=tier(cliff,2)['inverse']-tier(cliff,0)['inverse']
    stone=structure(cliff,1)
    return dict(bays=openings,crown=round(vertical*(1.82+density(fort,2)),3),
         ribs=round(thin*(1.+density(fort,1)),3),clear_width=round(13.14*aperture,4),
         reveal=round(3.25+3.2*min(.43,d[2]-d[0]),3),vault_k=round(.67+1.42*density(fort,0),4),
         weather=round(.041+.46*stone['variation'],4),tilt=round(2.1+11.2*density(cliff,0),3),
         cliff_aspect=round(stone['width_depth_height'][2]/stone['width_depth_height'][0],4),
         swell=round(16.+layering*23.,3),low_fog=round(.021+.064*separation,5),
         falloff=round(.039+.051*tier(mist,1)['inverse'],5),tree_band=round(float(tier(leaves,1)['coverage'][1]),5),
         cloud=tier(fort,0)['rgb'],dusk=tier(mist,1)['rgb'],charcoal=tier(cliff,2)['rgb'],
         light=tier(rays,0)['rgb'],amber=tier(leaves,1)['rgb'],spray=round(4.84+12.*density(leaves,1),3))

def frame(kit):
    b=g.kits.buildings
    # The horse must pass under full cover even on the high side of the slope.
    span=kit['clear_width']
    portal=(
        (span,10.23,span*.5*kit['vault_k'],kit['reveal'],18.42,22.26,1.04),
        (3.18,4.42,2.27,1.08,4.815,7.45,.365),
        (6.81,5.89,3.87,1.85,10.71,10.5,.687))
    for k,(width,spring,rise,depth,w,h,r) in enumerate(portal):
        opts=b.ArchOpeningOptions(width=width,spring_height=spring,rise=rise,depth=depth,wall_width=w,wall_height=h,
              ring_width=r,segments=kit['bays']*3+1)
        detail('arcade'+str(k+3),b.buildArchOpening(opts).geometry)
    catalog['portals']=np.array(portal,'f')

def tiers(kit):
    # A broken rotunda with a slight taper, not the turret outline from the
    # source frame. Three-dimensional voussoirs are placed radially around it.
    n=kit['bays']
    height=kit['crown']*10.2
    d=g.Detail()
    def lathe(profile,n):
        points=[];faces=[]
        for layer,(y,r) in enumerate(profile):
            for i in range(n):
                a=math.tau*i/n
                points.append((r*math.sin(a),y,r*math.cos(a)))
                if layer:
                    lo=(layer-1)*n
                    k=lo+i;j=lo+(i+1)%n
                    faces.append((k,j,j+n,k+n))
        d.appendIndexedPolygons(points,faces)
    lathe([(-8.,6.65),(1.45,6.65),(2.56,6.25),(.306*height,6.1),(.32*height,6.37),
           (.341*height,6.34),(.349*height,5.99),(.721*height,5.72),
           (.734*height,6.13),(.75*height,6.27),(.77*height,6.18),(.785*height,5.82),
           (.917*height,5.81),(.958*height,6.23),(.981*height,6.66),(height,6.74),(height,.0+4.46),
           (.891*height,4.46)],n*3)
    # A different battered buttress at each break in the parapet.
    rr=kit['ribs']
    for i in range(n):
        a=math.tau*i/n
        t=np.array([math.cos(a),0.,-math.sin(a)])
        radial=np.array([math.sin(a),.0,math.cos(a)])
        hh=height*(.782+.034*math.cos(a*2.))
        points=[]
        for y,r,w,deep in ((-6,6.2,rr*4.21,2.53),(3.,6.2,rr*4.16,2.21),(6.,6.04,rr*3.51,1.39),
                           (.59*hh,5.91,rr*2.84,1.07),(.87*hh,5.78,rr*2.15,1.03),(hh,5.81,.176,.61)):
            points.extend([tuple(radial*(r+v)+t*(k*w)+[0.,y,0.]) for k,v in ((-1,-.6),(1,-.6),(1,deep),(-1,deep))])
        faces=[]
        for j in range(5):
            for k in range(4):
                b=j*4+k;q=j*4+(k+1)%4
                faces.append([b,q,q+4,b+4])
        faces.append([20,21,22,23])
        d.appendIndexedPolygons(points,faces)
    detail('saltDrum',d)
    catalog['drum_size']=np.array([height,n],dtype='f')
    # Set broad stair treads and overlapping bedding over exactly the collidable grade.
    for j,(a,b,w) in enumerate(CAUSEWAY):
        d=g.Detail()
        count=math.ceil(max(math.dist(a,b)/.719,abs(a[1]-b[1])/.202))
        for k in range(count):
            p=(k+.5)/count
            x,y,z=[v+p*(q-v) for v,q in zip(a,b)]
            length=math.dist(a[::2],b[::2])/count
            deep=.828+.23*math.sin(k*1.71)
            size=(2*w,deep,length+.032) if a[0]==b[0] else (length+.032,deep,2*w)
            d.addBox((x,y-deep*.5,z),size)
        detail('flight%d'%j,d)

def scree(kit):
    rocks=g.kits.rocks
    for j in range(6):
        param=rocks.RockOptions()
        param.seed=31153+j*29
        param.edge_length=.257 if j>=3 else .217
        param.weather.erosion_depth=kit['weather']*1.293
        param.weather.shape_amplitude=.177
        param.weather.shape_scale=1.376
        param.weather.chip_count=19
        param.weather.chip_depth=.083
        param.weather.crack_depth=.053
        param.weather.crack_width=.037
        param.layer_strength=.619
        param.layer_normal=np.array([.041*(j-3),1.,-.112])
        param.grain_relief=.021
        param.max_points=14500
        axis=kit['cliff_aspect'] if j>=3 else (.643-.094*j)
        d=rocks.generateRock(np.zeros(3),np.array([2.24,2.18*axis,1.76]),param)
        # Change the fault direction and clip the bed in four independent
        # oblique planes. A continuous radial map keeps the shared face edges watertight.
        points=np.asarray(d.pointPositions()).reshape(-1,3)
        hull=points/np.array([1.12,1.09*axis,.88])
        x,y,z=hull.T
        shape=(np.abs(hull)**(3.61+.91*math.sin(j))).sum(1)**(1./(3.61+.91*math.sin(j)))
        offset=j*.945
        shape=np.maximum.reduce((shape,(x*.61+y*.78+z*.097)/(.861+.146*math.sin(j)),
            (-x*.41+y*.48+z*.86)/(1.102+.154*math.cos(offset)),
            (x*.18+y*.746-z*.571)/(.854+.13*math.cos(j)),
            (-x*.77+y*.09-z*.44)/(.936+.128*math.sin(j))))
        carved=points/(np.maximum(shape,.411)[:,None]**.82)
        x,y,z=carved.T
        y+=axis*(.089*np.sin(2.3*x-.621*z+offset)+.033*np.cos(8.*z+offset))
        t=y/axis+.121*z+offset
        split=.036*np.tanh(5.13*np.sin(t*8.73))+.031*np.sin(t*23.+1.34*x)
        x+=((j-2)*.068*y+.164*np.cos(z*2.5+offset)+split)
        z+=(-.112*y+.08*np.sin(4.3*x+offset)-.63*split)
        # Export the imported mesh topology with its new vertices. No photograph
        # or image-based displacement enters the position buffer.
        key='talus%d'%j
        detail(key,d)
        catalog[key+'_p']=carved.astype('f')
        stats[key]['bounds']=np.round([carved.min(0),carved.max(0)],3).tolist()
    # New bedrock fields use only the measured average layer contrast and depth separation.
    # The geology is sampled in local cross-section metres, with its own wholly new ridgeline.
    for j in range(3):
        x,z=np.meshgrid(np.linspace(-45.,47.,71),np.linspace(-112.,112.,149))
        sp=5.9*np.sin(z*.041+1.1*j)+4.72*np.cos(z*.088-j*.45)
        rise=(1.-abs(z/112.)**2.73)*np.exp(-np.abs((x-sp)/np.where(x<sp,17.,25.))**1.86)
        h=rise*(37.+kit['swell']*(.58+.38*np.sin(.063*z+2.4*j)))
        crest=np.column_stack((sp[:,0],z[:,0]))[::8]
        peaks=np.max(h,axis=1)[::8]
        face=RockFace(width_m=32.+kit['swell']*.4,spacing_m=kit['swell']*.59,
                      relief_m=kit['swell']*.39,side=(-1 if j%2 else 1))
        fields=face.shape(x,z,h,crest,seed=33917+j*6,crest_heights=peaks)
        v=fields['elevation']
        # Give adjacent headlands an eroded saddle between buttresses. A second
        # system of bedding lines cuts across the primary direction of erosion.
        power=(.67+.171*np.sin(.11*z+.036*x+j)+.092*np.cos(z*.187-.093*x+2*j)
               +.147*np.sin(z*.041+x*.164+1.3*j)+.04*np.cos(.57*z+.42*x))
        crown=np.clip(v/22.,.0,1.)
        v=v*power+1.4*crown*np.sin(x*.43+z*.36+j)
        dip=.148*x+.041*z+1.246*np.cos(.17*z+j)
        y=v+dip
        v+=crown*(1.172*np.tanh(4.*np.sin(.799*y))-.71*np.sin(.799*y)+.131*fields['talus'])
        x=x+np.sin(.082*z+j)*v*.197+.116*v
        z=z+np.sin(.124*x-j)*v*.132-.067*v
        v-=np.clip((abs(z)-94.)*.097,0.,1.)*18.+np.clip((abs(x)-34.)*.12,.0,1.)*13.
        catalog['bed%d'%j]=np.stack([x,v,z,fields['joint'],fields['gully'],fields['talus']],2).astype('f')
    # One crown type is re-grown here at its measured radius; the game's own
    # instance system and habitat distribution retain all other native species.
    p=g.kits.props
    sk=p.growTreeStructure(seed=97812,options=p.TreeStructureOptions(height=15.54,
        trunk_radius=.58,crown_radius=kit['spray']*(.9+.106*kit['tree_band']),crown_start=.414,trunk_lean=.07,
        root_count=8,leaders=3,primary_count=13,lateral_count=3,twig_count=1,
        leaf_sites_per_twig=2,branch_variation=.32,asymmetry=.22,primary_arch=.17,
        crown_profile=[.61,.82,1.,.841,.43]))
    catalog['limb0']=np.array([[*s.position,s.radius,s.parent,s.order] for s in sk.stations],dtype='f')
    catalog['tip0']=np.array([sk.stations[r.station].position for r in sk.leaf_sites],dtype='f')
    assert len(catalog['tip0'])>30

def make(dest,survey):
    kit=summarize(survey)
    catalog.clear();stats.clear()
    print('Dimensions from Grape survey',kit,flush=True)
    frame(kit);tiers(kit);scree(kit)
    for x in catalog.values():assert np.isfinite(x).all()
    (dest/'Salt.json').write_text(json.dumps(dict(parameters=kit,assets=stats),indent=2)+'\n',encoding='utf8')
    np.savez_compressed(dest/'Salt.npz',**catalog)
    print('Grape geometry',sum(v['triangles'] for v in stats.values()),'triangles in',len(stats),'assets',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--segment',action='store_true')
    p.add_argument('--reuse-measurements',action='store_true')
    args=p.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    take=(json.loads((args.dest/'Survey.json').read_text()) if args.reuse_measurements else measure(args))
    make(args.dest,take)

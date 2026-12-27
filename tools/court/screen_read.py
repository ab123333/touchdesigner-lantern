"""Measure scale and composition from supplied pictures inside Grape.
Neither a photograph nor a pixel, silhouette or depth map is exported with the game.
Run with grapy_dev.py, see GRAPE_COURT.md. Source images remain in a local work directory.
"""
from pathlib import Path
import sys
import os
import json
import hashlib
import argparse
if os.getenv('COURT_REFERENCE_LIBS'):
    sys.path.insert(0,os.environ['COURT_REFERENCE_LIBS'])
import numpy as np
from PIL import Image
import grape as g
from grape_authoring.reference_belts import ReferenceBeltGuide
from grape_authoring.reference_semantics import ReferenceSegmenter,SemanticRegions
from grape_authoring.reference_depth import ReferenceDepthEstimator
from screen_survey import VIEWS

CLASSES={'sky':'daylight sky, haze and luminous clouds',
         'wood':'forest canopy, autumn trees and branches',
         'rock':'a bare stone cliff or exposed rock outcrop',
         'wall':'masonry ramparts, ancient towers and stone bridge',
         'herb':'grass and low shrubs covering the ground',
         'actor':'foreground person, animal or equipment'}
# Occluders are explicitly excluded even if the optional classifier disagrees.
EXCLUDE={7:((204,202,388,335),),4:(),1:((124,36,189,145),),0:((21,187,165,289),(157,0,486,163)),
         3:((46,85,426,292),(340,0,451,106))}

def coarse_labels(j,u,v,d):
    # Author annotation fallback. Only named material zones, no outlines used as meshes.
    sky=(d<.136)&(v<.413)
    leaves=(v<.81)&(abs(u-.5)>.282)&(v>.18)
    wall=(v<.697)&~sky
    if j==3:leaves=(v<.81)
    if j==4:wall=(u>.274)|(v>.5);leaves=(u<.211)&(v>.23)
    if j==1:wall=(v<.384)&(u>.238)&(u<.618);leaves=(v<.628)&(v>.433)&(u<.476)
    if j==7:wall=(v<.49)&(v>.19);leaves=(v>.54)&(v<.74)
    if j==0:wall=(v<.655)&(v>.464);leaves=(v>.5)&(v<.72)&(u>.69)
    ids=np.full(u.shape,3,'B')
    ids[(v>.765)&(j==3)]=5
    ids[leaves]=2
    ids[wall]=4
    ids[sky]=1
    return SemanticRegions(ids,np.full_like(d,.55),CLASSES,.25)

def interpret(j,folder,depth,segment):
    path=folder/f'1245620-{j}-hd.jpg'
    if not path.is_file():path=folder/f'1245620-{j}.jpg'
    title,subjects=VIEWS[j]
    file_hash=hashlib.sha256(path.read_bytes()).hexdigest()
    raw=Image.open(path).convert('RGB')
    # Decimate by the actual sampler used in the native scene library, UV 0,0 at upper left.
    w,h=384,216
    v,u=np.mgrid[0:h,0:w]
    u,v=(u+.5)/w,(v+.5)/h
    xy=np.ascontiguousarray(np.stack([u,v],2).reshape(-1,2))
    frame=np.asarray(raw,'f')/255.
    color=g.sampleImage(frame,xy,g.WrapMode.Clamp).reshape(h,w,3)
    assert np.isfinite(color).all()
    out=folder/(path.stem+'-grape')
    out.mkdir(exist_ok=True)
    out=out/file_hash[:16]
    out.mkdir(exist_ok=True)
    cache=out/'inverse.npy'
    if not cache.exists():np.save(cache,depth.estimate(path))
    inv=np.load(cache,allow_pickle=False)
    d=g.sampleImage(np.ascontiguousarray(inv[:,:,None],dtype='f'),xy,g.WrapMode.Clamp).reshape(h,w)
    lo,hi=np.percentile(d,(1,99))
    d=np.clip((d-lo)/(hi-lo),0,1).astype('f')
    if segment:
        cache=out/'segments.npz'
        if cache.is_file():
            with np.load(cache,allow_pickle=False) as pack:
                regions=SemanticRegions(pack['labels'],pack['confidence'],CLASSES,.23)
        else:
            thumb=raw.resize((672,378),Image.Resampling.LANCZOS)
            prior=np.asarray(Image.fromarray(inv).resize(thumb.size,Image.Resampling.BILINEAR))
            regions=segment.segment(thumb,classes=CLASSES,relative_depth=prior,threshold=.23)
            np.savez_compressed(cache,labels=regions.labels,confidence=regions.confidence)
    else:regions=coarse_labels(j,u,v,d)
    covered,known=regions.coverage(tuple(CLASSES),(w,h))
    valid=(covered[:,:,5]<.1)
    for l,t,r,b in EXCLUDE[j]:valid&=~((600*u>l)&(600*u<r)&(337*v>t)&(337*v<b))
    # Register a three-tier survey with a near shoulder, main play space and distant skyline.
    # This is a *new* depth plan. We measure occupancy, never displace a grid from a photo.
    draft=8.+510.*(1.-v)**2.14+13.*(u-.49)**2
    guide=ReferenceBeltGuide.from_semantics(regions,tuple(CLASSES)[:5],d,draft,valid,radius=5)
    weights,influence,excess=guide.sample(xy,draft.ravel())
    weights=weights.reshape(h,w,5)
    influence=influence.reshape(h,w)
    usable=valid&(influence>.1)
    if not usable.any():raise RuntimeError(('no observed features',j))
    bands=[]
    for mask in (v<.34,(v>=.34)&(v<.67),v>=.67):
        ok=mask&valid
        importance=influence*ok
        rates=(weights*importance[...,None]).sum((0,1))/max(.0001,importance.sum())
        bands.append(dict(rgb=np.round(np.median(color[ok],0)*255).tolist(),inverse=round(float(np.median(d[ok])),4),
                          coverage=np.round(rates,4).tolist(),points=int(np.count_nonzero(importance))))
    boxes=[]
    lum=color@np.array((.21,.72,.07))
    grad=np.hypot(*np.gradient(lum))
    for name,(x0,y0,x1,y1),dims,yaw,tilt,occ in subjects:
        m=(u>x0/600.)&(u<x1/600.)&(v>y0/337.)&(v<y1/337.)&valid
        if m.sum()<25:raise ValueError(name)
        dv=np.percentile(d[m],[10,50,90])
        boxes.append(dict(width_depth_height=dims,yaw=yaw,inclination=tilt,inverse=np.round(dv,4).tolist(),
                        value=round(float(lum[m].mean()),5),edges=round(float(np.percentile(grad[m],83)),5),
                        variation=round(float(grad[m].std()),5),sample_size=int(m.sum())))
    result=dict(id=j,sha256=file_hash,resolution=list(raw.size),samples=int(valid.sum()),
                matched_sites=int(usable.sum()),bands=bands,features=boxes)
    print(j,raw.size,'matched',result['matched_sites'],'tiers',[b['inverse'] for b in bands],'edges',[b['edges'] for b in boxes],flush=True)
    return result

def measure(args):
    import torch
    torch.set_num_threads(6)
    args.dest.mkdir(parents=True,exist_ok=True)
    depth=ReferenceDepthEstimator(device='cpu',offline=True)
    segment=ReferenceSegmenter(device='cpu',offline=True) if args.segment else None
    samples={str(j):interpret(j,args.folder,depth,segment) for j in VIEWS}
    data=dict(application=1245620,depth='ReferenceDepthEstimator',
              regions='ReferenceSegmenter' if segment else 'author zones',guide='ReferenceBeltGuide',views=samples)
    (args.dest/'Survey.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    return data

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--segment',action='store_true')
    measure(parser.parse_args())

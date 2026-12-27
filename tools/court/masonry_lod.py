"""Bake three tessellations from each intact
Grape outcrop. The rock's natural seam and larger deviations persist at range.
"""
import json
import sys
import pyfqmr
from scipy.spatial import cKDTree
from geometry import *

def coarsen(source,topology,budget,near):
    xyz,idx,inv=np.unique(source[:,:3],return_index=True,return_inverse=True,axis=0)
    full=inv.ravel()[topology]
    # Merge sub-pixel channels before the distant error pass. Keep the
    # detailed chipped hull as the source of every silhouette.
    if not near:
        step=.128 if budget>500 else .352
        grid=np.floor(xyz/step+.5).astype('i')
        keys=grid[:,0]*197*197+grid[:,1]*197+grid[:,2]
        _,which=np.unique(keys,return_inverse=True)
        total=np.bincount(which)
        points=np.stack([np.bincount(which,weights=x)/total for x in xyz.T],axis=1)
        tri=which[full]
        good=(tri[:,0]!=tri[:,1])&(tri[:,0]!=tri[:,2])&(tri[:,1]!=tri[:,2])
        tri=tri[good]
        _,choose=np.unique(np.sort(tri,axis=1),axis=0,return_index=True)
        faces=tri[choose]
    else:
        faces=full
        points=xyz.copy()
    if len(faces)>budget:
        tool=pyfqmr.Simplify()
        tool.setMesh(points.astype('d'),faces.astype('i'))
        tool.simplify_mesh(target_count=budget,aggressiveness=6.23,preserve_border=False,verbose=False)
        points,faces,_=tool.getMesh()
    assert np.isfinite(points).all() and len(faces)>0
    _,index=cKDTree(xyz).query(points)
    selection=idx[index]
    tint=source.view('u1')[selection,68:71]
    p=points[faces]
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    ok=np.linalg.norm(cross,axis=1)>1.e-8
    faces=faces[ok]
    normal=-unit(cross[ok])
    n=np.zeros_like(points)
    for column in faces.T:np.add.at(n,column,normal)
    n=unit(n)
    m=Model()
    if near:
        # Separate only the steepest facets. Re-sharing 3/4 of the points
        # saves a significant amount of startup time for the runtime mesh.
        breaks=np.sum(n[faces]*normal[:,None,:],axis=2)<.731
        corner=np.arange(len(points),len(points)+int(breaks.sum()))
        p=np.vstack((points,points[faces[breaks]]))
        nn=np.vstack((n,unit(.811*np.repeat(normal,breaks.sum(axis=1),axis=0)+.189*n[faces[breaks]])))
        tint=np.vstack((tint,tint[faces[breaks]]))
        faces[breaks]=corner
    else:p,nn=points,n
    m.add(p,faces,nn,p[:,[0,2]],tint)
    data,ix=next(iter(m.parts.values()))[0]
    return data,ix.astype('<u4')

def generate(root):
    catalog=json.loads((root/'Fells.json').read_text())
    save={}
    with np.load(root/'Fells.npz',allow_pickle=False) as src:
        for k,entry in catalog.items():
            for level in range(3):
                stem=k+str(level)
                if entry['material']==113:
                    v,f=coarsen(src[k+'0v'],src[k+'0f'],(10272,1416,198)[level],level==0)
                else:
                    v,f=src[stem+'v'],src[stem+'f']
                save[stem+'v']=v
                save[stem+'f']=f
                entry['levels'][level]=dict(vertices=len(v),triangles=len(f))
                if level==0:
                    entry['extent']=np.stack((np.min(v[:,:3],0),np.max(v[:,:3],0))).round(4).tolist()
            print(k,[q['triangles'] for q in entry['levels']],flush=True)
    np.savez_compressed(root/'Splits.npz',**save)
    (root/'Splits.json').write_text(json.dumps(catalog,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':generate(Path(sys.argv[1]))

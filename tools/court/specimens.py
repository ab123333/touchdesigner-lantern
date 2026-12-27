"""Survey packed stands, using the same order and transforms as Woods.inl."""
import argparse
import json
import struct
from pathlib import Path

import numpy as np


def specimens(root,catalogue_path=None):
    root=Path(root)
    if catalogue_path is None:
        catalogue_path=root/'World.json'
        if not catalogue_path.is_file():
            catalogue_path=root/'reports'/'World.json'
        if not catalogue_path.is_file():
            catalogue_path=Path(__file__).with_name('data')/'World.json'
    with Path(catalogue_path).open(encoding='utf8') as file:
        catalogue=json.load(file)
    labels=[]
    for name,info in catalogue.items():
        if name in ('tree','rock'):
            labels.extend((name+str(i),sizes) for i,sizes in enumerate(info['lods']))
        else:
            labels.append((name,info['lods']))
    with (root/'World.stands').open('rb') as f:
        magic,version,groups=struct.unpack('<3I',f.read(12))
        assert magic==0x444e5453 and version==1 and groups==len(labels)
        counts=dict.fromkeys(catalogue,0)
        for name,sizes in labels:
            tex,levels,num=struct.unpack('<3I',f.read(12))
            assert levels==3 and 0<num<=32000,name
            group=next((prefix for prefix in ('tree','rock') if name.startswith(prefix)),name)
            counts[group]+=num
            lods=[]
            for l in range(levels):
                nv,k=struct.unpack('<2I',f.read(8))
                assert 3<=nv<=500000 and k==3*sizes[l] and k<=3000000,(name,l)
                v=np.fromfile(f,'<f4',18*nv).reshape(-1,18)
                # Last four bytes store packed vertex colour, not floats.
                assert len(v)==nv and np.isfinite(v[:,:17]).all(),name
                ix=np.fromfile(f,'<u4',k).reshape(-1,3)
                assert ix.size==k and ix.max()<nv and np.all(ix!=np.roll(ix,1,axis=1)),name
                lods.append((v,ix))
            q=np.fromfile(f,'<f4',num*7).reshape(-1,7)
            assert len(q)==num and np.isfinite(q).all() and q[:,4:].min()>0.,name
            yield name,tex,lods,q
        assert not f.read(1)
        assert counts=={key:val['instances'] for key,val in catalogue.items()}


def check_soil(root):
    """Decode every shipped seed with the same float quantization as UE."""
    from rootbed import RootBed
    from survey import COAST_ORIGIN
    root = Path(root)
    bed = RootBed()
    flora = []
    for label, _, lods, q in specimens(root):
        bed.reserve(label, lods[0][0], q)
        if label in ('fern', 'briar', 'sumac', 'asphodel', 'cress', 'agaric'):
            flora.append(q[:, [0, 2]].astype(float))
    flowers = np.vstack(flora)
    bed.seal(.192)
    assert bed.open(*flowers.T).all()
    del bed
    from rootbed import grass_bed
    turf = grass_bed(root)
    dtype = np.dtype([('coord', '<u2', (2,)), ('tone', 'u1', (3,)), ('height', 'u1')])
    roots = cells = 0
    with (root / 'World.clumps').open('rb') as f:
        magic, version, n, span = struct.unpack('<4I', f.read(16))
        assert (magic, version, n, span) == (0x54465554, 1, 72, 16)
        with np.load(root / 'Region.npz') as terrain:
            grid = np.fromfile(f, '<f4', 577*577).reshape((577, 577))
            np.testing.assert_array_equal(terrain['height'], grid)
        for j in range(n):
            for i in range(n):
                count, = struct.unpack('<I', f.read(4))
                assert 0 <= count <= 8192
                if not count:
                    continue
                seeds = np.fromfile(f, dtype, count)
                assert len(seeds) == count
                assert seeds['height'].min() >= 29
                assert seeds['coord'].max() <= span*4095
                x, z = seeds['coord'].astype('f4').T / np.float32(4095.)
                x += COAST_ORIGIN[0] + i*span
                z += COAST_ORIGIN[2] + j*span
                assert turf.open(x.astype(float), z.astype(float)).all(), (i, j)
                roots += count
                cells += 1
        assert not f.read(1)
    return len(flowers), cells, roots


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--catalogue',type=Path,help='Path to the matching World.json')
    parser.add_argument('--soil',action='store_true',help='Check packed herb and grass roots against the near rock meshes')
    args=parser.parse_args()
    total=0
    for name,tex,meshes,points in specimens(args.folder,args.catalogue):
        print(name,tex,len(points),[len(f) for v,f in meshes])
        total+=len(points)
    print('placements',total)
    if args.soil:
        print('plants, live cells, grass roots',check_soil(args.folder))

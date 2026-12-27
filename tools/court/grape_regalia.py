"""Bake the four bespoke harnesses through Grape. Usage is the same as
grape_carvers.py. Every piece has its own material and anatomical pivot.
"""
import sys, json
import grape as g
from regalia import *
import arms,loom,masks

def basalt(a):
    # Fragments chipped off the star, clustered around one arm and following
    # three different eccentric orbits above the off hand.
    rocks=g.kits.rocks
    for j in range(23):
        opt=rocks.RockOptions()
        opt.seed=7132+j*61
        opt.edge_length=.39 if j<14 else .477
        opt.weather.chip_count=6
        opt.weather.chip_depth=.131
        opt.weather.shape_amplitude=.21
        opt.weather.shape_scale=1.13
        opt.layer_strength=.43
        opt.grain_relief=.047
        opt.max_points=3700
        d=rocks.generateRock(np.zeros(3),np.array([1.83,2.,1.31]),opt)
        p=np.asarray(d.pointPositions()).reshape(-1,3)
        lut={k:i for i,k in enumerate(d.pointOffsets())}
        tri=[]
        for face in d.primOffsets():
            idx=[lut[i] for i in d.primPoints(face)]
            for k in range(2,len(idx)):tri.append((idx[0],idx[k-1],idx[k]))
        f=np.array(tri)
        if j<14:
            a.focus(12 if j<8 else 10,19)
            t=(j%7)/6.
            o=np.array([.089+.039*t,-.253+.037*(j%8),(-1 if j%2 else 1)*(.057+.026*t)])
            scale=np.array([.069,.089,.066])
            turn=rz(-.651+.171*math.sin(j))@ry(j)
        else:
            a.focus(21+(j-14)%3,19)
            phi=TAU*((j-14)//3)/3.+.711*j
            o=circle(phi)*(.286+.037*math.sin(j))
            scale=a.rng.uniform(.029,.067,3)
            turn=ry(j*2.395)@rz(.446*j)
        p=(p*scale)@turn.T
        x,y,z=p.T
        p[:,2]+=.331*np.maximum(y,0.)-.127*x
        n=np.zeros_like(p)
        q=p[f]
        face_n=unit(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))
        face_n[np.sum(face_n*q[:,0],1)<0]*=-1.
        for i in range(3):np.add.at(n,f[:,i],face_n)
        c=rgb('5a4435')*(.889+.46*np.sin(43.*x+24.*y))[:,None]
        a.m.add(p+o,f,n,np.stack((x+.79*z,y-.37*z),1)*2.1,c,metal=.37,rough=.417,depth=1.219)
        pole=p[y.argmax()]
        a.rib([o,o+pole*.73,o+pole*1.089],[.013,.006,.002],EMBER,4,mat=3,glow=3.18)

def patinate(v,tex,mask,key):
    p=v[:,:3]
    x,y,z=p.T
    st=np.stack(((x+.588*z)*1.91+.133*y+.037*key,(y-.446*z)*1.21+.143*x+.077*key),1)
    def weather(uv):
        uv=np.ascontiguousarray(uv%1.,'d')
        q=g.sampleImage(mask,uv,g.WrapMode.Clamp).reshape(-1)
        return np.clip((q-.38)*1.29+.411,.0,1.)
    patina=weather(st)
    grain=weather(st*4.81+.188)
    stain=np.clip(.761*patina+.253*grain,.0,1.)
    c=v.view('u1')[:,68:71]
    prev=c.copy().astype('f')
    if tex in (27,28):
        v[:,15:17]=st*.47
        exposed=(.78+.22*v[:,4])*(1.-stain)
        edge=np.maximum(0.,.45-v[:,11])*1.42
        # Hand-rubbed edges are smoother than sheltered russet crevices.
        verdigris=np.maximum(0.,stain-.551)**1.57
        wear=prev*(.764+.357*exposed+.116*grain+.106*edge)[:,None]
        wear+=verdigris[:,None]*rgb('263e2b')
        v[:,11]=np.clip(v[:,11]+.193*(stain-.339)-.071*grain,.179,.887)
    elif tex in (23,24,25,26,109):
        grime=np.clip(.076+.271*stain+.146*grain,.0,.48)
        if tex==109:
            grime+=np.clip((v[:,15]-.67)*.77,.0,.31)
            v[:,11]=np.clip(v[:,11]+.173*(stain-.37),.231,.983)
        wear=prev*(1.143-grime[:,None])+grime[:,None]*rgb('392719')
    else:return
    c[:]=np.clip(wear,0.,255.)

def bake(role):
    a=Bench(role)
    a.shoes();a.hips();a.body();a.arms()
    dict(exile=masks.wanderer,regent=masks.regent,smith=masks.foundry,eater=masks.devourer)[role](a)
    loom.mantle(a)
    loom.trim(a)
    arms.arm(a)
    if a.star:basalt(a)
    from ornaments import finish
    finish(a)
    return export(a,role)

def export(a,role):
    mask=np.asarray(g.kits.surfaces.weatherMask(512,9142+a.base),'f').reshape(512,512,1)
    vs=[];ids=[];sheets=[];off=0;num=0
    for key,parts in sorted(a.m.parts.items()):
        begin=off;start=num
        for v,f in parts:
            ids.append(f+off)
            vs.append(v)
            off+=len(v)
            num+=len(f)
        sheets.append([*key,begin,off,start,num])
    p=np.vstack(vs)
    ix=np.vstack(ids)
    for zone,joint,tex,chunk,lo,hi,_,_ in sheets:
        patinate(p[lo:hi],tex,mask,joint-a.base)
    assert np.isfinite(p[:,:17]).all()
    # One native detail per outfit, including its material/pose boundaries.
    # Carry per-vertex attributes through by offset so UV seams stay distinct.
    d=g.Detail()
    d.appendIndexedPolygons(np.ascontiguousarray(p[:,:3],'d'),ix.tolist())
    p[:,:3]=np.asarray(d.pointPositions()).reshape(-1,3)
    lookup={k:j for j,k in enumerate(d.pointOffsets())}
    faces=np.array([[lookup[x] for x in d.primPoints(k)] for k in d.primOffsets()],dtype='i')
    assert faces.shape==ix.shape and np.array_equal(ix,faces)
    for _,_,_,_,lo,hi,l,h in sheets:
        assert faces[l:h].min()>=lo and faces[l:h].max()<hi
        faces[l:h]-=lo
    print(role,len(p),'verts',len(faces),'tris',len(sheets),'pieces',flush=True)
    return p,faces,dict(vertices=len(p),triangles=len(faces),groups=sheets,base=a.base)

if __name__=='__main__':
    root=Path(sys.argv[2])
    arrays={};roster={}
    for name in ORDERS:
        arrays[name+'_p'],arrays[name+'_f'],roster[name]=bake(name)
    np.savez_compressed(root/'Regalia.npz',**arrays)
    (root/'Regalia.json').write_text(json.dumps(roster,separators=(',',':'))+'\n',encoding='utf8')

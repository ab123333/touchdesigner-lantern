"""Skin the lower forks of the Grape skeleton, including exposed root flares."""
import math
import numpy as np
from geometry import unit,lattice,ry,TAU,UP,Z,X,rgb

def warp(p,phase):
    x,y,z=p.T
    roots=np.clip(np.maximum(0.,np.hypot(x,z)-.249)*.63,0.,1.)*np.clip((.7-y)*2.,0.,1.)
    fade=np.clip(y,0.,1.)*np.exp(-np.maximum(y-6.,.0)*.041)
    # Same joint field on tips and twigs, anchored at the collar.
    return p+np.stack((.262*fade*np.sin(y*1.143+phase)+.21*fade*np.sin(.673*y+z*.113),
                       roots*.196+.076*fade*np.sin(x+.93*z),
                       .27*fade*np.sin(y*.751-phase*1.7)-.26*fade*np.cos(.42*y-x*.091)),1)

def form_tree(wood,cloud,idx):
    w=wood.copy()
    phase=idx*1.217
    q=w[:,5]==4
    w[q,1]+=.329*np.exp(-np.hypot(w[q,0],w[q,2])**2*.439)
    w[:,:3]=warp(w[:,:3],phase)
    return w,warp(cloud,phase)

def elder(m,w,idx,level):
    # Continuous annuli, longitudinal wood fibres and a flared heel. Reuse
    # the main axis intercept at all branch divisions.
    parents=w[:,4].astype(int)
    same=w[:,5]==0
    ids=np.flatnonzero(same)
    pathways=[]
    while len(ids):
        branch=[ids[0]]
        if parents[ids[0]]>=0:branch.insert(0,parents[ids[0]])
        for j in ids[1:]:
            if parents[j]==branch[-1]:branch.append(j)
        ids=ids[~np.isin(ids,branch)]
        if len(branch)>1:pathways.append(np.asarray(branch))
    rng=np.random.default_rng(8304+idx)
    collars={}
    forks={path[0] for path in pathways[1:]}
    for order,path in enumerate(pathways):
        c=w[path,:3]
        r=w[path,3]
        # Reuse the existing station at the base of a leader. A second
        # independently oriented ring here would leave an exposed lip.
        hub=collars[path[0]] if order else None
        n=(37,13,6)[level]
        steps=np.arange(len(c))
        if level==0:
            # Interpolate core and taper before adding the buttress folds.
            stations=steps
            close=c[:-1,1]<4.26
            steps=np.sort(np.r_[stations,stations[:-1][close]+.5])
            c=np.stack([np.interp(steps,stations,axis) for axis in c.T],1)
            r=np.interp(steps,stations,r)
        h=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
        t=np.linspace(0.,TAU,n+1)[None,:]
        axis=unit(np.gradient(c,axis=0))
        if hub is not None:
            # Ease the change in direction over the first metre of the fork.
            # Continue the length coordinate so the bark follows both arms.
            f=np.clip(1.-h/.942,0.,1.)
            f=f*f*(3.-2.*f)
            axis=unit(axis*(1.-f[:,None])+hub[1]*f[:,None])
            h+=hub[0]
        p=unit(np.cross(axis,Z))
        v=unit(np.cross(p,axis))
        d=p[:,None,:]*np.cos(t[...,None])+v[:,None,:]*np.sin(t[...,None])
        ph=5.*t+.576*h[:,None]+.39*np.sin(h[:,None]*2.5+idx+3.*t)
        root=np.maximum(.0,1.-c[:,1:2]/1.721)**2.6
        dent=np.cos(ph)+.586*np.sin(t*9.-1.39*h[:,None])
        trunk=.098*dent+.026*np.sin(t*14.+1.026*h[:,None]+.73*np.sin(5.*t))
        radius=r[:,None]*((1.034+trunk)+(.607+.283*dent)*root)
        q=c[:,None,:]+d*radius[...,None]
        if hub is not None:q[0]=hub[2]
        norm=unit(np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1)))
        norm*=np.sign(np.mean((norm*d).sum(-1)))
        norm[:,0]=norm[:,-1]=unit(norm[:,0]+norm[:,-1])
        tint=rgb(('614b3c','5b4637','6c5443')[idx%3])*np.clip(
            .858+.078*dent+.061*np.sin(t*14.+h[:,None]),.639,1.039)[...,None]
        moss=np.clip((1.-c[:,1:2]*.39)*(.435+.26*dent),0.,.911)
        tint=tint*(1.-moss[...,None])+moss[...,None]*rgb('555029')
        uv=np.stack(np.broadcast_arrays(t*(2./TAU),h[:,None]*.527),2)
        if hub is not None:
            norm[0],tint[0]=hub[3],hub[4]
        for station in forks.intersection(path[1:]):
            k=np.searchsorted(steps,np.flatnonzero(path==station)[0])
            collars[station]=(h[k],axis[k],q[k],norm[k],tint[k])
        m.sheet(q,tint.reshape(-1,3),normal=norm,uv=uv,mat=7)
        if level!=0:continue
        # Raised callus where old branches were shed.
        if order==0:
            for scar in range(3):
                j=int(np.argmin(abs(c[:,1]-(.743+.91*scar+.273*math.sin(idx+scar)))))
                k=(idx*17+scar*13+6)%n
                normal=norm[j,k]
                side=unit(np.cross(UP,normal))
                along=unit(np.cross(normal,side))
                a=np.linspace(.0,TAU,23)
                knot_width=.051+.031*math.cos(idx+1.337*scar)**2
                ring=side*np.sin(a)[:,None]+along*(np.cos(a)*1.451)[:,None]
                ring*=1.+.089*np.cos(3.*a[:,None]+idx)
                p=q[j,k]
                m.path(p+ring*knot_width-normal*.009,.02,'715338',7,mat=7)
                m.path(p+ring*.673*knot_width,.013,'543523',6,mat=7)
                m.rod(p-normal*.035,p+normal*.012,knot_width*.691,'362719',12,knot_width*.57,mat=7)
                m.path([p+along*knot_width*1.27,p+along*knot_width*1.637+side*.017-normal*.013,
                        p+along*knot_width*2.442+side*.028-normal*.031],[.016,.011,.002],'58442b',6,mat=7)
        # Surface fibres meeting weathered knots.
        for k in range(0,n,3):
            a=1 if len(c)<10 else rng.integers(0,4)
            b=min(len(c),a+int(rng.integers(6,17)))
            if b-a<3:continue
            width=r[a:b]*.114*np.sin(np.linspace(.094,3.03,b-a))+.003
            m.path(q[a:b,k]-.041*d[a:b,k]*r[a:b,None],width,
                   '64513e' if k%2 else '4d3d2c',6,mat=7)
    # Suckers and snapped limbs under the upper canopy. No leave-cards.
    base=pathways[0]
    low=base[(w[base,1]>1.19)&(w[base,1]<.55*w[:,1].max())]
    if len(low)<2:return
    for j in range((9,7,4)[level]):
        rng=np.random.default_rng(234+j*44721+idx*7593)
        root=low[round((len(low)-1)*min(.994,(.414+1.611*j%1.86)*.419))]
        a=j*2.399+.37*idx
        v=ry(a)@Z
        u=ry(a)@X
        start=w[root,:3]
        size=rng.uniform(.721,1.82)
        if j%3==0:size*=.51
        curl=rng.uniform(-.644,.563)
        y=rng.uniform(.158,.971)
        h=np.linspace(0.,1.,(9,6,4)[level])
        def knot(t):
            return start+v*t*size+u*(curl*t**1.5+.079*np.sin(t*7.18))+UP*size*(y*t+.093*np.sin(t*5.64))
        stem=np.stack([knot(t) for t in h])
        m.path(stem,(.103-.087*h)*size,'574436',(8,5,3)[level],mat=7)
        if j%3==0:
            if not level:m.ball(stem[-1],(.029,.036,.034),'aa885c',7,mat=7)
            continue
        if level==2:continue
        for k in range(6):
            t=.319+.124*k
            pivot=knot(t)
            direction=u*((-1.)**k)*.494+UP*(.201+.416*rng.random())+.281*v
            tip=pivot+size*direction
            m.path([pivot,pivot+.461*(tip-pivot)+UP*.092,tip],[.047,.032,.008],'533a25',5-level*2,mat=7)
            if j%2 or (k+idx)%4:continue
            for l in range(11 if not level else 5):
                p=tip-direction*l*.033
                a=ry(l*2.399)@Z
                side=unit(np.cross(UP,a))
                v2=a*rng.uniform(.131,.283)+UP*rng.uniform(-.182,.122)
                q=[p,p+v2*.483+side*.067,p+v2*.5+UP*.04,p+v2*.53-side*.068,p+v2]
                m.add(q,[[0,1,2],[2,1,4],[3,0,2],[3,2,4]],np.tile(unit(a+UP),(5,1)),[[0,.4],[.21,0],[.21,.41],[.25,.683],[.561,.41]],
                      ('b78029','7f8129','8b6629')[idx%3],mat=7,metal=.5,wind=(.266,1.22*j))

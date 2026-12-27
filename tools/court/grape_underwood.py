"""Small scale strata for the coast. Grow new Grape specimens in local space.

The same seed stations, root and stem ends are used at all three distances.
The geometry table holds no screenshots, billboards or existing scene presets.
"""
from pathlib import Path
import sys
import math
import json
import numpy as np
import grape as g
from grape_carvers import Chisel,write_modules
from geometry import rgb,unit,ry,rz,rx,TAU,PI,X,UP,Z,lattice
def normals(points,faces):
    a,b,c=points[faces].transpose(1,0,2)
    face=np.cross(b-a,c-a)
    n=np.zeros_like(points)
    for k in faces.T:np.add.at(n,k,face)
    n=unit(n)
    n[np.linalg.norm(n,axis=1)<.4]=UP
    return n

def mesh_detail(d):
    p=np.asarray(d.pointPositions()).reshape(-1,3)
    lookup={k:i for i,k in enumerate(d.pointOffsets())}
    faces=[]
    for index in d.primOffsets():
        ids=[lookup[i] for i in d.primPoints(index)]
        faces.extend((ids[0],a,b) for a,b in zip(ids[1:],ids[2:]))
    return p,np.array(faces,dtype=int)

class Sprig(Chisel):
    def distress(self,p,value):
        x,y,z=p[:,:3].T
        height=np.clip(y/max(.01,y.max()),0.,1.)
        tint=p.view('u1')[:,68:71]
        # Slow tip movement, stronger primary vein, occluded root.
        light=np.clip(.53+.39*height+.181*value,.46,1.22)
        if getattr(self,'mineral',False):
            light=.641+.396*value-.144*np.cos(49.*x+24.*z)
            p[:,14]=.83
        else:
            p[:,15]=np.maximum(0.,y)**1.46*.69
            p[:,16]=.63*x+.282*z+float(self.seed%23)*.267
            p[:,14]=.26
        tint[:]=np.clip(tint*light[:,None],0,255)

    def leaflet(self,p,d,u,hue,curl=.44,rich=False):
        # Separate the stalk, paired shoulders and tapered end along the
        # midrib. A single continuous folded sheet keeps both margins in
        # contact while the outer third turns out of the light.
        ax=unit(np.cross(d,u))
        if ax[1]<0:ax=-ax
        w=float(np.linalg.norm(u))
        if self.lev==2:
            q=np.array([p,p+.382*d+u,p+.385*d-u,p+d-UP*curl*w])
            self.m.add(q,[[0,1,2],[1,3,2]],np.tile(ax,(4,1)),
                       [[.5,0.],[1.,.38],[0.,.38],[.5,1.]],hue,glow=.071)
            return
        phase=float(np.dot(p,[19.295,31.174,8.516])+np.dot(d,[12.3,-21.4,51.1]))
        precise=not self.lev and rich
        rows=9 if precise else 6 if not self.lev else 4
        t=np.linspace(.0,1.,rows)[:,None]
        v=np.array([[-1.,-.29,.0,.29,1.]]) if precise else np.array([[-1.,.0,1.]])
        margin=1.+.073*np.sin(t*31.71+phase+1.18*v)*abs(v)
        width=(.018+np.sin(PI*t)**(.706+.137*math.cos(phase)))*(1.139-.313*t)*margin
        # Offset the blade left or right of the stem with a small torsion.
        bend=.134*math.cos(phase*.93)*np.sin(PI*t)
        splay=.43*math.sin(phase)*t*v
        rib=.361*np.sin(2.79*t)-t**2.412*curl*(.836+.242*math.cos(phase))
        lift=rib+(splay+.288*np.abs(v))*width
        grid=p+t[...,None]*d+(bend+width*v)[...,None]*u+lift[...,None]*ax*w
        tint=(.691+.303*t+.103*(v==0.)+.044*v+.092*math.sin(phase))[...,None]*rgb(hue)
        normals=unit(np.cross(np.gradient(grid,axis=0),np.gradient(grid,axis=1)))
        normals=unit(normals*np.sign(normals@ax)[...,None]+.331*ax)
        uv=np.stack(np.broadcast_arrays((v+1.)*.5,t),2)
        self.m.sheet(grid,tint.reshape(-1,3),uv=uv,normal=normals,glow=.052,at1=(.764,1.))
        if precise:
            # Extend each rib directly from its petiole.
            self.m.path(grid[:-1,2]+ax*.00064,np.linspace(.00161,.00049,rows-1),
                        rgb(hue)*1.193,3)

    def fern(self):
        rng=self.rng
        for i in range((15,11,9)[self.lev]):
            az=i*2.399+.136*rng.normal()
            dx=ry(az)@Z
            hx=ry(az)@X
            length=rng.uniform(.613,1.064)
            dip=rng.uniform(.547,1.003)
            bend=rng.uniform(-.26,.23)
            def shape(t):
                return length*(dx*(t*.831)+UP*(1.52*t-dip*1.28*t*t-.041)+hx*bend*t*t)
            hue=('9e9d45','777d39','59663a','819451','ada352')[i%5]
            if self.lev==2:
                self.leaflet(shape(.02),shape(1.)-shape(.02)+UP*.21,.123*hx,hue,.816)
                continue
            uv=np.linspace(.0,1.,(15,8)[self.lev])
            self.m.path([shape(t) for t in uv],.014-.012*uv,'88713c',5 if self.lev==0 else 3)
            for k,u in enumerate(np.linspace(.157,.968,(16,7)[self.lev])):
                width=.024+.132*math.sin(u*PI)**.88*length
                side=unit(shape(u+.02)-shape(u))
                for s in (-1.,1.):
                    wiggle=math.sin(k*3.963+s*2.819+i*7.756)
                    md=length*(hx*s*width*(.933+wiggle*.123)+side*width*(.57+.134*wiggle)+
                               UP*(.017+.026*wiggle))
                    self.leaflet(shape(u+.011*wiggle),md,side*(.011+width*.073)*(1.+self.lev*.864),hue,
                                 .61+.257*wiggle,rich=(i+k)%13==0)
        if self.lev==0:
            for j in range(3):
                t=np.linspace(0.,1.,28)
                a=ry(j*TAU/3.+.673)@X
                angle=np.maximum(t-.564,.0)*21.
                stem=np.outer(.384*t-.043-.399*np.maximum(.0,t-.566)+.072*np.sin(angle),UP)
                stem+=np.outer(.197*t+.059*(1.-np.cos(angle)),a)
                self.m.path(stem,.017-t*.011,'9a823b',7)

    def eglantine(self,autumn=False):
        # An arched fruiting briar or a cold river myrtle. Twig tips never move
        # with a different random seed when switching tessellation.
        for i in range((19,15,13)[self.lev]):
            rng=np.random.default_rng(self.seed+917*i)
            az=i*2.399+.227*rng.normal()
            a,b=ry(az)@X,ry(az)@Z
            length=rng.uniform(.671,1.179)*(1.243 if autumn else 1.)
            sag=rng.uniform(.16,.81)
            outward=rng.uniform(.287,.874)
            def branch(t):
                return length*(a*(.078*math.sin(6.*t+i))+UP*(1.31*t-sag*t**2-.148)+b*(.057+outward*t))
            hue=('c68330','bd5721','936437','a55321') if autumn else ('647239','858c45','647651','797d43')
            if self.lev==2:
                self.leaflet(branch(.04),branch(1.)-branch(.04),a*.188,hue[i%4])
                self.leaflet(branch(.37),b*.469+UP*.267-a*.23,a*.176,hue[(i+1)%4])
                continue
            ts=np.linspace(0.,1.,(9,5)[self.lev])
            self.m.path([branch(t) for t in ts],.023-.019*ts,'514030',self.q(7))
            for j,h in enumerate(np.linspace(.276,1.,(7,4)[self.lev])):
                s=1. if (j+i)%2 else -1.
                q=branch(h)
                d=(s*.273*a+.176*b+(.224-.068*j/5.)*UP)*length
                tip=q+d
                if self.lev==1:
                    self.m.rod(q,tip,.006,'795232',3,cap=False)
                if self.lev==0:
                    self.m.path([q,q+d*.462+UP*.027,tip],[.009,.007,.002],'795232',4)
                    self.m.path([q,q-UP*.053+s*a*.016,q-UP*.043+s*a*.047],[.011,.007,.001],'5c472f',4)
                for k in range((5,2)[self.lev]):
                    t=.236+k*(.182 if not self.lev else .531)
                    fork=UP*.027*min(t/.462,(1.-t)/.538) if self.lev==0 else .0
                    pos=q+d*t+fork
                    noise=math.sin(i*1.47+j*2.663+k*4.72)
                    v=d*(.329+.116*noise)+b*(1. if k%2 else -1.)*.131+UP*(.04+.061*noise)
                    self.leaflet(pos,v,unit(np.cross(UP,v))*(.057 if not self.lev else .11),
                                 hue[(k+i+j)%4],1.4,rich=k==4 and i%2==0)
                if i%3==0 and j%3==0 and not self.lev:
                    for k in range(3):
                        p=tip+(k-1)*a*.036-UP*(.02+.027*(k%2))
                        self.m.rod(tip,p+UP*.022,.0037,'6f4c27',4,.0025,cap=False)
                        self.m.ball(p,(.021,.027,.021),'b14c1b' if autumn else '942519',7,glow=.081)
                        self.m.ball(p-.029*UP,(.011,.004,.011),'372a22',4)

    def bloom(self,ivory=False):
        # Manufacture folded sepals, cup, pistils and petals with the native
        # Grape flower kit. Lower levels keep the stem arc and head positions.
        for j in range(4):
            rng=np.random.default_rng(73*self.seed+j)
            pos=ry(2.399*j)@Z*(.091+.059*j)-.079*UP
            scale=rng.uniform(.701,1.038)
            rot=ry(1.779*j)@rz(.186*math.cos(2.399*j))
            height=(.679 if ivory else .547)*scale
            hue='fff0c6' if ivory else 'f6a62b'
            if self.lev==0:
                opts=g.kits.props.FlowerOptions(height=height,detail=2,petal_count=7 if ivory else 9,
                    petal_layers=2 if ivory else 1,petal_cup=.478,petal_curl=.214,
                    petal_length=.089*scale,petal_width=.043*scale,stamen_count=11,
                    center_radius=.033*scale,stem_bend=.038,leaf_length=.195,leaf_width=.041,
                    leaf_count=6,stem_radius=.008,opening=.864)
                part=g.kits.props.makeFlower(seed=2489*j+self.seed,options=opts).geometryParts()[0]
                v,ix=mesh_detail(part.geometry.toDetail())
                top=np.median(v[v[:,1]>height-.021],axis=0)
                radial=np.linalg.norm((v-top)[:,(0,2)],axis=1)
                bud=v[:,1]>height-.023
                tint=np.where(bud[:,None],np.where((radial<.027)[:,None],rgb('e78224'),rgb(hue)),
                              np.where((radial>.063)[:,None],rgb('828b41'),rgb('637740')))
                n=normals(v,ix)@rot.T
                self.m.add(v@rot.T+pos,ix,n,v[:,:2]*3.31,tint,glow=.128)
            else:
                end=pos+rot@UP*height
                if self.lev==1:
                    self.m.rod(pos,end,.009,'646838',3,cap=False)
                    for k in range(7):
                        a=ry(k*TAU/7.)
                        self.leaflet(end,a@Z*.113+UP*.032,a@X*.053,hue)
                    self.m.ball(end,(.032,.029,.032),'dd741b',5,glow=.156)
                else:
                    self.m.add([pos-X*.011,pos+X*.011,end],[0,1,2],[UP]*3,[[0,0],[.2,0],[0,1]],'77773f')
                    self.leaflet(end-Z*.098-UP*.052,Z*.203+UP*.099,X*.086,hue)
                    self.leaflet(end-X*.098+UP*.028,X*.189-UP*.061,Z*.084,hue)
                for k in range(3):
                    a=ry(k*2.399+j)
                    self.leaflet(pos+(end-pos)*(.157+.139*k),a@Z*.179+UP*.157,a@X*.069,'818242')

    def caps(self):
        for k in range((9,7,4)[self.lev]):
            rng=np.random.default_rng(219*k+self.seed)
            r=rng.uniform(.047,.113)
            v=ry(k*2.399)@Z*(.032+k*.051)
            h=r*2.31
            self.m.at(v,ry(1.87*k)@rz(.233*math.sin(4.51*k)))
            if self.lev<2:
                self.m.path([-UP*.087,UP*h*.43+X*.021,UP*h],(r*.448,r*.251,r*.237),'e6d9b6',self.q(8))
                profile=[(.876,.175),(.902,.593),(.879,.962),(.908,1.),(1.017,.927),
                         (1.13,.804),(1.226,.618),(1.289,.34),(1.317,.087),(1.319,.002)]
                if self.lev:profile=profile[::2]+[profile[-1]]
                hue=('96361b','a85924','8c3a22','995125')[k%4]
                def wrinkle(p,j,phi):
                    p[:,1]+=r*(.063*np.sin(3.*phi+.78*k)+.033*np.sin(8.*phi))*profile[j][1]
                    p[:,0]*=1.+.058*np.sin(phi*4.)
                    return p
                self.m.profile([(h*a,b*r,b*r) for a,b in profile],hue,self.q(24),warp=wrinkle,glow=.035)
                if self.lev==0:
                    self.m.profile([(h*.61,r*.387),(h*.648,r*.369),(h*.729,r*.226)],
                                   'c4a377',12)
                    for j in range(19):
                        a=j*TAU/19.
                        self.m.rod(UP*(h*.869),ry(a)@Z*(r*.917)+UP*(h*.881),r*.031,'ce9a68',3,cap=False)
                        if j%4==2:continue
                        rr=rng.uniform(.144,.71)
                        p=ry(a*1.673)@Z*r*rr+UP*(h*(1.318-.306*rr**2))
                        self.m.ball(p,np.array([.101,.073,.091])*r*rng.uniform(.347,1.246),'d8b783',4,glow=.037)
            else:
                self.leaflet(-UP*.077,UP*(h+.083),X*.029,'dec8a1')
                self.leaflet(UP*h-X*r,X*2.*r,Z*r,'b33a17')
            self.m.at()

    def shingle(self):
        self.mineral=True
        # Truncated bedding plane, chipped corners and a few quartz inclusions.
        for j in range((14,10,5)[self.lev]):
            rng=np.random.default_rng(self.seed+j*13)
            s=(.177 if j==0 else rng.uniform(.023,.133))
            p=ry(j*2.399)@Z*(.43*math.sqrt(j*.078))-UP*.018
            n=(15,8,5)[self.lev]
            a=np.arange(n)*TAU/n
            w=rng.uniform(.647,1.13,n)
            base=np.column_stack([np.cos(a)*w,np.zeros(n),np.sin(a)*.716*w])
            ring=[(-1.11,.549),(-.247,.986),(.12,1.),(.297,.811),(.368,.026)]
            if self.lev==1:ring=[ring[i] for i in (0,1,3,4)]
            if self.lev==2:ring=[ring[i] for i in (0,2,4)]
            stones=np.array([(base*b+UP*y)*s for y,b in ring])
            stones[:,:,1]+=np.cos(7.*a)*s*.055*np.array([b for _,b in ring])[:,None]
            stones=np.concatenate([stones,stones[:,:1]],1)
            self.m.at(p,ry(1.53*j)@rx(.34*math.sin(j*1.17)))
            paint=('927960','635342','887353','605748')[j%4]
            self.m.sheet(stones,paint,(.353,.219),rough=.944)
            self.m.add(stones[-1,:-1],[[0,k,k+1] for k in range(1,n-1)],np.tile(UP,(n,1)),
                       stones[-1,:-1,[0,2]].T,paint,rough=.893)
            self.m.at()

if __name__=='__main__':
    root=Path(sys.argv[2])
    measurements=json.loads((root/'Salt.json').read_text())['parameters']
    write_modules(root,measurements,[('fern',106,Sprig.fern),('briar',108,Sprig.eglantine),
        ('sumac',108,lambda a:a.eglantine(True)),('asphodel',106,lambda a:a.bloom(True)),
        ('cress',106,Sprig.bloom),('agaric',106,Sprig.caps),('shingle',107,Sprig.shingle)],
        start=6,name='Herbs',builder=Sprig)

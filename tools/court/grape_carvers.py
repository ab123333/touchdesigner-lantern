"""Carve an original set of modular, all-angle stonework inside Grape.

All paths use metres with +Y up and -Z towards the outside of a facade. The
capital, ashlar, pendant, tracery and foliate scrolls share a battered profile
and use a fresh Grape weather map in their own surface coordinates. Build three
independent tessellations per piece for the UE instancer.
"""
from pathlib import Path
import sys
import math
import json
import numpy as np
import grape as g
from geometry import Model,metric_uv,rgb,unit,ry,rz,rx,TAU,X,UP,Z,I

PI=math.pi
BONE='c4bba9'
SALT='a89b82'
DUSK='5a5b56'
ORPIMENT='b49254'
BLACK='292d2b'
BRONZE='8e7656'
BLUE='497275'
GREEN='51583a'
HIGH='d6c896'
ARMOUR=dict(metal=.43,rough=.37)

class Chisel:
    def __init__(self,style,level,index):
        self.lev=level
        self.grain=(1.,.611,.319)[level]
        self.style=style
        self.m=Model()
        self.seed=14929+628*index
        self.rng=np.random.default_rng(self.seed)
        self.sides=(10,7,5)[level]

    def q(self,n):return max(3,round(n*self.grain))

    def bead(self,centre,size,stone):
        self.m.ball(centre,size,stone,self.q(14),tile=2.02)

    def turned(self,point,r,h,stone,orders,n=24,reed=0,phase=0.):
        # The reeds are cut into the shaft surface, with a smooth fillet at either end.
        x,y,z=point
        edges=self.q(n)
        a=np.linspace(.0,TAU,edges+1)
        curl=np.cos(a*reed+phase)
        p=[]
        for dh,radius,cut in orders:
            radius=radius*r
            rad=radius*(1.+cut*curl) if self.lev<2 else radius
            p.append(np.column_stack((x+rad*np.sin(a),np.full(edges+1,y+dh*h),z+rad*np.cos(a))))
        p=np.array(p)
        n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        s=np.mean((p[:,:,0]-x)*n[:,:,0]+(p[:,:,2]-z)*n[:,:,2])
        if s<0.:n*=-1.
        n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
        self.m.sheet(p,stone,normal=n,uv=metric_uv(p,3.021))

    def leaf(self,anchor,reach,across,stone,fold=.72,ripple=.17):
        axis=unit(np.cross(reach,across))
        t=np.linspace(.0,1.,self.q(10))[:,None]
        u=np.linspace(-1.,1.,(7,4,3)[self.lev])[None,:]
        w=(.017+np.sin(PI*t)**.731)*(1.+ripple*np.sin(t*29.))
        x=w*u
        bent=(.23*abs(u)*w+.41*np.sin(PI*t)-.117*t-.671*t**5)
        q=(np.array(anchor)+t[...,None]*np.array(reach)+x[...,None]*np.array(across)+
           (bent*np.linalg.norm(across)*fold)[...,None]*axis)
        cols=(.641+.423*t+.084*np.sin(4.*u))
        self.m.sheet(q,(rgb(stone)*cols[...,None]).reshape(-1,3),(.236,.53))
        if self.lev==0:
            self.m.path(.5*(q[:,2]+q[:,4]),np.linspace(.013,.005,len(t)),BONE,4)

    def trefoil(self,c,r,arms,tube,stone,phase=.0):
        a=np.linspace(.0,TAU,self.q(arms*16)+1)
        f=r*(.79+.214*np.cos(arms*a+phase))
        line=np.array(c)+np.outer(f*np.sin(a),X)+np.outer(f*np.cos(a),UP)
        self.m.path(line,tube,stone,self.sides)

    def sweep(self,line,width,depth,stone,metal=False):
        # A section swept in the facade plane, including the underside. Two
        # grooves break up the leading edge at close viewing distances.
        line=np.asarray(line)
        n=unit(np.cross(np.gradient(line,axis=0),Z))
        profile=[(-1.,.0),(-1.,-.5),(-.91,-.731),(-.79,-.835),(-.7,-.741),(-.53,-.802),
                 (-.31,-.851),(-.22,-.981),(.0,-1.),(.22,-.981),(.33,-.75),(.54,-.71),
                 (.64,-.812),(.866,-.876),(1.,-.716),(1.,.0),(-1.,.0)]
        if self.lev==1:profile=[profile[i] for i in (0,2,6,8,10,14,15,16)]
        if self.lev==2:profile=[(-1.,.0),(.0,-1.),(1.,.0),(-1.,.0)]
        p=np.array([line+n*(k*width)+Z*(v*depth) for k,v in profile])
        dye=rgb(stone)*(.94+.132*np.cos(np.arange(len(profile))*1.64))[:,None]
        self.m.sheet(p,np.repeat(dye,len(line),axis=0),(np.linalg.norm(np.diff(line,axis=0),axis=1).sum()/3.26,
                     (width+depth)*2.64/3.),metal=.486 if metal else .0,rough=.633)

    def point(self,x,y,z,r,h,width,coat,metal=False):
        t=np.linspace(.0,1.,self.q(31))
        a=t*1.134
        for sign in (-1.,1.):
            q=np.stack([x+sign*r*(np.cos(a)-math.cos(1.134))/(1.-math.cos(1.134)),
                        y+h*np.sin(a)/math.sin(1.134),np.full_like(t,z)],1)
            self.sweep(q,width,width*1.42,coat,metal)

    def scroll(self,p,r,sign):
        theta=np.linspace(.0,TAU*1.43,self.q(46))
        radius=r*np.exp(-theta*.203)
        stem=np.asarray(p)+np.stack([radius*np.sin(theta)*sign,radius*np.cos(theta),-.054*theta*r],axis=1)
        self.m.path(stem,radius*.095,ORPIMENT,self.sides,**ARMOUR)
        if self.lev==0:
            for j in (3,10,16,23):
                tangent=unit(stem[j+1]-stem[j])
                self.leaf(stem[j],(.38*tangent-.43*Z)*radius[j],.164*radius[j]*unit(np.cross(tangent,Z)),SALT)

    def build(self):
        # Grape owns each indexed mesh and verifies every tessellation. Preserve
        # authored per-corner attributes across the native point-offset table.
        parts=[item for sub in self.m.parts.values() for item in sub]
        p=np.vstack([v for v,_ in parts])
        ix=np.vstack([f+offset for (_,f),offset in zip(parts,np.cumsum([0]+[len(v) for v,_ in parts[:-1]]))])
        pos=p[:,:3].astype('d')
        q=pos[ix]
        cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        ix=ix[np.linalg.norm(cross,axis=1)>1.e-9]
        # Fresh local weather and directional streaks, sampled at spatial coordinates.
        a=g.kits.surfaces.weatherMask(512,self.seed)
        x,y,z=pos.T
        st=np.ascontiguousarray(np.stack(((x+z*.748)*.233+.054*np.sin(y*3.7),y*.149-z*.071),1)%1.)
        value=g.sampleImage(np.asarray(a,dtype='f').reshape(512,512,1),st,g.WrapMode.Clamp).reshape(-1)
        value=(value-value.min())/max(.001,float(np.ptp(value)))
        self.distress(p,value)
        d=g.Detail()
        d.appendIndexedPolygons(np.ascontiguousarray(p[:,:3],'d'),ix.tolist())
        points=np.asarray(d.pointPositions()).reshape(-1,3)
        assert len(points)==len(p) and np.isfinite(points).all()
        p[:,:3]=points
        lookup={k:j for j,k in enumerate(d.pointOffsets())}
        faces=np.array([[lookup[j] for j in d.primPoints(k)] for k in d.primOffsets()],dtype='<u4')
        assert len(faces)==len(ix) and faces.min()>=0 and faces.max()<len(p)
        return p,faces

    def distress(self,p,value):
        # Dye acts in linear space at the UE surface. Sheltered grooves and
        # rain-washed vertical streaks stay visible between the masonry joints.
        x,y,z=p[:,:3].T
        age=np.clip(value*.744+.231*np.cos(2.37*y-.671*z)+.081,0.,1.)
        dark=(1.-.37*age)*(.911+.089*np.sin(17.*x+13.*z+.91*y))
        crust=age**3*np.minimum(1.,.216+.88*np.maximum(0.,p[:,4]))
        c=p.view('u1')[:,68:71]
        c[:]=np.clip(c*dark[:,None]*(1.-.56*crust[:,None])+crust[:,None]*rgb('3f472d'),0,255)
        # Same function of position on both sides of a seam, with no normal push.
        p[:,:3]+=np.stack((.007*np.sin(17.3*x+7.4*z),-.014*age,.011*age*np.sin(12.*x+8.*y)),1)

    def window(self):
        """Three communicating openings, quatrefoil hearts and leaded teeth."""
        m=self.m
        spring=4.64
        side=1.463
        for sign in (-1.,1.):
            x=sign*side
            self.turned((x,.06,.0),.149,spring,BONE,
                [(0.,1.31,.0),(.044,1.41,.0),(.061,1.11,.0),(.09,.832,.0),
                 (.816,.796,.11),(.96,.885,.0),(.983,1.19,.0),(1.,1.41,.0)],22,6)
            if self.lev<2:
                self.turned((x*.36,.07,-.021),.067,spring-.11,SALT,
                            [(0.,1.47,0.),(.047,1.,0.),(.93,1.,0.),(1.,1.26,0.)],10)
        self.point(.0,spring,-.09,side,2.761,.201,BONE)
        self.point(.0,spring,-.214,1.287,2.386,.061,ORPIMENT,True)
        for j in (-1,0,1):
            x=j*.902
            self.point(x,spring-.24,-.087,.423,.648 if not j else .536,.059,SALT)
            if self.lev<2:
                self.trefoil((x,spring-.706,-.17),.354,3,.043,BONE)
                self.sweep([(x-.38,.24,.0),(x-.38,spring-.181,.0)],.042,.116,SALT)
                self.sweep([(x+.38,.24,.0),(x+.38,spring-.181,.0)],.042,.116,SALT)
                for h0 in (.464,2.273,3.897):
                    m.rod((x-.38,h0,.0),(x+.38,h0,.0),.028,BRONZE,6,cap=False,**ARMOUR)
            if self.lev==0:
                for t in (-1.,1.):
                    for k in range(4):
                        h=.65+k*.814
                        v=x+t*.292
                        m.path([(x,h-.41,-.02),(v,h,-.112),(x,h+.41,-.021)],.019,BRONZE,5,**ARMOUR)
                    self.scroll((x+t*.157,1.36,-.214),.173,t)
        self.trefoil((.0,5.681,-.181),.621,4,.084,BONE)
        for sign in (-1.,1.):
            self.trefoil((sign*.784,5.284,-.147),.243,3,.052,SALT)
        if self.lev<2:
            for j in range(8):
                t=j*TAU/8.
                self.leaf((.0,5.68,-.143),rz(t)@UP*.413-Z*.19,rz(t)@X*.107,ORPIMENT)
        self.sweep([(-1.75,.0,.0),(1.75,.0,.0)],.139,.38,BONE)

    def choir(self):
        """Continuous coastal frieze. Each connecting shelf is 2.4 m wide."""
        m=self.m
        m.box((.0,.0,.073),(2.404,.946,.369),'79735f',tile=1.713)
        for y,w in ((.474,.094),(-.416,.083),(-.521,.047)):
            self.sweep([(-1.2,y,-.137),(1.2,y,-.137)],w,.147,BONE)
        for j in (-1,0,1):
            x=j*.8
            self.trefoil((x,.018,-.241),.341,4,.048,BONE,.0 if not j else PI)
            if self.lev==2:continue
            self.bead((x,.018,-.216),(.103,.104,.121),ORPIMENT)
            self.sweep([(x-.4,-.471,-.231),(x-.4,.513,-.231)],.041,.063,SALT)
            for s in (-1.,1.):
                self.leaf((x,.04,-.262),(s*.17,.247,-.053),(.084,-s*.04,.0),SALT)
                self.leaf((x,-.01,-.267),(s*.226,-.277,-.043),(.08,s*.061,.0),SALT)
                if self.lev==0:self.scroll((x+s*.289,.237,-.202),.119,s)
            if self.lev==0:
                for s in (-1.,1.):
                    m.rod((x+s*.281,-.479,-.026),(x+s*.282,-.793,.183),.132,BRONZE,7,.042)
        if self.lev<2:
            for i in range(12):
                x=-1.16+.2*i
                m.box((x,.371,-.246),(.129,.085,.11),SALT)

    def lantern(self):
        """Clustered pilaster, capitals, spiral bands and a crocketed gable."""
        m=self.m
        pattern=[(-.128,1.43,0.),(.0,1.41,0.),(.043,1.37,.0),(.066,.991,.0),(.071,1.04,.0),
                 (.086,1.,.02),(.128,.938,.07),(.837,.841,.094),(.879,.876,.03),
                 (.909,1.029,.01),(.917,1.122,.0),(.957,1.18,.0),(.98,1.32,.0),(1.,1.323,.0)]
        self.turned((.0,.0,.0),.541,9.37,SALT,pattern,56,14)
        for k in range(8 if self.lev<2 else 4):
            t=k*TAU/(8 if self.lev<2 else 4)
            u=ry(t)@Z
            point=u*.476
            self.turned(point,.138,8.774,BONE,pattern,14,4)
            if self.lev==0:
                for h,w in ((.63,.184),(4.61,.15),(8.49,.195)):
                    m.torus(point+UP*h,w,.037,ORPIMENT,n=14,k=5,**ARMOUR)
                for h in (8.316,8.62,8.917):
                    self.leaf(point+UP*h,UP*.485+u*.31,ry(t)@X*.156,SALT)
        for h in (.73,4.52,8.45,8.93,9.32):
            m.torus((0.,h,0.),.634 if h<8.6 else .782,.07,BONE,n=self.q(36),k=6)
        m.box((.0,9.52,.0),(1.73,.327,1.73),BONE)
        for k in range(4):
            t=k*TAU/4.
            m.at(az=t)
            for side in (-1.,1.):
                self.turned((side*.669,9.69,-.67),.106,1.351,SALT,pattern,12,4)
            self.point(.0,10.937,-.653,.68,.967,.11,BONE)
            if self.lev<2:
                self.trefoil((.0,11.057,-.692),.379,3,.067,ORPIMENT)
                self.sweep([(0.,11.944,-.657),(.0,12.87,-.421)],.066,.122,BONE)
            m.at()
        self.turned((0.,10.893,0.),.893,4.29,DUSK,
               [(.0,.88,.0),(.079,1.04,.0),(.097,1.05,.0),(.173,.88,.0),
                (.4,.48,.047),(.67,.21,.04),(.917,.09,.0),(1.,.027,.0)],16,4)
        for k in range(4):
            a=k*PI*.5+.7854
            ray=ry(a)@X
            m.path([ray*r+UP*h for h,r in ((11.43,.82),(12.64,.43),(13.8,.17),(14.66,.07))],
                   [.073,.064,.045,.032],BONE,6)
            if self.lev<2:
                for i in range(5):
                    h=11.71+.49*i
                    r=.787-.142*i
                    self.leaf(ray*r+UP*h,ray*.236+UP*.221,ry(a)@Z*.11,SALT)
        self.bead((0.,14.75,0.),(.209,.22,.209),ORPIMENT)

    def glory(self):
        m=self.m
        # A pierced mariner's star. Lapis in the twelve short rays,
        # alternating bronze and limestone in each of the long rays.
        n=12
        for r,w,dye in ((.38,.127,BRONZE),(.694,.043,HIGH),(1.927,.13,BONE),
                         (2.191,.084,ORPIMENT),(2.346,.109,SALT)):
            m.torus((0.,.0,-.0),r,w,dye,rx(PI*.5),self.q(96),self.sides)
        for i in range(n):
            t=i*TAU/n
            m.at(az=rz(t))
            self.sweep([(.0,.278,-.13),(.0,1.955,-.091)],.047,.132,ORPIMENT,True)
            if self.lev<2:
                for s in (-1.,1.):
                    q=np.linspace(.0,1.,self.q(14))
                    line=np.column_stack((s*(.05+.12*np.sin(PI*q)),q*.762+.603,-.122-.073*np.sin(q*PI)))
                    self.sweep(line,.031,.059,BONE)
                self.bead((.0,2.166,-.163),(.071,.096,.086),BLUE)
                self.trefoil((.0,1.661,-.061),.284,3,.053,BONE,PI)
            if self.lev==0:
                for s in (-1.,1.):
                    self.scroll((s*.238,1.199,-.116),.139,s)
                    self.leaf((.0,2.343,.0),(s*.114,.278,-.146),(.079,-s*.036,.0),HIGH)
                for a in (-.077,.077,.187):
                    m.rod((a,1.97,.0),(a,2.347,-.154),.033,BRONZE,6,cap=False,**ARMOUR)
            m.at()
        self.trefoil((0.,0.,-.166),.358,6,.056,HIGH)

    def reliquary(self):
        m=self.m
        profile=[(-.16,1.1,0.),(.028,1.12,.08),(.073,.896,.0),(.09,.74,.04),(.19,.59,.07),
                 (.228,.679,.08),(.411,.91,.083),(.56,1.,.076),(.614,.966,.046),(.646,.91,.0),
                 (.729,.52,.046),(.762,.41,.0),(.79,.67,.0),(.836,.69,.0),(.846,.55,.0),
                 (.9,.436,.06),(.96,.114,.0),(.999,.021,.0)]
        self.turned((.0,.0,.0),.416,1.39,BLUE,profile,56,12)
        for h,r,w in ((.08,.412,.041),(.327,.289,.027),(.87,.398,.044),(1.146,.269,.033)):
            m.torus((0.,h,0.),r,w,ORPIMENT,n=self.q(32),k=self.sides,**ARMOUR)
        for k in range(6):
            a=k*TAU/6.
            m.at(az=a)
            if self.lev<2:
                self.leaf((.0,.341,-.261),(.0,.439,-.201),(.157,.0,.0),ORPIMENT)
                self.bead((.0,.84,-.417),(.053,.054,.048),BLUE)
            if k in (1,4):m.torus((0.,1.,-.376),.147,.04,BRONZE,rz(PI*.5),self.q(25),6,**ARMOUR)
            m.at()
        self.bead((.0,1.381,.0),(.07,.094,.07),ORPIMENT)

    def gargoyle(self):
        """Carved sea birds supporting the projecting walk."""
        m=self.m
        self.turned((0.,.24,-.304),.293,.715,SALT,
            [(0.,.079,0.),(.276,.629,.023),(.573,.935,.0),(.816,1.,.0),(1.,.635,.0)],24,6)
        m.box((0.,1.038,-.3),(.824,.17,.91),BONE)
        m.path([(0.,.5,-.35),(0.,.614,-.678),(0.,.74,-.709),(0.,.776,-.96),
                (.0,.769,-1.16),(.0,.57,-1.27)],(.224,.207,.247,.233,.102,.017),BONE,self.sides)
        for s in (-1.,1.):
            self.bead((s*.184,.793,-.987),(.056,.058,.061),BRONZE)
            if self.lev==2:continue
            for k in range(8):
                self.leaf((s*.157,.825,-.63),(s*(.184+.035*k),-.802+k*.03,.011+.051*k),
                          (.0,.0,-s*.131),SALT if k%2 else BONE,1.56,.047)
        m.box((.0,.374,.0),(.451,.797,.32),DUSK)
        if self.lev==0:
            for k in range(6):
                self.sweep([(x,.46+.347*x*x,-.514-.121*math.cos(4.*x)+k*.05)
                    for x in np.linspace(-.237,.237,11)],.037,.096,SALT)

def write_modules(folder,style,shapes,start=0,name='Cut',builder=Chisel):
    store={};book={}
    for j,(key,tag,make) in enumerate(shapes):
        stats=[]
        for level in range(3):
            obj=builder(style,level,j+start)
            make(obj)
            v,f=obj.build()
            stats.append(dict(vertices=len(v),triangles=len(f)))
            assert np.isfinite(v[:,:17]).all() and len(v)<500000 and len(f)>0
            store[key+str(level)+'v']=v
            store[key+str(level)+'f']=f
        book[key]=dict(material=tag,levels=stats)
        print(key,[q['triangles'] for q in stats],flush=True)
    np.savez_compressed(folder/(name+'.npz'),**store)
    (folder/(name+'.json')).write_text(json.dumps(book,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    root=Path(sys.argv[2])
    measurements=json.loads((root/'Salt.json').read_text())['parameters']
    write_modules(root,measurements,[('window',2,Chisel.window),('choir',11,Chisel.choir),
             ('lantern',2,Chisel.lantern),('glory',3,Chisel.glory),('urn',3,Chisel.reliquary),
             ('support',10,Chisel.gargoyle)])

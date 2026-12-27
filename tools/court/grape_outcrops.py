"""Bedrock, fragments, woodland floor and overhanging salt vines.

One local igneous stock is split by two independent joint systems. Preserve
the fault directions and the opening of each bed through all three LODs.
Only the positions of the small stones differ between neighbouring outcrops.
"""
import grape as g
import sys,json
from grape_carvers import Chisel,write_modules
from regalia import *

class Quarry(Chisel):
    def distress(self,v,value):
        c=v.view('u1')[:,68:71]
        up=np.maximum(.0,v[:,4])
        if getattr(self,'leaf',False):
            c[:]=np.clip(c*(.739+.44*value)[:,None],0,255)
            return
        base=c*(.769+.471*value+.116*up)[:,None]
        growth=np.minimum(.538,np.maximum(.0,value+.73*up-1.04))
        c[:]=np.clip(base*(1.-.53*growth[:,None])+growth[:,None]*rgb('3d451e'),0,255)

    def fault(self,j,base,size,angle,split,salt=0):
        """Use the native chipped rock hull as the carrier of bedding planes.
        The hull is projected into an irregular heptagonal half-space hull.
        """
        rng=np.random.default_rng(81043+j*653+salt*199)
        kit=g.kits.rocks
        settings=kit.RockOptions()
        settings.seed=34761+j*529+salt*83
        settings.edge_length=(.175,.407,.868)[self.lev]*(1.+.483*min(2,salt))
        settings.weather.erosion_depth=self.style['weather']*.539
        settings.weather.shape_amplitude=.171
        settings.weather.shape_scale=1.623
        settings.weather.chip_count=(7 if salt else 18) if self.lev==0 else 2 if self.lev==1 else 0
        settings.weather.chip_depth=.076
        settings.weather.crack_depth=.045
        settings.weather.crack_width=.068
        settings.layer_strength=.569
        settings.layer_normal=np.array([-.194,1.,.117])
        settings.grain_relief=.021
        settings.max_points=17050
        for attempt in range(6):
            try:
                d=kit.generateRock(np.zeros(3),np.array([2.,2.,2.]),settings)
                break
            except g.GeometryError:
                if attempt==5:raise
                settings.seed+=107
                settings.weather.chip_count//=2
        p=np.array(d.pointPositions(),dtype='d').reshape(-1,3)
        lookup={k:i for i,k in enumerate(d.pointOffsets())}
        triangles=[]
        for k in d.primOffsets():
            idx=[lookup[t] for t in d.primPoints(k)]
            for i in range(2,len(idx)):triangles.append((idx[0],idx[i-1],idx[i]))
        f=np.asarray(triangles)
        x,y,z=p.T
        s=4.326+2.13*math.sin(1.731*j)
        r=np.sum(abs(p)**s,1)**(1./s)
        pieces=[r]
        for k in range(6):
            theta=TAU*(k+rng.uniform(-.174,.174))/6.
            normal=circle(theta)+UP*rng.uniform(-.181,.28)
            pieces.append(p@normal/rng.uniform(.773,1.092))
        pieces.append((y+.137*x-.11*z)/rng.uniform(.823,1.051))
        pieces.append((-y-.121*x+.23*z)/1.087)
        v=p/(np.maximum(.17,np.maximum.reduce(pieces))[:,None]**.874)
        x,y,z=v.T
        layer=y+.233*z-.083*x
        relief=np.zeros_like(y)
        for t in np.linspace(-1.,1.,split):
            offset=t+rng.uniform(-.09,.09)
            width=rng.uniform(.032,.079)
            relief+=rng.uniform(.029,.079)*np.exp(-((layer-offset)/width)**2)
        crack=np.tanh(np.sin(layer*11.917+j)*6.71)*.053
        x+=.056*np.sin(layer*6.93+j)+.077*y+crack*.788
        z+=.121*y+.086*x-.062*np.sin(4.17*x+1.6*j)+crack
        x*=1.-relief
        z*=1.-relief*1.187
        y+=.181*x-.106*z+.037*np.sin(6.3*x-3.84*z+j)
        tilt=ry(angle)@rz(.174*math.cos(1.713*j+salt))@rx(.113*math.cos(.81*j))
        v=v*size@tilt.T
        # Retain broad facets but smooth tessellation across a plane. Crack
        # walls have their own normals at the two lips.
        p=v[f]
        normal=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        normal[(normal*p.mean(1)).sum(1)<0]*=-1.
        n=np.zeros_like(v)
        for i in range(3):np.add.at(n,f[:,i],normal)
        n=unit(n)
        cols=rgb(('9e9581','9a8e79','807e72','918779','8e887b','776c60')[j%6])
        shade=(.827+.127*n[:,1]+.066*np.sin(13.4*layer)+.059*np.cos(31.*layer)-relief*1.97)
        color=cols*shade[:,None]
        if self.lev==0:
            face=normal[:,None,:]
            blend=np.clip(.289+.741*(1.-(face*n[f]).sum(2)),.197,.871)
            shading=unit(n[f]*(1.-blend[...,None])+face*blend[...,None])
            self.m.add(p+base,np.arange(f.size).reshape(-1,3),shading,p[:,:,[0,2]],color[f].reshape(-1,3))
        else:
            self.m.add(v+base,f,n,v[:,[0,2]],color)

    def escarpment(self,j):
        # A main block shears away from a smaller pair at its foot. Avoid
        # floating rocks even when this family is placed on a steep gradient.
        self.fault(j,np.array([.0,-.117,.0]),np.array([.947,1.01,.779]),.031*j,5+j%4)
        if self.lev==2:return
        for k in range(3):
            t=(k-1.)*.713+.141*math.sin(j)
            off=(.0 if j%2 else PI)
            v=ry(off)@np.array([t,-.349+.124*math.sin(k*4.2+j),.513+.139*(k%2)])
            size=np.array([.286+.113*math.sin(k+j),.466+.128*math.cos(j-.71*k),.287+.084*math.cos(j+.55*k)])
            self.fault(j,v,size,off+.16*math.cos(3.12*k),3,k+1)

    def needles(self,j):
        # Separate weathered blades projecting from a tilted bank.
        for k in range(5 if self.lev==0 else 4 if self.lev==1 else 3):
            v=np.array([.367*(k-2),-.144-.171*abs(k-2),.36*math.sin(k*2.61+j)])
            if self.lev==2:v[0]+=.174
            self.fault(j,v,np.array([.379,.86+.37*math.sin(k*3.92+j),.489]),.31*math.cos(k-.041*j),5,k+1)

    def fallen(self,j):
        self.leaf=True
        rng=np.random.default_rng(773+j*6)
        for k in range((23,13,5)[self.lev]):
            a=rng.random()*TAU
            p=circle(a)*rng.uniform(0.,.47)+UP*rng.uniform(.001,.015)
            t=ry(a+.471*k)
            if j==2:
                length=rng.uniform(.11,.247)
                w=length*.188
            else:
                length=rng.uniform(.077,.19)
                w=length*rng.uniform(.29,.619)
            tone=rgb((('bc8b38','af6527','92622e','835921','aa7832'),
                      ('754a24','8c6229','623e20','98441f','57462c'),
                      ('7d7d43','8f6a32','a28142','877b35','634421'))[j][rng.integers(5)])
            s=np.linspace(.0,1.,(12,6,3)[self.lev])[:,None]
            u=np.linspace(-1.,1.,5 if self.lev==0 else 3)[None,:]
            ridge=np.maximum(.0,np.sin(PI*s))
            if j==0:
                margin=.75+.239*np.cos(s*6.77*PI-a*.137)
                outline=(1.+.386*(s-.47))*ridge**.55*margin
            elif j==1:outline=(1.17-.481*s)*ridge**.763
            else:outline=(1.091-.344*s)*ridge**.624
            x=(.03+outline)*w*u*(.913+.063*np.cos(s*10.*PI+a*u))+.117*w*ridge*math.sin(a*2.)
            y=.005*np.sin(s*5.07)+(.012+.007*math.sin(a))*abs(u)*ridge+.013*s*s
            y+=.006*u*ridge*np.sin(4.17*s+a)+.002*np.sin(a+u*8.19)*s
            z=s*length-.071*w*ridge*abs(u)
            q=np.stack((x,y,z),axis=2)@t.T+p
            tint=tone*(.657+.261*s-.081*abs(u)+.082*(u==0.)+.061*np.sin(11.*s+a))[...,None]
            self.m.sheet(q,tint.reshape(-1,3),rough=.798)
            if self.lev==0:
                start=p-.031*t@Z-UP*.004
                self.m.path(np.vstack([start,q[:10,2]+UP*.00096]),
                            np.linspace(.00174,.00038,11),'815530',4)

    def hanging(self,j):
        self.leaf=True
        rng=np.random.default_rng(91271+j*753)
        for i in range((22,14,8)[self.lev]):
            x=rng.uniform(-.974,.974)
            le=rng.uniform(.42,1.59)*(1.-.499*abs(x))
            h=round((19.,12.,7.)[self.lev]*le)
            s=np.linspace(0.,1.,max(h,4))
            phase=rng.uniform(.0,TAU)
            c=np.stack((x+.111*np.sin(7.*s+phase)+.147*s*np.cos(7.21*x),
                       .083-2.74*le*s,-.142-.074*np.cos(5.19*s+phase)-.137*s),1)
            self.m.path(c,np.linspace(.017,.004,len(c)),'4f432a',(5,4,3)[self.lev],rough=.813)
            for k,p in enumerate(c):
                v=ry(-.422+.753*math.sin(1.47*phase+k))@np.array([(-1 if k%2 else 1)*.117,-.136,-.073])
                side=unit(np.cross(v,-Z))*.083
                dye=rgb(('575a26','6e7432','867233','827032','963e18','546229')[rng.integers(6)])
                scale=rng.uniform(.771,1.48)*(.969-.39*k/len(c))
                if self.lev:scale*=1.51
                # Emboss the keel. The petiole is fixed to the runner, even
                # when the margin lifts in a crosswind.
                t=np.linspace(.0,1.,(7,5,3)[self.lev])[:,None]
                u=np.linspace(-1.,1.,(5,3,3)[self.lev])[None,:]
                lobes=np.maximum(.0,np.sin(t*PI))**.683*(1.26-.681*t)
                lobes*=1.+.147*np.cos(5.76*PI*t+phase*.199)
                bend=np.sin(t*PI)*(.049-.033*abs(u))+.01*t
                grid=(p+(1.31*scale*t)[...,None]*v+
                      scale*((lobes+.03)*u)[...,None]*side-bend[...,None]*Z)
                tint=dye*scale**.33*(.679+.27*t+.117*(u==.0)+.077*u)[...,None]
                wiggle=np.broadcast_to(t,grid.shape[:2]).ravel()*.217*k/len(c)
                wind=np.stack((wiggle,np.full_like(wiggle,phase)),1)
                self.m.sheet(grid,tint.reshape(-1,3),rough=.819,at1=(.819,1.),at3=wind)

if __name__=='__main__':
    root=Path(sys.argv[2])
    style=json.loads((root/'Salt.json').read_text())['parameters']
    objects=[('ledge%d'%j,113,lambda a,j=j:a.escarpment(j)) for j in range(6)]
    objects+=[('rim%d'%j,113,lambda a,j=j:a.needles(j)) for j in range(2)]
    objects+=[('carpet%d'%j,111,lambda a,j=j:a.fallen(j)) for j in range(3)]
    objects+=[('vine%d'%j,108,lambda a,j=j:a.hanging(j)) for j in range(2)]
    write_modules(root,style,objects,20,'Fells',Quarry)

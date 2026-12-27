"""Adapt the three orders of the drowned coast to real terrain and play space.

No backdrops. The distant houses and towers occupy the actual sea islands. On
the mainland only, new solids also contribute to the authoritative TD bounds.
"""
import math
from collections import defaultdict
import numpy as np
from geometry import ry, X, Z, UP, PI, TAU
from survey import sample
from marches import *
from highland import install_coast, heath_height

class Works:
    def __init__(self,folder,surface):
        install_coast(surface['height'])
        self.sur=surface
        self.folder=folder
        self.rng=np.random.default_rng(311277)
        self.rows=defaultdict(list)
        self.bounds=[]

    def set(self,key,pos,th=0.,scale=1.,height=None,depth=None):
        self.rows[key].append((*pos,th,scale,height or scale,depth or scale))

    def round(self,p,r,h,deep):
        x,y,z=p
        edges=np.linspace(-r,r,7)
        for a,b in zip(edges,edges[1:]):
            q=math.sqrt(max(.001,r*r-min(abs(a),abs(b))**2))
            self.bounds.append((x-q,x+q,z+a,z+b,y-deep,y+h))

    def bar(self,p,side,height,depth,deep=2.):
        x,y,z=p
        self.bounds.append((x-side,x+side,z-depth,z+depth,y-deep,y+height))

    def priory(self):
        put=self.set
        ctr=np.array(VESPERS)
        for s in (-1.,1.):
            for i in (-1,0,1):
                if i*s<=0 or s<0:
                    h=12.683 if i!=1 and not (s==1 and i==0) else 6.216
                    put('clerestory',ctr+(s*7.416,h,i*7.18),-s*PI*.5,1.,1.034,.861)
                if s>0 and i==1:
                    put('battle',ctr+(s*7.416,6.426,i*7.18),-s*PI*.5,1.161)
                if (s,i)!=(-1.,0):
                    put('battle',ctr+(s*15.924,6.227,i*7.18),-s*PI*.5,1.189,.912,.886)
            for k,dz in enumerate((-10.77,-3.59,3.59,10.77)):
                if (k==3 and s==1) or (k==1 and s<0):continue
                # Two springs of the same buttress are 8.51 m apart.
                put('flier',ctr+(s*11.68,6.97,dz),PI if s>0 else .0,1.006,1.08,.784)
                put('fleche',ctr+(s*15.923,5.933,dz),.0,.834,1.16,.798)
            for j in (-1.,1.):
                y=22.221 if j==s else 13.111
                p=ctr+np.array((s*13.23,y,j*12.77))
                put('openwork',p,.189,.748,.961,.724)
                put('pennant' if s==j else 'standard',p+Z*(j*2.27)-UP*1.041,.0 if j<0 else PI,.684,1.593,.756)
                put('fleche',ctr+(s*7.414,12.37,j*15.418),.191,.814,1.127,.822)
                put('censer',ctr+(s*4.117,-.16,j*15.91),-s*.61,.734,.763,.711)
                put('censer',ctr+(s*6.93,-.15,j*9.788),.61,.681,.672,.69)
                put('battle',ctr+(s*5.781,11.918 if j<0 or s>0 else 8.705,j*15.389),
                    PI if j>0 else .0,.561,.749,.851)
            put('standard',ctr+(s*4.119,12.39,-16.687),.0,.658,1.488,.631)
            put('spar',ctr+(s*14.934,.0,-11.59),-s*1.12,.718,.847,.749)
        for j in (-1.,1.):
            for k in (-1.,1.):
                put('flier',ctr+(j*3.63,11.217,k*15.32),PI if j>0 else .0,.851,.992,.789)
        # The landside approach leads to two high shores. Disused moorings
        # appear between the water and the outer wall, never inside the bells.
        for j in (-1.,1.):
            for k in (-1.,1.):
                x,z=ctr[0]+j*19.233,ctr[2]+k*17.31
                p=np.array((x,heath_height(x,z)-.21,z))
                put('spar',p,-j*PI*.5,.82)
                self.bar(p,.19,3.9,.19)

    def raised(self):
        put=self.set
        # Narrow spires on the existing top battlements, wide clear landing.
        home=np.array(LIGHTHOUSE)
        for j in range(20):
            a=j*TAU/20.
            if abs(a-PI)<.48:continue
            p=home+ry(a)@Z*6.11+UP*39.
            if j%3==0 or j in (1,19):put('fleche',p,a,.457,1.026 if j%2 else .661,.446)
            if j in (0,3,6,13,16):
                put('standard',p+ry(a)@Z*.623+UP*.284,a+PI,.86,1.461,.623)
        for i in range(8):
            a=TAU*(i+.5)/8.
            for k in (0,1,2):
                if k==0 and i%2:continue
                p=home+ry(a)@Z*5.613+UP*(9.934+k*13.)
                put('battle',p,a+PI,.724,.583,.624)
        for i,p in enumerate((ARMILLARY,STARFALL)):
            for j in range(12 if not i else 17):
                if i and j in (0,4,8,9,12,13):continue
                a=TAU*j/17. if i else SIGHT_PIERS[j]
                pos=np.array(p)+ry(a)@Z*(17.1 if i else 13.9)
                if not i:
                    put('fleche',pos+UP*(9.43 if j%3!=1 else 15.296),a,.752,.734 if j%3!=1 else .95,.693)
                    if j not in (0,2,6,8,11) and j%3==2:
                        u=a+PI/12.
                        put('clerestory',np.array(p)+ry(u)@Z*13.411+UP*11.198,u+PI,.994,.681,.663)
                else:
                    put('fleche',pos-UP*.158,a+PI,.863,.837+.287*math.cos(j*3.42),.842)
                    if j in (1,3,5,11,14,16):
                        put('standard',pos+ry(a)@Z*(-1.024)+UP*4.37,a,1.09,.916,.946)
                put('censer',pos-ry(a)@Z*(1.452 if i else .932)-UP*.098,a,.47,.67,.54)
        # A watch chapel at the edge of each stop, with the doors left clear.
        for j,(location,height,dx,dz) in enumerate((
                (RELAY,22.,-9.32,7.2),(QUARRY,19.,10.71,10.23),
                (BEARINGS,26.,-9.66,6.54),(FORD,14.,8.51,8.61))):
            u,y,v=location
            for s in (-1.,1.):
                p=np.array(location)+(s*5.171,.0,3.92)
                put('fleche',p+UP*9.648-Z*1.372,-s*.2,.918,1.129+.351*s,.829)
                put('battle',p-X*s*2.117+UP*11.484-Z*1.361,.0,1.018,1.12,.644)
                put('censer',p-UP*.156-Z*2.246,.0,.732)
            if j!=3:
                put('clerestory',np.array(location)+(0.,11.32,4.019),.0,1.617,.73 if j==1 else 1.128,.871)
            x,z=u+dx,v+dz
            low=heath_height(x,z)
            q=np.array((x,low+height-1.741,z))
            put('openwork',q,.311,.763,.81 if j%2 else 1.28,.791)
            put('standard' if j%2 else 'pennant',q+UP*.937-Z*2.724,.0,1.141,1.794,.946)
        for j in (1,3,5,7,9):
            a=j*PI/6.
            pos=np.array(WINDMILL)+ry(a)@Z*4.521
            put('pennant',pos+UP*9.29,a+PI,.617,.979,.667)
            if j in (1,3,9):put('censer',pos-UP*.1,a,.782)
        for s in (-1.,1.):
            if s<0:put('spar',np.array(QUARRY)+(10.79,1.252,-4.34),.0,1.67,2.307,1.319)
            # Stanchions sit outside the billowing hem, their crosspieces
            # carry the suspension bars from beyond the upper corners.
            put('pennant',np.array(SALT_TOMB)+(s*5.,8.23,-5.774),.0,1.411,1.566,1.041)
            put('spar',np.array(SALT_TOMB)+(s*6.632,-.277,-5.392),.0 if s>0. else PI,.957,1.979,.804)
        for j,(u,y,v) in enumerate(HEARTHS):
            for k in (-1.,1.):
                x,z=u+.61*k,v-.467
                put('censer',(x,heath_height(x,z)-.017,z),k*.711,.397,.443,.401)
        for k,(u,y,v) in enumerate(RELIC_SITES):
            a=k*1.241
            x,z=u-1.08*math.sin(a),v-1.08*math.cos(a)
            put('censer',(x,heath_height(x,z)-.046,z),a,.37,.446,.375)

    def roadwater(self):
        put=self.set
        missing=(-15,-11,-6,-3,1,2,3,4,10,16,18)
        for j in range(-14,18):
            if j in missing:continue
            u=12.1*j+4.451
            if heath_height(u,-244.)>76.:continue
            for s in (-1.,1.):
                p=np.array((u+3.036*s,90.23,-244.+s*1.483))
                put('battle',p,PI if s>0 else .0,1.003,.711,.877)
                x=u+s*6.05
                loc=np.array((x,89.,-244.))
                if j+s not in missing and s<0:continue
                if j+s in missing:
                    if j in (-7,-4,0,5,9,15):
                        put('openwork',loc+UP*1.02,.0,.81,1.3,.887)
                        put('standard',loc-Z*1.947,.0,1.163,1.61,1.)
                    put('flier',loc-X*s*2.964+UP*.745,PI if s>0 else .0,.706,.671,1.038)
                else:
                    put('fleche',loc+UP*.532-Z*.93,.0,.772,.776,.787)
                    if j%3==1:
                        put('pennant',loc-Z*1.871-UP*1.83,.0,.897,2.351,.984)
            if j in (-12,-9,-8,-2,6,7,11,12,14):
                put('clerestory',(u,89.981,-244.415),.0,1.683,.739 if j%3 else 1.001,1.487)
        # Setbacks over each occupied bay of the tide gate. The promenade is
        # at y=85.6. No pendant is positioned in the 2.18 m jump or the gate.
        for x in (-50.76,-42.86,-31.37,-21.91,10.461,23.317,31.47):
            put('standard',(x,83.693,-594.638),.0,.903,1.661,1.)
            put('censer',(x,85.574,-593.712),.0,.752,.874,.638)
        for u,v,h,r in ((-43.21,-603.61,72.81,.854),(24.6,-602.87,69.34,.863)):
            with np.load(self.folder/'Salt.npz') as kit:
                height,n=kit['drum_size']
            for j in range(int(n)):
                a=(j+.5)*TAU/n
                if j in (1,5,8):
                    center=np.array((u,h,v))+ry(a)@Z*6.632*r
                    put('standard',center+UP*(height*.742)*r,a+PI,1.474,2.278,1.062)
                if j in (0,1,3,4,6,7,8):
                    center=np.array((u,h,v))+ry(a-PI/n)@Z*6.221*r
                    put('fleche',center+UP*height*.952*r,a+PI,.663,1.106,.761)
        for x in (-1.,1.):
            put('standard',(x*12.93,109.722,201.623),.0,1.734,3.584,1.09)
            put('fleche',(x*13.09,103.5,202.931),.0,1.7,2.27,1.83)
            put('openwork',(x*13.22,113.367,204.62),.0,1.241,1.812,1.12)

    def wards(self):
        """Put the doors and their matching camera hulls on the graded sites."""
        lots=self.sur['settlements']
        put=self.set
        for region,k,tower,x,y,z,a,scale,sy in lots:
            if tower:
                p=np.array((x,y-.59*scale,z))
                put('bastion',p,a,scale,sy,scale)
                self.round(p,3.963*scale,20.12*sy,12.*sy)
                if region%4!=1 or k==1:
                    put('openwork',p+UP*19.84*sy,a,1.285*scale,sy*1.167,1.3*scale)
                if k==1:
                    put('standard',p-ry(a)@Z*3.853*scale+UP*17.551*sy,a,1.21*scale,2.18*sy,1.077*scale)
            else:
                p=np.array((x,y+.157-.597*sy,z))
                put('storehouse',p,a,scale,sy,scale)
                self.bar(p,scale*(6.45 if a else 3.69),sy*9.671,scale*(3.69 if a else 6.45),sy*12.687)
                if k%2==0:
                    put('pennant' if region<3 else 'standard',
                        p-ry(a)@Z*6.551*scale+UP*6.693*sy,a,.974*scale,.764*sy,.641*scale)
        print('Mainland keeps and houses',len(lots),flush=True)

    def strait(self):
        put=self.set
        rng=self.rng
        packed=0
        with np.load(self.folder/'Archipelago.npz',allow_pickle=False) as data:
            for i,(cx,cz,a,w,d,high) in enumerate(data['masses']):
                if i not in (0,2,5,7,9,10,11,13,15,17,19):continue
                p=data['mass%d'%i][:,:,:3].reshape(-1,3)
                # An enclosed harbour with crenellated towers about the exposed
                # saddle. Buildings step down the hill towards the mainland.
                across=ry(a)@X
                inward=ry(a)@Z
                if np.dot([cx,0.,cz+345.],inward)>0.:inward=-inward
                centers=[]
                for row in range(4):
                    for j in range(-9,10):
                        q=(cx,0.,cz)+across*(w*(j*.038+.026*(row%2))-.066*w)+inward*(d*(.006+.068*row))
                        tide=(p[:,0]-q[0])**2+(p[:,2]-q[2])**2
                        closest=p[tide.argmin()]
                        if closest[1]<18.4:continue
                        tower=(row==0 and j%2==0) or (j in (-8,7,2) and row==2)
                        sc=rng.uniform(1.07,2.31)*(1.14 if i<=8 else 1.)
                        if row==0 and abs(j)<3:sc*=1.38
                        if not tower:sc*=.738
                        reach=sc*(4.16 if tower else 6.47)
                        if reach>21.4:continue
                        if any((x-q[0])**2+(z-q[2])**2<(.86*(r+reach))**2 for x,z,r in centers):continue
                        h=p[tide<reach**2,1]
                        if not len(h) or np.ptp(h)>sc*(17.7 if tower else 9.711):continue
                        base=min(h.mean(),h.min()+sc*8.83)
                        if base<13.:continue
                        centers.append((q[0],q[2],reach))
                        q[1]=base-.741*sc
                        tilt=a+(PI*.5 if j%4==2 and not tower else .0)
                        ym=sc*rng.uniform(.968,1.371)
                        if tower:
                            if abs(j)<3:ym*=1.44
                            put('bastion',q,tilt,sc,ym,sc)
                            if j%4!=0:put('openwork',q+UP*19.88*ym,tilt,sc*1.33,ym*1.114,sc*1.33)
                            if abs(j)<3:put('fleche',q+UP*23.12*ym,tilt,sc*2.181,ym*2.619,sc*2.147)
                        else:put('storehouse',q,tilt,sc,ym,sc)
                packed+=len(centers)
        print('Offshore citadels',packed,flush=True)

def dominion(folder,surface):
    d=Works(folder,surface)
    d.priory()
    d.raised()
    d.roadwater()
    d.wards()
    d.strait()
    # Stone, vertical timber grain and forged iron share a transform, but
    # each needs its own surface and mip chain right up to the door ring.
    for key in ('gatewood','gateiron'):
        d.rows[key]=d.rows['storehouse']
    return d.rows,d.bounds

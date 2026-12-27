"""The tide court armourers. Local +Z forward, +Y up, metric rest pose.

Inlay, chain, piping, hand-sewn leather and hammered edges are independent
meshes. The four silhouettes have different proportions, hand items and cloth.
"""
from geometry import *
from dataclasses import dataclass

PLATE=dict(metal=.806,rough=.431,depth=.811)
RIM=dict(metal=.854,rough=.311,depth=.441)
BRASS=dict(metal=.831,rough=.437,depth=.651)
WAX=dict(metal=.079,rough=.749,depth=.884)
LEATHER=dict(metal=.0,rough=.627,depth=.984,mat=26)
RAG=dict(metal=.0,rough=.912,depth=.681,mat=25)
POLISH=dict(metal=.864,rough=.239,depth=.184)
FACE=rx(PI*.5)
TAR='292626'
IRIS='2b555d'
COLD='8c9693'
DARK='483d34'
SALT='a79a84'
SUEDE='604536'
CLAY='7a4931'
STEEL='a4adae'
PALE='c8b797'
QUARTZ='ebdbaf'
SOOT='252322'
METEOR='423739'
WOAD='2c4d50'
DUSK='252528'
BLOOD='64211d'
GRAVE='5a5b4a'
GARNET='8b1711'
EMBER='ff6a1d'

@dataclass
class Outfit:
    slot:int
    waist:float
    chest:float
    limb:float
    plate:str
    dark:str
    hem:str
    lining:str
    silk:str
    gem:str
    fur:str

ORDERS={
 'exile':Outfit(0,.967,.941,.89,'8c948f','474948','997644','402622','752c24','783223','928069'),
 'regent':Outfit(1,1.013,1.147,1.059,'888579','444743','b39459','20231d','2c4b47','91cab5','afa591'),
 'smith':Outfit(9,1.36,1.337,1.294,'74554a','423833','a36b3d','282228','402321','ff5412','403835'),
 'eater':Outfit(10,1.073,1.229,1.113,'74636a','342b31','af8757','281c21','3b2936','fe611b','523f35')
}

def pose_base(role):
    return 560 if role=='eater' else 152+ORDERS[role].slot*24

def path_lerp(ctrl,count):
    # Interpolating Catmull-Rom, clamped end tangents.
    a=np.asarray(ctrl)
    k=np.linspace(0.,len(ctrl)-1,count)
    i=k.astype(int).clip(max=len(a)-2)
    f=(k-i)[:,None]
    w,x,y,z=a[(i-1).clip(min=0)],a[i],a[i+1],a[(i+2).clip(max=len(a)-1)]
    return x+.5*f*((y-w)+f*((2.*w-5.*x+4.*y-z)+f*(3.*x-3.*y-w+z)))

def circle(angle):
    return np.array([math.sin(angle),0.,math.cos(angle)])

def stem(t):
    return np.array((math.cos(t),0.,-math.sin(t)))

def faceplate(p,depth,width,n):
    return np.array([(x*width,y*depth,z) for x,y,z in p]).reshape(n,-1,3)

class Bench:
    def __init__(self,name):
        self.name=name
        self.suit=ORDERS[name]
        self.base=pose_base(name)
        self.hero=name=='exile'
        self.stag=name=='regent'
        self.ash=name=='smith'
        self.star=name=='eater'
        self.m=Model()
        self.m.zone=2
        self.rng=np.random.default_rng(self.base+5131)
        self.g=self.suit.hem
        self.d=self.suit.dark
        self.c=self.suit.plate
        self.w=self.suit.silk
        self.eye=self.suit.gem
        self.iron=28 if self.ash else 27
        self.focus(0)

    def focus(self,part,t=None):
        self.m.at(joint=self.base+part,mat=t or self.iron)

    def rib(self,knots,width,tint=None,n=6,steps=0,**props):
        if steps:
            pts=path_lerp(knots,steps)
            if not np.isscalar(width):
                width=np.interp(np.linspace(0,1,steps),np.linspace(0,1,len(width)),width)
        else:pts=knots
        self.m.path(pts,width,tint or self.g,n,**(props or RIM))

    def pin(self,p,r=.009,dye=None,**prop):
        self.m.ball(p,(r,r,r) if np.isscalar(r) else r,dye or self.g,7,**(prop or RIM))

    def disk(self,p,normal,radius,width,color=None,n=24,**prop):
        h=unit(np.array(normal))
        x=unit(np.cross(h,UP if abs(h[1])<.941 else X))
        self.m.torus(p,radius,width,color or self.g,np.column_stack((x,h,np.cross(x,h))),n,6,**(prop or RIM))

    def flute(self,y,w,d,high=.012,c=None,z=.0,x=.0,k=36):
        self.m.profile([(y-high*.67,w-.004,d-.004),(y-high*.4,w,d),
                    (y+high*.357,w,d),(y+high*.54,w-.003,d-.003)],c or self.g,k,x,z,**RIM)

    def leaf(self,start,direction,across,c=None,curl=.51,bend=None,large=False,**prop):
        axis=unit(np.cross(direction,across)) if bend is None else np.asarray(bend)
        t=np.linspace(.0,1.,13 if large else 7)[:,None]
        u=np.linspace(-1.,1.,7 if large else 5)[None,:]
        canopy=(.016+np.sin(PI*t)**.72)*(1.+.092*np.cos(t*27.))
        x=canopy*u
        y=np.sin(PI*t)*(.19+.429*(1.-abs(u)))+curl*(t*t-.287*t)
        q=start+direction*t[...,None]+x[...,None]*across+(np.linalg.norm(across)*y)[...,None]*axis
        if isinstance(c,str) or c is None:c=rgb(c or self.g)
        col=np.asarray(c)*(.681+.276*t+.264*(1.-abs(u)))[...,None]
        self.m.sheet(q,col.reshape(-1,3),(.106,.347),**(prop or BRASS))
        return q

    def chain(self,track,radius,h,shade=None,n=11,facing=False):
        # Pairs of alternate rings are turned by ninety degrees.
        line=np.asarray(track)
        path=np.cumsum([0.]+list(np.linalg.norm(np.diff(line,axis=0),axis=1)))
        nodes=max(2,round(path[-1]/(radius*1.413)))
        u=np.linspace(0.,path[-1],nodes)
        stations=np.stack([np.interp(u,path,t) for t in line.T],1)
        for j,(p,t) in enumerate(zip(stations,unit(np.gradient(stations,axis=0)))):
            x=unit(np.cross(t,Z if abs(t[2])<.841 else X))
            a=x if (j+facing)%2 else unit(np.cross(x,t))
            self.disk(p,a,radius,h,shade or self.g,n=n,**BRASS)

    def mark(self,p,r,turn=I,spikes=8,gem=None):
        # Gilt sunburst with a translucent cabochon, engraved doubled lip.
        center=np.asarray(p)
        tip=turn@Z
        face=turn@FACE
        m=self.m
        for rad,thick,dye,width in ((1.,.097,self.g,.0),(.873,.036,PALE,.052),(.489,.078,self.g,.016)):
            m.torus(center+r*width*tip,r*rad,r*thick,dye,face,32,6,**BRASS)
        for k in range(spikes):
            v=turn@rz(k*TAU/spikes)
            base=center+v@UP*.443*r
            self.leaf(base,v@UP*r*.55,v@X*.151*r,self.g if k%2 else SALT,bend=tip)
        glow=.619 if self.star or self.ash else .117
        m.rod(center-tip*r*.149,center+tip*r*.041,r*.479,self.d,13,**PLATE)
        m.ball(center+tip*r*.122,(r*.419,r*.419,r*.251),gem or self.eye,12,mat=3,metal=.633,glow=glow,rough=.211)

    def shoes(self):
        m=self.m
        k=self.suit.limb
        for i,s in enumerate((-1.,1.)):
            # Leather chausses. Cuisses overlap the upper knee defence.
            self.focus(3+i)
            m.profile([(-.464,.074*k,.09*k),(-.393,.084*k,.093*k),(-.288,.103*k,.114*k),
                (-.148,.116*k,.135*k),(-.019,.118*k,.119*k),(.05,.093*k,.107*k)],
                '433834',18,**LEATHER)
            for j in range(3):
                y=-.366+.081*j
                w=k*(.096+j*.009)
                m.profile([(y-.011,w-.017,w),(y,w,w+.022),(y+.021,w-.006,w+.021),
                    (y+.079,w-.011,w+.016),(y+.11,w+.003,w+.014)],self.d if j==1 else self.c,22,**PLATE)
                self.flute(y,w+.001,w+.022,.006,CLAY if self.ash else self.g,k=22)
            self.focus(5+i)
            # The greave, seams, buckles and straps share one fluted surface.
            # The stocking must stay INSIDE the metal even on thin builds.
            m.profile([(-.434,.057*k,.062*k),(-.412,.061*k,.064*k),
                       (-.362,.052*k,.052*k),(-.225,.061*k,.061*k),
                       (-.139,.066*k,.072*k),(-.064,.068*k,.071*k),
                       (.026,.067*k,.066*k)],'33251f',20,tile=.51,**LEATHER)
            stations=np.array([(-.404,.075,.084,.004),(-.395,.074,.081,.005),
                    (-.377,.069,.076,.006),(-.337,.066,.074,.004),
                    (-.281,.075,.083,-.002),(-.212,.086,.096,-.011),
                    (-.176,.091,.102,-.013),(-.139,.091,.101,-.009),
                    (-.092,.083,.092,.003),(-.065,.08,.087,.001)])
            def shin(y,t,bias=0.):
                y,t,bias=np.broadcast_arrays(y,t,bias)
                w,d,z=[np.interp(y,stations[:,0],c) for c in stations.T[1:]]
                front=np.maximum(0.,np.cos(t))
                chisel=.021*front**17+.0024*np.cos(t*16.)*front**3
                flare=.006*s*np.sin((y+.404)*8.6)
                return np.stack((flare+(w*k+bias)*np.sin(t),y,
                                 (z+chisel)*k+(d*k+bias)*np.cos(t)),axis=-1)
            a=np.linspace(-PI,PI,41)[None,:]
            def sheath(y,t,fill,bias=0.,**opts):
                p=shin(y,t,bias)
                n=-grid_normal(p)[0]
                n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
                m.sheet(p,fill,normal=n,uv=metric_uv(p,.59),**opts)
            sheath(stations[:,0,None],a,self.c,**PLATE)
            for h,half,col in [(-.396,.007,self.g),(-.352,.009,SUEDE),(-.249,.008,SUEDE),
                                (-.142,.011,SUEDE),(-.079,.009,self.g)]:
                leather=col==SUEDE
                y=h+np.array([-1.,-.74,.66,1.])[:,None]*half
                sheath(y,a,col,np.array([-.0008,.0058,.0057,-.0008])[:,None],
                       **(LEATHER if leather else BRASS))
                if leather:
                    u=1.298*s
                    q=shin(h,u,.008)
                    axis=stem(u)
                    normal=circle(u)
                    pts=[q+axis*du+UP*dv for du,dv in
                         ((-.018,-.011),(-.018,.011),(.018,.011),(.018,-.011),(-.018,-.011))]
                    self.rib(pts,.0028,self.g,5)
                    self.rib([q+.011*axis+normal*.002,q-.009*axis],.0025,self.g,5)
                    self.pin(shin(h,u-.45*s,.0063),.0045)
                    self.pin(shin(h,-u,.006),.0049)
            hv=np.linspace(-.395,-.074,17)
            self.rib(shin(hv,.0,.0045),.0047,self.g,n=6)
            for a in (-.416,.416):
                self.rib(shin(hv,a,.0012),.0025,self.d,n=4)
            for side in (-1.,1.):
                tip=shin(-.178,side*.548,.005)
                t=np.linspace(0.,1.,11)
                vine=shin(-.301+.123*t,side*(.072+.476*t**1.74),.0053)
                self.rib(vine,.0029,self.g,n=5)
                self.pin(tip,.0048)
                self.leaf(vine[6],tip-vine[6],stem(side*.36)*.007,self.g,
                          bend=circle(side*.44),curl=.25)
            # Fluted knee cups and characteristic leaf-shaped fans off the side.
            m.ball((0.,-.006,.045*k),(.107*k,.107*k,.101*k),self.c,16,**PLATE)
            self.disk((0.,0.,.109*k),Z,.079*k,.007)
            self.leaf(np.array((0.,-.103,.134*k)),UP*.208,X*.056,self.g,.023,Z)
            self.leaf(np.array((.056*s,-.04,.081)),X*s*.119+UP*.119-Z*.12,UP*.064,self.d,.5,s*X,True)
            for j in range(4):
                self.pin((.088*k*s,.049-.032*j,.091*k),.007)
            # Last the boot across the foot, from the heel to a closed toe.
            # Both the curved sole and the five overlapping lames are cut
            # from these same sections, including the asymmetry of the toe.
            self.focus(7+i)
            shoe=np.array([(-.109,.001,.007),(-.106,.032,.067),(-.095,.056,.102),
                    (-.073,.072,.127),(-.036,.076,.15),(.003,.077,.161),(.034,.075,.148),
                    (.066,.076,.128),(.103,.079,.105),(.137,.082,.088),(.172,.081,.078),
                    (.202,.073,.065),(.229,.061,.054),(.246,.048,.042),
                    (.257,.032,.031),(.263,.014,.014),(.265,.001,.002)])
            def last(z,t,extra=0.):
                z,t,extra=np.broadcast_arrays(z,t,extra)
                w,h=[np.interp(z,shoe[:,0],c) for c in shoe.T[1:]]
                x=(w*k+extra)*np.sin(t)-s*.008*np.clip((z-.09)*6.,0.,1.)**2
                y=-.078+(h+extra)*np.maximum(0.,np.cos(t))**.78
                return np.stack((x,y,.034+(z-.034)*k),-1)
            angles=np.linspace(-PI*.5,PI*.5,19)[None,:]
            vamp=last(shoe[:,0,None],angles)
            m.sheet(vamp,'382c27',uv=metric_uv(vamp,.39),**LEATHER)
            # Taper the welt into a solid, slightly raised heel with a
            # full outsole. The old open elliptical bottom showed sky in rolls.
            perim=np.concatenate((vamp[:,0],vamp[::-1,-1],vamp[:1,0]))
            hub=Z*.066-UP*.078
            rim=perim-hub
            spread=unit(rim*np.array([1.,1.,.326]))
            edge=perim+spread*.006
            sole=np.stack((hub+.945*rim-.028*UP,edge-.024*UP,edge-.012*UP,
                           edge+.001*UP,perim+.004*UP))
            n,t=grid_normal(sole)
            if (rim*n[1]).sum()<0.:n*=-1.
            m.sheet(sole,'271f1b',normal=n,uv=metric_uv(sole,.337),**LEATHER)
            self.rib(edge-.002*UP,.0029,CLAY,n=5,**LEATHER)
            bottom=np.stack((sole[0,:len(shoe)],sole[0][-2:len(shoe)-1:-1]),1)
            m.sheet(bottom,'211e1b',normal=-UP,uv=bottom[:,:,[0,2]]/.22,**LEATHER)
            # Raised leading lip, gold edging, pin heads and darker return
            # along the underside of each articulation. Tip wraps over the end.
            for j,(lo,hi) in enumerate(((.026,.081),(.076,.124),(.119,.166),
                                        (.161,.204),(.199,.265))):
                z=[lo-.002,lo,lo+.005,(lo+hi)*.5,hi-.009,hi,hi+.001]
                h=[.0,.007,.009,.009,.011,.013,.002]
                if j==4:
                    z=[lo-.002,lo,.208,.219,.231,.244,.251,.257,.263,.265]
                    h=[.0,.007,.009,.009,.009,.009,.009,.008,.006,.001]
                q=last(np.array(z)[:,None],angles,np.array(h)[:,None])
                m.sheet(q,self.c if j!=1 else self.d,uv=metric_uv(q,.423),**PLATE)
                self.rib(q[-2 if j!=4 else 2],.0032,self.g,n=5)
                for ix in (1,-2):self.pin(q[3,ix],.0052)
                self.rib(q[1:-1,9]+UP*.0008,.0023,self.g,n=5)
            for side in (-1,1):
                self.rib(last(np.linspace(-.092,.026,11),side*1.115,.002),
                         .0039,self.g,n=5)
            # Ankle gaiter ends beneath the lower lip of the greave.
            m.profile([(-.032,.064*k,.08*k,.0),(.003,.075*k,.081*k,.0),
                        (.034,.073*k,.075*k,.0),(.084,.065*k,.064*k,.0)],
                        '352e2a',24,tile=.41,**LEATHER)
            self.flute(.014,.078*k,.082*k,.012,self.d,k=25)
            self.flute(.023,.078*k,.081*k,.006,self.g,k=25)
            self.pin((s*.078*k,.015,.0),.011)

    def hips(self):
        m=self.m
        self.focus(0)
        size=self.suit.waist
        w=.202*size
        d=.159*size
        # Padded layered gambeson with a saddle cut into the front hem.
        def drape(p,i,t):
            fold=(np.sin(t*13.+i*.139)+.51*np.sin(t*21.-i*.21))*max(.084,1.-.207*i)
            p[:,0]+=.017*fold*np.sin(t)
            p[:,2]+=.014*fold*np.cos(t)
            p[:,1]+=(.151*np.maximum(.0,np.cos(t))**11+.019*np.sin(8.*t))*max(.0,1.-.23*i)
            return p
        length=.351 if self.hero else .51 if self.stag else .452
        m.profile([(-length,w*1.381,d*1.27),(-length+.022,w*1.36,d*1.256),(-.307,w*1.24,d*1.22),
            (-.184,w*1.081,d*1.076),(-.027,w*.923,d*.891),(.139,w*.811,d*.81)],self.suit.lining,74,warp=drape,**RAG)
        for j in range(3):
            p=.053*j-.021
            w0,d0=w*(1.047-.043*j),d*(1.018-.027*j)
            m.profile([(p,w0-.009,d0-.011),(p+.006,w0,d0),(p+.041,w0-.007,d0-.007),
                       (p+.059,w0-.012,d0-.011)],self.c if not j%2 else self.d,32,**PLATE)
            self.flute(p+.009,w0+.002,d0+.002,.007,self.g if j==2 else self.d,k=28)
        for sign in (-1.,1.):
            # Curved overlapping tassets. Each lame is supported by two
            # leather straps and sits at its own radius over the next one.
            for j in range(5):
                a=np.linspace(.176,1.839,22)*sign
                dx=w*(1.094+.073*j)
                dz=d*(1.076+.078*j)
                y=-.057-j*.054-.054*np.sin(.77*a)**2
                y+=.021*np.cos(5.*a)*(.314+.686*j/5.)
                line=np.stack((dx*np.sin(a),y,dz*np.cos(a)),1)
                med=unit(line-line[:,1:2]*UP)
                grid=np.stack([line-UP*.036-med*.013,line-UP*.032+med*.005,line-UP*.011,
                              line+UP*.025-med*.006,line+UP*.062-med*.012])
                m.sheet(grid,self.d if j%2 else self.c,(.46,.18),**PLATE)
                self.rib(line-UP*.028+med*.008,.0051 if j%2 else .0068,self.g if j%2 else SALT,n=5)
                for k in (1,6,18):self.pin(line[k]+med[k]*.004,.0067)
            for ang in (.43,1.32):
                p=np.array([w*math.sin(ang)*sign,.021,d*math.cos(ang)])
                self.rib([p*np.array((1.051,1,1.096)),p*1.139-UP*.143,p*1.272-UP*.34],
                         .013,SUEDE,steps=10,**LEATHER)
            # Two broken silk tabs between the metal guards.
            t=np.linspace(.0,1.,26)[:,None]
            u=np.linspace(-1.,1.,13)[None,:]
            tail=(.591 if self.stag else .452) if sign>0 else (.524 if self.ash else .391)
            # Feed both ends under the belt, then flare out over the fauld.
            drop=np.clip(t/.21,.0,1.)
            y=-(tail+.053)*t-.014+.066*t**6*(u+.19*np.cos(8.*u))
            x=sign*(.064+.08*t+.015*np.sin(5.*t))+(.063+.029*drop)*u
            belt=(d+.018)*np.sqrt(1.-np.minimum(.96,(x/(w+.022))**2))
            z=belt*(1.-drop)+(d+.057+.062*t+.016*np.cos(7.*u+3.2*t)-.031*u**2)*drop
            grid=np.stack((x,y,z),2)
            tones=rgb(self.w)*np.broadcast_to(1.-.473*t,y.shape)[...,None]
            m.sheet(grid,tones.reshape(-1,3),(.31,.93),mat=23,rough=.9,depth=.748,
                    at3=np.broadcast_to(np.stack(np.broadcast_arrays(.13*t,u*.14),2),y.shape+(2,)).reshape(-1,2))
            self.rib(grid[:,1]+Z*.003,.0035)
            self.rib(grid[:,-2]+Z*.003,.0044)
            for side in (-3,2):
                self.pin(grid[3,side]+Z*.002,.0058)
        m.profile([(-.032,w+.026,d+.026),(.053,w+.023,d+.027)],'533226',36,tile=.47,**LEATHER)
        self.flute(-.031,w+.026,d+.027,.006,TAR)
        self.flute(.047,w+.028,d+.029,.008,TAR)
        for a in np.linspace(-1.81,1.81,29):
            q=circle(a)*np.array((w+.028,1.,d+.029))
            self.pin(q+UP*.011,.0065)
        self.mark((0.,.014,d+.044),.078,spikes=10)
        if self.hero:
            # Freely pivoting frog. The point of suspension remains on the
            # hip even when a shoulder roll swings the steel tip away.
            self.focus(23)
            start=np.array((-.226,.077,.068))
            to=np.array((-.388,-.491,-.917))
            tangent=unit(to-start)
            self.rib([start,to],[.041,.026],TAR,n=12,**LEATHER)
            for fraction in (.0,.094,.157,.694,.904,.969):
                a=start+(to-start)*fraction
                m.rod(a,a+tangent*.033,.043-.014*fraction,self.g,12,**BRASS)
            self.pin(to+tangent*.027,.03)
            for k in (.038,.187):
                p=start+(to-start)*k
                self.disk(p+UP*.046,X,.029,.007)
                self.rib([p+UP*.051,(-.186,.029,-.13+k)],.014,CLAY,**LEATHER)
            self.focus(0)
        # Oiled leather purse with an overfolded flap and an actual closure.
        for sign in ((1.,) if self.hero else (-1.,1.)):
            p=X*sign*(w+.053)-Z*.037-UP*.069
            m.ball(p,(.078,.112,.139),DARK,14,tile=.342,**LEATHER)
            m.ball(p+UP*.046+X*.017*sign,(.078,.062,.132),CLAY,12,**LEATHER)
            self.disk(p+X*.086*sign+UP*.014,X,.024,.006)
            self.pin(p+X*.092*sign+UP*.016,.011)
            self.chain([p+X*sign*.073,p-UP*.093+Z*.12,X*.07*sign+Z*(d+.031)],.016,.0037,DARK,n=8)

    def body(self):
        m=self.m
        self.focus(1)
        w=self.suit.chest
        width=np.array([w,1.,w])
        def corrugate(p,i,a):
            t=np.clip(i/9.,0.,1.)
            v=.106+.894*np.sin(t*PI)
            p[:,2]+=v*(.017*np.cos(a*14.)+.067*np.maximum(.0,np.cos(a))**13)
            p[:,0]+=.009*np.sin(13.*a)*v
            p[:,1]+=.017*np.sin(2.*a+i*.211)+.014*np.cos(4.*a)
            return p
        m.profile([(-.046,.166*w,.115*w),(.112,.171*w,.125*w),(.227,.211*w,.131*w),
                   (.334,.241*w,.127*w),(.394,.221*w,.096*w),(.441,.159*w,.088*w)],
                  self.suit.lining,36,**RAG)
        m.profile([(-.012,.189*w,.137*w),(.029,.193*w,.146*w),(.124,.193*w,.156*w),
                   (.171,.207*w,.16*w),(.268,.238*w,.184*w,.019),(.303,.261*w,.17*w,.013),
                   (.342,.267*w,.151*w),(.375,.246*w,.127*w),(.412,.21*w,.12*w),
                   (.457,.131*w,.119*w)],self.c,64,warp=corrugate,tile=.684,**PLATE)
        for sign in (-1.,1.):
            s=sign
            for k in range(6):
                q=k*.158
                u=.238*math.sin(.179+q)*s
                z=.198*math.cos(.179+q)
                line=[(.014*s,.077,.218),(.064*s,.094,.215),(.667*u,.151,.117+z*.51),
                      (u,.27,.038+z),(1.124*u,.385,z*.732)]
                self.rib(np.array(line)*width,[.002,.006,.004,.007,.002],self.g if k%2==0 else SALT,steps=15)
            # The baldric bends around the grille and actually meets the hip.
            p=path_lerp(np.array([(.166*s,-.022,.094),(.164*s,.026,.129),
                (.146*s,.143,.181),(.116*s,.267,.223),(.177*s,.383,.124),
                (.17*s,.42,.035),(.183*s,.393,-.11)])*width,32)
            lateral=unit(np.cross(np.gradient(p,axis=0),unit(p-UP*p[:,1:2])))
            rows=np.stack((p-.028*lateral,p-.023*lateral+.005*Z,p+.023*lateral+.005*Z,p+.028*lateral))
            m.sheet(rows,'5e422f',(.861,.139),**LEATHER)
            for k in (0,3):self.rib(rows[k],.003,DARK,n=4,**LEATHER)
            for index in (4,8,12,15,18):self.pin(p[index]+Z*.009,.0078)
            brace=p[5]+Z*.007
            self.rib([brace-.031*lateral[5],brace+.031*lateral[5]],.0048,self.g,n=6)
        self.mark((0.,.246,.215*w+.038),.074 if self.hero else .109,spikes=9)
        if self.star or self.ash:
            for s in (-1.,1.):
                for j in range(7):
                    y=.153+.029*j
                    curve=np.array([(.029*s,y,.249),(.109*s,y+.03,.234),(.186*s,y,.173),
                                    (.23*s,y-.033,.09)])*width
                    self.rib(curve,[.023,.028,.024,.008],self.d,steps=12,**PLATE)
                    self.rib(curve+UP*.017+Z*.014,.0043,self.eye,n=4,steps=12,mat=3,glow=2.72)
        for j in range(3):
            v=.168-.012*j
            m.profile([(.397+j*.026,v*w,.147*w),(.426+j*.026,(v-.013)*w,.133*w)],self.d,28,**PLATE)
            self.flute(.402+j*.026,v*w,.151*w,.008,self.g)
        self.focus(1,24)
        def scarf(p,j,a):
            p[:,1]+=.034*np.sin(a-.768+j*.136)+.012*np.sin(3.*a-j*.316)
            p[:,2]+=.009*np.cos(5.*a-.129*j)+.003*np.sin(a*15.)+.012
            p[:,2]+=(.059-.0055*j)*np.maximum(.0,np.cos(a))**5
            p[:,0]+=.011*np.cos(a*9.+.136*j)
            return p
        if self.name in ('guide','sacristan'):
            # The jaw swings above the last fold. Wrap the padded collar
            # over the breastplate, keeping its upper course behind the chin.
            t=np.linspace(.0,TAU,81)
            c,s=np.cos(t),np.sin(t)
            gorge=[]
            for j,(h,rx0,rz0) in enumerate(((.31,.231,.231),(.322,.239,.24),
                            (.334,.241,.238),(.34,.226,.216),
                            (.351,.238,.226),(.365,.24,.221),
                            (.376,.223,.198),(.389,.231,.211),
                            (.406,.224,.19),(.416,.202,.159),
                            (.431,.209,.172),(.452,.191,.151),
                            (.47,.175,.142),(.477,.156,.134))):
                # The lower lip rises at the nape. Thin ripples are
                # tied to the same curve as the edging stitches.
                waver=.006*np.sin(3*t+.19*j)+.004*np.cos(5*t)
                y=h+waver+.057*(1.-np.maximum(c,.0))*(1.-.064*j)
                x=s*(rx0+.0041*np.cos(11.*t+.3*j))
                z=c*(rz0+.006*np.cos(6.*t+.37*j))+.014
                gorge.append(np.stack((x,y,z),axis=1))
            gorge=np.array(gorge)
            n,axis=grid_normal(gorge)
            m.sheet(gorge,self.w,(1.063,.316),normal=-n,**WAX)
            for part in (1,8):
                self.rib(gorge[part],.0034,self.g,n=5,**RAG)
        else:
            m.profile([(.354,.225*w,.211*w),(.364,.229*w,.206*w),(.381,.203*w,.18*w),
               (.395,.227*w,.189*w),(.412,.228*w,.176*w),(.419,.176*w,.154*w),
               (.428,.211*w,.164*w),(.449,.197*w,.167*w),(.456,.171*w,.137*w),
               (.463,.181*w,.143*w),(.487,.129*w,.121*w)],self.w,72,warp=scarf,tile=.381,**WAX)
        # Pins through the mantle, linked by two drooping strands.
        self.focus(1)
        for s in (-1.,1.):
            a=s*.194*w
            self.mark((a,.358,.167*w),.053,ry(.294*s),7,self.eye)
        for j in range(2):
            u=np.linspace(-1.,1.,17)
            q=np.stack([.194*w*u,.36-(.072+j*.038)*(1.-u*u),(.171+.095*(1.-u*u))*w],1)
            self.chain(q,.012 if j else .009,.0038 if j else .0031,self.g,n=8)

    def arms(self):
        m=self.m
        for i,s in enumerate((-1.,1.)):
            # The left guard carries more mass. The meteor wielder has a
            # much heavier striking arm with a projecting volcanic carapace.
            size=self.suit.limb
            if self.star:size*=1.351 if i else .871
            self.focus(9+i)
            m.profile([(-.36,.063*size,.072*size),(-.201,.072*size,.091*size),
                       (-.136,.091*size,.105*size),(.051,.08*size,.084*size)],SUEDE,18,**LEATHER)
            r=(.167 if s<0 else .148)*size
            for j in reversed(range(4)):
                a=np.linspace(0.,TAU,39)
                y=-.041-.051*j
                # Low, elliptical lames, tilting upward at the armpit.
                rr=r*(1.-j*.098)
                edge=np.stack([rr*np.sin(a),
                      y-.047*np.sin(a)*s+.009*np.sin(a*5.)+.006*np.cos(a*11.),
                      (rr+.026)*np.cos(a)],1)
                edge[:,0]+=.016*s
                t=unit(edge-np.array([s*.016,.0,.0])-UP*edge[:,1:2])
                grid=np.stack((edge-.012*t,edge+.005*UP,edge+.038*UP+.005*t,
                               edge+.067*UP-.006*t,edge+UP*.082-.019*t))
                m.sheet(grid,self.c if not j%2 else self.d,(1.516,.132),**PLATE)
                self.rib(edge+UP*.0065,.0067,self.g if j%2==0 else COLD,n=5)
                if j==0 or j==3:
                    for k in range(0,38,3):self.pin(edge[k]+UP*.021+t[k]*.008,.0062)
            def lobes(p,j,a):
                p[:,1]+=-.044*np.sin(a)*s*(1.-j*.143)
                p[:,0]+=.021*s+.009*np.sin(a*9.)*np.sin(a)
                p[:,2]+=.014*np.sin(a*9.)*np.cos(a)
                return p
            m.profile([(-.047,r-.01,r+.014),(-.023,r+.01,r+.027),(.019,r,r+.023),
                (.073,r*.832,(r+.021)*.806),(.121,r*.536,r*.53),(.137,r*.32,r*.251),(.14,.004,.004)],
                self.c,56,warp=lobes,tile=.663,**PLATE)
            for j in range(12):
                a=TAU*j/12.
                p=np.array((.022*s,0.,0.))
                y=-.041*math.sin(a)*s
                ray=circle(a)*np.array([r,1.,r+.027])
                self.rib([p+ray+UP*y,p+ray*.93+UP*(y*.71+.053),
                          p+ray*.68+UP*(y*.57+.107),p+ray*.117+UP*.144],
                         [.008,.006,.007,.002],self.g if j%3 else PALE,n=5,steps=9)
            if self.stag or self.ash or self.star:
                for k in range(5):
                    a=k/4.-.5
                    p=np.array([s*r*.847,.039,.266*a])
                    v=X*s*(.121-.157*abs(a))+UP*(.191+.104*(self.stag or self.star))-Z*.147
                    if self.ash:
                        m.rod(p,p+v*.71,.047,DARK,10,.022,**PLATE)
                        self.pin(p+v*.731,.028)
                    else:
                        self.leaf(p,v,Z*.084,self.d,.46,bend=s*X,large=True,**PLATE)
                        self.rib([p,p+v*.511+X*s*.04,p+v+X*s*.03],[.011,.008,.003],n=5,steps=9)
            # Elbow dish, rolled bracer and raised fluting.
            self.focus(11+i)
            m.ball((0.,0.,-.03),(.088*size,.091,.091*size),self.d,15,**PLATE)
            self.disk((.067*s*size,.0,-.019),X,.071,.007)
            self.pin((.084*s*size,.0,-.021),.024)
            m.profile([(-.36,.057*size,.064*size),(-.283,.059*size,.065*size),(-.097,.074*size,.083*size),
                       (-.063,.081*size,.091*size),(.012,.072*size,.073*size)],'42372d',16,**LEATHER)
            def tapered(p,j,a):
                p[:,0]+=.012*np.sin(a*7.)
                p[:,1]+=.034*s*np.sin(a)*(-1. if j<2 else 1.)
                return p
            m.profile([(-.29,.074*size,.073*size),(-.278,.067*size,.068*size),
                       (-.221,.069*size,.073*size),(-.104,.089*size,.086*size),
                       (-.075,.08*size,.083*size)],self.c,32,warp=tapered,**PLATE)
            for a in np.linspace(.0,PI,7):
                axis=circle(a*s)
                q=axis*.091*size-.092*UP
                self.rib([q,q*.91-UP*.077,q*.813-UP*.209],[.008,.004,.008],self.g,n=4,steps=8)
            for h,width in ((-.281,.078),(-.241,.079),(-.105,.096)):
                self.flute(h,width*size,width*size,.013,self.g if h<-.278 else DARK,k=20)
            # Leather underneath three separate knuckle lames per finger.
            # The palm is behind the haft, fingers curl around its +Z side.
            self.focus(13+i)
            k=self.suit.limb
            m.ball((.019*s*k,-.004,-.029*k),(.051*k,.073*k,.047*k),
                   '382b21',15,tile=.29,**LEATHER)
            for finger in range(4):
                h=(finger-1.5)*.0356
                wide=(.888,1.,1.,.981)[finger]
                r=.0154*wide*k
                def arc(t):
                    return np.array((s*(.047+.006*math.sin(t))*math.sin(t),
                                     h+.0033*math.sin(2.11*t+finger*.573),
                                     .048*math.cos(t)))*k
                pts=np.array([arc(t) for t in np.linspace(1.831,-1.61,17)])
                self.rib(pts,np.linspace(r,r*.852,17),'543828',8,**LEATHER)
                for j,(b,e) in enumerate(((1.7,.849),(.765,-.146),(-.213,-1.037))):
                    ts=b+(e-b)*np.array([0.,.093,.28,.73,.945,1.])
                    sections=np.array([arc(t) for t in ts])
                    push=np.array([circle(s*t) for t in ts])
                    edge=np.linspace(-1.315,1.315,8)[None,:,None]
                    # Flatten the transverse arc into an overlapping plate
                    # without putting a second cylinder inside the glove.
                    radius=r*np.array([.86,1.21,1.314,1.243,1.168,.839])
                    form=push[:,None,:]*np.cos(edge)+UP*np.sin(edge)*.846
                    q=sections[:,None,:]+radius[:,None,None]*form
                    m.sheet(q,self.c if j!=1 else self.d,normal=unit(form),uv=metric_uv(q,.21),**PLATE)
                    self.rib(q[1],.0019*k,self.g,n=5)
                    self.pin(sections[3]+push[3]*(1.273*r),.0034*k,self.g)
                self.pin(pts[-1],r*.87,'553926',**LEATHER)
            # Opposed thumb wraps behind the haft. Round both ends so
            # there is no open cylinder when seen from inside the hand.
            thumb=np.array([(.0,.043,-.044),(-s*.043,.051,-.032),
                            (-s*.059,.031,.004),(-s*.059,.012,.028)])*k
            self.rib(thumb,k*np.array([.026,.023,.022,.019]),self.c,n=10,steps=11,**PLATE)
            self.pin(thumb[-1],.019*k,self.c,**PLATE)
            self.pin(thumb[-1]-X*s*.018*k,.0047*k)
            self.pin(thumb[2]-X*s*.021*k,.0053*k)

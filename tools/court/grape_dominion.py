"""The foundries of the drowned dominion. Original Grape masonry and textiles.

One metre units, local Y up. A bay faces -Z and is centred on its impost.
The three meshes built for each prototype remain freestanding in reverse view.
"""
from grape_carvers import *
from geometry import grid_normal, lattice

MORTAR='8c8371'
GRANITE='8e8f85'
SAND='c9b595'
COAL='514940'
TALLOW='bba876'
BELL='8f6746'
LEAD='454b4b'
UMBRA='434035'
NOON='c6afa1'
MOSS='676c54'

class Lodge(Chisel):
    def __init__(self,*args):
        super().__init__(*args)
        self.rib=self.style.get('ribs',.236)
        self.color=rgb(SAND)

    def blocks(self,centres,size,tint=MORTAR,spin=None,chamfer=.09,loss=.069):
        """Stone dressed to a broken arris, with individual eased corners and
        cold joints. Keep the random stream independent of the choice of LOD."""
        centres=np.asarray(centres).reshape(-1,3)
        n=len(centres)
        if not n:return
        size=np.broadcast_to(size,(n,3))
        if spin is None:spin=np.broadcast_to(I,(n,3,3))
        spin=np.asarray(spin).reshape(-1,3,3)
        rng=np.random.default_rng(self.seed*13+n*7919+int(abs(centres[0,1])*379))
        c=rgb(tint)*rng.uniform(.841,1.122,(n,1))*rng.uniform(.943,1.045,(n,3))
        if self.lev>0:
            self.m.boxes(centres,size,c,spin,tile=2.11,depth=1.081)
            return
        # Twelve-sided footprint. Each course has a random chipped cap.
        cut=np.minimum(size.min(axis=1)*.271,chamfer)
        normal=np.array([[-1,0,-1],[-1,0,-1],[-1,0,1],[-1,0,1],
                         [1,0,1],[1,0,1],[1,0,-1],[1,0,-1],[-1,0,-1]],float)
        ring=normal[None]*size[:,None,:]*.5
        offset=normal*np.array([[1.,0,0],[0,0,1.],[0,0,1.],[1.,0,0]]*2+[[1.,0.,0.]])
        ring-=offset[None]*cut[:,None,None]*rng.uniform(.56,1.69,(n,9,1))
        rings=[]
        for level,shy,pull in [(-1,0.,.12),(-1,1.,1.),(1,1.,1.),(1,0.,.18)]:
            p=ring*pull+(ring-cut[:,None,None]*normal[None])*(1.-pull)
            p[:,:,1]=level*(size[:,1,None]*.5-shy*cut[:,None])
            p+=rng.uniform(-1.,1.,p.shape)*loss*cut[:,None,None]*2.71
            p[:,-1]=p[:,0]
            rings.append(p)
        pts=np.stack(rings,1)
        # Surface tangents and normals in a continuous local UV unwrap.
        du=np.gradient(pts,axis=2)
        dv=np.gradient(pts,axis=1)
        normals=unit(np.cross(dv,du))
        normals=unit(normals*np.sign(np.sum(normals*pts,axis=3,keepdims=True)+1.e-12))
        normals[:, :,0]=normals[:,:,-1]=unit(normals[:,:,0]+normals[:,:,-1])
        def rotate(a):return np.einsum('nijk,nlk->nijl',a,spin)
        coords=centres[:,None,None]+rotate(pts)
        uv=np.zeros((n,4,9,2))
        uv[:,:,1:,0]=np.cumsum(np.linalg.norm(np.diff(pts,axis=2),axis=3),axis=2)
        uv[:,:,:,1]=pts[:,:,:,1]
        ids=lattice(9,4)+np.arange(n)[:,None,None]*36
        self.m.add(coords,ids,rotate(normals),uv/2.14,np.repeat(c,36,axis=0),
                   tan=rotate(du),depth=1.061)
        for y,row in ((-1,0),(1,3)):
            p=coords[:,row,:8]
            f=np.stack((np.zeros(6,dtype=int),np.arange(1,7),np.arange(2,8)),axis=1)
            self.m.add(p,f+np.arange(n)[:,None,None]*8,np.repeat(spin[:,:,1]*y,8,axis=0),
                       pts[:,row,:8,:][:,:,[0,2]]/2.141,np.repeat(c,8,axis=0),depth=1.1)

    def course(self,start,end,height,width,depth,count,stone=SAND,loss=.16):
        a,b=np.array(start,float),np.array(end,float)
        delta=b-a
        v=np.linspace(.0,1.,count+1)
        if count>1:v[1:-1]+=self.rng.uniform(-.18,.18,count-1)/count
        p=a+np.outer(.5*(v[1:]+v[:-1]),delta)
        p[:,1]+=height+self.rng.uniform(-.04,.044,count)
        spans=np.linalg.norm(delta)*np.diff(v)*.99
        th=self.rng.uniform(.866,1.19,count)*width
        size=np.stack((spans,th,self.rng.uniform(.901,1.084,count)*depth),1)
        rotation=ry(-math.atan2(delta[2],delta[0]))@rz(math.atan2(delta[1],math.hypot(delta[2],delta[0])))
        self.blocks(p,size,stone,[rotation@rz(self.rng.normal()*.039) for _ in p],.072,loss)

    def finial(self,x,y,z,r,h,bristled=True,cap=True):
        m=self.m
        colour=GRANITE if cap else MORTAR
        if self.lev==2:
            m.profile([(y-.1*h,r),(y+.32*h,r*.82),(y+h,r*.089)],colour,5,x,z,tile=2.81)
            return
        radius=h/r
        self.turned((x,y,z),r,h,colour,
                   [(-.079,.867,.06),(.108,.874,.061),(.146,1.02,.0),(.18,.94,.04),
                    (.199,.832,.09),(.317,.81,.11),(.346,1.014,.116),(.386,.988,.071),
                    (.432,.708,.062),(.823,.211,.286),(1.,.026,.046)],12,5)
        if bristled and self.lev==0:
            for j in range(4):
                a=ry(PI*.5*j)
                p=np.array([x,y,z])
                m.rod(p+a@Z*r*.888+UP*h*.161,p+a@Z*r*.843+UP*h*.542,
                      .174*r,SALT,5,.096*r,cap=False)
                m.rod(p+a@Z*r*.843+UP*h*.53,p+a@Z*r*.852+UP*h*.69,
                      .21*r,BONE,5,.017*r,cap=False)
                for k in range(2):
                    t=.457+.16*k
                    v=p+UP*h*t+a@Z*r*(.53-.179*k)
                    m.rod(v,v+UP*h*.093+a@Z*r*.389,.174*r,SALT,5,.036*r,cap=False)
            m.ball((x,y+.91*h,z),(.18*r,.26*r,.18*r),TALLOW,6)
        if cap:
            m.rod((x,y+.789*h,z),(x,y+1.127*h,z),r*.088,ORPIMENT,6,r*.011,cap=False,**ARMOUR)

    def keel(self,x,y,z,width,height,depth,coat=GRANITE,split=False):
        # The pressure line is a quarter ellipse. Voussoirs follow it and
        # taper to the keystone. Missing teeth occur on only one face.
        for sign in (-1.,1.):
            a=np.linspace(.0,1.236,(14,9,6)[self.lev])
            stop=math.cos(a[-1])
            u=x+sign*width*(np.cos(a)-stop)/(1.-stop)
            v=y+height*np.sin(a)/math.sin(a[-1])
            t=np.stack((u,v,a*0.+z),1)
            widths=depth*(.751+.109*np.cos(3.1*a)+.096*np.sin(17.*a))
            if self.lev<2:
                mid=(t[:-1]+t[1:])*.5
                delta=np.diff(t,axis=0)
                lengths=np.linalg.norm(delta,axis=1)
                size=np.stack((lengths*1.097,widths[:-1],widths[:-1]*1.72),1)
                self.blocks(mid,size,coat,[rz(math.atan2(b,a)) for a,b,c in delta])
            for side in ((-1.,1.) if self.lev<2 else (-1.,)):
                line=t+Z*(side*depth*.448)
                self.sweep(line,depth*(.312 if self.lev<2 else .413),depth*.57,coat)
            if self.lev==0:
                self.sweep(t-Z*depth*.763,depth*.116,depth*.286,BONE)
                self.m.path(t+UP*depth*.366,depth*.174,SAND,7,depth=1.01)
        if self.lev<2:
            self.m.box((x,y+height,z),(depth*1.22,depth*1.361,depth*1.963),SAND,tile=2.51)

    def cloister(self):
        """A full 7.18 m clerestory bay above the walkable pointed arches."""
        m=self.m
        m.box((0.,.187,0.),(7.24,.697,1.479),MORTAR,tile=3.4,depth=1.07)
        for j in (-1.,1.):
            m.box((j*3.327,2.969,0.),(.609,5.89,1.253),MORTAR,tile=3.)
            self.finial(3.324*j,5.62,.0,.496,3.718+.413*j)
        for j in (-1,0,1):
            self.keel(2.073*j,3.293,0.,1.038,1.96,.382,SALT)
            for s in (-1.,1.):
                x=j*2.073+1.023*s
                if j==-1 or s>0:
                    m.rod((x,.197,.0),(x,3.453,.0),.259,GRANITE,self.q(12),.22,tile=2.74,cap=False)
                    if self.lev<2:
                        for k in (-1.,1.):
                            m.rod((x,.409,.32*k),(x,3.36,.32*k),.107,SAND,self.sides,.074,cap=False)
                        for y in (.621,2.98,3.191):
                            m.box((x,y,0.),(.653,.178,.882),SALT)
            if self.lev<2:
                self.point(j*2.073,3.448,-.29,.822,1.379,.057,SAND)
                self.trefoil([j*2.073,3.91,-.263],.36,3,.086,GRANITE)
                for s in (-1.,1.):
                    self.point(j*2.073+s*.442,2.714,-.192,.441,.821,.087,SAND)
                    m.rod((j*2.073,.411,-.19),(j*2.073,2.753,-.19),.077,SAND,self.sides,cap=False)
        for k,(y,h,d) in enumerate(((5.406,.414,1.092),(5.82,.524,1.421),(6.147,.218,1.528))):
            self.course((-3.59,0.,.0),(3.59,.0,.0),y,h,d,7+k,GRANITE if k!=1 else SALT)
        for i in range(-4,5):
            x=i*.748
            if i in (1,-3,4):continue
            self.finial(x,6.11,.0,.211,1.71+.211*math.sin(i*3.711),False,i%2==0)
            if self.lev!=2:
                self.m.box((x,5.178,.0),(.312,1.037,1.421),MORTAR,rz(.07*i))

    def wing(self):
        """Flying span. Local -X sits on the outboard pier. Clear below Y=0."""
        q=np.linspace(0.,1.,self.q(31))
        t=q*1.34
        u=-4.211+8.422*(1.-np.cos(t))/(1.-math.cos(1.34))
        v=.31+4.587*np.sin(t)/math.sin(1.34)
        line=np.stack((u,v,u*0.),1)
        for s in (-1.,1.):
            self.sweep(line+Z*s*.462,.409,.686,GRANITE)
            if self.lev<2:self.sweep(line+Z*s*.514-UP*.333,.121,.262,SALT)
        self.course((-4.53,1.17,0.),(4.58,5.468,0.),.06,.64,1.151,11,GRANITE)
        self.course((-4.57,1.46,0.),(4.58,5.717,0.),.21,.21,1.303,11,SAND)
        for i in range(11):
            a=i/10.
            x=-4.193+8.386*a
            y=1.953+3.918*a
            foot=np.interp(x,u,v)
            if y-foot>.48:
                self.m.box((x,(y+foot)*.5,0.),(.493,y-foot,.913),MORTAR)
            if i%3==0:self.finial(x,y-.15,.0,.231,1.22+.46*math.cos(i),False,False)
        self.finial(-4.253,.367,0.,.667,5.27)
        self.finial(4.207,4.881,.0,.694,4.781)
        if self.lev<2:
            self.m.path(line+UP*.419,.173,SALT,7)
            self.m.path(line-UP*.474,.097,GRANITE,6)

    def crown(self):
        """Openwork cylindrical upper story, radius 2.61, rubble parapets."""
        m=self.m
        rng=self.rng
        n=9
        for y,w,h in ((-.138,2.611,.69),(.771,2.851,.47),(4.91,2.71,.59),(5.446,2.987,.49)):
            m.profile([(y-.392*h,w*.87),(y,w),(y+.278*h,w*1.023),(y+.611*h,w),
                       (y+.664*h,w*.716),(y-h*.351,w*.73)],MORTAR,18,tile=2.87,depth=1.093)
        for j in range(n):
            a=TAU*j/n
            v=ry(a)@Z*2.514
            m.at(v,a+PI)
            m.box((.0,.22,.0),(1.96,.881,.86),GRANITE,tile=2.711)
            self.finial(.857,4.616,.0,.412,3.547+.62*math.cos(3.41*j),False)
            m.rod((.857,.311,.0),(.857,5.231,.0),.357,SALT,self.q(11),.289,cap=False,tile=2.71)
            if self.lev==2:
                m.box((.0,4.707,.0),(1.963,.622,.71),SALT)
                continue
            self.point(.0,3.298,.262,.891,1.427,.299,MORTAR)
            m.box((.0,4.948,.0),(1.998,.392,.838),SAND)
            for dx in (-.772,.772):
                m.rod((dx,.087,-.239),(dx,3.456,-.248),.147,BONE,self.sides,.093,cap=False,tile=2.18)
                for h in (.498,3.318):
                    m.box((dx,h,-.119),(.46,.231,.755),SAND)
            if j!=5:
                self.point(.0,3.35,-.154,.72,1.056,.078,SAND)
                self.trefoil([.0,3.58,-.321],.371,3,.074,GRANITE)
                self.finial(.0,5.519,-.23,.222,1.461+.729*math.sin(j*4.13),False,False)
            if self.lev==0:
                for dx in (-.332,.332):
                    self.point(dx,2.66,-.172,.341,.755,.081,GRANITE)
                m.rod((.0,1.35,-.15),(.0,2.739,-.15),.083,SALT,7,cap=False)
                self.m.box((.0,1.182,.0),(1.867,.614,.661),MORTAR,tile=2.743)
                for i in range(3):
                    self.finial((i-1)*.516,.061,-.451,.181,1.759,False,False)
        m.at()
        # Undercroft returns to a hollow, walkable central well.
        m.profile([(-.71,2.179),(-.143,2.792),(.151,2.852),(.158,1.821),(-.828,1.815)],
                  GRANITE,18,tile=2.13,depth=1.036)

    def merlon(self):
        """A one-sided break, 6.06 wide. The debris stops at the edge of the course."""
        m=self.m
        for k in range(4):
            n=(7,6,7,6)[k]
            u=np.linspace(-3.033,3.036,n+1)
            p=[];size=[];rot=[]
            for j in range(n):
                if j in (0,2) and k==3:continue
                if j+k//2>=n and k>0:continue
                if k==3 and j>=4:continue
                q=(u[j]+u[j+1])*.5
                p.append((q,k*.478+.218,self.rng.uniform(-.047,.071)))
                size.append(((u[j+1]-u[j])*.99,.477+self.rng.uniform(-.018,.017),1.173-self.rng.uniform(-.08,.03)))
                f=(k+1)**2*.009
                rot.append(ry(self.rng.uniform(-f,f))@rz(self.rng.uniform(-f,f)))
            self.blocks(p,size,SALT if k in (0,2) else GRANITE,rot,.087,.317)
        if self.lev<2:
            self.course((-3.038,-.076,-.142),(3.046,-.076,-.142),.041,.226,1.383,6,SALT)
            for j in (-2,-1,2):
                self.m.box((.983*j,-.098,-.382),(.511,1.008,.813),GRANITE,rx(.271))
                for t in (-1.,1.):
                    q=(.983*j+.166*t,.079,-.544)
                    self.m.rod(q,(q[0],q[1]-.624,q[2]+.334),.106,BONE,6,.041,cap=False)
            for i in range(3):
                self.finial(-2.081+i*1.817,1.331,(i-1)*.174,.282 if i else .391,1.157+.951*(i==0),False)

    def watch(self):
        """Fortified sea tower. An inset upper arcade takes a lantern or a dome."""
        m=self.m
        m.profile([(-12.,4.25),(-.15,4.021),(1.24,3.93),(2.,3.45),(9.7,3.31),
                   (10.,3.68),(10.81,3.57),(11.17,3.26),(18.2,3.257),(18.6,3.74),
                   (19.2,4.16),(19.7,4.22),(20.21,3.997),(20.35,.019)],
                  GRANITE,12,tile=3.79,depth=1.14)
        for k in range(9):
            az=k*TAU/9.
            p=ry(az)@Z*3.355
            m.at(p,az+PI)
            m.box((1.04,8.5,-.097),(.692,20.78,.778),SALT,tile=2.91)
            m.box((.0,13.196,-.041),(1.27,4.71,.066),UMBRA,tile=2.69)
            m.box((.0,5.52,-.183),(.673,3.016,.123),BLACK,tile=2.42)
            if k not in (3,4):self.finial(1.174,18.76,-.493,.386,4.31+.754*math.cos(3.347*k),False)
            if self.lev==2:continue
            self.point(.0,15.021,-.39,.923,2.469,.179,SAND)
            self.point(.0,6.94,-.48,.642,1.29,.23,GRANITE)
            for j in (-1.,1.):
                m.rod((j*.961,10.69,-.511),(j*.961,15.238,-.511),.177,GRANITE,self.sides,cap=False)
                m.rod((j*.616,2.14,-.671),(j*.616,7.338,-.511),.171,MORTAR,self.sides,cap=False)
                m.box((j*.711,18.67,-.641),(.537,1.76,.61),MORTAR,rx(-.421))
                m.box((j*.611,9.7,.0),(.536,.944,1.442),SAND,rx(-.43))
            if self.lev==0:
                self.point(.0,15.03,-.485,.742,2.023,.071,BONE)
                self.trefoil((.0,15.468,-.416),.493,4,.116,SAND)
                self.finial(1.03,9.47,-.516,.351,2.643,False)
        m.at()
        self.turned((0.,20.,0.),2.809,4.8,LEAD,
                    [(0.,1.,.12),(.34,.966,.104),(.691,.744,.089),(.801,.5,.12),(.94,.19,.07),(1.,.04,.0)],24,9)

    def gable(self):
        m=self.m
        for s in (-1.,1.):
            m.dress((s*2.316,-2.791,-6.01),(2.243,19.88,.397),GRANITE,cut=.033,tile=3.68)
            m.dress((s*3.316,-1.493,-5.973),(.579,16.911,.731),SALT,cut=.042,tile=2.479)
        m.box((.0,5.341,-6.016),(2.437,3.611,.37),MORTAR)
        m.box((.0,1.801,-5.938),(2.431,3.538,.089),UMBRA,tile=2.617)
        m.dress((.0,.296,-6.103),(2.724,.602,.731),SALT,cut=.05,weather=.188)
        if self.lev==2:return
        self.keel(.0,2.883,-6.202,1.232,1.198,.317,SALT)
        self.course((-3.221,.0,-6.219),(3.221,.0,-6.219),6.203,.319,.333,9,NOON)
        m.rod((.0,5.179,-6.168),(.0,5.179,-6.236),.638,COAL,22)
        m.torus((.0,5.179,-6.291),.57,.107,SAND,rx(PI*.5),self.q(31),7)
        self.trefoil((.0,5.179,-6.295),.471,4,.073,SAND)
        for s in (-1.,1.):
            self.blocks([(s*1.269,.771+i*.404,-6.212) for i in range(6)],
                        (.317,.396,.48),SALT,chamfer=.029)
            m.rod((s*1.506,.32,-6.29),(s*1.506,3.08,-6.29),.129,MORTAR,self.sides,.112)
            m.dress((s*1.491,2.991,-6.273),(.552,.163,.51),NOON,cut=.031)
            m.dress((s*2.377,.652,-6.247),(1.596,.314,.388),SALT,cut=.061)
            if self.lev!=0:continue
            for col in (1.901,2.25,2.598):
                m.dress((s*col,2.194,-6.223),(.162,1.762,.124),LEAD,cut=.03)
            self.point(s*2.25,3.001,-6.273,.526,.709,.102,GRANITE)
            m.dress((s*2.25,1.319,-6.31),(1.193,.146,.373),SALT,cut=.03)
            # Roof drain sweeps out from below the eaves, then returns at the foot.
            shaft=np.array([(s*3.68,6.626,-5.079),(s*3.76,6.431,-5.192),
                        (s*3.732,6.29,-5.439),(s*3.575,6.129,-5.528),
                        (s*3.532,5.886,-5.527),(s*3.538,.951,-5.515),
                        (s*3.612,.781,-5.528),(s*3.867,.659,-5.493)])
            m.path(shaft,.092,LEAD,12,tile=1.33)
            for h in (1.123,2.92,4.77,5.809):
                m.torus((s*3.532,h,-5.527),.097,.029,TALLOW,n=13,k=6)
                m.box((s*3.458,h,-5.527),(.186,.163,.334),COAL)
            self.blocks([(s*3.318,.514+.646*k,-6.131) for k in range(9)],
                        (.662,.612,.624),MORTAR,chamfer=.037,loss=.16)
        for j in range(7):
            a=ry(.0)@rz(j*PI/3.5)
            p=UP*5.179-Z*6.312
            m.rod(p,p+a@X*.521,.019,TALLOW,6)

    def leaves(self):
        """Adzed doors. Preserve the recessed meeting stile even at range."""
        m=self.m
        for end in (0.,PI):
            m.at(az=end)
            for s in (-1.,1.):
                if self.lev==2:
                    m.box((s*.562,1.896,-6.002),(1.117,2.706,.097),'78543a',tile=2.43)
                    continue
                for j in range(5):
                    x=s*(j+.5)*.2248
                    top=3.648-.432*x*x
                    tint=('6a4b32','785337','69442e','895f3d','624026')[(j+int(s>0))%5]
                    mid=(x,(top+.533)*.5,-6.007-.004*math.cos(j*3.43))
                    size=(.219,top-.533,.111)
                    if self.lev==1:m.box(mid,size,tint,tile=2.034)
                    else:
                        m.dress(mid,size,tint,cut=.008,weather=.139,tile=2.034)
                        if j%2==0:
                            y=.666+.13*((j+int(s))%3)
                            line=[(x+.023,y,-6.065),(x+.016,y+.141,-6.068),
                                  (x+.029,y+.174,-6.066),(x+.028,y+.31,-6.062)]
                            m.path(np.array(line),.0043,'30241b',5)
                if self.lev==0:
                    m.dress((s*.038,1.958,-6.081),(.058,2.772,.067),COAL,cut=.009,tile=1.721)
        m.at()

    def hardware(self):
        """Hand-forged gate furniture on separate rust and roughness maps."""
        m=self.m
        iron='4f4841'
        for end in (0.,PI):
            m.at(az=end)
            for s in (-1.,1.):
                for h in (1.057,2.517):
                    if self.lev:
                        m.box((s*.596,h,-6.112),(1.082,.119,.069),iron,metal=.663)
                    else:
                        m.dress((s*.596,h,-6.122),(1.082,.119,.062),iron,cut=.012,metal=.663)
                        for x in (.137,.457,.841,1.047):
                            m.rod((s*x,h,-6.151),(s*x,h,-6.181),.027,BRONZE,9,.016,**ARMOUR)
                        for v in (-1.,1.):
                            q=[(s*(.113+.627*t),h+v*.179*math.sin(math.pi*t),-6.115)
                               for t in np.linspace(.0,1.,11)]
                            m.path(np.array(q),.018,BRONZE,7,**ARMOUR)
                            m.rod(q[5],q[5]-Z*.031,.033,TALLOW,9,.021,**ARMOUR)
                if self.lev==2:continue
                p=np.array([s*.231,1.937,-6.073])
                if self.lev==0:
                    m.rod(p+Z*.021,p-Z*.036,.172,iron,36,.156,**ARMOUR)
                    m.torus(p-Z*.039,.128,.013,BELL,rx(PI*.5),38,8,**ARMOUR)
                    for j in range(6):
                        q=p+rz(j*PI/3)@X*.137
                        m.rod(q-Z*.023,q-Z*.061,.019,TALLOW,7,.011,**ARMOUR)
                n=24 if not self.lev else 9
                m.rod(p,p-Z*.174,.069,BRONZE,n,**ARMOUR)
                centre=np.array([s*.231,1.801,-6.233])
                m.torus(centre,.138,.024,'a7834d',rx(PI*.5),self.q(52),self.sides+3,**ARMOUR)
                if self.lev==0:
                    # Chased filaments run around the grip and disappear behind
                    # the rose boss. Each filament has an actual raised profile.
                    for k in (-1.,1.):
                        t=np.linspace(.26,TAU-.26,155)[:,None]
                        ray=X*np.sin(t)+UP*np.cos(t)
                        helix=centre+ray*(.138+.023*k*np.cos(17.*t))+Z*(.023*k*np.sin(17.*t))
                        m.path(helix,.0038,ORPIMENT,6,tile=.56,**ARMOUR)
                    for k in range(8):
                        axis=rz(k*PI*.25)@UP
                        m.rod(p-Z*.035+axis*.074,p-Z*.071+axis*.102,.026,BELL,8,.011,**ARMOUR)
                    m.rod(p-Z*.164,p-Z*.203,.078,BRONZE,n,.058,**ARMOUR)
                    m.torus(p-Z*.197,.059,.009,TALLOW,rx(PI*.5),31,8,**ARMOUR)
                    m.rod(p-Z*.199,p-Z*.216,.048,'477469',n,.027,metal=.67,rough=.302)
                    m.torus(p-Z*.214,.029,.004,BRONZE,rx(PI*.5),24,7,**ARMOUR)
                    m.rod(p-Z*.214,p-Z*.223,.017,ORPIMENT,16,.009,**ARMOUR)
        m.at()

    def hall(self):
        """Tide stores. Both gables and their returns can be approached on land."""
        m=self.m
        # Recess the gable wall by 26 cm between the piers. A blind timber
        # door, low step and louvres make the scale readable at the threshold.
        m.box((0.,-2.79,.0),(6.86,19.88,11.814),GRANITE,tile=3.76,depth=1.084)
        for end in (0.,PI):
            m.at((.0,.0,.0),end)
            self.gable()
        m.at()
        for s in (-1.,1.):
            m.box((1.714*s,8.143,.0),(4.967,.478,12.998),LEAD,rz(-s*.677),tile=4.583)
            m.box((3.45*s,6.38,.0),(.778,.42,12.731),SALT)
            for j in range(-2,3):
                m.box((3.42*s,4.11,j*2.413),(.141,2.49,1.04),UMBRA)
                if self.lev==2:continue
                m.box((3.717*s,1.57,j*2.413+1.21),(.882,10.187,.561),MORTAR,rz(s*.019),tile=3.16)
                m.at((s*3.543,0.,j*2.413),-s*PI*.5)
                self.point(0,4.78,.0,.811,1.161,.186,SAND)
                m.dress((.0,2.88,-.046),(1.862,.213,.411),SALT,cut=.037,weather=.194)
                if self.lev==0:
                    for dx in (-.463,.0,.463):
                        m.rod((dx,2.914,-.018),(dx,5.314-.381*abs(dx),-.018),.071,SAND,10,.058)
                    for h in (3.462,4.402):
                        m.dress((.0,h,.023),(1.171,.061,.162),COAL,cut=.012)
                    self.trefoil((.0,5.168,-.019),.313,3,.06,SAND)
                m.at()
            m.box((.0,7.241,6.013*s),(3.83,3.83,.339),MORTAR,rz(PI*.25))
            self.finial(.0,9.422,6.051*s,.29,2.14,False,False)
        m.rod((0.,9.714,-6.418),(0.,9.714,6.418),.329,COAL,7)
        m.box((1.713,9.524,3.517),(.609,3.577,.771),SALT)
        if self.lev<2:
            for j in range(11):
                for s in (-1.,1.):
                    m.rod((s*3.609,6.961,1.213*j-6.06),(.0,9.915,1.213*j-6.06),
                          .086,MORTAR,6,cap=False)

    def lantern(self):
        """Pier capital with four pinnacles and an offset masonry spire."""
        for j in range(4):
            a=TAU*j/4
            self.m.at(ry(a)@Z*.482,a+PI)
            self.m.box((.0,1.077,.0),(1.027,2.996,.419),GRANITE,tile=2.82)
            self.finial(.492,2.062,-.031,.213,1.973,False)
            if self.lev<2:
                self.m.box((.0,1.261,-.239),(.514,1.31,.061),COAL,tile=2.)
                self.point(.0,1.767,-.23,.358,.633,.092,SAND)
                for s in (-1.,1.):
                    self.m.rod((s*.362,.286,-.31),(s*.362,1.861,-.31),.081,SALT,self.sides,cap=False)
        self.m.at()
        self.m.box((.0,.312,.0),(1.751,.334,1.751),SALT)
        self.m.box((.0,2.56,.0),(1.649,.261,1.649),GRANITE)
        self.finial(.0,2.36,.0,.682,4.331,True)

    def streamer(self,ash=False):
        """Wind moves the weave. Cut missing triangles from the hem instead
        of stretching vertical rows down into the long torn filaments."""
        self.is_cloth=True
        dye='bda882' if ash else '783226'
        braid='76623b' if ash else 'c69658'
        a,b=((77,158),(42,79),(18,32))[self.lev]
        x,y=np.meshgrid(np.linspace(-1.,1.,a),np.linspace(0.,1.,b))
        # The top edge is threaded around a fixed metal bar.
        length=4.52
        split=.726+.24*(1.-abs(x))**.79+.066*np.sin(x*6.31+.6)
        if ash:split=.881+.074*np.sin(4.*x+.3)*np.sin(8.2*x+.73)-.091*x
        split-=.132*np.exp(-np.square((x+.343)/.033))+.189*np.exp(-np.square((x-.604)/.047))
        split+=.009*np.sin(x*54.)+.018*np.sin(103.*x)
        reach=np.clip(y*length/(np.maximum(.54,split)*length),0.,1.)
        # Clip only the very last row to the actual cut. The interior weave
        # never changes direction, and normals have no folded-over vertices.
        keep=y<split+.932/(b-1)
        y-=np.maximum(.0,y-split)*keep
        phase=x*1.33-1.791*y+(.31 if ash else 1.03)
        amplitude=(1.-np.exp(-y*12.))*(.71+.29*y)
        fold=.066*np.sin(9.78*x+phase)+.018*np.cos(21.*x-4.72*y)
        bulge=.327*y+.129*np.sin(PI*y)+.163*y*np.cos(phase+5.17*y)
        p=np.stack((x*(.986-.063*amplitude)+.171*y*y+.091*y*np.sin(5.07*y),
                    -length*y+.071*y*np.sin(3.1*x+2.37*y),
                    -.016-bulge+amplitude*fold),2)
        base=rgb(dye)*(.931-.221*reach+.067*np.sin(x*17.-2.*y))[...,None]
        edge=(abs(x)>.958)|(y<.033)
        base[edge]=rgb(COAL)
        band=(abs(abs(x)-.914)<.024)|(abs(abs(x)-.796)<.016)|(abs(y-.071)<.011)
        # The coin carries the local sun or tide symbol on both faces.
        q=(y-.279)*4.87
        crest=np.hypot(x,q)
        cut=abs(crest-.541)<.019
        if ash:
            cut|=(crest<.379)&(np.hypot(x-.127,q+.092)>.293)
            cut|=(abs(q-.177-.038*np.sin(11.*x))<.019)&(abs(x)<.279)
        else:
            theta=np.arctan2(q,x)
            cut|=(abs(crest-.218)<.039)|(crest<.094)
            cut|=(((crest-.244)<.254*np.power(np.maximum(.0,np.cos(10.*theta)),1.231))&(crest>.221))
        cut|=(abs(x)<.029)&(y>.39)&(y<.564)
        cut|=(abs(abs(x)+abs(y-.563)*4.32-.111)<.033)&(y>.502)
        # The fragment shader draws the continuous thread line in this UV
        # frame. Vertex masks modulate the local metallic sheen and nap only.
        n,du=grid_normal(p)
        uv=np.stack((x*.957,y*4.461),2)
        f=lattice(a,b)
        for _ in range(13):
            u=self.rng.uniform(-1.03,1.03)
            v=self.rng.uniform(.437,1.05)
            keep&=((x-u+.217*(y-v))/self.rng.uniform(.009,.043))**2+((y-v)/self.rng.uniform(.004,.034))**2>1.
        wind=np.stack((y**1.49,phase),2)
        roughness=np.where(band|cut,.492,.844)
        props=np.stack((roughness,.366*(band|cut)),2)
        self.m.add(p,f[keep.ravel()[f].all(axis=1)],n,uv,base.reshape(-1,3),tan=du,
                   flip=np.ones(x.size,dtype='u1'),at1=props.reshape(-1,2),at3=wind.reshape(-1,2),depth=.633 if ash else .51)
        m=self.m
        m.rod((-1.21,.0,.0),(1.21,.0,.0),.054,COAL,12,rough=.553,metal=.469)
        for sign in (-1.,1.):
            m.ball((sign*1.157,.0,.0),(.082,.117,.108),braid,11,**ARMOUR)
            m.rod((sign*.889,.0,.0),(sign*.889,.251,.521),.049,COAL,8,**ARMOUR)
            m.box((sign*.889,.253,.471),(.213,.286,.091),SALT)
        if self.lev==0:
            for u in np.linspace(-.911,.911,9):
                m.torus((u,-.022,.0),.092,.016,braid,rz(PI/2),14,6,**ARMOUR)
                m.rod((u,-.086,-.043),(u,-.217,-.046),.018,braid,8,**ARMOUR)

    def distress(self,v,value):
        if not getattr(self,'is_cloth',False):
            super().distress(v,value)
            return
        c=v.view('u1')[:,68:71]
        c[:]=np.clip(c*(.776+.343*value)[:,None],0,255)

    def censer(self):
        # A lit, hooded niche with throw vent and crown, at human scale.
        m=self.m
        m.profile([(-.349,.418),(.073,.446),(.117,.393),(.169,.293),(.34,.263),
                  (.416,.324),(.506,.353),(.529,.29),(.474,.186)],'6a5442',self.q(18),metal=.526)
        for j in range(8):
            a=j*PI*.25
            p=ry(a)@Z*.267
            m.rod(p+UP*.423,p+UP*1.076,.031,COAL,self.sides,.022,cap=False,metal=.53)
            if self.lev<2:
                m.rod(p+UP*.741,ry(a+.79)@Z*.264+UP*.922,.019,ORPIMENT,5,cap=False,**ARMOUR)
                m.ball(p+UP*.543,(.042,.059,.042),BELL,6,**ARMOUR)
        m.profile([(.455,.126),(.589,.199),(.821,.165),(1.036,.056)],'eb963b',self.q(15),glow=1.67)
        m.profile([(.941,.301),(1.01,.357),(1.084,.264),(1.33,.11),(1.382,.019)],TALLOW,
                  self.q(16),metal=.646,rough=.441)
        if self.lev<2:
            for h,r in ((.368,.3),(.544,.311),(.656,.274),(.891,.274),(1.061,.281)):
                self.m.torus((.0,h,.0),r,.026,ORPIMENT,I,self.q(22),5,**ARMOUR)
            m.torus((.0,1.414,.0),.091,.017,BELL,rx(.5*PI),self.q(16),5,**ARMOUR)

    def spar(self):
        # A mooring stanchion embedded in an existing wall, bearings, pegs and
        # sheave included. The lower pulley is free of the ground by 1.43 m.
        m=self.m
        p=np.array((.0,4.28,.0))
        m.rod((0.,-.417,.0),p+UP*.46,.19,'533827',9,.13,tile=2.7)
        m.box(p-X*.639,(2.43,.249,.34),'674c33',rz(-.048),tile=2.91)
        m.rod((0.,2.829,.0),p-X*1.243,.143,'594530',7)
        for h in (.4,.58,2.78,3.,4.03,4.47):
            self.m.torus((0.,h,.0),.191,.039,COAL,I,self.q(19),6,**ARMOUR)
        for k in range(2):
            q=p-X*1.609-UP*(.261+k*2.238)
            m.rod(q-Z*.171,q+Z*.171,.082,GRANITE,9)
            m.torus(q,.181,.074,MORTAR,rx(PI*.5),self.q(21),self.sides)
            for s in (-1.,1.):
                m.rod(q+Z*.131*s-UP*.231,q+Z*.131*s+UP*.314,.047,COAL,6,metal=.617)
                if not k:m.rod(q+X*.208*s,q+X*.208*s-UP*2.233,.023,SALT,6,cap=False)
        m.torus((-1.609,1.35,.0),.171,.038,COAL,rx(PI*.5),self.q(18),6,metal=.52)
        m.rod((-1.609,1.621,.0),(-1.609,1.436,.0),.055,COAL,6)

if __name__=='__main__':
    root=Path(sys.argv[2])
    measurements=json.loads((root/'Salt.json').read_text())['parameters']
    write_modules(root,measurements,[('clerestory',2,Lodge.cloister),('flier',11,Lodge.wing),
        ('openwork',2,Lodge.crown),('battle',32,Lodge.merlon),('bastion',1,Lodge.watch),
        ('storehouse',11,Lodge.hall),('fleche',10,Lodge.lantern),('standard',116,Lodge.streamer),
        ('pennant',116,lambda x:x.streamer(True)),('censer',3,Lodge.censer),('spar',7,Lodge.spar),
        ('gatewood',7,Lodge.leaves),('gateiron',27,Lodge.hardware)],
        860,'Dominion',Lodge)

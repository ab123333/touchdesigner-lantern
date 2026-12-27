"""Convert the existing real-time puzzle geometry into PBR sections.

Moving parts retain their metre-space pivots. Character models are replaced
at authoring time and no player or NPC is drawn twice.
"""
from sanctuary import *
import source


class Foundry:
    kind=0.
    def __init__(self,m):
        self.m=m
        m.zone=0
        m.at()
        self.illumination=[]
        self.box_groups=defaultdict(list)

    def metal(self,c,g):
        if c in ('ffca29','fa691d','bd7717','e2a654','e9ad5c','b67a42','a77546'):
            return BRASS,3,.434,.761,.151 if g or self.kind==5 else .0
        if self.kind==4:return '3c5753',8,.21,.227,.0
        if self.kind==11:return '721f1c',5,.847,.0,.0
        if self.kind==5:return 'ffbb54',3,.22,.12,4.2
        if self.kind==6:return '72bdc4',3,.217,.14,2.51
        if self.kind in (1.,8.) or c in ('a9b0b2','d6dbd9','908376','989081'):
            if c=='989081':return 'aba595',0,.741,.08,.0
            if self.kind==8.:return EDGE,2,.652,.0,.0
            return 'ad9f87' if c!='847b6d' else '8a887d',10 if c=='847b6d' else 1,.77,.0,.0
        if self.kind==3:return '866043',7,.72,.0,.0
        if c=='81efc9':return '81caf2',3,.44,.41,.44
        if c in ('242b32','364746'):return '30312f',3,.681,.62,.0
        if c in ('a66639','c58141','b57d39'):return 'c4843d',3,.413,.65,.0
        return '71685a',3,.59,.625,.0

    def box(self,g,center,size,color):
        if g in (122,131):return
        dye,mat,rough,metal,glow=self.metal(color,g)
        self.box_groups[g,dye,mat,rough,metal,glow].append((center,size))

    def rod(self,g,a,b,radius,color,n=10,caps=True):
        if g in (122,131):return
        if radius==.059 and n==5 and color=='e2a654':return
        dye,mat,rough,metal,glow=self.metal(color,g)
        if not caps and radius>2.3:
            dye,mat,rough,metal='a7a088',1,.75,.0
        self.m.at(mat=mat,joint=g)
        self.m.rod(a,b,radius,dye,n,cap=caps,rough=rough,metal=metal,glow=glow,tile=2.83 if radius>.417 else .733)
        if self.kind in (5.,6.) and color=='ffe7ab' and g==0:
            p=(np.asarray(a)+np.asarray(b))*.5
            self.illumination.append((p,self.kind==6.))

    def part(self,g,vs,faces,color):
        dye,mat,rough,metal,glow=self.metal(color,g)
        self.m.at(mat=mat,joint=g)
        pos=np.asarray(vs)
        # Keep all kerfs, including the hollows inside the working bell.
        for n in set(map(len,faces)):
            if n<3:continue
            block=pos[np.array([f for f in faces if len(f)==n])]
            t=unit(block[:,1]-block[:,0])
            normal=unit(np.cross(t,block[:,-1]-block[:,0]))
            v=np.cross(normal,t)
            q=block-block[:,0,None,:]
            uv=np.stack([np.sum(q*t[:,None,:],2),np.sum(q*v[:,None,:],2)],2)/2.
            fan=np.array([(0,j,j+1) for j in range(1,n-1)])
            tri=fan+np.arange(len(block))[:,None,None]*n
            self.m.add(block,tri,np.repeat(normal,n,0),uv,dye,np.repeat(t,n,0),rough=rough,metal=metal,glow=glow)

    def finish(self):
        m=self.m
        for (g,dye,mat,rough,metal,glow),rows in self.box_groups.items():
            m.at(mat=mat,joint=g)
            c,s=zip(*rows)
            m.boxes(c,s,dye,tile=2.83 if mat!=3 else 1.31,rough=rough,metal=metal,glow=glow)
        m.at()
        for p,cold in self.illumination:
            m.lamp(p,3.86 if cold else 5.37,4.73,(.16,.54,.91) if cold else (1.,.391,.118))


def crypt(m,root):
    g=source.load()
    # Retain all gameplay sockets and collision volumes. A fitted component
    # is drawn once, either by the masonry adapter or by the new ironworks.
    from ironworks import fittings,machined_bells,service_walk
    g.bell_mesh=lambda mesh,group,x,y,z,r:machined_bells(m,group,x,y,z,r)
    g.build_fittings=lambda mesh,fixtures:None
    g.build_wardens=lambda mesh:None
    g.build_equipment=lambda mesh:None
    adapter=Foundry(m)
    g.architecture(adapter)
    adapter.finish()
    fittings(m,g)
    service_walk(m,g)
    m.zone=0
    # These lanterns guide the eye in the dark. A torch is needed to see the path.
    for i,p in enumerate(g.VIALS):
        m.at(joint=25+i)
        m.profile([(-.141,.088),(-.084,.116),(.038,.11),(.113,.048),(.161,.046)],
                  'e56f2f',12,glow=2.07,mat=3)
        m.torus((0.,.159,0.),.046,.011,BRASS,n=13,**BRONZE)
    m.at()
    for kind,j,x,y,z,angle in g.FIXTURES:
        if kind in ('wheel','rest','lever','gate','cache'):
            tone=(.355,.67,.825) if kind=='lever' else (1.,.489,.116)
            p=(x-.42*math.sin(angle),y+1.77,z-.42*math.cos(angle))
            m.lamp(p,3.7 if kind!='rest' else 8.1,3.8,tone)
    for sign in (-1.,1.):
        for j in range(6):
            x,y,z=sign*8.64,-32.85,-24.14-2.01*j
            m.at((x,y,z))
            pillar(m,0.,-3.,0.,.612,11.54,COLD,False)
        x,y,z=sign*4.11,-32.75,-36.63
        relic(m,root,'gothic_statue',12,1.51,(x,y,z),-sign*.361,'cabd9e')
        m.at()
        m.lamp((x*.83,y+1.58,z+1.85),14.,6.,(.241,.521,.701))
        m.lamp((sign*2.61,-29.47,-30.7),13.,9.72,(.644,.351,.113))
        m.lamp((sign*2.63,1.46,-2.61),3.76,5.3,(.17,.414,.749))
    m.lamp((.0,-29.31,-35.21),18.,7.61)
    m.lamp((2.478,-29.74,-29.77),47.,9.25,(.315,.478,.814))
    m.lamp((.0,-12.59,-22.1),9.21,6.71,(.54,.41,.22))
    m.at()
    m.chunk=0

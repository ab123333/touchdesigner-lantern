"""Cast metal, shattered flight feathers and meteoric ore.

Each casting, hinge and meteor is drawn in the same coordinate system as
the combatant, including in the free photo camera and on the reverse side.
"""
from cloister import *
from filigree import stud

GARNET='912725'
GOLD='ddb777'
AQUA='68d2f0'
IVORY='fdf1bc'
LAVA='ff642d'
GLACIER='befbff'
SHELL=dict(mat=28,metal=.66,rough=.424,depth=.79)
RIM=dict(mat=27,metal=.835,rough=.331,depth=.368)
LIGHT=dict(mat=3,metal=.21,rough=.212,depth=.22,glow=4.721)
INNER=dict(mat=3,metal=.49,rough=.376,depth=.591,glow=1.276)

def pinion(m,k,j,s,colour=GOLD,lit=True):
    """Twelve facets at each of 44 stations carry two genuine flutes."""
    name='wing%d'%j
    axis=k[name+'_p'].copy()
    axis[:,0]*=s
    tri=k[name+'_f']
    if s<0:tri=tri[:,::-1]
    nor=normals(axis,tri)
    pts=axis[:-2].reshape(-1,12,3)
    dye=np.array([rgb(colour),rgb(INLAY),rgb('9b6939'),rgb('43332b'),rgb('f6d691'),
                  rgb('3b3028'),rgb('896444'),rgb(WARM),rgb(colour),
                  rgb('876145'),rgb('d4ac79'),rgb('735840')])
    c=np.vstack((np.tile(dye,(44,1)),[rgb(colour),rgb(colour)]))
    c*=.811+.071*nor[:,1:2]+.294*k[name+'_noise'][:,None]
    uv=np.stack((axis[:,0]*3.17+axis[:,2],axis[:,1]*1.09),1)
    m.add(axis,tri,nor,uv,c,**RIM)
    # The little scarlet scales are riveted onto the back. Reversing
    # the blade never exposes the empty back of a decorative texture.
    for a in (3,5,10):
        path=pts[:,a]
        m.path(path,np.linspace(.013,.002,len(path)),GOLD if a==10 else IVORY,n=5,
               **(INNER if lit else SHELL))
    for a in (0,8):
        m.path(pts[1:,a],np.linspace(.014,.001,len(pts)-1),IVORY,5,**(LIGHT if lit else RIM))
    for i in range(6,29,4):
        with socket(m,pts[i,10],ry(PI)@rz(-.163*s),.661):
            m.dress([(.0,0.,0.)],(.09,.09,.03),GARNET,[rz(PI*.25)],cut=.008,**RIM)
            stud(m,.021*Z,Z,.027)
    origin=pts[11,4]+Z*.033
    for a,thick,c in ((.103,.02,COAL),(.081,.015,GOLD),(.049,.007,IVORY)):
        m.torus(origin,a,thick,c,FACE,n=17,k=5,**WIRE)
    m.ball(origin,(.047,.084,.034),'ee4327',11,**(LIGHT if lit else SHELL))
    # Barbs and overlapping vanes taper in several planes around the spar.
    for i in range(7):
        u=i/6.
        root=pts[6+3*i,8]+Z*.017
        tip=UP*(.49+.28*u)+X*(.19+.12*u)*s-Z*(.13+.09*u)
        with socket(m,root,rx(-.23-.13*u)):
            quill(m,tip[1],tip[0],.062+.039*u,s*.32,
                  'a87343' if i%2 else '987249',.218,.061 if lit else .0,True)
        m.rod(pts[5+i*3,0],pts[9+i*3,0]-X*.097*s+UP*.073,.032,MOSS,n=5,r2=.003,**SHELL)
    m.rod((0.,.0,-.061),(.0,.0,.133),.149,BLUE,14,**SHELL)
    m.torus((.0,.0,.128),.139,.016,INLAY,FACE,n=21,**RIM)
    m.rod((0.,.0,.132),(.0,.0,.18),.065,GOLD,8,**RIM)


def cleave(k,j):
    """Plane fractures across a Grape casting. Retain its closed mesh and weathering."""
    name='iron%d'%j
    body=k[name+'_p']*np.array([1.,.737 if j==1 else 1.,.882])
    noise=k[name+'_noise']
    # Bounding planes, offset from the ore centre. Take the nearer of
    # intersecting faces along each original ray, and carve recessed fissures.
    idx=np.arange(16.)
    elev=(idx+.5)/8.-1.
    psi=idx*2.399963+j*1.38
    span=np.sqrt(1.-elev**2)
    planes=np.stack((np.sin(psi)*span,elev,np.cos(psi)*span),1)
    planes/=np.expand_dims(.882+.123*np.sin(3.52*idx+1.94*j),1)
    sides=unit(body)@planes.T
    a,b=np.partition(sides,-2,axis=1)[:,-2:].T
    x,y,z=unit(body).T
    diagonal=abs(.64*x-.491*z+y*.865+noise*.467+.24*j-.15)
    fracture=np.minimum(.929*(b-a)+abs(.127*x+.316*z+noise)*.165,diagonal*.514)
    heat=np.maximum(.0,1.-fracture/.083)**1.4
    r=(.77/b+.12*np.linalg.norm(body,axis=1)+.162*noise-.072*heat)
    v=unit(body)*r[:,None]
    v[:,0]=.828*v[:,0]+(.129-.113*j)*v[:,1]
    v[:,1]*=1.165-.124*j
    v[:,2]*=.792+.073*j
    return v,k[name+'_f'],heat,noise


def iron(m,k,j,p=(.0,.0,.0),scale=1.,dye='45435a',fire=AQUA,glow=2.4):
    v,tri,flux,noise=cleave(k,j)
    n=normals(v,tri)
    t=unit(np.cross(n,UP))
    t[abs(n[:,1])>.963]=X
    uv=np.stack((v[:,0]+.78*v[:,2],v[:,1]+.14*v[:,2]),1)*1.025*m.scale*scale
    c=rgb(dye)*(.952+.929*noise[:,None]+.287*n[:,1:2])
    shade=c*(1.-flux[:,None])+rgb(fire)*flux[:,None]
    surface=np.stack([glow*flux+.008,.931-.652*flux],1)
    m.add(p+v*scale,tri,n,uv,shade,t,mat=19,metal=.273,rough=.513,at2=surface)
    # Several clusters of twinned mineral needles emerge through the rind.
    for i in range(5):
        a=ry(i*2.39996+.928*j)@rx(.287-.886*math.cos(1.537*i+.612*j))
        root=a@Z
        for h in (-1,1):
            stem=a@unit(np.array([.218*h,.283*math.sin(i+h),1.]))
            base=p+scale*(root*.472+a@X*(.127*h))
            end=base+scale*stem*(.471+.093*h+.133*math.sin(i*3.46-j))
            m.rod(base,end,.183*scale,'364857',n=5,r2=.103*scale,**SHELL)
            tip=end+stem*scale*(.317+.152*math.cos(i+j))
            m.rod(end,tip,.103*scale,'6f9fae',n=5,r2=.009*scale,**RIM)
            m.rod(end+a@X*(.079*scale),tip,.026*scale,fire,n=4,r2=.006*scale,**INNER)


def copper(m,k):
    m.zone=1
    m.chunk=852
    for j in range(6):
        s=-1. if j<3 else 1.
        m.at(joint=75+j)
        pinion(m,k,j%3,s)
        if j%3 in (0,1):
            # A plated secondary short spur is pitched away from the pinion.
            with socket(m,(.0,.177,-.011),ry(s*.69)@rz(.131*s),.56):
                quill(m,1.62,-s*.19,.169,-s*.31,'722d23',.367,.071,True)
    m.at(joint=81)
    m.dress([(.0,-.039,-.051)],(.431,.651,.24),BLUE,cut=.041,**SHELL)
    for s in (-1.,1.):
        m.dress([(s*.292,.0,-.112)],(.187,.517,.211),WARM,[rz(-s*.062)],cut=.023,**RUST)
        studs(m,(s*.298,.0,-.212),-Z,[(.0,j*.122,.0) for j in range(-1,2)],.032)
    cog(m,(.0,.03,-.199),.367,.081,21,TARNISH,7)
    m.at(joint=82)
    for radius,t,c in ((.712,.021,COAL),(.648,.018,WARM),(.621,.009,IVORY),(.597,.007,MOSS)):
        m.torus((0.,.0,-.294),radius,t,c,FACE,n=56,k=6,**(LIGHT if c==IVORY else RIM))
    for i in range(21):
        v=rz(i*TAU/21.)@UP
        m.rod(v*.421-Z*.289,v*.786-Z*.289,.018,INLAY,6,.008,**WIRE)
        if i%3==1:m.ball(v*.809-Z*.289,(.039,.039,.028),IVORY,9,**LIGHT)
    m.at(joint=116)
    for x in (-1.,1.):
        m.rod((x*.041,.164,.0),(x*.057,1.172,.0),.023,IVORY,7,.013,**LIGHT)
        m.rod((x*.061,.757,.0),(x*.098,1.531,.0),.039,GOLD,6,.004,**INNER)
    m.torus((.0,1.196,.0),.304,.01,IVORY,FACE,n=30,k=6,**LIGHT)
    m.at()


def fracture(m,k):
    m.zone=1
    m.chunk=853
    m.at(joint=83)
    # Latitudes cross the brass tangential frame and the inhabited outer arc.
    for i,(r,start,limit,tilt) in enumerate(((1.71,.213,5.43,.0),(1.91,1.74,7.214,.16),
                                              (1.343,-.944,3.49,-.236))):
        a=np.linspace(start,limit,76)
        u=rx(tilt)
        p=np.array([(rz(v)@UP*r) for v in a])@u.T
        m.path(p,.043 if i!=2 else .034,BLUE,n=7,**SHELL)
        m.path(p+Z*.047,.011,GLACIER,n=5,**LIGHT)
        m.path(p-Z*.037,.015,WARM,n=5,**WIRE)
        for j in range(1,len(a),3):
            v=u@rz(a[j])@UP
            m.rod(p[j]-v*.077,p[j]+v*(.252 if j%4 else .121),.021,INLAY,n=5,r2=.007,**WIRE)
        for end in (0,-1):
            m.ball(p[end],(.083,.071,.093),GLACIER,10,**LIGHT)
    for j in range(13):
        a=TAU*j/13.
        u=rz(a)
        p=u@UP*1.68
        with socket(m,p,u@rx(-.32)):
            m.rod((0.,-.084,.0),(.0,.333,.0),.071,'3b4350',5,.004,**SHELL)
            m.rod((0.,.0,.042),(.0,.329,.011),.018,AQUA,6,.003,**LIGHT)
    for j in range(4):
        m.at(joint=84+j)
        size=(.231,.332,.267,.18)[j]
        iron(m,k,(j+1)%3,scale=size,dye='3f4346',glow=4.74)
        m.torus((.0,.0,.0),size*1.28,.021,INLAY,rx(.736),n=27,k=5,**RIM)
        for i in range(7):
            v=(ry(i*TAU/7.)@rx(.277*i))@Z
            m.rod(v*size*.7,v*size*1.421,.022,AQUA,5,.004,**LIGHT)
    m.at(joint=117)
    for s in (-1.,1.):
        m.rod((s*.038,.086,.0),(s*.062,1.218,.0),.021,AQUA,6,.015,**LIGHT)
    m.at()


def stoke(m,k):
    m.zone=0
    m.chunk=854
    m.at(joint=88)
    bronze(m,k,'orb','633c2c',.28,.741)
    for h,r in [(-.22,.213),(-.163,.247),(-.09,.301),(.014,.331),(.153,.259)]:
        m.torus((0.,h,0.),r,.021,LAVA,n=24,k=5,**LIGHT)
    for s in (-1.,1.):
        p=s*X*.469
        m.rod((0.,.0,.0),p+Z*.127,.137,COAL,n=9,**SHELL)
        m.rod(p+Z*.126,p+Z*.333,.127,WARM,n=10,**SHELL)
        m.path([(.0,-.16,-.112),(.25*s,-.303,-.092),(.397*s,-.26,.413),
                (.494*s,-.093,.688)],.043,WARM,8,**RIM)
    for j in range(2):
        m.at(joint=89+j)
        s=j*2-1
        for sign in (-1.,1.):
            with socket(m,(sign*.129,.047,.097*sign),rz(-s*.073*sign),.819 if sign==s else 1.18):
                bronze(m,k,'stack','754831',.231,.881)
                # Multi-layered furnace louvres around two working vents.
                for h,r in ((.037,.246),(.316,.213),(.421,.183),(.582,.154),(.683,.213)):
                    m.torus((0.,h,0.),r,.0135,INLAY if h>.6 else LAVA,n=21,k=6,
                             **(RIM if h>.6 else INNER))
                m.rod((0.,.419,.0),(.0,.712,.0),.121,'ff8b39',12,.127,**LIGHT)
                for i in range(10):
                    v=ry(i*TAU/10.)@Z
                    m.rod(v*.26+.04*UP,v*.196+.713*UP,.022,'302923',6,.012,**RUST)
                    m.rod(v*.217+.654*UP,v*.243+(.754+.21*(i%2))*UP,.033,COAL,5,.003,**RIM)
                m.ball(UP*.709,(.114,.091,.112),'ffe38b',12,**LIGHT)
        m.dress([(.0,.0,.0)],(.694,.251,.46),COAL,cut=.066,**SHELL)
        chain(m,(-.331,.097,.113),(.334,.09,.128),.041,.292)
    m.at(joint=118)
    for s in (-1.,1.):
        m.rod((s*.041,.179,.0),(s*.079,1.091,.0),.021,LAVA,6,.019,**LIGHT)
        m.torus((.0,.981,.357*s),.241,.023,LAVA,FACE,n=20,k=6,**LIGHT)
    m.at()


def vestments(m,k):
    copper(m,k)
    fracture(m,k)
    stoke(m,k)
    m.chunk=0

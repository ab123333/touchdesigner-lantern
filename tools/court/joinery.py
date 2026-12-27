"""Animated locks, handwheels and brake mechanisms shared across the coast."""
from filigree import *


def wheel(m,r,spokes=6,c=BRASS,lever=False,back=-1.,rays=True):
    # Embossed grip, open inner ring, spokes turned on a lathe and pegged.
    with socket(m,(0.,0.,0.),s=r):
        m.torus((0.,0.,0.),1.,.093,c,FACE,62,10,**GILT)
        for h in (-.051,.051):
            m.torus(Z*h,.929,.019,COPPER,FACE,56,6,**AGED)
        m.torus((.0,.0,.0),.729,.027,FERROUS,FACE,48,7,**AGED)
        for j in range(spokes):
            a=j*TAU/spokes
            with socket(m,(.0,.0,.0),rz(a)):
                m.profile([(.093,.058),(.219,.087),(.258,.083),(.281,.054),
                           (.534,.041),(.696,.058),(.737,.066),(.807,.042),
                           (.919,.073),(1.018,.068),(1.109,.071 if rays else .002)],
                          c,12,tile=1.456,**GILT)
                for h,w in ((.221,.092),(.74,.067),(.897,.076)):
                    m.torus(UP*h,w,.022,COPPER_GREEN,n=13,k=6,**AGED)
                if rays:
                    m.rod(UP*1.081,UP*1.28,.064,FERROUS,11,.072,**WOOD)
                    m.ball(UP*1.278,(.077,.086,.077),ALLOY,12,**GILT)
                for s in (-1.,1.):
                    m.path([(0.,.294,0.),(.133*s,.478,.0),(.159*s,.612,0.),(.071*s,.728,.0)],
                           [.031,.021,.016,.018],ALLOY,5,**GILT)
        for sign in (-1.,1.):
            z=sign*Z
            m.rod(z*.062,z*.133,.237,FERROUS,24,.221,**AGED)
            m.torus(z*.126,.218,.033,c,FACE,28,8,**GILT)
            m.rod(z*.133,z*.164,.157,ALLOY,12,.134,**GILT)
            stud(m,z*.16,z,.098,COPPER_GREEN,6)
            studs(m,z*.132,z,[rz(a*PI/4)@UP*.176 for a in range(8)],.024,c,7)
            pts=[rz(a*TAU/spokes)@UP for a in range(spokes)]
            studs(m,z*.078,z,pts,.054,'978563',9)
        if lever:
            a=UP-.08*Z
            p=UP+back*Z*.079
            m.rod(p,p+back*Z*.391,.051,FERROUS,12,**AGED)
            m.rod(p+back*Z*.122,p+back*Z*.416,.074,'765643',12,.081,**WOOD)
            for z in (.077,.159,.368,.421):
                m.torus(p+back*Z*z,.072,.019,c,FACE,16,6,**GILT)
            stud(m,p+back*Z*.427,Z*back,.062)

def axle(m,width,r,stops=(-1.,1.)):
    m.rod((0.,0.,-width*.5),(0.,0.,width*.5),r,FERROUS,28,tile=.851,**AGED)
    for s in stops:
        p=Z*s*width*.458
        m.rod(p-Z*.056,p+Z*.056,r*1.42,COPPER_GREEN,24,**AGED)
        m.torus(p+Z*.061,r*1.26,.019,ALLOY,FACE,25,6,**GILT)
        m.torus(p-Z*.057,r*1.26,.019,ALLOY,FACE,25,6,**GILT)

def winding(m,width,r):
    # A helical winding around the barrel. End flanges cannot catch the rope.
    m.rod(-Z*width*.5,Z*width*.5,r,'674a36',22,**WOOD)
    for s in (-1.,1.):
        a=s*Z*.5*width
        m.rod(a,a+Z*.045*s,1.58*r,FERROUS,29,**AGED)
        m.torus(a+Z*s*.036,r*1.531,r*.086,COPPER,FACE,32,6,**GILT)
    turns=int(width/.043)
    a=np.linspace(0.,TAU*turns,turns*22+1)
    coil=np.stack(((r+.019)*np.cos(a),(r+.019)*np.sin(a),np.linspace(.021-width*.5,width*.5-.021,len(a))),1)
    m.path(coil,.021,'977150',8,tile=.471,**WOOD)


def brake(m,where):
    # A narrow side gear winds the catch clear of its notch. All shafts, collars
    # and rope ends have a solid support on either side of the bearing.
    m.at(where)
    m.dress((0.,.01,.126),(1.232,.328,1.34),'827565',cut=.064,weather=.216,mat=2)
    m.profile([(.048,.537),(.161,.582),(.229,.548),(.373,.503),(.648,.417),
               (.779,.447),(.842,.51),(.93,.52)],'8d8572',32,z=.134,tile=1.621,mat=11)
    for y,r in ((.253,.546),(.69,.453),(.888,.501)):
        m.torus(UP*y+Z*.134,r,.043,FERROUS,n=32,k=7,**AGED)
    for z in (-.234,.584):
        m.dress((0.,1.137,z),(.522,.617,.157),'584539',cut=.046,weather=.14,**WOOD)
        m.dress((-.237,1.395,z),(1.216,.194,.182),FERROUS,cut=.024,**AGED)
        for x in (-.646,.0):
            p=np.array([x,1.38,z])
            m.torus(p,.135 if not x else .093,.057,'74604c',FACE,28,7,**AGED)
            studs(m,p-Z*.096,-Z,[(s*.089,y,.0) for y in (-.061,.061) for s in (-1.,1.)],.024)
    m.dress((-.765,.864,.251),(.162,1.746,.994),FERROUS,cut=.022,**AGED)
    m.rod((-.646,1.38,-.347),(-.646,1.38,.791),.082,FERROUS,16,**AGED)
    m.at(joint=608)
    wheel(m,.49,6,BRASS,True)
    with socket(m,Z*.693):axle(m,1.421,.108)
    with socket(m,Z*.713):winding(m,.485,.156)
    cog(m,Z*1.275,.465,.13,22,'724e36',7)
    m.at(joint=609)
    cog(m,(0.,.0,.0),.212,.126,10,ALLOY,4,.615)
    m.rod(-Z*.227,Z*.122,.072,FERROUS,13,**AGED)
    m.rod(Z*.094,Z*.169,.093,BRASS,8,**GILT)
    stud(m,Z*.167,Z,.054,COPPER_GREEN)
    m.at(where)
    # Bell-crank housing set into the windmill, plus a taut braided pull.
    m.rod((-.764,.46,.546),(-1.12,4.413,1.26),.095,'553f30',10,**WOOD)
    m.rod((.474,-.13,.633),(-1.12,4.413,1.26),.078,FERROUS,10,**AGED)
    m.rod((-1.113,4.417,1.216),(-2.197,4.683,2.449),.147,'6c4c32',12,**WOOD)
    for y in (2.44,3.471):
        v=np.array([-.764,.46,.546])+np.array([-.356,3.953,.714])*((y-.46)/3.953)
        m.torus(v,.106,.024,COPPER,n=18,k=6,**AGED)
    with socket(m,(-1.011,4.133,.979)):
        axle(m,.61,.067)
        m.torus((0.,0.,0.),.207,.049,COPPER,FACE,23,7,**GILT)
        m.rod(-Z*.037,Z*.037,.213,FERROUS,20,**AGED)
    braid(m,[(-.167,1.412,.242),(-.913,4.148,.891),(-1.036,4.348,.937),
             (-1.217,4.183,.948),(-1.484,3.716,1.035)],.036,.226,3)
    m.at(joint=610)
    # A visible cast-iron counterweight descends after the brake is released.
    m.profile([(-.518,.124),(-.463,.152),(-.412,.158),(-.147,.127),(-.081,.112),(.0,.026)],
              '746352',21,**AGED)
    m.torus(-UP*.389,.154,.023,ALLOY,n=19,k=6,**GILT)
    m.torus(-UP*.133,.128,.019,ALLOY,n=19,k=6,**GILT)
    m.torus(-UP*.481,.134,.019,COPPER,n=19,k=6,**GILT)
    m.at(joint=611)
    # This length stretches in Y only, between the fixed fairlead and the weight.
    m.rod((.0,.0,.0),UP,.037,'877452',10,**WOOD)
    m.at(where)
    m.lamp((.741,1.673,-.911),5.23,3.2,(.943,.617,.288))
    m.at()

def diopter(m,p,index):
    """A real open sight with two coaxial bearings and independent index ring."""
    shade=('86c6b3','e2a456')[index]
    with socket(m,p):
        for side in (-1.,1.):
            foot=X*.833*side-UP*2.54
            with socket(m,foot):
                m.dress((0.,.061,.0),(.491,.219,.462),FERROUS,cut=.034,**AGED)
                m.profile([(.106,.211),(.201,.176),(.238,.173),(.259,.137),(.365,.127),
                           (.431,.099),(.93,.081),(1.15,.087),(2.36,.078),
                           (2.467,.114),(2.523,.156),(2.634,.137),(2.712,.102),
                           (2.888,.089),(3.093,.118),(3.291,.019)],FERROUS,21,**AGED)
                for h in (.245,2.473,2.606,3.1):
                    m.torus(UP*h,.133,.014,shade,I,23,6,**GILT)
                for a in (0.,PI*.5,PI,-PI*.5):
                    v=ry(a)@Z
                    m.rod(v*.086+UP*.391,v*.084+UP*2.41,.013,ALLOY,6,.009,**GILT)
                m.path([UP*.41+Z*.122,UP*.641+Z*.141,UP*.978+Z*.088],
                       [.031,.023,.016],COPPER_GREEN,7,**GILT)
            m.rod(X*.922*side,X*.416*side,.063,BRASS,15,**GILT)
            m.rod(X*.904*side,X*.986*side,.109,FERROUS,12,**AGED)
            stud(m,X*.999*side,X*side,.087)
            for d in (.54,.62,.726):
                m.torus(X*d*side,.079,.023,ALLOY,rz(PI/2),16,6,**GILT)
            q=X*side
            m.path([q*.833-UP*.417,q*.639-UP*.361,q*.637-UP*.16,q*.422-UP*.111],
                   [.044,.028,.017,.016],COPPER,8,**GILT)
            m.torus(q*.672-UP*.261,.078,.014,BRASS,FACE,18,6,**GILT)
        m.torus((0.,.0,.0),.459,.047,FERROUS,FACE,56,9,**AGED)
        m.torus((0.,.0,.0),.423,.016,ALLOY,FACE,55,7,**GILT)
        m.torus((0.,.0,.0),.351,.036,BRASS,FACE,59,9,**GILT)
        m.torus((.0,.0,-.026),.318,.009,shade,FACE,52,6,mat=3,metal=.34,glow=.763)
        m.torus((.0,.0,.026),.318,.009,shade,FACE,52,6,mat=3,metal=.34,glow=.763)
        for i in range(4):
            u=rz(i*PI*.5)@UP
            m.rod(u*.354,u*.24,.023,BRASS,9,.003,**GILT)
            m.torus(u*.501,.049,.011,BRASS,FACE,18,6,**GILT)
        phase=np.arange(60)*TAU/60.
        rot=[rz(t) for t in phase]
        m.boxes([a@UP*.453-Z*.044 for a in rot],[(.008,.031+.037*(j%5==0),.014) for j in range(60)],
                ALLOY,rot,**GILT)
    # Moving vernier on the outside, never a bright disc obscuring the target.
    m.at(joint=612+index)
    m.torus((.0,.0,-.053),.393,.016,COPPER,FACE,60,7,**GILT)
    m.torus((.0,.0,.053),.393,.016,COPPER,FACE,60,7,**GILT)
    for i in range(6):
        v=rz(i*PI/3)@UP
        p=v*.394
        m.rod(p-Z*.068,p+Z*.068,.019,ALLOY,8,**GILT)
        if i%3==0:
            m.path([p*1.04-Z*.057,p*1.235-Z*.076,p*1.329-Z*.079],
                   [.017,.042,.001],shade,7,**GILT)
    m.at(joint=435+index)
    m.torus((.0,.0,.0),.271,.011,shade,FACE,46,6,mat=3,glow=2.83)
    for j in range(4):
        p=rz(j*PI*.5)@UP
        m.rod(p*.271,p*.203,.018,shade,9,.002,mat=3,glow=2.61)
    m.at()

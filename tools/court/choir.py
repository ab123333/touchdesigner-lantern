"""Stone, glass and machinery built around the playable tidehall lattice."""
from basilica import *
from tidehall import (TIDE_CENTRE,TIDE_LANDS,TIDE_FLIGHTS,TIDE_GONG,TIDE_RELIC,
                      TIDE_EXIT,TIDE_STOPS,TIDE_HANDLE,TIDE_PIVOT,TIDE_LAMPS)
from filigree import braid

GLINT='ffe2a3'
FOAM='6acfc6'
STONE='857d73'
DULL='5d4e40'
DARK='393337'
GLASS=dict(mat=3,metal=.26,rough=.315,depth=.22,glow=2.42)
TIMBER=dict(mat=7,rough=.68,depth=.85)

def sconce(m,p,c=GLINT,scale=1.,bright=1.):
    """Six-sided pilgrim lamp. Bent stays return through the lower cage."""
    with socket(m,p,s=scale):
        m.profile([(.0,.143),(.073,.154),(.096,.105),(.164,.098),(.259,.171),
                   (.298,.166),(.319,.141),(.344,.081)],DULL,12,**RUST)
        m.profile([(.293,.117),(.388,.127),(.524,.114),(.594,.078)],c,12,**GLASS)
        m.profile([(.572,.19),(.592,.183),(.672,.096),(.709,.074),(.742,.016)],MOSS,8,**WIRE)
        for j in range(6):
            v=ry(TAU*j/6)@Z
            m.path([v*r+UP*h for r,h in [(.11,.282),(.151,.4),(.14,.519),(.112,.61)]],
                   .014,INLAY,5,**WIRE)
        for h in (.32,.569):m.torus((0.,h,0.),.149,.021,WARM,n=14,k=5,**WIRE)
        m.torus((0,.757,.0),.06,.015,INLAY,FACE,n=10,k=5,**WIRE)
        if bright>0.:
            m.lamp((0,.45,0),bright*4.1,3.48,(.266,.815,1.) if c==FOAM else (1.,.452,.128))

def sections(m,k,rng):
    """The collision plane is halfway up each step, never above a whole riser."""
    m.at()
    m.chunk=823
    for i,(a,b,w,steps) in enumerate(TIDE_FLIGHTS):
        v=np.asarray(b)-a
        length=math.hypot(v[0],v[2])
        heading=math.atan2(v[0],v[2])
        depth,dh=length/steps,v[1]/steps
        alpha=math.atan2(v[1],length)
        with socket(m,a,ry(heading)):
            pos=[];dims=[];cols=[]
            for j in range(steps):
                z=depth*(j+.5)
                split=.615*math.sin(j*3.54)
                for lo,hi in [(-w,split),(split,w)]:
                    pos.append(((lo+hi)*.5,j*dh-.124,z))
                    dims.append((hi-lo-.012,dh+.248,depth-.009))
                    cols.append(rgb('918779' if i==0 else '85837d')*rng.uniform(.77,1.23))
                if j%4==1:
                    for side in (-1.,1.):
                        m.box((side*(w-.143),dh*(j+.5)+.003,z),
                              (.166,.016,depth*.71),WARM,mat=3,metal=.76)
            m.dress(pos,dims,np.asarray(cols),cut=.021,weather=.554,**BONE)
            for j in (-1.,1.):
                with socket(m,(j*(w+.077),.5*v[1]-.41,length*.5),rx(-alpha)):
                    m.dress([(.0,.0,.0)],(.373,.82,np.linalg.norm(v)+.09),STONE,cut=.055,**SALT)
                    m.box((0,.412,.0),(.332,.103,np.linalg.norm(v)+.22),DULL,**WIRE)
                    m.box((j*.191,-.168,.0),(.074,.094,np.linalg.norm(v)),WARM,**RUST)
                anchors=[]
                for q in (np.linspace(.09,.937,5) if i>0 else np.linspace(.087,.89,4)):
                    point=(j*(w+.091),v[1]*q,length*q)
                    anchors.append(np.asarray(point)+.72*UP)
                    with socket(m,point,s=.393):
                        bronze(m,k,'mount',COAL,.51)
                        m.ball((.0,2.16,.0),(.22,.18,.22),FOAM if i==1 else INLAY,8,**GLASS)
                for left,right in zip(anchors,anchors[1:]):
                    chain(m,left,right,.071,.29)
    for idx,(l,r,b,t,h) in enumerate(TIDE_LANDS):
        m.chunk=824+idx//4
        m.at()
        x,z=(l+r)*.5,(b+t)*.5
        w,u=r-l,t-b
        m.dress([(x,h-.421,z)],(w,.544,u),COAL,cut=.076,mat=11)
        m.dress([(x,h-.324,z)],(w+.094,.113,u+.084),WARM,cut=.025,**RUST)
        m.dress([(x,h-.596,z)],(w+.173,.115,u+.137),MARBLE,cut=.023,**SALT)
        cnt=max(3,round(w/1.13));fra=max(3,round(u/1.11))
        pts=[(l+w*(i+.5)/cnt,h-.111,b+u*(j+.5)/fra) for i in range(cnt) for j in range(fra)]
        # Recess the lift well. The empty lower stop is a shallow stone sill.
        if idx==0:pts=[(a,y-.169,c) for a,y,c in pts]
        colors=np.array([rgb('71706d' if j%2==0 else '85877f')*rng.uniform(.76,1.12) for j in range(len(pts))])
        m.dress(pts,(w/cnt-.016,.22,u/fra-.014),colors,cut=.023,tile=1.501,weather=.38,mat=2)
        for a in (l+.113,r-.113):
            m.box((a,h+.002,z),(.047,.015,u-.25),WARM,**WIRE)
        for d in (b+.118,t-.118):
            m.box((x,h+.002,d),(w-.182,.015,.047),WARM,**WIRE)
    # The axle and the six piers are solid all the way to the earth.
    for x,z,y,r in [(5.,-534.,66.,2.06),(5.,-514.,74.,1.72),(14.,-514.,74.,2.01),
                    (23.,-514.,74.,1.73),(23.,-534.,82.,1.84),
                    (14.,-495.,74.,1.74),(14.,-526.8,74.,1.72)]:
        m.at()
        pillar(m,x,48.,z,r,y-48.-(.97 if x==14. and z==-514. else .49),STONE,False)
    # Undercroft ribbing leaves the entire route visible from below.
    pillar(m,8.56,48.,-534.,1.02,24.14,STONE,False)
    arch(m,15.78,71.14,-534.,6.31,9.41,.877,2.31,STONE,n=16)
    # One bay on each side of the spinning axle. Leave the rail and
    # all four corners of the lift free through the full 16 m travel.
    for x in (9.5,18.5):arch(m,x,64.81,-514.,3.54,6.98,.891,2.61,STONE,n=14)
    for x,y in ((5.,63.33),(23.,71.32)):
        with socket(m,(x,y,-524.),ry(PI*.5)):
            arch(m,.0,-2.07,.0,8.41,3.83,.66,2.96,STONE,n=15)
            for s in (-1.,1.):
                m.dress([(0,3.91,s*1.24)],(20.87,.472,.29),COAL,[rz(-.484 if x==5. else .484)],cut=.052,**RUST)
                for j in range(7):
                    p=-6.+2.14*j
                    # Descend from the sloping stone stringer into the arch.
                    base=-2.07+3.83*math.sqrt(max(0.,1.-(p/8.43)**2))
                    end=3.91+(-.5263 if x==5. else .5263)*p
                    if end>base:m.rod((p,base,s*1.24),(p,end,s*1.24),.117,MOSS,n=8,**RUST)
    # Three bright nails at both sides of the jump. The shell hangs below.
    for z in (-523.23,-520.76):
        for x in (-.84,.0,.84):
            with socket(m,(x if z> -522. else x+14.,.0 if z> -522. else 74.,.0)):
                m.joint=54 if z> -522. else 0
                # Local X rotates onto the north/south axis with its deck.
                if m.joint:
                    m.offset=np.array((-6.73,.0,x))
                    q=0.
                else:q=z
                m.rod((.0,-.014,q),(.0,.023,q),.083,GLINT,8,**GLASS)
                m.torus((.0,.016,q),.119,.02,WARM,n=12,k=5,**WIRE)
            m.joint=0
    for x,y,z in TIDE_LAMPS:
        m.dress([(x,y-.226,z)],(.74,.473,.78),STONE,cut=.062,**SALT)
        sconce(m,(x,y,z),FOAM if z>=-520. else GLINT,1.66,1.78)
    m.at()

def dial(m,k):
    m.zone=1
    m.chunk=828
    m.at(joint=54)
    # Clockwise at the face of a removed hour hand. Planks alternate two
    # lengths to expose the ends and prevent an unbroken texture repeat.
    for side in (-1.,1.):
        for i in range(14):
            x=side*(2.01+.356*(i+.5))
            m.dress([(x,-.125,.0)],(.343,.25,2.762-.07*math.sin(i*2.698)),
                    '927350' if i%2 else '7e684e',cut=.022,tile=1.87,weather=.31,**TIMBER)
        for u in (-1.,1.):
            m.dress([(side*4.231,-.357,u*1.14)],(5.5,.65,.233),DARK,cut=.035,**RUST)
            m.dress([(side*4.52,-.031,u*1.346)],(4.94,.101,.128),WARM,cut=.028,**WIRE)
            studs(m,(0.,.008,.0),UP,[(side*(2.11+.356*(j+.24)),0.,u*.999) for j in range(14)],.047)
            for j in range(4):
                x=side*(2.355+j*1.396)
                m.box((x,-.353,u*1.19),(.142,.728,.334),MOSS,**RUST)
                m.rod((x,-.33,u*1.21),(x,-.33,u*1.437),.105,INLAY,9,**WIRE)
            m.box((side*4.42,.001,u*.635),(4.89,.021,.056),WARM,**WIRE)
        m.rod((side*2.04,-.407,.0),(side*5.7,-.527,.0),.244,DULL,8,**RUST)
        for i in range(6):
            c=2.643+.633*i
            for u in (-1.,1.):
                m.box((c*side,.012,.131*u),(.383,.013,.048),INLAY,
                      ry(.735*u*side),mat=3,metal=.57,glow=.36)
    # A flush stone dial can carry a stationary player's position while turning.
    m.rod((.0,-.73,.0),(.0,.025,.0),2.478,BLUE,72,mat=2,rough=.516)
    for r,t,c in [(2.49,.07,INLAY),(2.24,.061,DULL),(2.13,.036,WARM),
                  (1.84,.024,FOAM),(1.57,.028,INLAY),(.797,.036,WARM),(.5,.018,FOAM)]:
        m.torus((0.,.011,.0),r,t,c,n=72,k=7,**(GLASS if c==FOAM else WIRE))
    for j in range(48):
        u=ry(j*PI/24.)
        if not j%6:
            m.dress([u@Z*1.192+.025*UP],(.183,.034,.657),INLAY,[u],cut=.012,**WIRE)
            m.dress([u@Z*1.742+.025*UP],(.218,.034,.218),FOAM,[u@ry(PI*.25)],cut=.013,**GLASS)
        else:
            m.box(u@Z*1.989+UP*.023,(.048,.041,.17),WARM,u,**WIRE)
    with socket(m,(0.,-.598,.0),FACE):cog(m,(.0,.0,.0),2.75,.372,46,BLUE,9)
    m.at(joint=55)
    with socket(m,(0.,-1.02,.0),FACE):cog(m,(.0,.0,.0),2.34,.279,31,DULL,7)
    # Compass tips are fixed to the bridge. No invisible collider at the far end.
    m.at(joint=73)
    for side in (-1.,1.):
        for z in (-1.22,1.22):
            p=(side*6.78,0,z)
            m.rod(p,np.asarray(p)+.58*UP,.089,DULL,10,.051,**RUST)
            m.ball(np.asarray(p)+.58*UP,(.092,.168,.092),FOAM,12,**GLASS)
    m.at()
    m.lamp((14.,76.77,-514.),12.,6.8,(.34,.765,1.))

def pendulum(m,k):
    m.chunk=829
    m.at()
    for s in (-1.,1.):
        pillar(m,14.+s*6.61,48.,-501.,.967,32.1,'575f59',False)
        needle(m,14.+s*6.61,80.,-501.,1.17,4.65,TARNISH)
        m.rod((14.+s*6.6,80.52,-501.),(14.+s*.94,85.82,-501.),.148,WARM,7,**WIRE)
        for z in (-501.46,-500.54):
            m.rod((14.+s*6.79,80.52,z),(14.+s*.214,85.17,z),.074,INLAY,n=7,**RUST)
        with socket(m,(14.+s*6.61,79.71,-501.86)):
            rag(m,0.,0.,0.,1.19,6.43,s,'7f352e')
    m.dress([(14.,80.45,-501.)],(14.15,.62,1.24),COAL,cut=.093,**RUST)
    arch(m,14.,80.28,-501.,6.49,5.73,.746,1.22,FROST,n=16)
    iris(m,(14.,82.56,-501.),1.604,10,True,True)
    m.at(joint=56)
    m.rod((.0,.0,-1.21),(.0,.0,1.21),.269,WARM,18,**WIRE)
    for sign in (-1.,1.):
        m.torus((.0,.0,sign*.844),.299,.076,INLAY,FACE,n=20,k=8,**WIRE)
        chain(m,(sign*.173,-.17,.0),(sign*.288,-4.837,.0),.119,fine=True)
    m.rod((.0,.031,.0),(.0,-5.58,.0),.091,COAL,10,**RUST)
    with socket(m,(.0,-5.47,.0),s=.825):
        bronze(m,k,'weight','a7713f',.83)
        for h,r in [(-.76,.461),(-.061,.9),(.1,.82),(.73,.477)]:
            m.torus((.0,h,.0),r,.048,INLAY,n=26,**WIRE)
        for i in range(12):
            d=ry(i*PI/6.)
            m.path([d@np.array((.0,y,r)) for y,r in [(-.68,.411),(-.27,.79),(.0,.827),(.36,.719),(.76,.413)]],
                   .037,WARM,6,**WIRE)
        iris(m,(.0,-.052,-.91),.428,8)
        iris(m,(.0,-.052,.91),.428,8)
    m.at(joint=72)
    for h,r in [(-5.66,.765),(-5.38,.762)]:m.torus((0,h,0),r,.057,FOAM,n=34,**GLASS)
    m.at(TIDE_HANDLE)
    with socket(m,(.0,.0,.91),s=.629):
        bronze(m,k,'mount',TARNISH)
    m.rod((0.,1.,.49),(0.,1.,1.54),.132,DARK,14,**RUST)
    m.at(joint=64)
    cog(m,(.0,.0,.03),.732,.098,29,DULL,7)
    m.torus((.0,.0,-.106),.583,.081,WARM,FACE,38,**WIRE)
    m.rod((.536,.0,.02),(.536,.0,-.376),.066,INLAY,11,**WIRE)
    m.at(joint=66)
    m.torus((.0,.0,-.184),.496,.031,FOAM,FACE,36,**GLASS)
    m.at()
    chain(m,(14.,75.5,-493.81),(14.,83.1,-494.31),.113)
    chain(m,(14.,83.1,-494.31),(23.,83.1,-505.),.131,1.74)
    chain(m,(23.,83.1,-505.),(23.,82.1,-517.64),.131,1.47)
    for x,y,z in ((14.,83.1,-494.31),(23.,83.1,-505.),(23.,82.1,-517.64)):
        with socket(m,(x,y,z)):
            cog(m,(.0,.0,.0),.537,.141,19,COAL,5)
            m.torus((.0,.0,-.05),.463,.074,WARM,FACE,n=18,**WIRE)
            m.rod((.0,.0,-.629),(.0,.0,.564),.137,INLAY,10,**WIRE)
    m.at(TIDE_EXIT)
    with socket(m,(.0,.0,.589)):cut(m,k,'arcade_dusk',STONE)
    for x in (-2.21,2.21):
        pillar(m,x,-21.,.0,.419,25.17,STONE,True)
        for t in (-1.,1.):sconce(m,(x,.02,t*.73),GLINT,1.26,.7)
        for t in (-1.,1.):
            # Twin channels receive the raised gate and its crown.
            m.rod((x,3.98,t*.337),(x,10.39,t*.337),.099,MOSS,8,**RUST)
        needle(m,x,10.12,.0,.514,2.61,BLUE)
    arch(m,.0,10.06,.0,2.249,2.128,.29,.758,STONE,n=14)
    for h in (7.09,10.16):
        for s in (-1.,1.):
            m.dress([(.0,h,s*.41)],(4.95,.19,.206),COAL,cut=.033,**RUST)
            studs(m,(.0,h,s*.513),s*Z,[(a*.89,.0,.0) for a in range(-2,3)],.067)
    m.at(joint=57)
    for j in range(-5,6):
        x=j*.372
        m.rod((x,-.016,.0),(x,4.63,.0),.071,COAL,8,**RUST)
        m.rod((x,-.031,.0),(x,-.261,.0),.143,WARM,6,.009,**WIRE)
    for h in (.24,1.79,3.304):
        m.dress([(0.,h,0.)],(4.26,.165,.174),DULL,cut=.029,**WIRE)
        studs(m,(.0,h,.085),Z,[(j*.372,.0,.0) for j in range(-5,6)],.046)
    iris(m,(.0,2.,.15),.911,10,True,True)
    m.at(joint=74)
    m.torus((.0,.0,.294),.858,.027,FOAM,FACE,34,**GLASS)
    m.at()

def choir_lift(m,k):
    m.chunk=830
    m.at()
    for x,z in TIDE_STOPS:
        m.rod((x,65.91,z),(x,88.02,z),.126,BLUE,8,**RUST)
        m.rod((x,87.97,z),(x,89.19,z),.254,WARM,8,.018,**WIRE)
        for h in (67.4,73.34,81.72,87.21):
            m.torus((x,h,z),.192,.047,INLAY,n=12,**WIRE)
    for x in (3.03,6.97):m.box((x,87.91,-534.),(.28,.247,5.57),BLUE,**RUST)
    for z in (-536.23,-531.77,-534.):
        m.box((5.,87.86,z),(4.57,.247,.28),BLUE,**RUST)
    # Four independent ropes change their free length as the traveller moves.
    for x,z in TIDE_STOPS:
        a=x+(5.-x)*.169
        for v in (-.117,.117):
            m.torus((a,87.78,z+v),.307,.069,WARM,FACE,n=21,**WIRE)
        m.rod((a,87.78,z-.295),(a,87.78,z+.295),.264,COAL,12,**RUST)
        m.rod((a,87.99,z),(5.,88.27,z),.049,DULL,7,**RUST)
        m.rod((x,86.44,z),(5.,87.73,z),.076,INLAY,6,**WIRE)
    m.at(joint=58)
    m.dress([(.0,-.149,.0)],(4.08,.17,4.08),DARK,cut=.046,**WIRE)
    for j in range(-5,6):
        m.dress([(.0,-.029,j*.347)],(3.87,.09,.338),'976549',cut=.019,**TIMBER)
    for r in (.54,1.09,1.51,1.79):
        m.torus((0.,.026,.0),r,.021,WARM,n=41,k=5,**WIRE)
    for i,(x,z) in enumerate(TIDE_STOPS):
        a=x-5.;b=z+534.
        m.rod((.83*a,-.101,.812*b),(a,.19,b),.116,WARM,n=9,**WIRE)
        m.torus((a,.19,b),.279,.057,INLAY,n=12,**WIRE)
        m.rod((a*.83,-.13,b*.819),(a*.831,.152,b),.061,INLAY,n=7,**WIRE)
        m.ball((a*.831,.14,b),(.102,.141,.102),DULL,9,**WIRE)
        m.joint=59+i
        m.rod((0,.0,0),(.0,1.,.0),.048,DULL,n=8,tile=.061,**RUST)
        m.joint=58
    m.at(joint=63)
    for s in (-1.,1.):cog(m,(.0,.0,2.227*s),.58,.18,21,BLUE,6)
    m.rod((.0,.0,-2.61),(.0,.0,2.61),.137,WARM,14,**WIRE)
    m.at(TIDE_RELIC)
    with socket(m,(0.,0.,-1.),s=.886):bronze(m,k,'stoup','86714c',.61)
    m.lamp((0,1.74,-.81),8.,3.6,(.443,.841,1.),key=65)
    m.at(joint=65)
    m.ball((.0,0.,0.),(.141,.258,.141),'fff4c2',14,**GLASS)
    for j in range(3):m.torus((.0,.0,.0),.321,.017,INLAY,ry(j*PI/3.)@FACE,n=19,**WIRE)
    # Long bell pull. The iris sits one bay behind the low handle so the
    # player can look up the nave and see the ringing bell in third person.
    m.at(TIDE_GONG)
    with socket(m,(0.,.0,-1.586),s=.205):bronze(m,k,'mount',WARM)
    m.rod((-.326,.451,-1.586),(.326,.451,-1.586),.057,WARM,n=11,**WIRE)
    m.torus((.0,.464,-1.586),.111,.018,INLAY,FACE,n=22,**GLASS)
    for sign in (-1.,1.):
        m.rod((.194*sign,.019,-1.74),(.194*sign,.019,-4.97),.035,INLAY,n=9,**WIRE)
        m.rod((.194*sign,-.146,-4.97),(.194*sign,.617,-4.97),.045,WARM,n=8,**RUST)
        m.rod((2.997*sign,-8.94,.0),(2.811*sign,-.586,-4.754),.379,MARBLE,n=8,**BONE)
    m.at(np.asarray(TIDE_GONG)-Z*3.39)
    for sign in (-1.,1.):
        pillar(m,1.34*sign,.0,-1.52,.24,3.31,STONE)
        needle(m,1.34*sign,3.18,-1.52,.52,1.69,TARNISH)
        sconce(m,(sign*1.34,.0,-.79),FOAM,1.14)
    arch(m,.0,3.1,-1.52,1.321,1.96,.241,.65,STONE,n=11)
    iris(m,(.0,1.43,-1.52),1.056,12,True,True)
    chain(m,(0,4.87,-1.52),(.0,2.48,-1.52),.102)
    with socket(m,(0.,0.,-1.43),s=.337):bronze(m,k,'mount',WARM)
    m.lamp((.0,2.21,-.82),16.,5.46,(.19,.739,1.),key=67)
    m.at(joint=67)
    m.torus((.0,.0,.0),1.201,.045,FOAM,FACE,n=54,**GLASS)
    for j in range(8):
        u=rz(j*PI*.25)
        m.box(u@UP*1.201,(.15,.15,.09),INLAY,u@rz(.78),**GLASS)
    m.at()
    m.chunk=0

def platform(m,k):
    m.zone=1
    sections(m,k,np.random.default_rng(3617))
    dial(m,k)
    pendulum(m,k)
    choir_lift(m,k)

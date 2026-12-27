"""The tidehall, the cloister and the descent share a stonecutter's vocabulary.

The imposing outer spans are true two-centred arches with individually cut
stones. Smaller windows have convex tinted panes, carved four-lobed openings
and deep reveals on both sides. All additions land on existing piers, walls
or a high spring line. The playable floor and the moving mechanisms stay free.
"""
from geometry import *
from filigree import socket, FACE
from minster import needle
from tidehall import TIDE_PIERS
from marches import OVERLOOK, VESPERS, STARFALL
from highland import HIGHLAND_GATES, heath_height

SHELL='878683'
LIME='aaa494'
RIND='726b61'
IVORY='c1b9a4'
ASH='514e4c'
IRON='353236'
TIN='566363'
OLD='91714d'
GLASS=('854342','466977','bd894a','507771','76382f','344d6c')
STONE=dict(mat=2,rough=.792,depth=1.076)
LEAD=dict(mat=28,rough=.571,metal=.679,depth=.612)
BRASS=dict(mat=27,rough=.413,metal=.782,depth=.741)
CINDER=dict(mat=11,rough=.861,depth=1.174)


def dressed(kit,name):
    """Choose a metric unwrap per orientation. Smooth only between facets
    using the same projection. Opposing reveals retain their own normals.
    """
    p=kit[name+'_p'].astype('d')
    f=kit[name+'_f'].astype('i')
    a,b,c=p[f].transpose(1,0,2)
    normal=unit(np.cross(b-a,c-a))
    axis=np.argmax(abs(normal),axis=1)
    facet=axis*2+(normal[np.arange(len(f)),axis]<.0)
    keys,indices=np.unique(facet[:,None]*len(p)+f,return_inverse=True)
    triangles=indices.reshape(-1,3).astype('i')
    where=keys%len(p)
    group=keys//len(p)
    pos=p[where]
    n=np.zeros_like(pos)
    for col in triangles.T:np.add.at(n,col,normal)
    n=unit(n)
    assert (np.linalg.norm(n,axis=1)>.91).all()
    across=np.asarray([Z,-Z,X,-X,X,-X])[group]
    up=np.asarray([-UP,-UP,-Z,-Z,UP,UP])[group]
    uv=np.stack((np.sum(pos*across,axis=1),np.sum(pos*up,axis=1)),1)
    stain=kit[name+'_noise'][where]
    return pos,triangles,n,uv,across,stain


def place(m,k,name,point,size,dye=LIME,rot=I,material=2,glow=.0):
    """A single UV scale in metres across the whole family, statues to towers."""
    data=k['_vigil']
    if name not in data:data[name]=dressed(k,name)
    p,f,n,uv,t,stain=data[name]
    with socket(m,point,rot,size):
        if material==122:
            # Each face is made separately but the lead lines pass through
            # the glass at exactly the same spot when seen from the rear.
            coords=p[:,:2]*m.scale
            hue=rgb(dye)*(.906+.171*stain)[:,None]
            m.add(p,f,n,coords,hue,mat=122,glow=glow,rough=.27,
                  tan=np.broadcast_to(X,n.shape))
        else:
            # A slight salt bloom on upward facets, dark in the deep cut.
            gain=.932+.184*stain+.079*(n@m.spin[1])
            gain*=.887+.119*np.clip(abs(p[:,2])*13.,.0,1.)
            hue=rgb(dye)*gain[:,None]
            off=m.offset[:2]*[.729,.416]+m.offset[2]*.393
            tile=2.23 if name in ('ogive','flyer','rake','spire_arch') else 1.476
            m.add(p,f,n,uv*m.scale/tile+np.mod(off,1.),hue,t,mat=material,
                  rough=.784,depth=.973 if size>.65 else .69)


def impost(m,p,r,tone=LIME):
    with socket(m,p,s=r):
        m.profile([(-.69,.62),(-.589,.86),(-.492,.897),(-.416,.757),(-.32,.761),
                   (-.281,.829),(-.189,.923),(-.101,1.04),(.0,1.04),(.076,.893)],
                  tone,8,tile=1.52,**STONE)
        m.torus((.0,-.511,.0),.864,.054,ASH,n=13,k=5,**LEAD)


def shaft(m,a,b,r,smooth=False):
    a,b=np.asarray(a),np.asarray(b)
    m.rod(a,b,r,ASH,10,r*.889,tile=2.36,**STONE)
    for j in range(3 if smooth else 5):
        v=ry((j-1 if smooth else j-2)*(.961 if smooth else .79))@(-Z)
        m.rod(a+v*r*.823,b+v*r*.831,.32*r,LIME if j%2==0 else SHELL,
              7,.246*r,tile=1.943,**STONE)
    impost(m,b,1.42*r)
    with socket(m,a,rx(PI)):impost(m,(0.,0.,0.),1.471*r,SHELL)


def crest(m,k,p,size,ornate=False):
    with socket(m,p,s=size):
        m.dress([(0.,.221,.0)],(.86,.611,.843),SHELL,cut=.064,**STONE)
        m.dress([(.0,.568,.0)],(.97,.173,.964),LIME,cut=.037,**STONE)
        m.profile([(.612,.489),(.78,.394),(1.603,.217),(2.766,.034)],RIND,8,tile=1.98,**STONE)
        for j in range(4):
            turn=ry(j*PI*.5)
            vec=turn@(-Z)
            m.rod(.703*UP+vec*.39,2.579*UP+vec*.079,.062,IVORY,5,.017,tile=1.43,**STONE)
            if ornate:
                for i in (0,1):
                    place(m,k,'acanthus',vec*(.338-.123*i)+UP*(.986+.603*i),
                          .552-.144*i,LIME,turn)
        m.rod(UP*2.59,UP*3.16,.073,OLD,6,.01,**BRASS)
        m.ball(UP*2.78,(.103,.14,.103),IVORY,7,**STONE)


def gargoyle(m,k,p,size,turn=I):
    """Heavy sandstone drip spout with a throat and two rows of teeth."""
    with socket(m,p,turn,size):
        m.dress([(0.,-.149,.0)],(.679,.641,.798),RIND,cut=.077,**CINDER)
        place(m,k,'spout',(0.,0.,0.),1.,SHELL)
        for s in (-1.,1.):
            m.path([(s*.315,.271,-.662),(s*.311,.412,-.74),(s*.281,.306,-.873),
                    (s*.201,.275,-.966)],[.066,.087,.071,.037],LIME,7,**STONE)
            m.ball((s*.29,.238,-.855),(.064,.071,.061),IRON,9,**LEAD)
            m.ball((s*.111,-.031,-1.318),(.048,.033,.021),ASH,7,**LEAD)
            for i in range(3):
                a=(s*(.174+.016*i),-.153+.019*i,-1.227+i*.068)
                m.rod(a,np.asarray(a)-UP*(.102 if i==0 else .066),.03,IVORY,6,.005,**STONE)
            m.path([(s*.146,-.273,-.094),(s*.151,-.347,-.311),
                    (s*.216,-.318,-.576),(s*.22,-.193,-.758)],.067,LIME,5,**STONE)


def paired_light(m,k,p,r,season=0,lit=1.,front=I,rich=False):
    """A lancet pair and pierced quatrefoil underneath a larger pointed hood.

    The upper hood begins 1.038 radii above the sill. Individual lights have
    their own camber and their boundaries are real bars, even edge-on.
    """
    with socket(m,p,front,r):
        m.dress([(.0,-.056,.0)],(2.42,.174,.438),LIME,cut=.039,tile=1.61,**STONE)
        for side in (-1.,1.):
            tint=GLASS[(season+int(side>0.))%len(GLASS)]
            x=.485*side
            place(m,k,'blown',(x,.012,.015),.424,tint,material=122,glow=lit)
            place(m,k,'lancet',(x,.876,.0),.439,SHELL)
            m.rod((x,.017,-.066),(x,1.62,-.066),.023,IRON,6,**LEAD)
            m.rod((x,.016,.063),(x,1.62,.063),.019,OLD,6,**LEAD)
            for h in (.494,.906):
                m.rod((side*.049,h,-.069),(side*.925,h,-.069),.019,IRON,5,**LEAD)
            m.rod((side*.971,.0,.0),(side*.971,1.083,.0),.117,SHELL,9,**STONE)
            m.rod((side*1.071,.0,-.128),(side*1.071,1.033,-.128),.058,IVORY,7,**STONE)
            impost(m,(side*1.044,1.033,.0),.187)
        m.rod((.0,.0,.0),(.0,1.091,.0),.083,IVORY,9,**STONE)
        place(m,k,'ogive' if rich else 'lancet',(.0,1.029,.0),1.,LIME)
        place(m,k,'foiled',(.0,2.06,.0),.423,IVORY,rz(PI*.25 if season%2 else .0))
        m.torus((.0,2.06,.0),.458,.043,ASH,FACE,24,6,**STONE)
        m.rod((.0,1.548,.0),(.0,1.611,.0),.059,ASH,6,**STONE)
        for direction in (-1.,1.):
            m.path([(.0,2.526,.0),(direction*.216,2.451,.0),(direction*.394,2.167,.0),
                    (direction*.593,1.901,.0),(direction*.851,1.57,.0)],.038,SHELL,6,**STONE)
        if rich:crest(m,k,(.0,2.843,.0),.237)


def spanning(m,k,p,q,tone=SHELL,broken=False):
    """Flying buttress from a lower pier to the high wall. q sets the bearing."""
    p,q=np.asarray(p),np.asarray(q)
    length=math.hypot((q-p)[0],(q-p)[2])
    turn=ry(math.atan2(p[2]-q[2],q[0]-p[0]))
    with socket(m,p,turn,length):
        place(m,k,'flyer',(.0,.0,.0),1.,tone)
        if not broken:
            place(m,k,'rake',(.0,.0,.0),1.,LIME)
            # The space between the flyer and the coping is open. Lead
            # cramps run between them, with a small eye at the spring.
            for x in (.061,.623,.813,.971):
                h=.564*math.sqrt(1.-(1.-x)**2)
                m.rod((x,h+.046,.0),(x,.326+.427*x,.0),.019,RIND,6,tile=2.47,**STONE)
            for x in (.047,.781,.924):
                h=.564*math.sqrt(1.-(1.-x)**2)+.09
                r=(.329+.427*x-h)*.44
                if r>.012:m.torus((x,h+r,.0),r,.009,ASH,FACE,13,5,**STONE)
        for side in (-1.,1.):
            a=np.linspace(.0,PI*.5,16)
            path=np.stack((1.-np.cos(a),.564*np.sin(a),np.full_like(a,side*.049)),1)
            m.path(path,.011,IVORY,n=6,tile=1.93,**STONE)

def tide(m,k):
    """The middle bay stays open from the first rim all the way to the clapper."""
    m.at()
    for index,(x,z,r,h) in enumerate(TIDE_PIERS[:6]):
        m.chunk=901+index//2
        top=h-14.31
        sign=1. if x>14. else -1.
        # Slender open lanterns run right round the top of the tower.
        for j in range(4):
            turn=ry(j*PI*.5)
            with socket(m,(x,top-7.41,z),turn):
                w=r*.537
                paired_light(m,k,(0.,1.571,-r*1.086),w,(index+2*j)%6,.724)
                for s in (-1.,1.):
                    u=s*.631*r
                    m.rod((u,-.32,-r*.908),(u,7.26,-r*.908),.148*r,
                          SHELL,7,.096*r,tile=2.42,**STONE)
                    m.rod((u,.12,-r*1.007),(u,7.336,-r*1.007),.057*r,
                          IVORY,6,tile=2.07,**STONE)
                if index in (0,1,4,5):
                    crest(m,k,(.0,7.147,-r*1.018),.57*r,j==0 and index<2)
                if j==0 or (j==2 and index>3):
                    gargoyle(m,k,(.0,.643,-r*1.069),r*.718)
        for y,t in ((top-6.071,.74),(top-.42,.58)):
            m.profile([(y-t*.63,r*1.031),(y-t*.21,r*1.218),
                       (y+t*.07,r*1.226),(y+t*.392,r*1.131),(y+t*.56,r*1.11)],
                       LIME,8,x,z,tile=2.83,**STONE)
        # At the tall extremities two ranks of carved outriders interrupt
        # the silhouette. One on the north-west corner broke in the fall.
        if index>=2 and index<4:continue
        start=np.asarray((x,92.471,-514.))
        end=np.asarray((x,top,z))
        spanning(m,k,start,end,RIND,index==4)
        for a in (-1.,1.):
            with socket(m,(x,92.26,z),ry(.0 if z< -514. else PI)):
                p=(1.38*a,.0,-2.136)
                m.rod((p[0],-.67,p[2]),(p[0],8.94,p[2]),.216,
                      RIND,8,.184,tile=2.51,**STONE)
                crest(m,k,(p[0],8.657,p[2]),.876+.165*sign)
    for side in (-1.,1.):
        m.chunk=905+int(side>0.)
        x=14.+14.82*side
        # A triforium above each rose: three windows on the windward side,
        # two surviving ones on the lee side open to the evening sky.
        for i,z in enumerate((-521.5,-506.5)):
            with socket(m,(x+.73*side,0.,z),ry(-side*PI*.5)):
                for j in (-1,0,1):
                    if side<0. and i and j==-1:continue
                    paired_light(m,k,(j*3.086,88.619,-.159),1.274,
                                 i*2+int(j>0),.61+.316*(j==0))
                for u in (-1.,1.):
                    m.rod((4.33*u,84.21,-.29),(4.33*u,92.913,-.29),.19,
                          LIME,8,tile=2.12,**STONE)
                    m.dress([(u*3.17,88.473,-.139)],(3.29,.316,1.162),
                            ASH,cut=.07,**STONE)
                m.dress([(0.,88.483,-.14)],(3.31,.334,1.123),LIME,cut=.07,**STONE)
        # Heads facing the nave. The walkway turns between their jaws.
        for j,z in enumerate((-529.,-514.,-499.)):
            radius=TIDE_PIERS[j*2][2]
            turn=ry(PI*.5*side)
            with socket(m,(x,82.237,z),turn):
                gargoyle(m,k,(.0,.0,-radius*.933),.911)
                place(m,k,'foiled',(.0,-.961,-radius*.89),.63,LIME)
                for u in (-1.,1.):
                    m.path([(u*.71,-1.91,-radius*.811),(u*.683,-.76,-radius*.898),
                            (u*.616,-.31,-radius*1.037),(u*.31,-.037,-radius*1.181)],
                           [.157,.193,.173,.118],RIND,7,tile=1.63,**STONE)
    # Front gable just behind the reachable chime. The lowest strokes are
    # on the two existing plinths. No face crosses the bell rope or landing.
    m.chunk=907
    with socket(m,(14.,82.,-539.168)):
        for s in (-1.,1.):
            x=2.233*s
            shaft(m,(x,.07,.0),(x,4.776,.0),.389)
            crest(m,k,(x,4.722,.0),.971,True)
            gargoyle(m,k,(x,4.619,-.114),.661)
            place(m,k,'acanthus',(x,4.793,.191),.592,SHELL,ry(PI))
        place(m,k,'ogive',(.0,4.751,.0),2.128,IVORY)
        place(m,k,'foiled',(.0,6.039,.0),.947,SHELL,rz(PI*.25))
        m.torus((.0,6.039,.0),1.037,.079,ASH,FACE,n=28,k=7,**STONE)
        for s in (-1.,1.):
            m.path([(s*1.738,4.16,.0),(s*1.623,5.367,.0),(s*1.24,6.683,.0),
                    (s*.516,7.711,.0),(.0,7.994,.0)],.142,SHELL,8,tile=1.819,**STONE)
            paired_light(m,k,(s*1.473,4.71,.0),.396,3 if s<0 else 1,.796)
            for j in range(3):
                v=.231+.263*j
                p=(s*(-1.146+3.579*math.cos(.977*v)),4.831+3.761*math.sin(.977*v),-.141)
                place(m,k,'acanthus',p,.56-.07*j,IVORY,ry(-s*PI*.5))
        crest(m,k,(.0,8.707,.0),.664,True)
        # Long returns join the back of the stone screen to the two piers
        # behind the crest. Clear sky remains between screen and bell.
        for s in (-1.,1.):
            a=(s*2.236,4.339,.18)
            b=(s*14.82,17.923,10.168)
            spanning(m,k,a,b,LIME)
    # A high vault over the existing open apse, clear of the pendulum.
    m.chunk=908
    with socket(m,(14.,92.024,-494.51)):
        place(m,k,'ogive',(.0,.0,.0),6.74,SHELL)
        for s in (-1.,1.):
            crest(m,k,(s*6.596,.91,.0),1.084)
            gargoyle(m,k,(s*6.623,.149,-.83),1.044)
            paired_light(m,k,(s*4.863,-2.61,-.724),1.077,1 if s>0 else 3,.804)
        place(m,k,'foiled',(.0,5.4,.0),2.061,LIME)
        m.torus((.0,5.4,.0),2.261,.177,TIN,FACE,42,6,**LEAD)
        crest(m,k,(.0,12.51,.0),1.431)
    m.at()


def abbey(m,k):
    m.zone=1
    m.chunk=911
    m.at(VESPERS)
    # Perpendicular ribs and a second gable shape the sea-facing portal.
    # Keep the existing southern gap, with a broken coping on that side.
    for s in (-1.,1.):
        with socket(m,(.0,.0,s*15.41),ry(PI if s>0. else .0)):
            place(m,k,'ogive',(.0,3.684,-.861),2.518,LIME)
            place(m,k,'spire_arch',(.0,11.348,-.577),4.636,SHELL)
            place(m,k,'foiled',(.0,16.83,-.58),1.47,IVORY)
            m.torus((.0,16.83,-.58),1.61,.116,ASH,FACE,27,6,**STONE)
            crest(m,k,(.0,22.327,-.573),1.07,True)
            for t in (-1.,1.):
                x=t*4.68
                shaft(m,(x,7.744,-.896),(x,11.621,-.896),.359)
                crest(m,k,(x,11.53,-.896),.953)
                gargoyle(m,k,(x,11.373,-.885),.943)
                paired_light(m,k,(t*2.661,13.83,-.589),.882,
                             (1 if s<0 else 4)+int(t>0),1.119,rich=True)
                for j in range(4):
                    u=.217+.177*j
                    p=(t*(-10.141+15.531*math.cos(.839*u)),
                       11.436+15.16*math.sin(.839*u),-.69)
                    place(m,k,'acanthus',p,.744,LIME,ry(-t*PI*.5))
        # The outer colonnade and nave were built to the same bay spacing.
        m.chunk=912+int(s>0.)
        for i,z in enumerate((-10.77,-3.59,3.59,10.77)):
            a=(s*15.92,4.73,z)
            b=(s*7.42,11.762,z)
            shaft(m,(a[0],4.29,z),(a[0],7.81,z),.652,True)
            crest(m,k,(a[0],7.69,z),.729)
            shaft(m,(b[0],6.016,z),(b[0],11.62,z),.633)
            crest(m,k,(b[0],11.54,z),.913)
            if i!=1:spanning(m,k,a,b,LIME,s>0. and i==2)
            gargoyle(m,k,(a[0],7.629,z),.688,ry(-s*PI*.5))
        for j in range(3):
            z=(j-1)*7.18
            if j==0 and s<0:continue
            with socket(m,(s*7.42,6.56,z),ry(-s*PI*.5)):
                m.dress([(.0,-.241,.0)],(6.77,.492,1.139),SHELL,cut=.062,**STONE)
                place(m,k,'ogive',(.0,2.423,-.011),3.017,RIND)
                for t in (-1.,1.):
                    paired_light(m,k,(t*1.365,.0,-.08),1.283,
                                 (j+2*int(s>0))%6,.73,rich=True)
                place(m,k,'foiled',(.0,5.361,.0),1.041,IVORY)
                m.torus((.0,5.361,.0),1.137,.093,ASH,FACE,27,5,**STONE)
                for t in (-1.,1.):
                    m.rod((t*3.083,-.229,.0),(t*3.083,2.552,.0),.294,LIME,8,tile=1.866,**STONE)
    m.at()

def chapels(m,k):
    m.zone=1
    m.chunk=916
    m.at(OVERLOOK)
    # Preserve the empty horizon between the two halves of the roadside gate.
    for side in (-1.,1.):
        x=side*5.65
        z=2.469
        y=4.909+2.37*side
        with socket(m,(x,y,z)):
            gargoyle(m,k,(.0,-.173,-.461),.641,ry(-side*.229))
            if side>0.:
                place(m,k,'foiled',(.0,.823,.0),.761,LIME,rz(PI*.25))
                for s in (-1.,1.):
                    shaft(m,(s*.996,-.219,.0),(s*.996,1.191,.0),.168,True)
                place(m,k,'spire_arch',(.0,1.102,.0),1.023,SHELL)
                crest(m,k,(0.,3.533,.0),.417,True)
                m.rod((0.,1.614,.0),(0.,2.571,.0),.029,OLD,6,**BRASS)
                m.torus((.0,2.72,.0),.179,.032,OLD,FACE,17,5,**BRASS)
            else:
                place(m,k,'acanthus',(.451,-.049,-.455),.782,LIME,ry(.218))
                m.dress([(-.212,.219,.0)],(1.063,.471,1.16),RIND,[rz(.129)],cut=.097,**CINDER)
    for i,(x,z,turn,w,h) in enumerate(HIGHLAND_GATES):
        m.chunk=917+i
        m.at((x,heath_height(x,z),z),turn)
        # Both spring lines follow the jambs already used for collision.
        spring=.562*h
        place(m,k,'ogive',(.0,spring,-.598),w,LIME)
        top=spring+w*1.818
        for side in (-1.,1.):
            with socket(m,(side*w,spring,-.586)):
                gargoyle(m,k,(.0,.16,-.214),.839 if i else .607)
                for s in (-1.,1.):
                    m.rod((s*.447,-spring+.71,.044),(s*.447,.168,.044),.093,
                          IVORY,8,.11,tile=2.014,**STONE)
                if i:crest(m,k,(side*.532,.21,.0),.717,i==2)
                if not i:continue
                # A pair of windows crowns each flanking stair tower.
                with socket(m,(2.879*side,h+1.41-spring,.587)):
                    for a in (.0,PI):
                        with socket(m,(0.,.0,.0),ry(a)):
                            paired_light(m,k,(.0,-.369,-1.084),1.217,i*2,.71)
                    for a in (-1.,1.):
                        m.rod((a*1.233,-.651,-1.094),(a*1.233,3.63,-1.094),
                              .193,RIND,8,tile=1.313,**STONE)
                        m.rod((a*1.233,-.651,1.094),(a*1.233,3.63,1.094),
                              .193,RIND,8,tile=1.313,**STONE)
                    m.dress([(.0,3.511,.0)],(3.267,.372,3.073),SHELL,cut=.074,**STONE)
                    needle(m,0.,3.616,.0,1.758,5.93+side*1.331,TIN)
        if i!=2:
            crest(m,k,(.0,top,-.691),.813)
            place(m,k,'foiled',(.0,top-.769,-.813),.744,LIME)
        if i==2:
            for s in (-1.,1.):
                with socket(m,(s*7.681,79.61-heath_height(x,z),194.532-z),ry(PI+.523*s)):
                    place(m,k,'ogive',(.0,8.093,.0),2.024,SHELL)
                    place(m,k,'foiled',(.0,9.213,.0),.862,IVORY)
                    for a in (-1.,1.):
                        place(m,k,'acanthus',(a*1.89,8.91,.049),.816,LIME,ry(-a*PI*.5))
    m.at()
    # Only a pair of roofless eyes survived behind the broken astrarium.
    m.chunk=920
    m.at(STARFALL)
    for s in (-1.,1.):
        with socket(m,(s*12.843,6.573,13.24),ry(-s*.694)):
            place(m,k,'spire_arch',(.0,.0,.0),2.681,RIND,rz(.146*s),11)
            for a in (-1.,1.):
                x=a*2.794
                m.rod((x,-2.4,.0),(x,.516*a*s,.0),.444,ASH,8,tile=2.317,**CINDER)
            if s>0.:
                place(m,k,'foiled',(-.361,2.872,.0),1.869,LIME,rz(PI*.318))
                m.torus((-.361,2.872,.0),2.041,.153,TIN,FACE,26,7,**LEAD)
    m.at()


def undercroft(m,k):
    """Gothic hood moulds on the six furnace grilles. Hot on the inner lip,
    near black on the stone backs. Keep vents, platforms and boss lanes open.
    """
    m.zone=0
    m.chunk=921
    for side in (-1.,1.):
        for i,z in enumerate((-34.61,-30.9,-27.19)):
            m.at((side*5.54,-32.75,z),side*PI*.5)
            place(m,k,'ogive',(.0,1.612,-.156),1.187,RIND)
            place(m,k,'foiled',(.0,2.756,-.132),.499,LIME,rz(PI*.25))
            m.torus((.0,2.756,-.13),.536,.053,ASH,FACE,24,6,**LEAD)
            for j in range(4):
                v=rz(PI*.5*j)
                centre=UP*2.756+v@UP*.193
                m.rod(centre-Z*.068,centre+Z*.073,.139,
                      'c76223' if i!=1 else 'cf3816',9,mat=114,glow=.927)
            for s in (-1.,1.):
                m.rod((1.246*s,.12,-.12),(1.246*s,1.632,-.12),.098,SHELL,8,**STONE)
                impost(m,(1.246*s,1.615,-.12),.216)
        # Behind the bell, an upper gallery towards the return ledge.
        # It never crosses the rotten boards at z <= -37.4.
        m.at((side*3.536,-32.75,-36.841),PI)
        paired_light(m,k,(.0,3.813,.0),1.409,4,.248)
        for t in (-1.,1.):
            x=1.552*t
            m.rod((x,3.617,.0),(x,8.049,.0),.123,RIND,8,tile=1.74,**CINDER)
            m.rod((x,3.847,.0),(x,3.669,.407),.244,SHELL,7,tile=1.229,**STONE)
        gargoyle(m,k,(.0,7.781,-.023),.603,ry(PI))
        m.at()
    m.at((.0,-32.75,-36.911),PI)
    place(m,k,'ogive',(.0,5.198,.0),1.982,SHELL)
    for s in (-1.,1.):
        m.rod((s*1.997,3.576,.0),(s*1.997,5.363,.0),.212,LIME,9,**STONE)
        gargoyle(m,k,(s*1.984,5.116,.0),.681)
    m.at()


def vaults(m,kit):
    k=dict(kit,_vigil={})
    m.zone=1
    tide(m,k)
    abbey(m,k)
    chapels(m,k)
    undercroft(m,k)
    m.at()
    m.chunk=0

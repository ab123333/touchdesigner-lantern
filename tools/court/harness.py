"""Forged harness, linen and ash mantles. All pivots are the pose writer's joints."""
from geometry import *


def build_suit(m,role,slot):
    hero=role=='exile'
    king=role in ('regent','smith')
    seer=role=='friar'
    detail=hero or king
    n=24 if detail else 12
    seed=np.random.default_rng(165+slot)
    base=152+slot*24
    m.chunk=0
    m.zone=2
    iron='879094' if hero else '8b8280' if king else '726759'
    side='4c5153' if hero else '484340'
    black='282c2e'
    coal='171619'
    gold='cf9c51' if hero else 'cfb47b' if king else 'ac7947'
    pale='ead491' if king else 'deb770'
    wrap='983831' if hero else '292627' if king else '393d42' if seer else '473229'
    wool='532522' if hero else '1f2325' if king else '252825'
    hide='603a24'
    if role=='vigil':
        iron,side,gold,wrap='98a9bb','41495c','d4ad78','263d54'
    if role=='smith':
        iron,side,gold,wrap='684839','362b29','b86c32','521919'
    if seer:
        iron,side,wrap,wool='413a34','453828','774c2a','76654b'
    plate=dict(rough=.38,metal=.75,depth=.68)
    trim=dict(rough=.345,metal=.79,depth=.39)
    steel=dict(rough=.265,metal=.79,depth=.24,glow=.09)
    cloth=dict(rough=.86,metal=0.,depth=.73)
    def at(j,texture=3):m.at(joint=base+j,mat=texture)
    def strip(a,b,r=.007,dye=gold):
        m.rod(a,b,r,dye,6,cap=False,**trim)
    def stitch(points,r=.006,dye=gold):
        m.path(points,r,dye,5,**trim)
    def studs(points,r=.012,dye=pale):
        for p in points:m.ball(p,(r,r,r),dye,6,**trim)
    def edge(y,w,d,h=.012,tint=gold,z=0.):
        m.profile([(y-h*.56,w-.004,d-.004,z),(y-h*.35,w,d,z),(y+h*.33,w,d,z),(y+h*.56,w-.004,d-.004,z)],tint,n,**trim)

    # Hip joint and faulds. Four separate lames cover the abdomen.
    at(0,5)
    m.profile([(-.28,.265,.198),(-.17,.256,.181),(-.04,.213,.153),
               (.07,.196,.154),(.175,.19,.135)],wool,n,**cloth)
    at(0)
    for j in range(3):
        y=-.028+.048*j;w=.219-.009*j;d=.161-.005*j
        m.profile([(y,w-.012,d-.016),(y+.009,w,d),(y+.043,w-.008,d-.006),(y+.055,w-.014,d-.011)],side,n,**plate)
        edge(y+.008,w+.001,d+.002,.007,gold if j==1 else iron)
    at(0,6)
    m.profile([(-.003,.219,.171),(.067,.217,.17)],hide,n,**cloth)
    at(0)
    m.box((0,.033,.18),(.119,.081,.019),gold,**plate)
    m.box((0,.033,.193),(.09,.05,.01),black,**plate)
    m.box((-.015,.032,.202),(.046,.01,.009),pale,**trim)
    for sign in (-1,1):
        # Hanging tassets, overlapping scalloped plates, buckle and centre ridge.
        for j in range(4 if detail else 2):
            y=-.052-j*.063
            tilt=rz(sign*.156)@ry(sign*.535)
            width=.165-j*.006
            centre=np.array((sign*(.145+.013*j),y,.136+.008*j))
            m.box(centre,(width,.092,.046),side if j%2 else iron,tilt,**plate)
            m.box(centre+tilt@np.array((0.,-.034,.026)),(width+.003,.009,.01),gold,tilt,**trim)
            if detail:
                studs([centre+tilt@np.array((u*.061,.023,.025)) for u in (-1,1)],.007)
        if hero:
            m.box((.221*sign,.015,-.011),(.116,.137,.149),hide,ry(sign*.3),mat=6,**cloth)
            m.box((.224*sign,.054,-.019),(.122,.061,.16),'72492e',ry(sign*.3),mat=6,**cloth)
            m.box((.277*sign,.014,-.04),(.018,.032,.036),gold,**plate)
    if hero:
        # A tilted empty scabbard hangs at the left hip.
        p=np.array((-.214,.057,.028));end=np.array((-.34,-.37,-.842))
        m.rod(p,end,.041,'342820',10,.024,mat=6,**cloth)
        for t in (.0,.13,.85,.963):
            a=p+(end-p)*t
            m.rod(a,a+(end-p)*.035,.046-.017*t,gold,10,**trim)

    at(1)
    # Cuirass. Width follows the rib cage, the waist is visibly pinched.
    m.profile([(-.015,.187,.134),(.03,.183,.14),(.14,.192,.152),(.239,.226,.174,.018),
          (.313,.245,.168,.021),(.372,.254,.142,.009),(.417,.213,.121),(.448,.136,.11)],iron,n,**plate)
    m.profile([(.041,.193,.148),(.088,.191,.15),(.16,.204,.165),(.248,.235,.181,.016),
               (.28,.221,.175,.018)],side,n,**plate)
    for y,w,d in ((.03,.191,.147),(.099,.199,.156),(.122,.201,.16)):edge(y,w,d,.01,gold)
    for sign in (-1,1):
        stitch([(0,.121,.164),(.11*sign,.185,.164),(.181*sign,.26,.137),(.218*sign,.356,.108)],.008)
        stitch([(0,.151,.172),(.079*sign,.244,.196),(.135*sign,.318,.165),(.18*sign,.388,.103)],.004,pale)
        strip((0,.132,.171),(.186*sign,.387,-.096),.015,hide)
        if detail:
            studs([(.185*sign,.32,.127),(.174*sign,.268,.149),(.157*sign,.23,.162)],.008)
    # Crossbody bridle with iron clasp.
    for s in (-1,1):
        m.box((.025,.287,.17*s),(.053,.47,.025),hide,rz(.91),mat=6,**cloth)
    m.torus((.0,.269,.204),.049,.01,pale,rx(PI*.5),20,5,**trim)
    m.ball((0,.269,.207),(.031,.031,.024),'854531',10,**trim)
    for j in range(3):
        w=.179-.012*j
        m.profile([(.401+.024*j,w,.149-.008*j),(.421+.024*j,w-.009,.142-.008*j)],iron,n,**plate)
        edge(.412+.024*j,w,.151-.008*j,.009,gold)
    # A real cord and gathered, deep fabric folds under the shoulders.
    at(1,5)
    def gathering(q,j,a):
        q[:,1]+=.049*q[:,0]-.025*np.cos(2*a)+.019*np.sin(3.*a+j*.28)-.024*np.sin(a)
        q[:,2]+=.019*np.cos(5*a-.23*j)+.01*np.cos(13*a)
        return q
    m.profile([(.332,.201,.145),(.367,.235,.18),(.39,.224,.176),(.398,.191,.152),
               (.407,.211,.174),(.431,.219,.176),(.445,.201,.156),(.449,.177,.125),
               (.46,.182,.143),(.481,.163,.137),(.493,.132,.127)],
              wrap,n*2,warp=gathering,**cloth)
    if detail:
        # Dense fur tufts are tapered and swept over the back of each shoulder.
        at(1,6)
        for j in range(575 if hero else 255):
            a=seed.uniform(.59,5.68)
            layer=seed.random()
            ca,sa=math.cos(a),math.sin(a)
            x=(.172+layer*.182)*sa+.012*seed.normal()
            z=(.176+layer*.087)*ca-.01+.01*seed.normal()
            y=.469-.046*layer+seed.normal()*.014
            p=(x,y,z)
            q=(x+sa*seed.uniform(.01,.079),y-seed.uniform(.037,.131)-.074*layer,z+ca*.062-.016)
            t=seed.uniform(.43,1.21)
            dye=np.array((202,181,139) if hero else (135,139,143))*t
            radius=seed.uniform(.006,.026)
            mid=.44*np.array(p)+.56*np.array(q)+np.array((.005*sa,.022*seed.random(),.013*ca))
            m.path([p,mid,q],[radius,radius*.58,.0002],dye,4,rough=.92,depth=.64)

    # A closed armet with cheek guards, nasal, blackened ocular and rolled brim.
    at(2)
    m.profile([(-.043,.079,.085),(.007,.104,.118,.006),(.046,.121,.135),
             (.154,.125,.142,-.008),(.219,.114,.13,-.015),(.257,.088,.105,-.017),
             (.281,.052,.068,-.02),(.293,.003,.004,-.022)],side if not hero else iron,n,**plate)
    m.profile([(-.018,.122,.134),(.022,.143,.156,-.012),(.087,.129,.151,-.007),(.147,.132,.142)],iron,n,**plate)
    edge(.025,.145,.159,.012,gold,-.012)
    m.profile([(.108,.131,.157),(.132,.137,.164),(.175,.132,.158),(.184,.116,.147)],coal,n,rough=.81)
    m.profile([(.174,.139,.169),(.194,.136,.155),(.251,.108,.123,-.009),(.286,.063,.07,-.018),
               (.30,.006,.012,-.018)],iron,n,**plate)
    edge(.176,.14,.17,.013,gold)
    for sign in (-1,1):
        m.rod((.109*sign,.121,-.007),(.144*sign,.121,-.007),.041,gold,12,.029,**trim)
        strip((.003*sign,.116,.19),(.091*sign,.133,.133),.008,coal)
        strip((.009*sign,.14,.165),(.085*sign,.15,.134),.004,'463321' if hero else 'ffd484')
        # Pinned visor follows the cheek. Sharp beak and two chamfers catch the light.
        m.sheet([[(sign*x,y,z) for x,y,z in row] for row in (
            [(0,.009,.164),(.041,.012,.156),(.092,.028,.119),(.129,.047,.052)],
            [(0,.032,.186),(.05,.038,.166),(.084,.046,.148),(.134,.074,.069)],
            [(0,.098,.199),(.046,.11,.175),(.081,.117,.144),(.128,.137,.057)],
            [(0,.113,.186),(.044,.12,.168),(.082,.131,.134),(.128,.14,.045)])],iron,(.29,.153),**plate)
        stitch([(0,.011,.168),(.051*sign,.012,.151),(.091*sign,.025,.119),(.126*sign,.046,.056)],.004,gold)
        if detail:
            for h in range(4):
                x=(.022+.019*h)*sign
                strip((x,.04+.006*h,.19-abs(x)*.4),(x,.094+.005*h,.194-abs(x)*.4),.0032,coal)
    stitch([(0,.016,.163),(0,.116,.19),(0,.192,.171),(0,.262,.108),(0,.319,-.007),
            (0,.266,-.119),(0,.172,-.165),(0,.035,-.168)],.014,gold)
    # Worn gilded flutes terminate in the crown, still legible from behind.
    for a in np.linspace(.64,TAU-.64,9 if detail else 5):
        sa,ca=math.sin(a),math.cos(a)
        stitch([(.138*sa,.195,.156*ca),(.11*sa,.253,.124*ca-.009),
               (.064*sa,.291,.069*ca-.016),(.025*sa,.303,.023*ca-.018)],.0054 if hero else .008, gold)
    if role=='smith':
        # Blind executioner, slotted furnace mask and a riveted flue.
        m.profile([(-.042,.165,.182),(.038,.163,.179),(.174,.172,.219),(.343,.146,.164),
                   (.39,.11,.123),(.395,.003,.003)],'362a25',10,**plate)
        for y in (.027,.172,.318):
            edge(y,.173,.219,.023,gold)
        for j in range(7):
            x=(j-3)*.029
            m.box((x,.116,.217-x*x*3.27),(.009,.081,.019),'ff8837',glow=4.5)
    if seer:
        at(2,5)
        m.profile([(-.084,.229,.247),(.026,.189,.212),(.172,.197,.214),
                   (.284,.167,.218),(.375,.113,.139),(.41,.004,.006,-.094)],wrap,n,**cloth)
        m.ball((0.,.135,.198),(.143,.179,.041),'161210',10,**cloth)
        at(0,5)
        m.profile([(-.89,.317,.284),(-.76,.298,.223),(-.423,.26,.207),(.018,.234,.183)],wool,n,**cloth)
        at(0)
        edge(-.848,.322,.284,.021,gold)
        at(1,5)
        m.profile([(-.095,.23,.199),(.23,.269,.224),(.413,.381,.262),(.49,.172,.133)],wrap,n,**cloth)
    if role=='vigil':
        for s in (-1,1):
            for k in range(4):
                p=[(.104*s,.1,-.067),((.167+k*.018)*s,.214,-.121),
                   ((.192+k*.035)*s,.355-.017*k,-.265+.021*k)]
                m.path(p,[.031,.017,.002],gold,6,**plate)
    if role=='regent':
        for a in np.arange(10)*TAU/10:
            u=np.array((math.sin(a),0,math.cos(a)))
            h=.34+.062*math.cos(3*a)
            m.path([u*.129+UP*.13,u*.18+UP*.245,u*.191+UP*(h+.05),u*.265+UP*(h+.22)],
                   [.036,.031,.019,.001],gold,8,**plate)
        for sign in (-1,1):
            pts=[(.118*sign,.116,0),(.304*sign,.203,-.063),(.412*sign,.322,-.13),
                 (.527*sign,.51,-.265),(.51*sign,.72,-.281)]
            m.path(pts,[.07,.06,.045,.028,.002],pale,9,**plate)
            for j in range(2):
                a,b,c=pts[j+1]
                m.path([pts[j+1],(a+sign*.005,b+.12,c+.05),(a-.048*sign,b+.211,c+.08)],[.036,.019,.002],gold,6,**plate)
    if hero:
        for s in (-1,1):
            # Pointed crest and pierced bronze hinge.
            m.path([(.093*s,.174,-.097),(.105*s,.238,-.104),(.064*s,.29,-.117),(.023*s,.386,-.174)],
                   [.013,.014,.012,.0007],pale,7,**trim)
            studs([(.101*s,.133,-.092),(.081*s,.133,-.125),(.057*s,.137,-.146)],.008)

    for i,sign in enumerate((-1,1)):
        # Plate over a mail chausses, fluted greave, articulated sabaton.
        at(3+i,6)
        m.profile([(-.452,.07,.067),(-.349,.091,.104),(-.169,.107,.119),(-.011,.114,.121),(.062,.09,.111)],wool,n//2,**cloth)
        at(3+i)
        m.profile([(-.395,.084,.084),(-.315,.094,.109),(-.127,.107,.117),(-.105,.09,.101)],iron,n//2,**plate)
        for y,w in [(-.393,.088),(-.337,.097),(-.15,.106)]:edge(y,w,w+.014,.014,side)
        at(5+i,6)
        m.profile([(-.461,.057,.068),(-.224,.076,.081),(-.092,.082,.1),(.012,.073,.078)],black,n//2,**cloth)
        at(5+i)
        m.profile([(-.4,.062,.07),(-.346,.056,.074),(-.257,.071,.077),(-.141,.084,.104),
                 (-.084,.083,.095),(-.063,.071,.076)],side,n//2,**plate)
        m.ball((0,0,.052),(.101,.103,.097),iron,n//2,**plate)
        m.ball((.068*sign,.002,.017),(.042,.089,.087),side,n//2,**plate)
        strip((0,.051,.146),(0,-.083,.115),.007,pale)
        strip((0,-.082,.107),(0,-.381,.073),.008,gold)
        for y,w in [(-.103,.086),(-.278,.072),(-.363,.061)]:edge(y,w,w+.021,.012,gold)
        at(7+i,6)
        m.profile([(-.091,.087,.168,.055),(-.042,.091,.17,.058),(.016,.071,.139,.032),(.061,.065,.078)],black,n//2,**cloth)
        at(7+i)
        m.profile([(-.105,.089,.174,.056),(-.088,.093,.177,.056),(-.073,.089,.171,.056)],coal,n//2,**plate)
        m.ball((0.,-.046,.148),(.084,.055,.091),iron,n//2,**plate)
        for j in range(3):
            m.box((0,.012-j*.016,.064+j*.039),(.158,.018,.052),side,rx(.29),**plate)
        # Spaulder and upper arm.
        at(9+i,6)
        m.profile([(-.332,.058,.064),(-.212,.076,.083),(-.093,.088,.099),(.036,.065,.073)],black,n//2,**cloth)
        at(9+i)
        for j in range(3):
            y=-.095-j*.056
            w=(.132 if sign<0 else .119)-j*.014
            m.profile([(y-.012,w-.016,w+.004),(y,w,w+.023),(y+.063,w-.003,w+.022),
                       (y+.077,w-.019,w+.011)],side if j else iron,n,**plate)
            edge(y,w+.002,w+.024,.011,gold if j!=1 else iron)
        w=.15 if sign<0 else .138
        m.profile([(-.043,w,w+.023),(.015,w,w+.024),(.061,w-.018,w+.007),
                   (.092,w-.046,w-.022),(.116,.047,.052),(.126,.005,.005)],iron,n,**plate)
        edge(-.035,w+.003,w+.026,.017,gold)
        if detail:
            for x in (-.09,0,.09):
                stitch([(x,-.033,-(w+.02)*(1.-abs(x)*1.68)),(x*.86,.059,-(w+.011)*(1.-abs(x)*2.)),
                        (x*.39,.102,-.081),(x*.12,.128,-.031)],.006,gold)
            studs([(w*math.sin(a),-.004,(w+.025)*math.cos(a)) for a in np.linspace(.3,TAU,11)],.0075)
        # Vambrace, couter and gauntlet fingers.
        m.profile([(-.317,.066,.072),(-.236,.074,.077),(-.209,.076,.078)],side,n//2,**plate)
        at(11+i)
        m.ball((0.,0.,-.015),(.081,.074,.087),side,n//2,**plate)
        m.profile([(-.304,.062,.06),(-.246,.054,.057),(-.18,.061,.066),(-.077,.077,.082),
                   (-.043,.08,.088),(-.025,.055,.07)],iron,n//2,**plate)
        for j in range(3):edge(-.069-j*.101,.082-j*.008,.086-j*.008,.011,gold)
        at(13+i)
        m.ball((0.,0.,0.),(.064,.078,.066),black,n//2,mat=6,**cloth)
        m.ball((.034*sign,.007,0.),(.043,.078,.068),side,n//2,**plate)
        if detail:
            for j in range(4):
                m.rod((.045*sign,-.052+j*.027,.041),(-.037*sign,-.05+j*.027,.032),.017,iron,6,cap=False,**plate)
    weapon(m,role,base,at,strip,trim,gold,steel)
    mantle(m,role,base,at,gold,wrap)

def weapon(m,role,base,at,strip,trim,gold,steel):
    at(15)
    # Local +Y runs up the blade, -Y down the pommel.
    if role in ('regent','smith'):
        m.rod((0,-.39,0),(0,1.16,0),.047,'504336',12,mat=7)
        for j in range(6):
            m.rod((0,.01+j*.145,0),(0,.05+j*.145,0),.054,'836540',10,**trim)
        m.box((0,.974,0),(.362,.424,.769),'676767',rx(.0),**trim)
        for s in (-1,1):
            for i in range(3):
                m.box((0,.972,s*(.18+.091*i)),(.393+.015*i,.466+.023*i,.041),gold,**trim)
            for j in range(4):
                m.rod((.098*(-1 if j%2 else 1),.873+int(j/2)*.192,s*.38),
                      (.101*(-1 if j%2 else 1),.875+int(j/2)*.191,s*.463),.077,'483d36',6,.021,**trim)
        m.torus((0,.97,-.406),.138,.025,'f1c266',rx(PI/2),24,7,glow=.76,**trim)
    elif role=='friar':
        m.rod((0,-.95,0),(0,.92,0),.024,'654326',9,mat=7)
        m.torus((0,.966,0),.107,.018,gold,rx(PI*.5),22,7,**trim)
        m.ball((0,.958,0),(.028,.063,.026),'ffbd66',14,glow=4.,**trim)
    else:
        w=.051 if role=='exile' else .066
        m.rod((0,-.246,0),(0,.167,0),.029,'36271c',10,mat=6)
        for j in range(11):
            strip((0,-.216+.031*j,0),(0,-.211+.031*j,0),.031,'ae854b')
        m.ball((0,-.264,0),(.047,.065,.042),gold,10,**trim)
        for s in (-1,1):
            m.path([(0,.117,0),(s*.093,.104,0),(s*.199,.087,0),(s*.262,.042,0)],
                   [.041,.022,.017,.011],gold,7,**trim)
            m.ball((s*.261,.042,0),(.017,.024,.017),gold,8,**trim)
        m.torus((0,.127,0),.051,.009,gold,rx(PI/2),18,6,**trim)
        rows=[(.121,w*.88),(.187,w*1.1),(.265,w),(.969,w*.73),(1.146,w*.61),(1.326,.001)]
        for l in (-1,1):
            for s in (-1,1):
                for cut,span,c in ((0,.64,'8e989f'),(.64,1.,'ede9cf')):
                    p=[[(s*wid*k,y,l*(1.-k)*.0175) for k in (cut,span)] for y,wid in rows]
                    m.sheet(p,c,(.053,1.1),normal=unit(np.array([.3*s,0.,1.*l])),**steel)
            m.rod((0,.22,l*.017),(0,.78,l*.017),.0045,gold,5,.0001,cap=False,**trim)
    at(16)
    if role=='exile':
        m.rod((0,-.25,0),(0,.52,0),.027,'613921',11,.034,mat=7)
        m.profile([(.367,.04),(.414,.063),(.552,.082),(.56,.083)],'4c3229',12,**trim)
        for y,w in ((-.24,.039),(.242,.046),(.364,.048),(.436,.079),(.486,.085),(.555,.093)):
            m.rod((0,y,0),(0,y+.023,0),w,gold,11,w+.003,**trim)
        for a in np.arange(7)*TAU/7:
            v=X*math.sin(a)+Z*math.cos(a)
            m.path([UP*.37+.039*v,UP*.464+.077*v,UP*.561+.09*v,UP*.642+.081*v],[.008,.014,.011,.004],gold,5,**trim)
        at(21)
        for j in range(9):
            a=j*TAU/9
            h=.232+.055*math.cos(a*7)
            b=.048 if j else .0
            x,z=b*math.sin(a),b*math.cos(a)
            def lick(q,i,t):
                q[:,0]+=.034*math.sin(12*a+i*1.2)*i/4.
                q[:,2]+=.052*math.cos(5*a+i*1.3)*i/4.
                return q
            m.profile([(.497,.019),(.595,.046),(.651,.037),(.66+h*.43,.019),(.67+h,.0001)],
                      'ff7a22' if j%2 else 'ffe099',7,x,z,warp=lick,glow=9.5,wind=(-2.,a))
        at(22,6)
        m.profile([(-.104,.02),(-.077,.048),(-.01,.051),(.05,.021),(.079,.02)],'ffa638',12,glow=1.9)
        for y in (-.056,.027,.068):m.torus((0,y,0),.022 if y>.06 else .051,.006,gold,mat=3,**trim)
    elif role!='friar':
        m.ball((0,0,.065),(.271,.369,.061),'413728',16,**trim)
        m.torus((0,.0,.096),.243,.021,gold,rx(PI/2),24,6,**trim)
        m.ball((0,.0,.131),(.073,.073,.052),gold,9,**trim)
        for j in range(5):
            x=(j-2)*.075
            m.rod((x,-.29,.107),(x,.287,.107),.006,gold,5,**trim)


def mantle(m,role,base,at,gold,wrap):
    hero=role=='exile'
    king=role=='regent'
    # Four articulated strips meet on the same fluted seam. Ragged bottom edge.
    widths=[.241,.284,.307,.348,.409]
    lengths=[.278,.295,.299,.313]
    def surface(u,v):
        band=min(3,int(v*4.))
        f=v*4-band
        width=widths[band]*(1.-f)+widths[band+1]*f
        rim=math.sin(14.2*u+.7)+.33*math.sin(34.*u)+.17*math.sin(67.*u+.4)
        z=.089*u*u+(.022+.017*v)*rim
        lift=.049*v*abs(u)**3
        return np.array((u*width,lift,z))
    rng=np.random.default_rng(700)
    n=80 if hero or king else 24
    holes=rng.uniform(.0,.056,n+1)
    for j in range(4):
        at(17+j,5)
        def point(u,v):
            p=surface(u,(j+v)*.25)
            p[1]-=lengths[j]*v
            if j==3:
                notch=.171*max(.0,math.sin(8.8*u+.53))**25+.067*max(.0,math.cos(21.76*u))**24
                p[1]+=v**5*(holes[int(round((u+1)*.5*n))]+notch)
            return p
        grid=np.array([[point(u,v) for u in np.linspace(-1,1,n+1)] for v in np.linspace(0.,1.,8)])
        colorbase=rgb(wrap)*(1.-.085*j)
        dyes=np.broadcast_to(colorbase,grid.shape).copy()
        dyes*=np.linspace(1.,.91,8)[:,None,None]
        if j==3:dyes*=np.linspace(1.,.56,8)[:,None,None]
        clothwind=np.array([[(.47*(j+v)*.25,u) for u in np.linspace(-1,1,n+1)] for v in np.linspace(0.,1.,8)])
        m.sheet(grid,dyes.reshape(-1,3),(.8,.32),normal=None,rough=.9,depth=.49,at3=clothwind.reshape(-1,2))
        if not hero and not king:continue
        def thread(line,dye=gold,r=.003):
            # Same wave envelope as the fabric at each sample.
            points=[point(x,h)-Z*.006 for x,h in line]
            count=6
            waves=np.array([(.47*(j+h)*.25,x) for x,h in line]).repeat(count,axis=0)
            m.path(points,r,dye,5,mat=3,rough=.51,metal=.46,glow=.137,at3=waves)
        for sign in (-1,1):
            for a in (.846,.912):
                thread([(sign*a,v) for v in np.linspace(0,1,14)],r=.003 if a>.9 else .004)
            if j==0:
                thread([(u*sign,.32+(.38-u)*.52) for u in np.linspace(.09,.78,19)],r=.0045)
            if j==1:
                thread([(sign*.19*math.sin(a),.364+.22*math.cos(a)) for a in np.linspace(0.,PI,17)],r=.0061)
                thread([(sign*.23*math.sin(a),.364+.26*math.cos(a)) for a in np.linspace(0.,PI,17)],r=.0028)
                for k in range(4):
                    thread([(sign*(.12+.225*i),.56+.103*k-.173*i) for i in np.linspace(.0,1.,8)],r=.003)
                thread([(0,.035),(.052*sign,.354),(.0,.954)],r=.005)
            if j==2:
                thread([(0.,0.),(sign*.062,.145),(0,.277),(0,.562)],r=.0033)
            if hero and j in (0,1,2):
                for k in range(4):
                    thread([(sign*(.743+.056*math.sin(a)),.128+.248*k+.107*math.cos(a)) for a in np.linspace(-PI,PI,18)],r=.0024)
                    thread([(sign*(.743+.069*math.sin(a)),.128+.248*k+.056*math.cos(2*a)) for a in np.linspace(0,PI,9)],r=.0026)
                if j==1:
                    for k in range(9):
                        a=.26*PI+k*.054*PI
                        thread([(sign*r*math.sin(a),.362+r*1.17*math.cos(a)) for r in np.linspace(.272,.47 if k%2==0 else .39,8)],r=.0038)
        if j==3:
            for i in range(28):
                u=rng.uniform(-.98,.98)
                a=point(u,.97)
                b=a+np.array((rng.uniform(-.021,.021),-rng.uniform(.017,.124),-.019))
                m.rod(a,b,.005,wrap,4,.0001,cap=False,wind=(.47,u))

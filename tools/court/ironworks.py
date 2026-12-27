"""Below the sea wall. Planes of operation coincide with the old TD sockets.
The host sends a local pivot for handles, sprockets and lids. Gates, lifts
and the drop grate retain their original offsets relative to the landing.
"""
from joinery import *

PAVING='8b806c'
SHALE='645f59'
BRONZED='b48751'
TARRED='463128'
DARK_WOOD='543724'
HONEY='fbc369'
EMBER='e98e39'


def plinth(m,width,depth,height,offset=.0):
    """A stone shoe with a low, iron-bound return."""
    m.dress((.0,.069,offset),(width,.224,depth),SHALE,cut=.039,weather=.197,mat=2)
    m.dress((.0,.184,offset),(width*.85,.107,depth*.844),PAVING,cut=.02,weather=.138,mat=11)
    m.dress((.0,.449*height+.153,offset),(width*.692,height*.818,depth*.699),
            PAVING,cut=.059,weather=.129,mat=2)
    m.dress((.0,height-.08,offset),(width*.772,.146,depth*.824),FERROUS,cut=.026,**AGED)
    m.dress((.0,height,offset),(width*.91,.092,depth*.926),COPPER_GREEN,cut=.021,**AGED)
    for i in (-1.,1.):
        x=i*width*.247
        m.rod((x,.189,offset-depth*.338),(x,height-.088,offset-depth*.338),.027,ALLOY,9,**GILT)
        for side in (-1.,1.):
            studs(m,(.0,height-.073,offset+side*depth*.416),side*Z,[(x,.0,.0)],.029,ALLOY)


def dial(m,cold=False):
    """Stem through a stuffing box. Outside teeth drive the smaller gear."""
    plinth(m,1.123,.832,1.029,.424)
    a=np.array((.0,1.2,.0))
    m.dress(a+Z*.431,(.71,.463,.364),FERROUS,cut=.061,**AGED)
    m.rod(a+Z*.074,a+Z*.71,.072,OBSIDIAN,24,**AGED)
    m.rod(a+Z*.139,a+Z*.31,.194,COPPER_GREEN,27,**AGED)
    for d in (.151,.253,.613):
        m.torus(a+Z*d,.169,.022,ALLOY,FACE,27,7,**GILT)
    m.rod(a+Z*.593,a+Z*.931,.13,COPPER_GREEN,17,**AGED)
    m.rod((.0,-.09,.884),a+Z*.884,.126,COPPER_GREEN,21,**AGED)
    for y in (.34,.811,1.076):
        m.torus((.0,y,.884),.14,.026,ALLOY,n=19,k=6,**AGED)
    m.torus(a+Z*.793,.136,.027,ALLOY,FACE,23,7,**GILT)
    m.dress((.0,.549,.127),(.371,.44,.086),FERROUS,cut=.037,**AGED)
    m.torus((.0,.543,.077),.131,.013,ALLOY,FACE,24,6,**GILT)
    # Match the orientation of the two channels to the chevron on the door.
    for s in (-1.,1.):
        m.rod((s*.091,.537,.066),(.0,.609 if cold else .469,.066),.021,
              '8faebe' if cold else BRASS,9,mat=3,glow=.583)
        x=s*.402
        m.rod((x,.19,.391),(x,.766,.391),.036,FERROUS,11,**AGED)
        m.rod((x,.712,.129),(x,.712,.467),.039,FERROUS,12,**AGED)
        m.torus((x,.712,.202),.054,.013,ALLOY,FACE,15,6,**GILT)


def turn_dial(m,cold):
    wheel(m,.487,5 if cold else 6,'acbea9' if cold else BRASS,True,rays=False)
    cog(m,(.0,.0,.105),.494,.063,27,FERROUS,7,.719)
    m.rod((.0,.0,-.086),(.0,.0,.166),.084,ALLOY,14,**GILT)
    m.torus((.0,.0,-.042),.347,.007,'99dbf4' if cold else 'ffc463',FACE,47,6,mat=3,glow=1.39)


def lever_base(m):
    plinth(m,.883,.784,.692)
    m.dress((.0,.743,.0),(.76,.117,.491),FERROUS,cut=.024,**AGED)
    for s in (-1.,1.):
        x=s*.246
        m.dress((x,.85,.0),(.131,.314,.347),COPPER_GREEN,cut=.032,**AGED)
        m.rod((x-.081,.85,.0),(x+.081,.85,.0),.141,FERROUS,22,**AGED)
        m.torus((x+s*.069,.85,.0),.131,.019,ALLOY,rz(PI*.5),23,6,**GILT)
        studs(m,(x,.859,-.177),-Z,[(.0,j*.077,.0) for j in (-1,1)],.022)
        for t in (-1.,1.):stud(m,(x,.801,t*.205),UP,.024)
    # A toothed quadrant measures the travel of the handle.
    for k in range(12):
        a=-1.118*k/11.
        v=rx(a)@np.array([.0,.202,.081])
        m.dress(np.array([.173,.85,.0])+v,(.062,.051,.013),
                BRASS if k in (0,11) else FERROUS,rx(a),cut=.004,**AGED)


def changeover(m):
    m.rod(-X*.381,X*.381,.087,FERROUS,19,**AGED)
    for s in (-1.,1.):
        with socket(m,X*s*.37,ry(s*PI*.5)):
            stud(m,Z*.009,Z,.061,COPPER,8)
        with socket(m,X*s*.097,rx(.381)):
            m.profile([(-.051,.061),(.088,.061),(.124,.039),(.282,.027),(.45,.033),
                       (.512,.048),(.571,.057)],ALLOY,13,tile=.533,**GILT)
            for t,r in ((.083,.061),(.437,.036),(.531,.052)):
                m.torus(UP*t,r,.012,FERROUS,n=13,k=5,**AGED)
    with socket(m,(.0,.55,.22),rz(PI*.5)):
        m.rod(-UP*.364,UP*.364,.064,TARRED,21,**WOOD)
        m.rod(-UP*.089,UP*.089,.073,COPPER_GREEN,21,**AGED)
        for s in (-1.,1.):
            for k in range(7):
                m.torus(UP*s*(.144+.028*k),.066,.007,'805437',n=17,k=5,**WOOD)
            m.rod(UP*.311*s,UP*.356*s,.094,BRASS,17,.082,**GILT)
            stud(m,UP*.361*s,UP*s,.04,COPPER_GREEN)
            m.torus(UP*.321*s,.094,.006,'f7be64',n=19,k=5,mat=3,glow=1.11)


def reliquary(m):
    # Open cavity, metal-lined throat and visible bottom after collection.
    m.dress((.0,.063,.0),(.819,.12,.492),DARK_WOOD,cut=.027,**WOOD)
    for s in (-1.,1.):
        for j in range(3):
            m.dress((.0,.127+j*.076,.215*s),(.764,.074,.052),
                    ('74472d','5a3629','623d2a')[j],cut=.009,**WOOD)
        m.dress((s*.376,.213,.0),(.053,.249,.482),DARK_WOOD,cut=.014,**WOOD)
        m.dress((.0,.341,.211*s),(.821,.047,.068),COPPER_GREEN,cut=.008,**AGED)
        m.dress((.382*s,.343,.0),(.061,.043,.439),COPPER_GREEN,cut=.008,**AGED)
        for t in (-1.,1.):
            x,z=.281*s,.249*t
            m.dress((x,.179,z),(.072,.323,.027),FERROUS,cut=.006,**AGED)
            studs(m,(x,.0,z+t*.014),Z*t,[(.0,h,.0) for h in (.059,.17,.296)],.012)
        x=s*.281
        m.rod((x-.063,.363,.239),(x+.063,.363,.239),.03,ALLOY,12,**GILT)
        m.rod((x-.022,.363,.239),(x+.022,.363,.239),.036,COPPER_GREEN,12,**AGED)
        m.torus((s*.425,.243,.0),.067,.013,BRASS,rz(PI*.5),15,5,**AGED)
        stud(m,(s*.397,.296,.0),X*s,.032,FERROUS)
    m.dress((.0,.127,.0),(.683,.027,.361),'562123',cut=.009,mat=24,rough=.812)
    m.dress((.0,.226,-.261),(.133,.176,.048),FERROUS,cut=.019,**AGED)
    m.torus((.0,.241,-.283),.046,.009,ALLOY,FACE,18,5,**GILT)


def rounded_lid(m):
    # Each bent stave has its own bevel. The inner lip and fillets follow
    # the same two rear hinges when opened, revealing the lining.
    def bend(t):return np.array((.0,.019+.154*math.sin(t),-.239+.217*math.cos(t)))
    for k in range(11):
        a=PI*(k+.5)/11.
        n=unit(bend(min(PI,a+.011))-bend(max(0.,a-.011)))
        m.dress(bend(a),(.782,.064,.044),('754832','683e2d','58341f')[k%3],
                rx(math.atan2(n[2],n[1])),cut=.005,**WOOD)
    for sign in (-1.,1.):
        x=.396*sign
        arc=np.stack([bend(t) for t in np.linspace(0.,PI,23)])+X*x
        inside=arc-UP*arc[:,1:2]
        m.sheet(np.stack([inside,arc]),DARK_WOOD,normal=X*sign,mat=7)
        m.path(arc,.019,COPPER_GREEN,6,**AGED)
        for side in (.0,.025):
            line=np.array([(.279*sign,.027+(.167+side)*math.sin(t),-.239+(.226+side)*math.cos(t))
                           for t in np.linspace(.0,PI,21)])
            m.path(line,.017 if side else .023,ALLOY if side else FERROUS,8,**AGED)
        for t in np.linspace(.136,PI-.136,9):
            u=np.array((.0,math.sin(t),math.cos(t)))
            stud(m,bend(t)+X*.279*sign+u*.054,u,.012)
        m.dress((.089*sign,.214,-.239),(.037,.093,.059),FERROUS,cut=.009,**AGED)
    m.rod((-.123,.254,-.239),(.123,.254,-.239),.022,ALLOY,11,**GILT)
    for s in (-1.,1.):
        m.dress((.0,.016,-.239+s*.219),(.828,.032,.054),ALLOY,cut=.009,**AGED)
    m.dress((.0,-.057,-.514),(.073,.162,.037),ALLOY,cut=.009,**GILT)
    stud(m,(.0,-.107,-.538),-Z,.019,OBSIDIAN)


def gate_rebate(m,j):
    for s in (-1.,1.):
        x=2.362*s
        for k in range(8):
            m.dress((x,.279+.538*k,.0),(.303,.529,.549),
                    PAVING if k%2 else SHALE,cut=.027,weather=.249,mat=11)
        for z in (-.213,.213):
            m.dress((s*2.22,2.18,z),(.102,4.364,.113),FERROUS,cut=.017,**AGED)
            for k,y in enumerate((.49,1.336,2.44,3.847)):
                m.dress((s*2.323,y,z*1.329),(.388,.134,.064),COPPER_GREEN,cut=.013,**AGED)
                studs(m,(s*2.326,y,z*1.484),Z*np.sign(z),
                      [(t*.121,.0,.0) for t in (-1.,1.)],.022)
        m.dress((x,.178,.0),(.478,.419,.768),FERROUS,cut=.046,**AGED)
        m.dress((x,4.203,.0),(.557,.458,.785),PAVING,cut=.044,mat=2)
        m.rod((s*1.88,4.193,-.288),(s*1.88,4.193,.288),.091,ALLOY,13,**GILT)
    m.dress((.0,4.403,.0),(5.216,.359,.751),SHALE,cut=.049,weather=.118,mat=11)
    # Sprockets at the head carry the stationary shaft.
    for x in (-1.479,1.479):
        m.rod((x,4.349,-.49),(x,4.349,.51),.084,COPPER_GREEN,18,**AGED)
        for sign in (-1.,1.):
            m.torus((x,4.349,sign*.386),.123,.036,ALLOY,FACE,18,7,**GILT)


def grille(m,j,width=4.4,h=4.2):
    gray=j in (7,8,9,122)
    tone=COPPER if gray else ALLOY
    for side in (-1.,1.):
        m.dress((side*(width*.5-.064),h*.5,.0),(.126,h,.214),FERROUS,cut=.018,**AGED)
    for y in (.088,h*.5,h-.083):
        m.dress((.0,y,.0),(width,.173,.198),FERROUS,cut=.022,**AGED)
        for s in (-1.,1.):
            m.dress((.0,y+.041,s*.102),(width-.119,.029,.018),tone,cut=.006,**AGED)
            studs(m,(.0,y-.016,s*.107),Z*s,[(k*width*.069,.0,.0) for k in range(-6,7)],.027)
    # Vertical diamond section iron stays legible edge-on. Lozenge tracery
    # marks the top. Leave the sight lines between the lower bars clear.
    for k in range(-6,7):
        x=k*width*.069
        m.rod((x,.074,.0),(x,h-.09,.0),.057,'6c655b',8,.048,**AGED)
        for y in (.244,h*.5-.124,h*.5+.129,h-.247):
            m.rod((x,y-.046,.0),(x,y+.044,.0),.078,COPPER_GREEN,9,.071,**AGED)
            m.torus((x,y,.0),.074,.012,tone,n=10,k=5,**GILT)
        if k<6:
            for s in (-1.,1.):
                c=x+width*.0345
                m.path([(c,s*.379+h*.817,.0),(c+s*.143,h*.817,.0),(c,h*.817-s*.379,.0)],
                       .024,tone,6,**AGED)
    p=UP*h*.5
    for s in (-1.,1.):
        c=p+.145*Z*s
        m.rod(c-Z*.043,c+Z*.043,.387,OBSIDIAN,10,.351,**AGED)
        m.torus(c+Z*s*.052,.359,.036,ALLOY,FACE,34,7,**GILT)
        # Chased rising arrow and two trailing notches.
        for k in (-1.,1.):
            m.path([c+np.array((.184*k,-.046,.109*s)),
                    c+np.array((.0,.191,.109*s))],[.035,.043],
                   'bfe3ec' if gray else HONEY,8,mat=3,glow=.611)
        for k in range(2):
            m.dress(c+np.array((.0,-.091-.086*k,.083*s)),(.179-.064*k,.036,.048),
                    tone,cut=.009,**GILT)


def platform(m,span):
    """No lip in the usable square. A chain ring replaces the warning paint."""
    m.dress((.0,-.212,.0),(4.403,.219,4.403),FERROUS,cut=.039,**AGED)
    for j in range(17):
        x=(j-8)*.231
        m.dress((x,-.056,.0),(.228,.112,3.94),('7a5737','63482d','664831')[j%3],
                cut=.009,**WOOD)
    for s in (-1.,1.):
        for b in (-2.071,2.071):
            p=np.array((s*2.071,.0,b))
            m.rod(p,p+UP*.137,.133,COPPER_GREEN,13,.112,**AGED)
            m.torus(p+UP*.106,.112,.022,ALLOY,n=16,k=6,**GILT)
            m.rod(p,p+UP*span,.036,FERROUS,11,**AGED)
            # Length above the upper landing runs behind the glazing.
            for y in np.arange(.189,span,.621):
                m.rod(p+UP*y,p+UP*(y+.108),.049,ALLOY,9,.046,**AGED)
    for j in range(4):
        with socket(m,(.0,.0,.0),ry(j*PI*.5)):
            m.dress((.0,-.061,2.079),(4.184,.121,.236),COPPER_GREEN,cut=.012,**AGED)
            m.dress((.0,.001,1.989),(3.92,.014,.031),ALLOY,cut=.003,**GILT)
            studs(m,(.0,.0,2.087),UP,[(i*.316,.0,.0) for i in range(-6,7)],.038)
            for k in range(4):
                a=PI*.5*(k+.5)/4.
                v=ry(a)@Z
                m.rod(v*.492,v*1.751,.012,FERROUS,6,.021,**AGED)
            m.dress((.0,-.021,1.241),(.069,.046,1.468),FERROUS,cut=.006,**AGED)
    for r in (.26,.452,1.691,1.753,1.843):
        m.torus((.0,-.002,.0),r,.013 if r>.5 else .019,ALLOY,n=64,k=7,**GILT)
    for j in range(24):
        a=ry(TAU*j/24.)
        m.dress(a@Z*1.798,(.039,.015,.087),ALLOY,a,cut=.004,**GILT)
    m.rod(-UP*.016,UP*.011,.241,COPPER_GREEN,38,.232,**AGED)
    for j in range(6):
        d=ry(j*PI/3.)@Z
        m.rod(d*.061+UP*.013,d*.174+UP*.013,.012,HONEY,7,.024,mat=3,glow=.933)


def hatch(m):
    for s in (-1.,1.):
        m.dress((s*1.72,-.08,.0),(.16,.16,3.6),FERROUS,cut=.018,**AGED)
        m.dress((.0,-.08,s*1.72),(3.282,.16,.16),FERROUS,cut=.018,**AGED)
        m.dress((.0,-.103,s*.701),(3.312,.105,.083),FERROUS,cut=.018,**AGED)
        studs(m,(s*1.724,.0,.0),UP,[(.0,.0,i*.304) for i in range(-5,6)],.028)
    for j in range(-7,8):
        m.dress((j*.22,-.06,.0),(.081,.113,3.28),FERROUS,cut=.018,**AGED)
        for sign in (-1.,1.):
            for pos in (.704,1.528):
                m.dress((j*.22,-.047,sign*pos),(.119,.094,.127),
                        '865734' if (j+int(pos))%4 else ALLOY,cut=.014,**AGED)
    for j in range(2):
        a=PI*.21+j*2.97
        # The split extends across the iron lattice.
        with socket(m,(.0,-.019,.0),ry(a)):
            m.path([(-.074,.0,-1.512),(.204,.0,-.87),(-.19,.0,-.62),(.13,.0,.29),
                    (-.15,.0,.532),(.193,.0,.989),(.181,.0,1.596)],
                   .027,'9b4829',6,mat=3,glow=.127)


def beacon(m):
    m.dress((.0,.087,.0),(.809,.223,.809),SHALE,cut=.039,weather=.197,mat=11)
    m.profile([(.171,.363),(.236,.361),(.268,.244),(.324,.21),(.785,.149),(.84,.191),
               (.894,.242),(.96,.286),(1.036,.297),(1.091,.191)],PAVING,18,mat=2)
    for y,r in ((.245,.321),(.317,.217),(.823,.191),(.96,.287),(1.026,.287)):
        m.torus(UP*y,r,.019,COPPER_GREEN,n=22,k=6,**AGED)
    for j in range(9):
        v=ry(j*TAU/9.)@Z
        m.rod(UP*.292+v*.218,UP*.851+v*.163,.023,FERROUS,9,.016,**AGED)
        stud(m,UP*.986+v*.293,v,.029)


def lightwell(m):
    from smoke import combustion
    # Glazed brass cage. Fire moves inside with the reflector left open.
    for y,r in ((1.119,.278),(1.207,.232),(1.548,.234),(1.686,.279)):
        m.torus(UP*y,r,.022,ALLOY,n=32,k=7,**GILT)
    m.profile([(1.033,.164),(1.067,.216),(1.114,.289),(1.151,.28),(1.174,.153),
               (1.181,.004)],COPPER_GREEN,28,**AGED)
    m.profile([(1.652,.235),(1.697,.301),(1.761,.193),(1.817,.148),
               (1.918,.038),(1.944,.012)],COPPER_GREEN,31,**AGED)
    m.torus(UP*1.935,.059,.014,BRASS,FACE,n=17,k=6,**GILT)
    for k in range(8):
        v=ry(k*TAU/8.)@Z
        m.rod(UP*1.118+v*.231,UP*1.673+v*.231,.017,BRASS,9,.013,**GILT)
        m.path([UP*1.532+v*.229,UP*1.609+v*.271,UP*1.66+v*.285],
               [.011,.021,.027],ALLOY,6,**GILT)
        m.rod(UP*1.698+v*.285,UP*1.867+v*.081,.014,ALLOY,7,.008,**GILT)
    combustion(m,UP*1.174,.129,.434,4197,False,3.281)


def deck_traces(m,g):
    for idx,(x0,x1,z0,z1,y) in enumerate(g.CRACKS):
        m.at(joint=126+idx)
        # Iron nail heads, bronze repair patches and two hanging splinters.
        for k in range(9):
            t=(k+.5)/9.
            for s in (.162,.842):
                p=np.array((x0+(x1-x0)*(t if idx else s),y+.017,z0+(z1-z0)*(s if idx else t)))
                stud(m,p,UP,.023,FERROUS,7)
                if k in (1,4,7):
                    m.dress(p-UP*.012,(.231,.014,.086),ALLOY,ry(.1+k*.521),cut=.003,**AGED)
            if k%3==1:
                p=np.array((x0+(x1-x0)*(t if idx else .04),y-.1,z0+(z1-z0)*(.08 if idx else t)))
                m.rod(p,p+np.array([.024,-.26,.07]),.039,'653d28',5,.007,**WOOD)
    # The return grille's geometry still follows seal_age, as does collision.
    m.at((0.,-32.75,-25.),joint=122)
    grille(m,122,4.58,3.89)
    m.at(joint=131)
    wheel(m,.371,6,ALLOY,True,rays=False)
    cog(m,(.0,.0,.071),.313,.046,18,FERROUS,5)
    for j,point in enumerate((g.ANVIL,g.WINCH)):
        m.at(point)
        for k in range(8):
            v=ry(TAU*k/8.)@Z
            m.rod(UP*.337+v*.234,UP*.914+v*.231,.028,FERROUS,9,.026,**AGED)
            for y in (.351,.906):
                stud(m,UP*y+v*.254,v,.024)
        if not j:
            m.rod((.481,1.056,.0),(.984,1.079,.0),.167,FERROUS,21,.026,**AGED)
            m.dress((-.41,1.136,.0),(.236,.067,.391),FERROUS,cut=.017,**AGED)
            for s in (-1.,1.):
                studs(m,(.0,1.014,s*.279),Z*s,[(k*.226,.0,.0) for k in (-2.,-1.,.0,1.,2.)],.027)
        else:
            m.torus((.0,1.,-.243),.163,.044,COPPER_GREEN,FACE,n=22,k=8,**AGED)


def fittings(m,g):
    m.zone=0
    m.chunk=3340
    for kind,j,x,y,z,h in g.FIXTURES:
        m.at((x,y,z),h)
        if kind=='wheel':
            dial(m,j==2)
            m.at(joint=j)
            turn_dial(m,j==2)
            m.at(joint=616+j-1)
            cog(m,(.0,.0,.0),.171,.069,9,COPPER_GREEN,4,.624)
            m.rod(-Z*.051,Z*.241,.048,FERROUS,15,**AGED)
            stud(m,-Z*.057,-Z,.047)
        elif kind=='lever':
            lever_base(m)
            m.at(joint=j)
            changeover(m)
        elif kind=='rest':
            beacon(m)
            m.at((x,y,z),h,joint=j)
            lightwell(m)
        elif kind=='cache':
            reliquary(m)
            m.at(joint=j)
            rounded_lid(m)
            m.at(joint=621+j-13)
            m.torus((.0,.0,.0),.116,.016,HONEY,FACE,22,6,mat=3,glow=2.41)
            m.rod(-UP*.079,UP*.079,.024,'bcf4fc',8,.011,mat=3,glow=2.89)
        elif kind=='gate':
            gate_rebate(m,j)
            m.at((x,y,z),h,joint=j)
            grille(m,j)
            for t in range(2):
                m.at(joint=624+t*5+j-5)
                for sign in (-1.,1.):
                    cog(m,(.0,.0,.429*sign),.272,.069,15,FERROUS)
        elif kind=='lift':
            m.at((x,y,z),h,joint=j)
            platform(m,12. if j==10 else 8.1)
        elif kind=='grate':
            m.at((x,y,z),h,joint=j)
            hatch(m)
        else:raise ValueError(kind)
    deck_traces(m,g)
    m.at()
    m.chunk=0


def service_walk(m,g):
    """Pipe lining, drainage lips, valve collars and hoop bolts. Leave the
    centre line and the original jump, ladder and grate envelopes untouched."""
    m.zone=0
    m.chunk=3341
    for n,(x,y,z0,z1) in enumerate(g.TUBES):
        m.at((x,y,z0))
        dz=z1-z0
        for z in np.linspace(.0,dz,5):
            mid=UP*1.35+Z*z
            for sign in (-1.,1.):
                centre=mid+Z*sign*.117
                m.torus(centre,2.241,.037,ALLOY,FACE,n=56,k=6,**AGED)
                pts=[rz(t)@UP*2.251 for t in np.linspace(-2.057,2.057,19)]
                studs(m,centre+Z*sign*.021,Z*sign,pts,.038,FERROUS,7)
            for side in (-1.,1.):
                p=mid+X*side*1.87-UP*1.09
                m.dress(p,(.201,.221,.203),FERROUS,cut=.011,**AGED)
                stud(m,p-X*side*.099,-X*side,.048)
        for s in (-1.,1.):
            x=s*1.634
            m.rod((x,.207,.0),(x,.207,dz),.079,COPPER_GREEN,14,.078,**AGED)
            m.rod((x,.092,.0),(x,.092,dz),.031,ALLOY,10,**GILT)
            for z in np.linspace(.0,dz,9):
                p=np.array((x,.207,z))
                m.torus(p,.091,.021,ALLOY,FACE,17,6,**GILT)
                m.rod(p-UP*.237,p,.037,FERROUS,9,**AGED)
        # A wet, slightly sunken centre strip framed by small rolled edges.
        for j,z in enumerate(np.linspace(.183,dz-.183,17)):
            m.dress((.0,-.021,z),(.819,.042,dz*.053),'494243',cut=.012,mat=8,rough=.363)
            for s in (-1.,1.):
                m.dress((.419*s,.001,z),(.033,.025,dz*.056),COPPER_GREEN,cut=.008,**AGED)
                if not j%4:stud(m,(s*.359,.006,z),UP,.027)
        for j in (1,3):
            mid=UP*1.35+Z*dz*j*.25
            for sign in (-1.,1.):
                a=rz(sign*1.417)@UP
                p=mid+a*2.126
                m.rod(p-a*.131,p+a*.087,.109,OBSIDIAN,18,.136,**AGED)
                m.rod(p-a*.136,p-a*.126,.071,'c28e48',18,.081,mat=3,glow=.803)
                m.torus(p-a*.144,.08,.017,ALLOY,ry(PI*.5)@FACE,18,6,**GILT)
    for i,(x,y,z) in enumerate(g.JET_SITES):
        side=1. if x>0. else -1.
        m.at((side*9.416,y+.72,z),.5*PI*side)
        for depth,r in ((.0,.387),(.08,.477),(.311,.486)):
            m.torus(Z*depth,r,.031,ALLOY,FACE,n=32,k=6,**GILT)
        studs(m,-Z*.013,-Z,[rz(k*PI/5.)@UP*.357 for k in range(10)],.033,FERROUS)
        for s in (-1.,1.):
            for t in (-1.,1.):
                m.rod((s*.19,t*.187,-.026),(s*.059,t*.055,-.026),.024,FERROUS,8,**AGED)
    # Double-bearing yoke surrounding the bell at the last landing.
    m.at((.0,-30.04,-36.77))
    m.rod(-X*1.543,X*1.543,.061,FERROUS,19,**AGED)
    for s in (-1.,1.):
        for y in (-2.36,-2.16,-.316,.0,.327):
            m.dress((1.364*s,y,.0),(.352,.103,.344),COPPER_GREEN,cut=.019,**AGED)
            stud(m,(1.364*s,y,.173),Z,.032)
        m.torus((1.364*s,.0,.143),.137,.031,ALLOY,FACE,n=21,k=6,**GILT)
        m.rod((1.28*s,-.099,.0),(.746*s,.51,.0),.056,COPPER_GREEN,11,**AGED)
        # The mechanism swings at the upper pivot, the ball hangs freely.
        m.rod((s*.277,.0,-.04),(s*.277,.506,-.04),.049,FERROUS,11,**AGED)
    m.at()
    m.chunk=0


def machined_bells(m,group,x,y,z,size):
    from minster import king_bell,pendulum
    m.at(joint=group)
    r=.94 if group==125 else size*.817
    king_bell(m,x,y,z,r,loose=group==125)
    if group==125:
        m.at(scale=r,joint=634)
        pendulum(m)
    m.at()


def seal_device(m,tide):
    # A shared dial. The silhouette is the key even with no colour cue.
    tone='b0c5bc' if tide else 'c89b55'
    accent='8fdcde' if tide else 'f6af46'
    p=np.array((.0,1.837,.192))
    for s in (-1.,1.):
        x=s*.762
        m.dress((x,.091,.241),(.371,.292,.431),PAVING,cut=.039,weather=.29,mat=2)
        with socket(m,(x,.211,.241)):
            m.profile([(-.017,.146),(.11,.143),(.14,.098),(.27,.073),(.783,.052),(1.25,.061),
                       (1.391,.097),(1.482,.069),(1.618,.103)],COPPER_GREEN,15,**AGED)
            for y,r in ((.11,.132),(.219,.089),(1.368,.088),(1.591,.112)):
                m.torus(UP*y,r,.017,ALLOY,n=16,k=6,**GILT)
        m.rod(p+X*s*.659,p+X*s*1.097,.083,FERROUS,16,**AGED)
        for t in (-1.,1.):stud(m,p+X*s*.766+Z*t*.103,Z*t,.043,tone)
    for r,b in ((1.074,.038),(.987,.021),(.742,.038),(.69,.011)):
        m.torus(p,r,b,tone if b>.025 else COPPER_GREEN,FACE,72,8,**GILT)
    for k in range(24):
        a=rz(k*TAU/24.)
        v=a@UP
        u=a@X
        long=k%3==0
        m.dress(p+v*(.897 if long else .986),
                (.041,.347 if long else .146,.065),FERROUS,a,cut=.008,**AGED)
        for s in (-1.,1.):
            stud(m,p+v*1.069+Z*s*.031,Z*s,.032 if long else .017,ALLOY,7)
        if long:
            m.path([p+v*.766-u*.198,p+v*.853-u*.061,p+v*.977,p+v*.853+u*.061,p+v*.766+u*.198],
                   [.011,.017,.034,.017,.011],tone,6,**GILT)
    # A small ring in a sprung fork protects the suspended core.
    m.torus(p,.226,.032,tone,FACE,33,8,**GILT)
    for a in (.0,PI):
        v=rz(a)@X
        m.rod(p+v*.158,p+v*.761,.024,COPPER_GREEN,11,**AGED)
        m.rod(p+v*.226,p+v*.296,.043,tone,13,**GILT)
    m.ball(p,(.173,.183,.094),accent,24,mat=3,glow=2.06)
    if tide:
        # An open crescent, thick on the dark side; the inner arc is offset.
        angle=np.linspace(-2.239,2.239,49)
        widths=.012+.119*np.maximum(.0,np.cos(angle*.702))**1.11
        arc=p+.078*Z+np.stack([-.474*np.cos(angle),.494*np.sin(angle),angle*.0],1)
        m.path(arc,widths,tone,13,**GILT)
        m.path(arc-Z*.071+X*.046,widths*.37,COPPER_GREEN,8,**AGED)
        for j in (0,1,2):
            line=p+Z*.127+np.stack([np.linspace(.281,.571,13),
                .139*j-.141+.023*np.sin(np.linspace(.0,TAU,13)),np.zeros(13)],1)
            m.path(line,.016,tone,6,**GILT)
    else:
        for k in range(12):
            a=rz(k*TAU/12.)
            v=a@UP
            u=a@X
            length=.462 if k%2 else .341
            pierced_leaf(m,p+v*.222,v*length,u*.084,-.091*Z,tone,True,True)
    # The indicator is on a moving ring, distinct from the axle bearings.
    m.torus(p-Z*.032,.692,.009,accent,FACE,54,6,mat=3,glow=1.351)


def iris(m,tide):
    tone='85c7ce' if tide else 'eba150'
    for k in range(8):
        a=rz(k*PI*.25)
        v=a@UP;u=a@X
        p=v*.856
        m.path([p-u*.069,p+v*.11,p+u*.069,p-v*.11,p-u*.069],.014,BRASS,6,**GILT)
        if k%2==0:
            m.ball(p,(.052,.052,.031),tone,11,mat=3,glow=2.92)
    m.torus((.0,.0,.0),.849,.012,ALLOY,FACE,56,6,**GILT)


def royal_door(m,width,height,final):
    count=17 if final else 13
    step=width/count
    # Double-sided oak staves; running iron responds to light independently.
    for j in range(count):
        x=(j-(count-1)*.5)*step
        oak=('644333','493127','593c2b','684832')[j%4]
        m.dress((x,.5*height,.0),(step-.006,height,.269),oak,cut=.018,
                tile=2.193,weather=.116,**WOOD)
        for side in (-1.,1.):
            z=.164*side
            m.dress((x,.5*height,z),(.086,height,.076),FERROUS,cut=.011,**AGED)
            studs(m,(x,.0,z+.042*side),Z*side,
                  [(.0,height*v,.0) for v in (.067,.231,.413,.651,.769,.948)],.024,ALLOY)
    for side in (-1.,1.):
        for x in (-1.,1.):
            m.dress((x*(width*.5-.116),height*.5,side*.193),(.191,height,.131),
                    COPPER_GREEN,cut=.019,**AGED)
        for j in range(5):
            y=height*(.5+j)/5.
            z=side*.236
            m.dress((.0,y,z),(width,.171,.117),COPPER_GREEN,cut=.021,**AGED)
            m.dress((.0,y+.047,z+.058*side),(width,.024,.021),ALLOY,cut=.005,**GILT)
            studs(m,(.0,y-.017,z+.064*side),Z*side,
                  [((k-(count-1)*.5)*step,.0,.0) for k in range(count)],.036)
            for k in (-1.,1.):
                p=np.array([k*(width*.5-.27),y,z+side*.049])
                m.dress(p,(.486,.497,.064),FERROUS,rz(.785),cut=.014,**AGED)
                m.torus(p+Z*side*.044,.18,.033,ALLOY,FACE,21,6,**GILT)
                stud(m,p+Z*side*.073,Z*side,.091,BRASS,8)
        # Chased ring over a solid backing. One half carries the relief of
        # the sun seal, the other carries the offsets of the tide crescent.
        with socket(m,(.0,height*.517,.306*side),ry(.0 if side<.0 else PI),1.122 if final else .954):
            m.rod((.0,.0,.027),(.0,.0,-.064),1.22,FERROUS,57,1.184,**AGED)
            for r,w in ((.923,.039),(1.002,.014),(1.157,.024),(1.217,.044)):
                m.torus((.0,.0,-.079),r,w,BRASS,FACE,64,8,**GILT)
            for j in range(36):
                v=rz(TAU*j/36.)@UP
                m.rod(v*(.898 if j%3==0 else .994)-Z*.083,v*1.143-Z*.083,
                      .023 if j%3==0 else .014,ALLOY,6,.011,**GILT)
            p=-Z*.118
            for j in range(11):
                a=rz(PI*j/10.)
                v=a@UP
                m.rod(p+v*.313,p+v*(.869 if j%2 else .656),.071,BRASS,8,.013,**GILT)
            t=np.linspace(-2.38,2.38,43)
            arc=p+np.stack((.612*np.cos(t)+.131,.706*np.sin(t),.0*t),1)
            m.path(arc,.037+.112*np.cos(.656*t),ALLOY,11,**GILT)
            m.torus(p,.334,.043,BRASS,FACE,37,8,**GILT)
            m.rod(p,p-Z*.072,.261,COPPER_GREEN,24,.214,**AGED)
            stud(m,p-Z*.089,-Z,.132,BRASS,12)
        for s in (-1.,1.):
            q=np.array((s*width*.246,1.43,side*.319))
            m.dress(q,(.519,.717,.083),FERROUS,cut=.06,**AGED)
            stud(m,q+Z*side*.056,Z*side,.127,ALLOY)
            m.torus(q-UP*.19+Z*side*.16,.237,.043,BRASS,FACE,33,9,**GILT)
            m.rod(q,q+Z*side*.233,.069,COPPER_GREEN,14,**AGED)


def crossroad_winch(m,point):
    """Player faces the small crank from the north. A second shaft winds
    the bridge cable into a stone-lined conduit under the path."""
    m.at(point)
    plinth(m,1.496,.978,.691,-.015)
    for side in (-1.,1.):
        z=side*.221
        m.dress((-.079,.911,z),(1.094,.441,.146),DARK_WOOD,cut=.032,weather=.198,**WOOD)
        m.dress((-.127,1.142,z),(1.22,.132,.17),FERROUS,cut=.013,**AGED)
        for x in (.0,-.611):
            a=np.array([x,1.14,z])
            m.dress(a,(.296,.299,.199),COPPER_GREEN,cut=.039,**AGED)
            m.torus(a+side*Z*.099,.113,.024,ALLOY,FACE,25,7,**GILT)
            studs(m,a+side*Z*.102,side*Z,[rz((j+.5)*PI*.5)@UP*.153 for j in range(4)],.019)
    m.dress((-.821,.355,.008),(.359,.737,.427),SHALE,cut=.036,weather=.27,mat=2)
    m.torus((-.791,.725,.014),.109,.024,COPPER_GREEN,n=25,k=8,**AGED)
    braid(m,[(-.79,.671,.014),(-.786,1.056,.003),(-.768,1.183,-.039)],.027,.17,3)
    m.lamp((.136,1.361,.867),14.,4.8)
    m.at(joint=52)
    wheel(m,.459,7,BRASS,True,back=1.)
    cog(m,-Z*.141,.43,.074,24,FERROUS,8,.771)
    with socket(m,-Z*.514):axle(m,1.032,.081)
    # Sealed drum sits on the south side, clear of the gripping hand.
    with socket(m,-Z*.912):
        cog(m,(.0,.0,.0),.372,.084,21,COPPER_GREEN,7,.763)
        m.rod(-Z*.024,-Z*.142,.129,ALLOY,18,.093,**GILT)
    m.at(joint=618)
    cog(m,Z*.397,.212,.068,12,ALLOY,4,.66)
    axle(m,.946,.071)
    winding(m,.221,.134)
    stud(m,Z*.476,Z,.062)


def bridge_leaf(m,w,reach):
    """One moving leaf. The tread remains flush with the collision plane."""
    count=23
    step=reach/count
    rng=np.random.default_rng(1902)
    for x in (-.742,-.321,.321,.742):
        m.dress((x*w,-.314,reach*.5),(.292,.341,reach-.022),DARK_WOOD,cut=.032,weather=.213,**WOOD)
    for z in (.274,reach*.33,reach*.67,reach-.274):
        m.dress((.0,-.517,z),(w*1.907,.123,.23),COPPER_GREEN,cut=.022,**AGED)
        studs(m,(.0,-.589,z),-UP,[(x*w,.0,.0) for x in (-.742,-.321,.321,.742)],.033)
    widths=rng.uniform(.0,.061,count)
    planks=[(.0,-.119,(j+.5)*step) for j in range(count)]
    dims=[(2.*w-.028-k,.223,step-.017) for k in widths]
    m.dress(planks,dims,rgb('886644')*rng.uniform(.668,1.017,(count,1)),cut=.023,weather=.26,tile=2.225,**WOOD)
    m.rod(-X*(w+.24),X*(w+.24),.099,FERROUS,19,**AGED)
    for s in (-1.,1.):
        with socket(m,X*(w+.113)*s,ry(s*PI*.5)):
            cog(m,(.0,.0,.0),.579,.148,34,FERROUS,8,.827)
            m.rod(Z*.069,Z*.191,.184,COPPER_GREEN,26,.132,**AGED)
            m.torus(Z*.151,.169,.026,ALLOY,FACE,23,7,**GILT)
            stud(m,Z*.19,Z,.083,BRASS,8)
        x=s*w*.749
        m.dress((x,-.009,reach*.5),(.127,.062,reach-.028),FERROUS,cut=.013,**AGED)
        studs(m,(x,.027,.0),UP,[(.0,.0,p[2]) for p in planks],.031)
        studs(m,(s*w*.323,-.004,.0),UP,[(.0,.0,p[2]) for p in planks],.027,'8c7352')
        x=s*(w-.078)
        m.dress((x,-.206,reach*.5),(.117,.436,reach),FERROUS,cut=.027,**AGED)
        studs(m,(x+s*.069,-.126,.0),s*X,[(.0,.0,p[2]) for p in planks],.034)
        for i in range(5):
            z=.397+(reach-.794)*i*.25
            m.dress((x,.313,z),(.164,1.193,.172),DARK_WOOD,cut=.021,weather=.211,**WOOD)
            for y in (-.161,.114,.769):
                m.dress((x,y,z),(.193,.123,.203),COPPER_GREEN,cut=.014,**AGED)
                stud(m,(x-.096*s,y,z),-X*s,.033)
            m.rod((x,.913,z),(x,.979,z),.122,ALLOY,9,.071,**GILT)
            if i>0:
                seg=(reach-.794)*.25
                strand=[[x,.536-.114*math.sin(PI*t),z-t*seg] for t in np.linspace(.0,1.,8)]
                braid(m,strand,.027,.237,2)
        m.rod((x,.783,.239),(x,.783,reach-.233),.057,'8e714e',11,**WOOD)
        for z in (.229,reach-.228):m.ball((x,.783,z),(.068,.068,.069),ALLOY,11,**GILT)


# Four clapper pivots for the four highland bridge hazards.
def span_bell(m,j):
    from minster import king_bell,pendulum
    m.dress((.0,5.14,.0),(.825,.716,.484),FERROUS,cut=.051,**AGED)
    m.rod((.0,4.95,-.551),(.0,4.95,.551),.087,COPPER_GREEN,16,**AGED)
    for s in (-1.,1.):
        q=np.array([.0,4.95,s*.299])
        m.torus(q,.241,.049,ALLOY,FACE,27,8,**GILT)
        m.torus(q,.17,.021,COPPER_GREEN,FACE,25,6,**AGED)
        for x in (-1.,1.):
            p=np.array((x*.732,5.252,s*.247))
            m.dress(p,(.204,.582,.093),COPPER_GREEN,cut=.017,**AGED)
            studs(m,p+s*Z*.041,s*Z,[(.0,a,.0) for a in (-.181,.0,.18)],.032)
    m.at(joint=36+j)
    m.rod(UP*.086,UP*-3.664,.066,FERROUS,14,**AGED)
    for side in (-1.,1.):
        p=Z*side*.411
        m.rod(p-Z*.082,p+Z*.082,.193,COPPER_GREEN,19,**AGED)
        m.torus(p+Z*.081*side,.167,.031,BRASS,FACE,23,7,**GILT)
        stud(m,p+Z*.109*side,Z*side,.102)
        m.rod(p,p-UP*.332,.062,FERROUS,11,**AGED)
        braid(m,[p-UP*.309,p*.338-UP*1.31,p*.261-UP*2.891,
                 X*side*.111-UP*3.582],.034,.285,3,steel=True)
    for h,r in ((.851,.202),(1.373,.166),(2.32,.158),(2.875,.159),(3.522,.187)):
        p=-UP*h
        m.rod(p-UP*.061,p+UP*.058,r,FERROUS,19,**AGED)
        m.torus(p,r,.021,BRASS,n=22,k=6,**GILT)
    king_bell(m,.0,-4.68,.0,.59,loose=True)
    m.at(scale=.59,joint=(619,637,638,639)[j])
    pendulum(m)

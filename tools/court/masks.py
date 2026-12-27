"""Four armourers, four orders. All pierced forms remain hollow in a turntable."""
from regalia import *
from smoke import breathe,cloud

def wanderer(a):
    m=a.m
    a.focus(2)
    # Recurved sallet with a deep articulated tail. Give the front a shallow
    # brow and cut a continuous, authentic sight slot through the outer visor.
    def sallet(p,j,t):
        p[:,2]-=(.087-.012*min(7,j))*np.maximum(.0,-np.cos(t))**3.5
        p[:,1]+=.041*np.cos(t)*(1.-j*.116)
        p[:,1]+=.011*np.maximum(.0,-np.cos(t))**2
        return p
    m.profile([(-.013,.101,.117),(.049,.108,.116),(.139,.111,.119),(.224,.099,.115),
               (.268,.079,.088),(.294,.034,.04)],'201e1c',36,mat=26,rough=.937)
    # The ribbed dome returns well down the neck on its back half.
    rows=[(.137,.135,.153),(.146,.137,.158),(.164,.133,.154),(.186,.129,.151),
          (.231,.111,.131),(.269,.082,.11),(.297,.041,.054),(.307,.004,.007)]
    m.profile(rows,a.c,64,warp=sallet,tile=.64,**PLATE)
    for h,w,d,j in ((.139,.137,.162,0),(.159,.136,.157,2),(.172,.136,.157,2)):
        t=np.linspace(0.,TAU,71)
        p=np.stack([w*np.sin(t),np.full_like(t,h),d*np.cos(t)],1)
        a.rib(sallet(p,j,t),.0043,a.g if j else PALE)
    t=np.linspace(-1.,1.,19)
    line=np.stack([0.*t,.206+.121*np.cos(t*1.814)+.037*t,.188*t],1)
    a.rib(line,np.linspace(.012,.009,len(t)),a.g,7)
    for s in (-1.,1.):
        a.rib([(.012*s,.14,-.227),(.031*s,.241,-.145),(.016*s,.307,-.066),
               (.006*s,.32,.041),(.011*s,.261,.13),(.012*s,.208,.162)],
              [.003,.006,.009,.006,.004,.006],a.g,n=6,steps=28)
        for k in range(6):
            theta=s*(.379+k*.419)
            line=[]
            for j,(y,w,d) in enumerate(rows[2:]):
                t0=theta*(1.-.011*j)+.114*math.sin(.825*j)
                p=np.array([[w*math.sin(t0),y,d*math.cos(t0)]])
                q=sallet(p,j+2,np.array([t0]))[0]+circle(t0)*.003
                line.append(q)
            a.rib(line,[.005,.005,.004,.003,.003,.001],SALT if k%2==0 else a.g,n=4,steps=16)
            a.pin(np.asarray(line[0])+circle(theta)*.003,.0056)
        # Two articulated neck plates, with intentional overlap.
        for k in range(2):
            t=np.linspace(1.054,PI+.037,24)[None,:]
            h=np.linspace(0.,1.,5)[:,None]
            w=.131+.014*k-.016*h
            x=w*s*np.sin(t)
            y=.018+.041*k+.051*h+.061*np.cos(t)
            z=(.171+.036*k)*np.cos(t)-.013+.027*h
            plate=np.stack((x,y,z),2)
            m.sheet(plate,a.d if k==0 else a.c,(.397,.127),**PLATE)
            a.rib(plate[0],.0047)
            for j in range(1,24,5):a.pin(plate[1,j],.0052)
        # Bascinet vent slots are cut through two metal skins. An inner,
        # darker lining only shows behind the slit.
        x=np.linspace(0.,1.,37)[None,:]
        y=np.linspace(0.,1.,14)[:,None]
        side=.131*np.sin(x*1.545)*(.778+.22*y)
        lift=.013+.099*y+.053*x*x+.014*x-.022*(1.-x)**3
        jaw=.011+.133*np.cos(x*1.42)+(.019+.046*y)*(1.-x)**2+.013*np.sin(PI*y)
        p=np.stack((s*side,lift,jaw),2)
        f=lattice(37,14)
        # Per-cell, so both triangles are consistently removed.
        v,u=np.divmod(f[::2,0],37)
        gap=((u%4<=1)&(u>=4)&(u<29)&(v>3)&(v<10))
        n,t=grid_normal(p)
        if n[5,9,2]<0:n=-n
        uv=np.stack(np.broadcast_arrays(x*.334,y*.182),2)
        m.add(p,f[~gap.repeat(2)],n,uv,a.c,t,**PLATE)
        m.sheet(p-n*.009,TAR,(.31,.14),mat=26,rough=.913)
        for k in (0,2,13):a.rib(p[k],.0041,a.g if k!=2 else a.d,n=5)
        for k in range(4,29,4):
            for j in (k,k+2):m.sheet(np.stack([p[4:11,j],p[4:11,j]-n[4:11,j]*.009]),a.d,(.106,.026),**PLATE)
            a.pin(p[2,k+1],.0035)
        a.rib([(0.,.118,.211),(.034*s,.125,.186),(.092*s,.139,.127),(.139*s,.141,.004)],
              [.007,.006,.005,.011],a.g,steps=15)
        a.rib([(.006*s,.171,.17),(.027*s,.153,.188),(.081*s,.159,.132),(.134*s,.164,.021)],
              [.009,.013,.008,.009],a.d,steps=16)
        a.rib([(.007*s,.184,.169),(.037*s,.176,.158),(.094*s,.177,.116),(.13*s,.165,.041)],
              .0062,a.g,steps=13)
        m.rod((s*.103,.137,.012),(s*.151,.137,.012),.051,a.d,18,.041,**PLATE)
        a.mark((s*.149,.137,.012),.042,ry(s*PI*.5),7)
        # Sweep a set of quill-shaped flutes around the hinge.
        for j in range(5):
            u=np.array((s*.129,.122+.009*j,-.011))
            a.leaf(u,np.array((-.062*s,.065+.028*j,-.165+.024*j)),
                   UP*(.027-.001*j)-Z*.005,a.g if j%2==0 else STEEL,.971,bend=s*X)
    a.rib([(0.,.005,.167),(0.,.079,.21),(0.,.129,.216),(0.,.171,.181),
           (0.,.225,.163)],[.007,.009,.006,.009,.006],a.g,n=6,steps=18)
    # Dark, fraying horsehair crest, tied below a bronze socket. A few pale
    # guard hairs escape from the mass, with a slightly stronger wind response.
    m.rod((.0,.276,-.042),(.0,.351,-.063),.033,a.g,12,.024,**BRASS)
    m.at(joint=615,mat=112)
    for k in range(107):
        rng=a.rng
        start=np.array([rng.normal()*.009,.332,-.053+rng.normal()*.009])
        v=rng.uniform(.68,1.27)
        swing=rng.normal()*.047
        u=np.linspace(.0,1.,11)[:,None]
        p=start+np.hstack([swing*u+.018*u*np.sin(6.*u+.41*k),v*(.316*u-.397*u**1.96),
                             -v*(.045*u+.343*u**1.312)])
        across=unit(np.cross(np.gradient(p,axis=0),X if k%2 else Z))
        r=rng.uniform(.0021,.009)*(.41+.7*np.sin(PI*u))*(1.-u*.824)
        q=np.stack([p-r*across,p+.002*UP,p+r*across],1)
        dy=rgb(('552822','7e3b27','421d1e','782420','b48d61' if k%13==0 else '62352d')[k%5])
        tint=dy*(.717+.471*u+.13*np.sin(5.*u))
        gust=np.stack([.871*u[:,0]**1.7,.674*u[:,0]+k*.0007],1)
        m.sheet(q,np.repeat(tint,3,axis=0),(1.,1.),mat=112,rough=.683,depth=.29,at3=np.repeat(gust,3,axis=0))

def regent(a):
    # A blind court effigy, elongated with six folds over the eyes.
    # Its broken crown grows upward from the nape and returns behind the veil.
    m=a.m
    a.focus(2)
    def veil(p,k,t):
        p[:,1]+=np.minimum(.0,np.cos(t))*.099*(1.-k*.139)+.018*np.sin(9.*t+.27*k)
        p[:,2]+=.027*np.sin(9.*t-.358*k)
        p[:,0]+=.014*np.sin(12.*t+.377*k)
        return p
    m.profile([(-.164,.244,.251),(-.138,.223,.236),(-.031,.198,.194),(.063,.151,.161),
        (.176,.137,.166),(.231,.129,.151),(.281,.089,.109),(.307,.011,.022)],
        '313332',83,warp=veil,mat=24,rough=.928)
    t=np.linspace(-1.,1.,39)[None,:]
    f=np.linspace(.0,1.,23)[:,None]
    x=(.041+.119*np.sin(PI*f*.729)**.695)*np.sin(t*1.289)
    y=-.076+.333*f+.167*abs(t)**2*(1.-f)
    z=.086+.173*(1.-abs(t)**1.416)*(.924+.124*np.cos(f*PI))+.018*np.cos(3.*PI*f)
    z+=.033*np.exp(-(f-.45)**2*17.)*np.maximum(.0,np.cos(3.9*t))**6
    p=np.stack((x,y,z),2)
    m.sheet(p,'b28853',(.616,.677),**BRASS)
    for j in (0,5,9,17,19,21,30,34,38):
        a.rib(p[:,j]+Z*.004,.0067,PALE if j%2 else a.g)
    for k in range(5):
        u=.119+.028*k
        line=np.column_stack((np.linspace(-.151,.151,33),np.full(33,u),np.zeros(33)))
        line[:,1]+=.034*np.cos(16.*line[:,0]+k*.511)
        line[:,2]=.278-.153*(abs(line[:,0])/.151)**1.72
        a.rib(line,.017 if k%2 else .013,DUSK if k%2 else a.d,n=8,**WAX)
        a.rib(line+.012*UP+Z*.012,.0038,a.g,n=5)
    for s in (-1.,1.):
        a.rib([(.019*s,.148,.291),(.051*s,.164,.276),(.102*s,.171,.22)],.005,
              'a7ffe3',mat=3,glow=3.98)
        a.chain([(.118*s,.154,.189),(.164*s,.022,.193),(.238*s,-.096,.107)],.012,.0037)
    m.profile([(.239,.159,.188),(.276,.178,.192),(.326,.194,.203),(.353,.207,.217)],a.d,47,**PLATE)
    for y,w in ((.245,.172),(.263,.179),(.321,.202),(.359,.217)):a.flute(y,w,w+.017,.009)
    # Damaged, asymmetric fleurons and repousse branches.
    for k in range(16):
        theta=TAU*k/16.
        v=circle(theta)
        u=stem(theta)
        h=(.301 if k%2==0 else .154)*(.31 if k in (1,9,10,15) else 1.)
        base=v*.213+UP*.335
        a.leaf(base,v*.079+UP*h,u*.057,a.g,-.17,v,True)
        a.rib([base,base+UP*h*.59+v*.084,base+UP*h+v*.081],[.017,.014,.002],PALE,steps=12)
        a.pin(base+v*.012+UP*.052,.018,IRIS)
    for s in (-1.,1.):
        knots=np.array([(.09,.126,-.063),(.241,.211,-.127),(.353,.391,-.167),(.512,.492,-.166),
                       (.641,.673,-.141),(.625,.839,-.169),(.591,.924,-.147)])
        knots*=np.array([s,1.,1.])
        if s<0:knots[-2:,1]-=.081
        axis=path_lerp(knots,41)
        r=np.interp(np.linspace(.0,1.,41),np.linspace(.0,1.,7),[.078,.092,.071,.051,.023,.014,.002])
        a.rib(axis,r,'997959',11,**BRASS)
        for j in range(1,9):
            t=j*TAU/9
            q=axis+np.outer(r*.937,[.823*math.sin(t),-.569*math.sin(t),math.cos(t)])
            a.rib(q,r*.149,PALE if j%2==0 else a.g,n=4)
        for j,k in enumerate((7,13,19,24,29)):
            p=axis[k]
            frond=np.array([p,p+[-s*.014,.079,.019],p+[-s*.103,.17,.05],p+[-s*.116,.263,.002]])
            a.rib(frond,[.044,.031,.016,.001],PALE if j%2 else a.g,8,steps=11)
            if j in (0,3):
                o=frond[2]
                a.rib([o,o+[.061*s,.054,.012],o+[.084*s,.127,.031]],[.019,.012,.001],a.g,steps=7)
        a.chain([axis[13],axis[13]+[s*.131,-.12,.0],axis[24]],.019,.006)
    for j in range(2):a.disk((0.,.289,-.238),Z,.517+.037*j,.0095,a.g,n=64)
    for j in range(19):
        p=rz(j*TAU/19.)
        center=p@UP*.529+UP*.289-Z*.238
        a.rib([center,center+p@UP*(.147 if j%2 else .091)],[.016,.001],a.g)

def foundry(a):
    # A firebox rather than a bucket helmet. Behind the cast grille is a
    # recessed chamber. Steam pipes lead back to its counterweight pack.
    m=a.m
    a.focus(2)
    m.profile([(-.096,.191,.183),(.068,.171,.202),(.172,.152,.174),(.292,.129,.157),
               (.375,.057,.062),(.383,.003,.003)],a.d,26,**PLATE)
    m.profile([(.023,.191,.205),(.052,.188,.213),(.082,.161,.192),(.177,.148,.186)],
              'f87323',36,mat=114,glow=7.17)
    steps=24
    for j in range(steps):
        t=j*TAU/steps
        p=circle(t)
        w=.196
        o=p*w+UP*.022
        a.rib([o+.017*p,o+.026*p+UP*.039,o+.016*p+UP*.118,o-p*.025+UP*.193],
              [.024,.019,.016,.026],a.d if j%3 else a.g,7)
        a.pin(o+p*.032+.041*UP,.009)
    for h,w in ((-.053,.211),(.027,.228),(.219,.189),(.274,.169),(.32,.144)):
        a.flute(h,w,w+.011,.028,a.g if h!=.219 else COLD)
    # A half-open cast lid with a warm coal slit.
    m.profile([(.207,.184,.21),(.223,.176,.206),(.254,.199,.23),(.283,.163,.179),
               (.341,.139,.156),(.361,.121,.134),(.374,.086,.106),(.39,.021,.024)],a.c,16,**PLATE)
    m.torus((.0,.369,.0),.115,.007,EMBER,I,21,5,mat=3,glow=3.14)
    a.rib([(.0,.224,.221),(.0,.269,.252),(.0,.351,.149),(.0,.407,.031),(.0,.401,-.074)],
          [.026,.033,.023,.037,.016],a.g,n=9,steps=13)
    for s in (-1.,1.):
        a.disk((.183*s,.164,-.022),X,.102,.027,a.g,n=23)
        for j in range(6):
            p=np.array([.199*s,.164,-.022])+rx(TAU*j/6.)@Z*.103
            a.pin(p,.016)
        a.rib([(.167*s,.21,-.021),(.231*s,.244,-.082),(.269*s,.138,-.173),(.176*s,-.029,-.271)],
              [.043,.051,.049,.042],DARK,n=12,steps=18,**PLATE)
    a.focus(1)
    m.rod((.0,.218,-.143),(.0,.218,-.493),.307,DARK,18,.271,**PLATE)
    m.rod((.0,.218,-.377),(.0,.218,-.526),.224,EMBER,21,None,mat=114,glow=7.12)
    for i in range(13):
        q=rz(TAU*i/13)@UP
        p=q*.209+UP*.218-Z*.532
        m.rod(p,p-q*.164,.022,a.d,7,**PLATE)
        a.pin(p,.027)
    a.disk((.0,.218,-.535),Z,.233,.031)
    for s in (-1.,1.):
        p=np.array([s*.242,.033,-.31])
        tubes=2 if s>0 else 3
        for j in range(tubes):
            o=p+Z*.083*j+s*X*j*.051
            h=.531+.187*j+.061*s
            curve=path_lerp([o,o+UP*.217,o+UP*h*.81-Z*(.172+.044*j),o+UP*h-Z*.286+X*.061*s],19)
            a.rib(curve,.077-.011*j,a.d,11,**PLATE)
            for k in (4,10,16,18):
                axis=unit(curve[k]-curve[k-1])
                a.disk(curve[k],axis,.078-.011*j,.011,a.g,n=13)
            m.rod(curve[-1]-axis*.038,curve[-1]-axis*.023,.066-.012*j,EMBER,12,mat=114,glow=5.79)
            breathe(m,curve[-1],.062,.91,712+j+int(s)*7)
    # Copper hoops riveted into a scorched smith's apron.
    a.focus(0)
    t=np.linspace(.0,1.,21)[:,None]
    u=np.linspace(-1.,1.,41)[None,:]
    p=np.stack((u*(.184+.067*t),.252-.881*t-.041*np.sin(5.*u)*t*t,
                .331+.022*np.sin(t*7.61+u*12.)-.078*u**2+.021*t),axis=2)
    m.sheet(p,'572f1d',(.643,1.14),**LEATHER)
    for k in (1,39):
        a.rib(p[:,k]+Z*.013,.016,CLAY,**LEATHER)
        for j in range(0,20,2):a.pin(p[j,k]+Z*.029,.012)
    for j in (5,8,16):
        a.rib(p[j]+Z*.023,.021,TAR,n=6,**LEATHER)
        for k in range(0,41,6):a.pin(p[j,k]+Z*.043,.009)

def devourer(a):
    # Charred solar mask. The silhouette is a hollow aureole and a long
    # downward crescent at the jaw, asymmetrically broken at the left temple.
    m=a.m
    a.focus(2)
    m.profile([(-.084,.117,.143),(.04,.148,.117),(.194,.136,.132),(.243,.082,.089),
        (.311,.03,.046),(.331,.002,.003)],'291b20',18,mat=19,depth=1.42)
    for k in range(3):
        a.disk((0.,.202,-.087-k*.071),Z,.41+.062*k,.026 if k==1 else .012,a.g if k!=2 else a.d,n=43)
    for j in range(41):
        ang=TAU*j/41
        mat=rz(ang)
        v=mat@UP
        side=mat@X
        r=(.321 if j%4==0 else .149 if j%3==0 else .082)*a.rng.uniform(.61,1.38)
        p=np.array([0.,.202,-.173])+v*.433
        if p[1]<.011:continue
        a.leaf(p,v*r+.177*Z,side*.047,a.g if j%2 else a.d,.317,Z,True,**PLATE)
        a.pin(p+Z*.071,.015,EMBER,mat=3,glow=3.441)
        if j%2==0:
            a.rib([p+Z*.056,p+v*r*.473+.117*Z,p+v*r*1.234+.181*Z],[.022,.016,.001],PALE,7)
        if j%6==0:
            a.disk(p+v*.048+.035*Z,Z,.064,.007,a.g,n=17)
    # A bright throat recessed in rough, asymmetrically cleft basalt.
    for k in range(2):
        a.disk((0.,.128,.141+.034*k),Z,.167-.041*k,.018,
               'ec611b' if not k else 'b03e0d',n=51,mat=3,glow=5.2)
    m.ball((0.,.127,.21),(.128,.119,.031),'ff5418',32,mat=114,glow=7.891)
    m.ball((0.,.127,.262),(.089,.087,.036),'252020',23,mat=19,depth=1.417)
    a.disk((0.,.127,.271),Z,.097,.007,'ff8c23',n=48,mat=3,glow=4.31)
    cloud(m,np.array([.0,.13,.271]),'e16820',.13,.44,31,4.39,543)
    for j in range(25):
        phi=j*TAU/25.
        v=rz(phi)@UP
        t=rz(phi)@X
        hand=np.array((0.,.13,.184))+v*.152
        h=a.rng.uniform(.069,.159) if j%3 else .181
        angle=math.sin(phi*2.)
        color=('615048','483d3f','443738','3c2d32')[j%4]
        q=hand+v*h-t*.031
        a.rib([hand-.044*Z,hand+.042*Z,(q+hand)*.5+Z*.031,q+.041*angle*Z],
              [.048,.036,.031,.003],color,6,mat=19,depth=1.51)
        a.rib([hand-.013*v+Z*.042,hand+.044*v+Z*.067,q+Z*.043],
              [.005,.003,.001],a.g,n=4,**BRASS)
        if j%2==0:
            a.rib([hand+Z*.017,hand-.017*v+Z*.07,hand-.063*v+.035*Z],
                  [.019,.016,.002],'c6a879',6,**BRASS)
    for s in (-1.,1.):
        for k in range(3):
            knots=np.asarray([(.173,.23,.0),(.228,.154,.111),(.209,.021,.21),(.161,-.147,.198),(.126,-.207,.271)])
            knots[:,0]*=s
            knots[:,1]+=.045*k
            knots[:,2]-=.071*k
            a.rib(knots,[.042,.051,.039,.016,.001],a.g if k==0 else '544240',7,steps=16,**BRASS)
        for j in range(3):
            x=s*(.354+.076*j)
            a.chain([(x,.102+.124*j,-.103),(x*.836,-.097,-.142),(.17*s,-.12-.091*j,.0)],
                    .022,.0057,a.g,n=7)
    a.focus(1)
    for i in range(24):
        t=i*TAU/24
        v=circle(t)
        p=UP*.334+v*.211
        delta=v*(.221+.043*math.sin(11*t))+UP*(.138+.091*math.sin(7.*t))
        if p[2]>.079:continue
        a.rib([p,p+delta*.71,p+delta+UP*.199],[.052,.071,.001],METEOR,7,mat=19,depth=1.28)
        a.rib([p+UP*.018,p+delta*.71+UP*.046,p+delta+UP*.169],[.006,.009,.001],EMBER,5,mat=3,glow=2.11)
    # A miniature serrated lunar cage around a second incandescent core.
    p=UP*.243+Z*.311
    for k in range(3):
        a.disk(p,rz(PI*.5*k)@rx(.411*k)@Z,.161+k*.017,.009,a.g,n=21)
    m.ball(p,(.099,)*3,'ed5416',24,mat=114,glow=5.31)
    cloud(m,p+Z*.043,'ff9b31',.152,.46,21,4.37,412)

"""Forged weapons. Their working edges, grips, bezels and sockets have depth."""
from regalia import *

def hilt(a,low,high,wide=.026,leather=True):
    m=a.m
    m.rod(UP*low,UP*high,wide,TAR if leather else '573b32',16,**(LEATHER if leather else PLATE))
    t=np.linspace(.0,1.,round((high-low)*390))
    phi=TAU*t*round((high-low)/.026)
    v=np.stack((np.sin(phi),0.*phi,np.cos(phi)),1)
    p=np.outer(low+t*(high-low),UP)+v*wide
    a.rib(p,.0031,'795335',n=4,**LEATHER)
    for j in (low,low+.017,.063,high-.031,high-.014):
        m.rod(UP*j,UP*(j+.016),wide+.006,a.g,16,**BRASS)
    a.disk((.0,low-.019,.0),Z,wide*1.26,.012,a.g,n=19)

def tongue(a,p,h,r,cols=('febe56','fa8122','cc4314','982605'),hot=4.41,seed=.0):
    from smoke import combustion
    combustion(a.m,p-UP*.017,r*1.512,h*1.442,int(seed)+913,heat=hot)

def pilgrim(a):
    a.focus(15)
    m=a.m
    hilt(a,-.214,.114,.023)
    a.mark([.0,-.236,.0],.046,spikes=7)
    a.pin([.0,-.236,.0],.039,a.d,**PLATE)
    for s in (-1.,1.):
        a.rib([[.0,.112,.0],[s*.063,.118,.0],[s*.137,.094,.0],[s*.231,.075,.0],
               [s*.269,.091,.0],[s*.248,.116,.0]],[.034,.023,.016,.012,.009,.004],steps=23)
        a.rib([[.0,.114,.0],[s*.071,.136,.0],[s*.186,.096,.0],[s*.263,.091,.0]],
              [.013,.008,.006,.004],SALT,7,steps=19)
        a.disk((s*.243,.094,.0),Z,.026,.0046,a.g,n=15)
        for j in range(4):
            x=.044+.031*j
            a.leaf(np.array([s*x,.104-.007*j,.014]),np.array([s*.08,.054-.006*j,.0]),
                   (.022-.002*j)*UP,bend=Z,c=a.g)
    a.mark([.0,.121,.017],.051,spikes=9)
    a.mark([.0,.121,-.017],.051,turn=ry(PI),spikes=9)
    # Ground steel has four bevels. A recessed central fuller runs out
    # before the tip and separates the spine from the long cutting edges.
    rows=np.array([[.11,.042],[.142,.045],[.191,.047],[.214,.057],[.256,.048],[.711,.041],
                   [1.029,.036],[1.125,.031],[1.212,.024],[1.322,.00027]])
    u=np.array([-1.,-.924,-.72,-.619,-.325,-.184,-.151,.0,.151,.184,.325,.619,.72,.924,1.])
    z=np.array([.0,.005,.009,.011,.016,.015,.009,.008,.009,.015,.016,.011,.009,.005,.0])
    y=rows[:,0]
    taper=np.minimum(1.,rows[:,1]/.033)
    for s in (-1.,1.):
        p=np.stack((np.outer(rows[:,1],u),np.outer(y,np.ones_like(u)),s*np.outer(taper,z)),2)
        n,t=grid_normal(p)
        if n[4,6,2]*s<0:n*=-1.
        tint=np.array([rgb('e2e5da') if abs(k)>=.924 else rgb('494545') if abs(k)<.182 else rgb(STEEL) for k in u])
        m.sheet(p,np.tile(tint,(len(rows),1)),(.194,2.743),normal=n,metal=.924,rough=.324,depth=.436,glow=.023)
        a.rib([[.0,.149,s*.012],[.0,.39,s*.012],[.0,.847,s*.011],[.0,1.101,s*.01]],
              [.0047,.003,.002,.0003],a.g,n=4)
        for v in (-1.,1.):
            for j in range(9):
                q=np.array((v*.013,.259+j*.041,s*.016))
                a.rib([q,q+UP*.023+X*v*.007,q+UP*.039],[.001,.002,.001],a.g,n=4)
    # The basket is open; charred rags are visible before ignition.
    a.focus(16)
    hilt(a,-.233,.36,.023)
    m.profile([(.314,.024),(.361,.037),(.394,.062),(.421,.064),(.438,.069)],a.d,22,**PLATE)
    m.profile([(.419,.054),(.541,.071),(.576,.062),(.582,.002)],'281a14',19,mat=7,rough=.929,depth=1.51)
    for j in range(9):
        v=circle(j*TAU/9.)
        a.rib([v*.046+UP*.371,v*.079+UP*.47,v*.087+UP*.526,v*.093+UP*.579,v*.072+UP*.621],
              [.013,.009,.007,.011,.002],a.g,6,steps=14)
        a.pin(v*.087+UP*.518,.009)
    for y,r in ((.316,.034),(.381,.055),(.417,.068),(.463,.077),(.536,.089),(.579,.09)):
        a.disk(UP*y,UP,r,.0065,n=21)
    a.focus(21,3)
    tongue(a,UP*.524,.314,.076,hot=4.23)
    from smoke import breathe
    breathe(m,UP*.681,.083,.73,63178)
    a.focus(22)
    m.profile([(-.094,.003),(-.089,.046),(-.064,.059),(-.014,.065),(.027,.054),
               (.051,.029),(.076,.026)],'5ab5ab',22,metal=.729,glow=1.34,rough=.184)
    m.rod(UP*.078,UP*.099,.03,SUEDE,12,**LEATHER)
    for j in range(6):
        v=circle(j*TAU/6.)
        a.rib([v*.039-UP*.094,v*.067-UP*.041,v*.063+UP*.011,v*.029+UP*.061],
              [.009,.006,.004,.009],steps=13)
    for y,r in ((-.089,.046),(.059,.033),(.077,.028)):a.disk(UP*y,UP,r,.0077)

def peal(a,p,r):
    m=a.m
    x,y,z=p
    def flutes(q,i,t):
        v=np.stack((np.sin(t),np.zeros_like(t),np.cos(t)),1)
        return q+v*np.maximum(0.,np.sin(t*12.))[:,None]**3*(.017*r)
    # Separate interior and exterior sections joined by a rolled mouth.
    profile=[(.115,.087),(.04,.314),(-.17,.473),(-.611,.572),(-1.03,.734),
             (-1.26,.949),(-1.317,1.),(-1.349,.944),(-1.27,.817),(-.96,.629),
             (-.46,.413),(-.219,.383),(-.046,.003)]
    m.profile([(y+r*t,r*rr) for t,rr in profile],a.g,51,x,z,tile=.918,warp=flutes,**BRASS)
    for h,rad in ((-.116,.455),(-.174,.492),(-.944,.694),(-1.181,.914),(-1.296,1.)):
        a.disk(p+UP*r*h,UP,r*rad,.049*r,SALT if h>-.214 else a.d,n=32)
    a.rib([p,p-UP*r*1.351],r*.074,a.d,**PLATE)
    a.pin(p-UP*r*1.362,r*.253,PALE)
    for j in range(12):
        v=circle(j*TAU/12)
        a.rib([p+r*(v*.473-.241*UP),p+r*(v*.614-.744*UP),p+r*(v*.734-.953*UP)],
              np.array([.058,.031,.055])*r,'654b36',5,steps=8)
        a.pin(p+r*(v*.714-.904*UP),r*.073,PALE)

def cantor(a):
    # Tide regent. The split head of office is a hanging bell supported
    # between the prongs of an open-winged halberd.
    a.focus(15)
    m=a.m
    hilt(a,-.472,.427,.03)
    m.profile([(.388,.039),(.445,.047),(.621,.032),(.741,.049),
               (.781,.084),(.814,.079),(.872,.043)],a.d,21,**PLATE)
    for y,r in ((.447,.046),(.542,.037),(.725,.051),(.793,.085),(-.411,.041)):
        a.disk(UP*y,UP,r,.0076)
    for s in (-1.,1.):
        # open crescent blades; the outside sharpened edge carries no patina.
        guide=np.asarray([(.025,.693),(.048,.847),(.197,.916),(.268,1.088),
              (.214,1.292),(.118,1.363),(.059,1.443),(.079,1.582)])
        q=path_lerp(guide,43)
        t=unit(np.gradient(q,axis=0))
        width=np.interp(np.linspace(0.,1.,len(q)),np.linspace(0.,1.,8),[.019,.047,.048,.089,.117,.061,.029,.001])
        d=np.stack((t[:,1],-t[:,0]),1)
        v=np.array([-1.,-.81,-.639,-.311,.0,.613,.871,.967,1.])
        thick=np.array([.0,.011,.016,.029,.034,.023,.011,.005,.0])
        p=q[:,None,:]+(width[:,None]*v)[...,None]*d[:,None,:]
        panel=np.zeros((len(p),len(v),3))
        panel[:,:,0]=s*p[:,:,0];panel[:,:,1]=p[:,:,1]
        for f in (-1.,1.):
            panel[:,:,2]=np.outer(np.minimum(1.,width/.05),thick)*f
            tint=np.tile([rgb(x) for x in (a.g,DARK,a.d,a.c,a.g,a.c,STEEL,PALE,'eaeee5')],(len(p),1))
            m.sheet(panel,tint,(.249,1.373),**PLATE)
            a.rib(panel[:,4],.008,a.g,n=5)
            for j in range(9,37,4):
                a.pin(panel[j,4]+Z*.009*f,.009,QUARTZ)
        a.rib([[.0,.792,.0],[s*.158,.89,.0],[s*.212,1.154,.0],
               [s*.136,1.293,.0],[.0,1.32,.0]],[.023,.029,.016,.02,.031],steps=22)
        for j in range(3):
            a.leaf(np.array((.161*s,.913+.064*j,.0)),UP*.121-X*s*.104,
                   Z*.045,a.g,1.01,UP,True)
    peal(a,np.array((.0,1.285,.0)),.141)
    a.mark([.0,.817,.081],.082,spikes=10)
    a.mark([.0,.817,-.081],.082,ry(PI),10)
    a.pin([.0,1.161,.0],.064,'60b6a1',mat=3,glow=2.36)
    # A thurible in the off hand with several drooping suspension chains.
    a.focus(16)
    m.rod(-UP*.079,UP*.08,.024,CLAY,12,**LEATHER)
    a.disk(-UP*.103,Z,.047,.009)
    p=-UP*.416+Z*.071
    for j in range(4):
        v=circle(j*TAU*.25)
        a.chain([-UP*.119,-UP*.238+v*.086+Z*.033,p+v*.177],.016,.0042,n=8)
    a.disk(p,UP,.17,.016)
    a.disk(p+UP*.083,UP,.121,.009)
    m.ball(p,(.117,.121,.117),'73e3d4',21,mat=3,glow=2.58)
    for j in range(12):
        v=circle(j*TAU/12.)
        a.rib([p+UP*.137,p+UP*.062+v*.163,p+v*.176,p-UP*.11+v*.138,p-UP*.192],
              [.013,.023,.018,.026,.011],a.g if j%2 else a.c,n=7,steps=15)
        a.pin(p+v*.18,.018)
    peal(a,p-UP*.184,.073)

def striker(a):
    # The forge master strikes with a riveted, double-faced bell hammer. Two
    # separate browned bandages hold the tenon against the barrel.
    a.focus(15)
    m=a.m
    hilt(a,-.379,.716,.041)
    m.rod(UP*.682,UP*1.247,.071,DARK,17,.087,**PLATE)
    for h in (.364,.427,.599,.662,.701,.755,1.181,1.233):
        a.disk(UP*h,UP,.053 if h<.66 else .093,.014)
    for s in (-1.,1.):
        root=UP*.968
        v=Z*s
        for t,r,r2,length,material in ((.0,.223,.236,.119,a.c),(.108,.246,.169,.097,a.d),(.194,.169,.226,.084,a.c),
              (.269,.241,.247,.051,a.g),(.318,.218,.244,.079,a.d),(.389,.251,.231,.031,SALT),(.418,.217,.181,.034,a.c)):
            m.rod(root+v*t,root+v*(t+length),r,material,14,r2,tile=.722,**PLATE)
        for i in range(14):
            w=rz(i*TAU/14.)@UP
            a.rib([root+w*.25+v*.089,root+w*.207+v*.201,root+w*.227+v*.295],
                  [.032,.028,.023],a.g,6,steps=7)
            a.pin(root+w*.248+v*.111,.022)
            q=root+w*.169+v*.44
            m.rod(q,q+v*.048,.041,a.d,7,.013,**PLATE)
            a.rib([q,q*.0+root+w*.082+v*.457],[.009,.003],EMBER,5,mat=3,glow=2.91)
        a.disk(root+v*.451,Z,.132,.012,EMBER,mat=3,glow=2.69,n=24)
        a.mark(root+X*s*.232,.146,ry(PI*.5*s),10)
        a.rib([UP*.421,UP*.663+X*s*.117,UP*.914+X*s*.167],
              [.029,.042,.029],a.d,n=9,steps=11,**PLATE)
        a.chain([[.0,-.318,.0],[s*.132,-.15,-.038],[s*.126,.033,-.033],
                 [.0,.231,.0]],.021,.0057,n=7)
    # Vaulted furnace door, with slots cut deep into the centre.
    a.focus(16)
    m.rod(-UP*.197,UP*.163,.039,TAR,13,**LEATHER)
    for y in (-.172,.172):m.rod(UP*y,UP*y+Z*.17,.032,a.g,12,**BRASS)
    theta=np.linspace(0.,TAU,81)
    r=np.array([.01,.461,.827,.866,.919,.968,1.,.977,.788,.482,.01])
    depth=np.array([.071,.093,.064,.052,.075,.061,.044,.002,-.037,-.028,-.031])
    x=np.outer(r,.332*np.sign(np.sin(theta))*abs(np.sin(theta))**.69)
    y=np.outer(r,.579*np.cos(theta)+.071*np.cos(theta*3.))
    z=.144+depth[:,None]+.044*(1.-(x/.324)**2)
    panel=np.stack((x,y,z),2)
    shade=np.array([rgb(x) for x in (DARK,EMBER,a.d,TAR,a.g,'915929',a.c,a.d,TAR,DARK,TAR)])
    m.sheet(panel,np.repeat(shade,len(theta),axis=0),(2.997,.869),**PLATE)
    for row in (2,4,6,7):
        a.rib(panel[row]+Z*.005,.015 if row!=4 else .03,a.g if row!=2 else a.d,8)
    for j in range(0,80,3):a.pin(panel[4,j]+Z*.027,.022)
    m.ball((0.,.0,.26),(.217,.343,.056),'ed4811',28,mat=114,glow=5.46)
    for j in range(-4,5):
        w=j*.054
        curve=[[w,-.392,.202],[w,-.284,.307],[w,.0,.338],[w,.277,.309],[w,.382,.199]]
        a.rib(curve,.023 if j%2==0 else .014,a.d if j%2 else a.c,n=8,steps=13,**PLATE)
    for s in (-1.,1.):
        y=s*.294
        a.rib([[-.261,y,.211],[.0,y,.327],[.261,y,.211]],.027,steps=13)
        for j in range(3):
            v=np.array([s*(.198-.077*j),.392+.061*j,.22])
            a.rib([v,v+UP*.091+Z*.041,v+UP*(.208+.051*j)-Z*.061],[.049,.033,.001],a.c,7,steps=11)
    a.mark([.0,.0,.357],.124,spikes=8)

def grave(a):
    # Eater: orbit blade with a fat, off-axis spine. Its outer rim thins to
    # two independently sharpened edges. A second shard remains at the hand.
    a.focus(15)
    m=a.m
    hilt(a,-.331,.518,.037)
    a.rib([[.0,-.372,.0],[.063,-.447,.0],[.151,-.379,.0],[.179,-.15,.0],
           [.117,.185,.0],[.0,.241,.0]],[.022,.016,.024,.016,.026,.014],steps=33)
    for j in range(3):
        p=np.array((.0,.157+.08*j,.0))
        a.disk(p,UP,.073+j*.017,.012,a.g,n=27)
        a.rib([p+X*.038,p+X*.121+UP*.041,p+X*(.271-.052*j)-UP*.087],
              [.041,.026,.001],a.c,7,steps=11,**PLATE)
    guide=np.asarray([[.017,.422],[.05,.568],[.104,.672],[.338,.873],[.471,1.09],
                      [.434,1.286],[.181,1.419],[-.138,1.456],[-.438,1.389],[-.71,1.192],[-.894,.939]])
    q=path_lerp(guide,96)
    t=unit(np.gradient(q,axis=0))
    v=np.linspace(.0,1.,len(q))
    width=np.interp(v,np.linspace(0.,1.,len(guide)),[.044,.054,.082,.131,.167,.181,.141,.137,.104,.049,.00014])
    d=np.stack((t[:,1],-t[:,0]),1)
    u=np.asarray([-1.,-.931,-.786,-.665,-.533,-.31,-.143,.0,.183,.411,.751,.913,1.])
    thick=np.array([.0,.009,.018,.019,.031,.033,.029,.034,.054,.022,.031,.022,.0])
    cuts=(.077*np.sin(61.*v)+.081*np.cos(103.*v)+.211*np.sin(56.*v)**7)
    rf=width[:,None]*u*(1.+cuts[:,None]*np.maximum(0.,u)**3)
    p=q[:,None,:]+rf[...,None]*d[:,None,:]
    plate=np.zeros((len(p),len(u),3));plate[:,:,:2]=p
    for s in (-1.,1.):
        plate[:,:,2]=np.outer(np.minimum(1.,width/.061),thick)*s
        tint=np.tile([rgb(x) for x in ('ffd079','d69145','b37045',a.g,'593b33','2c2526',a.d,DARK,
                                       '251d21',a.c,a.d,a.g,METEOR)],(len(p),1))
        m.sheet(plate,tint,(.546,1.616),**PLATE)
        a.rib(plate[:,4]+Z*.002*s,.007,a.g,n=6)
        a.rib(plate[:,2]+Z*.002*s,.0043,'ff731d',n=5,mat=3,glow=1.813)
        for i in range(11,79,4):
            a.pin(plate[i,8]+Z*.005*s,.011,EMBER,mat=3,glow=1.79)
            a.rib([plate[i-1,3],plate[i,8],plate[i+1,9],plate[i-1,12]],
                  [.002,.008,.011,.004],a.g,n=4)
    for j in range(8,77,5):
        w=np.r_[d[j],0.]
        p0=plate[j,-1]*np.array([1.,1.,.0])
        a.rib([p0-.05*w,p0+.031*w,p0+w*a.rng.uniform(.067,.175)+np.r_[t[j],.0]*.048],
              [.058,.032,.001],a.d,6,mat=19,depth=1.449)
    for s in (-1.,1.):a.mark([.342,.944,.036*s],.116,ry(PI*.5*(1.-s)),12)
    a.focus(16)
    # Five anatomically staggered talons split around a floating ember.
    core=np.array([-.084,.104,.249])
    for i in range(5):
        phi=(i-.3)*TAU/5.
        v=rz(phi)@UP
        p=np.array([-.066,.064,.071])
        q=np.array([p+.073*v,core+.227*v-.123*Z,core+.231*v+.081*Z,
                    core+.151*v+.19*Z,core+.047*v+(.268-.029*math.sin(phi*2.))*Z])
        a.rib(q,[.061,.051,.043,.024,.0017],METEOR,7,steps=15,mat=19,depth=1.146)
        for j in (1,2,3):
            a.pin(q[j],.059-.008*j,a.g)
            a.pin(q[j]+v*.039,.014,'fa7a19',mat=3,glow=2.75)
        a.rib(q[:-1]+.043*v,[.011,.006,.007,.003],a.g,n=5,steps=17)
    for j in range(3):
        a.disk(core,ry(j*1.111)@rx(j*.51)@UP,.139+.019*j,.008,a.g,n=29)
    m.ball(core,(.129,)*3,'d54a13',22,mat=114,glow=7.75)

def arm(a):
    dict(exile=pilgrim,regent=cantor,smith=striker,eater=grave)[a.name](a)

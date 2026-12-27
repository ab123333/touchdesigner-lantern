"""Hand-scale offerings, ash and embers. No silhouettes or texture cards."""
from filigree import *


def altar(m):
    def wave(q,i,a):
        w=.021*math.sin(i*.91) if 7<i<14 else .005
        k=(.5+.49*np.cos(a*12.))*w
        q[:,0]+=k*np.sin(a);q[:,2]+=k*np.cos(a)
        return q
    m.profile([(-.392,.485),(.028,.533),(.081,.527),(.11,.471),(.143,.413),(.182,.4),
               (.247,.347),(.298,.356),(.328,.294),(.417,.251),(.641,.229),(.867,.211),
               (.954,.247),(1.055,.305),(1.138,.316),(1.208,.389),(1.237,.417),
               (1.313,.433),(1.349,.311)],'aaa38e',48,tile=1.221,warp=wave,mat=10)
    for h,w in ((.138,.419),(.299,.348),(.344,.306),(.891,.251),(.94,.276),
                (1.186,.373),(1.32,.441),(1.388,.504)):
        m.torus(UP*h,w,.024,ALLOY,n=40,k=6,**GILT)
    m.profile([(1.266,.341),(1.321,.438),(1.372,.499),(1.413,.53),
               (1.447,.526),(1.457,.492),(1.416,.418),(1.372,.279),(1.369,.023)],
              FERROUS,42,**AGED)
    m.rod(UP*1.35,UP*1.371,.278,OBSIDIAN,28,mat=19)
    m.torus(UP*1.409,.431,.011,BRASS,n=42,k=6,**GILT)
    for i in range(8):
        a=TAU*i/8.
        v=ry(a)@Z;u=ry(a)@X
        m.path([UP*y+r*v for r,y in ((.326,.31),(.285,.465),(.249,.83),(.293,1.031))],
               [.021,.012,.014,.024],FERROUS,6,**AGED)
        p=v*.275+.94*UP
        pierced_leaf(m,p,.238*UP+.104*v,.098*u,.067*v,'9f845e',True,False)
        m.torus(p-.131*UP,.062,.013,ALLOY,ry(a)@FACE,14,5,**GILT)
        stud(m,p-UP*.132-v*.023,v,.034,COPPER_GREEN)
    studs(m,UP*1.435,UP,[ry(a*TAU/24)@Z*.494 for a in range(24)],.016,BRASS,7)


def coals(m,key,y=.658,r=.568):
    """Irregular, split brands stacked on a real coal bed, with a dark end
    grain, checks in the bark and pinpoints of light through the cracks."""
    rng=np.random.default_rng(1678+key)
    with socket(m,UP*y,s=r/.568):
        m.rod(-UP*.031,UP*.005,.604,'402c26',37,tile=.876,mat=19,rough=.94)
        # Scoria shelters the light from above, leaving air between the lumps.
        for k in range(49):
            a=k*2.4+rng.uniform(-.15,.15)
            p=ry(a)@X*.546*math.sqrt(k/49.)+UP*rng.uniform(-.005,.018)
            w=rng.uniform(.043,.099)
            shade='30292a' if k%3 else '854320'
            m.ball(p,(w*.89,w*.676,w),shade,7,mat=19,tile=.446,glow=.07 if k%3 else .526)
            if k%2:
                m.ball(p+UP*.053,(w*.311,.014,w*.174),'ff6c23',6,mat=3,glow=rng.uniform(.896,4.07))
        for j in range(6):
            a=PI*.5*(j//2)+rng.uniform(-.61,.19)+key*.731
            offset=(1 if j%2 else -1)*(.174-.018*(j//2))+rng.uniform(-.036,.021)
            p=ry(a)@X*offset+UP*(.094+.097*(j//2))
            axis=ry(a)@rx(rng.uniform(-.196,.19))@rz(rng.random()*2.)
            with socket(m,p,axis):
                length=rng.uniform(.609,.91)-.012*j
                rad=rng.uniform(.052,.091)
                t,u=np.meshgrid(np.linspace(0.,TAU,14),np.linspace(-.5,.5,8))
                irregular=rng.uniform(-.07,.07,t.shape);irregular[:,-1]=irregular[:,0]
                spread=rad*(1.+.112*np.sin(5*t+1.841)+irregular+.176*np.cos(3.*t+j))
                end=length*u+.027*u*np.sin(2.*t+1.1)+irregular*.119
                points=np.stack((spread*np.cos(t),spread*np.sin(t),end),2)
                col=rgb('523528')*(.641+irregular*2.176+np.abs(u))[...,None]
                col[[0,-1]]=rgb('362723')
                m.sheet(points,col.reshape(-1,3),normal=unit(points*[1.,1.,0.]),
                        uv=metric_uv(points,.379),mat=7,depth=1.214,rough=.913)
                for sign,k in ((-1,0),(1,-1)):
                    row=points[k,:-1]
                    ctr=row.mean(0)
                    cap=np.vstack((row,ctr))
                    tri=np.array([[i,(i+1)%13,13] for i in range(13)])
                    m.add(cap,tri,np.tile(sign*Z,(14,1)),cap[:,:2]/.211,'85553c',
                          np.tile(X,(14,1)),mat=7,glow=.022)
                    for step in (2,8):
                        m.path([row[step],.68*ctr+.32*row[step]+sign*.002*Z,ctr+sign*.002*Z],
                               [.004,.006,.001],OBSIDIAN,4,mat=19)
                for k in (1,5,9):
                    line=points[1:7,k].copy()
                    line[:,:2]*=1.014
                    m.path(line,[.001,.004,.006,.006,.003,.001],'ff6823',4,mat=3,glow=1.91)
                    line[:,1]+=.008
                    m.path(line,[.002,.008,.009,.008,.006,.001],'2d2321',4,mat=19)
        # Split twigs rest in the ash, never hovering above it.
        for j in range(4):
            a=j*PI*.5+key*.615
            p=ry(a)@Z*.388
            m.rod(p-UP*.017,p+UP*.107+X*.127,.039,'4d4134',7,.029,**WOOD)


def jewel(m,p,r,tone):
    m.ball(p,(r,r*1.141,r),tone,16,mat=3,metal=.291,rough=.189,glow=2.81)
    for j in range(4):
        a=ry(j*PI*.5)@Z
        m.path([p-UP*r,p+.914*r*a-.478*r*UP,p+1.01*r*a+UP*.247*r],
               [.117*r,.189*r,.111*r],ALLOY,6,**GILT)


def token(m,j):
    """Each site has its own recognisable metalwork. Keep a common filigree
    suspension just above the dish, clear of the pedestal even at low tide."""
    gem=('cbe398','77cbea','e79753','cd6349','6cc6a9','f1ce8a','f57937')[j]
    m.torus((.0,.0,.0),.317,.012,ALLOY,FACE,62,7,**GILT)
    m.torus((.0,.0,.0),.299,.005,gem,FACE,58,6,mat=3,metal=.477,glow=.996)
    for k in range(9):
        p=rz(k*TAU/9)@UP*.314
        m.ball(p,(.02,.02,.02),BRASS,9,**GILT)
    if j==0: # funeral hourglass
        for s in (-1.,1.):
            with socket(m,(.0,.0,.0),rz(PI*(s<0))):
                m.profile([(.01,.016),(.042,.035),(.104,.086),(.127,.093),(.177,.076),
                           (.195,.092)],'536355',25,tile=.462,**AGED)
                for h,w in ((.031,.027),(.18,.086),(.205,.126)):
                    m.torus(UP*h,w,.012,ALLOY,n=26,k=6,**GILT)
                m.rod(UP*.18,UP*.217,.116,BRASS,23,**GILT)
                jewel(m,UP*.232,.031,gem)
        for a in [ry(PI*k*.5)@Z for k in range(4)]:
            m.rod(a*.119-UP*.193,a*.119+UP*.193,.009,BRASS,7,**GILT)
        jewel(m,np.zeros(3),.038,gem)
    elif j==1: # pierced votive lantern
        m.profile([(-.21,.018),(-.151,.071),(-.14,.118),(-.092,.143),(-.081,.088),
                   (-.062,.047)],'58726c',28,**AGED)
        m.profile([(.096,.134),(.121,.139),(.137,.096),(.177,.063),(.222,.029)],
                  ALLOY,28,**GILT)
        m.torus(UP*.244,.048,.009,BRASS,FACE,19,6,**GILT)
        for k in range(7):
            d=ry(k*TAU/7)@Z
            m.path([UP*-.116+d*.132,d*.088,UP*.076+d*.094,UP*.119+d*.13],.009,ALLOY,7,**GILT)
        jewel(m,np.zeros(3),.081,gem)
    elif j==2: # prospector's hammer
        with socket(m,(.0,.0,.0),rz(-.598)):
            m.rod(-UP*.241,UP*.196,.017,BRASS,11,**GILT)
            m.rod(-UP*.213,UP*.017,.023,'674634',11,**WOOD)
            for r in np.linspace(-.213,-.021,6):
                m.torus(UP*r,.025,.005,BRASS,n=12,k=5,**GILT)
            m.dress((-.051,.141,0.),(.199,.091,.089),FERROUS,cut=.015,**AGED)
            m.dress((-.139,.141,0.),(.059,.119,.103),ALLOY,cut=.012,**GILT)
            m.path([(.02,.146,.0),(.086,.138,.0),(.14,.104,.0),(.204,.029,.0)],
                   [.052,.043,.027,.002],COPPER,10,**GILT)
            jewel(m,UP*.137,.057,gem)
    elif j==3: # shattered spear on an enamelled buckler
        for s in (-1,1):
            with socket(m,(.0,.0,.0),rz(s*.635)):
                m.rod(-UP*.263,UP*.162,.013,BRASS,8,**GILT)
                m.rod(UP*.153,UP*.277,.045,'aeada2',6,.002,**AGED)
                m.torus(UP*.152,.041,.009,BRASS,n=12,k=6,**GILT)
        m.rod(Z*-.033,Z*.029,.171,'713225',29,**AGED)
        for s in (-1,1):
            m.torus(Z*s*.032,.169,.017,ALLOY,FACE,28,7,**GILT)
            studs(m,Z*s*.039,Z*s,[rz(a*TAU/9)@UP*.124 for a in range(9)],.011,BRASS)
            jewel(m,Z*s*.044,.079,gem)
    elif j==4: # ferryman's anchor
        m.torus(UP*.189,.054,.019,COPPER_GREEN,FACE,24,7,**AGED)
        m.rod(-UP*.199,UP*.156,.022,BRASS,12,**GILT)
        m.rod(UP*.096-X*.119,UP*.096+X*.119,.016,ALLOY,11,**GILT)
        for s in (-1.,1.):
            m.path([(0.,-.193,.0),(.087*s,-.157,0.),(.158*s,-.119,0.),(.177*s,-.021,.0)],
                   [.032,.027,.017,.006],BRASS,10,**GILT)
            m.rod((s*.167,-.092,.0),(s*.181,.0,.0),.043,COPPER,5,.001,**GILT)
        jewel(m,.089*UP,.045,gem)
    elif j==5: # the postmaster's winged spur
        cog(m,(0.,-.04,.0),.109,.049,11,BRASS,5,.517)
        for s in (-1.,1.):
            for k in range(4):
                p=X*s*.087+UP*(-.09+.034*k)
                pierced_leaf(m,p,X*s*.137+UP*(.073+.024*k),UP*.031,Z*.058,
                             'cdac65' if k%2 else '7f8c70',True)
        jewel(m,-.04*UP,.05,gem)
    else: # heart of the fallen star
        for i in range(3):
            m.torus((.0,.0,.0),.127+i*.017,.013,FERROUS,rz(i*1.17)@rx(.74),38,6,**AGED)
        for i in range(8):
            q=rz(i*PI/4)@UP
            m.rod(q*.15,q*(.261 if i%2 else .219),.036,BRASS,6,.001,**GILT)
        jewel(m,np.zeros(3),.111,gem)
    # Warm, steady reading light on the old metal comes from the central stone.

"""Individual histories of the four surviving harnesses.

Ornaments are cast around the joint to which they are attached. The metal
gauntlets include articulated overlapping plates across the wrist gap.
"""
from regalia import *
from smoke import cloud,combustion

def cuffs(a):
    m=a.m
    size=a.suit.limb
    for j in (0,1):
        s=-1. if j==0 else 1.
        a.focus(11+j)
        m.profile([(-.371,.048*size,.047*size),(-.346,.069*size,.073*size),
                   (-.324,.083*size,.084*size),(-.297,.096*size,.092*size),
                   (-.281,.092*size,.086*size),(-.266,.077*size,.076*size)],a.d,22,**PLATE)
        a.flute(-.292,.098*size,.095*size,.009,a.g,k=22)
        a.flute(-.319,.089*size,.091*size,.008,DARK,k=22)
        for i in range(9):
            v=circle(i*TAU/9)
            a.pin(v*.09*size-.302*UP,.009)
        a.focus(13+j)
        # Dorsal lames slide over the leather palm on the hand joint.
        for i in range(3):
            t=np.linspace(-1.,1.,19)[None,:]
            h=np.linspace(.0,1.,7)[:,None]
            x=s*size*(.048+.041*np.cos(t*1.34)-.007*h)
            y=size*(.066*t+.009*np.cos(h*3.14))
            z=size*(-.061+.043*i+.051*h-.033*t*t)
            q=np.stack((x,y,z),2)
            m.sheet(q,a.c,(.241,.114),**PLATE)
            a.rib(q[-1]+X*s*.002,.0041,a.g,n=5)
            for k in (3,15):a.pin(q[2,k]+X*s*.0041,.0057)
        # The curled finger plates use the same grip as the underlying glove.

def sash(a):
    a.focus(1)
    m=a.m
    w=a.suit.chest
    u=np.linspace(-1.,1.,93)[None,:]
    v=np.linspace(.0,1.,17)[:,None]
    ang=u*1.339+.237*v
    r=.236*w-.043*v+.008*np.cos(ang*12.8+1.26*v)
    x=r*np.sin(ang)
    y=.324+.126*v+.067*u+.016*np.cos(4.71*u+5.53*v)+.052*abs(u)
    y+=.008*np.cos(3.611*ang)*np.sin(.6+u*8.)
    z=r*np.cos(ang)+.066*np.cos(.683*ang)+.019*np.sin(14.*v+u*3.681)
    p=np.stack((x,y,z),2)
    c=rgb('65281d')*(.833+.161*np.sin(v*13.+u*3.71)+.039*np.cos(57.*v+u*14.33))[...,None]
    c[0]=rgb('382018')
    dye=rgb('bf924b')
    for j in (1,3,15):c[j,::2]=dye
    m.sheet(p,c.reshape(-1,3),(1.63,.513),mat=23,rough=.823,depth=1.174)
    for j in (0,2):
        a.rib(p[j]+Z*.002,.0029 if j==0 else .0018,'402822' if j==0 else 'c09050',n=4,**RAG)
    for i in range(3,88,3):
        if i%5==0:continue
        q=p[0,i]
        length=a.rng.uniform(.012,.036)
        a.rib([q,q-UP*length*.61+Z*.004,q-UP*length+X*.007],
               [.0021,.0019,.0012],'a87b47',n=4,mat=25,rough=.841,wind=(.033,i*.512))
    # The family insignia repeats at the edge of the small scarf.
    for i in (21,33,45,57,69):
        v=p[6,i]-p[6,i-1]
        t=unit(v)
        centre=p[6,i]+Z*.003
        a.leaf(centre-UP*.021,.037*UP,.009*t,'b79358',bend=Z,**RAG)
        a.pin(centre+Z*.005,.0039,PALE)

def effigy(a):
    # A cast funerary mask with inset cheeks and a blindfold flanked by drops
    # of oxidised copper. The crest forms the spine of its nose.
    a.focus(2)
    m=a.m
    u=np.linspace(-1.,1.,55)[None,:]
    v=np.linspace(.0,1.,53)[:,None]
    width=.147*(.173+.839*np.sin(v*PI*.842)**.641)
    x=width*np.sin(1.43*u)
    y=-.091+.336*v+.072*u*u*(1.-v)
    z=.147+.132*np.cos(u*1.456)+.015*np.cos(v*8.61-u*.673)
    z+=.017*np.exp(-((abs(u)-.53)**2*32.+(v-.427)**2*48.))
    z-=.016*np.exp(-((abs(u)-.533)**2*19.+(v-.294)**2*89.))
    z+=.039*np.exp(-u*u*39.-(v-.438)**2*26.)
    z-=.043*np.exp(-u*u*11.-v*v*124.)
    z+=.004*np.sin(u*32.-v*7.11)
    sheet=np.stack((x,y,z),2)
    tint=rgb('a99977')*(.821+.17*np.cos(u*3.8)+.079*np.sin(18.*u+4.74*v))[...,None]
    m.sheet(sheet,tint.reshape(-1,3),(.523,.542),metal=.544,rough=.527,depth=.594)
    for k in (0,4,27,50,54):
        a.rib(sheet[:40,k]+Z*.002,.004 if k!=27 else .002,a.g,5)
    for j in (11,13):
        q=sheet[j,17:38].copy()
        q[:,1]+=.0029*np.cos(np.arange(len(q))*.511)
        a.rib(q+Z*.005,.0047,'4b3831' if j==11 else '92614a',n=6,**BRASS)
    for j in range(3):
        p=sheet[29+j*4]+Z*.006
        p[:,1]+=.022*np.sin(2.12*u[0]+j*.737)
        a.rib(p,.0186,'332d28',n=9,**RAG)
        a.rib(p+.016*Z-.009*UP,.0031,a.g,n=5)
        if j==0:
            for k in range(6,52,4):a.pin(p[k]+Z*.019,.0049,IRIS)
    for k in (9,45):
        q=sheet[28,k]+Z*.026
        a.rib([q,q+UP*.033,q+UP*.051],[.01,.006,.0006],'96e9c8',n=6,mat=3,glow=2.28)
        steps=np.arange(14)[:,None]
        line=sheet[15:29,k].copy()
        line[:,2]+=.009
        line[:,0]+=.0019*np.sin(steps[:,0]*1.731)
        a.rib(line,.0034,'397570',5,mat=3,glow=.281)
        a.pin(line[0],(.006,.015,.009),'619290',mat=3,rough=.26,glow=.246)
    a.focus(1)
    for s in (-1.,1.):
        for i in range(3):
            start=np.array([s*(.211+.013*i),.364,.191+.017*i])
            string=path_lerp([start,start+[.061*s,-.117,.041],start+[.023*s,-.286,.052],
                              start+[-.041*s,-.381,.016]],19)
            a.rib(string,.0061,IRIS,n=5,**LEATHER)
            for k,p in enumerate(string[1::2]):
                a.pin(p,(.011,.014,.011),a.g if k%2 else a.c,**BRASS)

def anvil(a):
    a.focus(2)
    m=a.m
    # Bell founders wear half visors against spatter. Sloping pieces cut
    # through the grille so the furnace reads through a few hot cracks.
    u=np.linspace(0.,1.,27)[None,:]
    v=np.linspace(0.,1.,19)[:,None]
    for s in (-1.,1.):
        phi=u*1.747
        x=s*(.017+.238*np.sin(phi))+.008*s*v
        y=.213-.141*v+.099*u+.017*np.sin(5.8*u+v)+.039*u*u
        z=.261*np.cos(phi)+.043*(1.-v)+.023*np.cos(2.41*u+3.81*v)
        p=np.stack((x,y,z),2)
        m.sheet(p,'65453a',(.719,.316),**PLATE)
        for edge in (p[0],p[2],p[-1],p[:,0]):
            a.rib(edge,.009 if edge.ndim==2 else .011,'976a43',n=7)
        a.rib(p[-1]+Z*.005-UP*.011,.0061,'ff5a12',n=6,mat=3,glow=4.213)
        for i in range(3,27,4):a.pin(p[5,i]+Z*.009,.0134)
        chin=np.array([[.17,.111,.122],[.218,.02,.16],[.187,-.096,.195],[.061,-.244,.289]])
        chin[:,0]*=s
        a.rib(chin,[.044,.052,.029,.002],a.d,n=9,steps=18,**PLATE)
        a.rib(chin+Z*.039,[.008,.009,.007,.002],a.g,n=6,steps=18)
        tip=np.array([[.151,.224,-.016],[.246,.317,-.029],[.286,.411,-.08],
                      [.253,.471,-.19],[.179,.482,-.322],[.112,.541,-.397]])
        tip[:,0]*=s
        if s<0.:
            tip=tip[:4]
            tip[-1,1]+=.074
        guide=path_lerp(tip,33)
        r=np.interp(np.linspace(.0,1.,33),[.0,.316,.737,1.],[.092,.077,.049,.004 if s>0 else .021])
        a.rib(guide,r,'57382d',n=13,**PLATE)
        for k in range(2,30,3):
            a.disk(guide[k],guide[k+1]-guide[k],r[k],.009,a.g if k<9 else a.d,n=11)
        for k in range(3):
            p=np.array([s*(.141+.019*k),-.039+.042*k,.16+.006*k])
            a.chain([p,p+[s*.036,-.041,.019],p+[-s*.021,-.159,.081]],.011,.004,a.g,n=7)
    a.rib([(.0,.308,.131),(.0,.234,.248),(.0,.127,.318),(.0,-.049,.321),(.0,-.161,.298)],
          [.038,.056,.047,.022,.001],a.d,11,steps=21,**PLATE)
    # Off-centre slag burns through the shoulder, discolouring the plate lips.
    for j,s in enumerate((-1.,1.)):
        a.focus(9+j)
        for k in range(7 if j==1 else 4):
            angle=-.182+.423*k
            u=np.array([s*math.cos(angle),.0,math.sin(angle)])
            q=u*(.203+.017*math.sin(k*3.733))+UP*.027
            h=.196+.077*math.sin(k*2.58)
            line=path_lerp([q-UP*.067,q+UP*.022+u*.027,q+UP*(h*.721)+u*.041,
                           q+UP*h+u*.112],15)
            a.rib(line,np.linspace(.059,.003,15),'4b342c',n=6,mat=19,depth=1.34)
            a.rib(line+Z*.027,np.linspace(.009,.001,15),'ff631e',n=4,mat=3,glow=3.1)
        if j:combustion(m,(s*.207,.113,.067),.063,.341,971,False,2.38)
    a.focus(1)
    cord=path_lerp([[.291,.241,.156],[.193,.073,.239],[-.007,.057,.305],[-.214,.186,.266],[-.263,.373,.171]],29)
    a.chain(cord,.033,.009,'83603c',n=11)
    for j in range(0,20,2):
        p=cord[3+j]
        a.pin(p+Z*.034,.012,'ea5111',mat=3,glow=1.862)

def crescent(a):
    a.focus(2)
    m=a.m
    # Intentionally asymmetric. The black core is seen through a cleft
    # between a buried crescent and two sliding fragments of a split mask.
    v=np.linspace(.0,1.,31)[:,None]
    u=np.linspace(.0,1.,23)[None,:]
    for s in (-1.,1.):
        x=s*(.031+.193*u-.049*v+.021*np.sin(v*9.136+2.316*u+s))
        y=.34+.031*s-.478*v+.045*np.cos(u*6.13)+.114*u*u
        z=.302-.143*u*u+.017*np.cos(21.21*u+4.711*v)+.068*np.sin(v*PI)
        if s<0:
            x-=.031+.104*np.sin(v*PI)**3
            y+=.093*u*v
            z-=.031
        p=np.stack((x,y,z),2)
        tint=rgb('4d3c3b')*(.628+.378*np.cos(15.73*u+4.63*v))[...,None]
        m.sheet(p,tint.reshape(-1,3),(.632,.774),metal=.573,rough=.486,depth=.91)
        a.rib(p[:,0]+Z*.004,.0076,'e87534',n=6,mat=3,glow=2.71)
        a.rib(p[:,2]+Z*.004,.0061,a.g,n=6)
        for j in (0,6,9,13,21):
            start=p[2,j]
            shift=UP*(.161+.074*math.cos(j*2.71))+X*s*.17-Z*.241
            a.rib([start-UP*.077,start,start+shift*.496,start+shift],
                  [.019,.033,.016,.002],a.d if j%2 else a.g,n=6,steps=14,**BRASS)
        for k in (3,12,16):
            guide=p[:,k].copy()
            a.rib(guide+Z*.006,.0041,PALE if k%2 else a.g,n=5)
            for t in (8,12,24):a.pin(guide[t]+Z*.006,.007)
    # Thin radial splinters and an extinguished sector in the halo.
    phi=np.linspace(-.718,1.718,41)
    u=(.538+.019*np.sin(phi*11.74))
    q=np.stack((np.sin(phi)*u,.206+np.cos(phi)*u,-.194+.059*np.sin(3.78*phi)),1)
    a.rib(q,np.linspace(.021,.007,len(q)),a.g,n=6)
    for j in range(4,38):
        tip=q[j]
        out=unit(tip-[.0,.206,-.193])
        high=.043+.136*abs(math.sin(2.314*j))
        a.rib([tip,tip+out*.041+Z*.024,tip+out*high+Z*.061],
              [.011,.014,.001],METEOR if j%3 else a.g,6,steps=9)
    # A burnt sleeve covers the off shoulder. A separate shredded hem uses
    # the same per-fibre wind field as the travelling cloak.
    a.focus(9)
    for i in range(15):
        t=-.413+i*.226
        d=np.array([-math.cos(t),.0,math.sin(t)])
        tip=np.cross(d,UP)
        q=d*.191+UP*.166
        reach=-UP*(.231+.174*a.rng.random())+.121*d
        a.leaf(q,reach,.057*tip,('42242f','5e3930','261f26')[i%3],.49,d,True,
               mat=25,rough=.897,depth=.816,wind=(.179,t))
    cloud(m,[-.227,.053,.083],'dc6943',.074,.539,13,3.261,6914)

def finish(a):
    cuffs(a)
    dict(exile=sash,regent=effigy,smith=anvil,eater=crescent)[a.name](a)

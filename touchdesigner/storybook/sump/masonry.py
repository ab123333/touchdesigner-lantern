"""Segmented masonry vaults, bell metal, mechanical platforms and sight lines.

SOP uv.y is a material class. 1 stone, 2 metal, 3 hardwood, 4 water, 5 gold
glass, 6 enamel, 7 wicking, 8 limestone trim, 10 dark kerf, 11 silk.
"""
import math
import numpy as np
from math import sin,cos,tau

ASHLAR='998b78'
CAP='bca17b'
BRONZE='a66639'
LIP='e9ad5c'
SLATE='373f42'
PATINA='32716b'
FELT='7d3227'


def vault(m,x,y,z,rise,width,*,cross=False,side=0,columns=True):
    """Individually keyed arch stones, in the XY or ZY plane."""
    def point(a,b,c):
        return (x+c,y+b,z+a) if cross else (x+a,y+b,z+c)
    def pier(a,b,c,w,h,d,dye):
        m.box(0,point(a,b,c),(d,h,w) if cross else (w,h,d),dye)
    spring=2.31 if rise>1.7 else 2.13
    height=.24 if width>2. else .195
    m.kind=8.
    for k in (-1,1):
        a=k*(width+.094)
        if columns:
            pier(a,spring*.49,0,.315,spring,.43,ASHLAR)
            for b,h,w,c in ((.28,.56,.54,SLATE),(.57,.11,.48,BRONZE),
                            (.69,.12,.397,CAP),(spring-.22,.188,.396,CAP),
                            (spring-.055,.139,.56,SLATE),(spring+.054,.078,.5,LIP)):
                pier(a,b,0,w,h,w+.06,c)
            pier(a,1.35,-.221,.082,1.15,.06,BRONZE)
    n=17 if width>2. else 13
    for i in range(n):
        vs=[]
        centre=i==n//2
        for v in (-1,1):
            for r in (0.,height+.09*centre):
                for a in ((i+.014)*math.pi/n,(i+.986)*math.pi/n):
                    vs.append(point(cos(a)*(width+r-.056*centre),
                                  spring+sin(a)*(rise+r-.04*centre),v*(.214+.08*centre)))
        m.part(0,vs,((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)),
               LIP if centre else (ASHLAR,CAP,'a69981')[i%3])
    if not side:return
    # Recessed dark iron fanlight with real radial muntins.
    m.kind=2.
    for j in range(9):
        a=math.pi*(j+1.)/10.
        m.rod(0,point(0,spring,0),point(width*cos(a),spring+rise*sin(a),0),.032,BRONZE,5)
    for j in range(-3,4):
        m.rod(0,point(j*width/4,0,0),point(j*width/4,spring,0),.031,SLATE,5)
    pier(0,spring,0,2*width,.116,.105,BRONZE)
    pier(0,.85,0,2*width,.094,.105,SLATE)


def lantern(m,x,y,z,scale=1.,cold=False,group=0):
    def post(a,b,r,color,n=8):
        m.rod(group,(x,y+a*scale,z),(x,y+b*scale,z),r*scale,color,n)
    m.kind=2.
    post(-.38,-.27,.19,SLATE)
    post(-.289,-.23,.229,LIP)
    post(.175,.267,.217,BRONZE)
    post(.262,.332,.147,SLATE)
    post(.306,.424,.056,LIP,6)
    m.kind=6. if cold else 5.
    post(-.234,.176,.143,'ffe7ab',8)
    m.kind=2.
    for i in range(5):
        a=tau*i/5.
        dx,dz=.159*scale*sin(a),.159*scale*cos(a)
        m.rod(group,(x+dx,y-.24*scale,z+dz),(x+dx,y+.2*scale,z+dz),.016*scale,SLATE,4)


def shackle(m,x,y,z,n,*,g=0,step=.35,width=.124):
    # Bent rectangular links with alternating planes, visible from either side.
    m.kind=2.
    for j in range(n):
        ring=[]
        for flank in (-1,1):
            for r in (.69,1.):
                for i in range(8):
                    a=tau*(i+.5)/8
                    c=flank*width*.192
                    u=r*width*cos(a)
                    v=y-step*j+r*step*.686*sin(a)
                    ring.append((x+c,v,z+u) if j%2 else (x+u,v,z+c))
        faces=[]
        for k,l in ((0,8),(8,24),(24,16),(16,0)):
            faces.extend([(k+i,k+(i+1)%8,l+(i+1)%8,l+i) for i in range(8)])
        m.part(g,ring,faces,BRONZE if j%5==0 else SLATE)


def lathe(m,group,x,y,z,profile,dye,n=28):
    rings=[(x+r*cos(a),y+h,z+r*sin(a)) for h,r in profile for a in (tau*i/n for i in range(n))]
    faces=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)
           for k in range(0,len(rings)-n,n) for i in range(n)]
    m.part(group,rings,faces,dye)


def bell_mesh(m,g,x,y,z,s):
    """Flared hollow skirt, tuned lip, crown, shoulder and relief bosses."""
    m.kind=2.
    def turn(profile,dye):
        lathe(m,g,x,y,z,[(a*s,r*s) for a,r in profile],dye,32)
    turn(((.19,.925),(.01,1.),(-.035,.986),(-.036,.881),(.19,.763),
          (.46,.619),(.97,.517),(1.13,.47),(1.208,.27),(1.21,0.)),'70402a')
    turn(((0.,1.),(.082,1.01),(.13,.976),(.25,.843),(.4,.78),(.81,.715),
          (1.06,.684),(1.219,.61),(1.32,.431),(1.36,.216),(1.36,0.)),'bd7736')
    for h,r,d in ((.054,1.02,.042),(.193,.933,.024),(.35,.82,.034),
                  (.428,.795,.021),(.928,.716,.023),(1.017,.706,.04),
                  (1.222,.622,.022),(1.313,.461,.036)):
        turn(((h-d,r-.05),(h-d*.5,r),(h+d*.55,r),(h+d,r-.05)),LIP)
    turn(((1.34,.245),(1.43,.245),(1.48,.166),(1.49,0.)),SLATE)
    for i in range(12):
        a=tau*i/12
        cs,sn=cos(a),sin(a)
        def axis(r,h):return (x+s*r*cs,y+s*h,z+s*r*sn)
        m.rod(g,axis(.70,.682),axis(.762,.682),s*.116,'6e4932',8)
        m.rod(g,axis(.758,.682),axis(.796,.682),s*.071,LIP,6)
        a+=math.pi/12
        cs,sn=cos(a),sin(a)
        m.rod(g,axis(.775,.455),axis(.712,.904),.02*s,'e4b46d',5)
    m.rod(g,(x,y-.064*s,z),(x,y+.844*s,z),.07*s,SLATE,8)
    turn(((-.204,.02),(-.172,.113),(-.073,.154),(.024,.083)),LIP)


def banner(m,x,y,z,width,height,*,cross=False,tone=FELT):
    def pos(u,v,d):
        return (x+d,y-v,z+u) if cross else (x+u,y-v,z+d)
    m.kind=2.
    m.rod(0,pos(-width*.65,0.,0.),pos(width*.65,0.,0.),.047,BRONZE,7)
    # Pleated, V-cut cloth with a sewn double border and lozenge insignia.
    m.kind=11.
    for i in range(8):
        vs=[]
        for j in (i,i+1):
            k=j/4.-1.
            low=height*(1.-.22*abs(k))
            v=.047*sin(2.7*j)
            vs.extend((pos(k*width*.5,.024,v),pos(k*width*.5,low,v+.03)))
        m.part(0,vs,((0,1,3,2),),tone if i not in (0,7) else 'bd873f')
    for sign in (-1,1):
        for k in (-1,1):
            m.rod(0,pos(0.,height*(.41+.156*sign),k*.077),
                  pos(width*.231*sign,height*.41,k*.077),.019,LIP,4)
            m.rod(0,pos(0.,height*(.41-.156*sign),k*.077),
                  pos(width*.231*sign,height*.41,k*.077),.019,LIP,4)


def build_galleries(m):
    for z in (-15.32,-11.46,-7.84,-4.14):
        vault(m,0,0,z,2.08,2.73)
    for k in (-1,1):
        for j,z in enumerate((-13.48,-9.67,-5.96)):
            vault(m,2.944*k,0,z,1.23,1.39,cross=True,side=k)
            banner(m,2.79*k,3.64,z,1.36,2.45,cross=True,tone=PATINA if j%2 else FELT)
            m.kind=2.
            m.box(0,(2.783*k,1.1,z),(.46,.15,.48),BRONZE)
            lantern(m,2.604*k,1.544,z,1.13,cold=j==2)
        for i in range(17):
            # Eroded kerb stones, catches of polished metal and shallow gutters.
            z=-15.4+i*.687
            m.kind=8.
            m.box(0,(k*2.74,.075,z),(.49,.15+.04*sin(i*3.1),.668),'796e62')
            m.kind=2.
            m.box(0,(k*2.39,.016,z),(.095,.03,.677),SLATE)
        m.kind=2.
        m.rod(0,(2.53*k,3.49,-15.7),(2.53*k,3.49,-3.9),.166,BRONZE,10)
        for z in (-14,-10.5,-6.8):
            m.rod(0,(2.53*k,3.49,z-.067),(2.53*k,3.49,z+.067),.209,LIP,10)
    # A tapered keystone arcade above the upper and lower routes.
    for y in (0.,-10.):
        for x in (-3.88,3.88):
            vault(m,x,y,0.,1.62,3.34,cross=True)
        for z in (-3.9,3.95):
            vault(m,0.,y,z,1.65,3.38)
    for x,y,z in ((-20.,-5.,12.27),(-20.,-5.,19.61),(18.,-10.,11.97),
                  (0.,-15.,-18.08),(0.,-15.,-19.68)):
        vault(m,x,y,z,1.44,2.43,columns=False)
    for x,y,z in ((-20.,0.,-3.69),(-20.,-5.,19.6),(18.,-10.,-5.75),
                  (0.,-5.,19.73),(18.,-5.,19.73)):
        for k in (-1,1):
            banner(m,x+k*2.36,y+4.06,z,1.56,3.,tone=PATINA if x<0 else FELT)
    for x,y,z in ((-3.48,0.,3.42),(3.48,0.,3.42),(-3.48,0.,-3.42),(3.48,0.,-3.42),
                  (-17.,0.,-3.),(-21.9,-5.,17.71),(20.3,-10.,1.72),
                  (-3.,-5.,18.91),(15.07,-5.,18.9),(-3.,-10.,-2.99),
                  (3.,-10.,-2.99),(2.82,-15.,-20.13)):
        m.kind=2.
        m.rod(0,(x,y,z),(x,y+1.977,z),.094,BRONZE,9)
        m.rod(0,(x,y,z),(x,y+.31,z),.27,SLATE,9)
        lantern(m,x,y+2.25,z,1.03,cold=z>10. or y< -6.)
    shackle(m,0.,10.6,0.,13,step=.403,width=.146)
    bell_mesh(m,0,0.,3.88,0.,1.16)
    for x in (-3.2,3.2):
        for z in (-3.2,3.2):
            m.kind=2.
            m.rod(0,(x,6.1,z),(0.,5.59,0.),.081,BRONZE)
    m.kind=8.
    for i in range(32):
        x,z=sin(i*tau/32),cos(i*tau/32)
        m.rod(0,(2.74*x,.012,2.74*z),(3.03*x,.012,3.03*z),.019,LIP,4)

def floor_mark(m,x,y,z,dx,dz):
    """Brass arrowhead, two screw heads and anti-slip inlays, flush to the stone."""
    m.kind=7.
    for k in (-1,1):
        u,v=x-.21*dx+.32*k*dz,z-.21*dz-.32*k*dx
        m.rod(0,(x+.22*dx,y+.022,z+.22*dz),(u,y+.022,v),.048,LIP,5)
        m.rod(0,(u,y+.004,v),(u,y+.039,v),.07,'ffe899',7)
    m.kind=2.
    for i in range(2):
        u,v=x-(.41+i*.145)*dx,z-(.41+i*.145)*dz
        m.rod(0,(u-.27*dz,y+.023,v+.27*dx),(u+.27*dz,y+.023,v-.27*dx),.026,BRONZE,4)


def build_foundry(m):
    # Main bell overhead. Lattice catwalks and wall ribs leave room for a
    # player-sized silhouette and enough depth to sight the next landing.
    shackle(m,0.,-8.24,-31.21,29,step=.41,width=.186)
    m.rod(0,(0.,-8.17,-31.21),(0.,12.,-31.21),.152,SLATE,10)
    m.rod(0,(0.,-19.06,-31.21),(0.,-19.66,-31.21),.226,LIP,10)
    bell_mesh(m,0,0.,-23.07,-31.21,2.47)
    for k in (-1,1):
        for j in range(5):
            z=-21.6-j*4.5
            x=10.18*k
            m.kind=8.
            m.box(0,(x,-21.,z),(.455,30.,.72),ASHLAR)
            for y in (-15.,-21.,-27.,-33.):
                m.box(0,(x,-.2+y,z),(.582,.39,1.11),SLATE)
                m.box(0,(x,-.01+y,z),(.617,.078,1.15),BRONZE)
            if j in (1,3):
                banner(m,k*9.94,-12.43,z,1.67,4.41,cross=True,tone=PATINA if k<0 else FELT)
            if j in (0,4):
                shackle(m,k*9.49,-12.,z,32,step=.65,width=.218)
        for z in (-40.75,-20.09):
            for x in (4.38*k,8.79*k):
                m.kind=8.
                m.box(0,(x,-22.,z),(.646,31.,.483),ASHLAR)
                for y in (-14.96,-23.35,-32.94):
                    m.box(0,(x,y,z),(.85,.56,.57),SLATE)
                    m.box(0,(x,y+.28,z),(.865,.06,.59),LIP)
        for a in (-15.16,-23.43,-31.06):
            vault(m,k*4.9,a,-40.711,2.32,4.34,columns=False)
            banner(m,k*4.9,a+3.93,-40.526,1.98,3.33,tone=FELT if a>-21 else PATINA)
        banner(m,k*2.96,-27.41,-36.98,1.65,4.27)
        for z in (-35.94,-31.18,-26.35):
            vault(m,k*5.57,-32.75,z,1.89,1.892,cross=True,side=k)
            m.kind=2.
            m.box(0,(k*5.46,-31.66,z),(.42,.154,.49),SLATE)
            lantern(m,k*5.26,-31.186,z,1.16,cold=z<-33.)
        # An echo of the upstairs arch, now containing a real chain shortcut.
        vault(m,0.,-32.75 if k<0 else -15.,-20.05,1.78,3.1,columns=False)
    # Downstream shelves and sills. The lip remains after the sacrificial planks fall.
    for i,(l,r,b,t,y) in enumerate(STEPS[1:],1):
        x,z=(l+r)*.5,(b+t)*.5
        m.kind=1.
        m.box(0,(x,y-.243,z),(r-l,.486,t-b),ASHLAR)
        m.kind=8.
        m.box(0,(x,y-.423,z),(r-l+.09,.12,t-b+.09),SLATE)
        m.kind=2.
        m.box(0,(x,y-.059,z),(r-l+.033,.047,t-b+.033),BRONZE)
        if i in (1,2,3,4,7,8,9,10):
            sign=1 if x>0 else -1
            for side in (-1,1):
                zz=z+side*.33*(t-b)
                m.rod(0,(sign*10.26,y-2.16,zz),(x,y-.41,zz),.137,SLATE,8)
                m.rod(0,(sign*10.26,y-.46,zz),(x,y-.46,zz),.128,BRONZE,8)
            lantern(m,sign*9.97,y+1.09,z,1.08,cold=i in (3,9))
        elif i in (5,6):
            for side in (-1,1):
                m.rod(0,(x+side*.4*(r-l),y-.41,z),(x+side*.4*(r-l),y-2.35,-41.05),
                      .161,SLATE,8)
    for x,y,z,dx,dz in ((2.84,-15.,-21.51,1,0),(6.55,-16.65,-22.36,0,-1),
                        (7.42,-18.35,-27.70,0,-1),(7.42,-19.95,-32.66,0,-1),
                        (6.72,-21.60,-37.,0,-1),(1.95,-23.25,-37.84,-1,0),
                        (-6.91,-26.45,-37.93,0,1),(-7.64,-28.,-33.26,0,1),
                        (-7.51,-29.55,-26.88,0,1),(-4.46,-31.2,-23.,1,0),
                        (.32,-32.75,-24.28,0,-1)):
        floor_mark(m,x,y,z,dx,dz)
    for z in (-27.88,-30.86,-33.07,-30.15):
        x,y=(7.4,-18.35) if z==-27.88 else (7.4,-19.95) if z==-30.86 else (-7.6,-28.) if z==-33.07 else (-7.6,-29.55)
        m.kind=7.
        for j in (-1,1):
            for i in range(3):
                m.box(0,(x+j*(.62+.192*i),y+.015,z),(.123,.027,.32),LIP)
    for i,(l,r,b,t,y) in enumerate(CRACKS):
        # The shaky deck and support rails drop on the same clock as the floor.
        x,z=(l+r)*.5,(b+t)*.5
        g=126+i
        m.kind=3.
        for j in range(9):
            v=l+(r-l)*(j+.5)/9.
            a,d=((r-l),(t-b)/9.-.028) if not i else ((r-l)/9.-.028,t-b)
            xx,zz=(x,b+(t-b)*(j+.5)/9.) if not i else (v,z)
            m.box(g,(xx,y-.053,zz),(a,.106,d),('79482b','a3643e','975935')[j%3])
            m.kind=2.
            for sign in (-1,1):
                m.box(g,(xx+sign*.349*a,y+.008,zz+sign*.34*d),(.074,.016,.074),SLATE)
            m.kind=3.
        for k in (-1,1):
            m.box(g,(x+k*.33*(r-l) if not i else x,y-.194,z+k*.34*(t-b) if i else z),
                  ((r-l) if i else .16,.18,(t-b) if not i else .16),'493023')
        m.kind=10.
        for j in range(6):
            u=x+.077*(-1)**j
            m.rod(g,(u,y+.016,z-.89+.26*j),(2*x-u,y+.016,z-.63+.26*j),.031,'201312',5)
        if i==1:
            m.kind=2.
            for side in (-1,1):
                m.box(136,(x,y+.014,z+.81*side),(r-l,.036,.133),LIP)
            for j in range(4):
                m.box(136,(x-1.63+1.083*j,y+.021,z),(.126,.04,1.8),BRONZE)
    # A fourth charge for riders willing to risk the tempting straight bridge.
    m.kind=6.
    m.rod(120,(0.,-.16,0.),(0.,.143,0.),.131,'72edd1',8)
    m.kind=2.
    for y in (-.17,.094,.152):m.rod(120,(0.,y,0.),(0.,y+.05,0.),.15,LIP,9)
    m.rod(120,(0.,.162,0.),(0.,.254,0.),.057,SLATE,7)
    for j,(x,y,z) in enumerate((ANVIL,WINCH)):
        m.kind=2.
        m.box(0,(x,y+.121,z),(.745,.242,.69),SLATE)
        m.rod(0,(x,y+.18,z),(x,y+1.02,z),.236,BRONZE,10)
        for h in (.31,.91):m.rod(0,(x,y+h,z),(x,y+h+.063,z),.267,LIP,10)
        if not j:
            m.box(0,(x,y+1.016,z),(1.091,.197,.55),SLATE)
            lantern(m,x,y+1.43,z,.924,group=121)
        else:
            m.rod(0,(x,y+1.,z),(x,y+1.,z-.321),.112,SLATE)
            for i in range(8):
                a=tau*i/8
                m.rod(131,(0.,0.,0.),(.375*cos(a),.375*sin(a),0.),.035,LIP,5)
                m.rod(131,(.375*cos(a),.375*sin(a),0.),(.375*cos(a+tau/8),.375*sin(a+tau/8),0.),.044,BRONZE,5)
    # Counterweight grille. Use the same 52% clearance as collision.
    for j in range(-6,7):
        m.rod(122,(.351*j,-32.75,-25.),(.351*j,-28.86,-25.),.059,SLATE,7)
    for h in (-32.67,-31.11,-29.21):
        m.box(122,(0.,h,-25.),(4.58,.16,.22),BRONZE)
    # Retracted hanging chain is paid out by the winch below.
    for x in (-2.69,-1.95):
        m.rod(123,(x,-32.71,-23.36),(x,-14.59,-23.36),.039,BRONZE,6)
        for j in range(16):
            m.rod(123,(x,-32.6+j*1.1,-23.36),(x,-32.46+j*1.1,-23.36),.064,LIP,6)
    for j in range(44):
        m.rod(123,(-2.69,-32.55+j*.406,-23.36),(-1.95,-32.55+j*.406,-23.36),.035,SLATE,6)
    # Both ports are metal valves with an actual horizontal burst, not a HUD-only hazard.
    for i,(x,y,z) in enumerate(JET_SITES):
        side=1 if x>0 else -1
        m.kind=2.
        for a,b,r,dye in ((10.3,9.5,.479,PATINA),(9.64,9.49,.53,BRONZE),
                          (9.51,9.43,.416,SLATE),(9.45,9.416,.31,'16141a')):
            m.rod(0,(a*side,y+.72,z),(b*side,y+.72,z),r,dye,16)
        for j in range(3):
            m.kind=5.
            m.box(134+i,(side*9.45,y+1.42+j*.21,z),(.106,.112,.383),LIP)
    for k in (-1,1):
        m.kind=2.
        m.box(0,(k*1.364,-31.13,-36.77),(.239,3.24,.262),SLATE)
        m.box(0,(k*1.364,-32.58,-36.77),(.483,.34,.462),BRONZE)
    m.box(0,(0.,-29.49,-36.77),(3.49,.32,.364),BRONZE)
    shackle(m,0.,-29.65,-36.77,3,step=.226,width=.083)
    bell_mesh(m,125,0.,-31.68,-36.77,1.066)
    m.kind=4.
    m.box(0,(0.,-36.67,-30.),(24.,.28,24.),'246063')
    m.kind=2.
    lathe(m,0,0.,-32.743,-31.11,((.0,3.94),(.0,4.08)),BRONZE,64)
    lathe(m,0,0.,-32.743,-31.11,((.0,3.64),(.0,3.71)),LIP,64)
    for j in range(36):
        a=tau*j/36.
        m.rod(0,(3.73*cos(a),-32.736,-31.11+3.73*sin(a)),(3.91*cos(a),-32.736,-31.11+3.91*sin(a)),.021,LIP,4)


def pose_foundry(data,g):
    t=g.clock
    data[120:136,:,:3]=np.eye(3)
    data[120,:,:3]=_turn(t*1.5)*int(not g.treasure)
    data[120,:,3]=np.array(LURE)+np.array([0.,.57+.094*sin(t*3.),0.])
    data[122,1,3]=g.seal_age*4.1
    if not g.link:data[123,:,:]=0.
    else:data[123,1,3]=18.2*(1.-g.seal_age*g.seal_age*(3.-2.*g.seal_age))
    toll=g.ringing-.43
    rot=_tilt(.34*sin(toll*9.7)*math.exp(-.87*toll) if toll>=0. else .015*sin(t*2.))
    pivot=np.array((0.,-30.04,-36.77))
    data[125,:,:3]=rot
    data[125,:,3]=pivot-rot@pivot
    for i,age in enumerate(g.fracture):
        if age<0:continue
        if age>=1.75:data[126+i,:,:]=0.
        else:
            v=max(0.,age-1.)
            data[126+i,1,3]=.029*sin(age*67.)*min(1.,age)-16.*v*v
            if v:
                x1,x2,z1,z2,y=CRACKS[i]
                axis=np.array(((x1+x2)/2,y,(z1+z2)/2))
                spin=_tilt(v*2.3)
                data[126+i,:,:3]=spin
                data[126+i,:,3]+=axis-spin@axis
    data[128,0]=g.relics,g.camp,g.link,g.ringing
    data[128,1]=g.fracture[0],g.fracture[1],g.counter,g.countering
    data[128,2]=g.in_foundry,g.last_vent,g.boss.alive,g.treasure
    data[129,2]=.69<=(t+1.2)%4.9<1.27,g.reinforced,len(g.found),0.
    if g.reinforced:data[136,:,:3]=np.eye(3)
    for i,centre in enumerate(WHEEL_CENTRES):
        a=g.spins[i]
        c,s=cos(a),sin(a)
        data[137+i,:,:3]=_tilt(a) if i else ((c,-s,0.),(s,c,0.),(0.,0.,1.))
        data[137+i,:,3]=centre
    data[130,0]=*g.impact,g.wave,g.stagger/3.2
    data[130,1]=g.hp,g.charges,g.seal_age,g.boss.hp
    c,s=cos(tau*g.seal_age),sin(tau*g.seal_age)
    data[131,:,:3]=((c,-s,0.),(s,c,0.),(0.,0.,1.))
    data[131,:,3]=np.array(WINCH)+np.array((0.,1.,-.32))
    for i,(x,y,z) in enumerate(JET_SITES):
        active,wait=jet_state(i,t)
        data[129,i]=active,wait,x,z
        data[132+i,0]=9.42 if not i else -9.42,y+.72,z,1. if not i else -1.

def build_waterworks(m):
    # Valve commands engage a separate pair of paddle wheels. The wheel axis
    # and the point at which the rear wall stops the camera agree in plan.
    for i,(x,y,z) in enumerate(WHEEL_CENTRES):
        m.kind=2.
        g=137+i
        def point(u,v,w):
            return (w,v,u) if i else (u,v,w)
        def rim(a,r,d):
            return point(sin(a)*r,cos(a)*r,d)
        for k in (-1,1):
            m.rod(g,point(0,0,k*.38),point(0,0,k*.49),.372,LIP,14)
            m.rod(g,point(0,0,k*.46),point(0,0,k*.56),.173,SLATE,7)
        m.rod(g,point(0,0,-.416),point(0,0,.416),.536,BRONZE,16)
        for j in range(24):
            a=tau*j/24
            b=a+tau/24
            for k in (-1,1):
                d=k*.32
                m.rod(g,rim(a,2.36,d),rim(b,2.36,d),.092,LIP,6)
                m.rod(g,rim(a,1.99,d),rim(b,1.99,d),.065,PATINA,6)
                if j%3==0:m.rod(g,rim(a,.383,d),rim(a,2.36,d),.102,BRONZE,6)
                m.rod(g,rim(a,2.35,d),rim(a,2.36,d+.074*k),.062,SLATE,6)
            m.kind=3.
            vertices=[rim(u,r,d) for d in (-.27,.27) for r in (1.985,2.48)
                      for u in (a+.035,a+.085)]
            m.part(g,vertices,((0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)),
                   '8a4728')
            m.kind=2.
        for k in (-1,1):
            dx,_,dz=point(2.84*k,0.,-.203)
            m.box(0,(x+dx,y+.47,z+dz),(.36,6.44,.36),SLATE)
            for v in (-2.22,-.6,1.52,2.8):
                m.box(0,(x+dx,y+v,z+dz),(.474,.182,.488),BRONZE)
            dx,_,dz=point(2.84*k,0.,-.436)
            lantern(m,x+dx,y+.62,z+dz,1.35,cold=not i)
    # Tie the high ducts to the surrounding cistern and catch light in the gaps.
    for k in (-1,1):
        m.kind=1.
        m.box(0,(18.4*k,-2.54,-23.41),(16.1,30.8,.82),ASHLAR)
        for x in (7.25,14.61,22.46):
            m.kind=2.
            m.rod(0,(k*x,-12.4,-4.9),(k*x,10.42,-4.9),.477,PATINA,12)
            for h in (-9.1,-4.52,-.62,4.62,8.08):
                m.rod(0,(k*x,h,-4.9),(k*x,h+.182,-4.9),.596,BRONZE,12)
        for x in (6.56,12.37,17.48):
            shackle(m,k*x,9.21,-2.38,28,step=.572,width=.176)
    # Fluted arches over the long eastern corridor and the west span.
    for x,y,z,span in ((-18.31,-5.,16.,2.53),(-6.,-5.,16.,1.84),
                       (8.98,-5.,16.,2.),(13.78,-5.,16.,2.042),
                       (-15.82,0.,0.,1.68),(-6.22,0.,0.,1.66),(13.75,-10.,0.,1.81)):
        vault(m,x,y,z,1.55,span,cross=True)
        for k in (-1,1):
            lantern(m,x-.18,y+1.69,z+k*(span-.072),.71,cold=x>0.)
    for x in (-10.93,-9.07):
        for k in (-1,1):
            m.kind=7.
            m.box(0,(x,.02,1.11*k),(.402,.04,.109),LIP)
            m.kind=2.
            m.rod(0,(x,-1.2,1.43*k),(x,.426,1.43*k),.072,BRONZE,6)
            lantern(m,x,.577,1.43*k,.581)
    # An engraved sun dial on the travelling decks.
    for g,x,y,z in ((10,0.,-5.,16.),(11,0.,-10.,-10.)):
        m.kind=2.
        for r in (.55,1.58):
            lathe(m,g,x,y+.004,z,((0.,r-.045),(0.,r+.045)),BRONZE,40)
        for j in range(24):
            a=tau*j/24.
            r=1.15 if j%3==0 else 1.402
            m.rod(g,(x+r*sin(a),y+.011,z+r*cos(a)),
                    (x+1.526*sin(a),y+.011,z+1.526*cos(a)),.026,SLATE,5)
        for k in (-1,1):
            m.rod(g,(x+.34*k,y+.013,z),(x,y+.013,z+.331),.037,LIP,5)
            m.rod(g,(x+.34*k,y+.013,z),(x,y+.013,z-.331),.037,LIP,5)

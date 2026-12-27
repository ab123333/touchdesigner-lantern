"""Traces of the sea calendar. Only thin ground detail goes outside existing
collision shapes. The roads, fires and echo sites share the same world axes.
"""
import numpy as np
import math
from reaches import *
from survey import sample
from geometry import rgb,flagstones

def paving(m,surface):
    rng=np.random.default_rng(4176)
    # Irregular fragments of worn basalt on the old cartway. The upper surface
    # of each of the seven to nine facets follows the actual triangular terrain.
    for j,(name,width,line) in enumerate(COAST_ROADS):
        if j in (3,10):continue
        chunks=[]
        m.chunk=2850+j
        phase=.0
        for a,b in zip(line,line[1:]):
            dx,dz=b[0]-a[0],b[2]-a[2]
            length=math.hypot(dx,dz)
            if length<1.e-4:continue
            angle=math.atan2(dx,dz)
            st=phase+.264
            while st<length-.27:
                q=st/length
                x,z=a[0]+dx*q,a[2]+dz*q
                st+=rng.uniform(.818,1.179)
                if abs(x)<80.2 and z> -24.:continue
                if abs(x)<51. and -614.2<z< -569.:continue
                if abs(x)<13. and z< -698.:continue
                if min(abs(x-u)+abs(z-v) for u,y,v in (ARMILLARY,STARFALL,LIGHTHOUSE,VESPERS))<22.:continue
                # Densities change over a much larger scale than an individual slab.
                n=.173+.164*math.sin(x*.27+z*.23)+.166*math.cos(.439*x-.072*z+.26*j)
                if j!=0:n*=.59
                if n<.117:continue
                for k in range(-3,4):
                    offset=k*.763+rng.uniform(-.372,.391)
                    if abs(offset)>width*.96:continue
                    if rng.random()>(n*(.71 if k==0 else .959)):continue
                    u,v=x+offset*dz/length,z-offset*dx/length
                    color=('9a8b74','857e6c','786f62','827666','74715f')[rng.integers(5)]
                    chunks.append((u,v,angle+rng.uniform(-.516,.559),rng.uniform(.172,.757),rng.uniform(.227,.873),
                                   *rgb(color)*rng.uniform(.864,1.147),rng.uniform(-.011,.027)))
            phase=st-length
        if not chunks:continue
        rows=np.asarray(chunks)
        x,z,a,w,d=rows[:,:5].T
        ok=(sample(surface['slope'],x,z)<.386)&(sample(surface['height'],x,z)>15.4)
        rows=rows[ok]
        if not len(rows):continue
        n=len(rows)
        x,z,a,w,d,r,g,b,y=rows.T[:,:,None]
        U=np.array([-.99,-.651,.742,1.,.968,.516,-.736,-1.])
        V=np.array([-.629,-.981,-1.,-.62,.787,.941,1.,.461])
        xx=.497*U*w*rng.uniform(.831,1.11,(n,8))
        zz=.493*V*d*rng.uniform(.833,1.1,(n,8))
        u=xx*np.cos(a)+zz*np.sin(a)
        v=zz*np.cos(a)-xx*np.sin(a)
        # The chamfer and its lower skirt break the flat glints on the crest.
        pts=[];tones=[]
        for scale,dy,light in ((1.,-.198,.41),(1.,-.041,.69),(.907,.0,1.)):
            X0=x+u*scale
            Z0=z+v*scale
            foot=sample(surface['height'],X0,Z0)
            Y0=foot+dy+y
            p=np.stack((X0,Y0,Z0),2)
            pts.append(p)
            tones.append(light*rows[:,None,5:8]*rng.uniform(.927,1.08,(n,8,1)))
        flagstones(m,np.stack(pts,axis=1),np.stack(tones,axis=1),
                   29 if j%2 else 32,2.31,depth=1.176)
    m.at()
    m.chunk=0

def compass(m):
    # The 365 engraved teeth are grouped into the twelve months of a common year.
    # Two flush, different-coloured meridians lead to the actual sight ports.
    m.chunk=2881
    home=np.asarray(ARMILLARY)
    m.at(home)
    sizes=[];positions=[];angles=[];colours=[]
    for r in (3.06,3.62,4.96,5.81,6.25,8.87,9.43):
        m.torus((0.,-.031,0.),r,.062,'7c6c50',I,123,6,**BRONZE)
    month=(31,28,31,30,31,30,31,31,30,31,30,31)
    first=0
    for j,days in enumerate(month):
        a=first*TAU/365.
        direction=ry(a)
        p=direction@Z*4.317+UP*.034
        m.torus(p,.419,.043,BRASS,I,24,5,**BRONZE)
        # Alternating round and pointed seals denote the two halves of the tide.
        for i in range(6+j%2):
            th=i*TAU/(6+j%2)
            mat=ry(th+a)
            m.box(p+mat@X*.213,(.319,.039,.122),VERDIGRIS if j%2 else BRASS,mat,**BRONZE)
        for d in range(days):
            theta=(first+d)*TAU/365.
            radius=8.379
            big=d==0
            size=.89 if big else .517 if not d%5 else .209
            angle=ry(theta)
            q=angle@Z*(radius+(.628-size)*.5)
            positions.append(q+UP*.027)
            angles.append(angle)
            sizes.append([.099 if big else .046,.073,size])
            colours.append(rgb('d79b4c' if big else '7c674b' if d%5 else 'bc8c53'))
        first+=days
    assert len(positions)==365
    m.boxes(positions,sizes,np.asarray(colours),angles,**BRONZE)
    for i,point in enumerate((VESPERS,LIGHTHOUSE)):
        u=math.atan2(point[0]-home[0],point[2]-home[2])
        dye='75c3be' if not i else 'e2a654'
        for sign in (-1.,1.):
            m.at(home,u)
            m.box((.37*sign,.042,3.518),(.044,.072,5.145),dye,mat=3,metal=.519,glow=.22)
            for j in range(4):
                m.box((.182*sign,.061,1.12+1.169*j),(.076,.084,.52),dye,ry(-.804*sign),mat=3,metal=.63,glow=.31)
            p=home+ry(u)@np.array((sign*.833,0.,6.1))
            for y in (.14,.381,1.07,2.41,2.73,3.01):
                m.at(p,u)
                m.profile([(y-.061,.114),(y-.012,.148),(y+.047,.142),(y+.074,.113)],
                          BRASS,10,**BRONZE)
        m.at(home,u)
        # Central apertures remain transparent. These beads identify a bearing
        # at grazing angles, as the little glass sight comes into view.
        for j in range(16):
            delta=j*TAU/16.
            q=rz(delta)@UP
            m.ball(q*.37+np.array([.0,2.54,6.1]),(.019,.019,.019),dye,10,mat=3,metal=.51,glow=.412)
    # Fine bracing and ivory teeth turn with their individual rings.
    for j,r in enumerate(ORBIT_RADII):
        m.at(joint=432+j)
        for k in range(12):
            a=TAU*(k+.5)/12
            v=ry(a)@Z
            o=v*(r*.823)
            m.torus(o,r*.082,r*.0072,'927448',I,18,5,**BRONZE)
            m.rod(o+v*r*.074,o+v*r*.137,.056,BRASS,6,**BRONZE)
            if k%2==0:
                m.rod(o-v*r*.071,o+v*r*.071,.047,STEEL,6,**IRON)
                m.ball(o,(.166,)*3,'eecc82',8,mat=3,metal=.647,glow=.568)
    m.at()
    m.chunk=0

def glass(m):
    m.chunk=2882
    # The meridian mark and eccentric rotate with the real bearing assembly.
    m.at(joint=462)
    front=rx(PI*.5)
    for k in range(64):
        a=TAU*k/64.
        b=rz(a)
        x=b@X
        y=b@UP
        big=k%8==0
        for face in (-1.,1.):
            p=x*1.76+Z*(.164*face)
            m.box(p,(.201 if big else .098,.042 if big else .019,.037),
                  'cba160' if k%2==0 else 'b48144',b,**BRONZE)
            if big:
                m.ball(p+Z*(.034*face),(.049,.057,.035),'65bc9d',8,metal=.442,mat=3,glow=.419)
        if k%4:continue
        for sign in (-1.,1.):
            curve=np.linspace(.0,1.,14)
            q=np.outer(.541+.84*curve,x)+np.outer(sign*.209*np.sin(curve*PI),y)
            m.path(q,.018+.013*np.sin(curve*PI),BRASS,6,**BRONZE)
            p=x*1.591+Z*(.068*sign)
            m.torus(p,.064,.012,'caaa6b',front,12,5,**BRONZE)
    for s in (-1.,1.):
        m.torus((0.,0.,.156*s),.461,.023,'e6c077',front,52,6,**BRONZE)
    m.at()
    m.chunk=0

def skycoal(m):
    # The slag rind is detached from the incandescent, rotating core.
    # Each shell has sidewalls. Light is seen only through faults and pits.
    m.chunk=2883
    m.at(joint=437)
    rng=np.random.default_rng(84413)
    m.ball((.0,.0,.0),(2.26,)*3,'e25b1c',39,mat=3,metal=.43,glow=4.19)
    def basalt(u,v):
        a=u*TAU
        b=v*PI-PI*.5
        # Symmetric, continuous at longitude zero even over two disjoint plates.
        b+=.09*np.sin(7.*a+9.*v)*np.sin(PI*v)+.028*np.sin(17.*a-14.*v)*np.sin(PI*v)
        a+=.173*np.sin(9.*b+3.*a)+.047*np.sin(16.*b+6.*a)
        axis=np.stack([np.cos(a)*np.cos(b),np.sin(b),np.sin(a)*np.cos(b)],2)
        p=axis*4.1
        fracture=np.sin(p[:,:,0]+2.31*p[:,:,2])*.26+np.cos(p[:,:,2]*4.23-p[:,:,1])*.37
        fracture+=.21*np.cos(p[:,:,1]*5.63+.866*p[:,:,0])
        return axis,fracture
    count=11
    steps=17
    for j in range(count):
        for i in range(steps):
            off=.109 if (j+i*7)%29==0 else .022
            u,v=np.meshgrid((i+np.linspace(off,1.-off,8))/steps,
                            (j+np.linspace(off,1.-off,7))/count)
            raw,grit=basalt(u,v)
            r=2.472+.117*grit+rng.uniform(-.046,.058)
            q=raw*r[...,None]
            tint=rgb('655046')*(.721+.273*grit[...,None])
            m.sheet(q,tint.reshape(-1,3),(.232,.307),mat=19,rough=.669,depth=1.24,glow=.235)
            for edge in (np.s_[0,:],np.s_[-1,:],np.s_[:,0],np.s_[:,-1]):
                m.sheet(np.stack([raw[edge]*2.159,q[edge]]),'af4f29',(.32,.14),mat=19,glow=1.67)
    # Fragments are carried around by the same pivot as the core.
    for j in range(81):
        axis=unit(rng.normal(size=3))
        k=rng.uniform(.041,.191)
        m.box(axis*rng.uniform(2.91,4.19),(k,k*1.397,k*.947),'633627',
              ry(j*.61)@rz(j*.77)@rx(j*1.27),mat=19,glow=.39)
    # The depressions left by the original impact radiate from the back of
    # the arena, below all active hurt boxes. The middle remains clear.
    home=np.asarray(STARFALL)
    m.at(home)
    for j in range(57):
        r=14.+.031*j
        a=TAU*j/57.
        if min(abs(a-PI),abs(a-1.5*PI),abs(a-.5*PI))<.213:continue
        p=(ry(a)@Z)*r
        s=rng.uniform(.091,.81)
        m.box(p-UP*.16,(1.24*s,.433,.837*s),'504842',ry(a)@rx(.368),mat=19,tile=.946,depth=1.31)
    for j in range(36):
        a=TAU*j/36.
        basis=ry(a)
        size=.814 if not j%3 else 1.359
        p=basis@Z*11.356
        m.box(p+UP*.011,(.115,.06,size),'653e2f',basis,mat=3,metal=.563)
        if not j%3:
            m.ball(p+UP*.051,(.191,.071,.171),'bd6b38',7,mat=3,glow=.457)
    m.at()
    m.chunk=0

def hearth_bands(m):
    for j,p in enumerate(HEARTHS):
        m.chunk=2891+j
        m.at(p)
        for r,y in ((.788,.173),(.638,.51),(.673,.652)):
            m.torus((0.,y,.0),r,.031,BRASS,I,46,6,**BRONZE)
        for i in range(12):
            az=TAU*i/12.
            v=ry(az)@Z
            side=ry(az)@X
            q=v*.697+UP*.321
            m.torus(q,.111,.016,'ba8f5e',ry(az)@rx(1.286),13,5,**BRONZE)
            m.rod(v*.765+UP*.17,v*.623+UP*.489,.014,'676050',5,**BRONZE)
            if i%2:
                k=v*.67+UP*.627
                for sign in (-1.,1.):
                    m.path([k,k+v*.074+UP*.115+side*sign*.069,k+v*.073+UP*.171],
                           [.019,.018,.011],ORE,5,**IRON)
        m.at(joint=441+j)
        for k in range(3):
            d=.134+k*.061
            m.torus((0.,2.119,.0),d,.009,'ffb152',ry(k*1.143)@rx(PI*.5),18,4,mat=3,glow=1.031)
    m.at()
    m.chunk=0

def oldroad(m,surface):
    m.at()
    m.zone=1
    paving(m,surface)
    glass(m)
    compass(m)
    skycoal(m)
    hearth_bands(m)

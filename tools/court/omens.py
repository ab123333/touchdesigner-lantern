"""Ground guides and strike volumes tied to the combat timeline.

The unit strip runs from Z=0 to 1 and -1 to 1 in X. Its actual cast
length, width and declination are set with the collision in vow_pose.
"""
from vestments import *


def seam(m,royal):
    # Split shock fissures follow the shoulder of the predicted strike.
    # Irregular points stay inside the safe margins at both sides.
    rng=np.random.default_rng(4941 if royal else 4873)
    glow='ffce7a' if royal else 'ff5916'
    if royal:
        for s in (-1,1):
            for j in range(11):
                z=(j+.5)/11.
                m.box((s*.955,.014,z),(.044,.029,.076),glow,**INNER)
                if j%2==0:
                    m.box((s*.884,.025,z),(.167,.019,.009),glow,ry(.04*s),**LIGHT)
        m.box((.0,.023,.5),(.036,.027,1.),glow,**LIGHT)
        for j in range(6):
            z=(j+.5)/6.
            for s in (-1.,1.):
                m.path([(.0,.035,z-.014),(.273*s,.036,z),(.0,.034,z+.014)],
                       [.002,.005,.002],glow,5,**LIGHT)
    else:
        for s in (-1,0,1):
            steps=np.linspace(.0,1.,58)
            spread=rng.uniform(.46,.974,len(steps))*s if s else rng.uniform(-.415,.415,len(steps))
            spread[1::4]=float(s)*.992
            points=np.stack([spread,np.full(len(steps),.031),steps],1)
            m.path(points,rng.uniform(.003,.012,len(steps)),glow,5,**LIGHT)
            for j in range(4,len(steps)-3,3):
                sign=s or (-1 if j%2 else 1)
                first=points[j]
                mid=(min(.949,max(-.949,first[0]-.216*sign)),.027,first[2]+.004)
                m.path([first,mid,(sign*.313,.025,first[2]+.036)],[.006,.004,.001],
                       'ffad42',5,**LIGHT)
        for s in (-1,1):
            m.box((s*.978,.012,.499),(.022,.014,.999),glow,**INNER)


def point(m,z,n):
    """Downward bronze blades hang just behind the line of the falling crown."""
    with socket(m,(.0,-.127,z)):
        h=1.171+.16*math.sin(2.31*n)
        for s in (-1.,1.):
            side=Z*.0086*s
            q=np.array([[.0,.0,.0],[-.19,.25,0.],[-.241,h*.71,.0],[-.092,h*.834,.0],
                        [.0,h*.872,.0],[.092,h*.834,.0],[.241,h*.71,.0],[.19,.25,.0],(.0,h*.553,.0)])
            q[-1]+=side
            f=np.array([(j,(j+1)%8,8) for j in range(8)])
            p=q[f]
            u=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
            if u[0,2]*s<0:u=-u
            m.add(p,np.arange(24).reshape(-1,3),u.repeat(3,axis=0),p[:,:,:2],
                  'edb968' if s<0. else GOLD,**INNER)
            m.path([(.0,.0,.0),(.19*s,.249,.0),(.241*s,h*.71,.0),(.081*s,h*.831,.0)],
                   [.002,.013,.012,.004],IVORY,n=5,**LIGHT)
            m.path([(.0,h*.787,.0),(.213*s,h*.854,.0),(.383*s,h*.787,.0),(.461*s,h*.713,.0)],
                   [.018,.022,.012,.004],GOLD,n=5,**INNER)
        m.rod((.0,h*.79,.0),(.0,h*1.121,.0),.017,IVORY,6,.006,**LIGHT)
        m.box((.0,h*.978,.0),(.126,.132,.005),GOLD,rz(PI*.25),**LIGHT)


def vapour(m,n):
    from smoke import combustion,cloud
    rng=np.random.default_rng(7629+n)
    # A molten vein with staggered, advected fire plumes. The strips run
    # in a unit length, so cancel the long axis scale while making flames.
    with socket(m,(.0,.0,.0)):
        m.spin=m.spin@np.diag([1.,1.,.0791])
        for j in range(18):
            z=(j+.5)/18.*12.637
            x=rng.uniform(-.467,.467)
            h=rng.uniform(.519,1.098)
            p=np.array([x,.0,z])
            combustion(m,p,rng.uniform(.243,.411),h,j*31+n,False,3.77,True)
            if not j%2:cloud(m,p+UP*.223,'ff8a23',.272,.921,5,3.45,51+n*67+j)
            if j<17:
                q=p+Z*.691+X*rng.uniform(-.13,.157)
                m.path([p,q*.52+p*.48+X*.238,q],[.086,.137,.037],LAVA,6,**INNER)


def celestial(m,kit,j):
    m.at(joint=101+j)
    for radius,thick,col in ((1.,.019,GLACIER),(.935,.011,AQUA),(.726,.013,GLACIER),
                             (.321,.009,AQUA),(.139,.009,GLACIER)):
        m.torus((0.,.062,.0),radius,thick,col,n=48,k=5,**LIGHT)
    for i in range(16):
        d=ry(i*TAU/16.)
        length=.224 if i%4 else .678
        m.rod(d@Z*.95+UP*.065,d@Z*(.95-length)+UP*.065,.018,GLACIER,5,.004,**LIGHT)
        m.box(d@Z*.836+UP*.064,(.071,.027,.071),AQUA,d@ry(PI*.25),**INNER)
    m.at(joint=104+j)
    # A real, coarsely fractured body. Breakaway chips turn with each
    # meteor; the angular velocity increases near the ground.
    iron(m,kit,j,scale=.624,fire='81dcff',glow=4.91)
    for i in range(14):
        a=ry(i*2.4)@rx(.277*i)
        v=a@Z
        m.rod(v*.5,v*(.771+.114*(i%3)),.053,AQUA,5,.012,**LIGHT)
        with socket(m,v*(.818+.22*(i%3)),a):
            m.dress([(0.,0.,0.)],(.076,.14,.093),'617777',cut=.019,**SHELL)
            m.rod((.0,.0,.05),(.0,.23,.03),.014,GLACIER,4,.001,**LIGHT)
    m.torus((.0,.0,.0),.734,.026,AQUA,rx(1.73+.78*j),n=29,**LIGHT)
    m.torus((.0,.0,.0),.883,.016,GLACIER,rz(1.22+.6*j),n=29,**LIGHT)


def omens(m,k):
    m.zone=1
    m.chunk=862
    for j in range(5):
        m.at(joint=91+j)
        seam(m,True)
        m.at(joint=96+j)
        for i in range(3):point(m,(i+.584)/3.03,i+j)
    for j in range(3):celestial(m,k,j)
    m.zone=0
    m.chunk=863
    for j in range(3):
        m.at(joint=107+j)
        seam(m,False)
        m.at(joint=110+j)
        vapour(m,j)
    for j in range(2):
        m.at(joint=113+j)
        for r,t,c,h in ((1.,.014,'ffbc48',.09),(.961,.008,LAVA,.149),(.937,.012,LAVA,.053)):
            m.torus((.0,h,.0),r,t,c,n=76,k=6,**LIGHT)
        for i in range(37):
            p=ry(i*TAU/37.)@Z
            m.rod(p*.976,p*1.023+(.17+.127*math.sin(13.1*i))*UP,.008,IVORY,4,.003,**LIGHT)
    m.zone=2
    m.chunk=864
    m.at(joint=115)
    # The visible crescent is located around the chest, perpendicular
    # to the player. The separate white signal in the HUD stays legible
    # if the monster turns side-on or the camera is against a gate.
    for r,t in ((1.,.009),(.973,.004)):
        m.torus((0.,.0,.0),r,t,'fffbe7',FACE,n=88,k=6,**LIGHT)
    for i in range(36):
        v=rz(i*TAU/36.)@UP
        m.rod(v*.99,v*(1.04 if i%3 else 1.126),.006,IVORY,5,.001,**LIGHT)
        if not i%6:
            m.box(v*1.056,(.043,.091,.014),IVORY,rz(i*TAU/36.),**LIGHT)
    m.at(joint=119)
    rng=np.random.default_rng(731)
    for i in range(43):
        q=unit(rng.normal(size=3))
        m.rod(q*.82,q*rng.uniform(.889,1.119),.006,IVORY if i%3 else GLACIER,4,.001,**LIGHT)
    m.at()
    m.chunk=0

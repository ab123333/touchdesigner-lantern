"""Six coastal orders and one mendicant. All fittings are real meshes.
The weapon shown by the silhouette matches the actual attack family.
"""
from grape_regalia import export
from regalia import *
import loom
import ornaments
import json
import sys
from pathlib import Path

ORDNANCE={
    'duellist':(2, .922,'73675d','3f3d39','87673f','3f2921','8c3527','c3a559'),
    'ensign':(3, .976,'938372','47413f','b99265','392e28','675536','c0af82'),
    'reaper':(4,1.15,'657579','393f43','ad8b56','192636','284351','809e9c'),
    'sacristan':(5,.93,'675851','342c29','977046','30241f','583531','bd8954'),
    'pike':(6, .941,'777770','454441','937745','302c31','4a3839','a6836c'),
    'mason':(7,1.174,'745544','413331','a17447','402e28','794129','bf6921'),
    'guide':(8,.877,'4e4438','332f29','977449','332e26','83644b','ccc08c')}

def wayfarer_hat(a,role):
    """Cloth or hammered bell brim with a closed centre and matching ribs."""
    m=a.m
    cloth=role!='duellist'
    lift=.329 if role=='guide' else .273
    r=.348 if cloth else .244
    # Fold at the welt. Taper the ripple to zero before the crown closes.
    ring=[(-.058,.989),(-.054,1.048),(-.045,1.064),(-.031,1.053),
          (-.011,1.),(.009,.861),(.026,.729),(.054,.639),
          (.078,.56),(.107,.473),(.126,.321),(.143,.108),(.147,.038)]
    def point(t,i):
        h,s=ring[i]
        ripple=.028*np.cos(2.*t+.24)+.009*np.sin(4.*t)+.006*np.sin(5.*t-.21)
        return circle(t)*(s*r)+UP*(lift+h+ripple*min(1.,s*1.14)**1.59)
    angles=np.linspace(TAU,.0,73)
    p=np.array([[point(t,i) for t in angles] for i in range(len(ring))])
    m.sheet(p,a.g if cloth else a.d,(1.32,.422),**(RAG if cloth else PLATE))
    a.rib(p[2],.0062,SUEDE if cloth else a.g,n=7,**(LEATHER if cloth else RIM))
    a.rib(p[4],.0027,PALE if cloth else a.g,n=5,**(RAG if cloth else BRASS))
    a.rib(p[8],.009,SUEDE if cloth else a.g,n=7,**(LEATHER if cloth else BRASS))
    a.rib(p[9],.0035,a.g,n=6,**BRASS)
    for j in range(12):
        t=j*TAU/12.
        rib=np.array([point(t,k) for k in range(4,13)])
        # The spars remain inside the canopy, with a small raised seam above.
        a.rib(rib-UP*.006,.007,DARK if cloth else a.d,n=5,**(LEATHER if cloth else PLATE))
        a.rib(rib+UP*.001,.0025 if cloth else .004,PALE if cloth else a.g,n=5,
              **(RAG if cloth else BRASS))
        a.pin(point(t,8)+circle(t)*.007,.008,CLAY if cloth else a.g,**BRASS)
    if cloth:
        for j in range(72):
            t=j*TAU/72.
            a.rib([point(t,2)+.003*circle(t),point(t+.016,4)+UP*.003],
                  .0018,PALE,n=4,**RAG)
    cap=UP*(lift+.144)
    m.rod(cap-UP*.008,cap+UP*.009,.035,a.d,n=27,**PLATE)
    a.disk(cap+UP*.009,UP,.029,.0047,a.g,n=23)
    m.ball(cap+UP*.018,(.021,.022,.021),a.g,16,**BRASS)


def mantle_beads(a):
    """Paired shoulder returns and knotted cords behind the devotional rings."""
    a.focus(1)
    # Each strand turns back over the shoulders. The topmost strand is
    # shorter, so it no longer ends outside the hood when the head turns.
    for i in range(3):
        t=np.linspace(-1.,1.,35)
        x=(.218-.017*i)*t
        y=.211+.063*i+(.229-.038*i)*t*t
        z=.27+.008*i-.141*t*t
        arc=np.stack((x,y,z),1)
        cap=np.array([[.218-.017*i,.444+.024*i,.10],[.191-.012*i,.456+.026*i,.018],
                      [.163-.011*i,.436+.024*i,-.091],[.112,.423+.026*i,-.147],
                      [.0,.416+.023*i,-.177]])
        strand=np.vstack((cap[::-1]*[-1.,1.,1.],arc,cap))
        a.rib(strand,.0048,'4d3026',n=6,**LEATHER)
        arclen=np.cumsum([0.]+list(np.linalg.norm(np.diff(strand,axis=0),axis=1)))
        span=np.linspace(.0,arclen[-1],1+2*round(arclen[-1]/.066))
        beads=np.column_stack([np.interp(span,arclen,c) for c in strand.T])
        for j,b in enumerate(beads[:-1]):
            finish=(j-len(span)//2)%6
            if finish==0:
                a.m.ball(b,(.0156,.0156,.0156),a.g,10,**BRASS)
            else:
                tint=('875436','764130','92532d','673f2e','6c4431')[finish-1]
                a.m.ball(b,(.0137,.0137,.0137),tint,10,**LEATHER)
        anchor=arc[len(t)//2]
        a.disk(anchor-UP*.018,X,.015,.004,a.g,n=12)
        a.disk(anchor-UP*.052,Z,.029,.006,a.g,n=19)
        a.rib([anchor-UP*.026,anchor-UP*.052],.0032,a.g)
        a.pin(anchor-UP*.052,.009,CLAY,**BRASS)


def cap(a,role):
    m=a.m
    a.focus(2)
    cloth=role in ('sacristan','guide')
    v=np.linspace(.0,1.,23)[:,None]
    u=np.linspace(-PI,PI,43)[None,:]
    t=(.77+.268*np.cos(v*1.943))*(1.-.911*v**6)
    x=(.161*t+.013*np.cos(10.*u+.316*v)*t)*np.sin(u)
    y=-.073+.421*v+.053*np.cos(u)*(1.-v)
    z=(.173*t+.007*np.cos(9.*u-.683*v))*np.cos(u)-.043*v
    if cloth:
        y+=.033*np.sin(3.*u)*v-.164*np.minimum(.0,-np.abs(np.sin(u)))**2*(1.-v)
        fold=.015*np.sin(16.*u+4.*v)*t
        front=np.clip(np.cos(u),.0,1.)
        z+=fold-.069*front**1.82
        x*=1.-.123*front
    m.sheet(np.stack((x,y,z),2),a.d,(.961,.649),**(RAG if cloth else PLATE))
    if role=='reaper':
        for sign in (-1.,1.):
            anchor=np.array([sign*.11,.18,-.091])
            base=anchor+sign*.06*X+UP*.117
            a.rib([anchor,base,base+X*sign*.051+UP*.136,base-X*sign*.017+UP*.347-Z*.096],
                  [.079,.083,.047,.003],a.d,9,steps=17,**PLATE)
            for j in range(8):
                q=base+UP*.017*j+X*sign*.031
                a.leaf(q,UP*.141+X*sign*(.137-.012*j)-Z*.071,.028*Z,a.g,curl=.39,bend=X*sign)
    if role in ('duellist','sacristan','guide'):
        wayfarer_hat(a,role)
    if role in ('pike','ensign'):
        h=.213 if role=='pike' else .141
        m.profile([(.178,.163,.179),(.23,.153,.166),(.299,.121,.138),(.331+h,.014,.031)],a.c,19,**PLATE)
        for j in range(8):
            v=circle(TAU*j/8.)
            a.rib([v*.17+UP*.184,v*.124+UP*.293,v*.021+UP*(.331+h)],[.012,.007,.004],n=6)
        if role=='ensign':
            base=UP*.423
            for j in range(19):
                a.rib([base,base+[.0,.126,-.123],base+[a.rng.uniform(-.077,.073),.108,-.261],
                       base+[a.rng.uniform(-.094,.113),a.rng.uniform(-.31,-.053),a.rng.uniform(-.51,-.194)]],
                      [.011,.024,.018,.001],a.w if j%2 else DARK,n=5,steps=12,mat=25,wind=(.36,j*.781))
    if role=='mason':
        for j in range(3):
            y=.186+.048*j
            m.profile([(y,.173,.184),(y+.061,.158,.164)],a.d if j%2 else a.c,9,**PLATE)
            a.flute(y+.008,.176,.193,.018,a.g)
    # Vacant, recessed sight slit inside a hammered face guard.
    m.profile([(.078,.124,.156),(.118,.142,.172),(.192,.14,.177),(.214,.13,.173)],DUSK,37,mat=26)
    for s in (-1.,1.):
        p=np.linspace(0.,1.,21)[None,:]
        t=np.linspace(.0,1.,13)[:,None]
        x=s*np.sin(p*1.421)*(.129+.02*t)
        z=.213-.149*p**1.416+.028*np.sin(t*3.51)*np.cos(p*3.126)+.008*np.sin(p*21.91)
        y=.107+.039*p*t-.151*(1.-t)*(1.-.681*p)
        if role=='pike':z+=.09*(1.-p)**3
        if cloth:
            y-=.046*(1.-t)**2*(1.-p**3)
            # Fold outwards before the cheek guards meet this binding.
            z+=.031*p**2*(1.-.42*t)
            x*=1.+.046*p
        q=np.stack((x,y,z),2)
        m.sheet(q,a.w if cloth else a.c,(.348,.191),**(RAG if cloth else PLATE))
        for edge in (q[0],q[:,0],q[-1]):a.rib(edge,.0051,a.g,n=4)
        if not cloth:
            for i in range(3,16,3):a.rib(q[3:10,i]+Z*.003,.0071,SOOT,n=5,**LEATHER)
        else:
            # Bound the lower fold, close its side and stitch the facing to
            # the dark hood. The backing follows the same cranial joint.
            inner=q.copy()
            inner[:,:,2]-=.009
            inner[:,:,0]*=.944
            m.sheet(inner,DARK,(.348,.191),**RAG)
            for edge,lining in ((q[:, -1],inner[:, -1]), (q[0],inner[0]), (q[-1],inner[-1])):
                m.sheet(np.stack((edge,lining)),a.d,(.237,.019),**LEATHER)
            a.rib(q[:, -1],.0069,SUEDE,n=6,**LEATHER)
            for band in (1,-2):
                row=q[band]+Z*.0036
                for k in range(1,19,2):
                    a.rib([row[k],row[k+1]],.00149,PALE,n=4,**RAG)
            loft=q[2:11,2]+Z*.003
            a.rib(loft,.0027,a.g,n=5,**RAG)
            for k in (2,5,8):
                a.rib([loft[k],loft[k]+X*(s*.009)+UP*.014,loft[k]+X*(s*.019)],
                      .0019,a.g,n=4,**RAG)
        # A narrow, sunken eyepiece follows the brow, tapering into its
        # hinge. Polished lip, tarnished inner wall and a wick in the slit.
        rim=np.array([(s*.009,.145,.186),(s*.041,.151,.182),
                      (s*.077,.153,.163),(s*.111,.157,.128)])
        arc=path_lerp(rim,15)
        a.rib(arc,np.interp(np.linspace(0.,1.,15),[0.,.43,1.],[.008,.014,.006]),a.g,n=8)
        a.rib(arc+Z*.0067,.0083,SOOT,n=7,**LEATHER)
        a.rib(arc[2:12]+Z*.014,[.001,.002,.003,.003,.004,.004,.003,.002,.002,.001],
              a.eye,n=5,mat=3,glow=.773)
        a.pin((s*.116,.159,.125),.0107,a.g)
        a.rib([(s*.007,.19,.19),(s*.073,.202,.168),(s*.14,.177,.074),(s*.153,.144,-.036)],
              [.017,.023,.012,.023],a.g,n=7,steps=13)
        if role!='mason':
            for j in range(3):
                line=[(s*(.137+.011*j),.167,.056-.04*j),
                      (s*(.164+.011*j),.016,.079-.026*j),
                      (s*(.186+.017*j),-.131+.057*j,.047-.041*j)]
                a.rib(line,[.021,.026,.011],a.d,n=6,**LEATHER)
                a.pin(line[-1],(.021,.03,.017))
    a.disk((.0,.178,.0),UP,.17,.011,a.g)
    a.pin((.0,.194,.19),(.017,.026,.013),a.g)
    a.rib([(.0,.195,.189),(.0,.168,.197),(.0,.111,.211)],
          [.013,.008,.0047],a.g,n=7)
    if role in ('pike','ensign'):
        # Seat the plume in a ferrule, closing the apex of the conical helm.
        m.rod(UP*(.324+h),UP*(.341+h),.033,a.g,17,.023,**BRASS)
    if role=='mason':
        m.rod(UP*.341,UP*.354,.155,a.d,24,.143,**PLATE)
        a.flute(.35,.148,.148,.009,a.g)
        for k in range(14):
            a.pin(UP*.34+circle(k*TAU/14.)*.158,.0115)

    if role in ('sacristan','guide'):
        mantle_beads(a)

def lance(a,role):
    a.focus(15)
    m=a.m
    height=1.347 if role in ('pike','ensign') else 1.096
    if role=='guide':height=.933
    radius=.043 if role=='mason' else .031
    m.rod(UP*-.729,UP*height,radius,'55402b',9,mat=7,tile=.611)
    m.rod(UP*-.784,-UP*.649,radius*1.294,a.g,8,**PLATE)
    for j in range(15):
        y=-.218+j*.036
        m.rod(UP*y,UP*(y+.032),radius*1.149,SUEDE if j%3 else DARK,7,**LEATHER)
    for y in (-.312,.267,.461,height-.241,height-.109,height-.01):
        m.rod(UP*y,UP*(y+.039),radius*1.447,a.g,9,**BRASS)
    top=UP*height
    if role in ('pike','ensign'):
        for sign in (-1.,1.):
            for face in (-1.,1.):
                row=np.array([[-.027,.021],[.104,.079],[.221,.068],[.421,.002]])
                t=np.array([.0,.631,.843,1.])
                u=sign*np.outer(row[:,1],t)
                v=row[:,0,None]+height+np.zeros_like(t)[None,:]
                z=face*.023*(1.-t)*np.array([.623,1.,.878,.044])[:,None]
                m.sheet(np.stack((u,v,z),2),a.c,(.119,.481),**PLATE)
            q=top+X*sign*.062
            a.rib([q,q-UP*.097+X*sign*.031,q-UP*.192+X*sign*.097],[.026,.02,.002],n=6)
        if role=='ensign':
            u,v=np.meshgrid(np.linspace(0.,1.,21),np.linspace(.0,1.,22))
            p=np.stack((.041+.611*u,.0-.274*v-.118*u+.061*np.sin(u*17.)*u*u*v,
                        .094*np.sin(7.23*u+v)*u),2)+top-UP*.041
            m.sheet(p,a.w,(.574,.719),mat=116,rough=.863,at3=np.stack([u*.233,v],2).reshape(-1,2))
    elif role=='reaper':
        a.rib([top-UP*.216,top,top+UP*.236],[.057,.083,.004],n=8)
        for sign in (-1.,1.):
            t=np.linspace(-1.,1.,27)[:,None]
            u=np.array([.0,.217,.427,.847,.979,1.])[None,:]
            span=.331 if sign>0 else .243
            for face in (-1.,1.):
                z=span*(.144+u*(.719+.216*t*t))
                y=t*(.051+.237*u)
                x=face*.049*(1.-u**2)+0.*t
                p=np.stack((x,y,z*sign),2)+top
                m.sheet(p,a.c,(.347,.611),**PLATE)
                a.rib(p[:,-2],.0061,'abaca3',n=5)
                a.rib(p[:,2],.005,a.g,n=4)
        a.disk(top+X*.044,X,.061,.013,a.g)
    elif role=='mason':
        for s in (-1.,1.):
            m.rod(top+Z*.011*s,top+Z*s*.303,.141,a.d,8,.167,**PLATE)
            for h in (.072,.217,.271):
                a.disk(top+Z*s*h,Z,.173,.022,a.g,n=11)
            for i in range(8):
                p=rz(i*PI/4.)@UP*.113+top+Z*s*.289
                m.rod(p,p+Z*s*.099,.052,a.c,6,.004,**PLATE)
    else:
        a.disk(top+UP*.066,Z,.104,.021,a.g)
        a.pin(top+UP*.077,.057,'bd7e3e',mat=3,glow=1.49)
        for k in (-1.,1.):a.rib([top,top+X*k*.093-UP*.048,top+X*k*.133+UP*.062],
                                    [.023,.014,.003],a.g,n=6,steps=9)

def cutlass(a,hand,reach):
    a.focus(hand)
    m=a.m
    m.rod(-UP*.195,UP*.153,.028,DARK,9,**LEATHER)
    a.pin(-UP*.206,.046,a.g)
    for s in (-1.,1.):
        a.rib([UP*.124,UP*.13+X*.147*s,UP*(.124+.076*s)+X*.184*s],
              [.036,.016,.009],a.g,n=7,steps=11)
        t=np.linspace(.0,1.,21)[:,None]
        u=np.array([-.92,-.73,-.314,.0,.471,.74,1.])[None,:]
        x=.061*(.983+.226*np.cos(8.*t))*np.maximum(.012,1.-t**9)*u+.137*t*t
        y=.116+reach*t+.033*u*t
        z=s*(.006+.014*np.cos(u*1.671))*(1.-.84*t**6)
        p=np.stack((x,y,z),2)
        m.sheet(p,a.c,(.151,1.667),**PLATE)
        a.rib(p[:,-1],.005,'b3b5af',n=4)
        a.rib(p[:,2]+Z*s*.004,.0041,a.g,n=4)

def targe(a,role):
    a.focus(16)
    m=a.m
    if role=='duellist':
        cutlass(a,16,.531)
        return
    if role=='guide':
        a.rib([(.0,-.013,.0),(.0,.123,.061),(.0,.151,.137)],[.061,.041,.027],SUEDE,7,**LEATHER)
        return
    if role=='sacristan':
        a.chain([[.0,.01,.0],[.0,-.229,.079]],.021,.006,n=9)
        origin=UP*(-.423)+Z*.08
        m.profile([(-.538,.123),(-.461,.135),(-.273,.116),(-.221,.036)],a.d,15,z=.08,**PLATE)
        for j in range(11):
            q=origin+ry(j*TAU/11)@Z*.14
            a.rib([q-UP*.102,q+UP*.077,q+UP*.151],[.014,.01,.006],a.g,n=6)
            a.pin(q,.016,'ed9847',mat=3,glow=2.07)
        a.disk(origin-UP*.117,UP,.131,.023,a.g)
        return
    m.rod((0.,-.098,.0),(0.,.126,.0),.03,OLD_TONE,8,mat=7)
    wide=role in ('reaper','mason')
    v=np.linspace(-1.,1.,34)[:,None]
    u=np.linspace(-1.,1.,27)[None,:]
    d=.314 if wide else .231
    width=(1.001-abs(v)**4)**.289 if wide else np.sqrt(np.maximum(.004,1.-v**2))
    width*=1.+.286*np.minimum(.0,v)
    x=u*d*width
    y=v*(.516 if wide else .263)-.043*x*x/d**2
    z=.073+.127*(1.-x*x/d**2)+.017*np.cos(v*3.61+2.)
    p=np.stack((x,y,z),2)
    m.sheet(p,a.w,(.669,.917),mat=7,rough=.794)
    m.sheet(p-Z*.048,DARK,(.671,.938),mat=7,rough=.817)
    for edge in (p[0],p[-1],p[:,0],p[:,-1]):
        m.sheet(np.stack((edge,edge-Z*.048)),a.d,(.482,.123),**PLATE)
        a.rib(edge,.019,a.g,n=6)
        for q in edge[3::5]:a.pin(q+Z*.021,.014,a.g)
    a.disk((.0,.0,.218),Z,.119,.017,a.g)
    a.pin((.0,.0,.228),(.086,.086,.058),a.d,**PLATE)
    for i in range(9):
        theta=TAU*i/9.
        q=rz(theta)@UP
        a.leaf(q*.098+Z*.227,q*(.134 if wide else .078)-Z*.038,rz(theta)@X*.033,a.g,bend=Z)

OLD_TONE='543627'
def watchman(role):
    slot,scale,coat,dark,rim,lining,wool,eye=ORDNANCE[role]
    a=Bench('exile')
    a.hero=False
    a.m.zone=2
    a.base=152+24*slot
    a.rng=np.random.default_rng(581*slot+329)
    a.name=role
    a.g,a.d,a.c,a.w,a.eye=rim,dark,coat,wool,eye
    a.suit=Outfit(slot,scale,scale,scale,coat,dark,rim,lining,wool,eye,lining)
    a.iron=28 if slot in (2,5,7,8) else 27
    a.shoes();a.hips();a.body();a.arms()
    cap(a,role)
    if role in ('duellist','sacristan'):cutlass(a,15,.939)
    else:lance(a,role)
    targe(a,role)
    ornaments.cuffs(a)
    loom.mantle(a)
    return export(a,role)

if __name__=='__main__':
    root=Path(sys.argv[2])
    arrays={};roster={}
    for name in ORDNANCE:
        arrays[name+'_p'],arrays[name+'_f'],roster[name]=watchman(name)
    np.savez_compressed(root/'Watchmen.npz',**arrays)
    (root/'Watchmen.json').write_text(json.dumps(roster,separators=(',',':'))+'\n',encoding='utf8')

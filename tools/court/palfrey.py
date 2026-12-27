"""The tide runner: dapple-grey mare with worn travelling tack.

Metric +Y up, +Z forward. The hide spans the moving joints. Each hoof,
rein, guard, tail lock and strap is solid geometry.
"""
from saddlery import *
from chamfron import head
from courser import hide


def crest(m,rng):
    for j in range(44):
        t=(j+.51)/44.
        y=.107+.587*t
        z=np.interp(t,[.0,.248,.494,.709,.882,1.],[-.187,-.122,-.031,.056,.184,.363])
        s=1. if j%5 else -1.
        length=rng.uniform(.219,.421)*(.841+.157*math.cos(t*7.18))
        x0=.037*math.sin(t*7.14)
        pts=np.array([(x0,y,z+.031),(.043*s,y+.068,z-.043),(.119*s,y+.041,z-.114),
             (.176*s,y-length*.367,z-.18),(.227*s,y-length*.84,z-.247)])
        spray(m,rng,pts,16,(.021,.013,.036),.023,'4f4640' if j%3 else '756753',(.039,.073,.118),.938)
    m.at(joint=395)
    spray(m,rng,[(0.,.077,.06),(.0,.01,-.031),(.0,-.201,-.074),(.0,-.331,-.046),(.0,-.581,-.016)],
          218,(.091,.034,.076),.029,'58483b',(.121,.093,.117),.231)
    m.at(joint=396)
    spray(m,rng,[(0.,.114,.0),(.0,.034,-.026),(.0,-.237,-.053),(.0,-.429,-.027),(.0,-.671,-.053)],
          274,(.113,.026,.101),.027,'645243',(.156,.169,.211),1.399)

def stirrup(m, side):
    """Lay the tread across the ball of the sabaton in the saddle frame."""
    # The pose system locates the ankle, not the bottom of the boot. Both
    # soles are 106 mm below the ankle and toe out by 0.14 radians.
    ankle = np.array([side*.452, -.239, .158])
    turn = ry(side*.14)
    across, forward = turn @ X, turn @ Z
    ball = ankle + forward*.145 - UP*.106

    def local(x, y, z=.0):
        return ball + x*across + y*UP + z*forward

    # Chamfered plate and grip bars. The crowns of the ridges support the
    # shoe. A crosswise arch gives the toe clearance to pass through it.
    m.dress(local(0., -.013), (.235, .018, .086), SLATE, turn, cut=.004, **VINTAGE)
    for z in (-.031, -.0155, .0, .0155, .031):
        m.dress(local(0., -.004, z), (.215, .008, .007), BRASS_HUE, turn, cut=.0016, **PIPING)
    for z in (-.041, .041):
        seam(m, [local(-.107, -.011, z), local(.107, -.011, z)], .004, WELT, n=7)
    arch = [local(x, h) for x, h in
            [(-.109, -.012), (-.113, .053), (-.103, .121), (-.071, .168),
             (-.032, .188), (0., .19), (.032, .188), (.071, .168),
             (.103, .121), (.113, .053), (.109, -.012)]]
    bow = path_lerp(arch, 47)
    seam(m, bow, .012, '847460', n=12, **VINTAGE)
    for face in (-1., 1.):
        seam(m, bow + forward*face*.011, .0027, WELT, n=6)
        p = local(face*.11, .014)
        m.rod(p-forward*.014, p+forward*.014, .018, WELT, 16, **PIPING)
        dome(m, p+forward*.014, .0095, SLATE)
        dome(m, p-forward*.014, .0095, SLATE)
        m.torus(p+UP*.034, .013, .0032, WELT, turn, 17, 6, **PIPING)

    # Two brass cheeks carry the swivel pin. The leather runs up the
    # inside of the knee, with a folded end over the crossbar.
    for face in (-1., 1.):
        seam(m, [local(face*.034, .183), local(face*.034, .216)], .008, WELT, n=9)
    m.rod(local(-.043, .216), local(.043, .216), .0085, WELT, 12, **PIPING)
    belt = path_lerp([[side*.229, .419, .129], [side*.298, .332, .254],
                      [side*.362, .196, .333], [side*.409, .05, .311],
                      local(0., .265, -.013), local(0., .216, -.011),
                      local(0., .204), local(0., .216, .011), local(0., .268, .008)], 45)
    for k in range(-2, 3):
        seam(m, belt+across*(.009*k), .0074, SADDLE, n=8, **RUSSET)
    for k in (-1., 1.):
        seam(m, belt+across*(.022*k), .0024, 'a58556', n=5, **RUSSET)
    dome(m, local(0., .254, .016), .0068)
    m.dress(local(0., .266, .004), (.062, .013, .033), '725536', turn, cut=.003, **WROUGHT)


def cinch(m, coat, z):
    """Wrap the double girth around the sampled barrel, including its belly."""
    # The fore-aft stations are shared by all the angular samples. Use
    # their actual warped outline instead of a fixed circular band.
    axis = coat[:, 0, 2]
    edge = np.arange(coat.shape[1])
    widths = np.array([-.042, -.038, -.033, -.029, .029, .033, .038, .042])
    heights = np.array([-.003, .012, .018, .017, .017, .018, .012, -.003])
    lean = .045*np.cos(np.linspace(0., TAU, len(edge)))
    depth = z + lean[None, :] + widths[:, None]
    ix = np.searchsorted(axis, depth)
    u = (depth-axis[ix-1])/(axis[ix]-axis[ix-1])
    surface = coat[ix-1, edge] + (coat[ix, edge]-coat[ix-1, edge])*u[..., None]
    v = surface[:, :-1]
    out = unit(np.cross(np.gradient(v, axis=0), np.roll(v,-1,axis=1)-np.roll(v,1,axis=1)))
    if out[3, 0, 1] < .0:
        out *= -1.
    out = np.concatenate((out, out[:, :1]), axis=1)
    band = surface + heights[:, None, None]*out
    m.sheet(band, DARK, (5.41, .224), normal=out, **RUSSET)
    for j in (2, -3):
        seam(m, band[j], .0043, SADDLE, n=7, **RUSSET)


def satchel_strap(m, clasp, side):
    """A solid leather tongue with lined edges and a pinned buckle."""
    tongue = path_lerp([clasp-.029*X*side+UP*.144, clasp+UP*.102,
                        clasp, clasp-UP*.108, clasp-UP*.157], 26)
    a = np.linspace(.0, TAU, 17)[None, :]
    width = np.linspace(.0, 1., len(tongue))[:, None]
    taper = 1. - .58*np.maximum(.0, (width-.851)/.149)**2
    v = .009*X*side*np.sign(np.sin(a))[...,None]*np.abs(np.sin(a))[...,None]**.45
    w = .025*Z*np.sign(np.cos(a))[...,None]*np.abs(np.cos(a))[...,None]**.48
    p = tongue[:,None,:] + (v+w)*taper[...,None]
    m.sheet(p, WAVE, (.176,.393), **RUSSET)
    # The stitched tip sits above the bag, so its end is visible from below.
    for j, d in ((0,1.),(-1,-1.)):
        rim = p[j,:-1]
        cap = np.vstack([rim,tongue[j]])
        tri = [[len(rim), k, (k+1)%len(rim)] for k in range(len(rim))]
        m.add(cap, tri, np.tile(UP*d,(len(cap),1)), cap[:,(0,2)], WAVE, **RUSSET)
    for j in (2, 6):
        seam(m, p[:, j]+X*side*.001, .00165, SAND_HUE, n=5, **RUSSET)
    mount = clasp + X*side*.015
    m.torus(mount, .032, .005, WELT, rz(PI*.5), 26, 8, **PIPING)
    tack(m, mount-UP*.031, mount+UP*.013, .0039)
    m.dress(mount-UP*.058, (.018,.012,.061), BRASS_HUE, cut=.002, **VINTAGE)
    dome(m, mount-UP*.092, .0081)
    for h in (.126, .142):
        m.ball(clasp+X*side*.009-UP*h, (.002,.003,.003), TAR, 8, **RUSSET)


def saddle(m,rng,coat):
    # A double girth, wool saddle blanket with hanging fringe and stitched,
    # rounded pouches. The stirrups sit directly below the rider's feet.
    angle=np.linspace(-1.863,1.863,63)[None,:]
    v=np.linspace(-.68,.359,39)[:,None]
    h=np.clip(np.abs(angle)/1.861,0.,1.)
    z=v-.153*h*h+.044*np.cos(11.*angle)*h*h+.017*np.cos(19.*v)
    w=.408+.027*np.cos(7.33*v)+.016*np.sin(24.6*v+2.4*angle)
    # The cloth hangs from the widest point of the rump, not from a
    # cylinder through the haunch. Ease into the fold before the red welt.
    y=(.456+.026*np.cos(v*9.71))*np.cos(angle)-.048-.11*v
    rib=.383+.018*ease((z+.21)/.332)
    span=rib+.071*np.exp(-((z+.621)/.239)**2)
    span+=.005*np.cos(23.2*z+2.4*angle)
    span*=ease((np.abs(angle)-.652)/.819)
    x=np.abs(w*np.sin(angle))
    margin=np.maximum(.0,.032-np.abs(span-x))
    x=np.maximum(x,span)+margin*margin/.128
    p=np.stack((np.sign(angle)*x,y,z),2)
    c=np.tile(rgb(PAD),(*p.shape[:2],1))
    c[:,[0,1,3,-1,-2,-4]]=rgb('897953')
    c[[0,1,3,-4,-2,-1]]=rgb('8f6a39')
    m.sheet(p,c.reshape(-1,3),(2.641,1.76),**TWILL)
    for edge in (p[:,0],p[:,-1],p[0],p[-1]):seam(m,edge,.011,SADDLE,**RUSSET)
    for j,sign in ((0,-1.),(-1,1.)):
        outer=X*sign
        seam(m,p[:,j]+.009*outer,.0034,'987c4e',n=7,**RUSSET)
        for k in range(38):
            # Linked wool tufts emerge from a knot under the bound edge.
            q=p[k,j]*.5+p[k+1,j]*.5
            length=rng.uniform(.067,.143)
            tip=q-UP*length-Z*(.019+.007*math.sin(1.3*k))+outer*.009
            root=q-UP*.017+outer*.004
            m.ball(root,(.008,.012,.009),'826641',7,**TWILL)
            for strand in (-1.,1.):
                end=tip+strand*Z*.003
                seam(m,[q,root,root-UP*.017-Z*(.006+.004*strand),
                        (end+root)*.5-.002*Z*strand,end],
                        [.003,.005,.006,.0046,.0014],
                        FRINGE if strand<0. else '937956',n=5,mat=25,rough=.78,
                        wind=(.081,float(k)*.118))
    for k in (-.246,.213):
        cinch(m, coat, k)
    m.ball((.0,.391,-.081),(.319,.081,.361),SADDLE,27,**RUSSET)
    for z in (-.361,.211):
        arch=path_lerp([[-.301,.339,z],[-.153,.509,z],[.0,.548,z],[.153,.509,z],[.301,.339,z]],21)
        seam(m,arch,.064,SADDLE,n=13,**RUSSET)
        seam(m,arch+UP*.057,.011,BRASS_HUE,n=6)
    for s in (-1.,1.):
        center=np.array([s*.427,.129,-.561])
        for j in range(2):
            y=np.linspace(-1.,1.,19)[:,None]
            t=np.linspace(.0,TAU,34)[None,:]
            k=((1.061-np.abs(y)**4)**.263)
            x=.113*np.sign(np.sin(t))*np.abs(np.sin(t))**.577*k*(1.+j*.112)+s*.021*y
            z=.237*np.sign(np.cos(t))*np.abs(np.cos(t))**.619*k*(1.+j*.027)
            yy=.188*y+.026*np.cos(2.*t+.682*y)
            if j:yy=.47*yy+.141
            q=np.stack((x,yy,z),2)+center
            m.sheet(q,SADDLE if not j else '674233',(1.1,.789),**RUSSET)
            seam(m,q[0],.008,WAVE,n=5,**RUSSET)
            if j:seam(m,q[1],.0037,SAND_HUE,n=4)
        for t in (-.12,.12):
            box=center+X*s*.127+UP*.076+Z*t
            satchel_strap(m, box, s)
        stirrup(m, s)
        # The crupper and breast strap lie against the actual girth.
        crupper=path_lerp([[s*.414,.072,-.574],[s*.368,.109,-.793],[s*.236,.063,-.976],
                           [s*.046,.109,-1.047]],23)
        breast=path_lerp([[s*.372,.16,.32],[s*.382,.059,.546],[s*.353,.068,.716],
                         [s*.263,-.031,.853],[.0,-.096,.931]],27)
        for pts in (crupper,breast):
            seam(m,pts,.036,SADDLE,n=9,**RUSSET)
            for j in range(0,len(pts),3):dome(m,pts[j]+unit(pts[j])*.033,.0137)
        for k in range(6):
            i=4+k*3
            q=breast[i]
            axis=unit(q-UP*q[1])
            side=unit(np.cross(axis,UP))
            u=np.linspace(-1.,1.,9)[None,:]
            t=np.linspace(.0,1.,11)[:,None]
            h=.124+.063*math.cos(k*2.6)
            plate=q+u[...,None]*side*.069*(.931-.397*t[...,None]**4)-t[...,None]*UP*h
            plate=plate+axis*(.051+.041*(1.-u*u)*np.sin(PI*t))[...,None]
            m.sheet(plate,'726c61',(.143,.319),**WROUGHT)
            for j in (0,4,8):seam(m,plate[:,j],.0041)
            dome(m,plate[3,4],.016)
    # A single ring. The riveted clasp covers the meeting of both straps.
    m.dress((.0,-.096,.937), (.078,.073,.054), DARK, cut=.012, **RUSSET)
    m.dress((.0,-.096,.963), (.066,.054,.012), SLATE, cut=.005, **VINTAGE)
    for side in (-1.,1.):
        dome(m, (side*.022,-.095,.968), .0071)
    m.torus((.0,-.092,.969),.092,.014,WELT,rx(PI*.5),36,9,**PIPING)
    # Wool bedroll lashed down ahead of the croup.
    seam(m,[[-.376,.413,-.566],[-.217,.481,-.534],[.0,.512,-.491],
             [.217,.481,-.534],[.376,.413,-.566]],.124,'74604c',n=19,steps=25,**TWILL)
    for i in (-1.,1.):
        for x in (.192,.286):
            m.torus([x*i,.501-(x-.19)*.517,-.538],.122,.017,DARK,rz(PI*.5-i*.237),24,6,**RUSSET)
        for r in (.041,.074,.107):
            m.torus([i*.374,.412,-.567],r,.019,'786149',rz(PI*.5-i*.36),26,6,**TWILL)

def hoof(m):
    # Horn grows from a soft coronet, splaying forward towards the shoe.
    rings = [(.089,.036,.049,-.008),(.03,.052,.066,.002),
             (-.006,.066,.077,.011),(-.036,.072,.086,.019),
             (-.062,.079,.099,.026),(-.086,.086,.107,.034),
             (-.096,.085,.108,.034),(-.1,.079,.101,.034),
             (-.101,.031,.049,.032),(-.101,.002,.002,.032)]
    y,w,d,z = path_lerp(rings, 27).T[:, :, None]
    a = np.linspace(.0, TAU, 76)[None, :]
    wall = ease((.031-y)/.052)
    rate = 1.+.019*np.sin(26.*a+.6*np.sin(7.*a))*.63*wall
    q = np.stack((np.sin(a)*w*rate, y + 0.*a, z + np.cos(a)*d*rate), 2)
    c = between(rgb('594b3d'), rgb('43372f'), wall + .124*np.cos(37.*a))
    m.sheet(q, c.reshape(-1,3), (1.4, .473), **RUSSET)
    # A steel rim follows the flared edge. U shaped in plan, open at the heel.
    angle = np.linspace(-2.535, 2.535, 42)
    shoe = np.stack((.079*np.sin(angle), -.103+.001*np.cos(angle),
                     .103*np.cos(angle)+.034), 1)
    seam(m, shoe, .009, '716553', n=8, **VINTAGE)
    for pt in shoe[1:-1:4]:
        dome(m, pt+[.0,.014,.0], .0064, '655840')
    seam(m, q[6], .004, SOIL, n=6, **RUSSET)


def legs(m,rng):
    for i in range(4):
        s=1. if i%2 else -1.
        root=400+i*4
        m.at(joint=root+2)
        a=np.linspace(-1.53,1.53,23)[None,:]
        t=np.linspace(.0,1.,16)[:,None]
        w=.064-.009*np.sin(t*PI)+.003*np.cos(a*7.)
        guard=np.stack((w*np.sin(a),-.022-.201*t-.048*np.abs(np.sin(a))**2*(1.-2.*t),
                        1.36*w*np.cos(a)-.008-.018*t),2)
        m.sheet(guard,'716c5d',(.169,.25),**WROUGHT)
        for edge in (guard[0],guard[-1],guard[:,0],guard[:,-1],guard[:,11]):seam(m,edge,.004)
        for y in (-.072,-.181):
            m.torus((.0,y,-.014),.063,.012,SADDLE,I,23,6,**RUSSET)
            dome(m,(s*.063,y,.015),.011)
        spray(m,rng,[(.0,-.222,-.039),(.0,-.271,-.061),(.0,-.299,-.081),(.0,-.376,-.094)],
              64,(.053,.022,.024),.011,'847560',(.033,.037,.059),.094)
        m.at(joint=root+3)
        hoof(m)


def reins(m):
    """Articulated leather traces. Their root loops clip on to the bit rings."""
    for side, back in ((-1., (397, 398, 399, 416, 417, 418)),
                       ( 1., (419, 420, 421, 422, 423, 424))):
        for k, joint in enumerate(back):
            m.at(joint=joint)
            # The longitudinal direction stretches a little on turns. A
            # short overlap and a rounded leather knot keep the ends closed.
            t = np.linspace(-.019, 1.019, 9)[:,None]
            a = np.linspace(.0, TAU, 13)[None,:]
            shape = 4.*t*(1.-t)
            bow = (.0086,.0081,.0068,.0037,.0028,.0041)[k]
            sweep = side * (.0047,.0068,.0057,.0053,.0032,.0042)[k]
            width = .0106 + .00067*np.cos(t*TAU)
            x = .0061*np.sign(np.cos(a))*abs(np.cos(a))**.62
            z = width*np.sign(np.sin(a))*abs(np.sin(a))**.62
            q = np.stack((x + shape*sweep, .0*a-t, z + shape*bow), 2)
            m.sheet(q, SADDLE, (.083, .692), **RUSSET)
            for edge in (-1., 1.):
                line = np.stack((shape*sweep, -t, edge*width + shape*bow), 2)[:,0]
                seam(m, line, .0017, '91704b', 6, **RUSSET)
            m.ball((.0, .0, .0), (.007,.051,.0117), SADDLE, 9, **RUSSET)
            if k == 0:
                # A doubled strap and two warm rivets beside the ring.
                m.dress((.0, -.128, .0), (.021, .287, .028), DARK, cut=.004, **RUSSET)
                for s in (-1., 1.):
                    for depth in (.077, .221):
                        m.ball((s*.011, -depth, .0), (.0037,.015,.0047),
                               WELT, 8, **PIPING)


def horse(m):
    rng=np.random.default_rng(733)
    m.zone=1
    m.chunk=2771
    m.at(joint=392)
    coat=hide(m)
    saddle(m,rng,coat)
    m.at(joint=393)
    crest(m,rng)
    m.at(joint=394)
    head(m,rng)
    legs(m,rng)
    reins(m)
    m.at()
    m.chunk=0

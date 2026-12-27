"""Shared leather, thread, metal and hair geometry for the coast mare."""
from regalia import *

SILVER='b3aa97'
SADDLE='5b3d2b'
SLATE='615f59'
BRASS_HUE='8a714c'
SAND_HUE='b69962'
SOCK='73675d'
WELT='ab8750'
PAD='3d4a44'
FRINGE='817963'
WAVE='3e3530'
SOIL='463e32'
POLE='8f9085'
FLEECE=dict(mat=25,rough=.821,metal=.009,depth=.605)
RUSSET=dict(mat=26,rough=.661,depth=.757)
WROUGHT=dict(mat=27,rough=.491,metal=.619,depth=.721)
VINTAGE=dict(mat=28,rough=.493,metal=.741,depth=.916)
PIPING=dict(mat=27,rough=.327,metal=.816,depth=.369)
TWILL=dict(mat=23,rough=.879,depth=1.131)

def tack(m,p,q,r=.007,dye=WELT):
    m.rod(p,q,r,dye,7,**PIPING)

def dome(m,p,r=.012,tint=WELT):
    m.ball(p,(r,)*3,tint,9,**PIPING)

def seam(m,pts,r=.006,tint=WELT,n=5,steps=0,**kw):
    if steps:
        pts=path_lerp(pts,steps)
        if not np.isscalar(r):r=np.interp(np.linspace(0.,1.,steps),np.linspace(0.,1.,len(r)),r)
    m.path(pts,r,tint,n,**(kw or PIPING))

def spray(m,rng,p,count,root,across,dye,tip,wind=.146,fall=.0,part=.5):
    # Locks share one guide but grow individually. No crossed fur sprites.
    h=9
    t=np.linspace(0.,1.,h)[None,:,None]
    k=np.arange(count)
    thick=(k%7==0)[:,None,None]
    curve=path_lerp(p,h)
    offsets=rng.uniform(-1.,1.,(count,1,3))*root
    wiggle=rng.uniform(-.024,.024,(count,1,3))
    shift=rng.uniform(-1.,1.,(count,1,3))*tip
    random=rng.uniform(.0,TAU,(count,1,1))
    direction=t*(1.-part)+part*t*t
    mid=curve[None]+offsets*(1.-.273*t)+direction*shift+wiggle*np.sin(random+t*6.92)*(.217+t)
    mid[:,:,1]-=fall*t[0,:,0]**3
    theta=random+1.371*t
    axis=unit(np.gradient(mid,axis=1))
    v=unit(np.cross(axis,np.concatenate((np.cos(theta),np.sin(theta),np.cos(theta+.61)),2)))
    n=unit(np.cross(axis,v))
    width=across*(.397+.773*np.sin(PI*t))*(1.-t*.93)*(.491+thick*1.46)*rng.uniform(.46,1.27,(count,1,1))
    vertices=np.stack((mid-width*v,mid+width*n*.321,mid+width*v),axis=2)
    normals=unit(n[:,:,None]+v[:,:,None]*np.array([-.266,.0,.266])[None,None,:,None])
    colour=rgb(dye)*rng.uniform(.579,1.338,(count,1,1))*(.672+t*.487+.078*np.sin(random+8.3*t))
    uv=np.stack(np.meshgrid([.0,.5,1.],np.linspace(.0,1.,h)),2)
    phase=np.concatenate((np.broadcast_to(wind*t**1.7,theta.shape),theta),axis=2)
    m.add(vertices,lattice(3,h)+np.arange(count)[:,None,None]*h*3,normals,np.tile(uv,(count,1,1)),
          np.repeat(colour.reshape(-1,3),3,axis=0),tan=np.repeat(v.reshape(-1,3),3,axis=0),
          mat=112,rough=.946,at3=np.repeat(phase.reshape(-1,2),3,axis=0))


def ease(value):
    t = np.clip(value, 0., 1.)
    return t*t*(3. - 2.*t)


def between(a, b, weight):
    return a + (b - a) * np.asarray(weight)[..., None]


def coat_colour(p, tone):
    """Dapple patches in the rest frame. Warm ash centres, silvery rims."""
    x, y, z = p.transpose(2, 0, 1)
    flow = 2.66*np.sin(4.1*x - 4.7*y + 3.61*z) + 1.73*np.cos(8.*z - 4.2*x - 6.2*y)
    fur = np.sin(41.*x + 49.*z + 31.*y + flow) * np.cos(53.*z - 37.*x - 23.*y + flow)
    shade = .958 + .047*np.sin(7.2*z + 3.1*y) + .048*np.cos(y*13.6 - 8.21*x)
    # Dapples are not circular stamps. Distort the rest position with
    # three frequencies, then paint the sides of a warped cellular field.
    q = (p + .023*np.sin(17.*p + flow[..., None]) + .007*np.cos(p*41. + 1.8))*9.
    cell = np.floor(q)
    closest = np.full(x.shape, 5.)
    for u in range(-1, 2):
        for v in range(-1, 2):
            for w in range(-1, 2):
                c = cell + (u, v, w)
                phase = c @ np.array([17.113, 49.31, 21.19])
                seed = .5 + .35*np.sin(phase[..., None]*[2.817, 1.9, 4.61])
                d = np.sum((q - c - seed)**2, axis=2)
                closest = np.minimum(closest, d)
    band = np.exp(-((closest - .204)*7.1)**2) - .47
    return rgb(tone) * (shade + .066*fur + .097*band)[..., None]


def tufts(m, p, direction, colour, lengths, widths, random, side=0.):
    """Arched, tapered strips sampled from the actual hairline."""
    count = len(p)
    if not count:
        return
    along = unit(direction)
    t = np.linspace(0., 1., 5)[None, :, None]
    lateral = unit(np.cross(along, random.normal(size=(count, 3))))
    norm = unit(np.cross(lateral, along))
    sweep = norm * random.uniform(-.12, .12, (count, 1)) + side*UP
    mid = p[:, None] + lengths[:, None, None]*t*(along[:, None] + t*sweep[:, None])
    tip = lateral[:, None] * widths[:, None, None] * (.81 + .19*np.sin(PI*t)) * (1. - .981*t)
    points = np.stack((mid - tip, mid + tip), axis=2)
    n = np.broadcast_to(norm[:, None, None], points.shape)
    tint = np.broadcast_to(np.asarray(colour), (count, 3))*random.uniform(.75, 1.22, (count, 1))
    c = np.repeat(tint, 10, axis=0)
    uv = np.tile(np.stack(np.meshgrid([.0, 1.], t[0, :, 0]), axis=2), (count, 1, 1))
    m.add(points, lattice(2, 5) + 10*np.arange(count)[:, None, None], n, uv, c,
          mat=112, rough=.78)

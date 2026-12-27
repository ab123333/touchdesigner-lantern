"""One moving surface from the crest of the neck to all four fetlocks.

The torso, lower neck and four limbs are blended *before* extracting a
surface. The packed skin uses the original saddle, neck and leg transforms
supplied by court_pose.mount_pose. UE interpolates about their shared pivots.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes

from geometry import TAU, X, UP, Z, unit, rgb
from saddlery import coat_colour, between, ease


def loft(rows):
    """Each station specifies a pair of radii and the section's centre."""
    stations = np.asarray(rows)
    low, high = stations[0, 0], stations[-1, 0]
    profile = PchipInterpolator(stations[:, 0], stations[:, 1:])
    def sample(t, x, y):
        width, depth, centre = np.moveaxis(profile(np.clip(t, low, high)), -1, 0)
        level = np.hypot(x/width, (y-centre)/depth)
        return np.maximum(np.maximum(low-t, t-high), (level-1.)*np.minimum(width, depth))
    return sample


BARREL = loft([
    (-1.053,.01,.027,.039),(-1.021,.139,.217,.014),(-.937,.276,.326,.019),
    (-.788,.369,.387,.007),(-.613,.391,.4,-.018),(-.447,.342,.362,-.043),
    (-.258,.343,.366,-.062),(-.083,.376,.401,-.083),(.139,.389,.427,-.076),
    (.314,.365,.459,-.013),(.517,.363,.457,.028),(.667,.32,.404,.026),
    (.816,.268,.32,.016),(.912,.163,.221,.055),(.951,.084,.127,.083),
    (.972,.014,.047,.101)
])
NECK = loft([
    (-.15,.18,.19,.565),(.04,.262,.331,.591),(.21,.277,.387,.58),
    (.35,.25,.353,.661),(.54,.205,.306,.74),(.67,.176,.251,.801),
    (.77,.153,.199,.877),(.829,.119,.144,.947),(.881,.063,.074,.989),
    (.901,.012,.016,.994)
])

# The axes here are straight in the bind pose. The IK supplies the actual
# elbow and carpal angles, the direction of the hock and the hoof contacts.
FRONT = loft([
    (-1.244,.025,.036,.0),(-1.195,.047,.062,.002),(-1.14,.055,.072,-.009),
    (-1.081,.048,.059,-.018),(-1.,.044,.056,-.019),(-.924,.053,.066,-.009),
    (-.88,.063,.073,.0),(-.846,.057,.072,.004),(-.773,.048,.066,-.004),
    (-.672,.055,.076,-.016),(-.588,.073,.091,-.012),(-.508,.083,.102,-.006),
    (-.451,.086,.11,.003),(-.39,.091,.122,.006),(-.303,.111,.148,.005),
    (-.202,.134,.181,.002),(-.087,.146,.209,.012),(.061,.122,.207,.016),
    (.134,.087,.159,.023),(.215,.036,.073,.016),(.246,.016,.017,.009)
])
HIND = loft([
    (-1.244,.023,.03,.0),(-1.197,.048,.061,.003),(-1.143,.058,.071,-.018),
    (-1.073,.048,.062,-.019),(-.98,.046,.057,-.014),(-.899,.061,.078,-.019),
    (-.877,.067,.086,-.022),(-.844,.061,.083,-.026),(-.812,.053,.066,-.018),
    (-.77,.05,.065,-.013),(-.701,.062,.081,.019),(-.621,.076,.096,.024),
    (-.538,.094,.124,.021),(-.463,.103,.132,.005),(-.388,.119,.161,-.018),
    (-.27,.147,.189,-.022),(-.158,.171,.229,-.022),(-.006,.169,.263,-.016),
    (.114,.149,.224,-.029),(.235,.125,.176,-.044),(.328,.072,.086,-.053),
    (.344,.036,.043,-.055)
])


def merge(a, b, width):
    d = np.maximum(0., width - abs(a-b))
    return np.minimum(a,b) - d*d*(.25/width)


def bell(t):
    return np.exp(-t*t)


def field(x, y, z):
    # Dorsal crest, hollow below the jaw, brachiocephalic muscle, two
    # oblique tendons and a slight cleft between the pectoral muscles.
    lateral = abs(x)
    muscle = .025*bell((z-.54-.4*y)/.129)*bell((y-.31)/.32)
    muscle -= .008*bell((z-.69-.35*y)/.052)*bell((y-.36)/.341)
    ribs = .0062*np.sin(42.*z+12.*y)*bell((z-.037)/.35)*bell((y+.118)/.267)
    breast = .017*bell(x/.041)*bell((y+.11)/.309)
    body = BARREL(z, lateral-ribs, y)
    neck = NECK(y, lateral-muscle, z)
    back = merge(body, neck, .15)
    back += breast*ease((z-.72)/.19)
    # Distinct shoulder blades and haunches with a smooth, thick transition
    # into the barrel. Isolate the cannon bones below the carpus.
    def leg(front):
        profile = FRONT if front else HIND
        axle = .526 if front else -.623
        tendon = (.011 if front else .014)*bell((z-axle+.045)/.026)*bell((y+.694)/.157)
        ridge = .018*bell((y+.031)/.261)*bell((z-axle-.089-.531*y)/.087)
        centre = .199 + .018*bell((y+.062)/.191) + ridge + tendon
        return profile(y, lateral-centre, z-axle)
    fore, rear = leg(True), leg(False)
    limbs = np.minimum(fore, rear)
    join = .127 - .08*ease((-y-.142)/.258)
    return merge(back, limbs, join)


def joints(points, faces):
    """Diffuse each leg weight along its own side of the folded armpit.

    Geometric distance alone can pick up the opposite surface under the
    belly. Instead measure along mesh edges from the first straight reach
    of the cannon bones. Transfer the influence through the adjacent links
    in order, so no face goes straight from the trunk to the lower leg.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra

    x, y, z = points.T
    i, j, k = faces.T
    a, b = np.r_[i,j,k], np.r_[j,k,i]
    length = np.linalg.norm(points[a] - points[b], axis=1)
    graph = coo_matrix((length, (a,b)), shape=(len(points),)*2).tocsr()
    # Heat diffusion rounds out directional bias from the triangular lattice.
    inv = 1./length
    degree = np.bincount(a, inv)
    def soften(values, count=12):
        for _ in range(count):
            mean = np.bincount(a, values[b]*inv)/degree
            values = .4*values + .6*mean
        return values
    distance = dijkstra(graph, indices=np.flatnonzero(y<-.58), min_only=True)
    arc = soften(distance, 17)
    # Follow the geodesic over the armpit instead of spanning the thin
    # gap to the belly. The lateral terms taper out along the centreline.
    fore = z > 0.
    arm = np.where(fore, 400, 408) + 4*(x>0)
    neck = ease((z-.258)/.346)*ease((y-.035)/.404)
    def blend(a):
        t = np.clip(a, .0, 1.)
        # Rounded endpoint slopes, near-linear over the loaded centre.
        return .83*t + .17*ease(t)
    opposite = ease(np.clip((abs(x)-.021)/.144, .0, 1.))
    upper = blend((.571-arc)/.473)
    lower = blend((-.332-y)/.379)
    arch = ease(np.clip((abs(x)-.054)/.191, .0, 1.))
    # Convergence on the medial side of each elbow takes place later.
    depth = ease((.303-arc)/.211)
    weight1 = upper + (.33*arch+.25*depth)*(1.-upper)
    weight2 = lower*depth
    u = soften((weight1 + weight2)*ease(abs(z)/.351)*opposite, 21)
    # The distal half of a bent limb keeps the same distance from the
    # stifle across its full cross section, including the small dewclaws.
    u += (1. + lower - u)*ease((-.507-y)/.143)
    # Diffuse opposite legs with opposite signs. They cancel along the
    # centreline, making the limit independent of the width of the cleft.
    signed = soften(np.sign(x)*u, 24)
    u = np.maximum(.0, signed*np.sign(x))
    u *= ease((.035-y)/.241)*ease(abs(z)/.209)
    u *= .65 + .35*ease(abs(x)/.037)
    u += (2. - u)*ease((-.649-y)/.062)
    # Distribute the load across the deep fold behind the shoulder.
    # The chest yields more on the outer edge than at the sternum.
    web = blend((z - .046)/.578) * ease((-.082-y)/.293)
    web *= ease(abs(x)/.131)
    web += (1. + lower - web)*ease((-.506-y)/.14)
    mix = ease(z/.147)*ease((.638-z)/.188)
    mix *= ease((-.149-y)/.192)*ease((y+.686)/.123)
    u += (web-u)*mix*.607
    knee = blend((-.711-y)/.327)
    key = np.where(u>1., arm+1, np.where(u>0., arm, 392))
    weight = np.where(u>1., u-1., u)
    key = np.where(knee>0., arm+2, key)
    weight = np.where(knee>0., knee, weight)
    key = np.where(neck>0., 393, key)
    weight = np.where(neck>0., neck, weight)
    return np.column_stack((key, weight))


def extract():
    # Single closed level set. Two projections after relaxing the voxel
    # crossings remove tiny triangles while preserving the crest and fetlocks.
    step = .024
    origin = np.array([-.564, -1.308, -1.164])
    stop = (.565, .976, 1.216)
    axis = [np.arange(a, b, step) for a, b in zip(origin, stop)]
    grid = field(*np.ix_(*axis))
    p, triangles, _, _ = marching_cubes(grid, 0., allow_degenerate=False)
    p = p.astype(float)
    gradients = np.gradient(grid)
    def surface_normals():
        return unit(np.column_stack([map_coordinates(g, p.T, order=1) for g in gradients]))
    a, b, c = triangles.T
    start, end = np.hstack((a,b,c)), np.hstack((b,c,a))
    degree = np.bincount(start)[:, None]
    for i in range(3):
        mean = np.column_stack([np.bincount(start, col[end]) for col in p.T])/degree
        p += .424*(mean - p)
        n = surface_normals()
        # Estimate the directional derivative on either side of the surface.
        q = p*step + origin
        h = field(*q.T)
        den = (field(*(q+.001*n).T) - field(*(q-.001*n).T))/.002
        p -= n*np.clip(h/np.maximum(.31, den)/step, -.38, .38)[:, None]
    normal = surface_normals()
    p = p*step + origin
    assert np.isfinite(p).all() and len(p)<80000
    return p, triangles, normal


def girth_contour():
    # Survey the same implicit coat at the actual strap centres. This also
    # catches the forward girth where it passes the root of the foreleg.
    a = np.linspace(.0, TAU, 78)[None, :]
    z = np.linspace(-.352, .321, 48)[:, None]
    lo = np.zeros((len(z), a.size))
    hi = np.full_like(lo, .641)
    def sample(r):
        return np.stack((np.sin(a)*r, np.cos(a)*r-.039, z + .0*r), axis=-1)
    for _ in range(17):
        radius = (lo + hi)*.5
        inside = field(*np.moveaxis(sample(radius), 2, 0)) < 0.
        lo, hi = np.where(inside, radius, lo), np.where(inside, hi, radius)
    return sample(hi)


def hide(m):
    """Bind one connected skin, leaving the hooves and plate armour rigid."""
    p, f, normal = extract()
    x,y,z = p.T
    coat = coat_colour(p[None], '989387')[0]
    coat *= (1. + .112*normal[:,1] - .09*bell((z-.29)/.89))[:,None]
    coat *= (1. - .184*bell((z-.472-.551*y)/.119)*ease((y-.123)/.527))[:,None]
    leg = ease((-y-.131)/.614)
    sock = ease((-y-.969+.023*np.sin(33.*x + 21.*z))/.159)*((x*z)>0)
    coat = between(coat, rgb('514941'), leg*.823)
    coat = between(coat, rgb('a29987'), sock)
    # Fur lies towards the rump at the shoulder, then down at the leg.
    u = x*.816 + y*.852 - .62*z + .013*np.cos(14.6*y + 7.4*z)
    v = z + .456*y + .23*x
    uv = np.stack((u + leg*(z+.497*x-u), v + leg*(y-v)), axis=1)
    tan = unit(.816*X+.852*UP-.62*Z + leg[:, None]*(-.319*X-.852*UP+1.62*Z))
    m.add(p, f, normal, uv, coat, tan=tan, mat=121, rough=.797, at3=joints(p, f))
    return girth_contour()

"""Grey mare's head in the animated poll frame. Measurements are in metres.

The skull, jaw, nostril pockets, lower lip and chin form one closed surface.
The brow plate, noseband and cheeks are offset from that same surface.
"""
from scipy.interpolate import PchipInterpolator

from saddlery import *


COAT = dict(mat=121, rough=.782)


AXIS = unit(.755*Z - .656*UP)
RIDGE = unit(.755*UP + .656*Z)
# Poll to lip along AXIS. Half width, upper and lower sagittal profiles.
PROFILE = np.array([
    [-.15, .009, .047, .029], [-.107, .087, .105, -.053],
    [-.038, .131, .159, -.116], [.056, .156, .183, -.181],
    [.162, .173, .196, -.209], [.239, .178, .19, -.208],
    [.309, .168, .181, -.193], [.403, .147, .153, -.143],
    [.49, .122, .139, -.116], [.583, .106, .132, -.102],
    [.67, .115, .124, -.117], [.727, .114, .124, -.119],
    [.772, .119, .111, -.122], [.826, .098, .082, -.107],
    [.855, .061, .061, -.057], [.864, .025, .028, -.025],
    [.866, .005, .008, -.006]
])
PROFILE_AT = PchipInterpolator(PROFILE[:, 0], PROFILE[:, 1:], extrapolate=False)


def bell(x):
    return np.exp(-x*x)


def lanes(length, angle):
    length, angle = np.broadcast_arrays(length, angle)
    width, top, low = np.moveaxis(PROFILE_AT(length), -1, 0)
    sine, cosine = np.sin(angle), np.cos(angle)
    z = length
    h = .5*(top + low + (top - low)*cosine)
    # Hollow below the cheekbone and a gentle bulge over the jaw muscle.
    cheek = bell((length - .219)/.194)
    hollow = bell((h + .039 - .31*(length - .276))/.047)*cheek
    eye = bell((length - .24)/.101)*bell((h - .063)/.054)
    brow = bell((length - .247)/.09)*bell((h - .119)/.024)
    bone = bell((h - .013 + .049*bell((length - .313)/.071))/.018)*bell((length - .401)/.137)
    jaw = bell((h + .114)/.071)*cheek
    width = width + .019*jaw - .013*hollow - .014*eye + .011*brow + .007*bone
    # Paired tear-shaped nasal chambers with a thin asymmetric outer wing.
    # Vary depth and flare, keeping the bridge between the chambers.
    phi = np.abs((angle + PI) % TAU - PI)
    v = (length - .757)/.049
    u = (phi - 1.016 + .275*v - .075*v*v)/.269
    r = np.hypot(v, u*np.clip(1. - .292*v, .66, 1.44))
    cavity = ease((1.03 - r)/.52)
    lip = bell((r - 1.1)/.293)
    fold = bell((r - 1.51)/.193)*ease(.5 - .8*u)
    muscle = bell((length - .716)/.109)*bell((phi - 1.1)/.76)
    relief = .011*muscle + .0075*lip - .034*cavity - .004*fold
    # Light pressure where the bit sits, an actual fold at the lip cleft.
    line = h + .018 + .12*(length - .712) - .008*bell((length - .592)/.063)
    slit = ease((length - .565)/.063) * bell(line/.009)
    end = ease((length - .714)/.145)
    chin = ease((-h - .016)/.059) * end
    relief += .008*bell((line-.014)/.009)*end - slit*.013*(1. - .61*end)
    relief -= .006*ease((length - .561)/.08)*bell((line+.076)/.016)
    x = sine*(width + relief)
    h += relief*cosine
    z = z - .037*chin + .014*end*bell((h - .014)/.037) - end*slit*.024
    points = x[..., None]*X + h[..., None]*RIDGE + z[..., None]*AXIS
    return points, r, slit, eye, line


def face(longitude, angle, offset=.0):
    """Position on the living surface measured from the poll."""
    p = lanes(longitude, angle)[0]
    radial = X*np.sin(angle)[..., None] + RIDGE*np.cos(angle)[..., None]
    return p + np.asarray(offset)[..., None]*radial


def muzzle(m, rng):
    # Concentrate rings at the mobile lips and nose. The two fans close the
    # tiny residual openings with off-centre, colour-matched cap vertices.
    l = np.r_[np.linspace(-.15, .56, 69, endpoint=False),
              np.linspace(.56, .812, 81, endpoint=False),
              np.linspace(.812, .866, 24)][:, None]
    a = np.linspace(-PI, PI, 217)[None, :]
    p, radius, slit, eye, line = lanes(l, a)
    tone = coat_colour(p, '969185')
    side = np.abs(a)
    mask = bell((side - 1.257)/.519)*bell((l - .237)/.138)
    bone = bell((side - 1.79 + .117*np.cos(26.*l))/.098)*bell((l - .31)/.238)
    tone *= (1. - .219*mask - .098*bone)[..., None]
    # Dark skin shows through at the eye sockets, soft muzzle and chin.
    nose = ease((l - .542 + .019*np.sin(3.*a) + .007*np.sin(15.*a + l*27.))/.187)
    shade = .941 + .029*np.sin(29.*a + l*61.) + .031*rng.uniform(-1., 1., radius.shape)
    c = between(tone, rgb('433d3a')*shade[..., None], nose)
    c = between(c, rgb('322d29'), eye*.86)
    c = between(c, rgb('1e1919'), ease((1.07 - radius)/.49))
    c = between(c, rgb('2a2322'), slit)
    c *= (1. + .137*bell((radius - 1.128)/.202))[..., None]
    n, _ = grid_normal(p)
    if n[41, 137, 0] < 0.:
        n *= -1
    n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
    c[:, -1] = c[:, 0]
    uv = metric_uv(p, .482)
    m.sheet(p, c.reshape(-1, 3), normal=n, uv=uv, **COAT)
    for i, sign in ((0, -1.), (-1, 1.)):
        ring = p[i, :-1]
        centre = ring.mean(0)
        count = len(ring)
        vertices = np.vstack((ring, centre))
        indices = np.stack((np.arange(count), np.roll(np.arange(count), -1), np.full(count, count)), 1)
        tex = np.stack((vertices @ X, vertices @ RIDGE), 1)
        colours = np.vstack((c[i, :-1], c[i, :-1].mean(0)))
        m.add(vertices, indices, np.tile(sign*AXIS, (count+1, 1)), tex, colours, **COAT)
    for s in (-1., 1.):
        # The whiskers sit on the lower lip. Begin just inside the skin.
        v = rng.uniform(.725, .829, 71)
        a = s*rng.uniform(1.49, 2.766, len(v))
        root = face(v, a, -.0013)
        toward = .52*s*X + AXIS*.592 + rng.normal(size=root.shape)*.216 - .181*UP
        tufts(m, root, toward, rgb('a59a80'), rng.uniform(.016, .061, len(v)),
              rng.uniform(.00036, .00084, len(v)), rng, -.237)


def eye(m, side, rng):
    # Wet cornea and horizontally elongated iris under almond-shaped lids.
    sideward = side*X
    centre = face(.235, side*1.227, .002)
    ahead = unit(Z - .215*sideward - .052*UP)
    normal = unit(sideward + .218*Z + .137*UP)
    vertical = unit(np.cross(ahead, normal))*side
    def map_eye(u, v, lift=.0):
        u, v, lift = np.broadcast_arrays(u, v, lift)
        return centre + u[..., None]*ahead + v[..., None]*vertical + lift[..., None]*normal
    u = np.linspace(-1., 1., 45)[None, :]
    v = np.linspace(-1., 1., 21)[:, None]
    half = (1.0001 - u*u)**.774
    x = .046*u
    y = v*half*.0188 - .0084*u - .0021*u*u + .001*half
    q = np.sqrt((x/.045)**2 + (y/.027)**2)
    p = map_eye(x, y, .013 + .012*(1. - q*q))
    iris = np.hypot((x - .006)/.029, (y + .003)/.025)
    pupil = np.hypot((x - .004)/.0219, (y + .002)/.0094)
    c = between(rgb('281f1b'), rgb('614322'), ease((1. - iris)/.13))
    c = between(c, rgb('141313'), ease((1.13 - pupil)/.23))
    c *= (.73 + .35*ease((-y+.009)/.023))[...,None]
    n = unit(normal + x[..., None]*10.*ahead + y[..., None]*24.*vertical)
    m.sheet(p, c.reshape(-1, 3), normal=n, mat=3, rough=.212, metal=.436, depth=.014)
    for z, sign in ((0, -1.), (-1, 1.)):
        # Meet at the corners, then blend the lids out into the socket.
        t = np.linspace(.0, 1., 11)[:, None]
        r = .023 if sign < 0. else .027
        span = .046 + .034*t
        xx = u*span
        yy = y[z] + sign*t*r*half - .004*u*t
        h = .013 - .012*q[z]**2 + .004 + .008*np.sin(t*PI)*half
        skin = map_eye(xx, yy, h*(1. - t) - .036*t*t)
        pieces = between(rgb('302a27'), rgb('76695b'), t*half)
        m.sheet(skin, pieces.reshape(-1, 3), (.175, .12), **COAT)
        seam(m, p[z], .0022, '312a27', 6, **RUSSET)
        if sign > 0.:
            start = p[z, 4:-5]
            tufts(m, start, normal - .5*ahead + rng.normal(size=start.shape)*.204,
                  rgb('382c24'), rng.uniform(.012, .024, len(start)),
                  rng.uniform(.00066, .00156, len(start)), rng, .189)
    m.ball(map_eye(.009, .009, .0239), (.0033, .002, .0046), PALE, 8, mat=3, glow=.741)
    m.ball(map_eye(.014, .005, .0239), (.001, .0011, .0015), PALE, 7, mat=3, glow=.44)
    # A patch of pale guard hairs sits on the raised orbital ridge.
    length = rng.uniform(.192, .318, 83)
    angle = side*(.848 + .87*(length - .195) + rng.normal(0., .039, len(length)))
    hairs = face(length, angle, -.0008)
    tufts(m, hairs, normal*.482 - ahead + rng.normal(size=hairs.shape)*.192,
          rgb('837769'), rng.uniform(.01, .032, len(hairs)),
          rng.uniform(.00042, .00077, len(hairs)), rng, .13)

def pinna(m, side, rng):
    # Soft ear: curled open rim, fur at the inner edge, darker hollow.
    t = np.linspace(0., 1., 32)[:, None]
    u = np.linspace(-1., 1., 23)[None, :]
    radial = unit(Z + side*.556*X)
    across = unit(X - side*.556*Z)
    width = (.058*(1. - t) + .034*np.sin(PI*t)**.81)*(1. - .072*u)
    root = np.array([.094*side, .065, -.044])
    spine = root + (UP + X*.341*side + .176*Z)[None, None, :]*t[..., None]*.237
    lip = (.063*u*u - .043)*np.sin(PI*t)**.81 + .027*(1. - t)
    inner = spine + (u*width)[..., None]*across + lip[..., None]*radial
    outer = inner - ((1. - u*u)*(.042*np.sin(PI*t) + .046*(1. - t)))[..., None]*radial
    c = between(rgb('403430'), rgb('90836c'), u*u + .138*t)
    m.sheet(inner, c.reshape(-1, 3), (.267, .553), **COAT)
    c = between(rgb('a39886'), rgb('51483f'), .429*t + .434*t**4 + .137*u*u)
    m.sheet(outer, c.reshape(-1, 3), (.267, .553), **COAT)
    for k in (0, -1):
        seam(m, inner[:, k], .008*(1. - .73*t[:, 0]), '6a5c49', 7, **COAT)
        anchors = np.repeat(inner[3:27, k], 4, axis=0)
        drift = (.634 if not k else -.634)*across + UP*.572 + radial*.275
        tufts(m, anchors, drift + rng.normal(size=anchors.shape)*.318, rgb('ad9e89'),
              rng.uniform(.009, .041, len(anchors)), rng.uniform(.00049, .00141, len(anchors)), rng)
    m.ball(spine[-1, 0], (.003, .004, .004), '51483f', 8, **COAT)


def bridle(m, s):
    # The live rein starts at this exact point in mount_pose.
    bit = np.array((s*.186, -.412, .451))
    m.torus(bit, .057, .0082, WELT, rz(PI*.5), 32, 9, **PIPING)
    m.torus(bit + Z*.037, .035, .0057, BRASS_HUE, rx(PI*.5), 23, 8, **PIPING)
    tack(m, bit, bit-X*.104*s, .0097)
    # Cheek strap sweeps *behind* the eye and returns to the mouthpiece.
    ctrl = np.array([[-.048, 1.146, .013], [.043, 1.614, .008],
                     [.154, 1.972, .008], [.281, 2.022, .01],
                     [.398, 1.872, .011], [.507, 1.71, .015]])
    l, a, rise = path_lerp(ctrl, 47).T
    path = face(l, s*a, rise)
    tail = path_lerp([path[-1], (.147*s, -.349, .373),
                      bit - AXIS*.052, bit - AXIS*.026], 13)
    path = np.vstack((path, tail[1:]))
    across = unit(np.cross(unit(np.gradient(path, axis=0)), s*X))
    seam(m, path, .0116, SADDLE, 8, **RUSSET)
    for sign in (-1., 1.):
        seam(m, path + sign*.012*across, .009, SADDLE, 9, **RUSSET)
        seam(m, path + sign*.014*across + X*s*.008, .0017, WELT, 5, **RUSSET)
    for k in (12, 18, 33, 47):
        dome(m, path[k]+X*s*.013, .006)
    # Folded strap, buckle and its brass tongue.
    n = 37
    along = unit(path[n+1] - path[n-1])
    for j in (-1., 1.):
        mid = path[n] + X*s*.014 + across[n]*j*.022
        tack(m, mid - .029*along, mid + .029*along, .0041)
        mid = path[n] + X*s*.014 + along*j*.029
        tack(m, mid - .022*across[n], mid + .022*across[n], .0041)
    tack(m, path[n]+X*s*.017, path[n]+X*s*.017+along*.034, .0035)


def noseband(m):
    a = np.linspace(-PI, PI, 101)[None, :]
    v = np.linspace(-1., 1., 11)[:, None]
    l = .531 - .035*np.cos(a) + v*.022
    p = face(l, a, .009 + .004*(1. - v*v))
    m.sheet(p, SADDLE, (1.49, .093), **RUSSET)
    for j in (0, -1):
        seam(m, p[j], .0042, DARK, 6, **RUSSET)
    for j in (2, -3):
        seam(m, p[j], .0017, WELT, 5, **RUSSET)
    for k in range(2, 97, 4):
        dome(m, p[5, k], .0046, '846f56')


def brow_plate(m):
    # The steel floats above a padded leather liner, allowing for the band
    # across the nose. Surface coordinates also locate the studs and chase.
    v = np.linspace(.0, 1., 79)[:, None]
    u = np.linspace(-1., 1., 65)[None, :]
    t = -.042 + .704*v
    edge = (.857 - .551*v + .367*bell((t-.073)/.071)
            - .239*bell((t-.253)/.132) + .068*bell((t-.42)/.046))
    edge *= 1. - .958*ease((v-.86)/.14)
    length = t + .067*u*u*bell((v-.09)/.19) + .025*(1. - u*u)*bell(v/.144)
    a = u*edge
    lift = .017 + .021*(1. - u*u) + .006*bell(6.*u) + .0034*np.cos(PI*3.*u)
    p = face(length, a, lift)
    inside = face(length, a, .005 + .011*bell((length-.493)/.056))
    m.sheet(p, '787673', (.947, 1.937), **WROUGHT)
    m.sheet(inside, WAVE, (.753, 1.383), **RUSSET)
    for k in (0, -1):
        edge = np.stack((inside[:, k], p[:, k]))
        end = np.stack((inside[k], p[k]))
        m.sheet(edge, WAVE, (1.6, .074), **RUSSET)
        m.sheet(end, WAVE, (.8, .074), **RUSSET)
        seam(m, p[:, k], .0046, n=7)
        seam(m, p[k], .0046, n=7)
    for k in (4, 32, 60):
        seam(m, p[:, k], .0068 if k == 32 else .0021, n=7)
    for sign in (-1, 1):
        for i in (8, 14, 21, 30, 40, 50, 59, 67):
            dome(m, p[i, 32+sign*30], .0057)
        for k in (0, 1, 2):
            j = np.arange(6, 34) + k*4
            w = (np.linspace(.0, 1., len(j))**1.49*(24-k*2)).astype(int)
            q = p[j, 32+sign*(26-3*k-w)]
            seam(m, q, .00195, '988552', n=5)
    # An eclipse boss framed by two fluted wings.
    centre = p[11, 32]
    normal = unit(centre - p[11, 32-1] + .034*RIDGE)
    along = unit(np.cross(X, normal))
    normal = unit(np.cross(along, X))
    for r, w in ((.052, .0044), (.043, .0029)):
        m.torus(centre+.006*normal, r, w, WELT,
                np.column_stack((X, normal, along)), 32, 7, **PIPING)
    for k in range(11):
        a = TAU*k/11.
        q = centre + .009*normal + .03*(math.cos(a)*along + math.sin(a)*X)
        dome(m, q, .0041)
    m.ball(centre + .009*normal, (.021, .022, .023), '46615c', 12, mat=3,
           rough=.212, metal=.386)


def head(m, rng):
    # Use an independent stream for the fine hair. The original forelock and
    # fetlocks keep their seeds if the number of whiskers changes.
    fine = np.random.default_rng(3739)
    muzzle(m, fine)
    for sign in (-1., 1.):
        eye(m, sign, fine)
        pinna(m, sign, fine)
        bridle(m, sign)
    noseband(m)
    brow_plate(m)
    spray(m, rng, [[.0, .091, .0], [.0, .164, .046], [.0, .201, .139],
          [.0, .156, .19], [.0, .104, .229]], 126, (.096, .024, .031), .011,
          '57493f', (.039, .059, .031), .394)

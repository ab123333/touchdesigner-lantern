"""Bronze bell and bridge release in source-art units (+Y down, +Z forward)."""

BELL_GROUPS = ('belfry', 'bell', 'tongue', 'cable', 'windlass', 'pin')
_BELL_HINGE = (1133., 523., -76.)
_BELL_DRUM = (1305., 744., -58.)
_BELL_SHEAVE = (1242., 507., -83.)


def _bell_point(x, y, z):
    """Tilt the bell's open mouth towards the audience around its own crown."""
    from math import cos, sin
    c, s = cos(.265), sin(.265)
    return 1133.+x, 523.+(y-513.)*c-z*s, -76.+(y-513.)*s+z*c


def build_bell(m):
    from math import sin, cos, tau, pi

    wood, side, shadow = '774033', '502d30', '382331'
    iron, bronze, patina = '514044', 'ab6838', '684336'
    brass, honey, glint = 'd68d43', 'ecaa57', 'ffd686'
    black, inside = '38222a', '55302a'
    frame = 'belfry'

    # A turned profile can return along the inside to make a hollow bronze rim.
    # Distinct pigment on the cuts keeps the narrow rolled edge visible in shade.
    def casting(g, rows, dyes, closed=False):
        n = len(rows[0])
        pts = [p for row in rows for p in row]
        strips = {}
        for i, dye in enumerate(dyes):
            a, b = i*n, ((i+1) % len(rows))*n
            for j in range(n):
                k = (j+1) % n
                strips.setdefault(dye, []).append((a+j, a+k, b+k, b+j))
        if not closed:
            strips[dyes[0]].append(tuple(reversed(range(n))))
            strips[dyes[-1]].append(tuple(range(len(pts)-n, len(pts))))
        for paint, faces in strips.items():
            # Share each ring within this paint, without orphan vertices.
            remap = {}
            cells = [tuple(remap.setdefault(k, len(remap)) for k in face) for face in faces]
            m.mesh(g, [pts[k] for k in remap], cells, paint)

    def radial(a, y, r):
        return _bell_point(sin(a)*r, y, cos(a)*r)

    def turned(profile, paints, hollow=False, n=32):
        rows = [[radial(j*tau/n, y, r) for j in range(n)] for y, r in profile]
        casting('bell', rows, paints, hollow)

    # Crown, folded shoulder, flaring sound bow, turned lip and dark return.
    turned([(525, 16), (528, 22), (533, 22), (535, 17), (539, 29),
            (545, 39), (555, 48), (557, 51), (559, 51), (562, 49),
            (562, 43), (550, 35), (541, 19), (540, 12)],
           [brass, patina, black, bronze, 'a36436', 'b67642', honey, bronze,
            patina, inside, inside, inside, black])
    turned([(635, 62), (636, 68), (638, 70), (640, 70), (642, 69),
            (653, 73), (661, 77), (665, 77), (666, 75), (664, 70),
            (658, 69), (640, 62)],
           [patina, brass, honey, side, 'ae6a39', 'c58245', honey, glint,
            bronze, inside, inside, inside], True)
    # An odd number of windows places dark bronze behind the front flame.
    # Each pierced, curling fire has an outer raised border,
    # cut side walls and a separate inner surface all the way around the casting.
    # (height, sweep of centre, half-width of piercing)
    pattern = [(559, 3, .6), (564, 4, .45), (570, 1, 2.8), (578, -1, 4.2),
               (585, 2, 5), (593, 6, 5.8), (600, 6, 7), (606, 2, 9),
               (613, -2, 11), (620, -3, 10), (625, -2, 7), (630, 0, .8),
               (638, 0, .7)]

    def width(y):
        return 48.5+(y-559.)*.239

    windows = 9
    for sector in range(windows):
        theta = sector*tau/windows
        sign = -1 if sector % 2 else 1
        verts, panels = [], {}
        def face(paint, *indices):
            panels.setdefault(paint, []).append(indices)
        for y, drift, w in pattern:
            r = width(y)
            lo, hi = (sign*drift-w)/r, (sign*drift+w)/r
            # A thick gilded bevel and the recessed cut give each flame its depth.
            angles = [-pi/windows, lo-.107, lo-.04, lo, hi, hi+.04, hi+.107, pi/windows]
            for a, h in zip(angles, (0, .25, 1.85, .12, .12, 1.85, .25, 0)):
                verts.append(radial(theta+a, y, r+h))
            verts.extend(radial(theta+a, y, r-4.6) for a in angles)
        for j in range(len(pattern)-1):
            u, v = 16*j, 16*(j+1)
            for k, paint in enumerate(('996036', 'd1914f', honey, 'ac6939',
                                       bronze, 'c98747', 'a56739')):
                if k == 3 and 1 <= j < len(pattern)-2:
                    continue
                face(paint, u+k, u+k+1, v+k+1, v+k)
                face(inside, u+k+8, v+k+8, v+k+9, u+k+9)
            if 1 <= j < len(pattern)-2:
                face('874627', u+3, v+3, v+11, u+11)
                face('643226', v+4, u+4, u+12, v+12)
        for j in (1, len(pattern)-2):
            k = 16*j
            face(brass, k+3, k+11, k+12, k+4)
        for j in (0, len(pattern)-1):
            k = 16*j
            for i in range(7):
                face(patina, k+i, k+i+8, k+i+9, k+i+1)
        for dye, faces in panels.items():
            remap = {}
            cells = [tuple(remap.setdefault(k, len(remap)) for k in f) for f in faces]
            m.mesh('bell', [verts[k] for k in remap], cells, dye)

        # A raised, sharply folded wick curls back into the base of each cut.
        wick = []
        for y, x, w in ((632, 0, 5), (623, -2, 6), (614, -3, 4), (607, .5, 2.5), (599, 1, .3)):
            r = width(y)
            a = theta+sign*x/r
            wick.append([radial(a+du*w/r, y, r+h) for du, h in
                         ((-1, 0), (0, 2.3), (1, 0), (1, -4.), (-1, -4.))])
        casting('bell', wick, ['c8803f', 'df9444', 'ebaa5b', honey])
        # Secondary raised flame tongues curl across the bronze between windows.
        for d in (-1, 1):
            ribbon = [(d*.30, 579, .3), (d*.31, 591, 1.45), (d*.244, 601, 2.25),
                      (d*.258, 614, 3.45), (d*.295, 622, 2.5), (d*.199, 629, .25)]
            m.path('bell', [radial(theta+a, y, width(y)+.8) for a, y, _ in ribbon],
                   [w for _, _, w in ribbon], 'e6a456' if d > 0 else 'c17a39', n=5)
        for y, r, amp in ((549, 44., .205), (649, 72.7, .175)):
            line = [radial(theta+a*amp, y+dy, r+.28*dy)
                    for a, dy in [(-1, 2), (-.4, -2), (0, .5), (.4, -2), (1, 2)]]
            m.path('bell', line, [.45, 1.3, 1.65, 1.3, .45], brass, n=4)

    # Ring and trunnion at the top. Only the hooked strap belongs to the beam.
    m.torus('bell', _BELL_HINGE, 14.1, 3.55, bronze, n=22, k=7)
    m.torus('bell', (1133, 523, -73.6), 14.1, 1.05, honey, n=22, k=4)
    m.rod('bell', _bell_point(0, 523, 0), _bell_point(0, 531, 0), 6, patina, 9)

    # Long clapper with an independent hinge, bronze striker and folded paper sail.
    g = 'tongue'
    m.rod(g, _bell_point(0, 537, 0), _bell_point(0, 642, 0), 5., patina, 4.)
    m.egg(g, _bell_point(0, 643, 0), (18., 18., 18.), '6f3624', n=12, rings=6)
    folds = []
    for y, r, depth in ((640, 6, 3), (658, 9, 4), (687, 13, 4), (715, 19, 5), (719, 19, 5)):
        folds.append([_bell_point(x*r, y, z*depth)
                      for x, z in ((-1, .28), (0, 1), (1, .28), (1, -.28), (0, -.6), (-1, -.28))])
    casting(g, folds, [bronze, 'dc8d42', ('f0ac56', .14), ('ffdc89', .47)])
    for d in (-1, 1):
        pts = [_bell_point(0, 688, 4.4), _bell_point(10*d, 700, 3.2), _bell_point(0, 712, 5)]
        m.path(g, pts, .92, ('ffde87', .28), n=4)

    # Timber on three offset planes, with gilded wear only at the cut edges.
    def block(x, y, z, w, h, d, paint, bevel=0., group=frame):
        m.box(group, (x, y, z), (w, h, d), paint, bevel)

    def nail(x, y, z, r=3., group=frame):
        m.rod(group, (x, y, z), (x, y, z+2.), r, bronze, r*.82, n=7)
        m.rod(group, (x, y, z+2.), (x, y, z+2.9), r*.65, honey, r*.40, n=6)

    block(1039, 639, -106, 34, 294, 39, wood, 2.8)
    block(1032, 638, -85.5, 12, 211, 3, side, .8)
    block(1023, 642, -87, 2, 202, 3, bronze)
    block(1049, 622, -85.5, 3, 177, 2, '945036')
    block(1150, 503, -106, 271, 16, 29, side, 2)
    block(1150, 496, -106, 271, 2, 30, brass)
    block(1160, 510, -91, 190, 2, 2, bronze)
    block(1039, 767, -106, 72, 37, 59, side, 2.)
    block(1039, 779, -106, 89, 12, 70, iron, 2.)
    block(1039, 775, -106, 91, 3, 71, brass)
    for x, y, w, h, z in ((1039, 528, 54, 20, -103), (1039, 558, 43, 12, -103),
                           (1039, 735, 45, 23, -103), (1039, 751, 50, 9, -103)):
        block(x, y, z, w, h, 46, patina, 1.6)
        block(x, y-h*.5+1, z, w+2, 2, 47, brass)
        nail(x-w*.32, y+1, z+23)
        nail(x+w*.32, y+1, z+23)

    def corbel(x, y, z, sign, flip, size):
        # Stepped cheeks support the crossbeam on both faces. The line of the
        # scroll turns onto the corner so it catches the light on oblique views.
        def pos(dx, dy, dz):
            return x+sign*dx*size, y+flip*dy*size, z+(-dz if z < -110 else dz)
        profile = [(0, 41), (10, 39), (11, 30), (19, 28),
                   (20, 21), (29, 20), (30, 11), (39, 10)]
        rows = [[pos(0, h, -6), pos(w, h, -6), pos(w, h, 4), pos(0, h, 4)]
                for h, w in profile]
        casting(frame, rows, [iron, patina, iron, patina, iron, patina, iron])
        steps = [(-3, 0), (42, 0), (39, 10), (30, 11), (28, 19), (21, 20),
                 (20, 29), (11, 30), (10, 39), (0, 39), (0, 0)]
        m.path(frame, [pos(u, v, 4.1) for u, v in steps], 1.42, brass, n=5)
        scroll = [(3, 23), (7, 22), (9, 17), (7, 13), (10, 8),
                  (15, 7), (18, 10), (15, 14), (12, 12)]
        m.path(frame, [pos(u, v, 5.2) for u, v in scroll], 1.55, bronze, n=5)
        nail(*pos(4, 4, 4), 2.5)
    corbel(1040, 486, -80, 1, 1, 1.29)
    corbel(1032, 509, -78, -1, 1, .75)
    corbel(1250, 486, -79, 1, 1, 1.)
    corbel(1031, 783, -75, 1, -1, 1.18)
    corbel(1024, 782, -76, -1, -1, .90)
    corbel(1040, 487, -130, 1, 1, 1.26)
    corbel(1030, 783, -137, 1, -1, 1.18)

    # A leather sling encircles the beam and catches the ring at its crown.
    for i in range(3):
        x = 1127.+6*i
        sling = [(x, 510, -116), (x, 492, -118), (x, 489, -113),
                 (x, 489, -85), (x, 494, -79), (x, 502, -76),
                 (x, 510, -71), (x, 514, -75), (x, 511, -82), (x, 510, -116)]
        m.path(frame, sling, 2.83, (side, brass, patina)[i], n=6)

    # A fixed axle through the independently spinning cable pulley.
    ax, ay, az = _BELL_SHEAVE
    m.rod(frame, (ax, ay, -127), (ax, ay, -65), 5., black)
    m.rod('cable', (ax, ay, az-4), (ax, ay, az+7), 14.8, black, n=16)
    for z in (-87, -76):
        m.torus('cable', (ax, ay, z), 16.5, 2.6, bronze, n=16, k=6)
        m.rod('cable', (ax, ay, z-1), (ax, ay, z+1), 16, side, n=16)
    m.torus('cable', (ax, ay, -74), 16.5, 1., honey, n=16, k=4)
    for j in range(6):
        a = tau*j/6.
        m.rod('cable', (ax, ay, -74), (ax+14*cos(a), ay+14*sin(a), -74),
              2.5, brass, 1.6, n=5)
    nail(ax, ay, -72, 6.5, 'cable')

    # The rope is held by both drums. Its standing part stays taut while
    # the pulley and the counterwound barrel take up the locking pin's travel.
    for j in range(2):
        rope = []
        for i in range(57):
            t = i/56.
            a = j*pi + t*18*tau
            rope.append((1244.+44*t-5.6*sin(pi*t)+1.46*cos(a),
                         523.+202.*t, -81.+23.*t+1.46*sin(a)))
        m.path(frame, rope, 1.94, ('e1a155', 'b46531')[j], n=5)

    # Anchored bed and bearing cheeks behind the cat's walking plane.
    block(1305, 775, -61, 82, 15, 67, side, 2.)
    block(1305, 769, -61, 85, 4, 69, brass, 1.)
    block(1305, 779, -26, 68, 10, 3, bronze)
    for x in (1277, 1334):
        block(x, 753, -57, 9, 37, 34, iron, 1.7)
        block(x, 741, -57, 13, 17, 38, patina, 1.3)
        nail(x, 742, -37, 4.)

    g = 'windlass'
    cx, cy, cz = _BELL_DRUM
    def axle(x1, x2, r, dye, n=14):
        m.rod(g, (x1, cy, cz), (x2, cy, cz), r, dye, n=n)
    axle(1267, 1353, 6, bronze)
    axle(1283, 1328, 20, wood, 22)
    for x in (1284, 1326):
        axle(x-2, x+2, 26, patina, 20)
        m.torus(g, (x, cy, cz), 25, 2., brass, axis='x', n=20, k=5)
        for i in range(6):
            a = i*tau/6.
            m.rod(g, (x+2, cy, cz), (x+2, cy+21*cos(a), cz+21*sin(a)), 2, bronze, n=5)
    # A continuous helix makes the thread visible behind the end plates.
    winding = [(1287+i*.35, cy+21.8*cos(i*tau/15.), cz+21.8*sin(i*tau/15.))
               for i in range(106)]
    m.path(g, winding, 2.94, honey, n=6)
    axle(1341, 1351, 10, brass)
    axle(1345, 1355, 7, wood)
    block(1353, cy+16, cz, 7, 36, 8, brass, 1.25, g)
    m.rod(g, (1353, cy+32, cz), (1373, cy+32, cz), 4.7, wood, 4, n=8)
    m.rod(g, (1371, cy+32, cz), (1375, cy+32, cz), 5., honey, n=8)

    # The seat is bolted to the front rail, just behind the player's plane.
    block(1223, 789, 70, 33, 34, 8, iron, 2.)
    block(1223, 805, 70, 39, 4, 10, brass)
    for x in (1210, 1236):
        block(x, 789, 75, 4, 29, 4, bronze)
        nail(x, 795, 77, 2.5)
    for y in (785, 798):
        block(1223, y, 79, 20, 7, 10, patina, 1.25)
        block(1223, y-3, 79, 21, 2, 11, brass)
    # Ring at screen y=749, upper end of the stem captured even when unlocked.
    m.rod('pin', (1223, 748, 77), (1223, 784, 77), 4.35, brass, 4., n=8)
    m.torus('pin', (1223, 738, 77), 10.7, 2.9, honey, n=20, k=6)
    m.torus('pin', (1223, 738, 79.35), 10.8, .81, glint, n=20, k=4)
    block(1223, 750, 77, 11, 7, 10, bronze, 1., 'pin')


def pose_bell(game, place):
    """The wind reaches the striker first. The bowl recoils only on contact."""
    from math import sin, cos, exp
    import numpy as np

    def rotation(axis, angle):
        c, s = cos(angle), sin(angle)
        r = np.eye(3)
        a, b = (axis+1)%3, (axis+2)%3
        r[a, a], r[a, b], r[b, a], r[b, b] = c, -s, s, c
        return r

    time = game.blast
    idle = .016*sin(2.1*game.clock)
    if time < .27:
        swing, strike = 0., idle
    elif time < .48:
        # Accelerate into the east lip. In stage coordinates -Z rotation
        # takes a hanging clapper to screen right.
        t = (time-.27)/.21
        swing, strike = 0., idle*(1.-t*t)+.425*t*t
    else:
        t = time-.48
        swing = .146*exp(-1.52*t)*sin(8.8*t)
        strike = .425*exp(-2.02*t)*cos(13.1*t)
    tilt = rotation(0, .265)
    bowl = tilt @ rotation(2, -swing) @ tilt.T
    hinge = np.array(_BELL_HINGE)
    pivot = np.array(_bell_point(0, 538, 0))
    place('bell', pivot=hinge, r=bowl)
    place('tongue', d=(bowl-np.eye(3))@(pivot-hinge), pivot=pivot,
          r=bowl @ tilt @ rotation(2, -strike) @ tilt.T)

    # A short release, then acceleration under gravity and a small elastic stop.
    fall = min(1., max(0., (time-.705)/.145))
    t = max(0., time-.85)
    travel = 29.*fall**2-2.6*exp(-15.*t)*abs(sin(29.*t))
    place('cable', pivot=_BELL_SHEAVE, r=rotation(2, travel/16.5))
    place('windlass', pivot=_BELL_DRUM, r=rotation(0, -travel/21.8))
    place('pin', d=(0., travel, 0.))

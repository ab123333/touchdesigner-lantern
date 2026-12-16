"""Geometry for the lantern keeper. The bind pose uses room-space coordinates."""


def build_warden(m):
    import math
    import random

    sin, cos, tau = math.sin, math.cos, math.tau
    rng = random.Random(21512)
    rand = rng.uniform
    # Batch by paint and bone. All the surfaces, including the back of the cape,
    # are independent of the camera, the lighting and the projection of the shadow.
    panels = {}

    def add(a, b):
        return tuple(x+y for x, y in zip(a, b))

    def sub(a, b):
        return tuple(x-y for x, y in zip(a, b))

    def mul(a, k):
        return tuple(x*k for x in a)

    def cross(a, b):
        x, y, z = a
        u, v, w = b
        return (y*w-z*v, z*u-x*w, x*v-y*u)

    def unit(a):
        return mul(a, 1/max(1.e-9, math.sqrt(sum(v*v for v in a))))

    def shade(col, k):
        return ''.join('%02x' % min(255, round(int(col[i:i+2], 16)*k)) for i in (0, 2, 4))

    def head(p):
        x, y, z = p
        # Local +Z faces the tray. Lift the chin slightly to compensate for
        # the elevated stage camera, without rotating the neck out of its socket.
        x, z = .850*x+.527*z, -.527*x+.850*z
        return (449.+x, 229.+y-.093*z, -238.+z+.093*y)

    def post(g, vertices, faces, col):
        vs, fs = panels.setdefault((g, col), ([], []))
        base = len(vs)
        vs.extend(vertices if g == 'body' else map(head, vertices))
        fs.extend(tuple(base+k for k in face) for face in faces)

    def loft(g, rows, col, hollow=False):
        # Closed rings in increasing Y, or along a strand. End faces fan around
        # the rim, without duplicate seam vertices or degenerate pole triangles.
        n = len(rows[0])
        fs = [tuple(range(n))[::-1]]
        for i in range(len(rows)-1):
            a = i*n
            for j in range(n):
                b = a + (j+1) % n
                fs.append((a+j, b, b+n, a+j+n))
        fs.append(tuple(range(n*(len(rows)-1), n*len(rows))))
        post(g, [p for row in rows for p in row], fs[1:-1] if hollow else fs, col)

    def shape(g, rings, col, n=16):
        # Each section is (side, vertical, depth, half width, half depth).
        rows = []
        for x, y, z, w, d in rings:
            rows.append([(x+w*sin(tau*j/n), y, z+d*cos(tau*j/n)) for j in range(n)])
        loft(g, rows, col)

    def ball(g, center, radius, col, n=10, rings=6, yaw=0., roll=0.):
        w, h, d = radius
        rows = []
        for k in range(rings+1):
            t = (k/rings-.5)*3.016
            row = []
            for j in range(n):
                a = j*tau/n
                x, y, z = w*cos(t)*sin(a), h*sin(t), d*cos(t)*cos(a)
                x, y = x*cos(roll)-y*sin(roll), x*sin(roll)+y*cos(roll)
                x, z = x*cos(yaw)+z*sin(yaw), z*cos(yaw)-x*sin(yaw)
                row.append(add(center, (x, y, z)))
            rows.append(row)
        loft(g, rows, col)

    def strand(g, points, radii, col, n=6, facing=(0, 0, 1), depth=1.):
        # Sweep a polygonal cross-section along the guide. Keep the transverse
        # frame continuous through tight curls, bends in the cords and tufts.
        if isinstance(radii, (float, int)):
            radii = [radii]*len(points)
        rows = []
        axis = facing
        for i, (center, width) in enumerate(zip(points, radii)):
            tangent = unit(sub(points[min(len(points)-1, i+1)], points[max(0, i-1)]))
            lateral = cross(tangent, axis)
            if sum(x*x for x in lateral) < .001:
                lateral = cross(tangent, (1, 0, 0) if abs(tangent[0]) < .9 else (0, 1, 0))
            lateral = unit(lateral)
            axis = unit(cross(lateral, tangent))
            rows.append([add(center, add(mul(lateral, cos(j*tau/n)*width),
                                          mul(axis, sin(j*tau/n)*width*depth))) for j in range(n)])
        loft(g, rows, col)

    def mask(guides, color, n=12):
        shape('head', guides, color, n)

    # Irregular cranium, low brow, hollowed sockets and protruding jaw.
    skin, snout, cheek, lip = '963e42', 'b55346', 'a7463e', '80323b'
    deep, ink, mane = '572438', '2e1627', '352034'
    tusk, ochre = 'ffda91', 'c7894b'
    mask([(0,-55,-4,10,13), (0,-51,-6,29,29), (0,-44,-5,42,38),
          (0,-33,-4,50,46), (0,-21,-2,53,48), (0,-11,-1,54,48),
          (0,-4,-3,55,46), (0,8,-3,56,46), (0,17,0,54,47),
          (0,26,3,51,44), (0,39,7,45,39), (0,48,9,33,30),
          (0,51,10,14,20)], skin, 22)
    mask([(0,7,34,23,11), (0,13,38,29,14), (0,23,37,35,17),
          (0,30,37,32,14), (0,36,36,25,13)], cheek, 16)
    mask([(0,20,25,32,17), (0,27,32,40,21), (0,34,34,39,22),
          (0,42,33,36,20), (0,51,31,27,16), (0,54,30,15,11)], lip, 16)
    mask([(0,-22,41,4,4), (0,-13,43,9,6), (0,-4,46,8,7),
          (0,2,47,10,9), (0,9,50,17,14), (0,13,51,16,14),
          (0,17,48,9,10), (0,18,47,6,6)], snout, 14)

    for s in (-1, 1):
        def side(points):
            return [(s*x, y, z) for x, y, z in points]

        def bone(g, points, widths, col, n=7, depth=1.):
            strand(g, side(points), widths, col, n=n, depth=depth)

        def lobe(g, center, r, c, n=10, rings=6, yaw=0., roll=0.):
            ball(g, side([center])[0], r, c, n, rings, s*yaw, s*roll)

        # Sculpt the cheek's ridgeline and folds where it meets the muzzle.
        lobe('head', (36,10,29), (20,12,14), cheek, 12, 6, .55, -.13)
        bone('head', [(17,10,47),(29,11,43),(39,5,40),(50,7,28)],
             [2.4,5.,7.,1.], 'b65448', depth=.75)
        bone('head', [(45,10,37),(38,14,40),(32,17,44),(25,23,49)],
             [.65,2.4,1.8,.4], deep)
        bone('head', [(40,17,39),(35,21,42),(30,24,43)], [.3,1.1,.3], lip, 5)
        lobe('head', (14,11,52), (8,6.4,8), cheek, yaw=.14)
        lobe('head', (11,13,61.5), (5,2.4,2.4), ink, yaw=.38, roll=-.45)
        bone('head', [(6,15,64),(11,11,64),(16,10,60)], [.7,1.15,.4], 'ca6852', 6)
        bone('head', [(16,14,54),(19,18,54),(24,20,51)], [.6,1.6,.35], deep, 5)
        # The opening is an oblique almond, framed by overlapping eyelids. Only
        # the illuminated irises, pupils and glints share the blinking bone.
        lobe('head', (21,-2,41), (17.,9.7,7.9), '4b1d2a', 12, 6, .35, -.13)
        lobe('eyes', (20.8,-1,45.5), (11.7,5.9,5.8), ('ff991b',.73), 14, 7, .33, -.126)
        lobe('eyes', (21.1,-.6,46.9), (9.65,4.65,5.15), ('ffe67f',.90), 12, 6, .33, -.16)
        lobe('eyes', (20.85+s*.74,.34,52.), (2.7,3.53,1.58), '3c1422', 10, 5, .32)
        lobe('eyes', (20.6+s*.18,-1.13,53.62), (1.02,1.08,.66), ('fff8bd',.94), 7, 4)
        bone('head', [(8,2,49),(16,4.2,48),(24,4.,46),(32,1,41),(36,-4,37)],
             [1.4,1.75,1.86,2.2,.5], ink)
        bone('head', [(10,4,48),(18,6.9,46),(28,5.5,42),(38,0,36)],
             [1.,2.8,3.5,1.], lip)
        bone('head', [(8,-2,50),(16,-4,51),(25,-5.4,48),(35,-10,41)],
             [1.3,2.,2.6,1.1], ink)
        bone('head', [(8,-7,48),(15,-11,49),(27,-13,44),(39,-20,35)],
             [7.2,8.7,9.1,4.3], cheek, 9)
        # Several interleaved tufts give each eyebrow a jagged outer margin.
        bone('head', [(7,-5,52),(13,-8,55),(23,-10,53),(34,-14,49),(42,-18,41)],
             [3.1,7.,7.1,6.,1.], 'db8f6c', 8, .72)
        for k in range(3):
            x = 17 + 7*k
            y = -11 - 2*k
            z = 55 - 2.8*k
            bone('head', [(x-6,y+3,z),(x,y+1,z),(x+5,y-3,z-2),(x+9,y-8,z-5)],
                 [2.6,5.1,3.4,.26], ('cd755d','db876a','e39870')[k], 6, .56)
        bone('head', [(9,-14,50),(5,-18,47),(4,-25,45)], [1.,2.,.6], deep, 6)
        bone('head', [(10,-23,45),(15,-26,45),(25,-29,39)], [1.,2.5,.45], lip, 6)
        # Curved lower canines emerge from the mouth, casting onto the cheeks.
        bone('head', [(30,27,46),(31,24,50),(32,20,51),(34,14,51),(35,7,50)],
             [6.7,6.4,4.8,2.5,.39], tusk, 9)
        bone('head', [(30,27,46),(31,24,50)], [7.,6.3], ochre, 9)
        bone('head', [(17,21,53),(16,23,55),(15,26,55)], [2.35,1.7,.23], tusk, 6)

        # Pointed ear shells facing forward, with a rolled helix and inner bowl.
        ear = [(45,-6,4),(58,-13,1),(72,-19,-4),(68,-7,-2),
               (64,7,-3),(60,15,-2),(55,20,2),(48,14,5)]
        post('head', side(ear+[(57,1,0),(56,0,-12)]),
             [(k,(k+1)%8,8) for k in range(8)] + [((k+1)%8,k,9) for k in range(8)], deep)
        bone('head', ear+[ear[0]], [5.,4.,1.1,3.,3.1,3.5,5.,4.,4.8], snout)
        bone('head', [(51,1,4),(57,-7,3),(64,-11,2),(59,1,4),(56,10,4)],
             [1.,2.6,.8,2.,1.4], cheek, 6)
        bone('head', [(56,17,4),(56,22,6),(59,26,4),(59,25,-1),(55,18,-3)],
             1.6, ochre, 6)
        lobe('head', (58,27,2), (2.8,3.9,2.6), 'd99145', 7, 4)

        # Horn walls sweep outwards then back towards the crown. Each raised
        # growth ring is a separate annulus normal to the local tangent.
        horn = [(31,-27,18),(39,-32,20),(44,-40,19),(48,-51,17),
                (49,-60,15),(48,-68,14),(45,-77,12)]
        radii = [11.1,12.4,10.1,7.3,5.,3.1,.38]
        bone('head', horn, radii, 'd9914c', 12)
        a = side(horn)
        for k in (1,2,3,4):
            t = unit(sub(a[k+1], a[k-1]))
            strand('head', [sub(a[k],mul(t,.62)),add(a[k],mul(t,.5))],
                   [radii[k]+.94,radii[k]+.58], 'ba6a39', 12)
        bone('head', [(42,-35,31),(48,-45,26),(51,-58,21),(47,-70,16)],
             [1.28,1.02,.63,.2], 'f0b267', 5)
        bone('head', [(28,-26,18),(35,-29,19)], [14.,13.6], mane, 11)
        bone('head', [(34,-29,19),(37,-31,19)], [13.5,13.5], ochre, 11)

    # A downturned expression. The lip sits proud of the curved jaw in profile.
    line = [(-38,29,37),(-31,27,48),(-17,22,54),(0,20,57),
            (17,22,54),(31,27,48),(38,29,37)]
    strand('head', line, [.6,2.,3.5,3.9,3.5,2.,.6], ink, 7)
    strand('head', [add(v,(0,4.3,0)) for v in line], [1.,3.3,3.1,3.3,3.1,3.3,1.], 'b55448', 7)
    strand('head', [(-21,31,50),(-8,29,55),(6,28,55),(21,32,50)],
           [.2,1.65,1.37,.2], deep, 5)
    ball('head', (0,-28,45.5), (3.4,4.5,2.3), ochre, 8, 5)

    # The mane runs down the back of the head, with six locks drawing an
    # asymmetric silhouette behind the blue ear. Shorter locks break its edge.
    ball('head', (0,-17,-29), (60.,49.,51.), mane, 16, 9)
    ball('head', (-5,20,-52), (65.,61.,47.), '29182a', 14, 7)
    locks = ('372137','46263b','301b2f','51273a','392032','43243a')
    for j in range(3):
        for k in range(-4, 5):
            x = 12*k
            edge = (k/4.)**2
            y = -47+17*edge+j*18+rand(-5,3)
            z = 10.-14*edge-j*24.
            sweep = rand(-14.,8.)-10
            points = [(x*.59,y+5,z+10), (x*.97,y-9,z-10), (x*1.15-3,y-6,z-33),
                      (x*1.28+sweep*.70,y+12,z-56), (x*1.34+sweep,y+23,z-74),
                      (x*1.27+sweep*.9,y+rand(12,39),z-rand(69,91))]
            tone = rng.choice(locks)
            strand('head', points, [6.,11.,13.,11.,6.,.42], tone, 6, (0,-1,0), .78)
            if (j+k)%3 == 0:
                strand('head', [add(pt,(0.,-dy,0.)) for pt,dy in zip(points[1:],(8,10,8,4,0))],
                       [1.,1.4,1.4,1.,.21], shade(tone,1.32), 4)
    for s in (-1,1):
        for j in range(9):
            x = (53+rand(-5.,7.))*s
            y = j*8.2-19.
            strand('head', [(x*.67,y-11.,-12.), (x*1.1,y,-27.), (x*1.15-6,y+10.,-52.),
                            (x*1.07-9.,y+13.,-77.), (x*1.02-14.,y+rand(3.,26.),-rand(87.,115.))],
                   [7.,14.,13.,8.,.38], rng.choice(locks), 6, (s,0,0), .7)
        # Temple locks, tied to the outer corners of the jaw.
        for j in range(4):
            x = s*(46.+rand(-2.,4.))
            z = 13.+j*4.
            strand('head', [(x*.84,-32,z),(x,-13,z+5),(x*.97,8,z-3),
                            (x*1.1,26,z-2),(x*.98,43-j*3,z+1)],
                   [5.,8.,9.,6.,.42], rng.choice(locks), 6, (s,0,0), .64)
        strand('head', [(50*s,18,15),(51*s,29,16),(53*s,36,16)],
               [5.9,5.,4.], '462433', 7)
        strand('head', [(52*s,32,16),(53*s,35,16)], [6.8,6.3], ochre, 8)
        for k in range(3):
            strand('head', [(52*s,34,16),(54*s,45,18.+5*k),
                            ((52.+rand(-4.,7.))*s,56+4*k,12.+8*k)],
                   [3.,4.,.35], rng.choice(locks), 5)
    # Lower lip, beard pad and split chin. Short jaw whiskers meet the longer
    # central locks; roots stay embedded when the beard sways on its pivot.
    beard = ('73343a','843d40','954544','71323e','9b4745')
    ball('beard', (0,42,35), (35,19,19), beard[0], 14, 7)
    for j in range(2):
        for k in range(-6,7):
            x = k*5.4
            edge = abs(k/6.)
            y = 38.-5*j-7.*edge+rand(-2.,2.)
            z = 43.+7*j-edge*edge*14.
            drift = rand(-3.,3.)+5.*x/32.
            length = rand(22.,30.)-9.*edge
            pts = [(x*.85,y,z-4.), (x,y+4.,z+2.), (x+drift,y+length*.51,z+4.),
                   (x+drift-.8,y+length*.78,z+3.), (x+drift+1.5,y+length,z+rand(-2.,6.))]
            strand('beard', pts, [2.8,5.8,6.,4.2,.3], rng.choice(beard), 5, depth=.82)
    for side in (-1,1):
        for k in range(6):
            start = side*(33.+2.2*k)
            y = 23.-k*1.8+rand(-2.,2.)
            z = 38.-3.5*k
            strand('beard', [(start*.99,y,z-5.),(start*1.16,y+5.,z+1.),(start*1.22,y+13.,z-5.),
                             (start*1.37,y+16.+rand(-3.,4.),z-9.)],
                   [3.,6.,5.,.41], rng.choice(beard), 6)

    # The inner kimono and shoulders are always there behind the thatch. Changing
    # the head or shoulder pose cannot expose a hole between either socket.
    fabric = '3a2235'
    shape('body', [(437,250,-268,44,36), (433,264,-268,82,53),
                   (429,282,-270,117,77), (412,307,-277,159,100),
                   (403,347,-280,179,113), (408,405,-281,180,116),
                   (413,459,-282,189,126), (420,502,-284,185,121),
                   (423,589,-283,201,136), (423,651,-283,219,145),
                   (423,666,-283,208,131)], fabric, 28)
    ball('body', (444,283,-256), (60,59,52), deep, 12, 7)
    for c in ((285,334,-234), (537,345,-235)):
        ball('body', c, (61.,49.,48.), fabric, 12, 7)

    # A mantle of interleaved rice-straw shingles, laid around the entire
    # elliptical torso. The raised apex on each stalk catches the lantern key.
    # Course section: shoulder level, hem level, centre X, inner and outer radii,
    # length of the V cut at the throat, number of braided bundles.
    courses = ((503.,629.,420.,185.,129.,228.,157.,24.,76),
               (412.,546.,413.,174.,119.,228.,156.,20.,76),
               (335.,482.,402.,171.,122.,239.,157.,34.,81),
               (263.,404.,405.,154.,138.,239.,169.,81.,83))
    throat = .375
    def shell(course, a, t, off=0., dy=0.):
        y, hem, cx, rx, rz, ox, oz, v, count = course
        notch = max(0., 1.-abs((a-throat+math.pi)%tau-math.pi)/.93)
        rise = notch*v*(1.-.70*t)
        x = cx+(rx+(ox-rx)*t+off)*sin(a) + (12. if v>70. else 0.)*(1.-t)
        z = -280.+(rz+(oz-rz)*t+off)*cos(a)
        if v > 70.:
            # Arch the yoke over the forward shoulder. The lining, straw,
            # stitches and braid all follow the same raised contour.
            shoulder = max(0., (cos(a-.93)-.70)/.30)
            z += shoulder**2 * max(0., 47.-83.*(t-.35)**2)
        return (x,y+rise+(hem-y)*t+dy+6.*sin(a*3.+1.),z)

    for level, course in enumerate(courses):
        count = course[-1]
        # Dark woven underskirt, visible inside the notches between the reeds.
        rows = [[shell(course,j*tau/32,t,-7.) for j in range(32)] for t in (.0,.26,.72,.91)]
        if level == 3:
            # Fold the top course onto itself instead of capping across the open neck.
            rows.extend([[shell(course,j*tau/32,t,-19.) for j in range(32)]
                         for t in (.91,.50,.0)])
            rows.append(rows[0])
        loft('body', rows, ('4b292a','53302a','623324','733920')[level], hollow=level==3)
        for j in range(count):
            a = tau*(j+.35*level)/count
            drift = rand(-.037,.037)
            angle = a+drift
            end = rand(.87,1.19)
            split = rand(-.11,.11)
            offset = rand(-3.,4.)
            hue = rng.choice(('91502a','ae652e','a85a2c','9a4e27','b56e38','905435','b3652e'))
            tone = shade(hue,(.63,.72,.83,.95)[level])
            half = rand(.57,.79)*tau/count
            def bundle(t, w, depth):
                # The bevel has full thickness and a shallow asymmetric fold.
                q = angle+drift*(t-.4)
                return [shell(course,q-w,t,depth-1.),
                        shell(course,q+w*.18,t,depth+3.),
                        shell(course,q+w,t,depth+.4),
                        shell(course,q+w,t,depth-3.),
                        shell(course,q-w,t,depth-4.)]
            tip = bundle(end, half*.66,offset+3.)
            for k, d in enumerate((split,-.03,-split,-split,split)):
                tip[k] = add(tip[k], (0.,94.*d,0.))
            loft('body', [bundle(.0,half*.78,offset),bundle(.48,half,offset+4.),
                          bundle(end-.17,half*.91,offset+2.),tip],tone)
            if j%3!=0:
                # Frayed, staggered inner fibres. The raised ridges are actual
                # slivers with a shaded reverse side, visible in profile as well.
                phase = rand(.13,.36)
                q = angle+rand(-.45,.45)*half
                t = rand(.7,1.13)
                path = [shell(course,q+drift*(u-.4),u,offset+7.) for u in (phase,.55,t)]
                strand('body',path,[1.,rand(1.45,2.9),.27],shade(tone,rand(.86,1.31)),4,
                       (sin(q),0.,cos(q)),.46)
    # Bound collar travels over both shoulders and dips at the breast knot.
    shawl = courses[-1]
    path = [shell(shawl, throat-1.63+j*3.26/32,.045,10.) for j in range(33)]
    strand('body',path,10.8,'72371f',8)
    strand('body',[(x,y-4.,z+6.) for x,y,z in path],4.7,'c0753a',6)
    # Stitches on the yoke are staggered rather than repeated from a texture.
    for s in (-1,1):
        # Stop the left seam before the armhole of the raised sleeve.
        crosses = 5 if s < 0 else 7
        selvedge = [shell(shawl,throat+s*(.04+.103*j),.30,11.) for j in range(2*crosses+1)]
        strand('body',selvedge,2.25,'96232a',6)
        for j in range(crosses):
            a = throat+s*(.18+j*.194)
            for d in (-1,1):
                pts=[shell(shawl,a+d*q*.04,.30+q*.122,15.-6.*abs(q)) for q in (-1,0,1)]
                strand('body',pts,[1.2,1.9,1.2],'b43629',5)


    # Layered, dark kimono lapels and a pair of hard-wearing shoulder bindings.
    for s in (-1,1):
        cuff = [(433+95*s,262,-259),(434+106*s,275,-208),
                (435+93*s,292,-174),(442+69*s,307,-160),(454+33*s,329,-152),
                (461-7*s,348,-149)]
        strand('body',cuff,[17.,17.,18.,16.,13.,11.], '58293b', 8, depth=.69)
        strand('body',[add(p, (0.,-4.,7.)) for p in cuff],
               [3.1,3.1,3.,2.7,2.6,2.5],'925544', 6)
    # Strands wind around the bearing cord, over the shoulder to the central
    # reef knot. The two short tails are weighted by wrapped silk tassels.
    for phase in (0., math.pi):
        cord = []
        for j in range(127):
            u = j/126.
            a = throat-1.53+u*3.06
            phi = phase+u*tau*12.
            cord.append(add(shell(shawl,a,.043,16.+5.*cos(phi)), (0.,4.*sin(phi),0.)))
        strand('body',cord,3.3, 'a76232' if phase else 'ca8147',5)
    knot = add(shell(shawl,throat,.055,22.), (0.,2.,0.))
    for s in (-1,1):
        bow = [(s*3,3,1.),(s*15,9,4.),(s*23,20,5.),(s*27,18,2.),
               (s*25,9,1.),(s*16,2,0.),(s*5,-2,1.)]
        strand('body',[add(knot, d) for d in bow],3.3,'a93928',7)
        bow = [(s*5,-4,1.),(s*8,12,5.),(s*11,22,8.),(s*9,29,11.)]
        strand('body',[add(knot,d) for d in bow],3.5,'994026',7)
        base = add(knot,(s*10.,27.,10.))
        strand('body',[base,add(base,(0.,5.,0.))],5.5,'f0a657',8)
        for i in range(9):
            a = i*tau/9.
            length = rand(29.,39.) + 3*s
            line = [(3.*cos(a),1.,3.*sin(a)),
                    (5.*cos(a),length*.5,6.*sin(a)+2.),
                    (s*2.+8.*cos(a),length,7.*sin(a)+4.)]
            strand('body',[add(base,t) for t in line],[1.8,2.48,2.25],
                   rng.choice(('a03325','ba4228','e87338','8c2e24')),5)
    ball('body',knot,(11.2,12.6,10.2),'8a4527',12,7)
    for k in range(-1,2):
        braid=[add(knot,(k*4.4-2.7*sin(a),11.4*sin(a),9.4*cos(a))) for a in
               [j*math.pi/9. for j in range(-6,7)]]
        strand('body',braid,2.19,('ac6734','e6a457','d58b4b')[k+1],6)
    # A bound hem peeks out below the longest stalks.
    for y in (641.,650.):
        line=[(423.+222.*sin(i*tau/48.), y+6.*sin(i*tau/12.),-283.+145.*cos(i*tau/48.))
              for i in range(49)]
        strand('body',line,4.2,'644052',6)

    for (part, paint), (verts, faces) in panels.items():
        m.mesh(part, verts, faces, paint)

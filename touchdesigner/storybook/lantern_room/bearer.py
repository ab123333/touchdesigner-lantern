"""Articulated arms and lantern for the giant in the shadow theatre."""


def build_bearer(m, paper_cape=False):
    """World-space bind pose. Positive z is the audience side of the stage."""
    import math

    def add(a, b):
        return tuple(x + y for x, y in zip(a, b))

    def scale(a, k):
        return tuple(x * k for x in a)

    def diff(a, b):
        return add(a, scale(b, -1))

    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))

    def cross(a, b):
        x, y, z = a
        u, v, w = b
        return y*w-z*v, z*u-x*w, x*v-y*u

    def unit(a):
        return scale(a, 1 / math.sqrt(dot(a, a)))

    def basis(direction, wide):
        t = unit(direction)
        u = unit(diff(wide, scale(t, dot(wide, t))))
        return t, u, cross(t, u)

    def local(p, frame, a, b, h):
        t, u, v = frame
        return add(p, add(scale(t, h), add(scale(u, a), scale(v, b))))

    def loft(g, sections, color, wide=(1, 0, 0), n=12, power=1.):
        # Tapered, softly squared cross-sections follow the finger/arm centreline.
        # The first three values are the centre and the last two are half axes.
        points = [row[:3] for row in sections]
        vertices, faces = [], []
        def curve(s):
            return math.copysign(abs(s)**power, s)
        for i, p in enumerate(points):
            direction = diff(points[min(i+1, len(points)-1)], points[max(0, i-1)])
            f = basis(direction, wide)
            a, b = sections[i][3:]
            for j in range(n):
                theta = (j+.5)*math.tau/n
                vertices.append(local(p, f, a*curve(math.cos(theta)), b*curve(math.sin(theta)), 0))
            if i:
                for j in range(n):
                    j0 = i*n+j
                    j1 = i*n+(j+1)%n
                    faces.append((j0-n, j1-n, j1, j0))
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range(len(vertices)-n, len(vertices))))
        m.mesh(g, vertices, faces, color)

        # Place low relief along the facets of this particular phalanx, even
        # where the centreline curls and its local frame turns through 90°.
        def surface(row, side, depth=0.):
            i, j = int(row), int(side)
            def along(at):
                k = at*n + j
                return add(scale(vertices[k], j+1-side), scale(vertices[k+1], side-j))
            q = add(scale(along(i), i+1-row), scale(along(i+1), row-i))
            p = add(scale(points[i], i+1-row), scale(points[i+1], row-i))
            return add(q, scale(unit(diff(q, p)), depth))
        return surface

    def emboss(g, points, top, back, color):
        # Folded plates with a convex ridge and an underside, including hidden edges.
        n = len(points)
        faces = []
        for i in range(n):
            j = (i+1) % n
            faces.extend([(i, j, n), (j, i, n+1)])
        m.mesh(g, list(points)+[top, back], faces, color)

    def band(g, center, f, profile, color, n=16):
        loft(g, [(*add(center, scale(f[0], h)), r, r) for h, r in profile],
             color, wide=f[1], n=n)

    def wrist(g, center, direction, wide, radius):
        f = basis(direction, wide)
        r = radius
        band(g, center, f, [(-16, r-5), (-13, r), (12, r), (15, r-4)], '69392a')
        band(g, center, f, [(-11, r+.6), (-6, r+1), (7, r+1), (11, r+.6)], '9e562e')
        for edge in (-12, 12):
            band(g, center, f, [(edge-2, r), (edge-1, r+2),
                                (edge+1, r+2), (edge+2, r)], 'd68a3e')
        # Bosses and inset gilded lozenges go all the way around the cuff.
        for i in range(10):
            a = math.tau*i/10.
            def pos(offset, depth, y):
                return local(center, f, depth*math.cos(a+offset), depth*math.sin(a+offset), y)
            if i % 2:
                m.rod(g, pos(0, r-1, 0), pos(0, r+3, 0), 3.4, '573221', 2.9, n=7)
                m.rod(g, pos(0, r+2, 0), pos(0, r+4, 0), 2.6, 'eda64e', 1.8, n=7)
            else:
                emboss(g, [pos(0, r+2, -9), pos(.21, r+1.7, 0),
                           pos(0, r+2, 9), pos(-.21, r+1.7, 0)],
                       pos(0, r+4, 0), pos(0, r-1, 0), 'e0a154')

    def gauntlet(g, elbow, hand, wide, length, r0, r1):
        # Fish-scale armour flares towards the elbow. Each plate follows the
        # arm's own axis, with a shadowed overlap and a raised central spine.
        f = basis(diff(hand, elbow), wide)
        for row in range(5 if length > 150 else 4):
            h = 31+row*21
            r = r0+(r1-r0)*(h-20)/length+1.2
            for j in range(12):
                a = (j+row*.5)*math.tau/12
                def p(du, dh, lift):
                    b = a + du
                    depth = r + (r1-r0)*dh/length + lift
                    return local(elbow, f, depth*math.cos(b), depth*math.sin(b), h+dh)
                edge = [p(-.29, -7, 1), p(-.26, 5, 2), p(0, 14, 3),
                        p(.26, 5, 2), p(.29, -7, 1), p(0, -12, 0)]
                dye = ('452737', '51303c', '5f343c', '48283a')[(j+row*3) % 4]
                emboss(g, edge, p(0, 0, 6), p(0, 1, -7), dye)
        band(g, add(elbow, scale(f[0], 16)), f,
             [(-9, r0), (-6, r0+5), (3, r0+6), (8, r0+3)], '62332b')
        band(g, add(elbow, scale(f[0], 19)), f,
             [(-1, r0+6), (1, r0+6.4), (3, r0+4)], 'c2813f')

    def sleeve(g, shoulder, elbow, wide, radius):
        # Split leather at the hem, stitched over the elbow.
        f = basis(diff(elbow, shoulder), wide)
        for j in range(19):
            a = math.tau*j/19
            tip = 24. + 13.*math.sin(j*7.8)
            def p(du, h, lift):
                d = radius+lift
                return local(elbow, f, d*math.cos(a+du), d*math.sin(a+du), h)
            rim = [p(-.21, -42, -5), p(-.18, -8, 2), p(-.06, tip, 6),
                   p(.04, tip-8, 5), p(.105, tip-2, 5), p(.18, -7, 2), p(.2, -42, -5)]
            emboss(g, rim, p(0, -11, 7), p(0, -23, -15),
                   ('67322a','77392b','85452b','6d3328')[j % 4])

    # The shoulders are under the giant's mantle. Round elbow and wrist ends
    # overlap their neighbouring pivots during the lift and lantern gesture.
    elbow_l, wrist_l = (185,342,-155), (206,190,-65)
    elbow_r, wrist_r = (512,557,-177), (594,555,-60)
    shoulder = ([(318,327,-251,26,27),(285,334,-234,43,43),
                 (250,340,-201,51,49)] if paper_cape else
                [(320,328,-248,35,37),(285,334,-234,68,66),
                 (250,340,-201,64,64)])
    loft('armL', shoulder + [(212,344,-171,54,54),
                  (*elbow_l,48,48),(161,342,-132,33,33),(150,340,-122,14,13)],
         '492332', (0,1,0), 16)
    sleeve('armL', (285,334,-234), elbow_l, (0,1,0), 50)
    loft('foreL', [(178,369,-169,29,28),(*elbow_l,49,48),(190,313,-136,48,47),
                   (196,275,-112,42,40),(201,237,-91,35,34),(205,210,-75,31,31),
                   (*wrist_l,27,29),(216,174,-57,21,21)], '502637', n=16)
    gauntlet('foreL', elbow_l, wrist_l, (1,0,0), 172, 48, 26)
    wrist('foreL', (204,221,-84), (13,-61,35), (1,0,0), 36)

    # The illustrated shoulder has a slimmer socket. Tuck the upper sleeve
    # behind its paper layers and keep both actual joint centres unchanged.
    upper = ([(529,328,-237,18,18),(537,345,-235,29,29),
              (528,393,-227,43,42),(524,461,-221,49,43)] if paper_cape else
             [(540,304,-245,42,42),(537,345,-235,64,67),
              (532,393,-225,63,65),(525,461,-204,58,58)])
    cuff = (515,523,-199,52,48) if paper_cape else (515,523,-184,52,53)
    loft('armR', upper + [cuff,
                  (*elbow_r,48,50),(508,587,-165,34,34),(507,597,-159,18,18)],
         '442338', n=16)
    sleeve('armR', (537,345,-235), elbow_r, (1,0,0), 50)
    loft('foreR', [(495,558,-201,34,34),(*elbow_r,47,48),(530,555,-153,48,45),
                   (554,554,-121,44,42),(576,554,-87,37,35),(*wrist_r,31,32),
                   (617,549,-39,25,25)], '502638', (0,1,0), 16)
    gauntlet('foreR', elbow_r, wrist_r, (0,1,0), 145, 47, 30)
    wrist('foreR', (583,555,-78), (22,-1,30), (0,1,0), 39)

    palmshade, crease = '6e3341', '612635'
    # Clenched left hand. The knuckles step down to the little finger. The
    # fingers curl over and *behind* the lamp handle, leaving a real grip.
    loft('fist', [(195,202,-74,19,17),(206,190,-65,30,28),
                  (224,172,-62,36,32),(245,158,-58,39,35),
                  (263,154,-57,35,33),(285,154,-53,24,26),
                  (297,156,-51,13,13)], palmshade, (0,0,1), 16, .76)
    # Opposing thumb nestles under the index finger and covers the grip at back.
    loft('fist', [(223,175,-76,20,20),(239,183,-80,23,22),(259,190,-75,20,19),
                  (277,192,-65,18,19),(288,190,-54,16,17),(297,185,-42,14,14),
                  (302,180,-38,9,10),(304,177,-37,4,5)], '894142', (0,1,0), 12, .80)
    for i, (x, y, r, z) in enumerate(((218,19,12.5,-10),(239,6,13.9,-4),
                                       (263,-4,14.6,0),(288,-7,13.1,-2))):
        # Positions along the phalanges from the metacarpal to the tucked tip.
        spline = [(-16,162,-69,.93),(-8,147,-56,1.04),(1,141,-46,1.08),
                  (8,143,-34,1.06),(14,149,-22,1.),(17,156,-15,1.03),
                  (18,165,-11,1.04),(18,175,-11,.93),(16,183,-13,.91),
                  (12,190,-19,.89),(9,192,-28,.86),(4,189,-40,.80),
                  (0,183,-47,.65),(-2,178,-49,.29)]
        color = ('813d42','9a4a49','a54f47','964344')[i]
        point = loft('fist', [(x+dx, y+dy, z+dz, r*k, 1.04*r*k)
                              for dx,dy,dz,k in spline], color, (1,-.34,.12), 12, .72)
        m.path('fist', [point(7.24,7.18,-.4), point(7.36,8), point(7.35,9),
                        point(7.13,9.9,-.4)], [.12,.86,.7,.12], crease, n=5)
        m.path('fist', [point(5.71,7.74,-.24), point(5.59,8),
                        point(5.53,9), point(5.65,9.48,-.33)],
               [.14,.8,.68,.12], 'b86853', n=5)
    # The thumb-side wrist tendon and two folds sit beneath the cuff line.
    m.path('fist', [(191,192,-45),(207,199,-38),(221,204,-46)],
           [.3,1.35,.34], crease, n=6)
    m.path('fist', [(199,187,-40),(212,193,-35),(226,195,-44)],
           [.22,.96,.17], '602836', n=6)

    # Right hand, palm up. A broad arch carries the tray on its thenar pad.
    # The thumb reaches around the rear rail while the four fingertips clasp
    # the audience rail above four separate proximal knuckles.
    loft('palm', [(580,555,-76,25,28),(*wrist_r,32,31),
                  (615,549,-41,47,34),(637,543,-24,60,32),
                  (662,538,-9,68,29),(680,537,0,68,28),
                  (709,539,-2,58,30),(733,542,-3,42,27),(747,543,0,21,19),
                  (752,544,2,9,11)], '763844', (0,0,1), 16, .80)
    loft('palm', [(605,552,-55,19,17),(621,544,-68,24,22),
                  (636,534,-81,23,20),(648,524,-92,21,19),
                  (664,510,-98,19,18),(680,498,-96,19,17),
                  (694,492,-91,16,15),(702,491,-88,11,12),
                  (706,492,-85,5,6)], '894044', (.6,.8,0), 12, .79)
    m.egg('palm', (693,489,-105), (14,11,4), 'ad6260', rot=(.18,-.1,-.28), n=9, rings=5)
    for i, (x, y, r, front) in enumerate(((621,9,15,-3),(654,0,17,1),
                                           (689,-3,17,0),(722,6,14,-4))):
        spline = [(-2,547,-6,.85),(-5,549,33,1.18),
                  (-4,553,55,1.1),(-3,551,73,1.08),(-1,547,85,1.05),
                  (4,539,96,1.02),(11,526,101,1.04),(16,513,101,.98),
                  (19,502,100,.92),(22,494,96,.89),(23,489,90,.78),
                  (23,487,84,.63),(23,489,81,.31)]
        shade = ('8d4346','9e4849','a14b49','8b3f45')[i]
        point = loft('palm', [(x+dx,y+dy,front+dz,r*k,r*k*.94)
                              for dx,dy,dz,k in spline], shade, (1,.27,0), 12, .72)
        # Curved nails follow the last joint's pitch and slope into the sidewalls.
        nail = [(*point(row, 2.5, -.45), r*size, thickness)
                for row,size,thickness in ((7.88,.3,.9), (8.14,.58,1.8), (8.8,.69,2.3),
                                           (9.55,.65,2.5), (10.2,.52,2.2), (10.6,.31,.9))]
        loft('palm', nail, 'b36558', (1,.21,0), 10, .78)
        m.path('palm', [point(8.3,1.63,-.3),point(8.1,2.,1.39),point(8.1,3.,1.39),
                        point(8.4,3.38,-.3)], [.14,.8,.7,.14], 'ce8162', n=5)
        for row, width in ((6.22,1.23), (5.92-.044*i, .82+.12*i)):
            m.path('palm', [point(row-.17,2.5-width,-.47),point(row,2),
                            point(row+.03,3),point(row-.07,2.5+width,-.32)],
                   [.1,.66,.52,.09], crease, n=5)
        m.path('palm', [point(3.96,1.38,-.6), point(3.67,2), point(3.64,3),
                        point(3.76,3.38,-.5)], [.17,.91,.87,.13], '632833', n=5)

    # Lantern. The grip, canopy, translucent paper barrel and lower finial all
    # move about the same bail pivot. Ring centre is just inside the curled index.
    g = 'lantern'
    brass, oldgold, iron = 'c07a39', '895027', '502925'
    m.path(g, [(301,207,-28), (292,207,-28), (288,206,-28), (285,202,-28),
               (285,185,-28), (287,180,-28), (291,177,-28), (312,177,-28),
               (317,180,-28), (318,185,-28), (318,201,-28), (316,205,-28),
               (312,207,-28), (301,207,-28)], 3.65, brass, n=9)
    m.rod(g, (301,202,-28), (301,224,-28), 6., iron, n=12)
    m.rod(g, (301,202,-28), (301,214,-28), 4.1, oldgold, n=12)
    m.torus(g, (301,205,-28), 6.4, 1.5, brass, axis='y', n=12, k=5)
    m.torus(g, (301,213,-28), 6.2, 1.4, brass, axis='y', n=12, k=5)
    core = (302,300,-28)
    def turned(profile, pigment, n=24):
        m.lathe(g, core, profile, pigment, n=n)

    def circum(a, y, r):
        return (302+r*math.sin(a), 300+y, -28+r*math.cos(a))

    turned([(-85,8),(-84,14),(-81,20),(-76,24),(-72,25),(-69,29)], '75402a')
    turned([(-85,9),(-83,17),(-81,19)], brass)
    for i in range(8):
        a = i*math.tau/8
        m.path(g, [circum(a,h,r) for h,r in [(-84,14),(-80,22),(-75,24.7),(-70,26)]],
               1.2, brass, n=5)
    turned([(-72,29),(-69,38),(-65,40),(-56,40),(-54,37)], iron)
    turned([(-70,37),(-68,41),(-66,41)], brass)
    turned([(-58,40),(-55,41),(-53,38)], oldgold)
    turned([(55,36),(58,37),(69,37),(73,29),(74,15)], iron)
    turned([(54,35),(56,38),(58,38)], oldgold)
    turned([(67,37),(69,38),(71,35)], brass)

    # Both ferrules carry stamped copper flowers between the ribs.
    for y, radius in [(-62.,40.), (62.5,37.)]:
        for i in range(12):
            a = i*math.tau/12
            w = .129
            rim = [circum(a,y-5,radius+.6),circum(a+w,y,radius+.55),
                   circum(a,y+5,radius+.6),circum(a-w,y,radius+.55)]
            emboss(g, rim, circum(a,y,radius+2.4), circum(a,y,radius-1.), oldgold)
            m.rod(g, circum(a,y,radius+1), circum(a,y,radius+3.4),
                  1.96, brass, 1.4, n=6)

    # Thin bamboo courses encircle the whole shell, including its reverse.
    barrel = [(-56.,35.),(-52.,40.),(-46.,46.),(-37.,50.),
              (-28.,52.),(-12.,53.5),(8.,54.),(27.,53.4),
              (40.,50.5),(48.,46.),(54.,39.),(57.,34.)]
    turned(barrel, ('ffae52',.85), 32)
    def radius_at(y):
        for (y0,r0), (y1,r1) in zip(barrel,barrel[1:]):
            if y<=y1:
                return r0 + (r1-r0)*(y-y0)/(y1-y0)
        return barrel[-1][1]
    for j in range(8):
        a = (j+.5)*math.tau/8.
        m.path(g, [circum(a,y,r+.19) for y,r in barrel], 1.33, ('91422b',.13), n=6)
    for y in (-29., -2., 23., 42.):
        r = radius_at(y)
        m.torus(g,(302,300+y,-28),r+.12,.93,('a55228',.24),axis='y',n=32,k=5)

    def flame(a, path, dye):
        # Sweep a convex strip of lacquer in coordinates tangent to the actual
        # lantern surface. All rings follow the curved radius through the ends.
        verts, faces = [], []
        for i, (x,y,width) in enumerate(path):
            dx,dy = unit(diff(path[min(len(path)-1,i+1)][:2],path[max(i-1,0)][:2]))
            for j in range(8):
                angle = math.tau*j/8
                span = width*math.cos(angle)
                u = x - span*dy
                v = y + span*dx
                depth = radius_at(v)+.64+1.18*math.sin(angle)
                verts.append(circum(a+u/53.,v,depth))
            if i:
                for j in range(8):
                    u, v = 8*i+j, 8*i+(j+1)%8
                    faces.append((u-8,v-8,v,u))
        faces += [tuple(reversed(range(8))), tuple(range(len(verts)-8,len(verts)))]
        m.mesh(g, verts, faces, dye)

    for azimuth in (0., math.pi):
        flame(azimuth, [(-12,18,.6),(-14,14,2.5),(-19,12,4.3),(-26,15,6.3),
                        (-30,22,7.8),(-27,29,8.4),(-20,33,8.8),(-8,36,7.4),
                        (5,34,5.5),(19,26,5.4),(28,13,7.9),(30,0,9.2),
                        (25,-12,10.),(21,-24,7.2),(24,-35,5.8),
                        (25,-43,4.1),(19,-51,.33)], ('922b1d',.18))
        flame(azimuth, [(-22,30,2.),(-12,32,5.),(2,30,6.),(11,24,6.5),
                        (14,17,6.8),(10,9,7.),(2,2,6.3),(-2,-7,5.1),
                        (1,-14,4.5),(9,-22,3.7),(10,-32,2.1),(7,-40,.24)],
              ('a6341e',.16))
        flame(azimuth, [(29,-7,1.),(37,-19,4.2),(39,-27,4.3),(33,-35,.3)],
              ('ac391a',.18))

    # Braided silk tassel. Independent cords part from the bound neck.
    turned([(71,14),(76,9),(80,6),(86,6)], oldgold, 16)
    m.egg(g, (302,387,-28), (8.7,8.8,8.7), brass, n=12, rings=6)
    turned([(91,5),(94,6),(96,5),(114,11),(127,13)], '8c2130', 16)
    for j in range(14):
        a = j*math.tau/14
        end = 128+2.7*math.sin(j*4.)
        m.path(g, [circum(a,93,4),circum(a-.06,102,6.8),
                   circum(a-.08,116,11),circum(a-.09,end,12+1.4*math.cos(a*5))],
               [1.4,1.7,2.4,2.7], ('ac2830','d83a29','962638')[j%3], n=5)
    turned([(92,5),(93,7.5),(96,7.5),(97,5)], 'd98938', 16)

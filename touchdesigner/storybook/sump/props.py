"""Sump greybox fittings. Footprints and pivots are authored in metres."""


def build_fittings(m, fixtures):
    import math

    concrete, pale = 'a9b0b2', 'd6dbd9'
    iron, steel, black = '48525a', '77838a', '242b32'
    yellow, orange, brass = 'ffca29', 'fa691d', 'bd7717'

    for kind, group, x, y, z, yaw in fixtures:
        c, s = math.cos(yaw), math.sin(yaw)

        def point(u, v, w):
            return (x+c*u+s*w, y+v, z-s*u+c*w)

        def box(u, v, w, a, b, d, color, g=group):
            # The room's orthogonal sockets include both side walls.
            size = (abs(c)*a+abs(s)*d, b, abs(s)*a+abs(c)*d)
            m.box(g, point(u, v, w), size, color)

        def rod(start, end, radius, color, g=group, n=6):
            m.rod(g, point(*start), point(*end), radius, color, n=n)

        if kind == 'wheel':
            # The plane of the wheel passes through the local Z pivot.
            box(0, .09, .31, 1.08, .18, .91, concrete, 0)
            box(0, .71, .44, .64, 1.10, .45, pale, 0)
            box(0, 1.23, .44, .83, .55, .53, concrete, 0)
            box(0, 1.54, .44, .89, .08, .57, pale, 0)
            rod((0, 1.2, .03), (0, 1.2, .24), .17, iron, 0, 8)

            def rim(angle):
                return (.50*math.sin(angle), 1.2+.50*math.cos(angle), 0.)

            for j in range(18):
                rod(rim(j*math.tau/18), rim((j+1)*math.tau/18), .05, yellow, n=5)
            for j in range(3):
                rod((0, 1.2, 0), rim(j*math.tau/3), .045, orange)
            rod((0, 1.2, -.09), (0, 1.2, .08), .115, brass, n=8)
            rod((0, 1.2, -.11), (0, 1.2, -.09), .065, pale)
            rod((0, 1.68, -.15), (0, 1.68, .04), .069, orange)

        elif kind == 'lever':
            box(0, .07, 0, .88, .14, .76, concrete, 0)
            box(0, .40, 0, .49, .55, .40, pale, 0)
            box(0, .70, 0, .72, .12, .55, iron, 0)
            for u in (-.24, .24):
                box(u, .83, 0, .115, .26, .32, steel, 0)
            rod((-.34, .85, 0), (.34, .85, 0), .092, iron, n=8)
            rod((0, .85, 0), (0, 1.40, .22), .05, steel)
            rod((-.32, 1.40, .22), (.32, 1.40, .22), .085, yellow, n=8)
            for u in (-.31, .31):
                rod((u-.023, 1.40, .22), (u+.023, 1.40, .22), .091, brass)

        elif kind == 'rest':
            box(0, .09, 0, .84, .18, .84, iron, 0)
            box(0, .21, 0, .64, .09, .64, orange, 0)
            box(0, .65, 0, .32, .81, .32, pale, 0)
            rod((0, 1.02, 0), (0, 1.14, 0), .32, iron, 0, 8)
            rod((0, 1.14, 0), (0, 1.61, 0), .255, orange, n=8)
            rod((0, 1.33, 0), (0, 1.41, 0), .264, yellow, n=8)
            rod((0, 1.61, 0), (0, 1.68, 0), .29, iron, n=8)

        elif kind == 'cache':
            # The handle, catches and case disappear as a single pickup.
            box(0, .22, 0, .74, .44, .37, yellow)
            box(0, .32, 0, .75, .035, .38, brass)
            for u in (-.25, .25):
                box(u, .22, 0, .065, .45, .39, black)
                box(u, .325, -.205, .085, .09, .03, steel)
            for u in (-.115, .115):
                box(u, .495, 0, .048, .11, .065, iron)
            box(0, .55, 0, .28, .055, .07, black)

        elif kind == 'gate':
            # Fixed guides sit outside the sliding 4.4 x 4.2 leaf.
            for sign in (-1, 1):
                u = sign*2.36
                box(u, 2.16, 0, .30, 4.32, .48, concrete, 0)
                box(u, .21, 0, .40, .42, .60, iron, 0)
                box(u, 1.34, -.246, .25, .44, .025, yellow, 0)
                box(sign*2.13, 2.1, 0, .14, 4.2, .20, iron)
            box(0, 4.39, 0, 5.02, .32, .50, iron, 0)
            for h in (.09, 2.1, 4.11):
                box(0, h, 0, 4.4, .18, .21, iron)
            for j in range(-6, 7):
                box(j*.31, 2.10, 0, .082, 4.0, .105, steel)
            box(0, 2.1, -.125, .77, .53, .06, black)
            for u in (-.22, .22):
                rod((u, 2.01, -.17), (0, 2.23, -.17), .046, yellow, n=5)
            box(0, .09, -.112, 4.32, .08, .016, yellow)

        elif kind == 'lift':
            # An uninterrupted walking surface at v=0. Markings are flush.
            box(0, -.18, 0, 4.4, .24, 4.4, iron)
            box(0, -.03, 0, 3.96, .06, 3.96, concrete)
            for sign in (-1, 1):
                a = sign*2.09
                for j in range(12):
                    t = (j-5.5)*.33
                    stripe = yellow if j % 2 else black
                    box(a, -.03, t, .22, .06, .33, stripe)
                    box(t, -.03, a, .33, .06, .22, stripe)
                for b in (-2.09, 2.09):
                    box(a, -.03, b, .22, .06, .22, yellow)
                    rod((a, -.1, b), (a, 12. if group==10 else 8.1, b), .029, iron, n=5)
                    rod((a, 0, b), (a, .18, b), .078, steel, n=6)

        elif kind == 'grate':
            for sign in (-1, 1):
                box(sign*1.72, -.08, 0, .16, .16, 3.6, iron)
                box(0, -.08, sign*1.72, 3.28, .16, .16, iron)
                box(0, -.105, sign*.71, 3.3, .09, .11, iron)
            for j in range(-7, 8):
                box(j*.22, -.045, 0, .075, .09, 3.28, steel)
        else:
            raise ValueError('Unknown sump fitting: ' + str(kind))

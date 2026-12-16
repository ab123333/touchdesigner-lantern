"""The lantern keeper's timber room, in scene coordinates (Y down, Z forward)."""


def build_sanctum(m):
    import math
    import random

    sin, cos, tau = math.sin, math.cos, 2 * math.pi
    rng = random.Random(821)
    room = 'room'
    ebony, soot, wine, bark = '231A2B', '342335', '60303C', '4C2D38'
    red, rose, plum = 'A03837', '7E3246', '60324C'
    gold, brass, bronze = 'DF9B50', 'AC6638', '744039'
    flax, husk, paper = 'B3824F', '7E5138', 'EDBE94'
    celadon, jade = '566564', '34444A'

    def box(origin, size, color, bevel=0, tilt=(0, 0, 0)):
        m.box(room, origin, size, color, bevel, tilt)

    def rod(a, b, r, color, end=None, n=7):
        m.rod(room, a, b, r, color, r2=end, n=n)

    def cord(nodes, radius, color, n=6):
        m.path(room, nodes, radius, color, n=n)

    def bead(point, size, color, n=7):
        m.egg(room, point, (size, size, size), color, n=n, rings=4)

    def rim(point, radius, wire, color, axis='y', n=14):
        m.torus(room, point, radius, wire, color, axis=axis, n=n, k=5)

    def leaf(a, b, width, color, twist=0):
        # Fold each leaf along its midrib, then curl the tip back over it.
        x, y, z = a
        dx, dy, dz = (b[i]-a[i] for i in range(3))
        r = max(1, math.hypot(dx, dy))
        tx, ty = -dy/r*width*cos(twist), dx/r*width*cos(twist)
        cx, cy, cz = x+dx*.52, y+dy*.52, z+dz*.52
        vertices = [a, (cx+tx, cy+ty, cz+width*sin(twist)), b,
                    (cx-tx, cy-ty, cz-width*sin(twist)),
                    (cx+.07*dx, cy+.07*dy, cz+width*.48),
                    (cx, cy, cz-width*.21)]
        m.mesh(room, vertices, [(j, (j+1) % 4, 4) for j in range(4)] +
               [((j+1) % 4, j, 5) for j in range(4)], color)

    def vase(x, y, z, h, r, glaze, trim, pattern=False):
        profile = [(-1, .59), (-.94, .60), (-.89, .51), (-.83, .52),
                   (-.72, .86), (-.54, 1), (-.32, .94), (-.11, .73),
                   (-.04, .62), (0, .62)]
        m.lathe(room, (x, y, z), [(a*h, b*r) for a, b in profile], glaze, n=14)
        rim((x, y-h*.947, z), r*.585, r*.042, trim, n=12)
        rod((x, y-h*.995, z), (x, y-h*1.005, z), r*.47, ebony, n=12)
        if not pattern:
            return
        # The slip-painted branches follow the body of the vessel.
        stem = []
        for i in range(9):
            a = (i-4)*.251
            f = .46+.10*sin(4*a)
            rr = r*(1.008-.39*max(.0, .50-f))
            stem.append((x+rr*sin(a), y-f*h, z+rr*cos(a)))
        cord(stem, r*.032, trim, n=4)
        for j in (1, 3, 5, 7):
            a, b, c = stem[j]
            sign = 1 if j in (1, 5) else -1
            leaf((a,b,c), (a+.21*r,b+sign*.131*h,c-(j-4)*.052*r), r*.082, trim)

    # Floorboards continue all the way under the furniture. Offset joints and
    # alternating widths break up the highlights along the front edge.
    box((640, 667, -20), (1580, 30, 1196), ebony)
    floor = ['613843', '633B42', '58323D', '704042', '623945', '653B40']
    for row in range(8):
        z = -525+150*row
        start = -142.
        while start < 1418.:
            length = min((313, 421, 372, 295)[(row+int(start/80)) % 4], 1420-start)
            if length < 6:
                break
            box((start+length*.5,648,z), (length-1.15,16,149.1), rng.choice(floor), .9)
            if row in (3, 4, 5):
                for side in (-53., 53.):
                    rod((start+12,639.7,z+side),(start+12,641,z+side),1.98,bronze,n=6)
            start += length

    # Deep wall reveals, actual mortised posts and the overhead rafters.
    box((640,220,-650), (1560,855,53), ebony)
    for j in range(29):
        x = -60+j*50
        box((x,222,-617), (49,840,15), rng.choice((soot,'392331','32202F','402532')))
    for x in (-42, 1322):
        box((x,218,-9), (72,860,1250), soot)
        for z in range(-530,540,195):
            box((x,220,z),(116,842,37), bark, 3)
    box((640,-176,-17),(1530,26,1245),soot)
    for x in range(0,1390,153):
        box((x,-130,-15), (36,76,1224), bark, 2)
    for z,y in ((-516,87),(-183,-9),(147,-71),(429,-132)):
        box((640,y,z), (1496,60,59), '422333', 3)
        box((640,y+31,z), (1496,7,64), '4F2937')
    for x in (24, 143, 358, 646, 811, 1285):
        box((x,290,-564), (37,705,69), bark, 3)
        box((x+14,290,-525),(5,689,10),wine)
        for y in (94, 205, 600):
            box((x,y,-554), (48,26,92), '56303A', 2)
            rod((x,y,-511), (x,y,-504), 4, bronze)
    for y,h in ((94,32), (205,24), (612,39)):
        box((640,y,-556), (1480,h,61), wine, 2)

    # A recessed cabinet has three shelf depths and an open space over each
    # tier. Copies of sutras are tied in pairs at the right of the top shelf.
    for y in (301, 391, 552):
        box((530,y,-539),(548,12,139),bark,1.4)
        box((530,y+2,-466),(548,10,9),wine)
    for x in (262, 495, 645, 797):
        box((x,368,-538), (14,379,140), '452634', 1.5)
    vase(549,295,-519,52,25,'69383C','A36243',True)
    vase(605,295,-530,66,27,'8F6053',brass,True)
    vase(320,295,-533,69,30,jade,celadon)
    for j in range(6):
        vase(522+46*j,385,-526+9*cos(j),29+11*sin(j*3.9),15+3*cos(j),
             ('5C3948', jade, '704D48')[j%3], bronze)
    for j in range(4):
        y, z = 284-20*(j//2), -526+23*(j%2)
        rod((672,y,z),(779,y,z),10,'624351' if j%2 else '754F59',n=10)
        rod((669,y,z),(672,y,z),7,'A0716B',n=9)
        for x in (696,752):
            rod((x,y,z),(x+5,y,z),11,soot,n=9)
    for x in (706,759):
        cord([(x,268,-500),(x-4,289,-493),(x+3,302,-481),(x,328,-458)],1.9,rose)
        rod((x,324,-458),(x+5,348,-452),2.2,red,4.2)
    for j in range(8):
        x = 298+65*j
        box((x,594,-526),(61,69,99),'472736',1.3)
        box((x,594,-473),(54,52,9),bark,2.)
        rod((x,589,-469),(x,589,-462),4,bronze)
        rim((x,597,-461),7,1.25,brass,'z',10)

    # The two braided lines sit at separate depths. Suspensions are evaluated
    # from the same catenary samples as the cords, so knots meet the strands.
    def loop(i, x):
        depth = (86, -114)[i]
        f = (x+26)/1332
        sag = sin(f*math.pi*3+(.64 if i else 0))**2
        height = (-31, 24)[i]+sag*(64 if i else 69)
        return x, height, depth+14*sin(f*7+i)

    for i in range(2):
        for j in range(2):
            points = []
            for k in range(221):
                x,y,z = loop(i, -26+1332*k/220)
                phase = k*1.7+j*math.pi
                points.append((x, y+2.2*cos(phase), z+2.2*sin(phase)))
            cord(points, 2.85, (husk, '936442')[j], n=5)

    def tassel(p, length, hue, trim, width=1):
        x,y,z = p
        knot = (x,y+6,z)
        bead(knot,5*width,hue)
        rod((x,y+8,z),(x,y+14,z),4.3*width,trim)
        for i in range(6):
            phase = i*tau/6
            a,b = width*cos(phase),width*sin(phase)
            h=length*rng.uniform(.79,1.04)
            cord([(x+a,y+12,z+b), (x+4*a,y+h*.65,z+4*b),
                  (x+7*a+2,y+h,z+6*b+2)], [1.45*width,2.33*width,2.91*width],
                 hue if i%3 else trim, n=4)

    for j,x in enumerate((83,260,302,762,836,906,1022,1080,1245)):
        origin = loop(0 if j>=5 else j%2,x)
        x,y,z = origin
        warm = j in (2,3,7)
        rim((x,y,z),6,1.75,flax if warm else rose, 'x', n=8)
        tassel(origin, (91,61,67,76,90,48,55,58,63)[j], husk if warm else red,
               flax if warm else rose, 1.05)
    for j,x in enumerate((511,575,639)):
        x,y,z=loop(0,x)
        cord([(x,y-7,z-4),(x+3,y+5,z+4),(x,y+17,z+4)],2.,husk,n=4)
        # Zigzag shide, with the alternating panels creased in depth.
        for k in range(4):
            z0=z+6+4*(k%2)
            box((x+(k%2)*2,y+24+k*16,z0),(16,26,1.5),
                ('C79B82','D8AC8E')[k%2], .45,
                ((-.16,.16)[k%2],.12,(-.75,.75)[k%2]))
    for index,x in enumerate((409,693,740,857)):
        x,y,z=loop(index%2,x)
        rod((x,y,z),(x+4,y+68,z),2,husk)
        for j in range(5):
            for side in (-1,1):
                a=(x+j,y+7+j*10,z)
                b=(x+side*(17-j),y+29+j*12,z+4*sin(j))
                leaf(a,b,7.1,('886045','704839')[j%2],side*.59)
    for x in (115,794):
        y=145 if x<200 else 97
        z=67
        for side in (-1,1):
            a=loop(0,x+side*15)
            cord([a,(x+side*11,y-20,z),(x,y-17,z)],1.38,brass,n=4)
        rod((x,y,z-4),(x,y,z+5),24,rose,n=16)
        rim((x,y,z+4),21,3.3,bronze,'z',n=16)
        rim((x,y,z+6),13,2,brass,'z',n=14)
        bead((x,y,z+6),7,red)
        for k in range(8):
            bead((x+23*sin(k*tau/8),y+23*cos(k*tau/8),z+4),3,brass,n=5)
        tassel((x,y+23,z),42,rose,red,.72)

    # Sakaki bough lashed into the corner beam. Short, waxy leaves fan away
    # from the beam in three directions, echoing the brushwork on the jars.
    bough=[(11,218,-158),(24,166,-127),(63,123,-112),(109,82,-108),
           (171,46,-91),(215,36,-82)]
    cord(bough,[8.,7.,5.,3.1,2.2,.74], husk)
    for k in range(3):
        rim((24,164+3*k,-127),9,1.7,flax,n=9)
    for j in (2,3,4):
        x,y,z=bough[j]
        for side in (-1,1):
            b=(x+23+9*side,y+24*side,z+11)
            d=(x+48+11*side,y+30*side,z+24)
            cord([(x,y,z),b,d],[2,1.25,.63],husk,n=5)
            for point in (b,d):
                a,b1,c=point
                for sign in (-1,1):
                    leaf(point,(a+17+4*sign,b1+13*sign,c+6*side),7,
                         '735039' if sign>0 else '98704B',.54*sign)

    # Kettle and a brick-lined hearth. The ring handle lies in a plane normal
    # to Z, the cast body and lid are separate turned solids around Y.
    x,z=117,-251
    box((x,573,z-62),(148,132,28),bark,4)
    box((x,623,z),(162,30,150),'523335',3)
    for side in (-1,1):
        box((x+side*56,554,z),(33,104,126),'563239',5)
    box((x,502,z),(153,17,140),soot,4)
    box((x,492,z),(164,11,148),bark,3)
    for j in range(9):
        a=(j-4)*math.pi/9
        box((x+54*sin(a),580-56*cos(a),z+67),(18,19,19),
            ('7A4442','68393D','623632')[j%3],2,(0,0,a))
    box((x,571,z-38),(99,84,18),('9D3317',.42))
    for i in range(5):
        rod((x-38+17*i,611,z+51),(x-28+15*i,602,z-26),7,
            ('BD4820',.68) if i%2 else '462534',n=7)
    for i in range(9):
        base=x-35+(i%5)*17
        dz=z+2+(i//5)*28
        height=41+15*sin(i*2.57)
        flame=[(base,606,dz),(base+2,590,dz),(base-4,602-height*.74,dz+4),
               (base+3,601-height,dz)]
        m.path('fire',flame,[9.,10.,5.,.62],
               (('FF7725','FFAB29','FA5314','FFDF66')[i%4],.98),n=6)
    # Three bent feet transfer the weight to the hot iron plate.
    for k in range(3):
        dx, dz=22*cos(k*tau/3),22*sin(k*tau/3)
        rod((x+dx,477,z+dz),(x+dx*1.12,487,z+dz*1.12),4,ebony,n=6)
    iron='403340'
    m.lathe(room,(x,480,z),[(-51,24),(-49,32),(-44,30),(-38,40),
            (-31,44),(-17,43),(-9,39),(-2,26),(0,22)],iron,n=22)
    rim((x,458,z),43.5,1.7,ebony,n=20)
    m.lathe(room,(x,430,z),[(-9,8),(-7,18),(-3,29),(0,33),(2,32)],soot,n=18)
    bead((x,419,z),6.2,bronze)
    cord([(x-34,447,z),(x-47,445,z),(x-56,429,z),(x-70,428,z)],
         [13,11,7,9],iron,n=10)
    rod((x-70,428,z),(x-71,428,z),6.5,ebony,n=10)
    handle=[(x-36*cos(j*math.pi/20),440-53*sin(j*math.pi/20),z) for j in range(21)]
    cord(handle,3.75,'302534',n=7)
    for i in (-1,1):
        bead((x+36*i,440,z),6,bronze)

    # A narrow stand outside the play lane with a copper-glazed cachepot
    # and three folded paper blossoms. Leave the stove mouth exposed.
    box((22,564,-82),(71,143,76),bark,3.)
    box((22,493,-79),(80,10,87),'72403C',1.8)
    vase(32,488,-79,44,23,'9A5F51','64383C',True)
    for k in range(3):
        x,y,z=((17,418,-67),(38,399,-80),(62,425,-79))[k]
        cord([(31,448,-79),(35,434,-80),(x,y,z)],[1.8,1.5,.83],husk)
        for j in range(5):
            a=tau*j/5+.41*k
            leaf((x,y,z),(x+17*sin(a),y-17*cos(a),z+3),6.7,
                 ('8D3741','A77250','A0474D')[k],.2)
        bead((x,y,z+2),3.3,flax)

    # Low lacquer table, splayed feet, tied tea caddy, chopstick holder and
    # glazed dishes. The runner folds over the front lip onto the valance.
    x,z=1070,144
    for side in (-1,1):
        for end in (-1,1):
            box((x+side*145,601,z+end*47),(24,76,20),'643443',2.4,
                (end*.078,.0,side*-.104))
            box((x+side*149,636,z+end*50),(28,7,24),soot,1.)
    for end in (-1,1):
        box((x,579,z+end*51),(301,25,13),'462331',1.8)
    box((x,562,z),(338,17,142),'75353C',2.6)
    box((x,571,z),(331,5,137),wine,1.)
    box((x,556,z+70),(335,3,3),'A55E47',.7)
    for side in (-1,1):
        xx=x+side*144
        rod((xx,564,z+69),(xx,564,z+73),3.55,bronze)
    # Bent cloth strip. The narrower gold borders follow the same fold.
    def runner(a,b,c,offset=0.):
        path=[(553,z-62),(552,z+55),(553,z+68),(556,z+72),
              (579,z+74),(596,z+76),(620,z+79)]
        vertices=[]
        for y,depth in path:
            vertices.extend([(a,y-offset,depth+offset),(b,y-offset,depth+offset)])
        m.mesh(room,vertices,[(i,i+1,i+3,i+2) for i in range(0,12,2)],c)
    runner(1019,1075,plum)
    for xx in (1021,1071):
        runner(xx,xx+2,'C48458',.45)
    for j in range(13):
        a=1021+j*4.25
        rod((a,619,z+79),(a+1,624+3*sin(j*2),z+81),1.34,'BB8054',n=4)
    for j in range(5):
        a=tau*j/5+.51
        leaf((1047,588,224),(1047+15*cos(a),588+18*sin(a),225),5.8,'AD5B4C')
    bead((1047,588,227),4,brass)
    for j,xx in enumerate((940,997)):
        depth=z+(8 if j==0 else 14)
        m.lathe(room,(xx,552,depth),[(-6,25),(-4,27),(-1,19),(0,13)],'98604C',n=14)
        rim((xx,546,depth),25,.9,brass,n=14)
        for i in range((2,1)[j]):
            cy=546-11*i
            m.lathe(room,(xx,cy,depth),[(-23,19),(-20,19.4),(-10,16),
                    (-4,12),(-3,9),(0,9)], 'B78063' if i else '855047',n=16)
            rim((xx,cy-23,depth),19,.85,'D59C6E')
            rod((xx,cy-23,depth),(xx,cy-23.4,depth),17.35,'48212C',n=14)
    xx,depth=1100,z+17
    m.lathe(room,(xx,553,depth),[(-47,18),(-6,17),(0,17)],'734437',n=9)
    rod((xx,506,depth),(xx,505,depth),15,bark,n=9)
    rim((xx,508,depth),17,1.65,bronze,n=10)
    for j in range(6):
        a=tau*j/6
        rod((xx+8*cos(a),526,depth+8*sin(a)),
            (xx+24*cos(a),475+7*cos(a*3),depth+19*sin(a)),1.3,flax,3.1,n=6)
    xx,depth=1177,z-4
    vase(xx,553,depth,55,29,'763D35',brass,True)
    m.lathe(room,(xx,497,depth),[(-7,11),(-4,20),(-1,21),(0,18)],wine,n=14)
    bead((xx,488,depth),6.5,bronze)
    rim((xx,504,depth),17.8,1.9,brass)
    for side in (-1,1):
        cord([(xx,504,depth+21),(xx+side*14,498,depth+23),
              (xx+side*23,501,depth+24),(xx+side*16,506,depth+24),
              (xx,504,depth+21),(xx+side*9,529,depth+32)],1.7,red)
    bead((xx,504,depth+24),3.65,gold)

    # A tufted zabuton made of two full, superelliptical lofts with a piping
    # seam. The perimeter is much squarer than the top around the tuft.
    def cushion(x,z,yaw,c,edge):
        def tuft(u,y,v):
            return x+u*cos(yaw)+v*sin(yaw), y, z-u*sin(yaw)+v*cos(yaw)
        def ring(i,y,scale):
            a=tau*i/28
            u,v=sin(a),cos(a)
            u=math.copysign(abs(u)**.43,u)
            v=math.copysign(abs(v)**.43,v)
            return tuft(u*75*scale,y+3.*abs(u*v)*scale,v*55*scale)
        shape=((618,.06),(611,.35),(612,.62),(617,.93),(625,1.01),
               (633,.96),(638,.83),(639,.41))
        rows=[[ring(i,y,s) for i in range(28)] for y,s in shape]
        faces=[tuple(reversed(range(28))),tuple(range(196,224))]
        for k in range(len(rows)-1):
            for i in range(28):
                j=k*28+i
                n=k*28+(i+1)%28
                faces.append((j,n,n+28,j+28))
        m.mesh(room, [v for row in rows for v in row],faces,c)
        cord(rows[4]+[rows[4][0]],1.38,edge,n=5)
        bead(tuft(0,616,0),3,bronze)
        for j in range(8):
            a=tau*j/8
            leaf(tuft(8*cos(a),612,7*sin(a)),tuft(38*cos(a),610,24*sin(a)),5.4,edge)
        for side in (-1,1):
            start=tuft(69*side,626,49)
            cord([start,tuft(78*side,631,55),tuft(90*side,637,59)],
                 [1.8,2.2,3.3],edge,n=5)

    cushion(815,188,-.28,'713144','AC5C4C')
    cushion(939,291,.18,'58304B','986052')

    # Foreground silhouettes are woody, broad-leaved camellia sprays. The
    # stems and calyxes continue in depth beyond the near edge of the stage.
    for side in (-1,1):
        x=7 if side<0 else 1274
        for stem in range(4):
            p=(x,673,447+26*stem)
            points=[p]
            for j in range(1,6):
                q=(x-side*j*(6+6*stem),673-(16-2.7*stem)*j,
                   447+26*stem+18*sin(j*1.5))
                points.append(q)
                for sign in (-1,1):
                    b=(q[0]+sign*(33+9*cos(j)),q[1]-23-17*sin(j+stem),
                       q[2]+32*sin(j*1.38)*sign)
                    leaf(q,b,14+4*cos(j),('272337','34253B','2C2737','241F2B')[j%4],
                         rng.uniform(-.8,.8))
            cord(points,[6,5,4,3,2,1],soot,n=5)

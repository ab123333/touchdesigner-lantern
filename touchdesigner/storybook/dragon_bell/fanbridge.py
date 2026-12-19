"""The three perforated fan leaves and the sprung double drawbridge.

The TouchDesigner assembly joins this file with lantern_room/model.py.
Everything is modelled in the 1585 x 992 drawing's units, +Y down, +Z forward.
"""
import math

FAN_GROUPS = ('fanStand', 'fanWheel', 'fanTop', 'fanMid', 'fanBase',
              'bridgeHeart', 'bridgeLeft', 'bridgeRight', 'pawSeat',
              'sleeveL', 'shaftL', 'sleeveR', 'shaftR', 'bridgeKey')

_FAN_PIVOT = (316., 683., -55.)
_FAN_CRANK = (264., 702., 0.)
# Side, deck joint, hinge, distance to the central platform, lifting trunnion.
_FAN_SPANS = (('L', 'bridgeLeft', 335., 339., 654.),
              ('R', 'bridgeRight', 1250., 324., 946.))


def build_fan(m):
    """Author the fan flat on the drafting bench and the bridge fully raised."""
    sin, cos, tau = math.sin, math.cos, math.tau
    gilt, gold, brass = 'FFD98A', 'E2A957', 'B67139'
    iron, inset, slate = '493039', '352631', '5D4640'
    lacquer, red = '7F3B3A', 'A4493B'
    oak, maple = '905338', 'BF8752'
    paper, straw = 'EEC494', 'CE9065'

    def path(g, points, radius, color, n=5):
        m.path(g, points, radius, color, n=n)

    def peg(g, x, y, z, r, h, color, n=9):
        m.rod(g, (x, y, z), (x, y, z+h), r, color, n=n)

    def rim(g, x, y, z, r, wire, color, n=14):
        m.torus(g, (x, y, z), r, wire, color, axis='z', n=n, k=5)

    def block(g, x, y, z, dx, dy, dz, color, chamfer=0.):
        m.box(g, (x,y,z), (dx,dy,dz), color, bevel=chamfer)

    def scroll(g, x, y, z, size, face, color, pitch=1):
        # Gilt spiral inlay, drawn in the local tangent plane of the carving.
        points = []
        for j in range(15):
            a = j*.48
            r = size*(1.-.063*j)
            points.append((x-face*r*cos(a), y-pitch*r*sin(a), z))
        path(g, points, [size*(.11-.004*j) for j in range(15)], color, 4)

    def blade(g, depth, base, fold):
        # Two three-facet pleats meet along the shaft. Semicircular end returns
        # make a real 13-unit slot through the front and back of each leaf.
        # The two halves share their centre seam up to the cut and beyond it.
        sections = [(12.,0.), (39.,0.), (68.,0.)]
        for j in range(6):
            a = j*math.pi/10.
            sections.append((89.-6.5*cos(a), 6.5*sin(a)))
        sections += [(118.,6.5), (141.,6.5), (164.,6.5)]
        for j in range(6):
            a = j*math.pi/10.
            sections.append((188.+6.5*sin(a), 6.5*cos(a) if j<5 else 0.))
        sections += [(206.,0.), (214.,0.), (228.,0.), (238.,0.), (244.,0.)]

        def outline(x, side):
            if side<0:
                return -52.*x/228. if x<=228 else -52.+1.4*(x-228)
            return .280*x if x<=214 else 59.92-2.79*(x-214)

        def point(x,y,z):
            return (316.+x,683.+y,depth+z)

        # Each shell has a continuous back and a return around the perimeter.
        # Separate pigment batches share the exact same vertices at the folds.
        bands = {}
        verts = []

        def face(indices, dye):
            bands.setdefault(dye, []).append(indices)

        for side in (-1,1):
            rows = []
            for x, radius in sections:
                edge = outline(x,side)
                inner = side*radius-.60*max(0.,x-200.)
                height = min(1.,x*.016,(251.-x)*.052)
                row = []
                for t,z in ((0.,1.2),(.29,3.7),(.77,.35),(1.,1.8)):
                    y = inner+(edge-inner)*t
                    row.append(len(verts))
                    verts.extend((point(x,y,z*height),point(x,y,z*height-3.4)))
                rows.append(row)
            for i,(left,right) in enumerate(zip(rows,rows[1:])):
                for k in range(3):
                    a,b,c,d = left[k],right[k],right[k+1],left[k+1]
                    shade = (base,fold,base)[k] if side<0 else (fold,base,straw)[k]
                    if i<2 or (side>0 and i<8):
                        shade = lacquer if k==1 else red
                    face((a,b,c,d),shade)
                    face((d+1,c+1,b+1,a+1),straw)
                a,b = left[-1],right[-1]
                face((a,b,b+1,a+1),brass)
                if sections[i][1] or sections[i+1][1]:
                    a,b = left[0],right[0]
                    face((a+1,b+1,b,a),('FFAB4A',.58))
            for row in (rows[0],rows[-1]):
                for a,b in zip(row,row[1:]):
                    face((a,a+1,b+1,b),brass)
            path(g,[verts[row[-1]] for row in rows],1.34,(gilt,.19),4)
            hole=[verts[row[0]] for row in rows[3:18]]
            path(g,hole,.98,('FFCD72',.45),4)
        for dye,group in bands.items():
            ids = {}
            cells = [tuple(ids.setdefault(i, len(ids)) for i in cell) for cell in group]
            m.mesh(g,[verts[i] for i in ids],cells,dye)

        # End binding, ribs, stamped clouds and leaf veins. Their heights
        # follow the pleat peaks, so the designs survive a side view.
        path(g,[point(228,-52,1.),point(244,-29,1.),point(244,-24,1.),
                point(214,59.92,1.)],1.38,gilt,5)
        path(g,[point(x,-.128*x,3.62) for x in (38,75,135,183,224)],
             .68,straw,4)
        path(g,[point(9,0,1),point(37,0,2),point(79,0,2)], [6,4.5,1.2],brass,6)
        for x,y,r,sign in ((69,8,10,1),(113,19,9,-1),(169,-22,11,1),
                            (196,30,14,-1)):
            scroll(g,316+x,683+y,depth+3.56,r,sign,
                   'D49B72' if sign==1 else 'AF644F')
        path(g,[point(81,17,3.9),point(104,24,3.9),point(124,23,3.9),
                point(149,30,3.9),point(173,42,3.9),point(199,47,3.9)],
             [1.,1.7,1.25,2.4,1.7,.7],paper,4)
        for x in (123,157,206):
            path(g,[point(x,-9.,3.92),point(x+7,-16,3.92),
                    point(x+10,-.20*x,2.48)],[.3,.79,.23],straw,4)

    blade('fanTop', -70., 'DFA879', 'F0C295')
    blade('fanMid', -55., 'E6B683', 'D7A073')
    blade('fanBase', -40., 'F1C68C', 'E7BB8F')

    # Square end post, slotted brass cheek, collar and hand crank. The
    # bearings are behind the player, even with the wheel handle extended.
    s = 'fanStand'
    block(s,304,667,-86,23,214,52,iron,3)
    block(s,302,561,-85,37,29,57,slate,2)
    block(s,302,550,-85,39,5,60,gold,1)
    block(s,293,661,-59,3,192,4,brass)
    peg(s,304,568,-57,6,5,brass)
    block(s,300,690,-27,39,31,11,iron,3)
    block(s,299,734,-32,13,77,14,slate,2)
    block(s,296,734,-24,3,69,2,brass)
    block(s,286,767,-33,90,13,83,iron,2)
    block(s,266,750,-33,41,24,41,slate,2)
    block(s,266,726,-33,15,34,24,iron,2)
    peg(s,316,683,-104,9,87,brass)
    peg(s,316,683,-31,18,11,iron)
    rim(s,316,683,-20,14.6,2.,gold)
    peg(s,316,683,-20,7,6,brass)
    peg(s,316,683,-14,3,2,gilt)
    peg(s,264,702,-56,6,55,brass)
    m.rod(s,(264,702,-30),(310,683,-30),5,iron,n=8)
    g='fanWheel'
    rim(g,264,702,0,20.4,4.55,oak,n=20)
    rim(g,264,702,3,21.6,1.42,gold,n=20)
    for j in range(8):
        a=j*math.pi/4
        m.rod(g,(264.,702.,0.),(264+20*cos(a),702+20*sin(a),0.),
              2.6,brass,r2=1.66,n=6)
    peg(g,264,702,-5,8,11,iron)
    peg(g,264,702,6,4,3,gold)
    peg(g,244,702,0,3,12,brass)
    peg(g,244,702,9,4.75,10,red)

    # Decks are all authored against the same flat walking datum. Hinges
    # stay put as the two cantilevers independently swing down into the gap.
    def deck(g, start, end, count, core=False):
        x=(start+end)*.5
        width=end-start
        block(g,x,796,0,width-1.,26,123,slate,2.)
        for k in range(count):
            pitch=width/count
            px=start+pitch*(k+.5)
            block(g,px,779.,0,pitch-.85,10,132,
                  (maple,'B07849','CE9459','C08951')[k%4],1.23)
            for z in (-52,52):
                m.rod(g,(px,774,z),(px,775.5,z),1.66,brass,n=5)
        for side in (-1,1):
            block(g,x,796,side*62,width-2.,24,7,
                  brass if core else lacquer,1.45)
            for y in (785.5,807):
                block(g,x,y,side*65,width-1.,2.7,3.2,gold)
        if not core:
            # Repeating cloud cartouches sit in a recessed vermilion fascia.
            for a in (-1,1):
                cx=x+a*15.
                m.egg(g,(cx,796,65.6),(17,9,2.6),'BD8059',n=11,rings=5)
                scroll(g,cx,796,68.,7.3,a,red)
                path(g,[(cx+a*13,797,66.6),(cx+a*31,791,66.6),
                        (cx+a*53,792,66.6)],[3.8,2.,.3],straw,5)
            for k in (-1,1):
                xx=x+k*(width/2-14)
                block(g,xx,795,66,10,24,6,slate,1.3)
                peg(g,xx,796,69,3,3,gold,n=6)
        else:
            # Layered carved bracket under the centre platform.
            for j in (-1,1):
                cx=x+36*j
                m.egg(g,(cx,808,42),(41,22,27),'B77A44',n=13,rings=6)
                scroll(g,cx,808,70.,16,j,gold)
            block(g,x,812,45,45,17,28,brass,3.)
            block(g,x,799,65,23,23,7,gold,3.)

    deck('bridgeHeart',674.,926.,9,True)
    for key,group,hinge,length,tip in _FAN_SPANS:
        sign=1 if key=='L' else -1
        deck(group,min(hinge,hinge+sign*length),max(hinge,hinge+sign*length),12)
        # Trunnions and an extensible drawbar. The barrel and ram are
        # independent rigid solids. Both keep their actual length in motion.
        peg(group,tip,792,54,18,18,iron,n=12)
        rim(group,tip,792,72,15.9,2.2,gold,n=14)
        peg(group,tip,792,71,9.,15,brass,n=10)
        peg('bridgeHeart',hinge,774,-56,6,119,iron,n=8)
        peg('bridgeHeart',hinge,774,61,9.,7,brass,n=10)
        peg('bridgeHeart',hinge,774,68,4.,2,gold,n=8)
        # A telescoping box-section sleeve, with a real channel.
        sleeve,shaft='sleeve'+key,'shaft'+key
        cx=tip+sign*54
        for d in (-1,1):
            block(sleeve,cx,792+d*5.45,79.,108.,2.6,10.,brass)
            block(sleeve,cx,792,79+d*4.95,108.,8.5,2.1,
                  'DC9850' if d==1 else oak)
        for u in (21.,100.):
            a=tip+sign*u
            block(sleeve,a,792,85,7.,14,3.,iron,1.)
            peg(sleeve,a,792,86,2.35,3,gold,n=6)
        peg(sleeve,tip,792,76,10,10,brass,n=10)
        peg(sleeve,tip,792,86,6.3,3,inset,n=10)
        peg(sleeve,tip,792,89,3.5,2,gold,n=8)
        start=800-sign*14
        block(shaft,start-sign*51,785,79,102.,7.,7.,gold,1.)
        peg(shaft,start,785,73,6.,12,brass)
        peg(shaft,start,785,85,3.7,2,gilt)

    # The paw rests on the rear cap. Its plunger and the rod crosshead are
    # one assembly. The tongue rises clear of the cat's running lane.
    seat='pawSeat'
    block(seat,800,750,-120,128,12,66,gold,2.)
    block(seat,800,771,-119,113,37,61,slate,3.)
    block(seat,800,786,-114,139,11,73,oak,2.)
    block(seat,800,796,-97,52,38,44,iron,2.)
    block('bridgeHeart',800,802,-78,61,14,48,slate,2.)
    block(seat,800,785,69,43,18,10,iron,2.)
    for j in (-1,1):
        xx=800+48*j
        block(seat,xx,769,-88,5,29,5,brass)
        peg(seat,xx,764,-85,3,2,gold)
    # Inlaid tongues of fire are separate raised castings on the pressure plate.
    for j in (-1,1):
        path(seat,[(800+j*x, y, -85.) for x,y in
                   ((2,786),(12,782),(16,773),(12,767),(8,761))],
             [2.,4.35,4.2,3.4,.54],('FFD16E',.43),7)
    path(seat,[(800,784,-84),(798,777,-84),(804,771,-84),
               (805,765,-84),(799,756,-84)],[3.1,5.1,4.4,2.8,.44],(gilt,.61),7)
    # A lock pin with a small, bevelled shoulder enters the centre socket.
    block('bridgeKey',800,777,81,11,30,9,brass,1.)
    block('bridgeKey',800,767,81,16,7,13,gold,1.4)
    peg('bridgeKey',800,781,84,4.4,3.,inset,n=6)
    peg('bridgeKey',800,781,87,2.,2.,gilt,n=6)


def pose_fan(game, place):
    """Set absolute, rigid joint poses. No dependency on frame count or dt."""
    import numpy as np

    def roll(a):
        c,s=math.cos(a),math.sin(a)
        return np.array(((c,-s,0.),(s,c,0.),(0.,0.,1.)))

    def ease(x):
        x=max(0.,min(1.,x))
        return x*x*(3.-2.*x)

    lift=max(0.,min(1.,float(game.lift)))
    for g, angle in (('fanTop',-.37-.755*lift), ('fanMid',-.142-.486*lift),
                     ('fanBase',.071-.20*lift)):
        place(g,pivot=_FAN_PIVOT,r=roll(angle))
    place('fanWheel',pivot=_FAN_CRANK,r=roll(-lift*math.tau*.76))

    # The outer hinge pin stays at y=774. The two radii are slightly different,
    # so solve each rest angle separately to put both loose ends 105 units low.
    elapsed=max(0.,float(game.blast))
    t=ease(elapsed/.48)
    rise=15.*ease(elapsed/.31)
    place('pawSeat',d=(0.,-rise,0.))
    for key,group,hinge,length,tip in _FAN_SPANS:
        sign=1 if key=='L' else -1
        theta=sign*math.asin(105./length)*(1.-t)
        rotation=roll(theta)
        pivot=np.array((hinge,774.,0.))
        place(group,pivot=pivot,r=rotation)
        socket=np.array((tip,792.,79.))
        end=pivot+rotation@(socket-pivot)
        ram=np.array((800.-14.*sign,785.,79.))
        pin=ram+np.array((0.,-rise,0.))
        v=(pin-end)*sign
        axis=roll(math.atan2(v[1],v[0]))
        place('sleeve'+key,end-socket,socket,axis)
        place('shaft'+key,pin-ram,ram,axis)
    lock=ease((elapsed-.48)/.37)
    place('bridgeKey',d=(0.,30.-22.*lock,0.))

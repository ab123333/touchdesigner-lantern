"""Articulated sump workers. All geometry is local to its own joint, +Z forward."""

# 11 matrices per patrol. The guide uses one extra for the lantern's flame.
_WARDEN_HEIGHTS = (1.55, 1.65, 1.85, 1.75, 1.65)
_WARDEN_REACH = (1.9, 2., 2.15, 2.1)


def build_wardens(m):
    from math import sin, cos, tau

    black, dark, steel = '101c26', '273947', '576b79'
    rim, tin, bone = '8497a0', 'b4c1bd', 'dfd6b7'
    gold, brass, oxide = 'dfb769', 'ad7942', '6d4630'
    red, hot, mint, flame = 'ff491c', 'ffaa46', '42ffdd', 'b3fff4'
    teal, sail, cloth = '197974', '83bcb0', '155354'

    def profile(j, rings, dye, n=8, along=1, boot=False):
        """Convex elliptical sections, in axial order. Each can have its own offset."""
        verts, sides = [], []
        for i, (h, w, d, *offset) in enumerate(rings):
            u, v = offset or (0., 0.)
            for k in range(n):
                a = tau*(k+.5)/n
                x, z = u+w*sin(a), v+d*cos(a)
                if boot:
                    # The rigid boot shares the shin's bone. Counter its natural
                    # resting tilt about the ankle so the sole lies flat.
                    c, s = cos(-.35), sin(-.35)
                    verts.append((x,c*(h+.34)-s*z-.34,s*(h+.34)+c*z))
                else:
                    verts.append((x,h,z) if along == 1 else (x,z,h))
                if i:
                    p, q = (i-1)*n+k, (i-1)*n+(k+1)%n
                    sides.append((p,q,q+n,p+n))
        sides.extend((tuple(reversed(range(n))), tuple(range(len(verts)-n,len(verts)))))
        m.part(j, verts, sides, dye)

    def bar(j, a, b, r, dye, n=6):
        m.rod(j, a, b, r, dye, n=n)

    def badge(j, x, y, z, r, dye, n=8):
        bar(j, (x,y,z-.014), (x,y,z+.014), r, dye, n)

    def walk_gear(base, guide):
        for k, sign in enumerate((-1, 1)):
            thigh = base+5+2*k
            shin = thigh+1
            # Rubber flexures remain visible between the overlapping plates.
            bar(thigh, (0,.02,0), (0,-.35,0), .088, black)
            profile(thigh, [(-.27,.107,.11),(-.08,.126,.132),(.015,.099,.102)],
                    cloth if guide else steel, 6)
            bar(shin, (-.106,0,0), (.106,0,0), .086, dark)
            profile(shin, [(-.37,.087,.084),(-.29,.094,.09),(-.109,.112,.126),
                           (-.06,.091,.108)], cloth if guide else dark, 7)
            bar(shin, (sign*.084,-.075,0), (sign*.078,-.294,0), .025, brass)
            profile(shin, [(-.12,.088,.053,0,.075),(0,.107,.067,0,.085),
                           (.061,.055,.033,0,.081)], sail if guide else rim, 6)
            # The toe turns up relative to the shin, clearing the deck as it rolls.
            profile(shin, [(-.455,.114,.171,0,-.022),(-.419,.129,.18,0,-.022),
                           (-.356,.124,.153,0,-.028),(-.308,.087,.087)], black, 8, boot=True)
            profile(shin, [(-.421,.123,.115,0,.05),(-.364,.114,.107,0,.05),
                           (-.334,.084,.063,0,.015)], brass if guide else steel, 6, boot=True)

    def arms(base, guide, size):
        # Upper and lower segments share the same pin at the elbow.
        j = base+2
        bar(j, (0,.04,0), (0,-.40,0), .096, cloth if guide else dark)
        profile(j, [(-.21,.123,.124),(-.15,.151,.146),(.057,.116,.119)],
                teal if guide else steel, 6)
        j += 1
        bar(j, (-.108,0,0), (.108,0,0), .086, black)
        profile(j, [(-.327,.084,.081),(-.265,.106,.11),(-.089,.121,.123),
                    (-.047,.098,.094)], cloth if guide else tin, 7)
        bar(j, (0,-.311,0), (0,-.271,0), .108, brass, 8)
        profile(j, [(-.444,.073,.067),(-.409,.097,.109),(-.33,.102,.10),
                    (-.287,.071,.063)], dark, 7)
        for h in (-.401,-.36):
            bar(j, (-.048,h,.08), (.083,h,.064), .026, oxide)
        # The unarmed side carries a braced, small shield or a trailing sleeve.
        j += 1
        bar(j, (0,.018,0), (0,-.37,0), .098, cloth if guide else dark)
        bar(j, (0,-.37,0), (0,-.55,.26), .105, teal if guide else steel)
        bar(j, (0,-.52,.22), (0,-.61,.30), .09, black)
        if guide:
            profile(j, [(-.35,.141,.137),(-.10,.108,.13),(.049,.136,.14)], sail, 7)
            return
        # Forged relief ribs, solid shield rim and a visible rear grip.
        w = .27*size
        profile(j, [(.245,w*.73,.225,0,-.47),(.30,w,.365,0,-.49),
                    (.348,w*.91,.34,0,-.49)], brass, 8, 2)
        profile(j, [(.343,w*.90,.336,0,-.49),(.393,w*.8,.279,0,-.47),
                    (.431,w*.27,.121,0,-.445)], dark, 8, 2)
        for sign in (-1,1):
            bar(j, (sign*.17,-.38,.398),(0,-.574,.437),.024, tin, 5)
        badge(j,0,-.445,.441,.082,brass)
        badge(j,0,-.445,.462,.045,red,6)

    def armour(base, i):
        size = (1., .96, 1.15, 1.04)[i]
        paint = ('40566a','416057','584450','564c42')[i]
        stripe = ('9e4734','518981','ac5834','b68b44')[i]
        j = base
        # Waist and rounded pressure vessel, with a toothed apron covering the hips.
        profile(j, [(-.082,.31,.236),(.014,.313,.232),(.23,.223,.169),
                    (.48,.343,.205),(.645,.24,.163)], black)
        profile(j, [(.171,.265,.181),(.307,.318*size,.217),(.49,.388*size,.25),
                    (.582,.345*size,.211),(.632,.202,.16)], paint, 10)
        profile(j, [(.075,.322,.225),(.145,.293,.222)], oxide)
        profile(j, [(.134,.306,.227),(.162,.300,.224)], brass)
        for sign in (-1,1):
            x = sign*.203
            profile(j,[(-.151,.132,.126,x,.071),(-.064,.149,.126,x,.055),
                       (.086,.112,.133,x*.84,.065)], paint, 6)
            profile(j,[(-.147,.138,.132,x,.071),(-.113,.141,.131,x,.067)], rim, 6)
            # Riveted spaulders, flared for clearance on the downswing.
            x = sign*.396*size
            profile(j,[(.423,.189,.193,x,0),(.516,.224,.218,x,0),
                       (.638,.19,.192,x*.98,0),(.693,.116,.138,x*.91,0)], steel,8)
            profile(j,[(.459,.216,.219,x,0),(.503,.226,.225,x,0)], brass)
            profile(j,[(.544,.22,.222,x,0),(.636,.194,.194,x*.97,0),
                       (.702,.121,.14,x*.91,0)], paint,8)
            badge(j,x,.55,.207,.031,gold,6)
            bar(j, (sign*.297,.513,.128), (sign*.09,.348,.224), .041, tin)
            bar(j,(sign*.145,.27,-.221),(sign*.155,.598,-.218),.087,steel)
            bar(j,(sign*.155,.553,-.218),(sign*.155,.613,-.218),.09,brass)
        # A pressure gauge with a moving silhouette even from behind.
        for z, tint in ((.241, brass), (-.267, oxide)):
            badge(j,0,.391,z,.13,tint,12)
            d = .026 if z>0 else -.026
            badge(j,0,.391,z+d,.103,black,12)
            badge(j,0,.391,z+2*d,.064,red,6)
            badge(j,0,.391,z+2.5*d,.027,hot,6)
        profile(j,[(-.228,.073,.026,0,.212),(-.13,.126,.024,0,.24),
                   (.108,.102,.024,0,.205)], stripe,4)
        badge(j,0,.117,.239,.058,gold,6)
        bar(j,(0,.566,0),(0,.723,0),.18,black,10)
        bar(j,(0,.589,0),(0,.644,0),.245,stripe,10)
        arms(base,False,size)
        walk_gear(base,False)

        # Each helmet has a sealed, faceted shell, narrow visor and slotted jaw.
        j = base+1
        profile(j,[(-.17,.148,.119),(-.093,.221,.198),(.091,.217,.213),
                   (.178,.155,.17),(.217,.088,.091)],dark,10)
        profile(j,[(.021,.256,.241),(.07,.226,.229),(.177,.163,.181),
                   (.215,.073,.107)],paint,10)
        profile(j,[(.017,.263,.246),(.048,.244,.246)],brass,10)
        profile(j,[(-.182,.133,.148,0,.045),(-.108,.202,.18,0,.052),
                   (-.067,.209,.179,0,.051)],steel)
        for k in range(-2,3):
            x = k*.038
            bar(j,(x,-.092,.222-.004*k*k),(x*.82,-.167,.192-.003*k*k),.011,black,4)
        for sign in (-1,1):
            bar(j,(sign*.159,-.018,0),(sign*.236,-.018,0),.10,brass,8)
            bar(j,(sign*.227,-.018,0),(sign*.248,-.018,0),.067,dark,8)
            bar(j,(sign*.026,-.041,.213),(sign*.156,-.013,.166),.029,red,6)
            bar(j,(sign*.045,-.039,.236),(sign*.112,-.025,.214),.012,hot,5)
            # Four distinct silhouettes: bell, manometer, sluice, dredger.
            if i==0:
                profile(j,[(-.132,.073,.066,sign*.224,-.022),
                           (.014,.032,.04,sign*.208,-.022)],brass,6)
            elif i==1:
                badge(j,sign*.10,.10,.202,.076,brass)
                badge(j,sign*.10,.10,.225,.054,bone)
                bar(j,(sign*.1,.10,.245),(sign*.135,.12,.245),.01,dark,4)
            elif i==2:
                bar(j,(sign*.18,.005,-.062),(sign*.278,.195,-.10),.054,steel,6)
                bar(j,(sign*.266,.166,-.096),(sign*.281,.204,-.102),.057,brass,6)
            else:
                bar(j,(sign*.092,.053,.183),(sign*.121,.183,-.21),.029,brass)
        profile(j,[(.04,.042,.143,0,.088),(.164,.041,.146,0,.056),
                   (.253,.023,.102,0,-.036)],stripe,6)
        # Additional light across the visor and the two warning shutters, only
        # deployed during the telegraph and the first part of the strike.
        j = base+10
        for sign in (-1,1):
            bar(j,(0,-.036,.239),(sign*.174,-.002,.188),.041,hot,6)
            bar(j,(sign*.214,.02,.033),(sign*.333,.146,.012),.032,red,5)

        # Rivet tools are held along local Z. The sharpened end, rather than
        # the fist, describes the combat reach at the middle of the swing.
        j = base+9
        length = _WARDEN_REACH[i]*1.90/_WARDEN_HEIGHTS[i]-.884
        bar(j, (0,0,-.178),(0,0,length-.095),.043,oxide,7)
        bar(j, (0,0,-.216),(0,0,-.147),.071,brass,8)
        bar(j,(0,-.174,.131),(0,.174,.131),.038,gold)
        bar(j,(0,0,.117),(0,0,.233),.072,dark,8)
        bar(j,(0,0,.214),(0,0,.261),.077,brass,8)
        for sign in (-1,1):
            bar(j,(0,.135*sign,.134),(0,.176*sign,.214),.025,brass)
        if i < 2:
            profile(j,[(.24,.051,.072),(.47,.065,.097),(length-.24,.058,.095),
                       (length-.055,.026,.055),(length,.012,.009)],rim,4,2)
            for side in (-1,1):
                bar(j,(.045*side,0,.35),(.04*side,0,length-.215),.014,red,4)
            if i==0:
                profile(j,[(length-.46,.073,.088),(length-.39,.155,.15),
                           (length-.357,.158,.159)],brass,8,2)
                bar(j,(0,0,length-.352),(0,0,length-.317),.163,dark,8)
            else:
                bar(j,(-.06,0,length-.23),(.06,0,length-.23),.16,brass,10)
                for side in (-1,1):
                    bar(j,(0,0,length-.23),(.071*side,0,length-.23),.119,dark,10)
                    bar(j,(.069*side,0,length-.23),(.08*side,0,length-.23),.067,hot,8)
        elif i==2:
            # A swept double fluke with a narrow honed edge.
            for side in (-1,1):
                rings = [(length-.525,.036,.025,0,side*.23),
                         (length-.354,.077,.119,0,side*.153),
                         (length-.186,.070,.158,0,side*.163),
                         (length-.029,.013,.05,0,side*.223)]
                profile(j,rings,steel,5,2)
                bar(j,(0,.271*side,length-.31),(0,.257*side,length-.03),.023,tin)
                bar(j,(0,0,length-.23),(0,side*.149,length-.194),.034,red)
            bar(j,(0,0,length-.32),(0,0,length),.072,brass)
        else:
            bar(j,(0,-.19,length-.34),(0,.19,length-.34),.05,brass)
            for k in (-1,0,1):
                h = k*.166
                profile(j,[(length-.355,.051,.057,0,h),(length-.15,.055,.064,0,h),
                           (length-.048*abs(k),.014,.015,0,h*.79)],rim,5,2)
                bar(j,(0,h,length-.251),(0,h,length-.21),.06,red)

    def listener():
        # A tall travelling rain cape, flood marks stitched into the broad hem.
        j = 84
        walk_gear(j,True)
        arms(j,True,.85)
        profile(j,[(-.538,.324,.272),(-.29,.28,.224),(.127,.191,.148),
                   (.475,.234,.167),(.573,.218,.172),(.662,.135,.128)],cloth,10)
        profile(j,[(-.531,.333,.278),(-.498,.328,.275)],brass,10)
        profile(j,[(-.461,.317,.268),(-.432,.315,.265)],sail,10)
        for sign in (-1,1):
            bar(j,(sign*.058,-.46,.254),(sign*.009,.32,.165),.016,teal,5)
            bar(j,(sign*.15,.589,.127),(0,.35,.19),.022,gold,5)
        profile(j,[(.047,.223,.176),(.148,.224,.165)],oxide)
        badge(j,0,.107,.188,.063,brass)
        # A small codex and a pen on the belt opposite the lantern.
        m.box(j,(-.198,.009,.078),(.142,.231,.179),oxide)
        m.box(j,(-.198,.054,.088),(.158,.064,.182),brass)
        profile(j,[(.417,.403,.261),(.537,.378,.226),(.677,.188,.159)],teal,10)
        profile(j,[(.414,.412,.268),(.45,.406,.256)],sail,10)
        profile(j,[(.606,.242,.191),(.674,.25,.197),(.708,.17,.156)],bone)
        badge(j,0,.516,.243,.071,brass,6)
        badge(j,0,.516,.269,.046,mint,6)
        # Flexible split cape pivots at the nape, behind the walking legs.
        for sign in (-1,1):
            profile(94,[(-1.18,.142,.045,sign*.153,-.198),
                        (-.81,.184,.076,sign*.15,-.153),
                        (-.25,.196,.098,sign*.118,-.039),
                        (.008,.175,.065,sign*.076,0)], teal,6)
            bar(94,(.025*sign,-1.159,-.215),(.253*sign,-1.155,-.225),.014,gold,5)
        # Broad copper rain brim, dark recess, lamp-glass eyes, instrument pin.
        j = 85
        profile(j,[(-.182,.113,.114),(-.096,.164,.152),(.071,.195,.171),
                   (.15,.163,.171)],black,10)
        profile(j,[(.026,.376,.34),(.049,.367,.334)],gold,12)
        profile(j,[(.038,.385,.344),(.136,.232,.237),(.188,.131,.128),
                   (.206,.105,.099)],teal,12)
        profile(j,[(.16,.193,.189),(.185,.149,.142)],brass,10)
        bar(j,(0,.186,0),(0,.249,0),.063,gold,8)
        for sign in (-1,1):
            x = sign*.065
            badge(j,x,-.048,.147,.042,brass)
            badge(j,x,-.047,.171,.026,flame)
            bar(j,(sign*.2,.05,-.05),(sign*.183,-.196,-.039),.042,sail,5)
            bar(j,(sign*.308,.048,0),(sign*.31,-.108,0),.011,gold,4)
            bar(j,(sign*.31,-.106,0),(sign*.31,-.16,0),.021,mint,5)
        # The handle swings from the hand in world space. A separate wick
        # brightens and breathes inside a six-sided lantern cage.
        j = 93
        for side in (-1,1):
            bar(j,(0,0,0),(side*.102,-.083,0),.014,gold,5)
            bar(j,(side*.102,-.083,0),(side*.102,-.164,0),.016,brass,5)
        profile(j,[(-.203,.178,.178),(-.163,.141,.141),(-.126,.076,.076)],brass,8)
        profile(j,[(-.222,.173,.173),(-.202,.178,.178)],gold,8)
        profile(j,[(-.538,.07,.07),(-.491,.154,.154),(-.461,.178,.178)],brass,8)
        for n in range(6):
            x, z = .144*sin(tau*n/6), .144*cos(tau*n/6)
            bar(j,(x,-.213,z),(x,-.476,z),.015,dark,5)
        for y in (-.451,-.234):
            bar(j,(0,y-.012,0),(0,y+.012,0),.166,gold,8)
        profile(95,[(-.472,.099,.099),(-.403,.146,.146),
                    (-.267,.136,.136),(-.213,.098,.098)],mint,8)
        bar(95,(0,-.385,0),(0,-.316,0),.144,flame,10)

    for index in range(4):
        armour(40+11*index,index)
    listener()
    # The bell founder wears a separate fluted mantle and a brass casting cage.
    # Reuse the articulated hammer rig, with its own hammer head and faceplate.
    base = 108
    armour(base,1)
    profile(base,[(-.305,.39,.29),(-.276,.402,.316),(-.04,.331,.257),
                  (.057,.326,.226)],'862e21',12)
    profile(base,[(-.31,.39,.295),(-.27,.409,.322)],gold,12)
    profile(base,[(.432,.482,.282),(.515,.535,.315),(.722,.348,.245)],'794339',12)
    profile(base,[(.47,.52,.313),(.515,.55,.325)],brass,12)
    profile(base+1,[(.018,.282,.245),(.062,.283,.24),(.276,.207,.184),
                    (.335,.103,.098)],'945435',12)
    profile(base+1,[(.307,.148,.143),(.361,.145,.14)],gold,10)
    for k in range(9):
        u=tau*k/9.
        x,z=sin(u),cos(u)
        bar(base+1,(.302*x,.034,.247*z),(.175*x,.44+.115*(k%2),.16*z),.022,gold,5)
        bar(base,(.36*x,.643,.266*z),(.55*x,.47,.332*z),.016,brass,5)
    for side in (-1,1):
        bar(base+1,(side*.154,-.113,.161),(side*.051,-.046,.224),.031,hot)
        bar(base,(side*.42,.48,-.126),(side*.58,.792,-.14),.049,brass,6)
        bar(base,(side*.58,.792,-.14),(side*.50,.875,-.14),.036,gold,6)
        bar(base+9,(side*.12,0,1.16),(side*.24,0,1.16),.19,brass,9)
        bar(base+9,(side*.227,0,1.16),(side*.25,0,1.16),.165,hot,9)


def pose_wardens(data, g):
    """Write the guards, listener and optional bell founder to the GPU palette."""
    import numpy as np
    from math import sin, cos, tau, atan2, acos, hypot

    def rx(a):
        c,s = cos(a), sin(a)
        return np.array(((1.,0.,0.),(0.,c,-s),(0.,s,c)))

    def ry(a):
        c,s = cos(a), sin(a)
        return np.array(((c,0.,s),(0.,1.,0.),(-s,0.,c)))

    def rz(a):
        c,s = cos(a), sin(a)
        return np.array(((c,-s,0.),(s,c,0.),(0.,0.,1.)))

    def ease(t):
        t = min(1., max(0.,t))
        return t*t*(3.-2.*t)

    data[40:96] = 0.
    for i, n in enumerate((*g.foes, g.guide)):
        if n is None:
            continue
        guide = n is g.guide
        smith = not guide and i==4
        if guide:
            i = 4
        if smith:i=1
        base = 108 if smith else 40+11*i
        act, f = n.action, n.phase01
        if act == 'dead' and f >= 1.:
            continue
        fall = ease(f/.78) if act == 'dead' else 0.
        vanish = ease((f-.71)/.29) if act == 'dead' else 0.
        scale = (2.42 if smith else _WARDEN_HEIGHTS[i])/1.90
        root = ry(n.heading)*(scale*(1.-vanish))
        ground = np.array((n.x,n.y,n.z))

        def joint(k, p, r):
            data[base+k,:,:3] = root @ r
            data[base+k,:,3] = ground + root @ p

        t = g.clock + i*1.61
        pattern = n.pattern
        reverse = pattern == 'double' and n.beat == 1
        # Gates and thresholds are driven by the simulation's action clocks.
        # Wind-up, impact and recovery share key poses across state changes.
        pace = min(1., n.speed/1.4) if act in ('patrol','chase','return') else 0.
        phase = n.travel*tau/((1.16,1.10,1.32,1.25,1.2)[i]*scale)
        swing = sin(phase)*pace
        ready = cut = finish = step_up = pivot = 0.
        if act == 'windup':
            ready = ease(f/(.64 if pattern == 'slam' else .83))
            step_up = sin(tau*.5*ready)
        elif act == 'attack':
            # Accelerate through frame .32. The blade continues moving on
            # contact, then loses momentum as the arm reaches its stop.
            u = max(0., min(1., f/.32))
            v = max(0., min(1., (f-.32)/.56))
            ready = 1.-u*u
            finish = 1.-(1.-v)**3
            cut = 1.-ready-finish
            step_up = sin(tau*.5*u)
        elif act == 'recover':
            delay = .34 if pattern == 'slam' else .16
            finish = 1.-ease((f-delay)/(1.-delay))
            step_up = sin(tau*.5*finish)

        # Channels relative to a resting guard, in metres and radians.
        # Dip, drive, spine yaw/pitch, shield, upper roll/pitch, forearm
        # roll/pitch, blade yaw/pitch/roll, forward footing.
        contact = (0., .13, 0., .184, .11, 0., -1.04, 0., -.47, -.45, -.11, .95, .105)
        if pattern == 'slam':
            # Raise above the helmet, pause on the ratchet, bury the tool
            # just above the deck. The shield leads while the arm comes up.
            start = (.034, -.092, .16, -.19, -.67, .23, -2.12, .09, -2.27, -.03, -2.29, .12, -.11)
            end = (.174, .176, -.15, .46, .50, -.06, -.68, -.16, -.04, -.37, .038, .05, .20)
            contact = (*contact[:9], -.45, -.07, .12, .105)
        elif pattern == 'thrust':
            # The root lunge comes from the simulation. Keep the weapon level
            # and the leading foot lifted until the moving root settles.
            start = (.143, -.114, .64, .13, -.83, .22, .86, .13, -.41, -.43, -.26, .02, -.19)
            end = (.086, .146, -.20, .30, .44, -.07, -.88, -.08, -.18, -.21, -.047, .06, .215)
            contact = (*contact[:9], -.52, -.13, .04, .105)
            if act == 'attack':
                step_up *= 1.75
        elif pattern == 'sweep':
            # Turn the planted hips as well as the shoulders, wind clockwise,
            # then complete a full spin during the release and recovery.
            start = (.088, -.04, .30, .06, -.56, .64, -.70, .62, .38, .35, -.25, 1.32, -.12)
            end = (.115, .05, -.41, .20, .36, -.27, -.94, -.33, -.31, -1.06, .048, 1.45, .14)
            pivot = 2.10*ready-2.55*finish
            if act == 'recover':
                pivot -= tau*(1.-finish)
            contact = (*contact[:11], 1.48, .105)
        else:
            # The bell's return cut starts in the exact pose where the first
            # one ended. Pull a little farther back before swinging out.
            start = (.052, -.046, .52, 0., -.32, .93, -.49, 1.36, 1.44, 1.16, -.97, .95, -.13)
            end = (.068, .094, -.49, .23, .35, -.25, -.96, -.43, -.22, -1.45, .18, .95, .14)
            if reverse:
                start, end = end, (.09, .081, .37, .13, -.27, .86, -.68, .86, .90, 1.33, -.49, 1.16, -.08)
                if act == 'windup':
                    ready = 1.
                    step_up = 0.
                contact = (*contact[:10], -.205, 1.12, .105)
        (dip,drive,twist,lean,guard,upper_z,upper_x,lower_z,lower_x,
         yaw,pitch,roll,stance) = (a*ready + b*cut + c*finish for a,b,c in zip(start,contact,end))
        if reverse and act == 'windup':
            backswing = sin(tau*.5*f)
            twist -= .22*backswing
            yaw -= .28*backswing
            pitch -= .33*backswing
            guard += .27*backswing

        recoil = sin(f*tau*.5) if act == 'hurt' else 0.
        talk = min(1.,g.talk*3.) if guide else 0.
        dip += .106*recoil+.24*fall
        turn = ry(pivot)
        hip = turn @ (.039*swing, .755+.008*sin(t*3.)-.024*abs(swing)-dip, drive-.084*recoil)
        twist += .13*swing-.29*recoil
        body = turn @ ry(twist) @ rx(.032+.084*pace+lean-.32*recoil+1.09*fall) @ rz(.18*recoil+.32*fall-.043*swing)
        joint(0,hip,body)
        head = hip+body@(0,.89,.015)
        gaze = body @ ry(-.78*twist+.049*sin(t*1.77)) @ rx(.105*talk*sin(t*8.)-.69*lean)
        joint(1,head,gaze)
        if act == 'windup' or (act == 'attack' and f <= .42):
            # The side shutters flare wider once a heavy blow gains armour.
            flare = 1.+.055*sin(t*22.)+.075*ready
            joint(10,head,gaze @ np.diag((flare+.24*n.armored,flare,1.)))

        for index, sign in enumerate((-1,1)):
            # Two equal links aim at a foot target driven by distance walked.
            step = sign*swing
            lift = max(0.,sign*cos(phase))*pace*.12
            if sign == 1:
                lift += .115*step_up
            dz = .25*step+(stance if sign == 1 else -.28*stance)-drive+.084*recoil
            sole = .115
            # Compensate the lowest corner as the weight rolls from heel to toe.
            for _ in range(4):
                dy = hip[1]-sole-lift
                bend = acos(min(1.,hypot(dy,dz)/.68))
                angle = atan2(dz,dy)
                foot_roll = bend-angle-.35
                sole = .115*cos(foot_roll)+(.136 if foot_roll>0. else -.180)*sin(foot_roll)
            thigh = turn @ rx(-angle-bend)
            leg = hip+turn@(.145*sign,0,0)
            joint(5+index*2,leg,thigh)
            joint(6+index*2,leg+thigh@(0,-.34,0),turn @ rx(bend-angle))

        width = .295 if guide else .396*(1.,.96,1.15,1.04)[i]
        shoulder = hip+body@(width,.555,0)
        left = hip+body@(-width,.555,0)
        other = body @ rz(-.13) @ rx(-.21-.33*swing+guard-.38*talk-1.31*fall)
        joint(4,left,other)
        if guide:
            upper = body @ rz(.22) @ rx(-.39-.19*talk)
            lower = body @ rz(.13) @ rx(-1.24-.33*talk+.057*sin(t*2.3))
        else:
            upper = body @ rz(.14+upper_z) @ rx(-.25+.29*swing+upper_x)
            lower = body @ rz(.08+lower_z) @ rx(-1.+.19*swing+lower_x)
        elbow = shoulder+upper@(0,-.38,0)
        grip = elbow+lower@(0,-.37,0)
        joint(2,shoulder,upper)
        joint(3,elbow,lower)
        if guide:
            lamp = rz(.07*sin(2.6*t)) @ rx(.09*sin(2.14*t))
            joint(9,grip,lamp)
            joint(10,hip+body@(0,.56,-.17),body @ rx(.045+.037*sin(t*1.6)) @ rz(.04*sin(t*2.)))
            flicker = 1.+.055*sin(7.*t)+.026*sin(11.*t)
            joint(11,grip,lamp @ np.diag((flicker,1.,flicker)))
        else:
            blade = turn @ ry(.16+yaw+.09*swing) @ rx(.15+pitch-.38*recoil-.26*fall)
            joint(9,grip,blade @ rz(roll))

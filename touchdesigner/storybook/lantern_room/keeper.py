"""Die lines for the 2D keeper, in the 1670 x 942 Room_Clean illustration.

Each sheet moves rigidly about its own pin in keeper.vert. Neither the
painted fist on the left nor the background is part of any of these paths.
"""

# Hem and torso continue well under the shoulder cape. The overlap hides
# the seam as the keeper draws breath and the player turns the stage.
HEM = (
    (372,481),(426,402),(541,359),(686,361),(752,411),
    (766,455),(794,501),(781,493),(814,538),(804,534),(824,576),
    (810,562),(866,656),(848,646),(913,711),(899,707),(932,759),
    (903,749),(907,754),(886,745),(892,765),(870,749),(883,770),
    (389,770),(397,742),(377,755),(389,736),(365,751),(401,687),
    (375,710),(390,682),(347,676),(387,612),(373,624),(395,579),
    (353,599),(368,553),(331,557)
)

MANTLE = (
    (438,290),(468,283),(475,280),(510,300),(542,301),(562,284),
    (629,276),(668,300),(688,304),(697,320),(696,327),(722,335),
    (718,338),(770,365),(760,366),(768,375),(749,365),
    (801,408),(785,402),(790,408),(775,401),(798,422),(786,418),
    (803,442),(791,434),(819,475),(801,466),(803,471),(774,454),
    (791,472),(764,451),(769,466),(746,448),(756,476),(744,466),
    (747,501),(723,466),(722,480),(715,466),(714,519),(704,508),
    (701,552),(684,527),(676,529),(663,510),(657,523),(642,508),
    (628,519),(615,506),(601,485),(591,513),(584,507),(572,520),
    (570,509),(548,569),(538,546),(525,558),(523,536),(511,574),
    (503,567),(495,594),(480,577),(478,586),(464,576),(452,578),
    (463,543),(432,579),(435,563),(407,584),(413,566),(369,604),
    (376,581),(338,616),(342,592),(300,615),(321,566),(289,581),
    (317,540),(308,546),(349,494),(342,498),(370,455),(355,461),
    (386,422),(366,430),(396,397),(352,426),(373,396),(361,405),
    (384,374),(365,378),(396,348),(376,351),(405,325),(391,328),
    (413,311),(403,313),(430,300),(418,299)
)

# Floating locks behind the ears. The upper curls disappear under the crown.
MANE = (
    (551,196),(569,230),(565,295),(544,315),(517,303),
    (485,284),(471,280),(440,288),(451,277),(435,275),
    (441,271),(454,272),(476,263),(470,264),(482,255),
    (457,255),(467,249),(483,238),(473,238),(484,233),
    (505,231),(516,221),(522,220),(517,217),(501,215),
    (483,219),(493,213),(503,210),(522,211),(533,201),
    (524,201),(529,197)
)

# One continuous piece for horns, brow, face, ear and whiskers. The outer
# rim is deliberately cut along the amber hairline to keep the backlight.
PORTRAIT = (
    (544,199),(545,188),(548,177),(552,168),(558,160),(557,175),
    (559,189),(562,194),(583,190),(580,188),(589,187),(601,193),
    (612,201),(616,191),(617,178),(612,157),(621,165),(628,175),
    (634,190),(635,204),(631,216),(642,218),(637,225),(644,226),
    (646,233),(642,239),(642,246),(649,254),(649,262),(654,265),
    (654,268),(664,281),(660,284),(669,301),(658,293),(668,316),
    (651,307),(651,313),(646,310),(641,320),(639,317),(637,326),
    (633,320),(632,323),(619,317),(615,320),(607,315),(594,318),
    (587,314),(582,319),(579,312),(571,318),(573,307),(566,307),
    (556,297),(558,305),(550,302),(542,294),(533,298),(530,294),
    (518,296),(519,292),(510,283),(518,278),(529,265),(524,250),
    (526,238),(521,236),(534,228),(530,218),(541,216)
)

# These pendants share a knot but hang free of one another.
CORD_L = ((624,405),(636,403),(634,429),(634,469),(629,470),
          (634,483),(636,503),(623,504),(624,473),(617,469),(620,433))
CORD_R = ((638,403),(644,407),(648,427),(659,469),(641,473),(642,443))

# The sleeve lifts this fringe as the lantern comes forward. Its upper cut
# follows the existing stitched binding on the left side of the drawing.
FRINGE = (
    (375,351),(406,326),(393,328),(427,303),(440,296),(459,305),
    (489,329),(512,352),(537,371),(551,376),(532,406),(534,394),
    (519,420),(516,413),(502,442),(498,432),(480,474),(482,448),
    (462,464),(454,460),(442,483),(427,491),(435,469),(413,487),
    (383,515),(387,502),(366,522),(375,502),(338,532),(366,482),
    (341,498),(370,455),(354,460),(386,422),(375,424),(394,397),
    (352,426),(372,397),(362,404),(386,371),(366,378),(396,347)
)

# Name, signed depth on the stage, ordered outline. The IDs are stable
# because the shader uses them for parenting and choosing the pivot.
SHEETS = (
    ('hem', -168., HEM),
    ('mantle', -156., MANTLE),
    ('mane', -148., MANE),
    ('portrait', -137., PORTRAIT),
    ('leftCord', -149., CORD_L),
    ('rightCord', -148., CORD_R),
    ('fringe', -153., FRINGE),
)


def triangulate(path):
    """Ear clipping for the concave paper outlines. Runs only on SOP cook."""
    def cross(i, j, k):
        a,b,c = path[i],path[j],path[k]
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

    active = list(range(len(path)))
    if sum(cross(0,j-1,j) for j in active[2:]) < 0:
        active.reverse()
    while len(active) > 3:
        for n, j in enumerate(active):
            i, k = active[n-1], active[(n+1)%len(active)]
            if cross(i,j,k) <= 0:
                continue
            if any(cross(i,j,p)>=0 and cross(j,k,p)>=0 and cross(k,i,p)>=0
                   for p in active if p not in (i,j,k)):
                continue
            yield i,j,k
            active.pop(n)
            break
        else:
            raise ValueError('Intersecting keeper outline near %r' % (path[active[0]],))
    yield tuple(active)


def onCook(sop):
    sop.clear()
    sop.pointAttribs.create('uv')
    for layer, (_,z,outline) in enumerate(SHEETS):
        points = []
        for x,y in outline:
            p = sop.appendPoint()
            p.P = ((x*1280./1670.-640.)*.01, (640.-y*720./942.+.15*z)*.01, z*.01)
            p.uv = (x,y,layer)
            points.append(p)
        for triangle in triangulate(outline):
            face = sop.appendPoly(3, closed=True, addPoints=False)
            for n, index in enumerate(triangle):
                face[n].point = points[index]

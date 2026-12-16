"""Joinery and operating parts, authored to the collision surfaces of attic.Game."""
def build_props(m, scenery=True):
    from math import pi,sin,cos,tau
    elm='793e34'; dark='341d2b'; edge='a55a38'; brass='db9244'
    gold='ffbc59'; umber='4a242e'; iron='362130'; red='9e332d'; jade='287271'
    def board(g,x,y,z,w,h,d,color,bevel=1.2,angle=0):
        m.box(g,(x,y,z),(w,h,d),color,bevel,(0,0,angle))
    def stud(g,x,y,z,r=3,h=2,col=brass):
        m.rod(g,(x,y,z),(x,y,z+h),r,col,r*.86,8)
    def handle(g,x,y,z,r):
        stud(g,x,y,z,r+3,3,iron)
        stud(g,x,y,z+3,r,2,'93502d')
        m.torus(g,(x,y,z+9),r,2.65,brass,n=16)
        stud(g,x,y-r,z,4.2,10,gold)
    def cloud(g,x,y,z,d,scale=1):
        for dx,dy,r in [(0,0,9),(12,-3,6)]:
            pts=[]
            for i in range(13):
                a=i*.61
                pts.append((x+d*scale*(dx+r*cos(a)*(1-i/15)),y+scale*(dy+r*sin(a)*(1-i/15)),z))
            m.path(g,pts,1.45*scale,'c67542',n=5)
        m.path(g,[(x-26*d*scale,y+7*scale,z),(x-6*d*scale,y+7*scale,z),(x+8*d*scale,y+5*scale,z),(x+21*d*scale,y+6*scale,z)],1.4,'c67542',5)
    # The slides run inside the darker fixed case, behind the three carved fronts.
    for i,(l,r,y,h) in enumerate(((36,188,563,77),(128,295,503,60),(252,438,462,41))):
        g='drawer'+str(i);x=(l+r)*.5; w=r-l; mid=y+h*.5
        board('case',(l+444)*.5,mid,-65,444-l,h-1,69,'402333',2)
        board('case',(r+444)*.5,mid,7,444-r,h-2,75,'542834',2)
        for z in (-24,44):
            board('case',(l+444)*.5,y+9,z,444-l,8,7,'a96034')
        board(g,x,mid,0,w-2,h-3,134,elm,2.4)
        for j in range(4):
            board(g,x,y+3,-51+34*j,w+4,6,33,('b46239','a44f30')[j%2])
        board(g,x,mid,70,w-1,h-4,8,'602736',2)
        board(g,x,y+4,73,w+3,5,8,brass)
        board(g,x,y+h-4,73,w,4,8,'94422c')
        for k in (-1,1):
            u=x+k*(w/2-6)
            board(g,u,mid,75,7,h-7,4,iron)
            for t in (8,h-9):stud(g,u,y+t,77,2)
            cloud(g,x+k*.32*w,mid+1,75,k,.76 if i==2 else 1.1)
        handle(g,x,mid,74,9 if i==2 else 12)
    # Pull pin is attached to the right-hand stile of the base.
    for x in (160,199):
        board('case',x,600,77,12,23,18,edge)
        m.torus('case',(x,600,91),6.6,2,brass,axis='x',n=10)
    m.rod('pin',(145,600,91),(218,600,91),4.5,'e89a39')
    m.torus('pin',(211,600,91),10.5,2.7,gold)
    for x in (147,208):m.egg('pin',(x,600,91),(6,7,7),brass,n=8,rings=4)
    # Hollow serving tray with inlaid corners and a raised back lip.
    g='tray'
    for j in range(5):
        board(g,705.5,483,(j-2)*28,171,10,27.8,'b36036')
    board(g,705.5,495,0,166,25,142,umber,3)
    for side in (-1,1):
        board(g,705.5,492,72*side,171,26,8,'652433')
        board(g,705.5,479,74*side,174,4,7,brass)
        board(g,705.5,504,72*side,163,4,7,'da8142')
        board(g,705.5+side*82,493,0,6,24,146,edge)
        cloud(g,705+side*51,492,77,side,.85)
        for dx in (23,74):stud(g,705+dx*side,492,76,2.2)
    stud(g,705,492,76,11,2,brass)
    stud(g,705,492,78,9,1,jade)
    board(g,705,492,80,8,8,3,gold,1.,pi/4)
    m.lathe('tray',(685,478,-35),[(-6,14),(-4,18),(0,19)],iron)
    m.lathe('bell',(685,478,-35),[(-27,2),(-25,5),(-21,5),(-19,9),(-14,12),(-9,15),(-7,18),(-5,18)],'ffc060')
    m.torus('bell',(685,470,-35),16,1.7,edge,'y')
    m.egg('bell',(685,451,-35),(4.5,4,4.5),gold)
    for i in range(2):
        g='plank'+str(i);x=483.5+91*i
        board(g,x,488,0,90,20,124,elm if i==0 else jade,2.1)
        for d in (-1,1):
            for t in (-1,1):
                board(g,x+34*d,488,62*t,9,19,6,brass)
                stud(g,x+34*d,488,65*t)
            board(g,x+34*d,479,0,8,2,121,brass)
            board(g,x,488,63*d,15,15,4,iron,1,pi/4)
        if i==0: board(g,x,488,66,9,9,4,gold,1,pi/4)
        else: m.torus(g,(x,488,66),5.5,1.7,gold,n=12)
    # Right gantry and real winding drum.
    for j in range(5):
        board('shelf',1030,434,(j-2)*36,471,14,35.5,('874332','974c32')[j%2])
    board('shelf',1030,450,0,470,22,174,'522631',3)
    for y in (435,454):board('shelf',1030,y,89,474,4,5,'b3653b')
    for x in (838,1224):
        # In play, the shelf is wall mounted. Long legs would cut through
        # the painted tea service and cushion when the viewer turns.
        if scenery:
            board('shelf',x,546,-83,28,186,40,'472333',2)
        for d in (-1,1):
            if scenery:
                board('shelf',x+23*d,481,-78,80,13,30,elm,2,-.81*d)
            board('shelf',x+14*d,467,49,44,13,47,edge,2,-.53*d)
        for i in range(3):board('shelf',x,463+i*8,54,64-15*i,9,52,('803a2f',umber,elm)[i])
        stud('shelf',x,471,81,5)
    # Triangular support shoe on a channel; it slides down and left as it engages.
    verts=[(x,y,z) for z in (-43,37) for x,y in ((814,424),(849,424),(849,397))]
    m.mesh('wedge',verts,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'ca6736')
    stud('wedge',839,416,37,4,3,brass)
    for x in (968,1007):
        board('shelf',x,405,-50,10,47,32,elm,3)
        stud('shelf',x,395,-34,4)
    m.rod('drum',(954,391,-50),(1028,391,-50),7,brass)
    for x in (975,1000):m.rod('drum',(x-3,391,-50),(x+3,391,-50),21,iron,n=16)
    for i in range(5):m.torus('drum',(978+4.5*i,391,-50),14.5,2.45,'be773b','x',n=14)
    m.path('drum',[(1020,391,-50),(1020,368,-50),(1050,368,-50)],4,brass)
    m.rod('drum',(1032,368,-50),(1053,368,-50),6,umber)
    for x in (1088,1102,1116):
        board('shelf',x,425-(x-1088)*.43,-45,24,11,48,'914d38')
    if not scenery:
        return
    # Shoji frame: separate sheets and ribs, real metal guides on the front.
    board('screen',1070,259,-190,404,337,8,'e4ab75')
    for x in range(870,1271,40):
        board('shelf',x,259,-181,4.3,337,9,'542434',.6)
    for y in range(98,429,46):
        board('shelf',1070,y,-181,400,4.5,9,'562a31',.6)
    for x in (871,1271):
        board('shelf',x,257,-178,15,357,22,umber,2)
    for y in (91,424):board('shelf',1070,y,-176,418,15,25,elm,2)
    for j,(x,y) in enumerate(((1042,319),(1165,190))):
        g='boltHigh' if j else 'boltLow'
        for d in (-1,1):
            board('shelf',x+29*d,y+7,-161,13,48 if j else 32,20,iron)
            board('shelf',x+29*d,y+6,-146,8,40 if j else 24,5,'a46539')
            for t in (-1,1):stud('shelf',x+29*d,y+6+t*(17 if j else 9),-143,2)
        board(g,x,y,-149,105,14,14,elm,2)
        board(g,x,y-4,-141,99,2,3,brass,.6)
        handle(g,x,y+7,-141,8)
    # Two pocket doors and a small pagoda canopy at the exit.
    board('doorLight',1214,381,-96,91,92,7,('ffb24d',.90))
    for side in (-1,1):
        g='doorL' if side<0 else 'doorR'
        x=1214+side*22.5
        board(g,x,381,-86,45,92,7,'772e2b')
        for j in (-1,0,1):board(g,x+13*j,381,-81,3,91,5,'b86635')
        board(g,x,382,-77,45,6,4,brass)
        stud(g,1214+side*7,382,-74,4)
        board('shelf',1214+side*49,381,-85,10,95,38,umber)
    for i in range(10):
        x=1214+(i-4.5)*13
        s=(i-4.5)/4.5
        board('shelf',x,326-9*s*s,-85,15,14,79,'302039',1,-.35*s)
        board('shelf',x,332-9*s*s,-45,15,3,4,brass,.5,-.35*s)
    board('shelf',1214,313,-85,83,10,51,'71302f')
    m.torus('shelf',(1214,319,-42),10,2,brass)
    board('shelf',1214,319,-42,9,9,3,red,1,pi/4)

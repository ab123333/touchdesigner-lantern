"""The surveyor's leaf for the suspended church. Use the collision plan itself.

Draw only fixed masonry into the atlas. The deck, gate, cable, passenger
and collected milestones are shown by court.frag from the live pose.
"""
import math


def draw(a):
    m=a.M
    draw_x,draw_y=a.ox,a.oy
    a.ox,a.oy=2560,2426
    paper=a.roughen()
    a.atlas.paste(paper.crop((0,80*a.S,paper.width,640*a.S)),a.px(0,80))
    gold,pale,blue,line=a.BRASS,a.PALE,a.BLUE,a.LINE
    ink=a.INK
    body='#213133'
    def t(x,y,value,size=16,c=pale,align='l',face='song',weight=625,w=252):
        a.text(x,y,value,size,c,align,face,weight,w,shadow=.86)
    def curve(x,y,r,start,end,c,w=.76):
        n=max(8,round(abs(end-start)*r/4.))
        a.line([(x+math.cos(start+i*(end-start)/n)*r,y+math.sin(start+i*(end-start)/n)*r)
                for i in range(n+1)],c,w)
    def stamp(x,y,r):
        a.dot(x,y,r,'#172223','#464b42',.87)
        for j in range(8):
            ang=math.pi*j/4.
            a.dot(x+.59*r*math.cos(ang),y+.59*r*math.sin(ang),.273*r,None,'#484738',.86)
        a.dot(x,y,.36*r,None,'#66604a')
        a.dot(x,y,.22*r,'#3f433b','#464b42')

    cx,_,cz=m.TIDE_CENTRE
    u=10.35
    def xy(x,z):return (640.+u*(x-cx),341.-u*(z-cz))
    a.rect(640,360,1224,536,None,line,1)
    a.rect(640,360,1215,527,None,'#474132',.52)
    for x in (33,1247):
        for y in (97,623):a.gem(x,y,5,a.OLD)
    for x in (329,951):
        a.line([(x,132),(x,588)],line,.7)
        for y in (132,588):a.gem(x,y,3,gold)
    # Washed contours under the ribs. The bridge must read as empty space
    # when disconnected. No ornamental line runs through the actual opening.
    for r in (98,115,163,169,206,214,231):
        for j in range(4):
            q=math.pi*.5*j
            curve(640,341,r,q+.129,q+1.441,'#424338' if r%2 else '#363833')
    for x,z,r,_ in m.TIDE_PIERS:stamp(*xy(x,z),r*u)
    a.compass(383,164,20)
    # Upper walls and stairs are lighter, with real steps drawn across
    # the direction of travel. Recess the jump and the elevator pocket.
    for l,r,b,z,y in m.TIDE_LANDS:
        x,v=xy((l+r)/2.,(b+z)/2.)
        w,h=(r-l)*u,(z-b)*u
        a.rect(x+2,v+4,w+1,h+1,ink)
        a.rect(x,v,w,h,'#4b4030' if y>79 else body,gold if y>79 else '#a59770',1.44)
        a.rect(x,v,w-6,h-6,None,'#86735b' if y>79 else '#526769',.76)
    for start,end,r,n in m.TIDE_FLIGHTS:
        x,y=xy(*start[::2])
        v,w=xy(*end[::2])
        horizontal=v!=x
        dx=0. if horizontal else r*u
        dy=r*u if horizontal else 0.
        a.rect((x+v)*.5,(y+w)*.5,abs(v-x)+2*dx,abs(w-y)+2*dy,
               '#41382c' if end[1]>79 else body,gold,1.13)
        for j in range(n+1):
            a1,b1=a.point((x,y),(v,w),j/n)
            a.line([(a1-dx,b1-dy),(a1+dx,b1+dy)],'#625a47' if j%4 else '#898067',.78)
        a.arrow(a.point((x,y),(v,w),.26),a.point((x,y),(v,w),.74),a.LIGHT)
    # Levers sit on circular sockets also used for the in-game markers.
    for xyz in (m.TIDE_HANDLE,m.TIDE_RELIC,m.TIDE_GONG,m.TIDE_CAGE):
        x,y=xy(*xyz[::2])
        a.dot(x,y,13,ink,gold,1.1)
        a.dot(x,y,10,body,line)
    for x,z in m.TIDE_STOPS:a.dot(*xy(x,z),2.3,gold,ink)
    for sign in (-1,1):
        for j in range(8):
            a.dot(*xy(12.62+.387*j,-521.18 if sign<0 else -522.93),.91,a.RED)
    a.dashes((640,411),(640,443),a.RED,4,1.4)
    for x in (534,746):
        a.dot(x,206.45,5,ink,line)
    a.dashes((570,206.45),(710,206.45),a.RED,5,1.)
    a.line([(640,189),(640,204)],a.OLD,1.26)
    a.dot(640,207,5,a.RED,ink)
    # Labels attach to the accessible side of each landmark, never over
    # the avatar marker on the playable floor.
    for x,y,d,value in ((675,145,30,'北索'),(686,206,46,'摆锤'),(767,378,37,'东闸'),
                         (616,474,-5,'钟舌'),(521,512,-45,'吊台'),(640,583,0,'悬潮钟'),
                         (587,309,0,'转桥'),(469,336,0,'西廊'),(810,336,0,'东廊')):
        if d:a.line([(x,y),(x+d,y)],a.OLD,.9)
        t(x+d+(8 if d>0 else -8 if d<0 else 0),y,value,16,a.PAPER,
          'l' if d>0 else 'r' if d<0 else 'c')
    a.arrow((355,548),(394,548))
    t(375,581,'潮镜关',16,pale,'c')
    # Chapel title, concise controls and reward ledger.
    t(67,151,'悬 潮 圣 堂',31,a.PAPER,weight=735)
    t(69,190,'T H E    T I D A L    C H O I R',12,gold,face='roman')
    a.line([(67,217),(287,217)],line)
    for y,title,keys in ((255,'圆心转桥','捏合  /  E  /  □'),
                         (337,'北廊停摆','响指  /  G  /  L1 + □'),
                         (419,'南廊越隙','疾跑后按空格  /  ×')):
        a.gem(73,y,3,gold)
        t(91,y,title,19,a.PAPER)
        t(91,y+32,keys,16,pale,face='sans',weight=510)
    a.line([(67,490),(287,490)],line)
    t(68,529,'X  /  L3      海岸总图',17,gold)
    t(68,566,'Q  /  触摸板      收起',17,gold)
    t(985,148,'巡 礼 札 记',21,gold)
    a.line([(984,176),(1210,176)],line)
    for y,title,tip in ((211,'松开北索','东闸开启，登上钟楼'),
                        (294,'收回残钟舌','药瓶上限增加一瓶'),
                        (377,'敲响悬潮钟','获得返响与三份余烬')):
        t(1016,y,title,19,a.PAPER)
        t(1016,y+31,tip,16,pale,face='sans',weight=510)
    a.line([(984,448),(1210,448)],line)
    t(985,481,'西侧吊台',18,gold)
    t(985,522,'下',15,pale)
    t(1204,522,'上',15,pale,'r')
    t(985,558,'敲钟后可在两端召回',16,pale,face='sans',weight=510)
    a.ox,a.oy=draw_x,draw_y

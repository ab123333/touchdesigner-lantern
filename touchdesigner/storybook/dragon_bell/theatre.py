"""Layer registration in illustration coordinates. Keep these paths in pixel units."""
import numpy as np
import math

# Hinged paper cut-outs share the same depth buffer as the moving solid props.
# The front of the dragon comes from the supplied drawing, the revealed scales
# behind the arm and fan from a clean plate. Neither contains scenery props.
BODY = (
    (118,384),(132,369),(158,364),(142,358),(171,351),(192,322),
    (180,314),(192,304),(189,283),(205,261),(198,250),(221,237),
    (252,234),(271,220),(306,218),(351,195),(397,175),
    (482,195),(589,300),(555,414),(593,479),(583,520),(568,548),
    (518,555),(496,603),(544,628),(615,667),(666,700),(702,727),
    (708,741),(676,754),(647,746),(630,750),(607,748),(594,763),(568,751),(544,746),(521,761),(461,743),(363,731),(277,688),
    (207,602),(181,545),(190,503),(179,474),(146,447),(138,423),
    (117,410),(100,398))
HEAD = (
    (332,277),(405,177),(439,139),(480,136),(470,102),(448,82),
    (426,53),(471,87),(503,101),(476,52),(472,20),(476,4),
    (479,30),(512,54),(506,56),(539,112),(532,107),(561,155),
    (601,174),(565,123),(588,131),(607,154),(608,137),(617,145),
    (616,155),(636,184),(667,213),(653,174),(694,213),(730,239),
    (747,270),(752,243),(747,225),(715,211),(708,196),(694,192),
    (673,128),(655,116),(646,89),(661,109),(692,122),(716,158),
    (705,152),(733,176),(743,163),(753,180),(775,206),(786,235),
    (785,261),(775,281),(777,308),(784,324),(777,348),(784,381),
    (760,396),(767,439),(742,451),(721,478),(712,473),(674,505),
    (679,480),(668,464),(657,461),(651,442),(665,426),(648,419),
    (633,422),(609,452),(591,466),(590,448),(574,451),(546,463),(493,426),
    (470,392),(407,357),(411,322),(364,304))
MANE = (
    (179,260),(207,235),(228,223),(264,218),(284,220),(321,208),(297,198),
    (330,174),(365,161),(371,148),(358,141),(326,146),(301,169),
    (272,174),(247,159),(219,156),(229,147),(206,145),(222,139),
    (266,137),(301,157),(327,124),(352,117),(383,119),(412,145),
    (447,141),(469,151),(493,182),(563,199),(596,220),(610,254),
    (563,264),(573,282),(511,273),(531,297),(562,320),(491,300),
    (451,326),(422,323),(386,331),(345,316),(320,292),(283,286),
    (255,274),(202,287),(178,284))
WHISKERS = ((413,352),(438,343),(468,357),(450,354),(479,374),
    (508,360),(538,348),(563,360),(590,358),(607,387),(564,384),
    (528,367),(505,377),(483,374),(463,382),(440,361))
PAW = ((460,513),(535,540),(565,550),(659,591),(750,644),(805,660),
    (820,667),(839,672),(858,686),(869,705),(863,728),(849,711),
    (837,729),(824,720),(811,719),(799,730),(789,722),(757,727),
    (738,728),(734,739),(714,738),(694,728),(666,703),(571,650),
    (519,620),(486,583),(460,561))
EXIT = ((1386,792),(1386,781),(1411,781),(1411,767),(1431,766),
    (1431,754),(1451,750),(1452,703),(1391,699),(1391,685),(1454,685),
    (1455,611),(1422,590),(1443,592),(1436,568),(1468,566),(1520,537),
    (1536,553),(1566,539),(1606,569),(1600,592),(1620,590),
    (1587,611),(1588,746),(1650,747),(1730,769),(1785,777),
    (1785,940),(1648,900),(1560,876),(1480,852),
    (1417,801))
LEFTBANK = (
    (-216,333),(-92,336),(-51,347),(-24,380),(20,388),(43,387),
    (62,375),(90,375),(114,385),(130,381),(159,388),(168,399),
    (192,411),(240,491),(215,510),(204,535),(231,543),(251,561),
    (266,579),(277,606),(292,616),(305,646),(337,636),(352,638),
    (386,652),(402,668),(418,694),(443,691),(467,699),(485,719),
    (500,725),(516,758),(540,742),(564,735),(580,739),(597,754),
    (612,745),(629,749),(641,764),(603,769),(588,763),(556,758),
    (513,770),(473,769),(445,762),(424,751),(409,752),(390,749),
    (373,761),(353,768),(340,774),(341,813),
    (379,826),(447,829),(420,880),(379,922),(311,956),(232,977),
    (134,988),(-216,1020))
POST = ((688,824),(914,824),(892,862),(871,909),(821,948),(786,924),
        (762,911),(721,909),(698,871))

PAGES = (('body',-212,BODY),('locks',-185,MANE),('head',-174,HEAD),
         ('moustache',-165,WHISKERS),('foot',-139,PAW),('gate',-57,EXIT),
         ('landing',-116,LEFTBANK),('pier',-110,POST))
GROUPS = FAN_GROUPS+BELL_GROUPS+('frame',)+tuple(k for k,_,_ in PAGES)
assert len(GROUPS)<=30

def dragon_mesh():
    m=Mesh()
    build_fan(m)
    build_bell(m)
    g='frame'
    def rail(x,y,z,w,h,d,col,b=2.):
        m.box(g,(x,y,z),(w,h,d),col,bevel=b)
    # The rear frame carries the bell when the front spans are hanging.
    rail(1212,802,-115,432,32,70,'59363a')
    rail(1212,782,-115,432,11,81,'ab6941')
    rail(1212,790,-71,423,3,4,'eeb15a')
    for x in (1037,1213):
        rail(x,812,-113,26,75,32,'694436')
        rail(x,840,-113,39,13,36,'a0693d')
        m.rod(g,(x-3,825,-99),(x+85,805,-99),6,'785440',n=6)
    for side,x,w in [('R',1320,146),('L',296,81)]:
        rail(x,798,0,w,42,132,'62423b')
        rail(x,781,0,w+3,14,133,'c08b59')
        rail(x,790,67,w,4,6,'eeb76d')
        rail(x,818,56,w,5,18,'aa6845')
        for j in range(4):
            rail(x+w*((j+.5)/4.-.5),775,0,w/4.-1.,5,130,'d0a372',1.)
    # Swinging collar stays behind the tower post. Its squares catch the light.
    for j in range(11):
        def chain(i):
            u=i/11.
            return (558.+482.*u,542.+139.*u+15.*math.sin(u*math.pi),-121.)
        m.rod(g,chain(j),chain(j+1),4.,'8b583a',n=6)
        if j:
            q=chain(j)
            m.box(g,q,(15,16,9),'ae7141',1.4,rot=(0,0,.29))
            m.box(g,(q[0],q[1],q[2]+5.),(5,5,3),'efbc72',.7)
    for name,z,p in PAGES:
        m.mesh(name,[(x,y-.13*z,z) for x,y in p],list(triangulate(p)),'ffffff')
    return m

def onCook(s):
    s.clear()
    for key in ('Cd','uv'):
        s.pointAttribs.create(key)
    for name,v,faces,paint in dragon_mesh().parts:
        pts=[]
        tag=(float(GROUPS.index(name)),paint[3],0.)
        for x,y,z in v.tolist():
            pt=s.appendPoint()
            pt.P=((x-792.5)*.01,(800.-y)*.01,z*.01)
            pt.uv=tag
            pt.Cd=(*paint[:3],1.)
            pts.append(pt)
        for face in faces:
            f=s.appendPoly(len(face),closed=True,addPoints=False)
            for i,n in enumerate(face): f[i].point=pts[n]

def dragon_pose(game):
    ids=np.eye(3)
    table=np.zeros((37,3,4),dtype='f')
    table[:len(GROUPS),:,:3]=ids
    def place(name,d=(0,0,0),pivot=(0,0,0),r=ids):
        p=np.asarray(pivot)
        mat=table[GROUPS.index(name)]
        mat[:,:3]=r
        mat[:,3]=p-r@p+d
    pose_fan(game,place)
    pose_bell(game,place)
    t,b,s=game.clock,game.blast,game.sniff
    def ramp(x):
        x=max(0.,min(1.,x))
        return x*x*(3.-2.*x)
    breath=math.sin(t*2.16)*(1.-ramp(s/.22))
    gather=ramp(s/.44)*(1.-ramp(b/.14))
    sneeze=ramp(b/.14)*(1.-ramp((b-.15)/.68))
    recoil=math.sin(14.*max(0.,b-.16))*math.exp(-6.*max(0.,b-.16))
    nod=.011*breath-.097*gather+.128*sneeze-.074*recoil
    drift=(1.7*breath-21.*gather+36.*sneeze,-2.1*breath-11.*gather+10.*sneeze,0.)
    pivot=np.array([511.,334.+.13*174.,-174.])
    place('head',drift,pivot,turns((0,0,nod)))
    # Mane and thin beard move with a short delay around separate pins.
    place('locks',np.array(drift)*.55,pivot,turns((0,0,.75*nod+.016*math.sin(2.14*t-.7))))
    place('moustache',drift,pivot,turns((0,0,nod+.035*math.sin(4.*t)+.21*sneeze)))
    up=ramp(b/.32)*(.52+.48*(1.-ramp((b-.44)/1.05)))
    place('foot',(0.,-9.*up,0.),(504.,559.,-139.),turns((0,0,-.41*up)))
    def spot(name,x,y,z):
        pos=table[GROUPS.index(name)]@np.array((x,y-.13*z,z,1.))
        return (pos[0],pos[1]+.13*pos[2])
    table[30,0]=t,s,b,game.door
    table[30,1]=game.paper_x,game.paper_y,game.lift,int(game.near)
    table[30,2]=game.hand_x,game.hand_y,int(game.gripped),int(game.hover)
    table[31,0]=game.x,game.y,game.face,game.phase
    table[31,1]=(*spot('head',735.,443.,-174.),sneeze,gather)
    table[31,2]=(*spot('head',706.,362.,-174.),breath,up)
    return table

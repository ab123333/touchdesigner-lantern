"""Rain Coast cartography. UV origin, scale and the pin positions match court.frag."""
from pathlib import Path
import math
import numpy as np
from PIL import Image

SIDE=576
CX=639
CY=334

def land(a):
    m=a.M
    from terraces import grade
    h=grade(Path(__file__).parent/'data')['height']
    m.install_coast(h)
    x,z=np.meshgrid(np.arange(-576,577,2),np.arange(-896,257,2))
    cut=(abs(x)<80)&(z> -24)&(z<228)
    h[cut]=[m.heath_height(float(u),float(v)) for u,v in zip(x[cut],z[cut])]
    h=np.asarray(Image.fromarray(h[::-1]).resize((SIDE*a.S,SIDE*a.S),Image.Resampling.BICUBIC))
    g=np.random.default_rng(4641)
    y,x=np.mgrid[:h.shape[0],:h.shape[1]]/a.S
    dy,dx=np.gradient(h)
    slope=np.hypot(dy,dx)
    light=np.clip((.84+.69*dy+.54*dx)/np.sqrt(1.+slope*slope),.25,1.34)
    sand=np.stack([np.interp(h,[14,21,42,57,89,113,136],v) for v in
        ((148,169,112,99,156,190,227),(143,149,118,99,132,165,214),(103,105,85,69,82,127,181))],2)
    water=np.stack([np.interp(h,[-4,3,11,15],v) for v in
        ((23,28,47,74),(39,54,80,109),(43,58,77,92))],2)
    wave=np.maximum(0,1.-np.abs((h+3.4)%3.6-1.8)/.17)*10*(h>2)
    wave+=np.maximum(0,1.-np.abs(h-14.3)/.49)*58
    wave+=np.maximum(0,1.-np.abs(h-12.8)/.24)*31
    wave+=2.4*np.sin(y*2.1+1.3*np.sin(x*.11))
    contour=np.abs((h-1.5)%6.6-3.3)
    hatch=np.maximum(0,1.-np.abs((x-y+1.1*np.sin(.25*x)+dy)%3.76-1.88)/.8)
    shadow=1-np.clip(.45+.72*light,0,1)
    hillshade=36*np.maximum(0,1-contour/(.27+slope*.49))
    hillshade+=hatch*np.clip(slope*1.5,0,1)*(14+72*shadow)
    paper=np.where((h>=m.TIDE)[...,None],sand*light[...,None]-hillshade[...,None],
                   water+wave[...,None])
    grain=g.normal(0.,5.6,h.shape)+np.sin(.21*x-.091*y)+2.17*np.cos(.71*x+.29*y)
    # Vignette and graticule on a worn survey sheet.
    falloff=np.clip(np.minimum(np.minimum(x,y),np.minimum(SIDE-x,SIDE-y))/28,0.,1.)
    grain+=3.*(np.minimum(np.abs((x+36)%72-36),np.abs((y+36)%72-36))<.66)
    paper=paper*(.53+.47*falloff[...,None])+grain[...,None]
    return Image.fromarray(np.clip(paper,4,242).astype('uint8'))

def draw(a):
    m=a.M
    a.ox,a.oy=2560,1320
    a.atlas.paste(a.roughen(),a.px(0,0))
    line,rect,dot,gem,text,poly=a.line,a.rect,a.dot,a.gem,a.text,a.poly
    paper,muted,brass,ink,blue,red=a.PAPER,a.PALE,a.BRASS,a.INK,a.BLUE,a.RED
    rect(640,360,1226,666,None,a.LINE)
    rect(640,360,1217,657,None,'#514a37',.5)
    for x in (36,1244):
        for y in (36,684):gem(x,y,5,a.OLD)
    def xy(v):return (CX+v[0]*.5,CY-160.-v[2]*.5)
    a.atlas.paste(land(a),a.px(CX-288,CY-288))
    rect(CX,CY,SIDE,SIDE,None,a.OLD)
    rect(CX,CY,SIDE+7,SIDE+7,None,a.LINE)
    for i in range(25):
        x=CX-288+i*24
        y=CY-288+i*24
        s=7 if i%3==0 else 3
        for sign in (-1,1):
            line([(x,CY+288*sign),(x,CY+(288-s)*sign)],a.OLD,.8)
            line([(CX+288*sign,y),(CX+(288-s)*sign,y)],a.OLD,.8)
    for name,width,road in m.COAST_ROADS:
        points=list(map(xy,road))
        line(points,'#473117',3.2 if width>=3 else 2.3)
        line(points,'#f5d493',1.5 if width>=3 else .88)
    for road in m.LANDS:
        points=list(map(xy,road))
        line(points,'#392f20',2.61)
        line(points,'#ebd498',1.07)
    for j,(p,q,w) in enumerate(m.SPANS):a.dashes(xy(p),xy(q),'#f2dcab',2.84,1.36)
    # Architecture is inscribed in the field. Which site names are legible,
    # lost ash, lit fires and the active destination are composited at runtime.
    def steeple(x,y,w,h):
        poly([(x-w,y),(x-w,y-h),(x,y-h-1.59*w),(x+w,y-h),(x+w,y)],ink,brass,.86)
        line([(x,y-2),(x,y-h+2)],a.OLD,.75)
    for j,(x,h,z) in enumerate(m.COAST_NODES):
        u,v=xy((x,h,z))
        if j in (3,6,8):
            for k in (-1,1,0):
                steeple(u+6*k,v,3.2,12+6*(k==0 if j!=3 else k!=0))
        elif j==5:
            for r in (7.8,5.1):
                dot(u,v-5,r,None,ink,2.71)
                dot(u,v-5,r,None,brass,.96)
            gem(u,v-5,2.34,paper)
        elif j==2:
            for r in (10.,6.):
                dot(u,v-4,r,ink,red,1.13)
            gem(u,v-4,2.65,brass,brass)
        elif j==1:
            steeple(u,v,3.8,11)
            for k in range(4):
                angle=.374+k*math.pi/2
                x,y=math.cos(angle),math.sin(angle)
                poly([(u,v-10),(u+12*x,v-10+12*y),(u+12*x-3.5*y,v-10+12*y+3.5*x)],ink,brass,.74)
        elif j==9:
            poly([(u-6,v-2),(u+5,v-17),(u+5,v-2)],ink,brass)
            line([(u-9,v),(u+8,v)],ink,2.1)
        elif j==7:
            for t in (-1,1):line([(u-6*t,v),(u+6*t,v-12)],ink,2.53)
        elif j==12:
            line([(u-16,v+1),(u-16,v-9),(u+13,v-9),(u+13,v+1)],ink,4.3)
            line([(u-16,v+1),(u-16,v-9),(u+13,v-9),(u+13,v+1)],brass,1.61)
            for k in (-1,1):steeple(u+(15 if k<0 else 13)*k,v,3.27,12.74 if k<0 else 8.)
            dot(u,v-6,5.19,ink,brass,1.316)
        elif j==10:
            for t in (-2,2):line([(u-9,v+t),(u+9,v+t)],ink,1.41)
        else:steeple(u,v,4,10)
    # Suspended choir, on the right bank of the northbound pilgrim road.
    u,v=xy(m.TIDE_CENTRE)
    line([(u-15,v+10),(u-5,v+10),(u-5,v),(u+5,v),(u+5,v+10)],ink,3.5)
    line([(u-15,v+10),(u-5,v+10),(u-5,v),(u+5,v),(u+5,v+10)],brass,1.3)
    dot(u,v-2,7.,ink,blue,1.23)
    gem(u,v-2,3.12,brass)
    line([(u+6,v-5),(u+19,v-15),(u+27,v-15)],brass,.95)
    text(u+60,v-15,'悬潮圣堂',15,paper,shadow=1.47)
    for k in (-2,2,-1,1,0):steeple(CX+k*5,83,3.3,17-abs(k)*4)
    text(CX+53,69,'灰烬王庭',16,paper,shadow=1.74)
    text(704,122,'双印门',14,paper,shadow=1.43)
    line([(CX+2,111),(670,111),(676,121)],paper,.9)
    rect(820,590,78,23,'#151714',a.LINE)
    line([(795,583),(795,586),(845,586),(845,583)],brass,1.03)
    text(820,594,'100 m',11,brass,face='roman')
    a.compass(404,103,21)
    text(67,83,'暮 雨 海 岸',31,paper,'l',weight=730)
    text(68,117,'T H E    R A I N    C O A S T',13,brass,'l','roman')
    line([(68,144),(313,144)],a.LINE)
    text(68,174,'前往北方的王庭',20,brass,'l')
    text(68,207,'两枚印记，各有两种取得方法。',15,muted,'l','sans',450)
    for i,(title,hint1,hint2) in enumerate((
       ('西印  ·  潮声修院','趁回声还在，连续敲响两座钟。','也能在峡谷西岸点燃祭坛。'),
       ('东印  ·  长明冶塔','乘升降台或绕外廊登顶点火。','也能击败东庭持誓者后取印。'),
       ('北门  ·  灰烬王庭','集齐两印，穿过中庭的北门。','击败摄政王，深入水道敲钟。'))):
        y=257+i*118
        gem(75,y,4.31,[red,blue,brass][i])
        text(92,y,title,18,paper,'l')
        for j,hint in enumerate((hint1,hint2)):
            text(68,y+32+j*25,hint,15,muted,'l','sans',450,258)
    text(68,600,'校准失时天仪，显出全部地名。',15,brass,'l','sans',520)
    text(965,78,'火盆传送',21,brass,'l')
    line([(965,98),(1209,98)],a.LINE)
    rect(1086,139,238,50,'#191812',a.LINE,.77)
    for x in (968,1204):gem(x,139,3.8)
    for i,(cmd,key) in enumerate((('选火盆','A / D   ·   左摇杆'),('传送','E   /   □'),('切换王庭图','X   /   L3'))):
        text(965,192+32*i,cmd,16,muted,'l','sans',470)
        text(1208,192+32*i,key,16,paper,'r')
    text(965,305,'行旅',21,brass,'l')
    line([(965,325),(1209,325)],a.LINE)
    a.controls(965,355,[('上马或下马','X   /   L3'),('疾跑','Shift  /  右键  /  长按 ○'),
        ('跳跃  ·  翻滚','空格  ·  C'),('点火','响指  /  G  /  L1 + □'),
        ('交互','捏合  /  E  /  □'),('锁敌','中键  /  R3'),('饮药  ·  防御','1  ·  F')])
    text(965,600,'R  回火盆     O  观景     F2  音量',15,brass,'l','sans',530)
    line([(67,632),(1210,632)],a.LINE,.8)
    text(68,659,'Q   /   触摸板    收起',16,paper,'l')
    text(1209,659,'M   /   Options    回岛',16,paper,'r')
    for x,c,tag in [(400,brass,'已点亮'),(546,blue,'失落余烬'),(711,paper,'当前位置'),(864,red,'遗物')]:
        dot(x-41,659,5,ink,c,1.19)
        gem(x-41,659,2,c,c)
        text(x+9,659,tag,15,muted)
    a.ox,a.oy=0,0

"""Cartography and Chinese typography for the live 1280x720 Court HUD.

Run on Windows with the two Simplified Chinese Noto variable fonts installed.
The map and controls come from the real traversable geometry. These are the
only pre-rendered elements of the court. The sky and all props are in UE.
"""
import math
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from source import ROOT, load

M=load()
FONTS=Path('C:/Windows/Fonts')
OUTPUT=ROOT/'assets/sump/court_type.png'
S=2
PAPER='#f1dfb9'
BRASS='#ddba78'
OLD='#ab9268'
INK='#100f0c'
PALE='#dfd5bd'
BLUE='#a0dadd'
LIGHT='#ffe4ad'
RED='#ec996e'
MUTED='#9a9789'
LINE='#70634b'
WHITE='#ffffff'
RNG=random.Random(363)
atlas=Image.new('RGB',(4096*S,3072*S))
oy=0
pen=ImageDraw.Draw(atlas)
ox=0

@lru_cache(None)
def font(size,weight,face):
    name={'song':'NotoSerifSC-VF.ttf','sans':'NotoSansSC-VF.ttf','roman':'georgia.ttf'}[face]
    f=ImageFont.truetype(str(FONTS/name),round(size*S))
    if face!='roman':
        f.set_variation_by_axes([weight])
    return f

def px(x,y):
    return round((x+ox)*S),round((y+oy)*S)

def text(x,y,label,size,ink=WHITE,side='c',face='song',weight=600,limit=None,shadow=0):
    if not label:return
    f=font(size,weight,face)
    a,b,c,d=pen.textbbox((0,0),label,font=f)
    if limit and c-a>limit*S:raise ValueError((label,(c-a)/S,limit))
    u,v=px(x,y)
    pen.text((u-{'l':a,'r':c,'c':(a+c)/2}[side],v-(b+d)/2),label,font=f,
             fill=ink,stroke_width=round(shadow*S),stroke_fill=INK)

def points(pts):
    return [px(x,y) for x,y in pts]

def line(pts,ink=OLD,w=1.):
    pen.line(points(pts),ink,max(1,round(w*S)),joint='curve')

def poly(pts,fill,edge=None,w=1.):
    pen.polygon(points(pts),fill,edge,max(1,round(w*S)))

def rect(x,y,w,h,fill,edge=None,d=1.):
    pen.rectangle([px(x-w/2,y-h/2),px(x+w/2,y+h/2)],fill,edge,max(1,round(d*S)))

def dot(x,y,r,fill,edge=None,d=1.):
    pen.ellipse([px(x-r,y-r),px(x+r,y+r)],fill,edge,max(1,round(d*S)))

def gem(x,y,r,c=LIGHT,hole=INK):
    poly([(x-r,y),(x,y-r*1.34),(x+r,y),(x,y+r*1.34)],hole,c,1.35)

def point(a,b,t):
    return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t

def dashes(a,b,c,step=6,w=1.):
    n=max(1,round(math.dist(a,b)/step))
    for j in range(n):line([point(a,b,j/n),point(a,b,(j+.53)/n)],c,w)

def arrow(a,b,c=LIGHT):
    dx,dy=(b[0]-a[0])/math.dist(a,b),(b[1]-a[1])/math.dist(a,b)
    line([a,b],c,1.6)
    poly([b,(b[0]-8*dx+4*dy,b[1]-8*dy-4*dx),(b[0]-8*dx-4*dy,b[1]-8*dy+4*dx)],c)

def compass(x,y,r):
    for k in range(3):dot(x,y,r-k*3,None,OLD if k!=1 else LINE,.8)
    for j in range(16):
        a=j*math.pi/8
        u,v=math.sin(a),-math.cos(a)
        b=r*(1.24 if j%4==0 else .78 if j%2==0 else .44)
        for s in [1,-1]:
            poly([(x,y),(x+s*v*r*.119,y-s*u*r*.119),(x+u*b,y+v*b)],OLD if s==1 else INK,OLD,.64)
    dot(x,y,3,BRASS,INK)
    text(x,y-1.24*r-11,'N',14,PAPER,face='roman')

def roughen():
    # A dark blue-grey vellum wash, visible only in map view.
    r=np.random.default_rng(715)
    y,x=np.mgrid[:720,:1280]
    noise=r.normal(0,1.8,x.shape)
    for n,k in ((5,7),(27,3),(113,2)):
        a=r.normal(0,k,(n,n*2))
        noise+=np.asarray(Image.fromarray(a.astype('f')).resize((1280,720),Image.Resampling.BICUBIC))
    inside=np.clip(np.minimum(1.-abs(x-640)/673,1.-abs(y-360)/391)*4,0,1)
    value=(noise*1.02+inside*11)[...,None]
    base=np.clip(np.array([15,16,15])+value,7,65).astype('uint8')
    return Image.fromarray(base).resize((1280*S,720*S),Image.Resampling.BILINEAR)

def frame(layer):
    global ox
    ox=layer*1280
    atlas.paste(roughen(),px(0,0))
    rect(640,360,1226,666,None,LINE,1)
    rect(640,360,1217,657,None,'#514a37',.5)
    for x in [36,1244]:
        for y in [36,684]:
            gem(x,y,5,OLD)
    for x in (58,1222):
        line([(x,113),(x,617)],'#464431',.65)
    compass(1163,91,23)
    text(86,79,('灰 烬 王 庭','水 道 三 层','倒 悬 钟 炉')[layer],31,PAPER,'l',weight=710)
    text(86,113,('I     T H E   A S H E N   C O U R T','II     T H E   S L U I C E S','III     T H E   B E L L   F O U N D R Y')[layer],12,BRASS,'l','roman')
    line([(78,625),(1202,625)],LINE,.8)
    text(90,654,'Q   收起地图',17,PAPER,'l')
    text(1187,654,'M   返回纸岛',17,PAPER,'r')
    text(640,654,('X  海岸总图       ' if layer==0 else '')+'R  返回灯边      长按 T  重开      O  观景      F2  音量',16,PALE)
    for x in (325,955):gem(x,654,3.4)

def steps(x,y,title,rows,space=80):
    text(x,y,title,22,BRASS,'l',weight=700)
    line([(x,y+21),(x+231,y+21)],LINE)
    for j,(head,desc) in enumerate(rows):
        yy=y+52+j*space
        gem(x+5,yy,4,OLD)
        text(x+25,yy,head,19,PAPER,'l',weight=680)
        text(x+25,yy+29,desc,15,PALE,'l','sans',460,231 if x<260 else 412)

def controls(x,y,rows):
    for i,(cmd,key) in enumerate(rows):
        text(x,y+33*i,cmd,16,PALE,'l','sans',460)
        text(x+244,y+33*i,key,16,PAPER,'r',weight=560)

def relief():
    # Evaluate the same triangular heightfield as the game. Slope, elevation
    # and the fracture of contour hatching remain recognisable from above.
    x0,y0,w,h=436,64,408,555
    xx,yy=np.meshgrid((np.arange(w)+x0-640.)/2.56,(606.-y0-np.arange(h))/2.56)
    z=np.array([M.heath_height(x,y) for x,y in zip(xx.ravel().tolist(),yy.ravel().tolist())]).reshape(h,w)
    shadow=np.clip((z-13.)/44.,.0,1.)
    gy,gx=np.gradient(z)
    relief=np.clip((-gx-gy)*13.,-36.,23.)
    rgb=np.array([96,87,63])+(relief+.57*(z-61))[...,None]
    rgb+=np.random.default_rng(988).normal(0,5.6,z.shape)[...,None]
    ink=np.maximum(0,1.-np.abs((z+1.7)%3.4-1.7)/.19)
    rgb-=ink[...,None]*25
    xy=px(x0,y0)
    box=(xy[0],xy[1],xy[0]+w*S,xy[1]+h*S)
    bg=atlas.crop(box).resize((w,h))
    mask=Image.fromarray(np.uint8(shadow*255))
    bg.paste(Image.fromarray(np.uint8(rgb.clip(0,245))),mask=mask)
    atlas.paste(bg.resize((w*S,h*S),Image.Resampling.BILINEAR),xy)
    # Peripheral escarpments, etched outside the contour of the playable heath.
    for _ in range(1700):
        u,v=RNG.randrange(1,w-1),RNG.randrange(1,h-1)
        if 8<z[v,u]<57 and abs(gy[v,u])+abs(gx[v,u])>1.1:
            s=RNG.uniform(3.9,13.)/math.hypot(gx[v,u],gy[v,u])
            line([(x0+u,y0+v),(x0+u-s*gx[v,u],y0+v-s*gy[v,u])],'#594e39',.55)

def daylight():
    frame(0)
    relief()
    def xy(a):return 640+a[0]*2.56,606-a[2]*2.56
    for road in M.LANDS:
        p=[xy(v) for v in road]
        line(p,'#57452b',4)
        line(p,'#efd4a0',1.75)
    for j,(a,b,r) in enumerate(M.SPANS):
        p,q=xy(a),xy(b)
        if j==5:
            dashes(p,q,OLD,7,2.)
        else:
            for t in [-1,1]:
                line([xy(M.across_span(j,s,(r-.21)*t)) for s in [0,1]],BRASS,1)
            line([p,q],PAPER,1.5)
            for i in range(1,9):
                line([xy(M.across_span(j,i/9.,t*r)) for t in [-1,1]],OLD,.64)
    for x,z,r in M.HIGHLAND_TREES:
        u,v=xy((x,0,z))
        line([(u,v-1),(u,v+3)],INK)
        dot(u,v-2,r*3,'#79552b','#b08c44')
    for span,t,_,_ in M.BELL_SWINGS:
        x,y=xy(M.across_span(span,t))
        gem(x,y,3.6,RED,'#652d16')
    for v in M.HIGHLAND_CAMPS:
        x,y=xy(v)
        dot(x,y,6,INK,LIGHT)
        gem(x,y,2.6,BRASS,BRASS)
    for v in M.HIGHLAND_SEALS:
        x,y=xy(v)
        dot(x,y,12,INK,BRASS)
        dot(x,y,8,None,OLD)
    for x,y,w in ((640,116,1.12),(506,326,.42),(760,314,.42)):
        for j in range(-2,3):
            a=x+j*w*8
            b=y-(29-abs(j)*6)*w
            poly([(a-w*4,y),(a-w*4,b),(a,b-13*w),(a+w*4,b),(a+w*4,y)],
                 '#30281d',BRASS,.84)
            line([(a,b+4*w),(a,y-3*w)],OLD,1.44)
    for v,dx,dy,label in ((M.HIGHLAND_SEALS[0],-72,5,'西岸祭坛'),(M.HIGHLAND_SEALS[1],72,5,'东庭誓塔'),
           (M.HIGHLAND_CRYPT,83,-6,'王庭正门'),(M.HIGHLAND_WINCH,-51,39,'绞盘'),
           (M.HIGHLAND_GATE,51,-8,'双印门'),(M.PILGRIM_CHARM,-64,-9,'三六五碑'),
           (M.across_span(0,.48),-42,1,'断桥'),(M.across_span(1,.48),39,3,'摆钟'),
           (M.PILGRIM[5],60,0,'岔路'),(M.PILGRIM[1],48,-6,'峡口')):
        a,b=xy(v)
        text(a+dx,b+dy,label,16,PAPER,shadow=1.8)
    for v in (M.HIGHLAND_GATE,M.HIGHLAND_WINCH,M.PILGRIM_CHARM):
        gem(*xy(v),5,BLUE)
    steps(89,177,'行脚僧的叮嘱',[
        ('西岸借火','跳过断桥，向祭坛打响指。'),
        ('东庭取誓','击败持誓者，触碰塔前祭坛。'),
        ('回到岔路上方','两印开门，绞盘能放下中桥。'),
        ('越过最后一座桥','疾跑穿过裂板，寻路去王庭。')])
    text(89,547,'三份余烬可在火盆强化一次。',16,BRASS,'l')
    text(89,577,'倒下后，回到青色光点拾回余烬。',15,PALE,'l','sans',430)
    text(942,175,'旅途与应战',22,BRASS,'l')
    line([(942,196),(1188,196)],LINE)
    controls(942,227,[('疾跑','Shift  /  右键'),('跳跃   ·   翻滚','空格   ·   C'),
        ('轻击 / 重击','左键 / Ctrl + 左键'),('防御   ·   饮药','F   ·   1'),
        ('锁敌   ·   切换','中键   ·   B'),('点火或定钟','响指 / G / L1 + □'),
        ('互动','E   /   捏合'),('切换视角','V'),('释放鼠标','Alt')])
    line([(942,518),(1188,518)],LINE)
    text(942,554,'迎着来刀，在命中前按防御。',16,PAPER,'l')
    text(942,583,'听见金属交击声就能重击还手。',15,PALE,'l','sans',460)

def sluices():
    frame(1)
    text(665,85,'先开西阀，穿过塌口后转动东阀。由沉池向南乘梯下行。',19,PAPER)
    for j,(name,info) in enumerate([('上层   ·   回水廊','跳过西侧豁口，走西梯或支梯。'),
                          ('中层   ·   西阀室','沿北廊向东，站上塌口的格栅。'),
                          ('下层   ·   东阀室','转动东阀，经沉池向南乘梯。')]):
        cx=245+395*j
        def loc(x,z):return cx+7.36*x,365-z*7.36
        text(cx,161,name,21,BRASS,weight=680)
        if j:line([(cx-197,141),(cx-197,586)],LINE)
        for i in range(9):
            for k in range(9):dot(cx+38*(i-4),361+38*(k-4),.97,'#63543b')
        for edge in (True,False):
            for l,r,b,t,y in M.PANELS:
                if min(2,round(y/-5.))!=j:continue
                a,h=loc((l+r)/2,(b+t)/2)
                rect(a,h,(r-l)*7.36+edge*2,(t-b)*7.36+edge*2,BRASS if edge else '#524534')
        for a,b in M.LADDERS:
            for x,y,z in [a,b]:
                if -y/5==j:
                    u,v=loc(x,z)
                    rect(u,v,14,20,INK,BLUE)
                    for dy in (-5,0,5):line([(u-4,v+dy),(u+4,v+dy)],PAPER)
        for _,(x,z,top,low) in M.SHAFTS.items():
            if top>=-5*j>=low:
                u,v=loc(x,z)
                rect(u,v,24,24,INK,OLD)
                for s in [-1,1]:line([(u-6,v+s*3),(u,v+s*9),(u+6,v+s*3)],LIGHT,1.5)
        for kind,i,x,y,z,_ in M.FIXTURES:
            if min(2,-y/5)!=j:continue
            if kind=='wheel':dot(*loc(x,z),10,INK,LIGHT)
            if kind=='cache':gem(*loc(x,z),3,BRASS,BRASS)
            if kind=='rest':dot(*loc(x,z),5,INK,BRASS,1.4)
        for x,z,title in [
            [(-20,-7.4,'西梯'),(-14.9,11,'支梯'),(9,16,'升降机'),(16,-9,'东梯'),(7,-11,'入口'),(-8,-4,'跳')],
            [(-13,16,'西阀'),(-17,.7,'西梯'),(-6.9,9.6,'支梯'),(0,8.8,'升降机'),(17.7,10,'塌口')],
            [(17,7.6,'东管'),(18,-8.3,'东阀'),(0,13,'暗渠'),(-7,0,'沉池'),(-9,-10,'升降机'),(7,-20,'炉门')]][j]:
            text(*loc(x,z),title,16,PAPER,shadow=1.8)
        if j>0:gem(*loc(18,16),6,RED)
        text(cx,562,info,16,PAPER)
    text(640,597,'手掌对准镜头，拇指扣住中指后快速弹向掌心。也可以按 G 点火。',15,OLD)

def chamber():
    frame(2)
    def at(x,z):return 354+20*x,157-(z+19)*20
    for i,(l,r,b,t,y) in reversed(list(enumerate(M.STEPS))):
        rect(*at((l+r)/2,(b+t)/2),(r-l)*20-1,(t-b)*20-1,
             '#554938' if i!=12 else '#322d25',OLD if i!=12 else LINE,1.26)
    for l,r,b,t,y in M.CRACKS:
        x,v=at((l+r)/2,(b+t)/2)
        rect(x,v,(r-l)*20,(t-b)*20,'#422b20',RED,.74)
        for i in range(3):line([(x-12,v-14+i*10),(x+12,v-4+i*10)],RED)
    for x,_,z in M.JET_SITES:
        u,v=at(x,z)
        for i in range(3):line([(u-25,v-8+i*6),(u-7,v-3+i*6),(u+8,v-10+i*6),(u+25,v-5+i*6)],RED,1.4)
    for x,z,u,v in ((2.4,-21.4,5.95,-21.4),(6.45,-22.,6.45,-25.),
                    (7.54,-27.29,7.54,-31.63),(7.12,-32.16,7.12,-38.51),
                    (6.87,-38.1,-6.85,-38.1),(-6.89,-38.,-6.89,-35.42),
                    (-7.46,-33.44,-7.46,-29.52),(-7.31,-28.99,-7.31,-23.4),
                    (-7.08,-23.32,-3.44,-23.32)):
        arrow(at(x,z),at(u,v))
    for x,z,label in ((0,-21.27,'井沿'),(0,-31.48,'铸钟场'),(0,-35.14,'归航钟'),
                      (-4.95,-39.24,'西'),(2.89,-39.38,'炉灯'),(9.21,-29.28,'跳'),
                      (-9.16,-31.64,'跳'),(2.42,-23.88,'绞盘')):
        text(*at(x,z),label,16,PAPER,shadow=1.24)
    for x,y,z in (M.WINCH,M.BELL,M.ANVIL,M.ROPE[0]):
        gem(*at(x,z),4,BLUE)
    steps(705,154,'循铜钉下行',[
        ('东岸落台','从井沿往东，铜钉三道刻痕处起跳。'),
        ('炉灯残火','在南侧休息，沿裂板内侧的窄石边走。'),
        ('西岸回廊','等过第二道蒸汽，越过断口折回井沿下方。'),
        ('再会铸钟人','转动绞盘降下链梯，击败铸钟人后敲钟。')],89)
    text(705,551,'锤落时跳起，避开沿地面扩散的火圈。',17,BRASS,'l')
    text(705,583,'可在钟前打响指，也可按 E 敲钟。',16,PAPER,'l')

PROMPTS=('', '在灯边休息','攀上检修梯','沿检修梯下行','转动阀门','拉动捷径拉杆',
         '要从另一侧打开','搭乘升降机','呼叫升降机','拾取补给箱','先转动西阀','还需转动两座阀门',
         '开启炉门','走入钟炉','返回纸岛','与听水师交谈','拾取药瓶','取走备用药瓶',
         '点亮炉灯并休息','启动绞盘，降下链梯','下到铸钟场','沿链梯回井沿','先击败铸钟人',
         '敲响归航钟   ·   也可打响指','在火盆休息','与行脚僧交谈','消耗三份余烬强化并休息',
         '以火把点燃西印','向祭坛打响指，或按 G 点火','取回东印','先击败东庭持誓者',
         '摇动绞盘，放下中桥','须集齐东西两印','拾回余烬','取下行旅者的护符','先击败摄政王',
         '由正门下到水道','凭护符直抵钟炉','点燃火盆并休息',
         '敲响西钟','敲响东钟','乘升降台登塔','乘升降台下行','点亮塔顶的烽火',
         '松开磨坊风闸','校准天仪','拾取遗物','点火照亮遗物','先击败食星者',
         '点灯并加固裂板','','','召回升降台','返回王庭','翻转潮镜',
         '转桥，接通南北','转桥，接通东西','释放北廊的铜索','拾取残钟舌','敲响悬潮大钟',
         '乘吊台回到入口','乘吊台直达钟楼','召回吊台','先从北廊松开铜索')
NOTICES=('', '已在灯边休息','阀门开启','捷径已开','已回到灯边','重回灯边','取得补给箱','升降机已到站',
         '格栅塌陷','已回到炉灯旁','已记住井沿的位置','炉灯已亮，药瓶已补充','炉门已开，链梯已落',
         '药瓶上限提升','铸钟人仍守着钟','蒸汽灼伤','炉灯已亮，裂板已加固','',
         '已在火盆休息，巡卫重归旧地','余烬入甲，生命、体力及伤害提升','西印已燃','东印归位',
         '祭坛需要火光','东庭持誓者仍在守望','中央吊桥正在落下','集齐东西两印方可开门',
         '余烬遗落，循青光拾回','灰烬散尽，重回灯边','拾回余烬','摄政王仍扼守正门',
         '两印归位，北门升起','行旅护符   ·   多一瓶药，可走王庭侧门','王冠坠落，正门已开',
         '','东庭誓约已破，去祭坛取印','穿过密道，已抵钟炉','深入水道，先向西行','被摆钟击中',
         '铜钟停摆，趁现在通过','火盆已燃，可以从总图传送至此',
         '西钟已响，去敲东钟','东钟已响，去敲西钟','已抵塔顶，点燃北侧烽火','',
         '风闸已开，坐骑疾跑更快','让罗盘中心对准未亮的刻度，再校准','已记下一道方位',
         '该方位已校准，寻找另一处','天仪复位，海岸地名已全部显现','须先脱离战斗并在地面站稳',
         '食星者殒落，星骸下的遗物已现','食星者仍守着星骸','遗物入手，得到两份余烬',
         '多一瓶药，休息后仍会补满','体力上限增加十四','生命上限增加十二','升降台已到站',
         '重返王庭','卷入暗潮，回到火盆','循火而来','请在野外站稳，脱离战斗后再召马',
         '已在风起台开始新旅程','东闸已开，罗盘绿光指向最近的遗物',
         '北索已松，回到转桥，沿东阶登顶','残钟舌   ·   多一瓶药，休息后仍会补满',
         '获得返响   ·   白环合拢时，响指可打断蓄势','北廊有铜索，南廊有遗物','东西已接通，东阶通往钟楼',
         '返响   ·   抓住破绽','失冠的摄政王    ·    折翼敕令','食星者    ·    群星尽坠','铸钟人    ·    炉心重燃')
AREAS=('回水廊','水道中枢','西侧高管','西检修梯','西水管','西阀室','旧升降机','北侧通道',
       '塌口','东水管','东阀室','沉池','底部电梯','炉门','东岸落台','炉灯台','西岸回廊','铸钟场',
       '落日隘口','行旅岔路','西岸残堂','东庭誓塔','断桥中庭','悬钟天堑','风阶古道','灰烬王庭')+M.COAST_NAMES+('悬潮圣堂',)
CUES=('','打响指，或按 G 点燃火把','手掌对准镜头，拇指扣住中指','快速弹向掌心','火把已燃',
      '守住这一击后，可接重击','按空格跳过震波','车铃示警，脚下要塌了','危险   ·   蒸汽喷发中',
      '计时轮   ·   蒸汽将至','计时轮   ·   可以通过','风纸示警，留意第二道蒸汽',
      '三道铜钉指示起跳点','前方断桥   ·   疾跑后按空格跳跃','响指或 G 让铜钟停摆','停摆中   ·   快过桥',
      '裂板   ·   按住 Shift 或右键疾跑','体力耗尽','火盆能将三份余烬熔进盔甲',
      '钟炉绞盘就在井沿正下方','归航钟就在空场尽头','左键接管视角     ·     Q  地图与操作     ·     O  观景',
      '用中键锁敌    ·    C 翻滚    ·    F 防御','响指或 G 点火，E 触碰祭坛',
      '双印已齐，前往中庭北门','向西越过断桥，向东去誓塔','Q  地图与操作     M  返回纸岛',
      '预备响指   ·   手掌正对镜头','左键轻击    ·    Ctrl + 左键重击','等摆钟荡开，或翻滚穿过',
      '钟声将指引归航的纸船','铜钟正在恢复','松开拇指和食指，捏合以互动',
      '回到门前，向右寻找第二条路','已击败持誓者，记得在塔前取印',
      '回到青光处拾回余烬','X  /  L3   召马      ·      Q   查看海岸总图',
      'Shift  /  右键  /  长按 ○   疾跑      ·      X   下马','响指或 G 敲钟，也可捏合',
      '打响指或按 G 点燃火把','转动视角，分别对准修院与冶塔',
      '趁回声未散，赶往另一座钟','塔内有升降台，也能沿外廊登顶',
      '找到庭院两侧的钟，让两声回响重叠','两印已齐，往北穿过峡谷的双印门',
      '走近天仪中心，校准东西两道方位',
      '响指、按 G 或捏合，让镜面承接天光','疾跑至灯柱旁，按空格或 × 跳过断口',
      '闸门锁住了，绕到西阶寻找潮镜','西侧石阶可登城    ·    翻转潮镜能看见遗物方位',
      '沿城墙向东，可从开启的闸门下去',
      '向东上石阶，进入悬潮圣堂','站在圆心，捏合或打响指转桥',
      '响指或 G 让摆锤停在一侧','摆锤已停，快过北廊','对准铜钉，疾跑起跳越过断口',
      '回到圆心，转桥去北廊松开铜索','西侧吊台可回到入口','沿西廊上行，去中央转桥',
      '沿东廊上行，敲响悬潮大钟','向南回圆心，转桥接通东阶',
      '离开金线，剑锋就要落下','先避开两翼，再离开中线','陨星将落，跑出蓝圈',
      '熔沟即将喷发，横移或跳过','锤击后起跳避开波纹','两道锤波，留力再跳一次',
      '突刺在即，向侧面闪避','白环合拢   ·   响指  /  G  /  L1 + □','露出破绽，近身反击',
      '返响   ·   等白环合拢','走到花窗前的铜柄旁',
      '南廊藏有残钟舌   ·   越过断口，增加一瓶药')
TEXT=('余 烬','瓶','里 程','米','西','东','北','南','失冠的摄政王','铸钟人','举盾','破势','Q   地图',
      'E   /   □','M   返回纸岛','T   重试      M   返回纸岛','缺少王庭文件，或渲染程序未启动',
      '请检查工程旁的 Court 文件夹','行 脚 僧','听 水 师','三百六十五米外的铜碑，替那些没能回去的人守着火。',
      '先到西边借火，再夺回东塔的印。两印相逢，北门才开。',
      '沿西廊下梯，拧开第一道阀。格栅塌下去的地方藏着东阀。',
      '两道阀都开了，就往沉池南边走。别相信悬在空中的药瓶。',
      '按 E 或捏合，结束交谈','准备出发    ·    X  召马    Q  地图','E  或  M   返回纸岛','前往纸岛','归航钟声已传回纸岛',
      '西印','东印','饮药   1','L V','向北','向西','向东','第一人称','T   重试','M   回岛','食 星 者',
      '继续按住 T 将清除本关进度','未能保存海岸进度','西钟回响','东钟回响','已校准','确认方位')+M.HEARTH_NAMES+M.COAST_NAMES+('返响   ·   每场首领战可打断一次白环蓄势',)
BIG=('暮 雨 海 岸','海 岸 仍 在 雾 中','余 烬 消 散','归 航 钟 鸣','王 冠 坠 落')
ROMAN=('T H E    R A I N    C O A S T','T H E    R A I N    C O A S T',
       'R E T U R N    T O    T H E    F L A M E','T H E    H O M E C O M I N G    B E L L','T H E    F A L L E N    C R O W N')

def letters():
    global ox
    ox=0
    for x,labels,size,face in ((256,PROMPTS,20,'song'),(768,NOTICES,20,'song'),
                               (1280,CUES,17,'sans'),(1792,TEXT,18,'song')):
        assert 744+32*(len(labels)-1)+16<=atlas.height//S
        for i,label in enumerate(labels):
            text(x,744+i*32,label,15 if x==1792 and i>=59 else size,WHITE,'c',face,600,500)
    for i,label in enumerate(AREAS):
        text(2298,752+i*50,'  '.join(label),31,limit=470,weight=660)
    for i,label in enumerate(BIG):
        text(2952,774+i*102,label,46,limit=727,weight=690)
        text(2952,815+i*102,ROMAN[i],13,face='roman',limit=726)
    for i,label in enumerate('0123456789'):
        text(3392+i*28,746,label,20,face='roman')
    for i,label in enumerate(('N','E','S','W')):
        text(3392+i*36,784,label,16,face='roman')
    # Space below the coast chart is reserved for the paused camera.
    for i,label in enumerate(('旅 人', '近 旁 人 物', '景 物')):
        text(3250,2140+40*i,label,19,WHITE,'c','song',680,200)
    for i,label in enumerate((
        '观景    ·    O 或 L1 + 触摸板  继续游戏',
        'W / S  推拉       鼠标 / 右杆  环绕       空格 / C  升降',
        'W / S  变焦       鼠标 / 右杆  转向',
        'Q / 触摸板  换对象      E / □  隐藏      R / △  复位',
        '左杆  推拉      右杆  环绕      × / ○  升降',
        '左杆  变焦      右杆  转向')):
        text(3250,2280+40*i,label,16,WHITE,'c','sans',530,449)
    # Both columns fit between the area names, the portrait controls and
    # the top of the sanctuary plan. Keep these rows aligned with passageText.
    for i,label in enumerate((
        '正在核对海岸文件','正在铺设海岸地形','正在装载材质','正在进入海岸',
        'X  /  L3   召马         Q  /  触摸板   地图',
        '打响指，或按 G  /  L1 + □ 点亮火把',
        '在圣堂圆心捏合手指，让转桥接通另一座长廊',
        '取得返响后，等白环合拢再打响指，打断首领蓄势',
        '想看清盔甲上的刻纹，按 O 观景，按 W 推近',
        '西去修院敲双钟，东登冶塔点火盆。两印齐，北门开。',
        'M  /  Options   返回纸岛','%')):
        text(2690,2118+i*33,label,20 if i<4 else (19 if i==11 else 17),
             WHITE,'c','song',630 if i<4 else 560,540)
    for i,label in enumerate((
        '请检查工程旁的 Court 目录和显卡运行环境',
        '海岸文件缺失或损坏','请在工程目录运行 git lfs pull，检查分卷后重试',
        '工程盘空间不足','请在工程所在磁盘留出至少 2 GB 空间',
        '暂时无法写入海岸文件','请确认工程目录可写，关闭占用文件的程序后重试',
        '已保留本地版本','请先将本地编译的地图或材质移到工程目录外',
        'T   重试         M  /  Options   返回纸岛',
        '未能及时进入海岸','磁盘繁忙时，请稍后重试，或将工程放在固态盘上')):
        text(3790,2118+i*33,label,19 if i in (1,3,5,7) else 17,
             WHITE,'c','song',600,540)
    text(2800,2481,'秒',17,WHITE,'c','song',600,32)
    # Custom etched seals. The health icon is also the cathedral window's motif.
    for i in range(6):
        x,y=3416+i*95,856
        if i==0:
            for k in [24,27]:dot(x,y,k,None,WHITE,1)
            for j in range(16):
                a=j*math.pi/8.
                line([(x+27*math.sin(a),y+27*math.cos(a)),
                      (x+(30+4*(j%4==0))*math.sin(a),y+(30+4*(j%4==0))*math.cos(a))],WHITE)
            dot(x-4,y-3,15,WHITE)
            dot(x-7,y-6,13,'#000000')
            gem(x+7,y-8,4,WHITE,WHITE)
            line([(x,y-22),(x,y+20)],WHITE)
            gem(x,y+17,3,WHITE)
        if i==1:
            pts=[(-4,-18),(4,-18),(4,-10),(10,-3),(12,5),(8,13),(0,15),(-8,13),(-12,5),(-10,-3),(-4,-10)]
            poly([(x+a,y+b) for a,b in pts],None,WHITE,1.5)
            rect(x,y-17,14,4,WHITE)
            poly([(x-9,y+2),(x+8,y-3),(x+10,y+4),(x+6,y+10),(x,y+12),(x-6,y+10)],WHITE)
            line([(x-5,y-7),(x-8,y-2)],WHITE,2)
        if i==2:
            for shift in (-1,1):
                line([(x+shift*2,y-17),(x+shift*3,y-10),(x+shift*11,y-4),
                      (x+shift*12,y+5),(x+shift*7,y+11),(x,y+15)],WHITE,1.5)
            gem(x,y+1,6,WHITE,WHITE)
        if i==3:
            for j in range(2):dot(x,y,12+4*j,None,WHITE,1.)
            gem(x,y,6,WHITE);gem(x,y,2,WHITE,WHITE)
        if i==4:compass(x,y,21)
        if i==5:
            for j in [-1,1]:
                line([(x+12*j,y+8),(x+7*j,y+2),(x+5*j,y-8),(x,y-14)],WHITE,2)
            rect(x,y+9,25,2,WHITE)
            dot(x,y+12,2,WHITE)

if __name__=='__main__':
    daylight()
    sluices()
    chamber()
    import sys,shore_chart,choir_chart
    shore_chart.draw(sys.modules[__name__])
    choir_chart.draw(sys.modules[__name__])
    letters()
    atlas.resize((4096,3072),Image.Resampling.LANCZOS).save(OUTPUT)
    print(OUTPUT)

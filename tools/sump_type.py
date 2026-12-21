"""Draw the Sump labels and static floor plan into the HUD's red-channel atlas."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parents[1] / 'assets/sump/night_type.png'
FONTS = Path('C:/Windows/Fonts')
S = 3
ATLAS = (2048, 1280)
AREAS = ('入口', '中枢', '西侧高管', '西侧检修梯', '西管', '西阀室', '中部升降机',
         '东通道', '塌口', '东管', '东阀室', '沉池', '底部电梯', '出口')
PROMPTS = ('', '休息并保存', '爬上检修梯', '沿检修梯下行', '转动阀门', '拉杆开启捷径',
           '需从另一侧打开', '搭乘升降机', '呼叫升降机', '拾取补给箱', '先开启西阀',
           '需开启两座阀门', '开启闸门', '走出沉井', '返回纸岛', '与听水师交谈')
NOTICES = ('', '进度已保存', '阀门已开启', '捷径已打通', '落水，已返回休息点',
           '已重置', '获得补给箱', '升降机已到站', '脚下的格栅塌了')


@lru_cache(None)
def font(size, weight, mono):
    face = 'consolab.ttf' if mono else 'NotoSansSC-VF.ttf'
    f = ImageFont.truetype(str(FONTS/face), size*S)
    if not mono:
        f.set_variation_by_axes([weight])
    return f


def render(output=OUTPUT):
    image = Image.new('L', tuple(s*S for s in ATLAS))
    pen = ImageDraw.Draw(image)

    def text(x, y, label, size, ink=255, *, left=False, mono=False, weight=650, limit=None):
        if not label:
            return
        f = font(size, weight, mono)
        a, b, c, d = pen.textbbox((0, 0), label, font=f)
        if limit and c-a > limit*S:
            raise ValueError(f'{label} too wide for its atlas cell')
        pen.text((round(x*S-(a if left else .5*(a+c))), round(y*S-.5*(b+d))),
                 label, fill=ink, font=f)

    def line(points, ink=255, width=1):
        pen.line([(round(x*S), round(y*S)) for x, y in points], ink, round(width*S), joint='curve')

    def rect(x, y, w, h, ink=255, fill=None, width=1):
        pen.rectangle((round((x-w/2)*S), round((y-h/2)*S),
                       round((x+w/2)*S), round((y+h/2)*S)), fill, ink, round(width*S))

    # Map occupies the first 1280 x 720. Registration ticks, route casing and
    # type are static. The game draws the moving arrow, locks and valve cores.
    text(72, 54, '沉井', 33, left=True, weight=800)
    text(165, 56, '井道图', 23, 210, left=True)
    line([(148, 70), (155, 39)], 180, 2)
    text(72, 88, 'SUMP   /   01 - 03', 14, 160, left=True, mono=True)
    text(609, 60, '开启西阀和东阀，乘底部电梯前往出口', 19, 230)
    line([(52, 114), (1228, 114)], 128)
    line([(52, 570), (1228, 570)], 128)
    for px in (442, 838):
        for y in range(128, 560, 9):
            line([(px, y), (px, y+4)], 105)

    for i, (zone, desc) in enumerate((('上层', '中枢与检修梯'), ('中层', '西阀与塌口'),
                                      ('底层', '东阀与沉池'))):
        cx = 244 + 396*i
        text(cx-144, 146, f'0{i+1}', 25, mono=True)
        text(cx-95, 146, zone, 22)
        text(cx+101, 147, desc, 15, 171)
        for x in range(cx-165, cx+166, 15):
            line([(x, 173), (x, 177 if (x-cx) % 60 else 181)], 105)
        line([(cx-166, 173), (cx+166, 173)], 100)
        for y in range(220, 521, 30):
            for x in range(cx-150, cx+151, 30):
                rect(x, y, 1.5, 1.5, 59, 59)
        # North points upward in every plan. All three use the same scale.
        def loc(x, z):
            return cx+7.5*x, 340-7.5*z

        def route(*points):
            p = [loc(*point) for point in points]
            line(p, 135, 15)
            line(p, 38, 12)
            line(p, 229, 3)

        def junction(x, z, title, kind, dx=0, dy=29):
            x, y = loc(x, z)
            text(x+dx, y+dy, title, 16, 243)
            if kind == 'valve':
                return
            rect(x, y, 26, 26, 236, 15, 2)
            if kind == 'ladder':
                for d in (-5, 5):
                    line([(x+d, y-8), (x+d, y+8)], 245, 2)
                for d in (-5, 0, 5):
                    line([(x-5, y+d), (x+5, y+d)], 245, 2)
            elif kind == 'lift':
                for d in (-1, 1):
                    line([(x-6, y+2*d), (x, y+8*d), (x+6, y+2*d)], 245, 2)
            elif kind == 'fall':
                for d in (-4, 2):
                    line([(x-6, y+d-2), (x, y+d+4), (x+6, y+d-2)], 245, 2)
            elif kind == 'door':
                rect(x, y, 13, 16, 239, None, 2)
                rect(x+3, y, 2, 2, 239, 239)
            else:
                rect(x, y, 10, 10, 239, 239)

        if i == 0:
            route((-20, 0), (18, 0))
            route((0, -10), (0, 16))
            route((-13, 0), (-13, 7))
            junction(-13, 7, '支梯', 'ladder', -32, -6)
            junction(0, -10, '入口', 'hub')
            junction(0, 0, '中枢', 'hub', -38, 27)
            junction(-20, 0, '西梯', 'ladder')
            junction(0, 16, '中部升降机', 'lift', 0, -26)
            junction(18, 0, '东梯', 'ladder')
            text(cx-79, 392, '西侧高管', 15, 184)
            text(cx+50, 280, '西捷径', 15, 184)
            text(cx+71, 311, '东捷径', 15, 184)
        elif i == 1:
            route((-20, 0), (-20, 16), (18, 16))
            route((-13, 16), (-13, 9.5))
            junction(-13, 9.5, '支梯', 'ladder', 37, 8)
            junction(-20, 0, '西梯', 'ladder')
            junction(-20, 16, '西阀', 'valve', 0, -26)
            junction(0, 16, '中部升降机', 'lift', 0, -26)
            junction(18, 16, '塌口', 'fall', 0, -26)
            text(cx-172, 280, '西管', 15, 184)
            text(cx+65, 245, '东通道', 15, 184)
        else:
            route((18, 16), (18, 0), (0, 0), (0, -18))
            route((18, 14), (14.4, 14), (14.4, 3), (18, 3))
            route((8, 0), (8, 7), (0, 7), (0, 0))
            junction(18, 16, '塌口', 'fall', 0, -26)
            junction(18, 0, '东阀与东梯', 'valve', 0, 29)
            junction(0, 0, '沉池', 'hub', -42, 0)
            junction(0, -10, '底部电梯', 'lift', -59, 0)
            junction(0, -18, '出口', 'door', -42, 0)
            text(cx+163, 280, '东管', 15, 184)
            text(cx+76, 243, '外廊', 15, 184)
            text(cx+14, 264, '暗渠', 15, 184)

    # The floor-to-floor connections have matching symbols, plus a short
    # description per deck for places where two paths overlap in plan view.
    for i, label in enumerate(('由西梯下到中层', '穿过东通道，从塌口下行', '穿过沉池，向南到达电梯')):
        text(244+396*i, 536, label, 17, 211)
    for x, label in ((126, '位置与朝向'), (323, '阀门未开'), (501, '阀门已开'),
                     (673, '捷径关闭'), (852, '捷径已开')):
        text(x, 609, label, 17, 223, left=True)
    text(1150, 609, '北', 18)
    line([(1123, 622), (1123, 597)], 235, 2)
    line([(1117, 605), (1123, 597), (1129, 605)], 235, 2)
    text(640, 675, 'Q    收起地图', 19)
    text(160, 675, '恢复瓶', 17,223,left=True)

    # HUD strips are packed on a fixed 40 px grid to keep text at 1:1 scale.
    for i, area in enumerate(AREAS):
        text(1284, 20+i*40, area, 23, left=True, limit=196)
    for i, label in enumerate(PROMPTS):
        text(1610 if i<15 else 1430, 20+i*40 if i<15 else 765, label, 21, limit=212)
    for i, label in enumerate(NOTICES):
        text(1880, 20+i*40, label, 19, limit=288)
    for i in range(4):
        text(1890, 420+i*40, f'{i} / 3', 21, mono=True)
        if i < 3:
            text(1780, 420+i*40, f'{i} / 2', 21, mono=True)
            text(1980, 420+i*40, f'0{i+1}', 22, mono=True)
    text(1320, 620, '沉井', 20, weight=800)
    text(1410, 620, '阀门', 17)
    text(1500, 620, '收集', 17)
    text(1600, 620, 'E  /  □', 18)
    text(1710, 620, 'M', 21, mono=True)
    text(1810, 620, '!', 25, mono=True)
    text(1560, 688, '沉井   /   已脱离井底', 32, weight=800)
    text(1920, 688, 'M 回岛', 19)
    # Each strip has two rows: labels and outlined keycaps. Measure the actual
    # font so the longer bindings fit in a single 1280-wide viewer.
    def width(label,size):
        a,_,b,_=pen.textbbox((0,0),label,font=font(size,650,False))
        return (b-a)/S

    def strip(y,groups):
        sizes=[(max(28,width(k,16)+17),width(label,17)) for k,label in groups]
        gap=(940-sum(a+b+9 for a,b in sizes))/(len(groups)-1)
        if gap<10:raise ValueError(f'Key spacing too narrow: {gap}')
        x=170
        for (key,label),(w,l) in zip(groups,sizes):
            pen.rounded_rectangle(tuple(round(v*S) for v in (x,y+26,x+w,y+54)),
                                  radius=5*S,outline=155,width=S)
            text(x+w*.5,y+40,key,16)
            text(x+w+9,y,label,17,left=True)
            x+=w+9+l+gap

    mobility=[('空格','跳跃'),('Shift / 右键','按住疾跑')]
    explore=[('WASD','移动'),*mobility,('C','翻滚'),('E','交互'),('Q','地图'),('M','回岛')]
    strip(760,[('左键','单击控制视角'),*explore])
    strip(840,[('Alt','释放鼠标'),*explore])
    strip(1200,[('左键','轻击'),('Ctrl + 左键','重击'),('F','防御'),('中键','锁敌'),
                ('B','切换'),('C','翻滚'),*mobility])
    # Torch title, three separately tintable steps and the ignition confirmation.
    text(360,936,'打响指，点燃火把',23,weight=800)
    text(360,979,'火把已点燃',21,weight=800)
    text(360,1020,'G   直接点火',16)
    for x,label in ((140,'对镜头张开手掌'),(360,'拇指抵住中指'),(580,'快速弹向掌心')):
        text(x,1060,label,17,limit=135)
    # Small flame and sparks in the same amber mask as the key labels.
    def poly(points,ink):
        pen.polygon([((84+x)*S,(960+y)*S) for x,y in points],fill=ink)
    poly([(-2,-17),(7,-8),(7,-3),(11,-7),(14,1),(12,9),(7,14),
          (0,16),(-8,14),(-13,7),(-13,0),(-9,-7),(-7,-1),(-3,-8)],255)
    poly([(0,-3),(6,6),(5,11),(0,15),(-5,11),(-6,6),(-3,8)],0)
    poly([(8,-18),(10,-15),(13,-14),(10,-13),(8,-10),(7,-13),(4,-14),(7,-15)],255)
    text(1430,885,'失去意识',32,weight=800)
    text(1430,925,'正在返回休息点',17)
    text(1430,965,'听水师',21,weight=800)
    for j,name in enumerate(('巡铃','测压','封流','清淤')):
        text(1430,1005+40*j,name,16)
    text(515,1110,'先往西走，跳过断管。顺梯而下，转开西阀。',20)
    text(515,1150,'守卫抬刃时，看准红光再闪。',18)
    text(1710,765,'拾取恢复瓶',20)
    text(1710,805,'1   恢复',16)
    text(1710,845,'弹反',17)
    text(1710,885,'防御',17)
    output.parent.mkdir(exist_ok=True, parents=True)
    image.resize(ATLAS, Image.Resampling.LANCZOS).save(output)


if __name__ == '__main__':
    render()

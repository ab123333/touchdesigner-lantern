"""Typeset the island marker, online chapter ticket and gameplay prompts."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import sump_map_type

OUT = Path(__file__).resolve().parents[1] / 'assets/bike'
INK = '#183839'
RED = '#b63f28'
PAPER = '#fff0c9'
GOLD = '#ffbf55'
TEAL = '#397065'
FONT = Path('C:/Windows/Fonts')
MODES = (
    ('W', 'A  D', 'S', '空格', 'B', 'E', 'Q', 'R', 'M'),
    ('R2', '左摇杆', 'L2', '×', '△', '□', 'L1', 'L1+R1 按 1 秒', 'Options'),
    ('RT', '左摇杆', 'LT', 'A', 'Y', 'X', 'LB', 'LB+RB 按 1 秒', 'Menu'),
)


def render(path):
    # One opaque texture, addressed as fixed-size rows in ticket.frag.
    im = Image.new('RGB', (1280, 1600), INK)
    d = ImageDraw.Draw(im)

    def label(x, y, text, size, color=INK, anchor='lm', serif=False):
        f = ImageFont.truetype(str(FONT / ('NotoSerifSC-VF.ttf' if serif else 'msyhbd.ttc')), size)
        d.text((x, y), text, font=f, fill=color, anchor=anchor, stroke_width=1 if serif else 0)

    def line(points, color=INK, width=2):
        d.line(points, fill=color, width=width, joint='curve')

    def disc(x, y, r, color):
        d.ellipse((x-r, y-r, x+r, y+r), fill=color)

    # The two halves of a perforated travel ticket.
    for i in range(-720, 1280, 19):
        line([(i, 0), (i+720, 720)], '#1e4040', 3)
    d.rounded_rectangle((60, 52, 1220, 668), 28, fill='#102a2e')
    d.rounded_rectangle((60, 44, 1220, 660), 28, fill=PAPER)
    d.rounded_rectangle((73, 57, 1207, 647), 19, outline='#bd8a4b', width=2)
    for x in (60, 1220):
        disc(x, 383, 20, INK)
    for x in range(96, 1185, 17):
        line([(x, 383), (x+8, 383)], '#ba8653')
    d.rounded_rectangle((118, 107, 194, 148), 6, fill=RED)
    label(156, 126, '01', 25, PAPER, 'mm')
    label(213, 126, '纸 间 游 记     /     N Y C', 20, RED)
    label(113, 217, '纽约骑行', 78, serif=True)
    label(120, 300, '骑到 5 mph，收下这一站的印章。', 25)
    # Bridge cables and Manhattan rooftops behind a step-through bicycle.
    disc(1013, 179, 76, '#f5ac5b')
    for x, h, w in [(711,42,42),(749,89,58),(802,57,39),(840,112,55),
                    (892,83,36),(926,145,45),(970,63,49),(1018,102,53),
                    (1062,179,49),(1107,80,53)]:
        top = 324-h
        d.rectangle((x, top, x+w, 324), fill='#b7c7a4')
        if h > 130:
            d.rectangle((x+9, top-17, x+w-9, top), fill='#b7c7a4')
            line([(x+w/2, top-54), (x+w/2, top)], '#b7c7a4', 4)
        for sx in range(x+8, x+w-5, 12):
            for sy in range(top+10, 312, 17):
                d.rectangle((sx,sy,sx+4,sy+7),fill='#dce0b9')
    for x in (726, 761):
        d.rectangle((x, 155, x+12, 321), fill=TEAL)
        disc(x+6,155,6,TEAL)
    for y in (163,182,266):
        line([(728,y),(766,y)],TEAL,8)
    for j in range(2):
        a, b = ((618, 732), (767, 1147))[j]
        cable = []
        for x in range(a, b, 7):
            t = (x-a)/(b-a)
            y = 161 + 115 * (1-t*t if not j else 1-(1-t)**3)
            cable.append((x,y))
            if x % 3 == 0:
                line([(x,y),(x,310)],TEAL,2)
        line(cable,TEAL,4)
    line([(607,314),(1162,314)],TEAL,8)
    line([(583,328),(1162,328)],INK,4)
    for x in (861, 1056):
        disc(x, 268, 58, INK)
        disc(x, 268, 50, PAPER)
        for i in range(12):
            a = i * math.pi/6
            line([(x,268),(x+48*math.cos(a),268+48*math.sin(a))], '#b99f74')
        disc(x,268,7,INK)
    for pts in ([(861,268),(946,268),(916,187)], [(861,268),(927,214)],
                [(946,268),(1023,199)], [(1056,268),(1008,162)]):
        line(pts,INK,13)
        line(pts,RED,8)
    line([(1008,164),(997,147),(1029,147)],INK,8)
    d.rounded_rectangle((891,177,943,191),6,fill=INK)
    disc(946,268,18,INK)
    disc(946,268,12,GOLD)
    line([(946,268),(961,287),(973,287)],INK,5)
    label(119, 426, '骑行操作', 21, TEAL)
    line([(116,559),(1164,559)],'#d2b07b')
    for i, (*names, help_key, retry, leave) in enumerate(MODES):
        # Each device has its own loading strip and its own slim in-game strip.
        y = 720+124*i
        d.rectangle((0,y,1279,y+123),fill=PAPER)
        for j, (key, verb) in enumerate(zip(names, ('踩踏','转向','刹车','按住蓄力，松开跳','鸣铃','停靠'))):
            x = (177, 344, 508, 725, 950, 1102)[j]
            d.rounded_rectangle((x-49,y+9,x+49,y+50),8,fill=INK)
            label(x,y+28,key,23,PAPER,'mm')
            label(x,y+81,verb,21,INK,'mm')
        y = 1092+56*i
        d.rectangle((740,y,1190,y+55), fill=PAPER)
        label(1166, y+26, f'{retry}  重载       {leave}  回岛', 21, anchor='rm')
        label(26,y+26, f'按住 {help_key} 查看操作     {leave} 回岛', 20, PAPER)
        s = '     '.join(f'{k}  {v}' for k,v in zip(names,('踩踏','转向','刹车','蓄力后松开','鸣铃','停靠')))
        label(640, 1284+i*48, s+f'      {retry}  重载',20,PAPER,'mm')
    for i, msg in enumerate(('正在加载街区，首次进入约需 1–2 分钟', '正在等待网络，可重载或随时回岛',
                             '街区加载失败，请检查网络后重载')):
        y = 1424+48*i
        d.rectangle((0,y,719,y+47),fill=PAPER)
        label(156, y+22, msg, 22, RED if i else INK)
    for i, msg in enumerate(('骑到 5 mph  收集印章','骑行印章已收录')):
        label(769,1447+i*48,msg,21,GOLD)
    im.save(path)


if __name__ == '__main__':
    sump_map_type.render(OUT / 'island.png', bike=True)
    render(OUT / 'ticket.png')

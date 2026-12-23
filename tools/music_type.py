"""Draw the global music panel and digit atlas at twice display resolution."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

dest = Path(__file__).resolve().parents[1] / 'assets/sump/music_panel.png'
ink, red, teal = '#422720', '#ac3825', '#225650'
cream, gold, brass = '#fff0c8', '#ffc965', '#bc8647'


def render(path):
    image = Image.new('RGB', (1408, 976), cream)
    draw = ImageDraw.Draw(image)

    def xy(box):
        return tuple(round(2*x) for x in box)

    def rect(coords, r, color, edge=None, width=1):
        draw.rounded_rectangle(xy(coords), r*2, color, edge, width*2)

    def circle(cx, cy, r, color, edge=None):
        draw.ellipse(xy((cx-r, cy-r, cx+r, cy+r)), color, edge, 2)

    def text(x, y, label, size, color=ink, anchor='mm', serif=False):
        font = ImageFont.truetype('C:/Windows/Fonts/'+('NotoSerifSC-VF.ttf' if serif else 'msyhbd.ttc'), 2*size)
        draw.text(xy((x,y)), label, font=font, fill=color, anchor=anchor, stroke_width=int(serif))

    rect((0,0,704,372),24,ink)
    rect((4,4,700,368),20,cream,brass,3)
    rect((12,12,692,360),14,None,brass)
    for x in (26, 678):
        for y in (26,346):
            circle(x,y,4,brass,ink)
            circle(x-1,y-1,1.5,gold)
    for y in (96,292):
        for x in range(50,655,14):
            draw.line(xy((x,y,x+7,y)),fill=brass,width=2)
    circle(80,56,26,ink)
    for r in (16,20,23):
        circle(80,56,r,None,'#926548')
    circle(80,56,11,red)
    circle(80,56,4,gold)
    text(124,54,'背景音乐',34,ink,'lm',True)
    text(290,58,'三百六十五里路',19,red,'lm')
    rect((540,34,650,78),10,ink)
    text(595,55,'F2   关闭',19,cream)

    text(57,125,'音量上限',23,ink,'lm')
    for cx in (86,618):
        rect((cx-29,154,cx+29,213),12,ink)
        rect((cx-29,151,cx+29,208),12,teal if cx==86 else red,ink,2)
        rect((cx-12,177,cx+12,182),2,cream)
        if cx==618:
            rect((cx-2.5,167,cx+2.5,192),2,cream)
    rect((144,173,560,187),7,'#d6bb86',ink,2)
    for x in (146,249,352,455,558):
        draw.line(xy((x,198,x,203)),fill=brass,width=3)
    text(262,251,'本轮',21,ink,'lm')
    text(456,251,'当前',21,ink,'lm')
    text(352,324,'←  →   调节音量          0   静音或恢复          F2   关闭',18,teal)
    for i,label in enumerate('0123456789%'):
        text(16+32*i,407,label,33,red)
        text(11+22*i,456,label,22,teal)
    for x,label,bg in ((370,'静音',teal),(526,'恢复',red)):
        rect((x,384,x+136,432),10,bg,ink,2)
        text(x+68,407,label,21,cream)
    text(456,461,'L1 / R1 调节    △ 静音    Create 关闭',17,teal)
    image.resize((704,488), Image.Resampling.LANCZOS).save(path)


if __name__ == '__main__':
    render(dest)

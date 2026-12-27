"""Typeset the live city's small edge captions. No static loading page."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import sump_map_type

OUT = Path(__file__).resolve().parents[1] / 'assets/bike'
FONT = Path('C:/Windows/Fonts')
MODES = (
    ('W', 'A D', 'S', '空格', 'B', 'E', 'Q', 'R', 'M'),
    ('R2', '左摇杆', 'L2', '×', '△', '□', 'L1', 'L1+R1 按 1 秒', 'Options'),
    ('RT', '左摇杆', 'LT', 'A', 'Y', 'X', 'LB', 'LB+RB 按 1 秒', 'Menu'),
)


def render(path):
    # Glyph mask only. All pill colours and opacity are in ticket.frag.
    im = Image.new('L', (1280, 768))
    d = ImageDraw.Draw(im)

    def label(x, row, text, size=20, anchor='lm', serif=False):
        f = ImageFont.truetype(str(FONT / ('NotoSerifSC-VF.ttf' if serif else 'msyhbd.ttc')), size)
        assert d.textlength(text, font=f) <= 1250
        d.text((x, row*48+23), text, font=f, fill=255, anchor=anchor,
               stroke_width=1 if serif else 0)

    for i, (*names, help_key, retry, leave) in enumerate(MODES):
        label(1260, i, f'{retry}   重载      {leave}   回岛', anchor='rm')
        label(1260, 3+i, f'按住 {help_key} 查看操作      {leave}   回岛', anchor='rm')
        s = '     '.join(f'{k}  {v}' for k,v in zip(names,('踩踏','转向','刹车','蓄力后松开','鸣铃','停靠')))
        label(640, 6+i, s+f'      {retry}  重载', 20, 'mm')
    label(18, 9, '01   /   纽约骑行', 25, serif=True)
    for i, msg in enumerate(('街区正在展开 · 首次约需 1–2 分钟', '仍在等待街区 · 可重载或回岛',
                             '街区连接失败 · 请检查网络后重载')):
        label(22, 10+i, msg)
    label(18, 13,'骑到 5 mph  收下车铃')
    label(18, 14,'已收车铃  ·  带到借影出阁')
    label(18, 15,'归航钟已响  ·  自由骑行')
    im.save(path)


if __name__ == '__main__':
    sump_map_type.render(OUT / 'island.png', bike=True)
    render(OUT / 'ticket.png')

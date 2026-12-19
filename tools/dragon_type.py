"""Typeset the dragon stage's 16 black-and-white masks, in shader row order."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parents[1] / 'assets/dragon_bell/type.png'
FONTS = Path('C:/Windows/Fonts')
WIDTH, ROW, SCALE = 1024, 64, 2
LINES = (
    '一纸惊龙',
    '按住 E / □，上推扇骨',
    '捏住扇骨，慢慢抬手',
    '再抬高一点',
    '轻轻放低一点',
    '稳住，等龙吸气',
    '桥已锁稳，向右走',
    '一纸惊龙　·　过关',
    'R 重来　　M 回岛',
    'O 观景　　M 回岛',
    '按住 E + W 或 □ + 上推',
    '扇起金纸，送到龙鼻尖',
    '轻轻上移',
    '放低扇骨',
    'E + W　/　□ + 上推',
    '一纸惊龙',
)


def render(path=OUTPUT):
    title = ImageFont.truetype(str(FONTS / 'simkai.ttf'), 52*SCALE)
    text = ImageFont.truetype(str(FONTS / 'NotoSansSC-VF.ttf'), 33*SCALE)
    text.set_variation_by_axes([650])
    atlas = Image.new('L', (WIDTH, ROW*len(LINES)))
    for i, line in enumerate(LINES):
        # Centre the actual glyph ink, including the title's half-pixel stroke.
        # A common font baseline would put the square and capitals too low.
        scratch = Image.new('L', (WIDTH*SCALE, ROW*SCALE*2))
        ImageDraw.Draw(scratch).text(
            (WIDTH*SCALE//2, ROW*SCALE), line, anchor='mm', fill=255,
            font=text if i else title, stroke_width=0 if i else 1)
        ink = scratch.crop(scratch.getbbox())
        cell = Image.new('L', (WIDTH*SCALE, ROW*SCALE))
        if ink.width > cell.width or ink.height > cell.height:
            raise ValueError(f'Lettering exceeds cell {i}')
        cell.paste(ink, ((cell.width-ink.width)//2, (cell.height-ink.height)//2))
        row = cell.resize((WIDTH, ROW), Image.Resampling.LANCZOS)
        atlas.paste(row, (0, i*ROW))
        left, top, right, bottom = row.getbbox()
        print(f'Row {i:2d}  {right-left:3d} x {bottom-top:2d} px')
    path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(path)


if __name__ == '__main__':
    render()

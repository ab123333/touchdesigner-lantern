"""Typeset the in-game folio in a mask atlas. Only needed to change the lettering."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
FONTS = Path("C:/Windows/Fonts")
SCALE = 2
image = Image.new("L", (1280 * SCALE, 1024 * SCALE))
draw = ImageDraw.Draw(image)


def line(x, y, words, size=18, face="NotoSerifSC-VF.ttf", anchor="lt"):
    font = ImageFont.truetype(str(FONTS / face), size * SCALE)
    draw.text((x * SCALE, y * SCALE), words, fill=255, font=font, anchor=anchor)


def gesture(cx, cy, pose):
    def pts(coords):
        return [(int((cx + x) * SCALE), int((cy + y) * SCALE)) for x, y in coords]

    def stroke(coords, width=2):
        draw.line(pts(coords), fill=255, width=width * SCALE, joint="curve")

    draw.ellipse(pts([(-4, -16), (4, -8)]), outline=255, width=2*SCALE)
    stroke([(0, -6), (0, 7)])
    stroke([(-5, 18), (0, 7), (5, 18)])
    arms = {
        "raise": [(-11, -17), (-8, -8), (0, -5), (5, -4), (9, 1)],
        "wide": [(-17, -5), (0, -5), (17, -5)],
        "low": [(-11, 9), (-7, 1), (0, -5), (7, 1), (11, 9)],
    }
    stroke(arms[pose])


chapters = [("壹", "灯影巷"), ("贰", "潮汐折桥"), ("叁", "月下双铃")]
for i, (number, name) in enumerate(chapters):
    y = i * 64
    line(0, y+1, "纸 间 游 记   /   卷 " + number, 13)
    line(0, y+24, name, 30)

for i, (pose, title) in enumerate([("raise","举起一只手"), ("wide","向两侧张开双臂"), ("low","放低双手"), ("raise","举起一只手")]):
    y = i * 48
    gesture(285, y+23, pose)
    line(318, y+8, title, 22)

status = [
    "摄像头就位", "手势已就绪", "单人辅助 · 按住 J", "单人辅助 · 按住 K",
    "单人辅助 · 按住 L", "键盘手势生效", "单人辅助 · 按住 L1", "L1 辅助手势生效",
]
for i, label in enumerate(status):
    line(263, 220+i*25, label, 15, "msyh.ttc")

actions = [
    ("走近纸灯，挥刀点亮", "左摇杆 移动     □ 轻斩", "A / D 移动     C 轻斩"),
    ("纸桥展开后，向对岸冲刺", "左摇杆向右     ○ 或 R1 冲刺", "按住 D 向右     X 冲刺"),
    ("面向铜铃，掷出月牙回刃", "左摇杆 移动     △ 投掷", "A / D 移动     V 投掷"),
    ("走入右侧的金色书签", "左摇杆向右 · 翻开下一页", "按住 D 向右 · 翻开下一页"),
    ("走入右侧的金色书签", "左摇杆向右 · 收好故事", "按住 D 向右 · 收好故事"),
]
for i, (title, pad, keys) in enumerate(actions):
    y = i * 100
    line(600, y+3, title, 22)
    line(600, y+38, pad, 16, "msyh.ttc")
    line(600, y+68, keys, 16, "msyh.ttc")

line(0, 420, "书签已展开", 23)
line(0, 460, "本页机关已完成", 15, "msyh.ttc")
line(0, 500, "过 关 印", 13)
line(0, 548, "纸", 21)
line(0, 592, "本 卷 完", 15)
line(320, 640, "纸间游记", 58, anchor="mt")
line(320, 726, "两盏灯，一座桥，两声铃。", 23, anchor="mt")
line(320, 769, "故事已经装订，下一遍由你们重新展开。", 17, anchor="mt")
line(320, 841, "按 R 重新翻阅", 18, "msyh.ttc", anchor="mt")
line(320, 885, "按 × 重新翻阅", 18, "msyh.ttc", anchor="mt")

target = ROOT / "assets" / "storybook" / "lettering.png"
target.parent.mkdir(parents=True, exist_ok=True)
image.resize((1280,1024), Image.Resampling.LANCZOS).save(target)

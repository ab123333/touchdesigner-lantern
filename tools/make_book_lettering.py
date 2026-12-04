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


chapters = [("壹", "灯影巷"), ("贰", "潮汐折桥"), ("叁", "月下双铃")]
for i, (number, name) in enumerate(chapters):
    y = i * 64
    line(0, y+1, "纸 间 游 记   /   卷 " + number, 13)
    line(0, y+24, name, 30)

for i, title in enumerate(("举起一只手", "向两侧张开双臂", "放低双手")):
    y = i * 48
    line(318, y+8, title, 22)

status = ["让肩膀和手腕进入镜头", "已看到你 · 保持手势", "手势已激活"]
for i, label in enumerate(status):
    line(263, 220+i*25, label, 15, "msyh.ttc")

actions = [
    ("走近纸灯，挥刀点亮", "左摇杆 移动     □ 轻斩", "A / D 移动     C 轻斩"),
    ("纸桥展开后，向对岸冲刺", "左摇杆向右     ○ 或 R1 冲刺", "按住 D 向右     X 冲刺"),
    ("面向铜铃，掷出月牙回刃", "左摇杆 移动     △ 投掷", "A / D 移动     V 投掷"),
    ("走入右侧的金色书签", "左摇杆向右 · 翻开下一页", "按住 D 向右 · 翻开下一页"),
    ("走入右侧的金色书签", "左摇杆向右 · 收好故事", "按住 D 向右 · 收好故事"),
    ("走近纸灯，点亮三盏", "靠近纸灯     十字键 ↑ 点灯", "靠近纸灯     E 点灯"),
]
for i, (title, pad, keys) in enumerate(actions):
    y = i * 100
    line(600, y+3, title, 22)
    line(600, y+38, pad, 16, "msyh.ttc")
    line(600, y+68, keys, 16, "msyh.ttc")

line(0, 420, "书签已展开", 23)
line(0, 460, "本页机关已完成", 15, "msyh.ttc")
line(0, 504, "已抵达对岸", 23)
line(0, 542, "循灯寻找翻页书签", 15, "msyh.ttc")
line(0, 592, "本 卷 完", 15)
line(320, 640, "纸间游记", 58, anchor="mt")
line(320, 726, "灯影、折桥与铜铃。", 23, anchor="mt")
line(320, 769, "故事已经装订，下一遍由你们重新展开。", 17, anchor="mt")
line(320, 841, "按 R 重新翻阅", 18, "msyh.ttc", anchor="mt")
line(320, 885, "按 × 重新翻阅", 18, "msyh.ttc", anchor="mt")

target = ROOT / "assets" / "storybook" / "lettering.png"
target.parent.mkdir(parents=True, exist_ok=True)
image.resize((1280,1024), Image.Resampling.LANCZOS).save(target)

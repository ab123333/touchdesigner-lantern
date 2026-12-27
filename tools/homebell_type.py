"""Paper captions for the five connected chapters, indexed by Homebell.tick."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

LINES = (
    '去左侧书本，取回车铃', '到抽屉阁搭桥，接过灯芯', '引龙敲钟，收下风纸',
    '去海湾车赛，过门取计时轮', '到暮雨海岸，寻双印敲归航钟',
    '车铃会指路，带它去阁楼搭桥', '带上灯芯，帮纸扇稳住风',
    '有了风纸，车赛只需穿一扇蓝门', '计时轮能预告钟炉的蒸汽',
    '王庭钟声已传回岛上', '五盏灯全亮了，纸船归航',
    '车铃引路，循金圈放稳桥板', '灯芯护风，在金线处稳住扇子',
    '风纸助行，再穿过一道检查门', '穿过两道检查门，取回计时轮',
    '再穿过一道门，取回计时轮',
    '纸船迷航了，点亮湖上五盏灯',
    '暂未存好，请检查目录权限',
    '穿蓝门再超车，或穿两扇蓝门',
    '再超一辆车，或穿下一扇蓝门',
    '风纸助行，穿一扇蓝门即可',
    '再穿过一扇蓝门，取回计时轮',
    '跟车蓄力，按住 Shift 加速',
)
OUT = Path(__file__).resolve().parents[1]/'assets/sump/homebell.png'


def main():
    mask = Image.new('L',(512,1152))
    d = ImageDraw.Draw(mask)
    f = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',19)
    for i,s in enumerate(LINES):
        assert d.textlength(s,font=f)<306
        d.text((0,i*48+23),s,font=f,fill=255,anchor='lm')
    f = ImageFont.truetype('C:/Windows/Fonts/NotoSerifSC-VF.ttf',21)
    d.text((0,1130),'归 航 钟',font=f,fill=255,anchor='lm',stroke_width=1)
    mask.save(OUT)


if __name__ == '__main__':main()

"""Reference survey. Independent engineering diagram, no photographic pixels read."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Local tangent-frame estimates. (label, front pixel bounds, width depth height,
# azimuth to camera, inclination to camera, hidden boundary).
SURVEYS=(
 ('01   草甸缓坡   /   champagne_castle_1',[
  ('双侧草岸',(12,182,266,280),(12,16,2.1),-21,24,'后沿隐于坡顶，底沿入土'),
  ('近土径',(286,207,347,308),(1.3,24,.2),6,33,'纵深朝画面上方，底部被土挡'),
  ('远脊',(87,149,356,181),(460,180,82),19,6,'背坡和下缘被中景山坳挡住')]),
 ('02   石灰岩遗址   /   bellapais_abbey_ruins',[
  ('圆窗穿门',(34,114,127,197),(7.8,1.18,7),-14,10,'门洞可穿，后墙底被碎石挡'),
  ('中殿残墙',(134,77,405,201),(16.2,6.3,8.2),36,11,'转角可见，远端和墙脚被挡'),
  ('侧廊',(475,67,706,208),(15.4,4.2,8.8),-29,15,'暗处折入侧廊，顶缘残缺')]),
 ('03   石砌冶塔   /   smelting_tower_01',[
  ('收分塔身',(211,44,303,220),(6,6,14.5),-13,12,'塔背弧线隐藏，螺梯绕向后方'),
  ('底层拱券',(238,180,277,220),(2.5,1.7,2.65),7,11,'洞内为通道，门槛埋在石坡'),
  ('右后岗地',(332,167,545,200),(143,85,18),28,8,'后脊及基底被前坡挡住')]))


def draw(path,surveys=SURVEYS,title_text='王庭以南   /   实景空间估读',size=(720,360)):
    canvas=Image.new('RGB',(1500,161+353*len(surveys)),'#151d22')
    g=ImageDraw.Draw(canvas)
    def label(x,y,msg,size=16,fg='#ccdada',anchor='la'):
        font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
        g.text((x,y),msg,fg,font,anchor=anchor)
    def line(p,q,dash=False,col='#e6c585',w=2):
        if not dash:
            g.line((p,q),col,w)
            return
        d=math.dist(p,q)
        for i in range(0,int(d),8):
            at=lambda t:tuple(x+(y-x)*t/d for x,y in zip(p,q))
            g.line((at(i),at(min(d,i+4))),col,w)
    label(43,22,title_text,32,'#efce8f')
    label(43,76,'以落地处为基准。透视畸变已按局部切平面估计。单位为米。亮线是可见轮廓，虚线是推测的遮挡边。下图为独立测绘草图。',17)
    for row,(title,parts) in enumerate(surveys):
        y=129+row*353
        line((40,y),(1460,y),False,'#405152',1)
        label(42,y+13,title,21,'#f1cb86')
        label(46,y+82,f'取样位置    {size[0]} × {size[1]}',15)
        ox,oy=44,y+116
        g.rectangle((ox,oy,ox+360,oy+180),outline='#405152')
        line((ox,oy+90),(ox+360,oy+90),True,'#566262',1)
        for n,(name,bb,(a,b,c),angle,tilt,occ) in enumerate(parts):
            ink=('#97c3bc','#e8bc72','#cf9277')[n]
            x=594+346*n
            l,t,r,u=bb
            sx,sy=360./size[0],180./size[1]
            g.rectangle((ox+l*sx,oy+t*sy,ox+r*sx,oy+u*sy),outline=ink,width=2)
            label(ox+.5*sx*(l+r),oy+t*sy-11,str(n+1),14,ink,'mm')
            label(x,y+56,f'{n+1}   {name}   ·   {angle:+}°',18,ink,'mm')
            alpha,beta=map(math.radians,(angle,tilt))
            def project(i,j,k):
                xx=i*math.cos(alpha)+j*math.sin(alpha)
                dist=j*math.cos(alpha)-i*math.sin(alpha)
                return xx,-dist*math.sin(beta)-k*math.cos(beta)
            corners=[project(a*i,b*j,c*k) for k in (0,1) for j in (0,1) for i in (0,1)]
            lo,hi=zip(*[(min(h),max(h)) for h in zip(*corners)])
            s=min(245/(hi[0]-lo[0]),141/(hi[1]-lo[1]))
            p=[(x+s*(u-(hi[0]+lo[0])*.5),y+164+s*(v-(hi[1]+lo[1])*.5)) for u,v in corners]
            hidden=2 if angle>0 else 3
            for k in range(8):
                for h in (1,2,4):
                    if k&h:continue
                    dash=hidden in (k,k+h)
                    line(p[k],p[k+h],dash,ink if not dash else '#7e8c92',1 if dash else 2)
            side=1 if angle>0 else 0
            for i,(title_,face) in enumerate(zip('正侧背顶底',((0,1,4,5),(side,side+2,side+4,side+6),(2,3,6,7),(4,5,6,7),(0,1,2,3)))):
                centre=tuple(sum(p[q][v] for q in face)/4 for v in (0,1))
                target=(x+(-1 if (i>=2)!=(angle<0) else 1)*142,y+(141,194,145,90,220)[i])
                line(centre,target,i in (2,4),'#788d91',1)
                label(*target,title_,14,'#ecf1e7','mm')
            label(x,y+269,f'宽 {a}     深 {b}     高 {c}',16,ink,'mm')
            label(x,y+306,occ,15,'#bcc8cb','mm')
    canvas.save(path)

if __name__=='__main__':draw(Path(__file__).resolve().parents[2]/'docs/field-survey.png')

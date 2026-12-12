"""Original vector cutouts, in the local coordinates used by the island and stage shaders.
Run python tools/fair_art.py, with @resvg/resvg-js on the Node module path."""
from pathlib import Path
import subprocess

ink, brass, cream, red, teal = '#3c211e','#efa83b','#ffe8ac','#c74225','#21746c'
out=[]
def draw(s):
    out.append(s)

def group(x,y,s=1,r=0):
    draw(f'<g transform="translate({x} {y}) rotate({r}) scale({s})">')

def end():
    draw('</g>')

def path(d,fill='none',w=3,line=ink):
    draw(f'<path d="{d}" stroke="{line}" stroke-width="{w}" fill="{fill}"/>')

def oval(x,y,a,b,fill,w=3,line=ink):
    draw(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" stroke="{line}" stroke-width="{w}" fill="{fill}"/>')

def star(x,y,k=1):
    group(x,y,k)
    path('M0 -14Q1 -2 10 0Q1 2 0 14Q-2 2 -10 0Q-1 -2 0 -14', cream, 1.4)
    end()

def coin(r,a,b):
    oval(0,0,r,r,a,4)
    oval(0,0,r-5,r-5,'none',2,b)

def flower():
    coin(84, '#733124', brass)
    coin(75, brass, cream)
    coin(65, '#165049', ink)
    for k in range(8):
        group(0,0,1,k*45)
        path('M0 -8Q-29 -31 0 -62Q29 -31 0 -8Z', '#ffca4d' if k%2==0 else '#f47742', 2.8)
        path('M0 -17Q-9 -36 0 -50Q9 -36 0 -17', cream, 1.7, red)
        oval(26,-60,3,3,cream,1)
        end()
    coin(26,red,brass)
    star(0,0,1.27)
    path('M-13 -55L-11 -80L0 -94L12 -80L13 -55L0 -45Z',teal,3)
    path('M-5 -69L0 -85L6 -69L0 -60Z', cream,1.8)

def bell():
    oval(0,-66,14,19,brass,4)
    oval(0,-66,7,11,'#703428',2)
    path('M-56 26 Q-40 13 -38 -27 C-35 -74 35 -71 38 -27 Q40 13 56 26 Z','url(#gold)',4)
    path('M-40 -9 Q0 2 40 -9 M-42 1 Q0 12 42 1 M-37 -30 Q0 -19 37 -30',w=2.5,line='#b65f21')
    path('M-25 -36Q-19 -46 -11 -47 M-28 -23L-29 -17 M-29 7L-33 15',w=5,line='#fff5bd')
    oval(0,28,62,17,'#ffbf49',4)
    oval(0,33,55,12,'#693523',2)
    oval(0,37,12,13,brass,3)
    path('M0 42L0 63',w=5)
    path('M-7 64Q0 54 7 64L11 86L-13 86Z',red,3)
    path('M-7 68L8 68',w=3,line=brass)
    group(0,-4,.9)
    coin(17,red,brass)
    star(0,0,.73)
    end()

def lantern():
    path('M-24 -52Q-7 -99 18 -70L28 -51',w=4)
    oval(0,-2,60,60,'url(#glow)',4)
    for x in (-38,-17,17,38):
        path(f'M{x*.62} -54 Q{x*2.55} -2 {x*.62} 52',w=2.1,line='#af4926')
    for k in (-1,1):
        group(0,0,1,0 if k==1 else 180)
        path('M-37 -54L-30 -68L30 -68L37 -54Q1 -47 -37 -54Z',teal,3)
        path('M-29 -61L30 -61',w=3,line=brass)
        end()
    path('M0 57L0 73 M-8 87 L-6 72L7 72L10 87Z',red)
    star(0,0,1.8)
    path('M-37 -32Q-51 -22 -50 -8',w=5,line=cream)

def rosette():
    path('M-53 15L-79 86L-44 75L-23 94L0 32L24 95L44 73L78 86L52 14Z',red,4)
    for k in range(12):
        group(0,0,1,k*30)
        path('M-23 -57Q0 -104 23 -57L0 0Z',brass,3)
        end()
    coin(65, '#ae3524',cream)
    coin(53, cream,brass)
    path('M-36 -1L-15 28L39 -25L25 -34L-12 4L-23 -12Z',red,3)

def booth(kind):
    body=(red,teal,'#335886')[kind]
    shadow=('#762620','#114d4d','#282f53')[kind]
    oval(0,94,111,19,'#44232255',0)
    path('M-80 -18L-76 91L77 91L82 -22Z',shadow,5)
    for k in (-1,1):
        group(k*74,1)
        path('M-7 -44L-8 72L8 72L6 -43Z',brass,4)
        path('M-3 -25L-4 45',w=3,line=cream)
        end()
    # A resident at each counter. Long ears, rounded ears and pointed ears.
    for side in (-1,1):
        group(side*23,4,1,side*16)
        if kind==0:
            oval(0,-13,10,27,cream,3)
            oval(0,-13,4,19,'#f89a72',0)
        if kind==1:
            oval(2,-9,14,14,brass,3)
            oval(2,-9,7,7,'#974531',0)
        if kind==2:
            path('M-13 6L2 -24L14 9Z',cream,3)
        end()
    oval(0,24,38,32,cream if kind!=1 else '#ffc069',4)
    for side in (-1,1):
        oval(14*side,22,4,8,ink,1)
        oval(22*side,33,6,4,'#fd8455',0)
    path('M-8 33Q-1 42 8 33',w=3)
    path('M-93 45L90 45L80 97L-81 97Z',body,4)
    path('M-72 59L69 59L65 85L-67 85Z',shadow,2.5,brass)
    for i in (-2,-1,0,1,2):
        star(i*26,72,.7 if i!=0 else 1.)
    path('M-92 43L94 43L95 56L-95 57Z',brass,3.5)
    for x in (-34,34):
        oval(x,45,11,8,cream,3)
    path('M-99 -17Q-65 -25 -41 -74L44 -74Q69 -26 101 -17 Z',body,4)
    for i in (-2,-1,0,1,2):
        group(i*40,-20)
        path(f'M-20 1Q{(-i*9)-16} -20 {-i*23-8} -54L{-i*23+8} -54Q{(-i*9)+17} -20 20 1L20 13Q0 45 -20 13Z',body if i%2==0 else cream,3)
        path('M-16 10Q0 27 16 10',w=3,line=brass)
        end()
    path('M-95 -17H96',w=4)
    for k in (-1,1):
        oval(90*k,-26,7,9,brass,3)
        path(f'M{90*k} 0v29',w=4)
        oval(90*k,26,6,9,red,2.5)
    group(0,-69,.54)
    (bell,flower,lantern)[kind]()
    end()

draw("""<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 1024 1024" stroke-linejoin="round" stroke-linecap="round">
<defs>
<linearGradient id="gold"><stop stop-color="#b75922"/><stop offset=".25" stop-color="#ffd776"/><stop offset=".58" stop-color="#ffbb3a"/><stop offset="1" stop-color="#984019"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#fff9aa"/><stop offset=".62" stop-color="#ffb23a"/><stop offset="1" stop-color="#df3c24"/></radialGradient>
<radialGradient id="stage"><stop stop-color="#307571"/><stop offset="1" stop-color="#143a40"/></radialGradient>
<pattern id="brocade" width="50" height="26" patternUnits="userSpaceOnUse"><path d="M0 13L25 0L50 13L25 26Z M20 13L25 9L30 13L25 17Z" fill="none" stroke="#f7dfa4" stroke-width="1" opacity=".09"/></pattern>
</defs>""")
for i in range(3):
    group(128+i*256,120)
    booth(i)
    end()
group(896,120)
rosette()
end()
# Lacquer toy theatre. The middle remains open for the playable mechanisms.
group(512,520)
for pad,color in ((0,ink),(5,brass),(10,'#7b221c'),(18,cream),(23,ink),(26,'url(#stage)'),(26,'url(#brocade)')):
    w,h=502-pad,260-pad
    draw(f'<rect x="{-w}" y="{-h}" width="{2*w}" height="{2*h}" rx="30" fill="{color}"/>')
for side in (-1,1):
    draw(f'<g transform="scale({side} 1)">')
    path('M-492 -244Q-360 -269 -212 -245Q-320 -176 -399 -109Q-414 -68 -455 10Q-416 94 -407 227L-491 237Z','#842520',4)
    path('M-488 -228Q-454 -107 -460 9Q-384 -113 -350 -232Z',red,3)
    path('M-448 2Q-338 -104 -314 -194Q-351 -181 -374 -173Q-402 -82 -448 2Z',red,3)
    path('M-437 20Q-422 135 -428 212L-479 218Q-480 120 -452 21Z',red,3)
    path('M-489 -25L-429 1L-441 24L-491 10Z',brass,3)
    path('M-446 4Q-432 63 -396 54L-401 79 M-403 71L-395 71L-388 92L-407 92Z',brass,3)
    path('M-497 -243H-63Q-99 -191 -203 -186Q-303 -123 -409 -134Q-466 -146 -497 -184Z',red,4)
    path('M-491 -202Q-399 -100 -206 -207 M-465 -219Q-388 -143 -255 -210',w=6,line='#92261a')
    path('M-488 -186Q-408 -90 -195 -200',w=4,line=brass)
    for i in range(8):
        x=-466+i*35
        y=-150+29*(1-((x+365)/110)**2)
        oval(x,y,5.5,7,brass,2.5)
    for i in range(15):
        oval(-478+i*31,-241,6,6,cream,2)
    path('M-481 170Q-332 202 -194 198L-242 223L-211 253L-459 225L-443 202Z',red,4)
    path('M-456 190Q-346 208 -228 210',w=3,line=brass)
    for i in range(6):
        star(-359+i*14,162-i*6,.36)
    end()
path('M-251 -255L-185 -250Q-134 -290 0 -269Q125 -286 186 -251L251 -255L227 -218L244 -188L169 -181Q0 -157 -162 -180L-241 -186L-223 -213Z', '#882719',4)
path('M-222 -238Q-40 -279 217 -239L194 -211L208 -189Q0 -161 -206 -191L-193 -214Z',cream,3)
for x in (-157,157):
    group(x,-217,.24)
    flower()
    end()
path('M-372 161Q0 176 370 161L353 205L370 249Q0 269 -372 250L-353 210Z', cream,4)
path('M-352 173Q0 186 350 173M-352 240Q0 256 352 240',w=2,line='#b06025')
end()
for k,fn in enumerate((bell,flower,lantern,rosette,star)):
    group(100+k*200,910)
    if k<4:
        fn()
    else:
        star(0,0,6)
    end()
draw('</svg>')
target=Path(__file__).resolve().parents[1]/'assets/storybook/fair.png'
subprocess.run(['node','-e',"""const {Resvg}=require('@resvg/resvg-js'), fs=require('fs');
fs.writeFileSync(process.argv[1],new Resvg(fs.readFileSync(0)).render().asPng())""",
                str(target)],input='\n'.join(out).encode(),check=True)

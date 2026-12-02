"""Rebuild the original transparent pop-up greeting-card sprite atlases. Requires Pillow and numpy."""
from math import cos, pi, sin
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageDraw


SCALE = 2
OUT = Path(__file__).resolve().parents[1] / "assets" / "storybook"


def rgb(color):
    return tuple(bytes.fromhex(color.lstrip("#")))


def mix(a, b, k):
    return tuple(round(i * (1 - k) + j * k) for i, j in zip(c(a), c(b)))


def c(value):
    return rgb(value) if isinstance(value, str) else value


def pts(points):
    return [(round(x * SCALE), round(y * SCALE)) for x, y in points]


def poly(im, points, color):
    ImageDraw.Draw(im).polygon(pts(points), fill=c(color))


def stroke(im, points, color, width=1):
    ImageDraw.Draw(im).line(pts(points), fill=c(color), width=max(1, round(width * SCALE)), joint="curve")


def ellipse(im, x, y, rx, ry, color):
    ImageDraw.Draw(im).ellipse(pts([(x-rx, y-ry), (x+rx, y+ry)]), fill=c(color))


def arc(im, x, y, rx, ry, a, b, color, width=1):
    line = [(x+rx*cos(t*pi/180), y+ry*sin(t*pi/180)) for t in np.linspace(a,b,max(12,int(abs(a-b)/3)))]
    stroke(im,line,color,width)


def card(im, shape, paint, edge="ead8aa", drop=(3,5)):
    # Separate inked bevel, cut edge and contact shadow mimic stacked, folded stock.
    dx, dy = drop
    poly(im, [(x+dx,y+dy) for x,y in shape], mix(paint, "182733", .55))
    poly(im, [(x+1.6,y+2.8) for x,y in shape], edge)
    poly(im, shape, paint)
    stroke(im, shape[:2], mix(paint,edge,.63), .85)


def garden_tree(im, x, y, h, canopy, leaf, bark, seed):
    rng=random.Random(seed)
    def twig(px,py,length,angle,depth,width):
        ex,ey=px+length*cos(angle),py+length*sin(angle)
        stroke(im,[(px,py),(ex+2,ey+3)],mix(bark,"171f37",.4),width+1.5)
        stroke(im,[(px,py),(ex,ey)],bark,width)
        if depth:
            for side in (-1,1):
                twig(ex,ey,length*rng.uniform(.58,.78),angle+side*rng.uniform(.3,.77),depth-1,width*.64)
        else:
            for _ in range(5):
                a=rng.uniform(-pi,pi); r=rng.uniform(5,h*.145); w=r*rng.uniform(.34,.67)
                vx,vy=cos(a),sin(a); nx,ny=-vy,vx
                sx,sy=ex+rng.uniform(-3,3),ey+rng.uniform(-3,3)
                form=[(sx,sy),(sx+vx*r*.45+nx*w,sy+vy*r*.45+ny*w),(sx+vx*r,sy+vy*r),(sx+vx*r*.5-nx*w*.65,sy+vy*r*.5-ny*w*.65)]
                col=mix(canopy,leaf,rng.random())
                poly(im,form,col); poly(im,[form[0],form[2],form[3]],mix(col,bark,.21))
    twig(x,y,h*.4,-pi*.53,3,max(3,h*.066))


def ridge(im, points, bottom, front, flank, highlight, seed):
    rng=random.Random(seed)
    card(im,points+[(points[-1][0],bottom),(points[0][0],bottom)],front)
    for i in range(1,len(points)-1):
        x,y=points[i]
        if y<points[i-1][1] and y<points[i+1][1]:
            rx,ry=points[i+1]; a=x+(rx-x)*.35
            poly(im,[(x,y),(rx,ry),(rx+16,bottom),(a+3,bottom-5),(a-4,y+(bottom-y)*.32)],flank)
            stroke(im,[(x+1,y+1),(a-4,y+(bottom-y)*.32),(a+3,bottom-5)],highlight,.75)
            for j in range(3):
                s=rng.uniform(.2,.65)
                stroke(im,[(x+(rx-x)*s,y+(ry-y)*s+9),(x+(rx-x)*s+8,y+(ry-y)*s+19)],highlight,.7)


def pagoda(im,x,y,w,h,levels,wall,side,roof,trim):
    # y is the foot of the cutout. Roof eaves curve back up at their tips.
    foot= min(521,y+w*.22)
    card(im,[(x-w*.35,y-3),(x+w*.32,y-4),(x+w*.46,foot-4),(x-w*.42,foot)],side,trim)
    poly(im,[(x+w*.15,y-2),(x+w*.32,y-4),(x+w*.46,foot-4),(x+w*.23,foot)],mix(side,roof,.5))
    for j in range(3):
        yy=y+(foot-y)*j/3
        stroke(im,[(x-w*.34,yy),(x+w*.22,yy+1)],mix(trim,side,.45),.8)
    for i in range(levels):
        f=1-i/(levels+1); center=x+i*w*.027; floor=y-i*h/levels
        span=w*f; height=h/levels; left=center-span*.30; right=center+span*.22
        if i<levels-1:
            # A narrow structural drum connects the tiers under the next roof.
            card(im,[(center-span*.15,floor-height-3),(center+span*.13,floor-height-4),(center+span*.16,floor-height*.60),(center-span*.17,floor-height*.64)],side)
        card(im,[(left,floor-height*.60),(right,floor-height*.63),(right,floor),(left,floor)],wall)
        poly(im,[(right,floor-height*.63),(center+span*.34,floor-height*.62),(center+span*.34,floor-4),(right,floor)],side)
        for k in range(4):
            wx=left+(right-left)*(k+.15)/4; wy=floor-height*.45
            poly(im,[(wx,wy),(wx+span*.064,wy),(wx+span*.064,floor-3),(wx,floor-3)],mix(roof,wall,.12))
            stroke(im,[(wx+span*.032,wy),(wx+span*.032,floor-4)],trim,.75)
            stroke(im,[(wx,wy+height*.17),(wx+span*.064,wy+height*.17)],trim,.7)
        ey=floor-height*.51
        form=[(center-span*.52,ey-6),(center-span*.32,ey-3),(center-span*.10,ey-height*.26),(center+span*.02,ey-height*.45),(center+span*.21,ey-height*.26),(center+span*.34,ey-6),(center+span*.5,ey-11),(center+span*.37,ey+2),(center-span*.4,ey+7)]
        card(im,form,roof,trim)
        poly(im,[form[3],form[4],form[5],form[6],form[7],(center+span*.13,ey+4)],mix(roof,side,.42))
        stroke(im,[form[-1],form[-2],form[-3]],trim,1.6)
        for k in range(1,7):
            t=k/7
            stroke(im,[(center+(t-.74)*span*.12,ey-height*.30),(center+(t-.78)*span*.43,ey+3)],mix(roof,trim,.32),.8)
    top=y-h+h/levels*.03
    stroke(im,[(x+w*.04,top+5),(x+w*.04,top-12)],trim,2)
    ellipse(im,x+w*.04,top-13,2.5,2.5,trim)


def bridge_arch(im,x,y,w,h,paint,trim):
    for i in range(13):
        a=pi+i*pi/13; b=pi+(i+1)*pi/13
        outer=[(x+w*cos(t),y+h*sin(t)) for t in np.linspace(a,b,4)]
        inner=[(x+(w-12)*cos(t),y+(h-15)*sin(t)) for t in np.linspace(b,a,4)]
        card(im,outer+inner,mix(paint,trim,.13 if i%2 else .02),drop=(1.5,2))


def folded_bird(im,x,y,size):
    def v(a,b):return (x+a*size,y+b*size)
    # The figure is assembled from folded kites, a long neck and a pointed beak.
    card(im,[v(-1,-.04),v(-.21,.04),v(.7,-.31),v(.35,.12),v(-.10,.24)],"dbc499","e9d7b8",drop=(1.5,2))
    poly(im,[v(-.21,.04),v(-.59,-.74),v(.26,.025)],"f8e5bb")
    poly(im,[v(.26,.025),v(-.59,-.74),v(-.30,-.58)],"b59f88")
    poly(im,[v(.14,.08),v(.68,-.53),v(.78,-.46),v(.42,.11)],"ead1a1")
    poly(im,[v(.68,-.53),v(.84,-.46),v(.96,-.45),v(.77,-.41)],"655b57")
    stroke(im,[v(-.21,.04),v(.26,.025),v(.42,.11)],"c3a982",1)


def foundation(im,x,y,w,bottom,front,shade):
    # The stone paper piece is scored at the corner and glued to a horizontal tab.
    card(im,[(x-w*.49,y-2),(x+w*.37,y-3),(x+w*.44,bottom-3),(x+w*.25,bottom),(x-w*.45,bottom+2)],front)
    poly(im,[(x+w*.19,y-1),(x+w*.37,y-3),(x+w*.44,bottom-3),(x+w*.25,bottom)],shade)
    stroke(im,[(x-w*.47,y+3),(x+w*.22,y+2)],mix(front,"ead8ab",.36),1)
    if bottom-y>16:
        stroke(im,[(x-w*.43,y+(bottom-y)*.48),(x+w*.21,y+(bottom-y)*.45)],mix(front,shade,.55),1)


def column(im,x,y,w,h,base,shade,light,broken=False):
    top=y-h
    topedge=[(x-w*.42,top),(x-w*.21,top+6),(x+w*.04,top-4),(x+w*.28,top+4),(x+w*.42,top-2)] if broken else [(x-w*.42,top),(x+w*.42,top)]
    card(im,topedge+[(x+w*.49,y),(x-w*.49,y)],base)
    poly(im,[(x+w*.17,top+4),(x+w*.42,top+1),(x+w*.49,y),(x+w*.14,y)],shade)
    for z in (-.29,-.12,.04):
        stroke(im,[(x+w*z,top+7),(x+w*z,y-6)],light,1.5)
    if not broken:
        card(im,[(x-w*.61,top-8),(x+w*.62,top-8),(x+w*.54,top+3),(x-w*.52,top+3)],light)
    card(im,[(x-w*.58,y-6),(x+w*.55,y-7),(x+w*.64,y+1),(x-w*.66,y+1)],base)


def seaweed(im,x,y,h,base,light,seed):
    rng=random.Random(seed)
    for _ in range(8):
        a=rng.uniform(-.8,.8); ht=h*rng.uniform(.35,1); lean=sin(a)*ht; w=ht*.17
        points=[(x,y),(x+lean*.1-w*.5,y-ht*.3),(x+lean*.78-w*.5,y-ht*.62),(x+lean,y-ht),(x+lean*.9+w*.5,y-ht*.68),(x+lean*.4+w*.42,y-ht*.41),(x+w*.4,y)]
        card(im,points,mix(base,light,rng.random()*.63),drop=(2,2))
        stroke(im,[points[0],(x+lean*.1,y-ht*.25),(x+lean*.78,y-ht*.6),points[3]],light,.8)


def carp(im,x,y,length,angle,colors):
    fill,shade,light=colors
    def xy(a,b):
        return (x+length*(a*cos(angle)-b*sin(angle)),y+length*(a*sin(angle)+b*cos(angle)))
    outline=[xy(a,b) for a,b in [(0,-.12),(.2,-.14),(.45,-.12),(.72,-.04),(.9,-.09),(1,-.16),(.94,-.01),(1,.12),(.82,.05),(.67,.08),(.4,.14),(.15,.15),(0,.10)]]
    card(im,outline,fill,light)
    poly(im,[xy(a,b) for a,b in [(0,.055),(.24,.083),(.68,.04),(.94,-.01),(.67,.08),(.4,.14),(.15,.15),(0,.10)]],shade)
    stroke(im,[xy(0,-.12),xy(0,.1)],light,2)
    for i in range(6):
        p=.23+i*.082
        for offset in (-.045,.044):
            stroke(im,[xy(p-.025,offset-.024),xy(p,offset-.04),xy(p+.026,offset-.022),xy(p+.03,offset+.006)],light,1)
    ex,ey=xy(.10,-.042); ellipse(im,ex,ey,length*.040,length*.040,light); ellipse(im,ex,ey,length*.021,length*.021,"3c3844")


def standing_piece(page,tile):
    """Each tile is a single die-cut, including its paper contour and foot."""
    rng=random.Random(page*101+tile)
    im=Image.new("RGBA",(360*SCALE,340*SCALE))
    palettes=[
        ("9fa9a2","618984","355f59","efbd72","b67e50","244952","f3bd79"),
        ("86abb3","608995","3b6579","ead6a0","83a299","365c70","d6cfac"),
        ("b99da9","9a7988","715973","efad79","b87162","584961","f6c08a")]
    distant,mid,dark,lit,wall,roof,trim=palettes[page]
    if tile in (0,1,2):
        # Distinct skyline silhouettes with long shoulders and unequal summit spacing.
        patterns=[
            [(0,.08),(.08,.21),(.19,.64),(.24,.58),(.32,.89),(.35,1),(.40,.80),(.49,.63),(.56,.39),(.66,.48),(.72,.29),(.83,.20),(.93,.26),(1,.09)],
            [(0,.12),(.10,.17),(.20,.43),(.31,.38),(.39,.61),(.45,.57),(.54,.73),(.66,.51),(.73,.48),(.82,.30),(.92,.19),(1,.23)],
            [(0,.22),(.09,.30),(.16,.27),(.23,.38),(.32,.31),(.41,.51),(.53,.62),(.60,.86),(.65,.76),(.71,.82),(.83,.43),(.92,.36),(1,.14)]
        ]
        profile=patterns[(tile+page)%3]
        height=153 if tile<2 else 100
        points=[(8+335*s,234-height*v) for s,v in profile]
        ink=(mix(distant,mid,.27) if tile==1 else distant) if tile<2 else mid
        ridge(im,points,239,ink,mix(ink,roof,.26),mix(ink,trim,.48),300+tile)
        # lithographic contour and fine hatching are engraved into the individual cut.
        for j in range(28):
            x=rng.randint(11,320); y=rng.randint(219,236)
            stroke(im,[(x,y),(x+rng.randint(2,8),y-1)],mix(ink,roof,.15),.8)
    elif tile==3:
        # Celestial mobile supported by two gilded prongs and a visible kickstand.
        stroke(im,[(173,294),(173,111)],roof,3.0)
        stroke(im,[(176,294),(176,111)],trim,1.5)
        ellipse(im,175,112,62,62,lit)
        if page==1:
            cut=Image.new('L',im.size,0)
            ImageDraw.Draw(cut).ellipse(pts([(106,46),(203,144)]),fill=255)
            im.paste((0,0,0,0),(0,0),cut)
        else:
            arc(im,175,112,57,57,208,318,trim,1.4)
            for k in range(8):
                a=(k*7+15)*pi/180
                stroke(im,[(175+cos(a)*53,112+sin(a)*53),(175+cos(a)*58,112+sin(a)*58)],trim,1)
        poly(im,[(163,294),(170,283),(178,283),(187,294)],trim)
    elif tile in (4,5,10):
        if page==0:
            height={4:200,5:144,10:107}[tile]
            pagoda(im,177,252,175,height,3 if tile==4 else 2,wall,mix(wall,roof,.32),roof,trim)
            if tile==4:
                for xx in (112,242):
                    stroke(im,[(xx,222),(xx,232)],roof,1.1)
                    card(im,[(xx-4,230),(xx+3,230),(xx+5,234),(xx+3,244),(xx-3,244),(xx-5,237)],"bd593e",trim,drop=(1,1))
                    stroke(im,[(xx,244),(xx,251)],trim,1)
        elif page==1:
            if tile==4:
                for x,h in [(109,120),(233,132)]:
                    foundation(im,x,262,52,281,mid,dark)
                    column(im,x,261,41,h,wall,dark,trim)
                bridge_arch(im,172,139,84,71,mid,trim)
                ellipse(im,168,84,4,4,trim)
            elif tile==5:
                for x,h in [(125,142),(200,99)]:
                    column(im,x,275,47,h,wall,dark,trim,True)
                card(im,[(84,274),(248,274),(259,285),(78,287)],mid)
            else:
                column(im,177,279,52,167,mid,roof,trim)
                card(im,[(145,99),(170,66),(209,83),(222,109),(179,121)],trim)
        else:
            if tile==4:
                for x in (118,230):
                    foundation(im,x,266,42,288,"896269","705361")
                    card(im,[(x-6,107),(x+6,107),(x+8,266),(x-7,266)],"b65d4e")
                card(im,[(86,132),(260,131),(256,140),(89,141)],"b7674f")
                card(im,[(61,88),(104,98),(203,99),(276,86),(264,103),(212,115),(96,114),(74,107)],roof)
                card(im,[(79,106),(261,105),(253,114),(90,117)],"db9164")
                card(im,[(163,115),(186,115),(186,139),(163,140)],trim)
            elif tile==5:
                pagoda(im,170,251,150,156,3,wall,mid,roof,trim)
            else:
                pagoda(im,170,242,172,111,2,wall,mid,roof,trim)
    elif tile in (6,8):
        if page==1:
            seaweed(im,171,283,152 if tile==6 else 98,dark,"b8b778",tile+191)
            for i in range(4):
                a=145+i*18; h=rng.uniform(5,18)
                card(im,[(a-18,284),(a-9,284-h),(a+5,281-h),(a+16,284)],mid,trim)
        else:
            canopy,leaf=(("bc844c","efc977") if page==0 else ("c07183","f1b999"))
            garden_tree(im,170,283,173 if tile==6 else 95,canopy,leaf,dark,122+page+tile)
            if page==2:
                # A fringe of cherry blossoms, cut as triple-lobed petals.
                al=np.array(im.getchannel('A'))
                for i in range(105):
                    x=rng.randrange(48,301);y=rng.randrange(98,232)
                    if al[y*SCALE,x*SCALE]:
                        ellipse(im,x,y,2,2,leaf)
            card(im,[(142,284),(159,277),(181,277),(199,285)],mid,trim)
    elif tile==7:
        # Mobile arm and translucent-looking but fully physical paper suspension.
        stroke(im,[(159,279),(161,76),(194,71)],dark,3.2)
        stroke(im,[(163,277),(164,78),(194,73)],trim,1.2)
        stroke(im,[(193,73),(193,100)],roof,1.2)
        card(im,[(144,281),(156,270),(168,270),(184,281)],mid)
        if page==0: folded_bird(im,184,117,74)
        elif page==1:
            shape=[(55,104),(78,91),(109,87),(147,92),(196,114),(232,123),(256,120),(285,101),(279,118),(269,125),(292,124),(275,135),(249,133),(228,132),(181,144),(142,150),(100,146),(69,130)]
            card(im,shape,"83a6a3","ddd1a8",drop=(2,3))
            poly(im,[shape[0],(96,119),(159,131),(228,130),shape[13],shape[14],shape[15],shape[16],shape[17]],"c4cbb4")
            for i in range(7):
                x=67+8*i;stroke(im,[(x,116+i),(x+9,132+i*.8),(x+25,139+i*.8)],"8ba6a0",1)
            card(im,[(139,127),(165,131),(184,155),(170,154),(147,141)],"759a9c")
            ellipse(im,85,111,2.4,2.4,roof)
        else:
            carp(im,92,102,154,.16,("ae5547","883f48","f6ca86"))
            carp(im,152,145,95,.12,("537c81","455f70","ebce9e"))
    elif tile==9:
        if page==0:
            # Moon bridge with a cut-out arch between two lantern finials.
            bridge_arch(im,180,254,106,47,mid,trim)
            for x in (84,274):
                stroke(im,[(x,248),(x,171)],roof,3)
                card(im,[(x,160),(x+10,165),(x+10,178),(x,184),(x-10,178),(x-10,165)],wall)
        elif page==1:
            stroke(im,[(170,282),(172,125)],roof,3)
            ellipse(im,173,153,47,47,mid)
            line=[(173+(t+1)*2.65*cos(t),153+(t+1)*2.65*sin(t)) for t in np.linspace(0,4.7*pi,100)]
            stroke(im,line,trim,3)
            card(im,[(145,281),(158,274),(177,271),(195,280)],mid)
        else:
            stroke(im,[(174,280),(175,174)],roof,3)
            for k in range(12):
                a=(201+k*11.7)*pi/180;b=a+.205
                shape=[(175,184),(175+95*cos(a),184+95*sin(a)),(175+95*cos(b),184+95*sin(b))]
                poly(im,shape,wall if k%2 else trim);stroke(im,[shape[0],shape[1]],mid,.8)
            card(im,[(153,280),(166,272),(183,272),(194,281)],mid)
    elif tile==11:
        # Foreground botanical scraps share a small glue tab; varying heights and
        # separate overlapping leaf faces make the silhouettes legible at scale.
        for i in range(16):
            x=132+rng.uniform(-24,74); y=258+rng.uniform(-4,3)
            h=rng.uniform(23,75);lean=rng.uniform(-41,37)
            stem=[(x,y),(x+lean*.24,y-h*.54),(x+lean,y-h)]
            stroke(im,stem,dark,2)
            tip=stem[-1];w=rng.uniform(3,9)
            shape=[(tip[0]-w,tip[1]-2),(tip[0]+2,tip[1]-13),(tip[0]+w,tip[1]-2),(tip[0],tip[1]+7)]
            col=mix(lit,trim,rng.random()) if page!=1 else mix(mid,trim,rng.random())
            poly(im,shape,col)
            poly(im,[shape[0],shape[1],shape[3]],mix(col,wall,.50))
            poly(im,[stem[0],(x+lean*.24-12,y-h*.4-8),stem[1]],mid)
        card(im,[(104,260),(141,251),(194,254),(223,262)],dark,trim)
    else:
        raise ValueError(tile)
    b=im.getbbox()
    tight=im.crop(b)
    form=tight.resize((304,304),Image.Resampling.LANCZOS)
    # Print fibre only on painted card, leaving the silhouette transparent.
    data=np.array(form);rng2=np.random.default_rng(53+tile)
    texture=rng2.normal(0,1.8,(304,304,1))
    data[:,:,:3]=np.uint8(np.clip(data[:,:,:3]+texture,0,255))
    return Image.fromarray(data)


if __name__=="__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for idx,name in enumerate(("lantern","tide","bells")):
        atlas=Image.new("RGBA",(1280,1280))
        for tile in range(12):
            atlas.paste(standing_piece(idx,tile),((tile%4)*320+8,(tile//4)*320+8))
        atlas.save(OUT/f"folio_{name}.png",optimize=True)

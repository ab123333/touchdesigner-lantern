// Positions use the original drawing's coordinate system, positive Y down.
uniform vec4 uHero; // position, facing, stride
uniform vec4 uView; // centre, zoom, elapsed
uniform vec4 uLand; // proximity, finds, clear flags, speed
uniform vec4 uGame; // gauge, celebration, fishing, rotor
out vec4 fragColor;
const vec2 size=vec2(1672,941);
const vec3 ink=vec3(.135,.079,.055), paper=vec3(1.,.927,.715), red=vec3(.854,.182,.082), gold=vec3(1.,.715,.14);
vec3 col;
float t,aa;
int nearID;
float fill(float d){return 1.-smoothstep(-aa,aa,d);}
float box(vec2 p,vec2 b){vec2 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,q.y),0.);}
float lineD(vec2 p,vec2 a,vec2 b){vec2 v=b-a;return length(p-a-v*clamp(dot(p-a,v)/dot(v,v),0.,1.));}
float oval(vec2 p,vec2 r){return (length(p/r)-1.)*min(r.x,r.y);}
float on(int i){return nearID==i?1.:0.;}
bool found(int i){return (int(uLand.y+.5)&(1<<i))!=0;}
void put(float d,vec3 c){col=mix(col,c,fill(d));}
void stroke(float d,vec3 c,float w){put(d-w,ink);put(d,c);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 sampleArt(vec2 p){return texture(sTD2DInputs[0],clamp(vec2(p.x/size.x,1.-p.y/size.y),vec2(.001),vec2(.999))).rgb;}
float title(vec2 p,int i){
    if(any(greaterThan(abs(p),vec2(152,31))))return 0.;
    vec2 q=(p+vec2(820,32+64*i))/vec2(1024,5120);
    return texture(sTD2DInputs[1],vec2(q.x,1.-q.y)).r;
}
// Chisel-cut sail panels, masonry and rounded eaves follow the painted silhouette.
// The source illustration has diagonal blades baked in. Only replace their local
// backdrop, using the colour and paper fibres of the meadow to the left.
const vec3 chestnut=vec3(.46,.181,.104),copper=vec3(.875,.49,.17);
const vec3 ivory=vec3(1.,.934,.76),garnet=vec3(.616,.122,.081);
bool islandClear(int i){return (int(uLand.z+.5)&(1<<i))!=0;}
float fibres(vec2 w){
    vec2 uv=vec2(483,434)+abs(mod(w,128.)-64.);
    return (sampleArt(uv).g-.73)*.81;
}
void sails(vec2 p){
    vec2 q=p-vec2(336,706);
    if(abs(q.x)>126.||abs(q.y)>111.)return;
    vec2 diag=rot(.7854)*q;
    float cover=max(min(abs(diag.x),abs(diag.y))-19.,box(q,vec2(69,69)));
    cover=min(cover,box(q-vec2(-16,42),vec2(65,57)));
    cover=min(cover,box(q-vec2(-64,92),vec2(51,11)));
    if(cover<7.){
        vec3 lawn=sampleArt(vec2(218.+q.x*.38,727.+q.y*.50));
        col=mix(col,lawn,1.-smoothstep(0.,7.,cover));
    }
    // A hand-inked contour and a slightly displaced wash.
    float tooth=fibres(p);
    q+=.30*sin(q.yx*.25)+3.*tooth;
    col*=1.-.19*fill(oval(q-vec2(-16,95),vec2(64,6)));
    col*=1.-.10*fill(oval(q-vec2(-22,96),vec2(39,4)));
    vec2 m=q+vec2(12,0);
    float wall=max(abs(m.x)-40.-.124*(m.y-32.),max(14.-m.y,m.y-96.));
    vec3 stucco=mix(vec3(.93,.70,.42),vec3(1.,.875,.61),smoothstep(-47.,24.,m.x));
    stroke(wall,stucco,2.6);
    if(wall<0.){
        if(m.x< -23.+.06*m.y || m.y<39.)col*=vec3(.90,.82,.77);
        float row=floor(m.y/10.);
        vec2 tile=vec2(mod(m.x+6.*row,16.)-8.,mod(m.y,10.)-5.);
        if(m.x< -25.+6.*sin(row*11.) || (m.x>29. && row==7.))
            col=mix(col,chestnut,.54*fill(abs(box(tile,vec2(7.,4.)))-.58));
    }
    vec2 door=m-vec2(10,83);
    float arch=length(vec2(door.x,min(door.y,0.)))-8.;
    arch=max(arch,door.y-12.);
    stroke(arch-2.,copper,1.8);
    stroke(arch,chestnut,1.2);
    if(arch<0.)put(abs(abs(door.x)-3.)-.55,vec3(.325,.11,.058));
    put(length(door-vec2(4,1))-1.9,gold);
    // The mill smiles as the traveller approaches, then keeps smiling.
    vec2 f=m-vec2(4,54);
    float eager=max(on(3),found(0)?1.:0.);
    f.y+=eager*2.*sin(t*4.);
    for(int i=-1;i<=1;i+=2){
        vec2 e=f-vec2(i*14,-3);
        if(eager>.5)put(max(abs(length(e)-5.)-1.9,e.y),ink);
        else {
            float blink=smoothstep(.970,.999,sin(1.51*t));
            e.y*=1.+4.*blink;
            put(oval(e,vec2(3.7,5.5)),ink);
            put(length(e-vec2(1.3,-2.))-1.25,ivory);
        }
        col=mix(col,red,.45*fill(oval(e-vec2(2*i,8),vec2(6,3))));
    }
    put(max(abs(length(f-vec2(0,-1))-8.)-1.7,-f.y),ink);
    vec2 r=m-vec2(3,28);
    float roof=max(abs(r.x)*.84-r.y-47.,r.y-5.+.0015*r.x*r.x);
    stroke(roof,mix(garnet,red,smoothstep(-21.,29.,r.x)),2.5);
    if(roof<0.){
        float shingle=mod(r.y+.002*r.x*r.x,9.);
        col=mix(col,chestnut,.77*fill(min(shingle-.2,
                   abs(mod(r.x-floor(r.y*.111)*8.,16.)-8.)-.58)));
    }
    stroke(max(abs(r.y-4.+.0015*r.x*r.x)-2.,abs(r.x)-57.),copper,1.7);
    // Fold all four arms into the same sector without reversing the rake.
    vec2 blade=rot(-uGame.w)*q;
    if(blade.y<0.)blade=-blade;
    if(abs(blade.x)>blade.y)blade=vec2(-blade.y*sign(blade.x),abs(blade.x));
    vec2 b=blade;
    b.x+=.035*b.y;
    float wing=max(abs(b.x)-(1.+.165*b.y),max(16.-b.y,b.y-76.));
    col*=1.-.22*fill(wing-3.);
    stroke(wing,copper,2.6);
    if(wing<0.){
        float inset=max(abs(b.x)-(.165*b.y-1.),abs(b.y-46.)-27.);
        put(inset,mix(ivory,vec3(.98,.75,.48),.43+.37*sin(.095*b.y)));
        put(abs(mod(b.y+2.,14.)-7.)-.79,chestnut);
        if(b.y>69.)put(inset,garnet);
    }
    stroke(lineD(b,vec2(0),vec2(0,16))-2.5,chestnut,2.);
    stroke(length(q)-10.,garnet,2.4);
    stroke(length(q)-6.,gold,1.);
    put(length(q+vec2(1.5,2.))-2.2,ivory);
    if(wall<2.8 || roof<3. || wing<2.8)col*=1.+tooth;
}
void ripple(vec2 q,float radius){
    float a=fract(t*.70);
    col=mix(col,paper,fill(abs(length(q*vec2(1.,2.))-radius*(.3+a))-1.55)*(1.-a)*.87);
}
// Only draw reflected strokes on painted water. Sample the colour just up the
// beach, so the wave travels along each irregular cut-out, even beside the pier.
float seaTint(vec3 c){return smoothstep(.009,.095,c.g-c.r);}
void islandWater(vec2 w){
    if(w.y<773. && w.x>184. && w.x<1495.)return;
    // The teal leaded panes by the left entrance are the same hue as the surf.
    // Exclude the building footprint before classifying shoreline pixels.
    if(w.x>63. && w.x<=184. && w.y>304. && w.y<552.)return;
    if(seaTint(col)<.1)return;
    vec2 shore=vec2(w.x<836.?1.:-1.,0.);
    float coast=smoothstep(0.,250.,min(w.x,1672.-w.x));
    vec2 inward=normalize(mix(shore,vec2(0,-1),coast));
    float u=w.x+w.y*.74;
    float wave=sin(2.1*t+.053*u)+.74*cos(1.2*t-.094*u);
    float depth=12.+3.75*wave;
    float bank=1.-seaTint(sampleArt(w+inward*depth));
    float foam=seaTint(sampleArt(w+inward*(depth-3.2)))*bank;
    col=mix(col,vec3(.75,.94,.82),bank*.27);
    col=mix(col,ivory,foam*(.41+.19*cos(.19*u+t)));
    vec2 block=floor(w/vec2(83,23));
    float key=dot(block,vec2(31.58,5.83));
    vec2 d=mod(w,vec2(83,23))-vec2(42.+14.*sin(key+t*.8),12.+4.*cos(key));
    d.y+=1.7*cos(.084*d.x+t*.82);
    float crest=.5+.5*sin(key+1.65*t);
    col=mix(col,ivory,crest*.56*fill(oval(d,vec2(5.+15.*crest,1.45))));
}
// A little folded paper skiff sails out when the first catch is landed.
void rewardSkiff(vec2 w){
    if(!found(1) || w.y<820.)return;
    vec2 q=w-vec2(393.+60.*sin(.73*t),914.+4.*sin(2.8*t));
    if(any(greaterThan(abs(q),vec2(78,68))))return;
    col*=1.-.25*fill(oval(q-vec2(0,7),vec2(37,5)));
    col=mix(col,ivory,.84*fill(abs(oval(q-vec2(0,5),vec2(45.+4.*cos(t*3.),9)))-1.15));
    q=rot(.091*cos(2.8*t))*q;
    stroke(lineD(q,vec2(1,-8),vec2(1,-49))-1.2,copper,1.45);
    vec2 d=q+vec2(0,46);
    d.y+=sin(6.*t+.13*d.x);
    stroke(max(abs(d.y-3.)-6.-.16*d.x,max(d.x+1.,-d.x-21.)),red,1.4);
    stroke(max(abs(q.x)-.90*(q.y+42.),q.y+8.),ivory,1.65);
    put(max(max(abs(q.x)-.85*(q.y+42.),q.y+8.),q.x),vec3(.91,.6,.30));
    float hull=max(abs(q.x)+.89*q.y-24.,abs(q.y+4.)-11.);
    stroke(hull,ivory,2.);
    if(hull<0.){
        put(q.y+3.-.31*q.x,copper);
        put(q.y+3.+.31*q.x,vec3(.97,.79,.51));
        put(abs(q.y+3.+.31*q.x)-.72,chestnut);
    }
}
void islandPond(vec2 w){
    vec2 q=w-vec2(832,485);
    if(any(greaterThan(abs(q),vec2(205,89))))return;
    float wash=seaTint(col);
    col=mix(col,vec3(.16,.44,.43),.31*wash*(1.-smoothstep(-71.,75.,q.y)));
    float flow=1.65*t;
    for(int i=0;i<2;i++){
        vec2 pad=w-(i==0?vec2(774,509):vec2(902,460));
        pad.y+=sin(t*2.5+float(i))*(2.+4.*on(8));
        float breath=sin(flow+float(i));
        float ring=abs(oval(pad,vec2(41.+4.*breath,18.+3.*breath)))-1.;
        col=mix(col,ivory,.63*fill(ring)*wash);
        if(i==1 && !found(5))continue;
        if(any(greaterThan(abs(pad),vec2(36,40))))continue;
        float bloom=found(5)?1.:(.59+.41*on(8));
        vec2 v=pad+vec2(0,3);
        v=rot(.088*breath)*v;
        v/=bloom;
        col*=1.-.31*fill(oval(v,vec2(19,5)));
        for(int j=-1;j<2;j++){
            vec2 l=rot(-float(j)*(.99+.061*breath))*v;
            float petal=oval(l+vec2(0,10),vec2(7.6,13.))+.21*abs(l.x);
            stroke(petal,mix(vec3(.98,.47,.43),ivory,clamp(-l.y*.04,0.,1.)),1.45);
        }
        stroke(oval(v+vec2(0,2),vec2(8,4)),gold,1.35);
        put(length(v+vec2(2,3))-1.7,ivory);
    }
    if(on(8)<.5 && !found(5))return;
    ripple(w-vec2(832,488),67.);
    vec2 fish=w-vec2(840.+119.*sin(flow),482.+48.*cos(flow));
    fish=rot(atan(.40*sin(flow),cos(flow)))*fish;
    float fin=.40*sin(9.*t);
    vec2 tail=rot(fin)*(fish+vec2(14,0));
    stroke(max(abs(tail.y)+.65*tail.x,max(tail.x,-tail.x-15.)),copper,1.6);
    stroke(oval(fish,vec2(18,8)),red,1.65);
    put(oval(fish-vec2(4,0),vec2(5,7)),paper);
    put(oval(fish+vec2(10,0),vec2(2,4)),gold);
    put(length(fish-vec2(11,-2))-1.9,ink);
    put(length(fish-vec2(11,2))-1.9,ink);
}
// A pair of paper sparrows pecks and hops under each garland. Use a continuous
// distance response so walking back from the pond lets them settle gently.
void sparrow(vec2 w,vec2 nest,float seed,float face,vec3 cap,float scale){
    vec2 delta=nest-uHero.xy;
    float lift=1.-smoothstep(35.,165.+12.*sin(seed),length(delta));
    float phase=4.*t+seed;
    float hop=pow(max(sin(phase),0.),3.);
    nest.x+=12.*sin(.31*phase)+lift*(delta.x*.30-face*48.);
    vec2 v=(w-nest)/scale;
    float drop=lift*(89.+8.*sin(phase*2.));
    if(abs(v.x)>49.||v.y>13.||v.y< -drop-59.)return;
    col*=1.-(.28-.17*lift)*fill(oval(v,vec2(18,4)));
    v.y+=drop+hop*6.;
    v.x*=face;
    vec2 body=rot(-.19*hop)*v;
    for(int k=-1;k<2;k+=2){
        vec2 leg=v-vec2(float(k)*6.,0);
        put(lineD(leg,vec2(-1,-10),vec2(0,-1))-1.45,ink);
        put(lineD(leg,vec2(0,-1),vec2(4,-1))-1.5,ink);
    }
    float peck=pow(max(cos(phase*1.75),0.),5.)*(1.-lift);
    vec2 tail=rot(-.34+.23*hop)*(body+vec2(23,16));
    stroke(oval(tail,vec2(11,4)),cap,1.8);
    stroke(oval(body+vec2(2,17),vec2(17,13)),ivory,1.8);
    vec2 head=rot(.76*peck)*(body-vec2(9.+5.*peck,-26.+11.*peck));
    float bill=max(abs(head.y-2.)+.45*head.x-9.,9.-head.x);
    stroke(bill,gold,1.6);
    float dome=length(head)-12.;
    stroke(dome,ivory,1.9);
    if(dome<0.){
        put(head.y+3.+head.x*.33,cap);
        put(oval(head+vec2(4,-4),vec2(4,2.8)),vec3(.96,.48,.30));
    }
    put(length(head-vec2(4,0))-2.65,ink);
    put(length(head-vec2(4.5,-.85))-.93,ivory);
    vec2 wing=rot(-.22-1.17*lift*sin(t*22.+seed))*(body+vec2(3,19));
    wing.x+=9.;
    stroke(oval(wing,vec2(12,7)),cap,1.55);
    put(lineD(wing,vec2(-7,-1),vec2(0,2))-1.,ivory);
}
void islandGarland(vec2 w,int side){
    vec2 center=vec2(side==0?534:1130,423);
    vec2 q=w-center;
    if(abs(q.x)>187. || q.y< -101. || q.y>146.)return;
    if(abs(q.x)<106. && q.y<12.){
        float u=q.x/82.;
        float sag=22.+2.*sin(2.7*t+center.x);
        vec2 post=vec2(abs(q.x)-82.,q.y);
        col*=1.-.22*fill(oval(post,vec2(13,3.7)));
        stroke(lineD(post,vec2(0,-67),vec2(0,-2))-2.,copper,1.66);
        stroke(length(post+vec2(0,69))-4.,gold,1.7);
        float rope=q.y+64.-(1.-u*u)*sag;
        put(max(abs(rope)-1.18,abs(q.x)-82.),ink);
        for(int k=0;k<5;k++){
            float x=float(k-2)*30.;
            vec2 d=q-vec2(x,-64.+(1.-x*x/(82.*82.))*sag);
            if(abs(d.x)>31. || abs(d.y)>46.)continue;
            float phase=2.61*t+float(k)*1.063+float(side);
            float close=1.-smoothstep(21.,119.,length(uHero.xy-(center+vec2(x,0.))));
            // The two middle lanterns belong to the attic, the others to the
            // nearest chapter. Their light otherwise follows the traveller.
            float lit=max(close,islandClear(k==2?1:2*side)?1.:0.);
            float heat=lit*(.83+.16*sin(phase));
            d=rot((.099+.15*close)*sin(phase))*d;
            d.y-=13.;
            vec3 dye=k%2==0?garnet:copper;
            col+=vec3(.26,.145,.043)*heat*exp(-dot(d,d)*.00195);
            put(lineD(d,vec2(0,-13),vec2(0,19))-1.,ink);
            put(lineD(d,vec2(0,14),vec2(0,18))-1.7,dye);
            stroke(oval(d,vec2(8,10)),mix(dye,gold,heat),1.65);
            put(oval(d,vec2(4,8)),mix(mix(dye,ivory,.17),ivory,heat));
            put(box(vec2(d.x,abs(d.y)-10.),vec2(5,1.6)),ink);
            col+=vec3(.31,.168,.056)*heat*exp(-dot(d,d)*.007);
        }
    }
    vec3 dye=side==0?garnet:vec3(.075,.389,.35);
    sparrow(w,center+vec2(-33,76),float(side)*3.14,1.,dye,1.02);
    sparrow(w,center+vec2(31,103),float(side)*2.+1.61,-1.,dye,.84);
}
void stage(vec2 w){
    // Architecture is fixed in island space. Only separate moving parts cast light.
    col=sampleArt(w);
    if(on(0)>.5){
        vec2 q=w-vec2(191.,415.);
        col+=vec3(.19,.10,.028)*exp(-dot(q,q)*.00016);
        for(int i=0;i<4;i++){
            float j=float(i),v=fract(t*.59+j*.23);
            vec2 d=q-vec2(33.*sin(j*6.8+t),20.-114.*v);
            put(abs(d.x)+.68*abs(d.y)-5.*sin(3.14159*v),paper);
        }
    }
    if(on(1)>.5){
        vec2 q=w-vec2(838.,212.);
        float r=fract(.88*t);
        col+=vec3(.22,.12,.01)*exp(-dot(q,q)*.00066);
        col=mix(col,gold,.86*fill(abs(length(q)-19.-31.*r)-1.45)*(1.-r));
    }
    islandWater(w);
    rewardSkiff(w);
    islandPond(w);
    sails(w);
    islandGarland(w,0);
    islandGarland(w,1);
    for(int i=0;i<2;i++){
        vec2 d=w-vec2(1407+117*i,412);
        col+=vec3(.17,.085,.008)*exp(-dot(d,d)*.00042)*(.5+.25*sin(t*4.+float(i))+on(2));
    }
    for(int i=0;i<3;i++){
        vec2 center=i==0?vec2(1375,713):i==1?vec2(224,79):vec2(1456,93);
        vec2 q=w-center;
        if(abs(q.x)>176.||abs(q.y)>125.)continue;
        float f=on(5+i);
        if(f>.5||found(i+2)){
            for(int k=0;k<9;k++){
                float j=float(k),z=fract(.37*t+.242*j);
                vec2 v=q-vec2(83.*sin(j*3.7)+z*47.+9.*sin(t*3.+j),z*117.-38.);
                vec3 dye=i==0?vec3(1.,.70,.67):i==1?gold:red;
                stroke(oval(rot(t+j)*v,vec2(3.5,6.)*max(.001,sin(3.14*z))),dye,.9);
            }
        }
    }
    // The three tree interactions have different silhouettes and timing.
    if(found(2) || on(5)>.5){
        float opening=found(2)?1.:uGame.x;
        if(opening>.02 && length(w-vec2(1360,714))<131.){
            for(int j=0;j<7;j++){
                vec2 center=vec2(1367.+(float(j)-3.)*24.,708.+18.*cos(float(j)*4.));
                vec2 d=w-center;
                float bloom=opening*(9.+1.2*sin(t*3.+float(j)));
                float b=length(d)-bloom*(1.+.24*cos(atan(d.y,d.x)*5.));
                stroke(b,vec3(1.,.90,.83),1.3);
                put(length(d)-bloom*.34,red);
            }
        }
    }
    if(uGame.y>.0 && (on(6)>.5||on(7)>.5)){
        float k=1.-uGame.y/1.45;
        vec2 q=w-uHero.xy;
        if(nearID==6){
            vec2 r=rot(sin(7.*k))*(q+vec2(41.*sin(k*6.),185.-61.*k));
            stroke(oval(r,vec2(12,21)),gold,2.);
            put(lineD(r,vec2(0,-19),vec2(0,27))-1.3,ink);
        }else{
            for(int j=0;j<3;j++){
                vec2 r=q+vec2(46.*sin(k*5.+float(j)*2.),82.+k*110.+float(j*17));
                stroke(oval(r,vec2(8,5)),red,1.7);
                put(lineD(r,vec2(7.,0.),vec2(7.,-20.))-2.1,ink);
                put(lineD(r,vec2(7.,-20.),vec2(15.,-15.))-2.1,ink);
            }
        }
    }
    // Fishing line and bobber stay attached to the player's casting pose.
    ripple(w-vec2(876,864),31.);
    if(on(4)>.5 && uGame.z>.5){
        float flick=sin(3.14159*smoothstep(0.,.20,uGame.x));
        vec2 hand=uHero.xy+vec2(21.+7.*flick,-34.-18.*flick),pole=hand+vec2(62.-51.*flick,-56.-22.*flick);
        vec2 lure=vec2(945,865.+sin(9.*t)*(uGame.x>=1.?11.:3.));
        stroke(lineD(w,hand,pole)-2.,gold,1.6);
        put(lineD(w,pole,lure)-1.,ink);
        ripple(w-lure,25.);
        stroke(length(w-lure)-7.,red,2.);
        put(length(w-lure-vec2(0,-4))-3.7,paper);
    }
}
void traveller(vec2 point){
    vec2 q=point-uHero.xy;
    col*=1.-.33*fill(oval(q,vec2(30,8)));
    vec2 uv=(q*2.+vec2(240,314))/vec2(480,360);
    if(any(greaterThan(abs(uv-.5),vec2(.5))))return;
    vec2 d=.46*aa/vec2(480,360);
    vec2 st=vec2(uv.x,1.-uv.y);
    vec4 rider=.25*(texture(sTD2DInputs[2],st+d)+texture(sTD2DInputs[2],st-d)
                    +texture(sTD2DInputs[2],st+vec2(d.x,-d.y))+texture(sTD2DInputs[2],st+vec2(-d.x,d.y)));
    col=col*(1.-rider.a)+rider.rgb;
}
// The cloth banners share the book's vermilion tabs and gold corners. Fold
// away where the player walks, so the overview never hides a moving character.
void islandBanner(vec2 d,int i){
    if(any(greaterThan(abs(d),vec2(104,33))))return;
    bool passed=islandClear(i);
    d.y-=.00070*d.x*d.x-1.;
    float x=abs(d.x);
    vec2 e=vec2(x-76.,d.y-7.);
    float flap=max(abs(e.y)-14.,max(e.x-11.-.52*abs(e.y),-e.x-17.));
    stroke(flap,garnet,2.);
    if(flap<0.)put(abs(abs(e.y)-10.5)-.74,copper);
    put(max(max(55.-x,x-69.),max(5.-d.y,d.y-21.)),chestnut);
    float face=box(d,vec2(65,16))-2.;
    col*=1.-.25*fill(box(d-vec2(0,3.5),vec2(66,16))-2.);
    vec3 silk=mix(ivory,vec3(.935,.737,.427),.74*smoothstep(5.,21.,d.y));
    stroke(face,passed?garnet:silk,2.6);
    put(abs(face+2.8)-.70,passed?gold:copper);
    stroke(length(vec2(x-58.,d.y))-2.25,gold,1.2);
    col=mix(col,passed?ivory:ink,title(d*1.21,i));
}
void islandStamps(vec2 a,int j){
    if(any(greaterThan(abs(a),vec2(93,28))))return;
    float d=box(a,vec2(68,10))-10.;
    col*=1.-.26*fill(box(a-vec2(0,4),vec2(69,10))-10.);
    stroke(d,mix(vec3(.30,.143,.102),ink,smoothstep(-20.,23.,a.y)),2.);
    put(abs(d+2.1)-.83,vec3(.974,.768,.40));
    col=mix(col,ivory,title(a+vec2(46,0),4+j));
    for(int k=0;k<3;k++){
        bool earned=found(3*j+k);
        vec2 v=a-vec2(k*27+3,0);
        float medal=length(v)-9.;
        put(medal-1.5,earned?gold:vec3(.678,.439,.247));
        put(medal,earned?garnet:vec3(.237,.126,.101));
        if(earned){
            float petal=length(v)-5.2-1.36*cos(5.*atan(v.y,v.x+.0001)+1.57);
            put(petal,gold);
            put(length(v)-2.,ivory);
        }else put(abs(v.x)+abs(v.y)-3.15,copper);
    }
}
void islandLegend(vec2 s){
    float opacity=1.-smoothstep(.06,.33,uView.z);
    vec2 hero=vec2(640,360)+(uHero.xy-vec2(0,46)-uView.xy)/aa;
    for(int j=0;j<2;j++){
        vec2 at=vec2(j==0?425:855,38);
        vec3 prev=col;
        islandStamps(s-at,j);
        col=mix(prev,col,opacity*smoothstep(19.,49.,box(hero-at,vec2(77,24))));
    }
    for(int i=0;i<3;i++){
        vec2 anchor=i==0?vec2(231,203):i==1?vec2(837,343):vec2(1458,196);
        vec2 at=vec2(640,360)+(anchor-uView.xy)/aa;
        vec2 d=s-at;
        vec3 prev=col;
        islandBanner(d,i);
        col=mix(prev,col,opacity*smoothstep(19.,49.,box(hero-at,vec2(87,24))));
    }
}
void main(){
    t=uView.w; nearID=int(round(uLand.x));
    vec2 s=vec2(vUV.x,1.-vUV.y)*vec2(1280,720);
    aa=(1672.-530.*uView.z)/1280.;
    vec2 w=uView.xy+(s-vec2(640,360))*aa;
    stage(w);
    for(int i=0;i<3;i++){
        vec2 root=i==0?vec2(361,483):i==1?vec2(1008,286):vec2(1323,505);
        if(islandClear(i)){
            vec2 f=w-root;
            stroke(lineD(f,vec2(0,0),vec2(0,-81))-2.,paper,1.5);
            f.y+=75.+3.*sin(t*5.+f.x*.11);
            stroke(max(abs(f.y-11.)-12.+f.x*.20,max(-f.x,f.x-35.)),red,1.5);
            put(length(f-vec2(10,11))-4.,paper);
        }
    }
    if(on(4)>.5 && uGame.y>0. && found(1)){
        float jump=sin(uGame.y*2.1666);
        vec2 d=rot(-.64)*(w-vec2(945.-72.*jump,863.-142.*jump));
        stroke(oval(d,vec2(12,23)),gold,2.);
        stroke(max(abs(d.x)-.72*(d.y-16.),max(16.-d.y,d.y-34.)),red,1.6);
        put(length(d+vec2(0,13))-4.,ink);
    }
    if(uGame.y>0.){
        float k=1.-uGame.y/1.45;
        vec2 q=w-uHero.xy;
        for(int i=0;i<19;i++){
            float j=float(i);
            vec2 d=q-vec2(sin(j*7.)*(.31+k)*(70.+mod(j,4.)*37.),-112.-k*(140.+cos(j*3.)*124.)+224.*k*k);
            stroke(box(rot(j+t*7.)*d,vec2(4,8)*(1.-k)),i%2==0?red:gold,1.-k);
        }
    }
    fairStalls(w);
    traveller(w);
    if(uView.z<.33)islandLegend(s);
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

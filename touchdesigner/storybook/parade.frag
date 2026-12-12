uniform vec4 uHandle; // visual cart offset, winding door progress, knot progress, reserved
float chapterLabel(vec2 q, float y, vec2 size) {
    if(any(lessThan(q,vec2(0))) || any(greaterThanEqual(q,size)))return 0.;
    return texture(sTD2DInputs[3],vec2(q.x/768.,1.-(q.y+y)/512.)).r;
}
uniform vec4 uCat;       // x, y, facing, crouch
uniform vec4 uRoute;     // cart, phase, latch, help row
uniform vec4 uFox;       // action phase, locked direction, action progress, lean
uniform vec4 uLight;     // patrol aim, spotlight center, watch meter, covered
uniform vec4 uReadout;   // camera state, object cue, time, setback
uniform vec4 uEnd;       // fade, ground level under the cat
uniform vec4 uWalk;      // stride phase, ground movement weight, airborne, vertical velocity
uniform vec4 uHand;      // pinch held, signed drag distance, trigger consumed
out vec4 fragColor;

const vec2 canvas=vec2(1280.,640.);
const vec3 paper=vec3(.98,.85,.66);
const vec3 amber=vec3(.98,.67,.35);
const vec3 ink=vec3(.065,.056,.078);
vec2 p;
vec3 color;

vec2 spin(vec2 q,float a){
    float c=cos(a),s=sin(a);
    return vec2(c*q.x-s*q.y,s*q.x+c*q.y);
}

void mixInk(vec3 rgb,float alpha){color=mix(color,rgb,clamp(alpha,0.,1.));}
float line(vec2 q,vec2 a,vec2 b,float width){
    vec2 v=b-a;
    float t=clamp(dot(q-a,v)/max(dot(v,v),1.),0.,1.);
    return 1.-smoothstep(width-.6,width+.6,length(q-a-v*t));
}
float halo(vec2 center,vec2 radius){
    vec2 distance=(p-center)/radius;
    return exp(-dot(distance,distance)*2.);
}

const vec3 shelter=vec3(.51,.90,.79);


// A fully drawn proscenium. All positions below are in the simulation's
// own stage coordinates. Only the traveller and typography come from TOPs.
const vec3 black=vec3(.080,.058,.088),rust=vec3(.60,.133,.109);
const vec3 gold=vec3(1.,.724,.294),ochre=vec3(.78,.40,.158),wine=vec3(.302,.091,.107);
const vec3 celadon=vec3(.145,.478,.462),jade=vec3(.049,.244,.261);
const vec3 ivory=vec3(1.,.937,.758),cinnabar=vec3(.922,.268,.145);
float clockTime;
float localScale=1.;
float aa(float d){return 1.-smoothstep(-.78,.78,d*localScale);}
float rect(vec2 q,vec2 s){
    vec2 v=abs(q)-s;
    return min(0.,max(v.x,v.y))+length(max(v,0.));
}
float oval(vec2 q,vec2 s){return (length(q/s)-1.)*min(s.x,s.y);}
float seg(vec2 q,vec2 a,vec2 b){
    vec2 v=b-a;
    return length(q-a-v*clamp(dot(q-a,v)/max(.001,dot(v,v)),0.,1.));
}
float hash12(vec2 v){return fract(52.982*fract(dot(v,vec2(.06711,.005837))));}
void put(float d,vec3 c){mixInk(c,aa(d));}
void stroke(float d,vec3 c,float weight){put(d-weight,black);put(d,c);}
void nail(vec2 q,float r){
    stroke(length(q)-r,ochre,max(1.,r*.21));
    put(length(q+vec2(.18,.27)*r)-r*.63,gold);
    put(length(q+vec2(.3,.4)*r)-r*.26,ivory);
}
void lightDot(vec2 q,float a){
    float d=dot(abs(q),vec2(1.,.74))+abs(q.x*q.y)*.54;
    put(d-a,ivory);
}
// Brass-fitted beams, with a bevel and a darker ink pass below the lip.
void timber(vec2 q,vec2 s,vec3 c){
    float d=rect(q,s);
    if(d>3.)return;
    stroke(d,c,2.35);
    if(d>0.)return;
    put(s.y-3.-q.y,c*.60);
    put(abs(q.y+s.y-2.)-1.,mix(c,amber,.53));
    if(s.y>9.){
        float grain=sin(q.y*1.33+1.27*cos(.07*q.x)+.51*sin(q.x*.21));
        mixInk(black,.11*smoothstep(.57,1.,grain));
    }
}
void silkLamp(vec2 q,float size,float warmth){
    if(any(greaterThan(abs(q),vec2(3.,3.6)*size)))return;
    color+=vec3(.52,.21,.025)*warmth*exp(-dot(q,q)/(size*size*2.));
    q*=17./size;
    stroke(rect(q,vec2(8,22))-1.,wine,1.8);
    float lantern=oval(q,vec2(17,21));
    vec3 core=mix(cinnabar,ivory,warmth*.85);
    stroke(lantern,mix(cinnabar,core,1.-smoothstep(-14.,2.,lantern)),1.8);
    if(lantern<0.){
        float rib=abs(mod(q.y*(1.+.0005*q.x*q.x),5.)-2.5);
        mixInk(wine,.29*aa(rib-.48));
        put(oval(q+vec2(10,6),vec2(1.3,5)),ivory);
    }
    put(rect(vec2(q.x,abs(q.y)-20.),vec2(9,1.1)),gold);
    color+=vec3(.47,.17,.02)*warmth*exp(-dot(q,q)*.003);
}
// Tiled roofs taper into hooked eaves, repeated in receding layers of fog.
void roof(vec2 q,float w,float h,vec3 body,vec3 edge){
    float u=abs(q.x)/w;
    if(u>1.12||q.y>h+10.||q.y< -11.)return;
    float rising=u*(1.-u)*h*2.3;
    float top=.74*h*min(1.,u*2.3)+rising*.28;
    float eave=h+h*.18*(1.-u*u)-.38*h*pow(u,6.);
    float d=max(min(top,.67*eave)-q.y,q.y-eave);
    put(max(d,abs(q.x)-w),body);
    put(max(abs(q.y-eave)-1.25,abs(q.x)-w),edge);
}
void city(vec2 q,float seed,vec3 dark,vec3 trim){
    vec2 d=vec2(mod(q.x,122.)-61.,q.y);
    float j=floor(q.x/122.)+seed;
    d.y+=34.*sin(j*5.61);
    if(d.y< -115.)return;
    bool tower=mod(j,4.)<1.;
    if(tower){
        put(seg(d,vec2(0,-97),vec2(0,0))-1.,dark);
        put(length(d+vec2(0,83))-3.,dark);
        put(rect(d+vec2(0,10),vec2(29,38)),dark);
        roof(d+vec2(0,68),41.,27.,dark,trim);
        roof(d+vec2(0,38),48.,24.,dark,trim);
    }
    put(rect(d-vec2(0,100),vec2(53,87)),dark);
    roof(d,61.,25.,dark,trim);
    if(abs(d.x)<43. && d.y>32. && d.y<126.){
        vec2 window=mod(d-vec2(0,32),vec2(14,30))-vec2(7,15);
        float glint=hash12(floor((q+vec2(0,d.y))/vec2(24,140)));
        mixInk(amber,aa(rect(window,vec2(3.2,8)))*(.12+.48*glint));
    }
}
void evening(){
    float time=clockTime;
    color=mix(vec3(.044,.091,.168),vec3(.148,.419,.433),smoothstep(0.,359.,p.y));
    vec2 moon=p-vec2(840,229);
    float r=length(moon);
    color+=vec3(.34,.212,.070)*exp(-r*r*.00006);
    vec2 cell=floor(p/53.);
    float k=hash12(cell);
    vec2 star=mod(p,53.)-vec2(7.+k*36.,8.+fract(19.*k)*35.);
    if(k>.52)lightDot(star,1.6+sin(k*90.+time));
    put(r-73.,mix(ivory,gold,smoothstep(-45.,97.,moon.y)));
    // Low horizontal wisps. A second contour follows each cloud bank.
    for(int i=0;i<3;i++){
        float j=float(i);
        vec2 q=p-vec2(115.+j*362.+12.*sin(time*.27+j),213.+34.*sin(3.9*j));
        float d=min(seg(q,vec2(-91,0),vec2(86,0))-4.,seg(q,vec2(-32,-8),vec2(47,-8))-5.);
        d=min(d,seg(q,vec2(-35,9),vec2(138,9))-2.2);
        mixInk(vec3(.63,.737,.64),aa(d)*.43);
    }
    float ridge=283.+44.*sin(.009*p.x)+15.*cos(.031*p.x)+7.*sin(.048*p.x);
    put(ridge-p.y,vec3(.144,.315,.335));
    city(p-vec2(183,314),3.,vec3(.112,.233,.282),vec3(.32,.481,.449));
    city(p-vec2(47,390),0.,vec3(.077,.154,.199),vec3(.259,.37,.36));
    float haze=smoothstep(302.,565.,p.y);
    mixInk(vec3(.302,.244,.260),.84*haze);
    color+=vec3(.42,.16,.048)*haze*(.54+.46*cos(p.x*.015));
    vec2 sparks=p+vec2(11.*sin(clockTime*.47),13.*clockTime);
    float id=hash12(floor(sparks/44.));
    vec2 mote=mod(sparks,44.)-vec2(7.+id*29.,7.+fract(id*5.)*29.);
    mixInk(amber,.79*haze*aa(length(mote)-1.4)*smoothstep(.45,.93,sin(clockTime+20.*id)));
    // A drooping string of festival lights at each wing of the stage.
    float x=min(p.x,1280.-p.x);
    if(x<547. && p.y<267.){
        float sag=84.+x*.62-.00134*x*x;
        put(abs(p.y-sag)-1.48,black);
        float index=floor(x/62.);
        float u=index*62.+30.;
        if(index<5.||index==7.){
            vec2 q=spin(vec2(x-u,p.y-(84.+u*.62-.00134*u*u)),.077*sin(time*2.6+index));
            put(seg(q,vec2(0),vec2(0,30))-1.,black);
            silkLamp(q-vec2(0,32),15.,.87+.13*sin(time*2.+index));
        }
    }
    // Scalloped curtain, finished with two gilt bands and a silk fringe.
    float crest=mod(p.x+83.,166.)-83.;
    float hem=58.-.0038*crest*crest;
    if(p.y<hem+11.){
        vec3 silk=mix(wine,rust,.52+.41*cos(crest*.118));
        stroke(p.y-hem,silk,3.);
        put(abs(p.y-hem+5.)-1.3,gold);
        put(abs(p.y-hem+12.)-.75,ochre);
    }
}

// A mirrored, hand-shaped wooden mask. Almond-shaped apertures, inlaid brass
// and vermilion carving stay rigid as the head turns around the central axle.
void foxMask(vec2 z,float size,float awake){
    vec2 q=z/size;
    if(abs(q.x)>91.||q.y< -116.||q.y>90.)return;
    localScale=size;
    q.x=abs(q.x);
    vec2 ear=spin(q-vec2(45,-58),-.35);
    float tip=max(abs(ear.x)-17.-.33*ear.y,abs(ear.y)-54.);
    float cheek=oval(q+vec2(0,3),vec2(70,59));
    float jaw=max(q.x+.85*q.y-70.,q.y-69.);
    float face=min(tip,min(cheek,min(max(-q.y,jaw),oval(q-vec2(0,53),vec2(22,18)))));
    float w=min(5.,2.9/size);
    stroke(face-4.,ochre,w);
    stroke(face,mix(ivory,vec3(.83,.486,.233),smoothstep(48.,77.,q.x+.19*q.y)),w*.62);
    if(face>0.){localScale=1.;return;}
    float earInside=max(abs(ear.x)-10.-.27*ear.y,abs(ear.y)-33.);
    put(earInside,wine);
    put(max(earInside,-ear.y-11.),rust);
    put(cheek,mix(ivory,vec3(.94,.73,.50),.78*smoothstep(31.,68.,q.x+.19*q.y)));
    if(size>.5){
        put(max(abs(cheek+5.)-.70,32.-q.x),amber);
        put(max(abs(cheek+8.)-.47,49.-q.x),ochre);
    }
    float carving=abs(length((q-vec2(52,-18))*vec2(.95,1.))-27.)-4.7;
    put(max(carving,max(q.y+13.,q.x-50.)),cinnabar);
    put(q.x+abs(q.y+38.)*.39-9.,rust);
    put(q.x+abs(q.y+38.)*.59-4.,gold);
    vec2 eye=spin(q-vec2(34,0),.33);
    float lid=abs(eye.y+.0045*eye.x*eye.x)+.023*eye.x*eye.x-10.;
    put(lid-3.,rust);
    put(lid,black);
    float gaze=oval(eye-vec2(0,1),vec2(12,2.1+4.*awake));
    put(gaze,mix(ochre,gold,awake));
    put(oval(eye-vec2(0,1),vec2(1.6,6.)),black);
    put(length(eye-vec2(-4.,-1.))-1.92,ivory);
    vec2 slash=spin(q-vec2(44,23),.43);
    put(oval(slash,vec2(17,3.8)),cinnabar);
    put(oval(slash-vec2(-4,10),vec2(10,2.5)),rust);
    float smile=abs(length(q-vec2(11,40))-12.)-1.7;
    put(max(smile,41.-q.y),black);
    put(oval(q-vec2(0,40),vec2(9,5.5)),black);
    put(oval(q-vec2(1,38),vec2(4,1.3)),ochre);
    localScale=1.;
}
void gear(vec2 q,float radius,float angle,vec3 base){
    float r=length(q);
    if(r>radius*1.19+3.)return;
    float a=atan(q.y,q.x+.0001)-angle;
    float teeth=cos(16.*a);
    stroke(r-radius*(1.+.118*smoothstep(-.22,.2,teeth)),base,2.35);
    stroke(r-radius*.86,black,1.6);
    put(abs(r-radius*.93)-1.,gold);
    float spoke=abs(sin(a*4.))*r*.25;
    put(max(r-radius*.865,spoke-max(2.,radius*.084)),base);
    put(abs(r-radius*.78)-1.3,ochre);
    nail(q,radius*.255);
}
void brassLink(vec2 a,vec2 b,float width){
    vec2 axis=normalize(b-a);
    vec2 r=p-a;
    vec2 q=vec2(dot(r,axis),dot(r,vec2(-axis.y,axis.x)));
    float span=length(b-a);
    if(q.x< -width-4.||q.x>span+width+4.||abs(q.y)>width+6.)return;
    float d=seg(q,vec2(0),vec2(span,0));
    stroke(d-width,ochre,2.7);
    put(max(d-width,-q.y+.49*width),wine);
    put(max(d-width,abs(q.y+width*.68)-1.4),gold);
    float groove=seg(q,vec2(span*.19,0),vec2(span*.81,0))-width*.36;
    stroke(groove,jade,1.27);
}
vec2 lanternRig(){
    float time=clockTime;
    float reach=uLight.x;
    float alert=uFox.x==1.?smoothstep(0.,1.,uFox.z):uFox.x==2.?1.:uFox.x==3.?1.-smoothstep(0.,1.,uFox.z):0.;
    vec2 center=vec2(355.+12.*reach,256.);
    vec2 mount=center+vec2(80,83);
    // A crosshead slides between the posts. Two equal links keep the lamp
    // wrist on its driven point while the elbow traces the circle intersection.
    timber(p-vec2(361,344),vec2(112,16),wine);
    vec2 rack=p-vec2(379,344);
    if(abs(rack.x)<91.)put(rect(vec2(mod(rack.x,13.)-6.5,rack.y),vec2(3.3,7)),ochre);
    for(int i=0;i<2;i++){
        vec2 q=p-vec2(273+i*166,448);
        timber(q.yx,vec2(108,12),wine);
        timber(q-vec2(0,99),vec2(19,10),ochre);
        nail(q-vec2(0,99),5.);
        if(abs(q.x)<8. && abs(q.y)<92.)put(rect(vec2(q.x,mod(q.y,23.)-11.),vec2(5,4)),ochre);
    }
    vec2 wrist=mount+vec2(104.+12.*reach,8.+22.*uFox.w+8.*sin(time*1.8));
    vec2 gap=wrist-mount;
    vec2 elbow=.5*(wrist+mount)+normalize(vec2(gap.y,-gap.x))*sqrt(max(0.,110.*110.-.25*dot(gap,gap)));
    brassLink(mount,elbow,17.);
    brassLink(elbow,wrist,15.);
    gear(p-elbow,27.,.51*time+reach,ochre);
    gear(p-mount,40.,-.44*time,ochre);
    gear(p-(center-vec2(76,1)),36.,.32*time,rust);
    gear(p-center,92.,-.13*time,ochre);
    vec2 head=spin(p-center,-.086*reach-.065*alert);
    foxMask(head,.99,.60+.40*alert);
    for(int i=-1;i<=1;i+=2){
        vec2 d=spin(head-vec2(76*i,39),.13*sin(time*2.+float(i)));
        stroke(seg(d,vec2(0),vec2(0,33))-1.6,ochre,1.35);
        float tassel=max(abs(d.x)-6.-.13*(d.y-48.),abs(d.y-49.)-14.);
        stroke(tassel,cinnabar,1.65);
        put(rect(d-vec2(0,49),vec2(1,12)),gold);
        nail(d-vec2(0,32),6.);
    }
    vec2 ray=normalize(vec2(uLight.y,556)-wrist);
    vec2 side=vec2(ray.y,-ray.x);
    vec2 local=vec2(dot(p-wrist,side),dot(p-wrist,ray));
    if(abs(local.x)<54. && abs(local.y)<62.){
        stroke(rect(local+vec2(0,8),vec2(21,20))-6.,wine,3.);
        float shroud=max(abs(local.x)-29.-.39*local.y,abs(local.y-20.)-16.);
        stroke(shroud,jade,3.);
        put(max(shroud,abs(local.x)-17.-.28*local.y),celadon);
        stroke(rect(local-vec2(0,36),vec2(41,4))-2.,ochre,2.3);
        stroke(oval(local-vec2(0,41),vec2(31,7)),uRoute.y<4.?ivory:celadon,1.65);
        nail(local,13.);
    }
    vec2 source=wrist+ray*43.;
    if(uRoute.y<4.)color+=vec3(.66,.32,.079)*halo(source,vec2(68,65));
    return source;
}
// The contact strip uses exactly the cover intervals in Game.is_hidden().
float coverAt(float x){
    vec2 d=vec2(abs(x-uRoute.x+19.5)-66.5,abs(x-675.)-55.);
    vec2 r=vec2(abs(x-902.)-30.,abs(x-990.5)-20.5);
    return 1.-smoothstep(-.7,.7,min(min(d.x,d.y),min(r.x,r.y)));
}
float stairHeight(float x){
    return x>=1026.?516.:x>=999.?536.:560.;
}
void searchlight(vec2 source){
    if(uRoute.y>=4.)return;
    float t=uReadout.z;
    float floorY=stairHeight(p.x);
    float radius=149.+49.*uFox.w;
    float center=uLight.y;
    float strength=1.-smoothstep(radius-10.,radius+6.,abs(p.x-center));
    float h=clamp((p.y-source.y)/(556.-source.y),0.,1.);
    float edge=abs(p.x-mix(source.x,center,h))-mix(19.,radius,h);
    float fan=(1.-smoothstep(-14.,14.,edge))*smoothstep(0.,.12,h);
    float onstage=1.-smoothstep(floorY-3.,floorY+5.,p.y);
    float cover=coverAt(p.x);
    float lit=(1.-cover*.80)*strength*(1.-smoothstep(1099.,1105.,p.x));
    float bloom=exp(-abs(p.y-floorY+7.)*.054);
    float pulse=.94+.06*sin(t*6.7);
    color+=(1.-color)*vec3(1.,.61,.19)*pulse*onstage*(
        .28*fan*sqrt(h)+.46*bloom*lit+.067*fan*(1.-smoothstep(0.,6.,abs(edge))));
    // Highlight particles in the moving beam without generating per-frame noise.
    vec2 v=p+vec2(6.,20.)*t;
    float grain=fract(sin(dot(floor(v/35.),vec2(61.21,19.2)))*2724.2);
    vec2 dust=mod(v,35.)-vec2(6.+grain*20.+sin(t+6.*grain)*4.,6.+fract(grain*7.)*23.);
    float sparkle=1.-smoothstep(.43,1.83,length(dust));
    mixInk(paper,fan*onstage*sparkle*(.5+.5*sin(22.*grain+t*4.2)));
    // The marks underneath the route remain legible even when the scenery occludes the light.
    float strip=abs(p.y-floorY-4.);
    mixInk(ink,(1.-smoothstep(2.,5.,strip))*max(cover*.67,lit*.87));
    vec3 hue=mix(vec3(1.,.52,.15),shelter,cover);
    mixInk(hue,(1.-smoothstep(1.,2.,strip))*max(cover*.58,lit*.99));
}

// The sealed lane matches Game.move in both phases, including the narrow step
// below the door. Two paper sentinels and an advancing red cord mark the ends.
void sleeveCue(){
    if(uRoute.y<2.||uRoute.y>=4.||uFox.x<1.)return;
    bool left=uFox.y<0.;
    bool gate=uRoute.y>=3.;
    vec2 band=gate?(left?vec2(978.,1031.):vec2(1053.,1101.)):
                   (left?vec2(685.,801.):vec2(822.,927.));
    float beta=uFox.x==1.?smoothstep(0.,1.,uFox.z):uFox.x==2.?1.:1.-smoothstep(0.,.7,uFox.z);
    float pulse=uFox.x==1.?.65+.35*sin(uReadout.z*22.):1.;
    float center=.5*(band.x+band.y);
    vec2 d=p-vec2(center,stairHeight(p.x)-4.);
    float limit=.5*(band.y-band.x);
    float width=limit*beta;
    float end=abs(abs(d.x)-limit);
    vec3 crimson=uFox.x==3.?shelter:vec3(.97,.22,.102);
    float inLane=1.-smoothstep(-.7,.7,abs(d.x)-width);
    float cord=1.-smoothstep(1.3,2.5,abs(d.y));
    mixInk(ink,beta*inLane*(1.-smoothstep(2.,4.,abs(d.y))));
    mixInk(crimson,inLane*cord*pulse*beta);
    mixInk(crimson,inLane*exp(-abs(d.y)*.11)*.36*beta);
    float pennant=end*.84+abs(d.y+6.);
    mixInk(ink,(1.-smoothstep(8.,9.,pennant))*beta);
    mixInk(crimson,(1.-smoothstep(5.,6.,pennant))*pulse*beta);
    mixInk(paper,(1.-smoothstep(1.,2.,pennant))*pulse*beta);
}


void street(){
    float y=stairHeight(p.x);
    float h=p.y-y;
    if(h< -14.)return;
    // Planks, a gilt edge, nail heads and an indigo wave-printed valance.
    put(-h,black);
    if(h>=0.){
        vec2 q=vec2(mod(p.x,87.)-43.5,h-8.);
        stroke(rect(q,vec2(42.5,7)),ochre,1.1);
        put(rect(q+vec2(0,4),vec2(42,1)),gold);
        put(length(vec2(abs(q.x)-34.,q.y))-2.5,wine);
        put(rect(vec2(0,h-20.),vec2(1,3)),wine);
        if(h>27.){
            float v=h-27.;
            vec2 d=vec2(mod(p.x,66.)-33.,v-34.);
            float r=length(d);
            float l=length(vec2(abs(d.x)-33.,d.y+22.));
            put(-v,vec3(.054,.11,.156));
            float ring=abs(mod(min(r,l),7.)-3.5);
            mixInk(celadon,.38*aa(ring-.72));
            mixInk(black,.45*smoothstep(27.,80.,h));
        }
    }
    if(p.x>=999.&&p.x<1030.&&h>=1.){
        put(rect(vec2(p.x-1001.,h-12.),vec2(2,12)),gold);
        put(rect(vec2(p.x-1028.,h-12.),vec2(2,12)),gold);
    }
}
void sidePost(vec2 q,float height,float width){
    timber(vec2(q.y+height*.5,q.x),vec2(height*.5,width),rust);
    for(int i=0;i<2;i++){
        vec2 m=q+vec2(0,i==0?12.:height-12.);
        timber(m,vec2(width+5.,9.),wine);
        nail(m,4.);
    }
}
// Roller slats emerge from the head rail. Each slat keeps its own rigid width.
void slats(vec2 q,float halfWidth,float lengthY,vec3 hue){
    if(abs(q.x)>halfWidth+9.||q.y< -9.||q.y>lengthY+11.)return;
    float edge=lengthY-q.y;
    if(q.y>=0.&&edge>=0.&&abs(q.x)<=halfWidth){
        float y=mod(edge,13.)-6.5;
        put(-1.,hue*(.90+.19*sin(.03*q.x)));
        put(abs(y-6.)-.36,black);
        mixInk(amber,.34*aa(abs(y-3.3)-.61));
        float band=abs(q.x)-halfWidth+9.;
        put(abs(band)-4.,wine);
        put(abs(band)-1.2,ochre);
        vec2 v=vec2(q.x,edge-48.);
        float r=length(v);
        if(r<27. && halfWidth>29. && halfWidth<61.){
            put(abs(r-21.)-1.35,gold);
            float petal=cos(5.*atan(v.y,v.x+.001));
            put(r-11.-4.*petal,amber);
            put(r-4.,wine);
        }
    }
    timber(vec2(q.x,edge),vec2(halfWidth+3.,5.),ochre);
}
void station(){
    // The far door opens to a moonlit passage, bounded by the stair collision.
    vec2 doorway=p-vec2(1100,381);
    float rise=clamp(uHandle.y,0.,1.);
    if(abs(doorway.x)<140. && abs(doorway.y)<185.){
        put(rect(doorway,vec2(81,134)),vec3(.089,.189,.255));
        mixInk(ochre,.77*halo(vec2(1105,510),vec2(74,83)));
        vec2 l=doorway-vec2(0,17);
        put(max(length(l)-20.,18.-length(l-vec2(8,-5))),ivory);
        slats(p-vec2(1100,289),74.,219.-211.*rise,jade);
        for(int i=-1;i<=1;i+=2)sidePost(p-vec2(1100+i*88,513),241.,10.);
        timber(p-vec2(1100,279),vec2(117,12),rust);
        vec2 bracket=vec2(abs(p.x-1100.)-110.,p.y-293.);
        put(seg(bracket,vec2(0),vec2(0,28))-1.17,black);
        silkLamp(bracket-vec2(0,41),13.5,.92);
        gear(p-vec2(1034,279),15.,-12.*rise,ochre);
        gear(p-vec2(1166,279),15.,12.*rise,ochre);
        // Curved cedar rafters with tiles, turned end caps and a gilt crest.
        vec2 e=p-vec2(1100,264);
        float u=abs(e.x)/126.;
        float lip=e.y+28.*u*u*u;
        float roofShape=max(max(-lip-48.+35.*u,lip),abs(e.x)-126.);
        stroke(roofShape,jade,2.2);
        if(roofShape<0.){
            float rib=abs(mod(e.x*(1.-.012*lip),17.)-8.5);
            put(rib-1.5,black);
            put(abs(rib-2.)-.6,celadon);
        }
        stroke(max(abs(lip)-3.5,abs(e.x)-126.),ochre,1.78);
        put(max(abs(lip+1.)-.6,abs(e.x)-126.),gold);
        nail(vec2(abs(e.x)-126.,e.y+28.),6.);
        nail(e+vec2(0,24),19.);
        vec2 crest=e+vec2(0,24);
        float plum=cos(5.*atan(crest.y+.001,crest.x));
        put(length(crest)-9.6-3.*plum,wine);
        put(length(crest)-4.,gold);
    }
    // Working curtain and bell frame. The cart's last stretch winds up the
    // left gate. The knot winds the smaller shutter at the second stop.
    sidePost(p-vec2(629,556),205.,9.);
    sidePost(p-vec2(923,556),207.,9.);
    float rolled=smoothstep(426.,504.,uRoute.x);
    slats(p-vec2(675,350),48.,191.-116.*rolled,rust);
    slats(p-vec2(901,350),24.,191.-121.*uHandle.z,rust);
    timber(p-vec2(775,345),vec2(167,10),wine);
    timber(p-vec2(775,328),vec2(181,8),rust);
    for(int i=0;i<2;i++){
        vec2 hub=vec2(i==0?629:923,344);
        float travel=i==0?rolled:uHandle.z;
        gear(p-hub,18.,-travel*7.,ochre);
    }
    if(p.x>706.&&p.x<800. && p.y>335.){
        vec2 b=p-vec2(754,378);
        float pull=uRoute.y==2.&&uFox.x==1.?sin(uFox.z*3.141593):0.;
        float sway=(.026+.15*pull)*sin(clockTime*6.5);
        vec2 lamp=spin(b+vec2(0,27),sway)-vec2(0,27);
        stroke(seg(lamp,vec2(0,-24),vec2(0,0))-2.,gold,1.55);
        float bell=max(abs(lamp.x)-15.-.013*lamp.y*lamp.y,max(oval(lamp,vec2(43,19)),-lamp.y-18.));
        stroke(bell,ochre,2.);
        put(max(abs(lamp.x+5.)-3.,bell),gold);
        stroke(rect(lamp-vec2(0,16),vec2(19,2.5))-1.,gold,2.);
        vec2 root=vec2(754,396);
        vec2 pullPoint=vec2(754,526.+14.*pull-12.*uHandle.z);
        stroke(seg(p,root,pullPoint)-1.6,gold,1.4);
        vec2 d=p-pullPoint;
        put(abs(d.x)+abs(d.y+17.)-8.,ivory);
        nail(d,7.);
        if(uRoute.y==1.)color+=vec3(.7,.27,.04)*halo(pullPoint,vec2(23,27));
    }
}
void latch(){
    if(uHandle.y>.9)return;
    vec2 q=p-vec2(1088,476.-211.*uHandle.y);
    if(abs(q.x)>67.||abs(q.y)>77.)return;
    bool cap=uRoute.z<.5;
    timber(q,vec2(42,13),wine);
    vec2 slide=q-vec2(25.*max(0.,uRoute.z-1.)-19.,0);
    stroke(rect(slide,vec2(29,5))-2.,gold,2.);
    nail(slide-vec2(21,0),8.);
    if(cap){
        stroke(rect(q,vec2(22,15))-5.,rust,2.25);
        stroke(length(q)-11.,ochre,1.9);
        put(length(q)-4.,black);
        put(rect(q-vec2(0,3),vec2(2,4)),black);
    }else{
        for(int i=0;i<2;i++){
            vec2 v=q+vec2(24-i*24,27);
            bool loose=uRoute.z>1.+float(i);
            stroke(abs(v.x)+abs(v.y)-8.,loose?shelter:gold,2.);
            if(!loose)put(abs(v.x)+abs(v.y)-4.,wine);
        }
    }
}
void tiedCord(){
    if(uRoute.y<2.)return;
    vec2 a=vec2(754,526.-12.*uHandle.z),b=vec2(859,514);
    float h=clamp((p.x-a.x)/(b.x-a.x),0.,1.);
    float droop=4.*h*(1.-h)*(10.+1.5*sin(clockTime*3.));
    vec2 d=p-vec2(0,droop);
    if(h<uHandle.z){
        stroke(seg(d,a,b)-2.1,rust,1.5);
        put(seg(d+vec2(0,1),a,b)-.78,amber);
    }
    sidePost(p-vec2(859,553),43.,5.);
    nail(p-b,8.);
    for(int i=0;i<3;i++){
        if(i>0&&uHandle.z<float(i)*.31)continue;
        vec2 m=b+vec2(0,6.+float(i)*5.);
        stroke(seg(p,m-vec2(8,-1),m+vec2(8,-1))-1.8,uHandle.z>.5?gold:cinnabar,1.41);
    }
}
void sealGate(){
    if(uRoute.y<2.||uRoute.y>=4.||uFox.x<1.)return;
    bool left=uFox.y<0.;
    bool gate=uRoute.y>=3.;
    vec2 band=gate?(left?vec2(978.,1031.):vec2(1053.,1101.)):
                   (left?vec2(685.,801.):vec2(822.,927.));
    float beta=uFox.x==1.?smoothstep(.21,1.,uFox.z):uFox.x==2.?1.:1.-smoothstep(0.,.7,uFox.z);
    float center=(band.x+band.y)*.5;
    float top=gate?306.:355.;
    vec2 pivot=vec2(center,top);
    float bottom=stairHeight(p.x);
    float descent=15.+(bottom-top-22.)*beta;
    vec2 d=p-pivot;
    if(abs(d.x)>84. || d.y< -24.)return;
    slats(d,(band.y-band.x)*.5-3.,descent,mix(wine,cinnabar,.57+.19*sin(clockTime*18.)));
    timber(d,vec2(.5*(band.y-band.x)+5.,6),wine);
    gear(d,14.,beta*14.,ochre);
}
void cart(){
    vec2 q=p-vec2(uRoute.x,538);
    if(abs(q.x)>96. || q.y>26. || q.y< -153.)return;
    timber(q+vec2(58,21),vec2(22,3),ochre);
    stroke(seg(q,vec2(-79,-27),vec2(-79,-15))-2.3,gold,1.45);
    vec2 panel=q+vec2(7,65);
    stroke(rect(panel,vec2(55,47))-1.,rust,2.4);
    for(int i=-1;i<=1;i+=2){
        vec2 col=panel-vec2(i*51,0);
        timber(col.yx,vec2(45,5),wine);
        nail(col+vec2(0,32),4.);
        nail(col-vec2(0,32),4.);
    }
    stroke(length(panel)-40.,jade,2.);
    put(abs(length(panel)-36.)-1.4,gold);
    foxMask(panel-vec2(0,3),.36,1.);
    timber(panel+vec2(0,48),vec2(62,6),ochre);
    timber(panel-vec2(0,44),vec2(57,6),wine);
    for(int i=-1;i<=1;i+=2){
        vec2 d=panel-vec2(59*i,-48);
        nail(d,5.);
        vec2 tassel=spin(d,.10*sin(clockTime*3.+float(i))+.17*sin(uRoute.x/20.));
        stroke(seg(tassel,vec2(0,5),vec2(0,30))-1.,gold,1.15);
        stroke(rect(tassel-vec2(0,33),vec2(3,10)),cinnabar,1.2);
        put(rect(tassel-vec2(0,27),vec2(4,1)),gold);
        // Arc length travelled equals radius times angle, with no texture scroll.
        vec2 wheel=spin(q-vec2(i*36-7,2),-(uRoute.x-223.)/20.);
        float r=length(wheel);
        stroke(r-18.,ochre,2.);
        stroke(r-14.,wine,1.2);
        float spokes=abs(sin(atan(wheel.y,wheel.x+.0001)*4.))*r*.25;
        put(max(r-14.,spokes-1.25),ochre);
        nail(wheel,5.);
    }
}
vec4 traveller(vec2 local){
    vec2 st=(local*1.78+vec2(240,314))/vec2(480,360);
    if(any(greaterThan(abs(st-.5),vec2(.5))))return vec4(0.);
    return texture(sTD2DInputs[4],vec2(st.x,1.-st.y));
}
float textMask(vec2 pos,vec2 src,vec2 size){
    vec2 local=p-pos;
    if(any(lessThan(local,vec2(0.)))||any(greaterThanEqual(local,size)))return 0.;
    vec2 uv=(src+local)/1024.;
    return texture(sTD2DInputs[0],vec2(uv.x,1.-uv.y)).r;
}

// Folded title ribbon, with a cut-paper moon pierced through the vermilion tab.
void titleRibbon(){
    if (p.y>76. || p.x>321.) return;
    vec2 q=p-vec2(174.,38.);
    float notch=13.-.6*abs(q.y);
    float d=max(abs(q.y)-23.,max(-q.x-165.,q.x-132.+notch));
    mixInk(ink,.54*(1.-smoothstep(2.,6.,d-1.)));
    mixInk(vec3(.16,.075,.083),1.-smoothstep(-.7,.7,d));
    mixInk(amber,.62*(1.-smoothstep(.35,1.27,abs(d+3.8))));
    vec2 j=p-vec2(31.,38.);
    float t=max(abs(j.x)-13.5,max(-j.y-29.,j.y-30.+.6*(12.-abs(j.x))));
    mixInk(ink,1.-smoothstep(.5,2.,t));
    mixInk(vec3(.71,.187,.104)*(1.-.18*smoothstep(3.,13.,abs(j.x))),1.-smoothstep(-.7,.7,t));
    float moon=max(length(j)-8.5,7.8-length(j-vec2(4.,-3.)));
    mixInk(paper,1.-smoothstep(-.7,.7,moon));
    mixInk(paper,1.-smoothstep(1.6,3.1,dot(abs(j-vec2(4.,-4.)),vec2(1.))));
    mixInk(paper,textMask(vec2(55.,23.),vec2(152.,0.),vec2(235.,33.)));
}

// Folded ends and fine gold keylines echo the chapter ribbon.
void ticket(vec2 q,vec2 size){
    float d=max(abs(q.y)-size.y,abs(q.x)-size.x+max(0.,abs(q.y)-size.y+7.));
    mixInk(ink,.52*(1.-smoothstep(.5,3.4,d)));
    mixInk(vec3(.129,.079,.093),.94*(1.-smoothstep(-.6,.6,d)));
    mixInk(amber,.62*(1.-smoothstep(.27,1.24,abs(d+3.6))));
}
void hud(){
    titleRibbon();
    if(p.y<79. && p.x>934.){
        float handRow=uReadout.x<.5?0.:uReadout.x>1.5?4.:uHand.x<.5?1.:uHand.z>.5?3.:2.;
        bool held=uHand.x>.5;
        ticket(p-vec2(1115.,held?42.:35.),vec2(148.,held?29.:22.));
        mixInk(paper,textMask(vec2(987.,held?21.:26.),vec2(0.,495.+handRow*27.),vec2(263.,24.)));
        if(held){
            vec2 rail=vec2(1115.,55.);
            vec3 dye=uHand.z>.5?shelter:amber;
            mixInk(paper,line(p,rail-vec2(110.,0.),rail+vec2(110.,0.),.81)*.68);
            vec2 tip=rail+vec2(uHand.y*110.,0.);
            mixInk(dye,line(p,rail,tip,2.1));
            for(int i=-1;i<=1;i+=2){
                vec2 tick=rail+vec2(float(i)*66.,0.);
                mixInk(paper,line(p,tick-vec2(0.,4.),tick+vec2(0.,4.),1.15));
            }
            mixInk(dye,1.-smoothstep(5.,6.,dot(abs(p-tip),vec2(1.))));
        }
    }
    if(uRoute.y>3. || p.y<573. || p.x<703.)return;
    bool hidden=uLight.w>.5;
    bool acting=uFox.x>0.;
    vec2 origin=vec2(1054.,602.);
    ticket(p-origin+vec2(acting?68.:0.,0.),vec2(acting?276.:208.,23.));
    if(acting){
        vec3 dye=uFox.x==3.?shelter:amber;
        mixInk(dye,textMask(origin-vec2(319.,9.),vec2(0.,734.+(uFox.x-1.)*22.),vec2(42.,19.)));
        vec2 start=origin-vec2(278.,0.);
        mixInk(vec3(.34,.21,.2),line(p,start,start+vec2(60.,0.),3.));
        mixInk(dye,line(p,start,start+vec2(60.*uFox.z,0.),2.3));
    }
    vec2 eye=origin-vec2(167.,0.);
    vec2 e=p-eye;
    vec3 dye=hidden?shelter:mix(amber,vec3(1.,.27,.10),uLight.z);
    float lid=length(e*vec2(.63,1.));
    if(hidden){
        mixInk(dye,1.-smoothstep(1.,2.3,abs(e.y-.26*abs(e.x))+max(0.,abs(e.x)-12.)));
    }else{
        mixInk(dye,1.-smoothstep(.64,1.65,abs(lid-7.2)));
        mixInk(dye,1.-smoothstep(2.8,3.8,length(e)));
    }
    mixInk(dye,textMask(origin-vec2(143.,9.),vec2(0.,665.+(hidden?22.:0.)),vec2(60.,19.)));
    vec2 start=origin-vec2(75.,0.);
    mixInk(vec3(.31,.205,.197),line(p,start,start+vec2(246.,0.),4.4));
    mixInk(dye,line(p,start,start+vec2(246.*uLight.z,0.),3.5));
    for(int i=0;i<5;i++){
        vec2 tick=start+vec2(61.5*float(i),0.);
        mixInk(paper,1.-smoothstep(1.8,2.7,dot(abs(p-tick),vec2(1.))));
    }
}

void main(){
    p=vec2(vUV.x,1.-vUV.y)*canvas;
    clockTime=uReadout.z;
    evening();
    vec2 lamp=lanternRig();
    station();
    street();
    searchlight(lamp);
    tiedCord();
    latch();
    sealGate();
    vec2 player=uCat.xy;
    player.x-=uHandle.x;
    vec2 foot=vec2(player.x,uEnd.y);
    mixInk(ink,.61*halo(foot,vec2(39.,7.))*(1.-.51*uWalk.z));
    mixInk(ink,.51*halo(vec2(uRoute.x,559.),vec2(114.,8.)));


    vec4 rider=traveller(p-player);
    float light=halo(player+vec2(25.*uCat.z,-22.),vec2(45,49));
    color+=(1.-color)*vec3(.93,.44,.08)*light*.24;
    float lit=1.-smoothstep(135.+uFox.w*49.,156.+uFox.w*49.,abs(uCat.x-uLight.y));
    vec3 shade=mix(vec3(.96,.87,.80),vec3(.77,.71,.81),uLight.w);
    shade+=vec3(.14,.10,.03)*lit*(1.-uLight.w);
    float rim=clamp(rider.a-traveller(p-player+vec2(1.7,-1.8)).a,0.,1.);
    vec3 litRider=rider.rgb*shade+rim*vec3(.32,.16,.045);
    // Keep paws on top of the handle, yet preserve a solid cart when taking cover.
    bool pushing=uRoute.y==0. && uRoute.x<503.5 && uReadout.y==1.;
    if(pushing)cart();
    color=color*(1.-rider.a)+litRider;
    if(!pushing){
        vec3 before=color;
        cart();
        float peek=1.-smoothstep(45.,105.,abs(player.x-uRoute.x));
        color=mix(color,before,.68*peek*rider.a);
    }
    // A free-standing shelter on the first step. Cut away only the silhouette
    // actually occupied by the actor when using it for cover.
    vec3 below=color;
    sidePost(p-vec2(990,556),110.,13.);
    silkLamp(p-vec2(990,425),18.,.82);
    color=mix(color,below,.61*rider.a);
    sleeveCue();
    // Ink and hatch belong to the same sheet, including the moving scenery.
    vec2 pixel=floor(p);
    float grain=hash12(pixel)-.5;
    float screen=sin(dot(pixel,vec2(1.87,1.)))+sin(dot(pixel,vec2(.99,-1.87)));
    float hatch=.043*smoothstep(.92,1.94,screen);
    color*=1.+grain*.084-hatch;
    if(uReadout.w>.05){
        float rim=smoothstep(.35,.67,length((p/canvas-.5)*vec2(1.,.8)));
        mixInk(vec3(.52,.19,.14),rim*uReadout.w*.20);
    }
    hud();
    if(uEnd.x>.0){
        float edge=mix(1289.,-25.,smoothstep(0.,1.,uEnd.x));
        mixInk(vec3(.10,.087,.13),smoothstep(-8.,8.,p.x-edge));
        mixInk(paper,exp(-abs(p.x-edge)*.22)*.46);
        if(uEnd.x>.7){
            mixInk(paper,textMask(vec2(519.,284.),vec2(0.,850.),vec2(485.,45.))*smoothstep(.7,1.,uEnd.x));
            mixInk(amber,chapterLabel(p-vec2(400.,334.),447.,vec2(480.,30.))*smoothstep(.7,1.,uEnd.x));
        }
    }
    fragColor=TDOutputSwizzle(vec4(clamp(color,0.,1.),1.));
}

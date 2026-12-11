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
    vec2 q=(p+vec2(820,32+64*i))/vec2(1024,4096);
    return texture(sTD2DInputs[1],vec2(q.x,1.-q.y)).r;
}
vec2 sway(vec2 p,vec2 origin,vec2 extent,float angle){
    vec2 q=p-origin;
    return p+(rot(angle)*q-q)*(1.-smoothstep(.75,1.1,length(q/extent)));
}
void sails(vec2 p){
    vec2 q=p-vec2(336,706);
    if(abs(q.x)>105.||abs(q.y)>100.)return;
    // The spinning blades uncover both the painted grass and the roof.
    // Repaint behind the rotor in local coordinates. Leave the path and coastline intact.
    float lawnArea=box(q-vec2(-1,14),vec2(75,88));
    if(lawnArea<10.){
        vec3 grass=sampleArt(vec2(206.+q.x*.21,735.+q.y*.30));
        col=mix(col,grass,1.-smoothstep(0.,9.,lawnArea));
    }
    col*=1.-.23*fill(oval(q-vec2(-16,95),vec2(65,7)));
    float wall=max(abs(q.x+12.)-40.-.11*(q.y-32.),max(15.-q.y,q.y-95.));
    stroke(wall,vec3(.97,.812,.54),2.7);
    if(wall<0.){
        if(q.x<-35.)col*=.89;
        if(q.x<-29.&&q.y>37.)put(abs(mod(q.y,15.)-7.)-.6,vec3(.75,.49,.23));
    }
    vec2 f=q-vec2(-12,52);
    for(int i=-1;i<=1;i+=2){
        vec2 e=f-vec2(i*12,-3);
        put(max(abs(length(e)-5.)-1.8,e.y),ink);
    }
    put(max(abs(length(f-vec2(0,1))-8.)-1.8,1.-f.y),ink);
    vec2 door=q-vec2(-12,86);
    stroke(max(abs(door.x)-9.,max(-door.y-11.,door.y-9.)),vec3(.52,.26,.105),2.);
    put(length(door-vec2(5,0))-2.,gold);
    float roof=max(abs(q.x+9.)*.75-q.y-14.,q.y-28.);
    stroke(roof,red,2.8);
    if(roof<0.)put(abs(q.y-19.)-.8,vec3(.61,.11,.04));
    vec2 blade=rot(-uGame.w)*q;
    if(blade.y<0.)blade=-blade;
    if(abs(blade.x)>blade.y)blade=vec2(blade.y,abs(blade.x));
    float wing=max(abs(blade.x)-(3.+.145*blade.y),max(6.-blade.y,blade.y-75.));
    stroke(wing,paper*.93,2.9);
    if(wing<0.)put(abs(mod(blade.y,17.)-8.)-.78,vec3(.68,.39,.17));
    stroke(length(q)-9.,red,3.);
    put(length(q)-4.2,gold);
}
void ripple(vec2 q,float radius){
    float a=fract(t*.70);
    col=mix(col,paper,fill(abs(length(q*vec2(1.,2.))-radius*(.3+a))-1.55)*(1.-a)*.87);
}
void stage(vec2 w){
    vec2 p=w;
    p=sway(p,vec2(870,45),vec2(46,84),(.07+.21*on(1))*sin(t*3.2));
    p=sway(p,vec2(211,238),vec2(72,47),.078*sin(t*4.));
    p=sway(p,vec2(36,470),vec2(113,171),(.015+.048*on(0))*sin(t*2.1));
    // Lift the drawer handle and slide the brass pin on approach.
    vec2 bolt=p-vec2(842,245);
    float isClose=on(1)>.5?1.:0.;
    p.x+=isClose*8.*sin(3.*t)*(1.-smoothstep(.63,1.,length(bolt/vec2(74,29))));
    for(int i=0;i<2;i++)p=sway(p,vec2(1407+117*i,368),vec2(42,138),(.038+.061*on(2))*sin(t*2.7+float(i)));
    p=sway(p,vec2(1356,798),vec2(134,161),(.016+.056*on(5))*sin(t*2.85));
    p=sway(p,vec2(213,148),vec2(127,161),(.018+.062*on(6))*sin(t*2.55));
    p=sway(p,vec2(1447,158),vec2(117,160),(.015+.078*on(7))*sin(t*3.34));
    p=sway(p,vec2(1458,318),vec2(100,111),.045*on(2)*sin(t*3.));
    for(int i=0;i<2;i++){
        vec2 d=p-(i==0?vec2(774,509):vec2(902,460));
        p.y+=(1.-smoothstep(27.,43.,length(d)))*sin(t*2.5+float(i))*(2.+on(8)*4.);
    }
    if(p.y>867.||p.x<70.||p.x>1615.)p.x+=2.*sin(.067*p.y+t*2.);
    col=sampleArt(p);
    sails(w);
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
                stroke(oval(rot(t+j)*v,vec2(3.5,6.)*sin(3.14*z)),dye,.9);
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
    if(on(8)>.5||found(5)){
        ripple(w-vec2(832,488),67.);
        vec2 fish=w-vec2(830.+84.*sin(t*1.72),488.+30.*cos(t*1.72));
        fish=rot(atan(-.36*sin(t*1.72),cos(t*1.72)))*fish;
        stroke(oval(fish,vec2(18,7)),red,1.6);
        put(oval(fish-vec2(7,0),vec2(5,6)),paper);
        put(length(fish-vec2(11,-2))-1.8,ink);
        stroke(max(abs(fish.y)-.72*(-fish.x-14.),max(fish.x+14.,-fish.x-27.)),gold,1.2);
    }
    ripple(w-vec2(876,864),31.);
    if(on(4)>.5 && uGame.z>.5){
        vec2 hand=uHero.xy+vec2(17,-30),pole=hand+vec2(62,-56);
        vec2 lure=vec2(945,865.+sin(9.*t)*(uGame.x>=1.?11.:3.));
        stroke(lineD(w,hand,pole)-2.,gold,1.6);
        put(lineD(w,pole,lure)-1.,ink);
        ripple(w-lure,25.);
        stroke(length(w-lure)-7.,red,2.);
        put(length(w-lure-vec2(0,-4))-3.7,paper);
    }
}
// Hand-inked cat traveller. Feet, mittens, tail and scarf follow the walking cycle.
void traveller(vec2 point){
    vec2 p=(point-uHero.xy);
    if(abs(p.x)>100.||abs(p.y)>133.)return;
    p.x*=uHero.z;
    float run=uLand.w,a=uHero.w;
    col*=1.-.38*fill(oval(p,vec2(30,8)));
    float bob=abs(sin(a))*run*6.+1.6*sin(t*3.6);
    vec2 q=p+vec2(0,28.+bob);
    for(int i=-1;i<=1;i+=2){
        float side=float(i);
        vec2 foot=vec2(side*(9.+sin(a)*13.*run),23.+bob-10.*max(0.,side*cos(a))*run);
        put(lineD(q,vec2(side*7,2),foot)-4.,ink);
        stroke(oval(q-foot-vec2(4,0),vec2(10,5)),vec3(.44,.18,.09),2.7);
    }
    vec2 tail=vec2(-37,-4.+7.*sin(t*4.));
    stroke(lineD(q,vec2(-9,5),vec2(-29,9))-4.,gold,2.6);
    stroke(lineD(q,vec2(-29,9),tail)-4.4,gold,2.);
    put(length(q-tail)-4.,paper);
    stroke(oval(q,vec2(16,18)),vec3(.12,.34,.4),3.);
    put(length(q-vec2(5,2))-3.,gold);
    for(int i=-1;i<=1;i+=2){
        float side=float(i);
        vec2 glove=vec2(side*(19.-9.*sin(a)*run),5.+side*9.*run*cos(a));
        put(lineD(q,vec2(side*11,-9),glove)-4.5,ink);
        stroke(length(q-glove)-6.7,paper,2.6);
    }
    stroke(lineD(q,vec2(-9,-13),vec2(-34,-9.+5.*sin(t*6.)))-5.,red,2.);
    stroke(oval(q+vec2(0,13),vec2(19,6)),red,2.4);
    vec2 h=q+vec2(-1,36);
    h=rot(.055*sin(t*3.)+.072*sin(a)*run)*h;
    for(int i=-1;i<=1;i+=2){
        vec2 e=h-vec2(i*16,-19);
        stroke(max(abs(e.x)-10.-e.y*.49,max(-e.y-16.,e.y-8.)),gold,3.);
        put(max(abs(e.x)-5.-e.y*.48,max(-e.y-9.,e.y-4.)),red);
    }
    stroke(oval(h,vec2(25,23)),gold,3.);
    put(oval(h-vec2(3,8),vec2(20,13)),paper);
    for(int i=-1;i<=1;i+=2){
        vec2 eye=h-vec2(5+i*9,-2);
        put(oval(eye,vec2(4.3,mod(t,3.4)<.12?1.:8.)),ink);
        if(mod(t,3.4)>.12)put(length(eye+vec2(1,3))-1.65,paper);
    }
    put(oval(h-vec2(6,7),vec2(4,2.8)),ink);
    put(max(abs(length(h-vec2(6,7))-7.)-1.,10.-h.y),ink);
    put(lineD(h,vec2(-9,6),vec2(-28,2))-1.15,ink);
    put(lineD(h,vec2(-9,9),vec2(-27,12))-1.15,ink);
}
void main(){
    t=uView.w; nearID=int(round(uLand.x));
    vec2 s=vec2(vUV.x,1.-vUV.y)*vec2(1280,720);
    aa=(1672.-530.*uView.z)/1280.;
    vec2 w=uView.xy+(s-vec2(640,360))*aa;
    stage(w);
    for(int i=0;i<3;i++){
        vec2 root=i==0?vec2(361,483):i==1?vec2(1008,286):vec2(1323,505);
        if((int(uLand.z+.5)&(1<<i))!=0){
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
    traveller(w);
    if(uView.z<.33){
        for(int j=0;j<2;j++){
            vec2 a=s-vec2(j==0?425:855,39);
            if(abs(a.x)<91.&&abs(a.y)<24.){
                stroke(box(a,vec2(77,13))-6.,paper,2.);
                col=mix(col,ink,title(a+vec2(46,0),4+j));
                for(int k=0;k<3;k++){
                    vec2 u=a-vec2(k*24+9,0);
                    stroke(abs(u.x)+abs(u.y)-8.,found(3*j+k)?red:paper,1.65);
                }
            }
        }
    }
    // Small speech markers only for the three playable chapters, in overview.
    if(uView.z<.33){
        for(int i=0;i<3;i++){
            vec2 anchor=i==0?vec2(231,206):i==1?vec2(837,342):vec2(1458,185);
            vec2 d=s-vec2(640,360)-(anchor-uView.xy)/aa-vec2(0,2.*sin(t*3.+float(i)));
            if(abs(d.x)>90.||abs(d.y)>29.)continue;
            vec3 prev=col;
            stroke(box(d,vec2(67,12))-8.,paper,2.7);
            col=mix(col,ink,title(d*1.29,i));
            col=mix(col,prev,smoothstep(.08,.33,uView.z));
        }
    }
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

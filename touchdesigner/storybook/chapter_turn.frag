// The front stays attached to the spine. A curled strip exposes its reverse print.
uniform vec4 uTurn; // progress, direction, destination, source
uniform vec4 uMenu; // prompt, clock, ready, progress
uniform vec4 uAim;
out vec4 fragColor;
// Preserve the 2:1 night scene inside the shared 16:9 window.
vec3 page(sampler2D scene, vec2 uv, float index) {
    if(index > 1.5 && index < 2.5) {
        uv.y=(uv.y-.5)*1.125+.5;
        if(uv.y<0. || uv.y>1.) return vec3(.06,.045,.075);
    }
    return texture(scene,uv).rgb;
}
vec3 sheetColor(vec2 uv) {
    float p=smoothstep(0.,1.,uTurn.x);
    vec3 next=page(sTD2DInputs[0],uv,uTurn.z);
    if(p>=1.) return next;
    vec3 old=page(sTD2DInputs[1],uv,uTurn.w);
    float flip=step(uTurn.y,0.);
    float x=mix(uv.x,1.-uv.x,flip);
    float lift=sin(3.14159*p);
    float edge=1.-p+lift*(.099*(uv.y-.5)-.042*pow(uv.y-.60,2.));
    float width=.235*lift;
    float front=edge-width;
    float d=x-edge;
    next*=1.-.34*lift*exp(-max(d,0.)/(.046*lift+.001));
    float t=clamp((x-front)/max(width,.0001),0.,1.);
    // The folded underside reflects a foreshortened impression of the outgoing page.
    float from=front+2.*width*sin(1.5708*t);
    vec2 printed=vec2(mix(from,1.-from,flip),uv.y+.018*lift*sin(t*3.14159)*(uv.y-.5));
    vec3 impression=page(sTD2DInputs[1],clamp(printed,0.,1.),uTurn.w);
    float grain=fract(sin(dot(floor(uv*vec2(1280.,720.)),vec2(17.71,53.83)))*15675.21);
    vec3 paper=mix(vec3(.97,.88,.68),impression,.22);
    paper*=.82+.20*sin(t*2.9)+.026*(grain-.5);
    vec3 sheet=mix(old,paper,smoothstep(front-.001,front+.001,x));
    sheet+=vec3(.12,.095,.064)*lift*exp(-abs(d)*650.);
    vec3 c=mix(sheet,next,smoothstep(-.001,.001,d));
    return p<=0.?old:c;
}
vec3 c;
const vec3 dark=vec3(.119,.069,.054),cream=vec3(1.,.937,.77),butter=vec3(1.,.742,.209);
float rect(vec2 p,vec2 b,float r){
    vec2 d=abs(p)-b+r;
    float v=length(max(d,0.))+min(max(d.x,d.y),0.)-r;
    return 1.-smoothstep(-.82,.82,v);
}
void paint(vec3 color,float a){c=mix(c,color,a);}
float maskAt(vec2 p,int i,float x,float w){
    if(abs(p.x)>=w||abs(p.y)>=31.)return 0.;
    vec2 tex=(p+vec2(x,32+64*i))/vec2(1024.,5120.);
    return texture(sTD2DInputs[2],vec2(tex.x,1.-tex.y)).r;
}
const vec3 brassColor=vec3(.86,.52,.17),cinnabar=vec3(.69,.173,.096), jade=vec3(.065,.326,.305);
uniform vec4 uFair;   // mode, lane, elapsed, seals
uniform vec4 uValues; // game-specific values
uniform vec4 uEvent;  // phase, struck object, envelope, failed release
uniform vec4 uHand;   // position, pinched, hover (-1 when absent)
uniform vec4 uLedger; // clears, finds, night, sound
uniform vec4 uGuide;  // waypoint, dusk, save warning, focus
mat2 spin(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float label(vec2 q,int n){return maskAt(q,n,820.,147.);}
float edgeAA(float v){return 1.-smoothstep(-.82,.82,v);}
float kite(vec2 d,float size){return edgeAA(abs(d.x)+abs(d.y)-size);}
void stamp(vec2 q,float size,vec3 color){
    paint(dark,kite(q,size+2.));
    paint(color,kite(q,size));
    paint(cream,kite(q,size*.47));
}
void pennant(vec2 d,float halfW,vec3 fill){
    if(abs(d.x)>halfW+25.||abs(d.y)>28.)return;
    vec2 q=vec2(abs(d.x),d.y);
    float ribbon=max(q.x-halfW-9.-.55*abs(q.y),abs(q.y)-17.);
    paint(dark,edgeAA(ribbon-2.));
    paint(cinnabar,edgeAA(ribbon));
    paint(dark,rect(d-vec2(0,2),vec2(halfW+2.,21),5.));
    paint(fill,rect(d,vec2(halfW,20),4.));
    paint(brassColor,rect(q-vec2(halfW-4.,0),vec2(1.,17.),1.));
}
void smallTag(vec2 q,int i,float width){
    pennant(q,width,dark);
    paint(cream,label(q*1.22,i));
}
void medalArt(vec2 d,vec2 origin,vec2 extent){
    if(any(greaterThan(abs(d),extent)))return;
    vec2 uv=(d+origin)/1024.;
    uv.y=1.-uv.y;
    vec2 dx=dFdx(uv)*.26,dy=dFdy(uv)*.26;
    vec4 art=(texture(sTD2DInputs[3],uv+dx+dy)+texture(sTD2DInputs[3],uv-dx+dy)
             +texture(sTD2DInputs[3],uv+dx-dy)+texture(sTD2DInputs[3],uv-dx-dy))*.25;
    paint(art.rgb,art.a);
}
void prop(vec2 d,int id,float scale){
    medalArt(d/scale,vec2(100+200*id,910),vec2(98,99));
}
void selection(vec2 q,float size,vec3 pigment){
    q=abs(q);
    float notch=abs(q.x-size)+abs(q.y)-13.;
    paint(dark,edgeAA(notch-2.2));
    paint(pigment,edgeAA(notch));
    paint(cream,edgeAA(notch+7.));
}
void stampBook(vec2 p){
    int cursor=int(round(uValues.y));
    int marks=int(uLedger.x+.5) | (int(uLedger.y+.5)<<3) | (int(uFair.w+.5)<<9);
    for(int j=0;j<4;j++){
        float y=-110.+j*69.;
        if(abs(p.y-y)>35.)continue;
        vec2 row=p-vec2(0,y);
        paint(butter,label((row+vec2(293,0))*1.07,36+j));
        for(int i=0;i<3;i++){
            int n=(j==0?0:j==1?9:j==2?3:6)+i;
            bool owned=(marks&(1<<n))!=0;
            bool pick=cursor==n;
            vec2 d=row-vec2(i*194-152,0);
            if(abs(d.x)>99.)continue;
            paint(dark,rect(d-vec2(0,2),vec2(91,28),8.));
            if(pick)paint(butter,rect(d,vec2(93,29),9.));
            paint(pick?cream:vec3(.08,.23,.235),rect(d,vec2(88,24),5.));
            if(owned)prop(d+vec2(61,0),3,.246);
            else paint(pick?cinnabar:cream,edgeAA(abs(length(d+vec2(61,0))-10.)-1.1));
            paint(pick?dark:cream,label(d-vec2(18,-1),40+n));
        }
    }
    bool complete=marks==4095;
    if(complete)paint(butter,label((p-vec2(0,141))*1.05,55));
    paint(dark,label((p-vec2(-160,207))*.94,int(uValues.z)==cursor?59:52));
    paint(cinnabar,label((p-vec2(154,207))*.93,int(uFair.w)==7?54:53));
}
void miniGame(vec2 q,int mode){
    float time=uFair.z, beat=sin(time*4.);
    int phase=int(uEvent.x+.5),lane=int(uFair.y+.5),hover=int(uHand.w);
    int row=mode==1?(phase==1?20:phase==2?22:21):mode==2?23:24;
    paint(phase==2||uEvent.w>.0?butter:cream,label((q+vec2(0,135))*.91,row));
    if(mode==1){
        int n=int(uValues.z);
        paint(butter,label((q+vec2(243,126))*1.09,34+int(uValues.y)));
        for(int i=0;i<n;i++){
            vec2 r=q-vec2((float(i)-float(n-1)*.5)*28.,130.);
            stamp(r,8.,float(i)<uValues.x?butter:jade);
        }
    }
    for(int i=0;i<3;i++){
        vec2 d=q-vec2(float(i-1)*220.,0.);
        if(abs(d.x)>115.)continue;
        bool selected=lane==i;
        float pulse=clamp(uEvent.z/.39,0.,1.)*float(int(uEvent.y)==i);
        float glow=((selected?.18:.02)+.45*pulse)*(1.-smoothstep(80.,113.,abs(d.x)));
        bool done=(int(uValues.w)&(1<<i))!=0;
        if(mode==3){
            float start=99., span=164.;
            float h=uValues[i];
            float target=i==0?.67:i==1?.30:.83;
            float y=start-span*h;
            bool align=abs(h-target)<=.113;
            paint(dark,rect(d-vec2(0,10),vec2(7,109),7.));
            paint(brassColor,rect(d-vec2(0,10),vec2(2,107),2.));
            vec2 line=d-vec2(0,start-span*target);
            paint(butter,.20*rect(line,vec2(76,18.5),6.));
            paint(align?cream:butter,rect(line,vec2(83,2),1.));
            selection(line,78.,align?cream:butter);
            d.y-=y;
            if(done||align)glow+=.41;
            c+=vec3(.91,.45,.07)*exp(-dot(d,d)*.00038)*glow;
            prop(d,2,.53);
            if(done)prop(d-vec2(27,22),3,.205);
            if(selected)stamp(d-vec2(0,53),8.,butter);
        }else if(mode==2){
            bool linked=abs(lane-i)<=1;
            if(done)glow+=.30*(1.-smoothstep(82.,114.,abs(d.x)));
            c+=vec3(.94,.43,.12)*exp(-dot(d,d)*.000144)*glow;
            vec2 a=d+vec2(0,96.);
            stamp(a,done?12.:8.,done?butter:cream);
            prop(spin(-1.5707963*uValues[i])*d,1,.91);
            if(selected)selection(d,95.,butter);
            paint(linked?butter:cream,rect(d-vec2(0,108),vec2(20,linked?3:1),1.));
        }else{
            float swing=sin(22.*uEvent.z)*pulse*.42+.04*sin(time*2.3+float(i));
            vec3 dye=i==0?vec3(1.,.29,.12):i==1?vec3(1.,.72,.06):vec3(.13,.94,.85);
            vec2 a=spin(swing)*(d+vec2(0,90))-vec2(0,90);
            c+=dye*glow*exp(-dot(d,d)*.000114);
            paint(dark,rect(d+vec2(0,88),vec2(4,19),2.));
            paint(butter,rect(d+vec2(0,88),vec2(1,19),1.));
            prop(a,0,1.-.085*float(i)+pulse*.1);
            paint(dye,.82*rect(a-vec2(0,34),vec2(24,2),2.));
            if(selected&&phase==0)selection(d,93.,butter);
            for(int j=0;j<=i;j++)stamp(d-vec2((float(j)-float(i)*.5)*15.,97.),5.,dye);
            if(pulse>.0){
                for(int j=0;j<5;j++){
                    float b=float(j)*1.2566;
                    prop(d-vec2(sin(b),cos(b))*(104.-24.*pulse),4,.14*pulse);
                }
            }
        }
        if(hover==i){
            vec2 m=d-vec2(0,mode==3?-53.:-70.);
            float gap=uHand.z>.5?4.:14.;
            for(int k=-1;k<=1;k+=2){
                vec2 r=m-vec2(k*gap,0);
                paint(dark,edgeAA(length(r)-10.));
                paint(k==1?vec3(.31,1.,.9):butter,edgeAA(length(r)-8.));
            }
        }
    }
    int hint=hover>=0?30+mode:27;
    paint(dark,label((q-vec2(-160,207))*.94,hint));
    paint(cinnabar,label((q-vec2(154,207))*.91,27+mode));
}
void theatre(vec2 p){
    int mode=int(uFair.x+.5);
    vec2 q=p-vec2(640,360);
    float k=smoothstep(0.,.25,uFair.z);
    paint(vec3(.085,.043,.06),.64*k);
    q/=mix(.87,1.,k);
    q.y-=14.*(1.-k);
    vec3 under=c;
    paint(dark,.45*rect(q-vec2(0,13),vec2(505,265),36.));
    medalArt(q,vec2(512,520),vec2(511,279));
    paint(dark,label((q+vec2(0,216))*.79,11+mode));
    if(mode==4)stampBook(q);
    else if(uEvent.x>2.5){
        for(int i=0;i<16;i++){
            float j=float(i),age=fract(uFair.z*.8+j*.39);
            vec2 d=q-vec2(315.*sin(j*4.6),-127.+age*271.);
            prop(d,4,.165*sin(3.141592*age));
        }
        prop(q+vec2(0,23),3,1.05+.065*sin(uFair.z*6.));
        paint(cream,label((q-vec2(0,103))*.8,int(uFair.w)==7?26:25));
        paint(cinnabar,label((q-vec2(0,207))*.85,63));
    }else miniGame(q,mode);
    c=mix(under,c,k);
    smallTag(p-vec2(1122,43),17,118.);
    if(mode!=4)smallTag(p-vec2(151,43),mode==1?18:19,99.);
    else smallTag(p-vec2(151,43),uGuide.z>.5?60:int(uLedger.w)>0?57:58,99.);
}
void pointHere(vec2 d,float beat,bool ready){
    // A loose ribbon end above each real prop leaves the illustrated centre unobscured.
    d.y+=48.+beat*6.;
    d=spin(.07*sin(uMenu.y*3.8))*d;
    float body=max(abs(d.x)-12.,max(d.y+abs(d.x)*.73-13.,-d.y-13.));
    paint(dark,edgeAA(body-2.6));
    paint(ready?butter:cream,edgeAA(body));
    paint(ready?cinnabar:jade,kite(d+vec2(0,3),6.));
}
void taskCard(vec2 q,int row,bool ready,float beat){
    if(abs(q.x)>333.||abs(q.y)>68.)return;
    vec2 end=vec2(abs(q.x),q.y);
    float v=max(end.x-292.-abs(end.y)*.81,abs(end.y)-23.);
    paint(dark,edgeAA(v-3.));
    paint(cinnabar,edgeAA(v));
    q.y-=3.*sin(q.x*.009);
    paint(dark,rect(q-vec2(1,4),vec2(286,33),9.));
    paint(brassColor,rect(q,vec2(285,32),8.));
    paint(cream,rect(q,vec2(282,29),7.));
    vec2 tab=q+vec2(202,0);
    paint(dark,rect(tab,vec2(80,30),7.));
    paint(ready?mix(cinnabar,vec3(.83,.23,.10),beat):jade,rect(tab,vec2(77,28),6.));
    paint(cream,maskAt(tab*1.12,row,88.,87.));
    paint(dark,maskAt((q-vec2(80,0))*1.13,row,411.,228.));
    if(row==4||row==6||row==23||row==41){
        vec2 gauge=q-vec2(0,44);
        float amount=uMenu.w;
        paint(dark,rect(gauge,vec2(189,11),10.));
        paint(brassColor,rect(gauge,vec2(184,7),5.));
        if(row==4){
            paint(jade,rect(gauge,vec2(65,7),2.));
            paint(cream,rect(gauge-vec2(360.*(amount-.5),0),vec2(5,10),3.));
        }else if(amount>.0){
            paint(jade,rect(gauge-vec2(180.*(amount-1.),0),vec2(180.*amount,6),3.));
        }
    }
}
void main(){
    vec2 uv=vUV.st,p=vec2(uv.x,1.-uv.y)*vec2(1280,720);
    c=sheetColor(uv);
    if(uTurn.x>=.999 && uMenu.x> -1.5){
        int row=int(uMenu.x+.5),ch=int(uTurn.z+.5);
        float beat=.5+.5*sin(uMenu.y*5.);
        bool ready=uMenu.z>.5;
        bool island=ch==3;
        bool building=ch<=1 && uFair.x>.5;
        if(island&&uFair.x>.5){
            theatre(p);
        }else{
            if(island){
                smallTag(p-vec2(112,680),16,82.);
                smallTag(p-vec2(1168,680),6,82.);
                if(row==0 && uGuide.x<0.)smallTag(p-vec2(1168,626),7,82.);
                if(uGuide.x>=0.){
                    vec2 arrow=uAim.zw;
                    arrow/=max(1.,max(abs(arrow.x)/548.,abs(arrow.y)/233.));
                    vec2 d=p-vec2(640,360)-arrow;
                    pointHere(d+vec2(0,5),beat,true);
                    if(abs(d.x)<102. && abs(d.y)<26.){
                        pennant(d,78.,jade);
                        paint(cream,label(d*1.14,40+int(uGuide.x)));
                    }
                }
                if(uGuide.z>.5)row=63;
            }else{
                smallTag(p-vec2(1138,ch==2?21:34),8,116.);
                vec2 q=p-uAim.xy;
                if(ch==0){
                    smallTag(p-vec2(112,34),9,78.);
                    for(int i=0;i<7;i++)stamp(p-vec2(220+24*i,34),8.,i<int(uMenu.w)?cinnabar:cream);
                    q.x=p.x-clamp(uAim.x,43.,1235.);
                    if(!building && uFair.y>.5){
                        for(int i=0;i<2;i++){
                            vec2 d=p-(i==0?uGuide.xy:uGuide.zw);
                            float rim=abs(length(d)-(uFair.z>.5?9.:13.));
                            paint(dark,edgeAA(rim-3.1));
                            paint(i==0?butter:vec3(.50,1.,.91),edgeAA(rim-1.7));
                            paint(cream,edgeAA(length(d)-2.));
                        }
                    }
                }
                if(ch==2)q.y+=76.;
                if(ch==1 && row==33)q.y+=66.;
                if(building)workbench(p,ch==0,beat);
                else pointHere(q,beat,ready);
            }
            bool lift=island && uAim.x>685.;
            vec2 center=vec2(ch==1?687.:640.,island?(lift?103.:665.):ch==0?104.:ch==1?38.:141.);
            vec2 q=p-center;
            if(ch==1)q*=1.11;
            if(island && uAim.y<.35 && !lift)q=(p-vec2(640.,680.))*1.10;
            taskCard(q,row,ready,beat);
            if(island && uHand.w>=0. && uGuide.w>=3.){
                vec2 h=q-vec2(-247.,-43.);
                float gap=uHand.z>.5?5.:16.;
                for(int k=-1;k<=1;k+=2){
                    vec2 finger=h-vec2(k*gap,0.);
                    paint(dark,edgeAA(length(finger)-10.));
                    paint(k==1?vec3(.5,.94,.83):butter,edgeAA(length(finger)-7.5));
                }
            }
        }
    }
    // One fine paper grain covers the figures, paint, props and typesetting.
    float grain=fract(52.982*(fract(dot(floor(p),vec2(.06711,.005837)))));
    float v=dot(uv-.5,uv-.5);
    c*=vec3(1.016,.993,.957)*(1.-.19*v);
    c+=vec3(.013,.006,.005)+(grain-.5)*.042;
    fragColor=TDOutputSwizzle(vec4(c,1.));
}

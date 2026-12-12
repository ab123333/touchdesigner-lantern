// Local paper coordinates. Feet at (0,0), y down. Draw to a premultiplied TOP.
uniform vec4 uWalkCat;   // time, travel phase, stride weight, yaw
uniform vec4 uBodyCat;   // airborne, rise, landing, forward lean
uniform vec4 uMoodCat;   // gaze, crouch, push, alarm
uniform vec4 uPawCat;    // interaction target xy, contact weight, pull clock
uniform vec4 uActCat;    // slash clock, direction, dash clock, throwing
uniform vec4 uSceneCat;  // scene, delight, bounce, recoil
uniform vec4 uFlowCat;   // trailing yaw, dash, cloth drag, stop
uniform vec4 uStyleCat;
out vec4 fragColor;
const vec3 lineInk=vec3(.187,.097,.069), fur=vec3(.996,.665,.209);
const vec3 cuff=vec3(1.,.899,.684), rust=vec3(.807,.182,.082);
const vec3 tea=vec3(.079,.315,.333), stripe=vec3(.505,.215,.092);
vec4 paint;
vec2 p;
float age,phase,run,yaw,facing,air,rise,compress,lean,reach,dash,drag,joy,scared,attack,throwMix;
bool mapView,night;
mat2 turn(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float ellipse(vec2 q,vec2 r){return (length(q/r)-1.)*min(r.x,r.y);}
float seg(vec2 q,vec2 a,vec2 b){
    vec2 d=b-a;
    return length(q-a-d*clamp(dot(q-a,d)/max(.001,dot(d,d)),0.,1.));
}
void tint(float d,vec3 c){
    float k=1.-smoothstep(-.51,.51,d);
    paint=mix(paint,vec4(c,1.),k);
}
void edge(float d,vec3 c,float thick){tint(d-thick,lineInk);tint(d,c);}
void tile(vec2 q,vec2 center,vec2 halfSize,vec3 light){
    if(any(greaterThan(abs(q),halfSize)))return;
    vec2 st=(q+center)/256.;
    vec4 s=texture(sTD2DInputs[0],vec2(st.x,1.-st.y));
    paint=vec4(s.rgb*light,s.a)+paint*(1.-s.a);
}
vec2 curve(vec2 a,vec2 b,vec2 c,vec2 d,float f){
    float h=1.-f;
    return h*h*h*a+3.*h*h*f*b+3.*h*f*f*c+f*f*f*d;
}
void tail(vec2 hip){
    float side=uFlowCat.x*facing;
    float sway=sin(age*3.2-.6)*11.+sin(phase-.8)*run*8.;
    vec2 a=hip+vec2(-11,2);
    vec2 b=a+vec2(-57.*side,22.+sway*.6);
    vec2 c=a+vec2(-99.*side-10.,-58.+sway+drag*10.);
    vec2 d=a+vec2((-60.-30.*drag)*side,-80.+sway+drag*24.+rise*13.);
    vec2 last=a;
    float distance=1000.,along=0.;
    for(int i=1;i<=17;i++){
        float u=float(i)/17.;
        vec2 pt=curve(a,b,c,d,u), v=pt-last;
        float k=clamp(dot(p-last,v)/max(.001,dot(v,v)),0.,1.);
        float f=u+(k-1.)/17.;
        float r=length(p-last-k*v)-mix(6.,13.6,smoothstep(.04,.81,f));
        if(r<distance){distance=r; along=f;}
        last=pt;
    }
    float bars=smoothstep(.45,.55,fract(along*4.35+.18));
    vec3 color=mix(fur,stripe,max(bars,step(.92,along)));
    edge(distance,color*(1.-.17*smoothstep(-6.,0.,distance)),2.7);
}
void scarf(vec2 start){
    for(int i=0;i<2;i++){
        float j=float(i);
        float wave=sin(age*5.+j+phase*.52)*7.;
        vec2 a=start-vec2(16,0),b=a-vec2(34.,12.+dash*14.);
        vec2 d=a+vec2(-59.-drag*29.+j*12.,9.+wave-17.*drag+19.*j+rise*18.);
        vec2 c=d+vec2(17.,-21.+sin(age*6.+j)*14.);
        vec2 prev=a;
        float dist=999.;
        for(int n=1;n<=9;n++){
            float f=float(n)/9.;
            vec2 v=curve(a,b,c,d,f);
            dist=min(dist,seg(p,prev,v)-mix(8.,.5,smoothstep(.68,1.,f)));
            prev=v;
        }
        edge(dist,mix(rust,vec3(.62,.121,.055),j*.83),2.);
        if(j==0)tint(abs(dist+3.)-.55,vec3(.98,.40,.136));
    }
}
void leg(vec2 hip,float side){
    float stride=sin(phase)*side, recovery=max(0.,cos(phase)*side);
    float drive=run*(1.-air);
    float extent=mapView?37.:uSceneCat.x<.5?48.:35.;
    // The planted paw travels backwards in proportion to horizontal distance.
    float contact=asin(clamp(stride,-1.,1.))*.63662;
    stride=mix(contact,stride,smoothstep(0.,.55,recovery));
    vec2 root=hip+vec2(side*9.,-2.);
    vec2 ankle=vec2(side*mix(17.,3.,drive)+stride*extent*drive,-13.-recovery*drive*23.);
    ankle=mix(ankle,vec2(side*24.-7.,-17.-max(0.,side*rise)*16.),air);
    ankle=mix(ankle,vec2(side*35.-8.,-22.-5.*side),dash);
    ankle.x+=side*(12.*uMoodCat.y+attack*14.);
    vec2 delta=ankle-root;
    vec2 bend=vec2(delta.y,-delta.x)/max(length(delta),.1);
    vec2 knee=(root+ankle)*.5+bend*min(17.,sqrt(max(0.,440.-.25*dot(delta,delta))));
    vec3 shade=side<0.?vec3(.80,.72,.69):vec3(1.);
    float d=min(seg(p,root,knee)-9.,seg(p,knee,ankle)-7.);
    edge(d,vec3(.404,.212,.105)*shade,2.3);
    float a=-.49*stride*drive+.53*recovery*drive+air*(.17-.44*rise*side)+.42*dash;
    tile(turn(-a)*(p-ankle)*1.08,vec2(162,110),vec2(26,18),shade);
}
void arm(vec2 shoulder,vec2 paw,float side){
    vec2 elbow=(shoulder+paw)*.5+vec2(-4.,7.)*(1.-reach);
    vec3 shade=side<0.?vec3(.89,.80,.74):vec3(1.);
    float sleeve=min(seg(p,shoulder,elbow)-10.5,seg(p,elbow,paw)-8.);
    edge(sleeve,cuff*shade,2.4);
    vec2 wrist=mix(elbow,paw,.61),v=normalize(paw-elbow+vec2(.01));
    vec2 n=vec2(-v.y,v.x);
    edge(seg(p,wrist-n*8.,wrist+n*8.)-3.,vec3(.98,.753,.433)*shade,1.6);
}
void paw(vec2 pos){
    vec2 q=p-pos;
    edge(min(ellipse(q,vec2(10,9)),length(q-vec2(6,-6))-4.),fur,2.15);
    tint(seg(q,vec2(-3,4),vec2(-3,8))-.8,stripe);
    tint(seg(q,vec2(2,5),vec2(2,8))-.8,stripe);
}
void face(vec2 center,float tilt){
    bool front=abs(yaw)<.43;
    float look=uMoodCat.x;
    vec2 q=turn(-tilt)*(p-center)/(mapView?1.09:1.);
    vec2 origin=vec2(64,front?183:62);
    if(any(greaterThan(abs(q),vec2(62,60))))return;
    tile(q,origin,vec2(59,59),vec3(1.));
    float blink=1.-smoothstep(.024,.090,abs(mod(age+.85,3.71)-1.6));
    float focus=max(attack,max(dash,throwMix));
    float nose=front?0.:26.;
    for(int i=-1;i<=1;i+=2){
        float side=float(i);
        vec2 eye=front?vec2(18.*side,-3.):vec2(side<0.?5.:37.,side<0.?-4.:-8.);
        vec2 e=turn(.17)*(q-eye);
        float radius=front||side<0.?9.5:6.8;
        float shut=max(blink,smoothstep(.62,1.,joy));
        float height=mix(11.+scared*2.,1.1,shut);
        if(shut<.82){
            float iris=ellipse(e,vec2(radius,height));
            edge(iris,vec3(1.,.944,.80),1.7);
            vec2 pupil=e-vec2(front?yaw*6.:radius*.38,-look*3.);
            tint(max(iris,ellipse(pupil,vec2(radius*.65,height*.88))),lineInk);
            if(height>6.)tint(length(pupil-vec2(1,-4))-1.6,vec3(1.));
        }else{
            tint(seg(e,vec2(-6,2),vec2(0,-1))-1.55,lineInk);
            tint(seg(e,vec2(0,-1),vec2(6,2))-1.55,lineInk);
        }
        vec2 brow=e+vec2(0.,17.+3.*scared);
        tint(seg(brow,vec2(-6,side*focus*4.),vec2(6,-side*focus*4.-1.))-1.8,lineInk);
        vec2 whisk=vec2(front?side*28.:side<0.?-13.:44.,14.);
        for(int j=0;j<2;j++){
            vec2 w=q-whisk-vec2(0,j*4);
            tint(seg(w,vec2(0),vec2(side*(side<0.?24.:15.),-5.+float(j*10)))-.85,lineInk);
        }
    }
    vec2 m=q-vec2(nose,14);
    if(attack+joy+scared>.38){
        float gape=4.+6.*max(attack,max(joy,scared));
        float opening=max(ellipse(m-vec2(-1,3),vec2(8.,gape)),-m.y);
        tint(opening,lineInk);
        tint(max(opening+1.,length(m-vec2(0,gape+3.))-5.),rust);
    }else{
        tint(max(abs(length(m+vec2(5,1))-5.7)-1.,-m.y),lineInk);
        tint(max(abs(length(m-vec2(5,-1))-5.7)-1.,-m.y),lineInk);
    }
}
void knife(vec2 pos,float angle){
    vec2 q=turn(-angle)*(p-pos);
    edge(seg(q,vec2(-8,0),vec2(18,0))-3.8,stripe,1.8);
    float u=clamp((q.x-18.)/58.,0.,1.);
    float d=max(abs(q.y+5.*u*u)-7.*(1.-pow(u,2.6)),max(18.-q.x,q.x-76.));
    edge(d,q.y<0.?vec3(1.,.97,.82):vec3(.91,.68,.33),1.85);
    edge(seg(q,vec2(15,-8),vec2(15,8))-2.,fur,1.7);
}
void lamp(vec2 pos){
    vec2 q=turn(.19*sin(phase)*run+.07*sin(age*3.))*(p-pos);
    tint(seg(q,vec2(0),vec2(0,18))-1.6,lineInk);
    edge(ellipse(q-vec2(0,31),vec2(12,15)),vec3(1.,.51,.11),2.);
    tint(ellipse(q-vec2(0,31),vec2(7,12)),vec3(1.,.914,.49));
    tint(seg(q,vec2(-7,17),vec2(7,17))-2.,lineInk);
    tint(seg(q,vec2(-6,45),vec2(6,45))-2.,lineInk);
    tint(seg(q,vec2(0,47),vec2(0,55))-1.8,rust);
}
vec3 frameAt(sampler2D atlas,float i,vec2 st){
    vec2 uv=(vec2(mod(i,4.),floor(i/4.))+.02+.96*st)/vec2(4.,3.);
    return texture(atlas,vec2(uv.x,1.-uv.y)).rgb;
}
void glow(sampler2D atlas,float f,vec2 st){
    if(f<0.||f>1.||any(greaterThan(abs(st-.5),vec2(.5))))return;
    vec3 v=mix(frameAt(atlas,floor(11.*f),st),frameAt(atlas,ceil(11.*f),st),fract(11.*f));
    v=max(vec3(0),v-vec3(.01,.015,.025));
    float lum=max(v.r,max(v.g,v.b));
    paint.rgb+=v;
    paint.a=max(paint.a,min(1.,lum*1.15));
}
void main(){
    age=uWalkCat.x; phase=uWalkCat.y; run=uWalkCat.z; yaw=uWalkCat.w;
    facing=yaw<0.?-1.:1.;
    air=uBodyCat.x; rise=uBodyCat.y; lean=uBodyCat.w;
    reach=uPawCat.z; joy=uSceneCat.y; scared=uMoodCat.w;
    dash=uFlowCat.y; drag=uFlowCat.z;
    mapView=uSceneCat.x>2.5; night=abs(uSceneCat.x-2.)<.1;
    float swing=uActCat.x;
    attack=swing<0.?0.:smoothstep(0.,.29,swing)*(1.-smoothstep(.61,1.,swing));
    throwMix=sin(3.14159*uActCat.w);
    compress=sin(uBodyCat.z*3.14159)+1.65*uMoodCat.y;
    paint=vec4(0);
    p=(vec2(vUV.x,1.-vUV.y)*vec2(480,360)-vec2(240,314))*vec2(facing,1.);
    p.y+=uSceneCat.z;
    float stepBob=abs(sin(phase))*run*(1.-air);
    float breathe=sin(age*3.6)*1.75*(1.-run);
    vec2 hip=vec2(-3.*uFlowCat.w,-40.+10.*compress-5.*stepBob+6.*dash);
    vec2 chest=hip+vec2(26.*lean+7.*attack,-25.+5.*compress+breathe);
    float angle=lean+.19*attack+.15*uMoodCat.y-.17*uSceneCat.w;
    vec2 neck=chest+turn(angle)*vec2(0,-23.);
    vec2 head=neck+turn(angle)*vec2(4.,-37.+4.*compress+3.*dash);
    float pitch=-uActCat.y*1.44;
    if(!mapView)glow(sTD2DInputs[2],uActCat.z,(p-vec2(-90.,-63.))/vec2(292.,210.)+.5);
    if(uStyleCat.x>.5){
        vec4 figure=texture(sTD2DInputs[3],vUV.st);
        float outline=0.;
        for(int k=0;k<8;k++){
            float a=float(k)*.785398;
            vec2 offset=vec2(cos(a),sin(a))*vec2(3.7/800.,3.7/600.);
            outline=max(outline,texture(sTD2DInputs[3],vUV.st+offset).a);
        }
        paint=mix(paint,vec4(lineInk,1.),outline);
        paint=figure+paint*(1.-figure.a);
        if(swing>=0.){
            vec2 arcPoint=turn(-pitch)*(p-vec2(0,-81));
            glow(sTD2DInputs[1],(swing-.10)/.90,(arcPoint-vec2(101,3))/vec2(152,180)+.5);
        }
    }else{
    tail(hip);
    scarf(neck);
    leg(hip,-1.);
    leg(hip,1.);
    vec2 armRoot=chest+vec2(15.,-10.);
    vec2 target=armRoot+vec2(15.+21.*sin(phase)*run,25.-15.*run*abs(sin(phase)));
    target=mix(target,armRoot+vec2(30.,-15.*rise),air);
    target=mix(target,armRoot+vec2(-33.,21.),dash);
    if(night)target=mix(target,vec2(46.+sin(phase)*run*8.,-72.+breathe),.9);
    target=mix(target,uPawCat.xy,reach);
    if(uActCat.w>0.)target=mix(target,armRoot+vec2(51.,-20.),throwMix);
    float arc=mix(-1.25,.76,smoothstep(.10,.8,swing))+pitch;
    if(swing>=0.){
        float windup=1.-smoothstep(.0,.36,swing);
        target=mix(target,armRoot+turn(arc*.75+pitch*.25)*vec2(53.,0),attack);
        target+=vec2(13.,-22.)*windup;
    }
    arm(armRoot,target,-1.);
    if(night)lamp(mix(target,chest+vec2(-30.,3.),uMoodCat.z));
    paw(target);
    tile(turn(-angle)*(p-chest),vec2(164,51),vec2(36,39),vec3(1.));
    vec2 nearShoulder=chest+vec2(-18.,-12.);
    vec2 book=chest+vec2(-23.-7.*run+3.*cos(phase)*run,7.+3.*sin(phase)*run);
    vec2 glove=book+vec2(-5.,-4.);
    if(uMoodCat.z>.05){
        book=mix(book,chest+vec2(-32.,-4.),uMoodCat.z);
        glove=mix(glove,target+vec2(-7.,11.),uMoodCat.z);
    }
    arm(nearShoulder,glove,1.);
    tile(turn(.36+.12*run*sin(phase)+.25*dash)*(p-book),vec2(224,43),vec2(23,33),vec3(1.));
    paw(glove);
    vec2 knot=turn(-angle)*(p-neck);
    edge(ellipse(knot,vec2(32,11)),rust,2.3);
    tint(seg(knot,vec2(-18.,6.),vec2(11.,1.))-1.25,vec3(1.,.42,.15));
    face(head,angle*.56-.09*uMoodCat.x+.039*sin(phase)*run-.06*rise);
    if(uMoodCat.z>.15){
        arm(nearShoulder,glove,1.);
        paw(glove);
    }
    if(swing>=0.){
        knife(target,arc);
        paw(target);
        vec2 arcPoint=turn(-pitch)*(p-vec2(0,-81));
        glow(sTD2DInputs[1],(swing-.10)/.90,(arcPoint-vec2(101,3))/vec2(152,180)+.5);
    }else if(reach>.55 || throwMix>.15){
        paw(target);
    }
    }
    if(paint.a>.01){
        float grain=fract(sin(dot(floor(p*1.25),vec2(85.12,57.31)))*1537.33)-.5;
        paint.rgb*=1.+.084*grain;
        paint.rgb+=vec3(.32,.086,.02)*uSceneCat.w*paint.a;
    }
    fragColor=TDOutputSwizzle(paint);
}

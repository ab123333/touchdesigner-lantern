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
    vec2 tex=(p+vec2(x,32+64*i))/vec2(1024.,4096.);
    return texture(sTD2DInputs[2],vec2(tex.x,1.-tex.y)).r;
}
void smallTag(vec2 q,int i,float width){
    paint(dark,.94*rect(q,vec2(width,19),15.));
    paint(cream,maskAt(q,i,820.,width));
}
void main(){
    vec2 uv=vUV.st,p=vec2(uv.x,1.-uv.y)*vec2(1280,720);
    c=sheetColor(uv);
    if(uTurn.x>=.999){
        int row=int(uMenu.x+.5),ch=int(uTurn.z+.5);
        float beat=.5+.5*sin(uMenu.y*5.);
        bool near=uMenu.z>.5;
        bool island=ch==3;
        if(island){
            smallTag(p-vec2(90,687),6,77.);
            smallTag(p-vec2(1194,687),7,68.);
        }else{
            smallTag(p-vec2(1161,ch==1?91:25),8,110.);
            vec2 q=p-uAim.xy;
            if(ch==0){
                smallTag(p-vec2(87,31),9,74.);
                for(int i=0;i<6;i++){
                    vec2 d=p-vec2(185+27*i,31);
                    float r=dot(abs(d),vec2(1));
                    paint(dark,1.-smoothstep(11.,12.,r));
                    paint(i<int(uMenu.w)?butter:cream,1.-smoothstep(7.,8.,r));
                }
            }
            if(ch==0 && uAim.x>1235.) q.x=p.x-1235.;
            if(ch==0 && uAim.x<43.) q.x=p.x-43.;
            float r=length(q);
            float d=abs(r-24.-5.*beat);
            paint(dark,.8*(1.-smoothstep(2.,4.,d)));
            paint(near?butter:cream,1.-smoothstep(1.5,2.2,d));
            q.y+=55.+beat*7.;
            float tip=max(abs(q.x)-11.+q.y*.86,abs(q.y)-9.);
            paint(dark,1.-smoothstep(2.,4.,tip));
            paint(near?butter:cream,1.-smoothstep(0.,1.,tip));
        }
        // Leave the lower third open for the traveller and all interaction targets.
        bool lift=island && uAim.x>685.;
        vec2 center=vec2(640,island?(lift?111.:662.):ch==0?106.:ch==1?122.:144.);
        vec2 q=p-center;
        if(island && uAim.y<.35 && !lift){
            // The dock and the character stay visible in overview mode.
            q=(p-vec2(640.,687.))*1.25;
        }
        float meter=uMenu.w;
        if(abs(q.x)<342. && abs(q.y)<65.){
            paint(dark,.4*rect(q-vec2(1,5),vec2(327,39),22.));
            paint(dark,rect(q,vec2(327,39),22.));
            paint(cream,rect(q,vec2(324,36),19.));
            paint(dark,rect(q,vec2(322,34),17.));
            vec2 b=q+vec2(226,1.+1.7*beat);
            paint(vec3(.63,.25,.086),rect(b-vec2(0,4),vec2(89,26),13.));
            paint(near?mix(butter,vec3(1.,.86,.36),beat):cream,rect(b,vec2(89,26),13.));
            paint(dark,maskAt(b,row,88.,87.));
            paint(cream,maskAt(q-vec2(92,-1),row,411.,228.));
            if(row==4||row==6||row==23||row==41){
                vec2 gauge=q-vec2(0,46);
                paint(dark,rect(gauge,vec2(189,11),10.));
                if(row==4){
                    paint(vec3(.39,.89,.53),rect(gauge,vec2(64,6),3.));
                    paint(cream,rect(gauge-vec2(360.*(meter-.5),0),vec2(5,10),3.));
                }else{
                    paint(butter,rect(gauge-vec2(180.*(meter-1.),0),vec2(180.*meter,6),4.));
                }
            }
        }
    }
    fragColor=TDOutputSwizzle(vec4(c,1.));
}

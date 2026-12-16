uniform vec4 uKnight;
uniform vec4 uStage;
uniform vec4 uLight;
uniform vec4 uMeta;
uniform vec4 uHint;
uniform vec4 uJoin;  // installed plank bits and placement mode
out vec4 fragColor;

const vec2 canvas=vec2(1280.,720.);
const vec3 cream=vec3(.99,.86,.66);
const vec3 amber=vec3(.96,.67,.39);
const vec3 ink=vec3(.138,.071,.068);
vec2 p;
vec3 color;

void paint(vec3 pigment,float opacity){
    color=mix(color,pigment,clamp(opacity,0.,1.));
}
float box(vec2 point,vec2 lo,vec2 hi){
    vec2 d=max(lo-point,point-hi);
    return 1.-smoothstep(-.6,.6,max(d.x,d.y));
}

float lineDistance(vec2 point,vec2 a,vec2 b){
    vec2 edge=b-a;
    float t=clamp(dot(point-a,edge)/max(1e-5,dot(edge,edge)),0.,1.);
    return length(point-a-edge*t);
}

float mask(float d){
    return 1.-smoothstep(-.72,.72,d);
}
float halo(vec2 origin,vec2 size){
    vec2 q=(p-origin)/size;
    return exp(-dot(q,q));
}

void shadowCue(float phase){
    if(phase<5.||phase>=8.)return;
    vec2 target=phase==5.?vec2(1042.,298.):vec2(1165.,169.+19.*uLight.z);
    float confirm=max(uStage.w,step(7.,phase));
    vec2 hand=uKnight.xy+vec2(45.*uKnight.z,-96.+56.*uLight.z);
    vec2 paw=uLight.xy+(hand-uLight.xy)*1.60+vec2(-190.,-106.);
    vec2 q=p-target;
    // Gold on the latch, light along the path, jade when the grip has registered.
    vec3 dye=mix(vec3(1.,.68,.17),vec3(.49,1.,.84),confirm);
    if(paw.x>=919. && paw.x<=1241. && paw.y<371.){
        float gap=length(paw-target);
        float d=lineDistance(p,paw,target);
        float dash=mask(abs(mod(length(q),10.)-5.)-1.4);
        paint(ink,.66*mask(d-1.6)*dash*smoothstep(24.,54.,gap));
        paint(cream,.9*mask(d-.69)*dash*smoothstep(24.,54.,gap));
        float cursor=length(p-paw);
        paint(ink,mask(cursor-5.1));
        paint(dye,mask(cursor-3.35));
    }
    float d=dot(abs(q),vec2(1.));
    paint(ink,mask(d-10.4));
    paint(dye,mask(d-7.75));
    paint(ink,mask(d-3.7));
    paint(cream,mask(d-2.)*.95);
    paint(dye,.24*halo(target,vec2(20.,16.)));
}
vec4 hero(vec2 point,vec2 foot){

    vec2 st=((point-foot)*1.59+vec2(240,314))/vec2(480,360);
    if(any(greaterThan(abs(st-.5),vec2(.5))))return vec4(0.);
    return texture(sTD2DInputs[2],vec2(st.x,1.-st.y));
}
float textMask(vec2 dest,vec2 source,vec2 size){
    vec2 q=p-dest;
    if(any(lessThan(q,vec2(0.)))||any(greaterThanEqual(q,size)))return 0.;
    vec2 uv=(source+q)/1024.;
    return texture(sTD2DInputs[0],vec2(uv.x,1.-uv.y)).r;
}
void titleRibbon(){
    if (p.y>76. || p.x>388.) return;
    vec2 q=p-vec2(174.,38.);
    float notch=13.-.6*abs(q.y);
    float d=max(abs(q.y)-23.,max(-q.x-165.,q.x-203.+notch));
    paint(ink,.54*(1.-smoothstep(2.,6.,d-1.)));
    paint(vec3(.16,.075,.083),1.-smoothstep(-.7,.7,d));
    paint(amber,.62*(1.-smoothstep(.35,1.27,abs(d+3.8))));
    vec2 j=p-vec2(31.,38.);
    float t=max(abs(j.x)-13.5,max(-j.y-29.,j.y-30.+.6*(12.-abs(j.x))));
    paint(ink,1.-smoothstep(.5,2.,t));
    paint(vec3(.71,.187,.104)*(1.-.18*smoothstep(3.,13.,abs(j.x))),1.-smoothstep(-.7,.7,t));
    float moon=max(length(j)-8.5,7.8-length(j-vec2(4.,-3.)));
    paint(cream,1.-smoothstep(-.7,.7,moon));
    paint(cream,1.-smoothstep(1.6,3.1,dot(abs(j-vec2(4.,-4.)),vec2(1.))));
    paint(cream,textMask(vec2(55.,23.),vec2(0.,0.),vec2(298.,33.)));
}
void hud(){
    titleRibbon();
    // A small drawcord under the tray gives immediate feedback if the cat steps off.
    if(uStage.x==3. || uStage.x==1.){
        vec2 start=uStage.x==3.?vec2(656.,uStage.z+21.):vec2(114.,655.);
        vec2 q=p-start;
        float t=uHint.x;
        float track=lineDistance(q,vec2(0.),vec2(101.,0.));
        paint(ink,mask(track-4.2)*.94);
        paint(amber,mask(track-2.25)*mask(q.x-t*101.));
        float bead=dot(abs(q-vec2(101.*t,0.)),vec2(1.));
        paint(ink,mask(bead-7.5));
        paint(cream,mask(bead-5.35));
    }
}
// Swatch lettering, paper scenery, actor silhouette, then depth-tested models.
vec4 sampleStage(vec2 pixel){
    vec2 st=pixel/canvas;
    return texture(sTD2DInputs[3],vec2(st.x,1.-st.y));
}
float fiber(vec2 x){return fract(52.982*fract(dot(x,vec2(.06711,.005837))));}
void main(){
    p=vec2(vUV.x,1.-vUV.y)*canvas;
    vec4 frame=sampleStage(p);
    vec3 scene=texture(sTD2DInputs[1],vUV.st).rgb;
    float coverage=smoothstep(.004,.32,frame.a);
    color=frame.rgb;
    float z=(frame.a-.5)*3000.;
    float age=uMeta.x;
    float contour=0.,contact=0.,rim=0.,shadow=0.,edge=0.;
    vec2 toLamp=normalize(uLight.xy-p+vec2(.01));
    vec2 offset=vec2(3.,6.)-toLamp*3.5;
    vec3 bloom=vec3(0);
    for(int i=0;i<8;i++){
        float a=6.283185*float(i)/8.;
        vec2 d=vec2(cos(a),sin(a));
        vec4 s=sampleStage(p+d*1.4);
        float diff=(s.a-frame.a)*3000.;
        contour=max(contour,smoothstep(29.,116.,diff));
        float cut=smoothstep(41.,132.,-diff);
        rim=max(rim,cut*max(0.,dot(d,toLamp)));
        edge=max(edge,cut*max(0.,dot(d,normalize(vec2(.35,.92)))));
        float depth=sampleStage(p-offset+d*3.7).a;
        shadow+=.125*smoothstep(.04,.21,depth-frame.a);
        vec4 b=sampleStage(p+d*7.);
        float dist=(b.a-frame.a)*3000.;
        contact+=smoothstep(9.,58.,dist)*(1.-smoothstep(170.,385.,dist));
        bloom+=max(b.rgb-.76,0.)*.024;
    }
    color*=1.-.04*contact;
    color=mix(color,vec3(.066,.029,.047),.52*contour);
    // Warm paper core and a fine dark backing at the cut of a silhouette.
    float grit=fiber(floor(p));
    float side=sampleStage(p-vec2(1.35,2.25)).a;
    float ply=smoothstep(.07,.26,side-frame.a)*(1.-coverage);
    scene*=1.-shadow*.56;
    scene=mix(scene,vec3(.22,.084,.066)*(.85+.27*grit),ply*.81);
    color*=1.-shadow*.18;
    color=mix(color,vec3(.54,.262,.123),edge*(.105+.09*grit));
    color+=rim*vec3(.112,.06,.022);
    color=scene*(1.-coverage)+color;
    color+=bloom;
    if(uJoin.z<.5){
        // A cone through dusty air. The geometry depth masks the keeper,
        // the little traveller and any furniture in front of the light.
        float drop=uStage.x>=6.?smoothstep(245.,335.,uLight.y):0.;
        vec2 L=uLight.xy+vec2(0.,-4.+25.*drop);
        float u=clamp((p.x-L.x)/(1115.-L.x),0.,1.);
        float axis=mix(L.y,uStage.x>=5.?275.-.54*(L.y-210.):212.,u);
        float band=abs(p.y-axis);
        float beam=(1.-smoothstep(38.+u*106.,47.+u*132.,band));
        beam*=smoothstep(0.,.22,u)*(1.-smoothstep(.63,1.,u));
        beam*=1.-smoothstep(-350.,-35.,z);
        float dust=pow(fiber(floor((p+vec2(17.*age,8.*age))/2.)),114.);
        color+=vec3(.179,.087,.036)*beam*(.68+dust);
        float h=halo(L,vec2(90.,105.));
        float body=halo(L,vec2(46.,58.));
        color+=vec3(.18,.072,.015)*(h+body);
        color+=vec3(.32,.14,.045)*rim*halo(L,vec2(350.,358.));
        color+=vec3(.16,.052,.009)*halo(vec2(121,537),vec2(90,60))*(.72+.16*sin(9.*age));
        color+=vec3(.128,.050,.015)*halo(uKnight.xy-vec2(0,18),vec2(82,41));
        if(uJoin.w<.5){
            vec4 draw=hero(p,uKnight.xy);
            color=color*(1.-draw.a)+draw.rgb*vec3(1.,.90,.81);
        }
        shadowCue(uStage.x);
    }
    float vignette=dot(vUV.st-.5,vUV.st-.5);
    color*=1.02-.61*vignette;
    color=pow(max(color,vec3(.001)),vec3(1.04,1.10,1.07));
    // Warm rice-paper highlights, plum and indigo in the shadowed lacquer.
    color=mix(color,vec3(dot(color,vec3(.35,.53,.12))),.108);
    color=vec3(.012,.008,.019)+color*vec3(.993,1.,1.);
    color+=(grit-.5)*.014;
    if(uJoin.z<.5)hud();
    fragColor=TDOutputSwizzle(vec4(clamp(color,0.,1.),1.));
}

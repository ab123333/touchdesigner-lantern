// Input 0: full spread, input 1: printed lettering mask. Screen design is 1280 x 720.
uniform vec4 uTips, uGrip;
uniform vec4 uPage;  // current folio, completion bit mask, exit open, terminal state
uniform vec4 uPose;  // valid camera, active gesture, charge, high bell
uniform vec4 uPlay;  // controller connected, page turn, landing progress, time
out vec4 fragColor;

float box(vec2 p, vec2 a, vec2 b) {
    vec2 d = max(a-p,p-b);
    return 1.0-smoothstep(-0.6,0.6,max(d.x,d.y));
}
float disk(vec2 p, vec2 c, float r) {
    return 1.0-smoothstep(r-.65,r+.65,length(p-c));
}
float glyph(vec2 p, vec2 dest, vec2 origin, vec2 size) {
    vec2 local = p-dest;
    if (any(lessThan(local,vec2(0.))) || any(greaterThanEqual(local,size))) return 0.;
    vec2 uv = (origin+local)/vec2(1280,1024);
    return texture(sTD2DInputs[1], vec2(uv.x,1.-uv.y)).r;
}
float grain(vec2 p) {
    vec3 v=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    v+=dot(v,v.yzx+19.19);
    return fract((v.x+v.y)*v.z);
}
const vec3 ink=vec3(.16,.19,.205);
const vec3 letter=vec3(.31,.30,.275);
const vec3 red=vec3(.61,.225,.15);
const vec3 brass=vec3(.62,.46,.25);
const vec3 green=vec3(.16,.40,.36);
vec3 folio(vec2 p, vec3 under, int page) {
    // Transparent corner lettering keeps the stage continuous to all four edges.
    bool done = uPage.z > .5;
    bool sensed = uPose.x > .5;
    bool activePose = sensed && uPose.y > .5;
    vec3 cream = vec3(.985,.948,.834);
    vec3 lamp = vec3(.98,.75,.37);
    vec3 mint = vec3(.58,.88,.73);
    float leave = 1.-smoothstep(.015,.17,uPlay.y);
    float arrive = smoothstep(.18,.85,uPlay.z);
    float opacity = leave * arrive;
    vec3 col = under;
    float corner = exp(-pow(p.x/239.,2.)-pow(p.y/113.,2.));
    col = mix(col, vec3(.06,.12,.12), .69*corner);
    col = mix(col, cream, glyph(p,vec2(31,22),vec2(0,float(page*64)),vec2(185,61)));
    int seals = page==1?4:2;
    for(int i=0;i<4;i++) {
        if(i>=seals) break;
        vec2 c=vec2(38.+17.*float(i),90.);
        bool marked=(int(uPage.y+.5)&(1<<i))!=0;
        col=mix(col,marked?lamp:cream,(disk(p,c,4.8)-(marked?0.:disk(p,c,3.4)))*.95);
    }

    vec2 a = vec2(25,629), b = vec2(622,700);
    float panel = box(p,a,b);
    if(panel>0.) {
        vec3 backing = vec3(.075,.135,.132)+(grain(floor(p))-.5)*.017;
        col=mix(col,backing,.91*panel);
        col=mix(col,brass,.68*box(p,a,a+vec2(3,71)));
        col=mix(col,cream,.25*box(p,vec2(282,643),vec2(283,685)));
        bool shore = page==1 && (int(uPage.y+.5)&1)!=0;
        if(done || shore) {
            col=mix(col,lamp,glyph(p,vec2(48,640),vec2(0,done?417:500),vec2(197,32)));
            col=mix(col,cream,glyph(p,vec2(49,674),vec2(0,done?458:539),vec2(205,23)));
        } else {
            int pose=page==0?0:(page==1?1:(uPose.w>.5?0:2));
            int status=sensed?(activePose?2:1):0;
            vec3 accent=activePose?mint:(sensed?lamp:cream);
            vec2 lens=vec2(55,652);
            float cameraBody=box(p,lens+vec2(-11,-7),lens+vec2(11,8))-box(p,lens+vec2(-9,-5),lens+vec2(9,6));
            cameraBody+=box(p,lens+vec2(-6,-10),lens+vec2(1,-7));
            col=mix(col,accent,clamp(cameraBody+disk(p,lens,4.)-disk(p,lens,2.5),0.,1.));
            col=mix(col,cream,glyph(p,vec2(79,641),vec2(318,float(pose*48+7)),vec2(198,30)));
            col=mix(col,accent,glyph(p,vec2(79,675),vec2(263,220+float(status*25)),vec2(201,23)));
            col=mix(col,brass,.52*box(p,vec2(44,679),vec2(66,681)));
            col=mix(col,mint,box(p,vec2(44,678),vec2(44+22.*clamp(uPose.z,0.,1.),682)));
        }
        int action=done?(page==2?4:3):(shore?5:page);
        col=mix(col,cream,glyph(p,vec2(305,641),vec2(600,float(action*100)+2.),vec2(314,33)));
        col=mix(col,vec3(.87,.84,.73),glyph(p,vec2(306,675),vec2(600,float(action*100)+(uPlay.x>.5?38.:68.)),vec2(312,23)));
    }
    return mix(under,col,opacity);
}
vec3 endpaper(vec2 p, vec3 bg) {
    vec2 a=vec2(304,174),b=vec2(976,546);
    float sh=box(p-vec2(6,10),a-3.,b+3.);
    vec3 col=mix(bg,bg*.39,sh*.67);
    float cover=box(p,a,b);
    if(cover<=0.) return col;
    vec3 cream=vec3(.959,.924,.832)+(grain(floor(p))-.5)*.025;
    col=mix(col,cream,cover);
    col=mix(col,brass,.7*(box(p,a+12.,b-12.)-box(p,a+13.,b-13.)));
    col=mix(col,red,glyph(p,vec2(612,210),vec2(0,591),vec2(75,23)));
    col=mix(col,ink,glyph(p,vec2(320,255),vec2(0,637),vec2(640,77)));
    col=mix(col,letter,glyph(p,vec2(320,365),vec2(0,722),vec2(640,36)));
    col=mix(col,letter,glyph(p,vec2(320,403),vec2(0,765),vec2(640,30)));
    col=mix(col,red,glyph(p,vec2(320,479),vec2(0,uPlay.x>.5?883.:839.),vec2(640,30)));
    return col;
}
void main() {
    vec2 uv=vUV.st;
    vec2 p=vec2(uv.x,1.-uv.y)*vec2(1280,720);
    int page=clamp(int(uPage.x+.5),0,2);
    vec3 col=folio(p, texture(sTD2DInputs[0],uv).rgb,page);
    if(uGrip.x>.5){
        vec2 thumb=uTips.xy*vec2(1280,720), idx=uTips.zw*vec2(1280,720);
        vec3 thumbInk=vec3(1.,.74,.27), indexInk=vec3(.51,.98,.90);
        for(int i=0;i<2;i++){
            vec2 tip=i==0?thumb:idx;
            float radius=i==0?13.:8.;
            float edge=abs(length(p-tip)-radius);
            col=mix(col,ink,1.-smoothstep(2.,3.6,edge));
            col=mix(col,i==0?thumbInk:indexInk,1.-smoothstep(.7,1.8,edge));
        }
        if(uGrip.w>=0.)col=mix(col,vec3(1.,.97,.79),disk(p,(thumb+idx)*.5,3.));
    }
    if(uPage.w>.5) col=endpaper(p,col*.77);
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

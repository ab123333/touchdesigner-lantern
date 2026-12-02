// Input 0: full spread, input 1: printed lettering mask. Screen design is 1280 x 720.
uniform vec4 uPage;  // current folio, completion bit mask, exit open, terminal state
uniform vec4 uPose;  // valid camera, manual gesture, charge, high bell
uniform vec4 uPlay;  // controller connected, page turn, L1 pose assist, time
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
    // Print into the lower margin of the illustrated leaf. Its fold, shadows and
    // visible stack of sheets continue beneath the lettering on both sides.
    vec3 col=under, paper=under;
    p=vec2((p.x-32.)/.95,(p.y-552.)/.82+640.);
    if(p.y<637. || p.y>719.) return under;
    col=mix(col,brass,.38*(box(p,vec2(242,646),vec2(243,708))+box(p,vec2(599,654),vec2(600,700))+box(p,vec2(1115,646),vec2(1116,708))));
    // Small embossed binder's seal next to the chapter imprint.
    vec2 s=p-vec2(46,675);
    float stamp=box(s,vec2(-12,-17),vec2(12,17))-box(s,vec2(-10,-15),vec2(10,15));
    col=mix(col,red,stamp*.86);
    col=mix(col,red,glyph(p,vec2(35,664),vec2(0,547),vec2(23,29)));
    col=mix(col,ink,glyph(p,vec2(75,647),vec2(0,float(page*64)),vec2(165,63)));
    bool done=uPage.z>.5;
    int action=done?(page==2?4:3):page;
    int pose=page==0?0:(page==1?1:(uPose.w>.5?3:2));
    float ready=smoothstep(.65,.97,uPose.z);
    vec3 liveInk=mix(ink,green,ready);
    if(done) {
        col=mix(col,green,glyph(p,vec2(281,649),vec2(0,417),vec2(170,33)));
        col=mix(col,letter,glyph(p,vec2(282,684),vec2(0,458),vec2(200,23)));
    } else {
        col=mix(col,liveInk,glyph(p,vec2(270,643),vec2(259,float(pose*48)),vec2(325,45)));
        int aid=pose==0||pose==3?2:(pose==1?3:4);
        int status=uPlay.z>.5?7:(uPose.y>.5?5:(uPose.x>.5?(ready>.8?1:0):(uPlay.x>.5?6:aid)));
        col=mix(col,letter,glyph(p,vec2(329,686),vec2(263,220+float(status*25)),vec2(240,23)));
        col=mix(col,brass,.36*box(p,vec2(277,697),vec2(310,699)));
        col=mix(col,green,box(p,vec2(277,696),vec2(277+33.*clamp(uPose.z,0.,1.),700)));
    }
    col=mix(col,ink,glyph(p,vec2(674,648),vec2(600,float(action*100)),vec2(440,35)));
    col=mix(col,letter,glyph(p,vec2(675,685),vec2(600,float(action*100)+(uPlay.x>.5?38.:68.)),vec2(435,24)));
    col=mix(col,letter,glyph(p,vec2(1155,652),vec2(0,498),vec2(85,20)));
    int seals=page==1?1:2;
    for(int i=0;i<2;i++) {
        if(i>=seals) break;
        vec2 center=vec2(1177.+(float(i)-float(seals-1)*.5)*25.,690.);
        bool stamped=(int(uPage.y+.5)&(1<<i))!=0 || done;
        float outer=disk(p,center,8.);
        float inner=disk(p,center,6.);
        col=mix(col,stamped?red:brass,outer-(stamped?.08:1.)*inner);
        if(stamped) col=mix(col,paper,disk(p,center,1.8));
    }
    return mix(col,paper,smoothstep(0.,.16,uPlay.y)*(1.-smoothstep(.90,1.,uPlay.y)));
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
    if(uPage.w>.5) col=endpaper(p,col*.77);
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

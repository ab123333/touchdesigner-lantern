// Two painted planes. All motion is confined to individual ornaments and light.
uniform vec4 uKnight;
uniform vec4 uStage;
uniform vec4 uLight;
uniform vec4 uMeta;    // clock, yaw, zoom, inspect
uniform vec4 uCenter;  // pivot in stage units and camera slope
out vec4 fragColor;

float rice(vec2 pixel) {
    vec2 q = abs(2.*fract(pixel/417.)-1.);
    return clamp((texture(sTD2DInputs[2],vec2(.516,.484)+vec2(.468,-.468)*q).g-.875)*2.7+.50,0.,1.);
}
float softSpot(vec2 p,vec2 size) {
    vec2 q=p/size;
    return exp(-dot(q,q));
}
float edged(float x){
    return 1.-smoothstep(-.65,.65,x);
}
// SHADOW PLAY

// The lid stays where it was painted. A translucent ribbon travels up
// from the spout, getting wider and breaking into a second curl near the tip.
vec3 hearth(vec3 paint,vec2 p,float t) {
    vec2 tip=p-vec2(83.,356.);
    float v=-tip.y;
    float u=clamp(v/151.,0.,1.);
    if(abs(tip.x)<64. && u>0. && u<1.) {
        float x=tip.x + 8.*sin(u*3.6) - (4.+18.*u)*sin(10.5*u-t*1.9)
              + 7.*u*cos(18.*u-3.*t);
        float w=1.+u*(10.+4.*sin(14.*u-t*2.6));
        float flow=.22+.78*pow(.5+.5*cos(u*11.5-t*2.3),2.);
        float a=edged(abs(x)-w)*flow+.72*edged(abs(x-2.*w-2.)-.52*w)*u;
        float fade=smoothstep(.0,.06,u)*(1.-smoothstep(.32,.99,u));
        paint=mix(paint,vec3(.59,.30,.28),.36*a*fade);
    }
    vec2 h=p-vec2(146.,452.);
    float flutter=.5+.27*sin(t*8.)+.16*cos(t*15.8)+.07*sin(t*31.);
    paint+=vec3(.17,.044,.008)*softSpot(h,vec2(86.,65.))*flutter;
    if(abs(h.x)<44. && h.y>-58. && h.y<9.){
        float fire=0.;
        for(int i=0;i<5;i++){
            float j=float(i);
            float y=(-h.y+5.)/(24.+8.*sin(t*5.+j*4.)+5.*sin(t*8.9-j)+4.*mod(j,2.));
            float x=h.x-(j-2.)*12.+6.*y*y*sin(3.*j+t*5.4)+4.*sin(y*5.-t*4.+j)*y;
            float edge=edged(abs(x)-(1.-y)*(9.+3.*sin(7.*y+j+t*4.)));
            fire=max(fire,edge*smoothstep(.04,.22,y)*(1.-smoothstep(.65,1.02,y)));
        }
        paint=mix(paint,vec3(1.,.54,.11),fire*.76);
    }
    for(int i=0;i<4;i++){
        float j=float(i),s=fract(.44*t+.27*j);
        vec2 d=h-vec2(24.*sin(j*11.)+5.*sin(7.*s+j),-3.-37.*s);
        paint+=vec3(.91,.41,.09)*edged(length(d)-1.25)*sin(3.14159*s);
    }
    return paint;
}
// Slender votive strips move as rigid pieces on the two painted cord knots.
vec3 prayer(vec3 c, vec2 d, float clock) {
    if(abs(d.x)>25.||d.y< -5.||d.y>73.)return c;
    float a=.095*sin(1.65*clock)+.036*sin(2.83*clock);
    vec2 q=mat2(cos(a),-sin(a),sin(a),cos(a))*d;
    float cord=edged(abs(q.x)-.87)*edged(abs(q.y-8.)-9.);
    c=mix(c,vec3(.50,.25,.105),cord);
    float k=abs(q.x)+abs(q.y-20.);
    c=mix(c,vec3(.71,.35,.14),edged(k-6.)-edged(k-3.5));
    float l=max(abs(q.x)-3.8, max(24.-q.y,q.y-55.+(q.x>0.?5.:-2.)));
    c=mix(c,vec3(.32,.072,.088)+vec3(.108,.029,.025)*step(q.x,-1.),edged(l));
    return c;
}
// A second piece of printed card under the active props. In inspection
// mode the floor foreshortens with them, keeping the feet grounded.
vec3 floorPage(vec3 bg, vec2 v, float yaw) {
    float z=(v.y-638.+uCenter.y)/uCenter.w;
    vec2 map=mat2(cos(yaw),-sin(yaw),sin(yaw),cos(yaw))*vec2(v.x,z)+uCenter.xz;
    float dist=max(abs(map.x-640.)-676.,abs(map.y+145.)-425.);
    if(dist>4.)return bg;
    vec2 grain=vec2(map.x*.74,map.y*.33);
    vec2 seam=abs(mod(map+vec2(79.,39.),vec2(323.,189.))-vec2(161.5,94.5));
    vec3 base=vec3(.208,.109,.114)*(.90+.25*rice(grain));
    base+=vec3(.302,.124,.032)*softSpot(map-vec2(uLight.x,89.),vec2(181.,211.));
    base*=.61+.39*smoothstep(.7,4.6,min(seam.x,seam.y));
    base*=1.-.74*softSpot(map-vec2(406.,-209.),vec2(247.,150.));
    base*=1.-.68*softSpot(map-vec2(243.,-4.),vec2(237.,104.));
    base=mix(base,vec3(.49,.24,.094),edged(abs(dist)-1.6)*.63);
    float fade=(1.-smoothstep(-86.,2.,dist))*smoothstep(.04,.54,abs(yaw));
    return mix(bg,base,fade);
}
// The desk and cushion sit in front of the mounting posts in the painted room.
vec3 shelfPage(vec3 bg, vec2 card, vec2 wall, float yaw) {
    vec2 q=vec2(abs(card.x-1031.)-193.,card.y-424.);
    if(abs(q.x)>39.||q.y< -9.||q.y>203.)return bg;
    float foot=card.x>1031.?543.-.06*(wall.x-1190.):590.-.28*(wall.x-840.);
    float occlusion=smoothstep(foot-6.,foot,wall.y)*(1.-smoothstep(.03,.38,abs(yaw)));
    float m=1.-smoothstep(200.,204.,q.y);
    float post=edged(abs(q.x)-13.);
    vec3 col=vec3(.165,.079,.095)*(1.+.25*(rice(card)-.5));
    col*=.71+.29*smoothstep(4.,70.,q.y);
    col+=vec3(.079,.032,.017)*edged(abs(q.x+10.)-1.);
    col*=1.-.29*edged(abs(q.x-9.)-4.);
    float line=abs(q.x)-max(13.,min(32.,109.-1.06*q.y));
    col+=vec3(.069,.019,.014)*edged(abs(line)-.81);
    post=max(post,edged(line)*edged(q.y-91.));
    return mix(bg,col,(1.-occlusion)*m*post);
}
void main() {
    vec2 screen=vec2(vUV.x,1.-vUV.y)*vec2(1280.,720.);
    float t=uMeta.x, yaw=uMeta.y;
    float zoom=max(.8,uMeta.z);
    vec2 mid=vec2(640.,360.);
    // Rear cloth remains flat. A small rigid pan gives parallax behind the paper window.
    float z=max(1.,mix(1.,zoom,.5)+abs(sin(yaw))*.15);
    vec2 p=mid+(screen-mid)/z+vec2(-sin(yaw)*74.,0.)+.36*(uCenter.xy-mid);
    vec2 uv=clamp(p/vec2(1280.,720.),.001,.999);
    vec3 bg=texture(sTD2DInputs[0],vec2(uv.x,1.-uv.y)).rgb;
    bg=bg*vec3(1.10,1.12,1.12)+vec3(.017,.011,.024);
    bg=hearth(bg,p,t);
    bg=prayer(bg,p-vec2(126.,184.),t+.4);
    bg=prayer(bg,p-vec2(797.,141.),t);
    bg+=vec3(.132,.052,.015)*softSpot(p-uLight.xy,vec2(236.,185.));
    bg+=vec3(.13,.054,.018)*softSpot(p-vec2(uLight.x+36.,627.),vec2(177.,29.));
    bg*=1.-.69*softSpot(p-vec2(406.,599.),vec2(301.,26.));
    bg*=1.-.51*softSpot(p-vec2(230.,648.),vec2(220.,24.));
    // Inverse projection of a flat shoji at the rear of the traversable platform.
    vec2 v=(screen-mid)/zoom;
    if(uMeta.w>.5){
        bg*=1.-.64*smoothstep(.12,.69,abs(yaw))*smoothstep(455.,585.,p.y);
        bg=floorPage(bg,v,yaw);
    }
    float dz=-88.-uCenter.z;
    float x=(v.x+sin(yaw)*dz)/max(.22,cos(yaw));
    vec2 card=vec2(x,v.y-uCenter.w*(sin(yaw)*x+cos(yaw)*dz))+uCenter.xy;
    card.y-=88.*uCenter.w;
    vec3 backing=shojiPage(shelfPage(bg,card,p,yaw),card);
    if(uKnight.y>605.){
        float dx=uKnight.x-uCenter.x;
        float fz=125.-uCenter.z;
        vec2 foot=vec2(cos(yaw)*dx-sin(yaw)*fz,
            640.-uCenter.y+uCenter.w*(sin(yaw)*dx+cos(yaw)*fz-125.));
        backing*=1.-.89*softSpot(v-foot,vec2(32.,5.5));
    }
    if(uMeta.w>.5)backing*=mix(1.,.62,smoothstep(.06,.70,abs(yaw)));
    fragColor=TDOutputSwizzle(vec4(backing,1.));
}

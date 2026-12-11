// The front stays attached to the spine. A curled strip exposes its reverse print.
uniform vec4 uTurn; // progress, direction, destination, source
uniform vec4 uMenu; // open, selection
out vec4 fragColor;
// Preserve the 2:1 night scene inside the shared 16:9 window.
vec3 page(sampler2D scene, vec2 uv, float index) {
    if(index > 1.5) {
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
float typeMask(vec2 q, float row, vec2 size) {
    if(any(lessThan(q,vec2(0.)))||any(greaterThanEqual(q,size)))return 0.;
    return texture(sTD2DInputs[2],vec2(q.x/768.,1.-(row+q.y)/512.)).r;
}
float rect(vec2 p, vec2 halfSize) {
    vec2 d=abs(p)-halfSize;
    return 1.-smoothstep(-.7,.7,max(d.x,d.y));
}
void main() {
    vec2 uv=vUV.st, p=vec2(uv.x,1.-uv.y)*vec2(1280.,720.);
    vec3 c=sheetColor(uv);
    vec3 paper=vec3(.985,.913,.748), ink=vec3(.09,.18,.179), amber=vec3(.94,.695,.35);
    if(uMenu.x>.5) {
        c*=.48;
        vec2 d=p-vec2(640,360);
        c=mix(c,ink,rect(d,vec2(359,133)));
        c=mix(c,amber,rect(d,vec2(351,125))-rect(d,vec2(350,124)));
        c=mix(c,paper,typeMask(d+vec2(360,104),0.,vec2(720,48)));
        for(int i=0;i<3;++i){
            vec2 q=d-vec2((float(i)-1.)*216.,0.);
            bool selected=int(uMenu.y+.5)==i;
            c=mix(c,selected?paper:vec3(.145,.258,.241),rect(q,vec2(102.,39.)));
            c=mix(c,selected?ink:paper,typeMask(q+vec2(102,24),52.+float(i)*50.,vec2(204,48)));
        }
        c=mix(c,amber,typeMask(d+vec2(360,-68),208.,vec2(720,34)));
    } else if(uTurn.x>=1.) {
        vec2 origin=uTurn.z>1.5 ? vec2(1080,4) : vec2(1076,0);
        if(uTurn.z>0.5 && uTurn.z<1.5) origin=vec2(650,26);
        vec2 q=p-origin;
        c=mix(c,ink,.77*rect(q-vec2(90,16),vec2(90.,15.)));
        c=mix(c,paper,typeMask(q,250.,vec2(180,32)));
    }
    fragColor=TDOutputSwizzle(vec4(c,1.));
}

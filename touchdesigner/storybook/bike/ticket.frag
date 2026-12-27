// The live Web Render supplies the entire flight, right through to street level.
uniform vec4 uBike;   // loading state, input layout, hold help, collected bell
uniform vec4 uPulse;  // request age, hold to reload, opening controls, homecoming
out vec4 fragColor;
const vec3 ink=vec3(.035,.106,.131),gold=vec3(1.,.806,.437),ivory=vec3(1.,.977,.893);
float typeAt(vec2 p,float row) {
    return texture(sTD2DInputs[1],vec2(p.x/1280.,1.-(p.y+48.*row)/768.)).r;
}
float box(vec2 p,vec2 a,vec2 b) {
    vec2 d=abs(p-(a+b)*.5)-(b-a)*.5+10.;
    return 1.-smoothstep(9.,10.,length(max(d,0.)));
}
void main() {
    vec2 uv=vUV.st;
    vec2 p=vec2(uv.x,1.-uv.y)*vec2(1280.,720.);
    float pad=uBike.y;
    bool loading=uBike.x>.5;
    vec3 col=texture(sTD2DInputs[0],uv).rgb;
    if(loading){
        // Keep the page visible from its very first frame, even if it
        // starts on a flat colour. Use plain ink only for a network error.
        if(uBike.x>2.5)col=ink;
        float banner=box(p,vec2(24.,645.),vec2(438.,695.));
        if(banner>0.){
            vec2 v=p-vec2(52.,670.);
            float dial=(1.-smoothstep(1.,2.1,abs(length(v)-9.)))*
                       (.24+.76*fract(atan(v.y,v.x)/6.283185-uPulse.x*.76));
            float glyph=typeAt(p-vec2(59.,646.),9.+uBike.x);
            col=mix(col,mix(ink,uBike.x>2.5?vec3(1.,.48,.35):gold,max(glyph,dial)),banner*.95);
        }
    }
    float left=loading?228.:(uPulse.w>.5?274.:(uBike.w>.5?294.:264.));
    float label=box(p,vec2(24.,21.),vec2(left,69.));
    if(label>0.){
        float row=loading?9.:(uPulse.w>.5?15.:13.+uBike.w);
        col=mix(col,mix(ink,gold,typeAt(p-vec2(24.,21.),row)),label*.95);
    }
    float x=loading?(pad==0.?1031.:(pad==1.?853.:869.)):(pad==1.?888.:(pad==2.?906.:953.));
    float back=box(p,vec2(x,21.),vec2(1256.,69.));
    if(back>0.)col=mix(col,mix(ink,ivory,typeAt(p+vec2(24.,-21.),(loading?0.:3.)+pad)),back*.95);
    if(uBike.z>.5||uPulse.z>.5){
        float y=loading?575.:81.;
        float bar=box(p,vec2(110.,y),vec2(1170.,y+48.));
        if(bar>0.)col=mix(col,mix(ink,ivory,typeAt(p-vec2(0.,y),6.+pad)),bar*.94);
    }
    if(uPulse.y>0.&&p.y>=715.&&p.x<1280.*uPulse.y)col=gold;
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

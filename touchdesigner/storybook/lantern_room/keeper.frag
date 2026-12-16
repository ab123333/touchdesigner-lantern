// Colour belongs to the original line drawing. A moving falloff modulates
// its painted bounce light as the real lantern lowers in front of the cape.
uniform sampler2D uRig;
uniform sampler2D uPortrait;
in vec2 art;
in vec3 world;
flat in int sheet;
layout(location=0) out vec4 fragColor;

vec3 printAt(vec2 q){
    vec2 st=q/vec2(1670.,942.);
    return texture(uPortrait,vec2(st.x,1.-st.y)).rgb;
}
float spot(vec2 q){return exp(-dot(q,q));}
vec3 eyelid(vec3 col,vec2 d,float shut,float width){
    float x=d.x/width;
    float y=d.y+.095*d.x;
    float edge=sqrt(max(0.,1.-x*x));
    float inside=(1.-smoothstep(-.3,1.,abs(y)-4.9*edge))*(1.-smoothstep(.92,1.05,abs(x)));
    float tip=mix(-6.,1.5-.74*edge,shut);
    float base=mix(6.,tip,shut);
    float cover=1.-smoothstep(tip-.48,tip+.48,y)+smoothstep(base-.48,base+.48,y);
    float lash=1.-smoothstep(.3,1.65,abs(y-tip));
    vec3 lid=mix(vec3(.34,.117,.106),vec3(.111,.045,.063),lash);
    return mix(col,lid,inside*max(min(1.,cover),lash)*smoothstep(.0,.10,shut));
}
void main(){
    vec4 lamp=texelFetch(uRig,ivec2(0,31),0);
    vec4 lens=texelFetch(uRig,ivec2(0,32),0);
    float t=lamp.w;
    vec3 col=printAt(art);
    if(sheet==1){
        // Underpainting at the neck and the two ties. Hide the old ink
        // underneath each moving piece, even at oblique viewing angles.
        float neck=(1.-smoothstep(319.,340.,art.y))*
                   smoothstep(499.,551.,art.x)*(1.-smoothstep(647.,678.,art.x));
        vec3 shadow=printAt(vec2(582.+.42*(art.x-538.),344.+.22*(art.y-306.)));
        col=mix(col,shadow*.78,neck);
        if(art.y>408. && art.y<508.){
            float xl=624.-.075*(art.y-413.);
            float xr=646.+.20*min(58.,art.y-413.);
            if(art.y>474.)xr=637.;
            float tie=smoothstep(xl-3.,xl+1.,art.x)*(1.-smoothstep(xr-1.,xr+2.,art.x));
            col=mix(col,printAt(art+vec2(art.x<635.?-29.:33.,0.))*.64,tie);
        }
    }
    if(sheet==6){
        col*=1.+.034*smoothstep(308.,420.,lamp.y);
    }
    if(sheet==3){
        float phase=mod(t+.13,4.73);
        float shut=smoothstep(.0,.085,phase)*(1.-smoothstep(.114,.238,phase));
        col=eyelid(col,art-vec2(597.3,250.7),shut,10.7);
        col=eyelid(col,art-vec2(634.,245.9),shut,5.6);
    }
    vec2 p=vec2(world.x,world.y+.15*world.z);
    float glow=spot((p-lamp.xy)/vec2(138.,136.));
    float baked=spot((p-vec2(301.,300.))/vec2(138.,136.));
    float flutter=1.+.044*sin(8.*t)+.017*sin(19.*t);
    vec3 amber=vec3(1.,.66,.38);
    col*=1.+amber*(glow*flutter-baked)*.64;
    col+=glow*vec3(.060,.023,.008)*flutter;
    col*=vec3(1.03,1.055,1.02);
    // Match the depth carried in alpha by the arms and props.
    vec3 eye=normalize(vec3(sin(lens.x),-lens.y,cos(lens.x)));
    float z=dot(world-vec3(640.,360.,0.),eye);
    fragColor=TDOutputSwizzle(vec4(col,.5+z/3000.));
}

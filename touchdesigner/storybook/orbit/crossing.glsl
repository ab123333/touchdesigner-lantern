// Keep the live stage intact until mist crosses its shoreline.
uniform vec4 uFlight;
layout(location=0) out vec4 fragColor;

float fogHash(vec2 p){
    vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float cloudNoise(vec2 p){
    vec2 d=fract(p); d=d*d*(3.-2.*d);
    p=floor(p);
    return mix(mix(fogHash(p),fogHash(p+vec2(1,0)),d.x),
               mix(fogHash(p+vec2(0,1)),fogHash(p+vec2(1,1)),d.x),d.y);
}
void main(){
    vec2 uv=vUV.st;
    float t=uFlight.x;
    vec3 film=texture(sTD2DInputs[2],uv).rgb;
    vec3 c=film;
    if(t<2.62){
        float pull=smoothstep(1.10,2.66,t);
        float a=-.105*pull;
        vec2 aspect=vec2(1.77778,1.);
        vec2 q=mat2(cos(a),sin(a),-sin(a),cos(a))*((uv-.5)*aspect);
        vec2 islandUV=.5+q/aspect*exp2(2.35*pull);
        vec3 stage=texture(sTD2DInputs[1],clamp(islandUV,0.,1.)).rgb;
        vec3 page=texture(sTD2DInputs[0],uv).rgb;
        vec3 island=mix(page,stage,smoothstep(0.,.36,t));
        vec2 p=q*(3.8+pull*6.3)+t*vec2(.24,.07);
        float n=.56*cloudNoise(p)+.26*cloudNoise(p*2.08)+.12*cloudNoise(p*4.12)+.06*cloudNoise(p*8.62);
        float edge=max(abs(islandUV.x-.5),abs(islandUV.y-.5))*2.;
        vec2 radial=(islandUV-.5)*2.;
        float cover=length(radial*vec2(.96,.93))+.48*(n-.5)+.38*pull;
        float veil=smoothstep(.67,1.03,cover)*smoothstep(.74,1.14,t);
        veil=max(veil,smoothstep(.80,1.,edge)*smoothstep(.9,1.1,t));
        veil=max(veil,smoothstep(1.48,2.45,t+.31*(n-.5)));
        c=mix(island,film,veil);
        c=mix(c,vec3(.93,.974,1.),3.5*veil*(1.-veil)*(.4+n*.57));
    }
    float arrival=clamp(uFlight.y,0.,1.);
    if(t>24.08)arrival=arrival*arrival*arrival;
    if(arrival>0.)c=mix(c,texture(sTD2DInputs[3],uv).rgb,arrival);
    float bar=.075*smoothstep(.25,1.5,t)*(1.-smoothstep(22.8,24.5,t))*(1.-arrival);
    if(bar>0.)c*=smoothstep(bar-.0007,bar+.0007,min(uv.y,1.-uv.y));
    fragColor=TDOutputSwizzle(vec4(c,1.));
}

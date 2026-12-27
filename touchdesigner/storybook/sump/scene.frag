out vec4 fragColor;
vec3 toPixels(vec3 w){
    vec2 a=texelFetch(sTD2DInputs[3],ivec2(1,28),0).xy;
    vec3 d=w-texelFetch(sTD2DInputs[3],ivec2(0,28),0).xyz;
    float x=dot(d.xz,vec2(cos(a.x),-sin(a.x)));
    float z=dot(d.xz,vec2(sin(a.x),cos(a.x)));
    float y=cos(a.y)*d.y+sin(a.y)*z;
    float depth=cos(a.y)*z-sin(a.y)*d.y;
    return vec3(vec2(640.,360.)+vec2(565.76*x,-565.92*y)/max(.02,depth),depth);
}
// HUD
vec4 dataAt(int row,int col){return texelFetch(sTD2DInputs[3],ivec2(col,row),0);}
// Integrate through the real, finite nozzle volume. The depth stored by
// material.frag stops the ray at fingers, steps and railings in front of it.
vec3 vapour(vec3 colour,vec2 p,float depth,float clock,float flame){
    vec3 eye=dataAt(28,0).xyz;
    vec2 a=dataAt(28,1).xy;
    vec2 plane=(p-vec2(640.,360.))/vec2(565.76,-565.92);
    float z=cos(a.y)+plane.y*sin(a.y);
    vec3 dir=vec3(z*sin(a.x)+plane.x*cos(a.x),plane.y*cos(a.y)-sin(a.y),
                  z*cos(a.x)-plane.x*sin(a.x));
    vec3 inv=1./(dir+vec3(.000001));
    float endDepth=(1./max(.001,depth)-1.)/.065;
    for(int i=0;i<2;i++){
        vec4 port=dataAt(129,i);
        vec4 source=dataAt(132+i,0);
        if(port.x<.5||length(source.xyz-eye)>14.)continue;
        vec3 centre=source.xyz+vec3(-source.w*2.1,.19,0.);
        vec3 ext=vec3(2.1,.88,.59);
        vec3 lo=(centre-ext-eye)*inv,hi=(centre+ext-eye)*inv;
        vec3 nearT=min(lo,hi),farT=max(lo,hi);
        float enter=max(.1,max(nearT.x,max(nearT.y,nearT.z)));
        float leave=min(endDepth,min(farT.x,min(farT.y,farT.z)));
        if(leave<=enter)continue;
        float stepT=(leave-enter)/14.;
        float mass=0.;
        for(int j=0;j<14;j++){
            vec3 local=eye+dir*(enter+(float(j)+.5)*stepT)-source.xyz;
            float x=-source.w*local.x;
            float u=x*.238;
            float spin=4.76*x-clock*21.;
            vec2 d=local.yz-vec2(.42*u*u+.069*sin(spin),.051*cos(spin*.84));
            float radius=.126+.258*u+.046*cos(spin);
            float cloud=exp(-dot(d,d)/(radius*radius));
            float fold=.78+.16*sin(x*9.7+9.*d.y-34.*clock)+.14*sin(17.*d.x+spin);
            mass+=cloud*fold*(1.-smoothstep(.69,.99,u))*stepT;
        }
        float alpha=.78*(1.-exp(-mass*3.15));
        colour=mix(colour,vec3(.73,.923,.925),alpha*flame);
    }
    return colour;
}
void main(){
    vec2 st=vUV.st;
    vec2 p=vec2(st.x,1.-st.y)*vec2(1280.,720.);
    vec4 scene=texture(sTD2DInputs[2],st);
    vec3 rgb=scene.a<.001?vec3(0.):scene.rgb;
    float edge=0.,ao=0.;
    for(int j=0;j<8;j++){
        float u=float(j)*.785398;
        vec2 offset=vec2(cos(u)/1280.,sin(u)/720.);
        float fd=texture(sTD2DInputs[2],st+1.1*offset).a;
        edge=max(edge,smoothstep(.004,.035,abs(fd-scene.a)));
        float v=texture(sTD2DInputs[2],st+offset*(2.+3.*scene.a)).a-scene.a;
        ao+=.125*smoothstep(.002,.014,v)*(1.-smoothstep(.075,.23,v));
    }
    rgb*=1.-.21*edge-.29*ao;
    rgb=rgb*1.06-.005;
    vec4 fire=dataAt(31,0);
    vec3 flame=toPixels(fire.xyz+vec3(0.,.21,0.));
    float t=dataAt(28,1).w;
    if(fire.w>.01&&dataAt(128,2).x>.5)rgb=vapour(rgb,p,scene.a,t,clamp(fire.w,0.,1.));
    if(fire.w>.01&&flame.z>.1){
        // Projected embers and corona are depth-tested against the opaque scene.
        vec2 d=(p-flame.xy)*max(1.55,flame.z)/566.;
        float r=dot(d,d);
        float visible=1.-smoothstep(.003,.035,scene.a-1./(1.+flame.z*.065));
        rgb+=vec3(1.,.41,.074)*fire.w*visible*(.21*exp(-r*2.7)+.43*exp(-r*20.));
        if(abs(d.x)<.62&&d.y<.1&&d.y> -1.55){
            for(int i=0;i<10;i++){
                float j=float(i),u=fract(t*(.85+.28*sin(j))+j*.3141);
                vec2 ember=d-vec2(sin(73.*j+u*4.)*(.12+.25*u),-u*1.32);
                ember.y*=.52;
                rgb+=vec3(1.,.53,.12)*visible*fire.w*(1.-u)*exp(-5500.*dot(ember,ember));
            }
        }
    }
    float edgeFade=smoothstep(.20,.78,length(st-.5));
    rgb*=1.-.34*edgeFade;
    rgb+=vec3(.86,.045,.012)*edgeFade*dataAt(32,0).z;
    rgb+=vec3(.26,.63,1.)*edgeFade*dataAt(39,0).y;
    rgb+=vec3(.035,.39,.164)*edgeFade*dataAt(39,0).z;
    vec4 a=dataAt(29,0), b=dataAt(29,1), c=dataAt(29,2), d=dataAt(30,0);
    rgb=sumpHUD(rgb,p,a,b,c,d);
    fragColor=TDOutputSwizzle(vec4(rgb,1.));
}

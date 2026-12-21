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

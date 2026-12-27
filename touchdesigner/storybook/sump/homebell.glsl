// A miniature concertina label. Pixel coordinates have a top-left origin.
// HOME_MAP also carries the attic socket and the fan's travelling wick.
uniform vec4 uKeepsakes; // five bits, type row, clock, opacity
#ifdef HOME_MAP
uniform vec4 uHeirloom;
#endif
float routeLetter(vec2 q,float base){
    if(q.x<0.||q.x>=310.||abs(q.y)>22.)return 0.;
    vec2 uv=vec2(q.x/512.,1.-(q.y+base+24.)/1152.);
#ifdef HOME_MAP
    return texture(sTD2DInputs[4],uv).r;
#else
    return texture(sTD2DInputs[1],uv).r;
#endif
}
float routeEdge(float d){return 1.-smoothstep(-.65,.65,d);}
vec3 homeRibbon(vec3 base,vec2 screen){
    if(uKeepsakes.y<0.)return base;
    vec3 ink=vec3(.18,.09,.056),cream=vec3(1.,.919,.714);
    vec3 scarlet=vec3(.76,.18,.088),brass=vec3(1.,.70,.21),jade=vec3(.084,.321,.27);
    float t=uKeepsakes.z;
    vec2 q=screen-vec2(22.,22.);
#ifndef HOME_MAP
    q=(screen-vec2(501.,21.))/.80;
#else
    if(uTurn.z<2.5)q.y-=57.;
    if(uHeirloom.z==1.){
        vec2 v=screen-uHeirloom.xy;
        float r=length(vec2(.56*v.x,v.y));
        if(r<64.){
            float a=fract(t*1.13);
            vec3 accent=uHeirloom.w>.5?vec3(.47,1.,.6):brass;
            base=mix(base,ink,.67*routeEdge(abs(r-31.)-3.6));
            base=mix(base,accent,routeEdge(abs(r-31.)-1.9));
            base=mix(base,accent,(1.-a)*routeEdge(abs(r-32.-a*23.)-1.3));
        }
    }
    if(uHeirloom.z==2.&&q.y>84.&&q.y<112.&&q.x>=0.&&q.x<347.){
        vec2 d=q-vec2(173.,98.);
        float val=clamp(uHeirloom.x,0.,1.);
        float target=310.*(uHeirloom.y-.5);
        float mark=max(abs(d.x-target)-44.,abs(d.y)-4.);
        base=mix(base,ink,.9*routeEdge(max(abs(d.x)-166.,abs(d.y)-9.)));
        base=mix(base,brass,routeEdge(mark));
        base=mix(base,uHeirloom.w>.5?jade:scarlet,
                 routeEdge(length(vec2(d.x-310.*(val-.5),d.y))-7.));
        base=mix(base,cream,routeEdge(length(vec2(d.x-310.*(val-.5),d.y))-3.));
    }
#endif
    if(q.x< -4.||q.y< -4.||q.x>351.||q.y>85.)return base;
    vec2 d=abs(q-vec2(173.,39.))-vec2(172.,38.);
    float shape=max(max(d.x,d.y),d.x+d.y+9.);
    vec3 col=mix(ink,cream,routeEdge(shape+2.4));
    col=mix(col,vec3(.731,.422,.165),.74*routeEdge(abs(shape+6.)-.55));
    // A stamped bell, open where the clapper peeks out below the skirt.
    vec2 b=q-vec2(32.,25.);
    float bell=min(max(abs(b.x)-7.2-.033*b.y*b.y,max(-b.y,b.y-6.)),length(b)-7.2);
    bell=min(bell,max(abs(b.x)-10.,abs(b.y-6.)-1.5));
    bell=min(bell,length(b-vec2(0.,10.))-2.5);
    col=mix(col,scarlet,routeEdge(bell));
    col=mix(col,cream,routeEdge(length(b+vec2(2.7,3.))-1.6));
    col=mix(col,ink,routeLetter(q-vec2(53.,24.),1108.));
    col=mix(col,ink,routeLetter(q-vec2(22.,55.),uKeepsakes.y*48.));
    int bits=int(uKeepsakes.x+.5);
    for(int i=0;i<5;i++){
        vec2 at=q-vec2(196.+30.*float(i),25.);
        bool on=(bits&(1<<i))!=0;
        float lozenge=abs(at.x)+abs(at.y);
        col=mix(col,on?jade:vec3(.68,.47,.26),routeEdge(lozenge-8.6));
        col=mix(col,on?brass:cream,routeEdge(lozenge-(on?3.8:6.4)));
    }
    return mix(base,col,routeEdge(shape)*uKeepsakes.w);
}

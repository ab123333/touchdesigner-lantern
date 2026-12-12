// The stalls use the same painted objects, weights and coordinates as the close-up theatre.
uniform vec4 uFestival; // seals, dusk, navigation, stage open
void fairCutout(vec2 p, vec2 center, vec2 extent, float dim){
    if(any(greaterThan(abs(p),extent)))return;
    vec2 uv=(center+p)/1024.;
    uv.y=1.-uv.y;
    vec2 dx=.31*dFdx(uv),dy=.31*dFdy(uv);
    vec4 art=(texture(sTD2DInputs[3],uv+dx+dy)+texture(sTD2DInputs[3],uv-dx+dy)
             +texture(sTD2DInputs[3],uv+dx-dy)+texture(sTD2DInputs[3],uv-dx-dy))*.25;
    art.rgb*=vec3(1.,.966,.891)*(.97+.054*cos(.039*p.x)+.022*cos(.27*p.y));
    col=mix(col,art.rgb*dim,art.a);
}
void fairStalls(vec2 w){
    float dusk=uFestival.y;
    if(dusk>.001){
        vec3 twilight=col*vec3(.45,.48,.67)+vec3(.045,.026,.102);
        // Keep the warm ink and the illuminated windows legible under the blue wash.
        twilight+=vec3(.42,.22,.01)*smoothstep(.16,.66,col.r-col.b)*col.r;
        col=mix(col,twilight,dusk);
        for(int i=0;i<3;i++){
            vec2 c=i==0?vec2(198,413):i==1?vec2(839,215):vec2(1462,408);
            vec2 q=(w-c)*vec2(.007,.009);
            col+=dusk*vec3(.37,.185,.02)*exp(-dot(q,q))*(.9+.1*sin(t*3.3));
        }
        // A procession of miniature lanterns leaves the dock for the sky.
        for(int i=0;i<16;i++){
            float j=float(i),life=fract(t*.053+j*.418);
            vec2 q=w-vec2(35.+mod(j*717.,1597.)+32.*sin(t*.9+j*3.),940.-life*1040.);
            if(abs(q.x)>65.||abs(q.y)>65.)continue;
            float fade=smoothstep(.0,.12,life)*dusk;
            col+=vec3(1.,.41,.07)*exp(-dot(q,q)*.00132)*fade*.55;
            vec3 under=col;
            fairCutout(q/(.122+.027*sin(j*2.31)),vec2(500,910),vec2(96,96),1.);
            col=mix(under,col,fade);
        }
    }
    for(int i=0;i<3;i++){
        vec2 base=i==0?vec2(495,250):i==1?vec2(1165,250):vec2(1075,740);
        vec2 d=w-base;
        if(abs(d.x)>107.||d.y>22.||d.y< -181.)continue;
        float f=on(i+9);
        bool done=(int(uFestival.x+.5)&(1<<i))!=0;
        vec2 p=(d+vec2(0,76))/.62;
        if(done||f>.1||dusk>.0)col+=vec3(.20,.099,.01)*exp(-dot(p,p)*.00012);
        fairCutout(p,vec2(128+256*i,120),vec2(125,119),1.-dusk*.14);
        if(done)fairCutout((d+vec2(-56,49))/.26,vec2(700,910),vec2(96,99),1.);
        if(!done){
            vec2 glint=d+vec2(-33,129.+6.*sin(t*2.));
            float k=8.+4.*sin(4.*t+float(i));
            put(abs(glint.x)+abs(glint.y)*.61+abs(glint.x*glint.y)*.78-k, paper);
        }
    }
}

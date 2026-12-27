// Five paper lamps strung between the existing banks. They stay in world space.
uniform vec4 uHarbour;
void harbourLights(vec2 w){
    vec2 q=w-vec2(836.,502.);
    if(abs(q.x)>187.||abs(q.y)>94.)return;
    int mask=int(uHarbour.x+.5);
    vec3 jade=vec3(.10,.37,.32), honey=vec3(1.,.91,.49);
    float arc=21.-.001*q.x*q.x;
    if(abs(q.x)<159.){
        put(abs(q.y-arc+31.)-1.55,ink);
        put(abs(q.y-arc+31.)-.6,gold);
    }
    vec2 pier=vec2(abs(q.x)-159.,q.y+12.);
    stroke(box(pier,vec2(4.,30.)),red,1.6);
    stroke(oval(pier+vec2(0.,31.),vec2(6.,4.)),gold,1.5);
    for(int i=0;i<5;i++){
        bool on=(mask&(1<<i))!=0;
        float x=float(i-2)*57.;
        vec2 local=q-vec2(x,21.-.001*x*x-31.);
        float s=sin(t*1.8+float(i)*.87);
        vec2 d=rot(.063*s)*local;
        put(box(d-vec2(0.,7.),vec2(1.,7.)),ink);
        d.y-=24.;
        float r=oval(d,vec2(11.8,13.4));
        if(on){
            float wave=length(vec2(d.x,d.y*.88));
            col+=vec3(.24,.117,.025)*exp(-.0021*wave*wave)*(.92+.12*s);
        }
        stroke(r,on?mix(red,gold,.51):jade,1.65);
        if(r<-.6){
            vec2 f=abs(d);
            put(abs(f.x+f.y*f.y*.02-6.6)-.6,on?red:ink);
            put(oval(d,vec2(3.2,11.)),on?honey:vec3(.25,.55,.49));
        }
        stroke(box(vec2(d.x,abs(d.y)-13.1),vec2(6.9,1.9)),gold,1.15);
        put(box(d-vec2(0.,18.),vec2(1.1,4.)),ink);
        put(box(d-vec2(0.,22.),vec2(2.2,2.8)),red);
        if(mask==31){
            vec2 spot=d-vec2(4.*s,31.+33.*fract(t*.25+float(i)*.31));
            put(oval(spot,vec2(7.5,.8)),honey);
        }
    }
}

// Three folded paper faces with their creases. Use signed half-planes so
// the sail, rim and hull stay crisp in both map zoom levels.
float foldEdge(vec2 p,vec2 a,vec2 b){
    vec2 e=normalize(b-a);
    return dot(p-a,vec2(e.y,-e.x));
}
void paperFold(vec2 p,vec2 a,vec2 b,vec2 c,vec3 tint){
    float side=sign(foldEdge(c,a,b));
    float d=min(min(side*foldEdge(p,a,b),side*foldEdge(p,b,c)),side*foldEdge(p,c,a));
    stroke(-d,tint,1.75);
}
void homeFerry(vec2 w){
    if(int(uHarbour.x+.5)!=31)return;
    float a=1.-pow(1.-clamp(uHarbour.z,0.,1.),2.);
    vec2 c=vec2(mix(568.,726.,a),mix(956.,826.,a)+1.84*sin(2.95*t));
    vec2 v=w-c;
    if(abs(v.x)>95.||v.y>50.||v.y< -96.)return;
    float wave=sin(t*2.8);
    vec2 q=rot(.034*wave)*v;
    float dusk=uFestival.y;
    vec3 amber=vec3(1.,.73,.285);
    vec3 light=mix(paper,vec3(.82,.8,.72),dusk);
    vec3 shade=mix(vec3(.91,.57,.30),vec3(.6,.34,.24),dusk);
    col*=1.-.39*fill(oval(v-vec2(0.,13.),vec2(48.,7.)));
    for(int i=0;i<3;i++){
        float j=float(i),k=fract(t*.71+j*.33);
        vec2 d=v-vec2(6.*sin(t*3.+j*4.),13.+20.*k);
        float rip=abs(oval(d,vec2(45.+26.*k,5.+6.*k)))-.92;
        col=mix(col,paper,fill(rip)*.67*(1.-k));
    }
    stroke(lineD(q,vec2(-8.,0.),vec2(-8.,-65.))-1.67,copper,1.36);
    paperFold(q,vec2(-9.,-65.),vec2(-9.,-51.),vec2(-36.,-57.+wave*2.3),red);
    paperFold(q,vec2(-14.,-45.),vec2(-39.,-13.),vec2(-14.,-13.),shade);
    paperFold(q,vec2(-3.,-54.),vec2(-3.,-9.),vec2(34.,-9.),light);
    put(lineD(q,vec2(-2.,-42.),vec2(21.,-13.))-.81,copper);
    // Each red stitch marks a recovered light.
    paperFold(q,vec2(-59.,-19.),vec2(-33.,12.),vec2(49.,9.),shade);
    paperFold(q,vec2(-58.,-19.),vec2(-23.,7.),vec2(39.,-2.),light);
    paperFold(q,vec2(-33.,12.),vec2(35.,12.),vec2(61.,-21.),garnet);
    put(lineD(q,vec2(-22.,10.),vec2(53.,-17.))-1.22,gold);
    for(int i=0;i<5;i++)put(length(q-vec2(-1.+8.5*float(i),6.))-2.09,amber);
    vec2 lamp=q-vec2(-39.,-26.+sin(t*3.)*1.3);
    stroke(oval(lamp,vec2(7.,8.9)),red,1.42);
    put(oval(lamp,vec2(3.7,7.1)),amber);
    stroke(box(vec2(lamp.x,abs(lamp.y)-8.7),vec2(3.15,1.)),gold,1.);
    col+=vec3(.4,.24,.067)*exp(-.0048*dot(lamp,lamp))*(1.+.67*dusk);
}

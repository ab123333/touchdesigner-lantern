uniform sampler2D uRig;
in vec3 world;
in vec3 pigment;
in float dist;
flat in int groupId;
flat in int surface;
layout(location=0) out vec4 fragColor;
vec4 rig(int i,int j){return texelFetch(uRig,ivec2(j,i),0);}
float spot(vec2 q){return exp(-dot(q,q));}
float seed(vec2 p){
    vec3 v=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    v+=dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}
float noise2d(vec2 p){
    vec2 a=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(seed(a),seed(a+vec2(1.,0.)),f.x),
               mix(seed(a+vec2(0.,1.)),seed(a+1.),f.x),f.y);
}
float visibility(vec3 start,vec3 L){
    vec3 inv=1./(sign(L)*max(abs(L),vec3(.0001))+vec3(.000001));
    int count=int(rig(38,0).x);
    for(int j=0;j<count;j++){
        vec3 a=(rig(96+j,0).xyz-start)*inv;
        vec3 b=(rig(96+j,1).xyz-start)*inv;
        vec3 u=min(a,b),v=max(a,b);
        float front=max(.004,max(max(u.x,u.y),u.z));
        float back=min(.99,min(min(v.x,v.y),v.z));
        if(front<back)return .055;
    }
    return 1.;
}
float bodyShade(vec3 q,vec3 dir,vec3 centre,float r){
    vec3 d=centre-q;
    float k=clamp(dot(dir,d)/max(.001,dot(dir,dir)),0.,1.);
    float span=length(d-dir*k);
    return smoothstep(.52*r,1.5*r+.1*k,span);
}
vec3 spill(vec3 origin,vec3 N,vec3 V,vec3 tint,float wet){
    vec3 d=origin-world;
    float r=dot(d,d);
    vec3 l=d*inversesqrt(max(.001,r));
    float shine=pow(max(0.,dot(normalize(V+l),N)),30.);
    return tint*(.136+.84*max(dot(l,N),0.)+wet*shine*1.46)/(1.+.8*r);
}
void main(){
    if(groupId==123&&world.y> -14.59)discard;
    if(groupId==127&&surface==10&&rig(129,2).y>.5)discard;
    vec3 eye=rig(28,0).xyz;
    vec4 actor=rig(28,2);
    float t=rig(28,1).w;
    vec4 flame=rig(31,0);
    vec3 V=normalize(eye-world);
    vec3 N=normalize(cross(dFdx(world),dFdy(world)));
    if(dot(N,V)<0.)N=-N;
    vec3 original=N,n=abs(N);
    vec2 p=n.y>.71?world.xz:n.x>.71?world.zy:world.xy;
    bool cat=groupId==35,smith=groupId>=108&&groupId<119;
    bool npc=(groupId>=40&&groupId<96)||smith;
    bool hall=groupId<20||groupId>=120,ground=hall&&N.y>.68;
    vec3 c=pigment;
    vec3 dP=n.y>.71?vec3(1.,0.,0.):n.x>.71?vec3(0.,0.,1.):vec3(1.,0.,0.);
    vec3 dQ=n.y>.71?vec3(0.,0.,1.):vec3(0.,1.,0.);
    float rim=pow(clamp(1.-abs(dot(V,N)),0.,1.),3.);
    float wet=0.,metal=0.,recess=1.,spec=18.;
    float rough=noise2d(p*3.31);
    float pit=noise2d(p*23.17)*.67+noise2d(p*47.74)*.33;
    float broad=noise2d(p*.68+12.);
    float wear=pit*.26+rough*.34+broad*.4;
    vec3 glow=vec3(0.);
    if(surface==1){
        // Offset running bond with a chamfered mortar bed, chipped edges and
        // water in the low joints. Derivatives soften the cut at grazing angles.
        vec2 cell=ground?vec2(1.38,.905):vec2(1.12,.52);
        vec2 uv=(p+.017*vec2(pit-.5,rough-.5))/cell;
        uv.x+=.5*mod(floor(uv.y),2.);
        float slab=seed(floor(uv)+4.);
        vec2 local=fract(uv)-.5;
        vec2 distToEdge=(.5-abs(local))*cell;
        float gap=min(distToEdge.x,distToEdge.y)-.017*pit;
        float aa=clamp(fwidth(gap),.002,.026);
        float ridge=smoothstep(.003-aa,.019+aa,gap);
        vec3 bevel=distToEdge.x<distToEdge.y?sign(local.x)*dP:sign(local.y)*dQ;
        N=normalize(N+.48*bevel*ridge*(1.-smoothstep(.009,.043,gap))
                   +.12*(dP*(pit-.5)+dQ*(rough-.5)));
        float moss=smoothstep(.54,.76,wear+.14*noise2d(p*vec2(4.2,.32)));
        c=mix(c*vec3(.89,.93,1.),vec3(.31,.427,.364),.51*moss);
        c*=.63+.31*slab+.37*wear+.18*(pit-.5);
        recess=mix(.205,1.,ridge);
        c*=.84+.16*smoothstep(.008,.052,gap);
        wet=ground?.21+.68*smoothstep(.31,.65,wear):.14+.25*moss;
        spec=mix(13.,65.,wet);
    }else if(surface==2||surface==8||surface==0&&hall){
        // Cast iron, warmer worn bronze, small islands of verdigris.
        metal=surface==8?.18:.82;
        float stains=smoothstep(.56,.716,wear+.063*noise2d(p*vec2(8.,.52)));
        c=mix(c,vec3(.142,.427,.379),metal*.71*stains);
        c*=.76+.32*wear+.16*pit;
        if(surface==8)c*=vec3(.98,.956,.947);
        wet=.36+.31*metal;
        spec=24.+17.*metal;
        if(surface==0&&groupId<20&&c.r>c.b+.28)glow+=vec3(.16,.074,.021);
    }else if(surface==3){
        float grain=noise2d(vec2(p.x*.94,p.y*39.+2.76*rough));
        c*=.456+.475*grain+.18*broad+.18*pit;
        wet=.14;
    }else if(surface==4){
        float a=sin(p.y*12.+t*2.1+4.*broad)+cos(8.7*p.x-t*.81+rough);
        c=vec3(.076,.225,.241)+.043*a+.24*rim;
        N=normalize(N+.076*vec3(a,0.,sin(p.x*9.+t)));
        wet=1.;
        spec=54.;
        glow+=vec3(.019,.063,.069)*(.34+rim+.14*a);
    }else if(surface==5){
        glow=vec3(1.42,.73,.20)*(.92+.047*sin(t*13.+world.x));
        if(groupId==134||groupId==135){
            vec4 port=rig(129,groupId-134);
            float bar=floor((world.y-(groupId==134?-18.35:-28.)-1.33)/.21);
            glow=port.x>.5?vec3(.37,1.,.89):port.y<1.34-bar*.377?vec3(1.26,.173,.025):vec3(.078,.052,.039);
            c*=.2;
        }
    }else if(surface==6)glow=vec3(.244,1.04,.828);
    else if(surface==7)glow=vec3(1.,.56,.135)*(((int(rig(128,0).x)&2)!=0)?.75:.355);
    else if(surface==11)c*=.71+.215*pit+.32*rough;
    vec3 src=flame.xyz+vec3(0.,.21,.0);
    vec3 L=src-world;
    float d2=dot(L,L);
    vec3 ld=normalize(L);
    float shade=1.,contact=1.;
    if(flame.w>.01&&d2<110.){
        shade=visibility(world+original*.015,L);
        if(hall)shade*=.24+.76*bodyShade(world,L,actor.xyz+vec3(0.,.85,0.),.38);
    }
    if(ground){
        contact-=.81*spot((world.xz-actor.xz)/vec2(.5,.42))*exp(-abs(world.y-actor.y)*5.);
        for(int i=0;i<6;i++){
            vec4 a=i==4?rig(31,2):rig(i==5?119:33+i,0);
            if(i!=4&&a.w<.01)continue;
            float r=i==5?.79:.54;
            contact*=1.-.77*spot((world.xz-a.xz)/r)*exp(-abs(world.y-a.y)*5.);
            if(d2<95.)shade*=.32+.68*bodyShade(world,L,a.xyz+vec3(0.,r*1.59,0.),r*.78);
        }
    }
    vec3 ice=vec3(.235,.729,.808),amber=vec3(1.,.52,.188);
    vec3 cold=vec3(.153,.232,.28)*(.39+.35*max(0.,N.y)+.36*max(dot(N,normalize(vec3(-.44,.83,.31))),0.));
    vec3 tint=vec3(1.,.567,.249);
    float beam=(1.-smoothstep(34.,112.,d2))*flame.w*shade/(1.+.217*d2);
    float bounce=beam*(.34+1.72*max(0.,dot(ld,N)));
    float sheen=pow(max(0.,dot(normalize(ld+V),N)),spec);
    vec3 light=spill(rig(31,2).xyz+vec3(0.,1.18,0.),N,V,ice,wet);
    float k=world.x<0.?-1.:1.;
    if(world.y> -4.&&world.z<5.&&abs(world.x)<7.){
        float z=clamp(round((world.z+9.67)/3.76),-1.,1.)*3.76-9.67;
        light+=spill(vec3(k*2.604,1.53,z),N,V,z> -7.?ice:amber,wet)*1.76;
        light+=spill(vec3(k*3.48,2.25,sign(world.z)*3.42),N,V,amber,wet)*1.42;
        light+=spill(vec3(.0,3.27,.0),N,V,ice,wet)*1.9;
    }else if(world.z< -18.&&world.y< -11.){
        float z=clamp(round((world.z+31.18)/4.84),-1.,1.)*4.84-31.18;
        light+=spill(vec3(5.26*k,-31.18,z),N,V,z< -33.?ice:amber,wet)*1.92;
        light+=spill(vec3(3.56,-21.82,-39.98),N,V,amber,wet)*1.67;
        light+=spill(vec3(0.,-20.9,-31.21),N,V,vec3(.155,.475,.513),wet)*3.7;
        light+=spill(vec3(0.,-29.77,-35.82),N,V,amber,wet)*2.9;
        // The cold skylight glances off the bell's machined lip.
        cold+=vec3(.084,.167,.183)*max(0.,dot(N,normalize(vec3(.2,.84,.46))));
        if(ground&&world.y< -32.45){
            vec4 wave=rig(130,0);
            if(wave.z>=0.){
                float d=length(world.xz-wave.xy);
                float radius=max(0.,(wave.z-.32)*5.5);
                glow+=vec3(1.,.276,.036)*(1.-smoothstep(.11,.32,abs(d-radius)));
                if(wave.z<.32)glow+=vec3(.36,.125,.035)*(1.-smoothstep(0.,1.65,d));
            }
        }
    }else{
        light+=spill(vec3(-21.9,-2.75,17.71),N,V,ice,wet)*2.;
        light+=spill(vec3(20.3,-7.75,1.72),N,V,amber,wet)*2.;
        light+=spill(vec3(3.0*k,-7.75,-2.99),N,V,ice,wet)*1.5;
    }
    vec3 fill=hall?vec3(0.):vec3(.138,.148,.168);
    if(cat)fill=vec3(.333,.314,.32);
    vec3 rgb=c*(cold+fill+tint*bounce+light)+tint*sheen*beam*(cat?.20:.14+.61*wet);
    rgb+=vec3(.065,.125,.159)*rim*(hall?.37+.72*metal:1.);
    rgb=rgb*recess+glow;
    if(groupId==136)rgb+=vec3(.246,.149,.025);
    if(groupId==137||groupId==138){
        float engaged=groupId==137?rig(30,0).x:rig(30,0).y;
        rgb+=c*vec3(.18,.11,.09)+engaged*vec3(.065,.238,.175)*(.25+rim);
    }
    float bellTime=rig(128,0).w-.43;
    if(bellTime>0.&&world.y< -27.){
        float fromBell=length(world-vec3(0.,-31.45,-36.77));
        rgb+=vec3(.83,.61,.207)*exp(-3.*abs(fromBell-10.*bellTime));
        if(groupId==125)rgb+=vec3(.91,.618,.19)*exp(-bellTime*2.9);
    }
    if(groupId==121&&rig(128,0).y>=2.)rgb+=vec3(.04,.56,.43);
    if((groupId>0&&groupId<19&&abs(actor.w-float(groupId))<.25)
        ||(groupId==131&&actor.w==122.)||(groupId==125&&actor.w==125.))
        rgb+=vec3(.45,.247,.057)*(.7+.3*sin(6.*t));
    if(groupId==21){
        rgb+=vec3(.145,.248,.32)*(.35+rim);
        rgb+=vec3(.59,.76,.91)*rig(32,2).x;
        rgb+=vec3(.25,.58,.94)*rig(39,0).y;
        rgb+=vec3(.63,.38,.04)*max(rig(128,1).z,rig(128,1).w);
    }
    if((groupId==25||groupId==26)&&pigment.g>.8)rgb=vec3(.21,1.05,.77);
    if(npc){
        if(groupId<84||smith){
            vec4 state=rig(smith?119:33+(groupId-40)/11,1);
            rgb+=vec3(1.,.65,.31)*state.x;
            rgb+=vec3(.55,.076,.024)*state.z*state.y;
            if(smith)rgb+=vec3(.47,.135,.046)*rim;
        }
        if(c.r>.97&&c.b<.30)rgb=vec3(1.45,.14+.45*c.g,.036);
        if(c.g>.97&&c.b>.83&&c.r<.76)rgb=vec3(.24+c.r*.46,1.19,1.05);
    }
    if(cat)rgb+=vec3(.84,.31,.255)*rig(32,0).z;
    if(groupId>=22&&groupId<=24){
        float v=clamp((world.y-flame.y)/max(.05,.6*flame.w),0.,1.);
        rgb=mix(vec3(1.6,.97,.47),vec3(1.7,.23,.015),v*v+.09);
    }
    float mist=1.-exp(-.00184*dist*dist);
    rgb=mix(rgb*contact,vec3(.043,.107,.134),mist*.93);
    // Suppress every environmental light and reflection beyond arm's reach
    // while unlit. The pool follows the avatar even with an orbiting camera.
    vec3 q=world-actor.xyz;
    float reach=length(q*vec3(1.,.72,1.));
    float dim=1.-smoothstep(.73,2.48,reach);
    vec3 unlit=rgb*dim*(cat||groupId==20||groupId==21?.60:.21);
    if(ground)unlit+=vec3(.044,.066,.096)*dim*dim*contact;
    if(npc)unlit+=vec3(.095,.071,.065)*dim;
    rgb=mix(unlit,rgb,smoothstep(0.,.92,rig(31,1).w));
    fragColor=TDOutputSwizzle(vec4(rgb,1./(1.+dist*.065)));
}

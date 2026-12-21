uniform sampler2D uRig;
in vec3 world;
in vec3 pigment;
in float dist;
flat in int groupId;
layout(location=0) out vec4 fragColor;
vec4 rig(int i,int j){return texelFetch(uRig,ivec2(j,i),0);}
float block(vec2 p){
    vec2 w=fwidth(p);
    vec2 q=abs(fract(p+.5)-.5)/max(w,vec2(.0001));
    return (1.-smoothstep(.03,1.,min(q.x,q.y)))*(1.-smoothstep(.065,.33,max(w.x,w.y)));
}
float spot(vec2 q){return exp(-dot(q,q));}
float visibility(vec3 start,vec3 L){
    vec3 inv=1./(sign(L)*max(abs(L),vec3(.0001))+vec3(.000001));
    int count=int(rig(38,0).x);
    for(int j=0;j<count;j++){
        vec3 a=(rig(96+j,0).xyz-start)*inv;
        vec3 b=(rig(96+j,1).xyz-start)*inv;
        vec3 u=min(a,b),v=max(a,b);
        float front=max(.004,max(max(u.x,u.y),u.z));
        float back=min(.99,min(min(v.x,v.y),v.z));
        if(front<back)return .045;
    }
    return 1.;
}
float bodyShade(vec3 q,vec3 dir,vec3 centre,float r){
    vec3 d=centre-q;
    float k=clamp(dot(dir,d)/max(.001,dot(dir,dir)),0.,1.);
    float span=length(d-dir*k);
    return smoothstep(.52*r,1.5*r+.1*k,span);
}
void main(){
    vec3 eye=rig(28,0).xyz;
    vec4 actor=rig(28,2);
    float t=rig(28,1).w;
    vec4 flame=rig(31,0);
    vec3 V=normalize(eye-world);
    vec3 N=normalize(cross(dFdx(world),dFdy(world)));
    if(dot(N,V)<0.)N=-N;
    vec3 n=abs(N);
    vec2 p=n.y>.71?world.xz:n.x>.71?world.zy:world.xy;
    vec3 c=pigment;
    float g=block(p),major=block(.25*p);
    bool cat=groupId==35, npc=groupId>=40;
    bool wall=groupId<20,ground=groupId==0&&N.y>.68;
    bool paint=wall&&c.r>c.b+.215;
    bool lamp=wall&&c.r>.90&&c.b>.89;
    float rim=pow(clamp(1.-abs(dot(V,N)),0.,1.),3.);
    vec3 src=flame.xyz+vec3(.0,.21,.0);
    vec3 L=src-world;
    float d2=dot(L,L);
    vec3 ld=normalize(L);
    float shade=1.,contact=1.;
    if(flame.w>.01&&d2<85.){
        shade=visibility(world+N*.015,L);
        if(wall)shade*=.26+.74*bodyShade(world,L,actor.xyz+vec3(0.,.85,0.),.38);
    }
    if(ground){
        contact-=.8*spot((world.xz-actor.xz)/vec2(.5,.42))*exp(-abs(world.y-actor.y)*5.);
        for(int i=0;i<5;i++){
            vec4 a=i==4?rig(31,2):rig(33+i,0);
            if(i!=4&&a.w<.01)continue;
            contact*=1.-.77*spot((world.xz-a.xz)/.54)*exp(-abs(world.y-a.y)*5.);
            if(d2<81.)shade*=.3+.7*bodyShade(world,L,a.xyz+vec3(0.,.84,0.),.41);
        }
    }
    float ambient=.44+.42*max(0.,N.y)+.21*max(dot(N,normalize(vec3(-.44,.83,.31))),0.);
    vec3 cold=vec3(.091,.155,.239)*ambient;
    vec3 tint=vec3(1.,.532,.203);
    float beam=(1.-smoothstep(25.,85.,d2))*flame.w*shade/(1.+.27*d2);
    float bounce=beam*(.36+1.54*max(0.,dot(ld,N)));
    vec3 H=normalize(ld+V);
    float sheen=pow(max(0.,dot(H,N)),22.);
    vec3 lantern=rig(31,2).xyz+vec3(0.,1.12,0.)-world;
    vec3 teal=vec3(.075,.63,.61)*max(0.,dot(normalize(lantern),N))/(1.+1.75*dot(lantern,lantern));
    if(wall&&!paint){
        c*=1.-.09*g-.14*major;
        if(pigment.b>pigment.r+.25){
            float ripple=.5+.5*cos(world.z*17.+1.6*sin(world.x*4.+t)+t*1.7);
            c=vec3(.058,.24,.34)+.045*ripple+.18*rim;
            sheen+=.46*ripple*rim;
        }
    }
    vec3 fill=wall?vec3(0.):vec3(.156,.17,.184);
    if(cat)fill=vec3(.34,.327,.34);
    vec3 rgb=c*(cold+fill+tint*bounce+teal)+tint*sheen*beam*(cat?.22:.58);
    rgb+=vec3(.06,.127,.206)*rim*(wall?.42:1.);
    if(paint)rgb+=vec3(.27,.126,.032);
    if(lamp)rgb=vec3(.30,.63,.79);
    if(groupId>0&&groupId<19&&abs(actor.w-float(groupId))<.25)
        rgb+=vec3(.34,.205,.045)*(.7+.3*sin(6.*t));
    if(groupId==21){
        rgb+=vec3(.145,.248,.32)*(.35+rim);
        rgb+=vec3(.59,.76,.91)*rig(32,2).x;
        rgb+=vec3(.25,.58,.94)*rig(39,0).y;
    }
    if((groupId==25||groupId==26)&&pigment.g>.8)rgb=vec3(.21,1.05,.77);
    if(npc){
        if(groupId<84){
            vec4 state=rig(33+(groupId-40)/11,1);
            rgb+=vec3(1.,.65,.31)*state.x;
            rgb+=vec3(.48,.068,.024)*state.z*state.y;
        }
        if(c.r>.97&&c.b<.30)rgb=vec3(1.45,.14+.45*c.g,.036);
        if(c.g>.97&&c.b>.83&&c.r<.76)rgb=vec3(.24+c.r*.46,1.19,1.05);
    }
    if(cat)rgb+=vec3(.84,.31,.255)*rig(32,0).z;
    if(groupId>=22&&groupId<=24){
        float v=clamp((world.y-flame.y)/max(.05,.6*flame.w),0.,1.);
        rgb=mix(vec3(1.6,.97,.47),vec3(1.7,.23,.015),v*v+.09);
    }
    float mist=1.-exp(-.0019*dist*dist);
    rgb=mix(rgb*contact,vec3(.036,.079,.125),mist*.97);
    // Zero environmental emission outside the unlit hand's reach. Measuring
    // from the avatar keeps the pool on the feet when the camera orbits.
    vec3 q=world-actor.xyz;
    float reach=length(q*vec3(1.,.72,1.));
    float dim=1.-smoothstep(.73,2.48,reach);
    vec3 unlit=rgb*dim*(cat||groupId==20||groupId==21?.64:.29);
    if(ground)unlit+=vec3(.044,.066,.096)*dim*dim*contact;
    if(npc)unlit+=vec3(.095,.071,.065)*dim;
    rgb=mix(unlit,rgb,smoothstep(0.,.92,rig(31,1).w));
    fragColor=TDOutputSwizzle(vec4(rgb,1./(1.+dist*.065)));
}

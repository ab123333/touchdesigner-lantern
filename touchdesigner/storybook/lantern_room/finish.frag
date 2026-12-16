// Pigment and seams follow each object's bind pose. Light follows its joints.
uniform sampler2D uRig;
uniform sampler2D uSurface;
in vec3 bindPos;
in vec3 pointPos;
in vec3 tint;
in vec3 eyeDir;
flat in int groupID;
in float emitLevel;
layout(location=0) out vec4 fragColor;

float halo(vec2 uv){return exp(-dot(uv,uv));}
vec3 grain(vec2 co,int k){
    vec2 r=abs(fract(co*.5)*2.-1.);
    vec2 tile=vec2(k%2,k/2);
    vec2 uv=(tile+.027+.946*r)*.5;
    return texture(uSurface,vec2(uv.x,1.-uv.y)).rgb;
}
// Three washes with feathered transitions leave the forms readable in motion.
float wash(float v){
    float bands=.36*smoothstep(.14,.26,v)+.34*smoothstep(.43,.54,v)
               +.30*smoothstep(.73,.86,v);
    return mix(v,bands,.44);
}
// Light paper core between darker pasted sheets. Fade below the pixel scale.
float ply(float depth,float warp){
    float v=depth*.257+warp;
    float keep=1.-smoothstep(.26,.52,fwidth(v));
    float q=fract(v);
    float ridge=1.-smoothstep(.065,.24,abs(q-.29));
    float seam=1.-smoothstep(.035,.21,abs(q-.61));
    return keep*(ridge-.89*seam);
}
void main(){
    int id=groupID;
    vec4 light=texelFetch(uRig,ivec2(0,31),0);
    vec4 actor=texelFetch(uRig,ivec2(1,31),0);
    vec4 prog=texelFetch(uRig,ivec2(2,32),0);
    float time=light.w;
    vec3 p=pointPos;
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    if(dot(n,eyeDir)<0.)n=-n;
    vec3 an=abs(normalize(cross(dFdx(bindPos),dFdy(bindPos))));
    bool cat=id==40;
    bool paper=id==9&&emitLevel>.5;
    bool straw=id==2&&tint.r>tint.b*1.25&&tint.g>.23;
    bool furniture=id>=13&&id<=24;
    bool board=id==20||id==21;
    bool brass=!cat&&!paper&&!straw&&tint.r>.72&&tint.g>tint.b*1.38&&tint.g>.39;
    int material=paper?3:straw?1:furniture&&!brass?0:2;

    // Follow the long axis of the boards and the stalks of the straw mantle.
    vec3 b=bindPos*(cat?.629:1.);
    vec2 uv=an.z>max(an.x,an.y)?b.xy:an.y>an.x?b.xz:b.zy;
    vec2 scale=straw?vec2(123.,178.):furniture?vec2(186.,119.):
               cat?vec2(68.):paper?vec2(127.):vec2(111.);
    vec3 ink=grain(uv/scale,material);
    float grey=dot(ink,vec3(.45,.4,.15));
    float avg=material==0?.343:material==1?.562:material==2?.468:.829;
    float mottle=clamp((grey-avg)*(material==0?2.45:1.65),-.30,.31);
    // A second pass of unprinted paper gives broken dry-brush edges on every dye.
    vec2 fiberUV=straw?uv*vec2(.034,.009):furniture?uv*vec2(.009,.031):uv*.019;
    vec3 pulp=grain(fiberUV+vec2(.28,.57),3);
    float tooth=clamp((pulp.b-.607)*3.6,-.46,.46);
    float rag=clamp((pulp.g-.79)*6.,-.52,.52);
    float paint=mottle*(cat?.50:1.)+tooth*(cat?.20:.31);
    vec3 albedo=tint*(1.+paint);
    // Cut planes on the stacked drawer fronts, bridge ends, fur and clothing.
    // The angle comes from the undeformed mesh, so the fibers turn with the paw.
    float cut=furniture?max(an.x,.35*an.z):smoothstep(.54,.97,max(an.x,an.y));
    float layer=ply(furniture?b.y:b.z,.32*mottle+.047*sin(.19*uv.x));
    float relief=cut*layer*(brass?.17:straw?.33:1.);
    albedo=albedo*(1.+.15*relief)+vec3(.092,.054,.035)*max(0.,relief);

    vec3 dir=light.xyz-p;
    float dist=length(dir);
    dir/=max(1.,dist);
    float key=wash(clamp(dot(n,dir)*.74+.36+.052*rag,.08,1.));
    float lamp=1./(1.+pow(dist/205.,2.42));
    float sky=wash(smoothstep(-.38,.86,dot(n,normalize(vec3(-.44,-.8,.38)))+.065*rag));
    float face=clamp(abs(dot(n,eyeDir)),0.,1.);
    float rim=pow(1.-face,4.)*(.94+.42*rag);
    float ember=halo((p.xy-vec2(119.,567.))/vec2(127.,112.))*exp(-abs(p.z+237.)*.0054);
    float bounced=halo((p.xy-vec2(1125.,240.))/vec2(240.,240.))*exp(-abs(p.z+131.)*.006);
    vec3 dim=mix(vec3(.265,.246,.385),vec3(.555,.491,.515),sky);
    vec3 col=albedo*(dim+vec3(1.08,.78,.41)*lamp*key
        +vec3(.98,.43,.13)*ember+vec3(.49,.24,.14)*bounced);
    if(cat){
        float lit=.61*sky+.39*key;
        col=albedo*mix(vec3(.686,.60,.70),vec3(1.075,.978,.878),lit);
        col+=albedo*vec3(.19,.114,.04)*lamp*key;
    }
    // Plum in recessed planes, ochre at the small grazing angles of the cut.
    float shade=(1.-sky)*(1.-key*lamp);
    col=mix(col,col*vec3(.81,.80,.94)+vec3(.013,.007,.027),shade*.68);
    col+=vec3(1.,.515,.188)*rim*(.028+.115*sky+.28*lamp*key);
    if(furniture&&!brass){
        // Warm illumination along the playable top faces and the rolled bevels.
        float top=smoothstep(.40,.96,-n.y);
        float bevel=an.z*an.y*2.;
        col+=albedo*(vec3(.20,.159,.093)*top+vec3(.16,.087,.05)*bevel);
        if(board)col+=albedo*vec3(.114,.13,.14);
    }
    if(brass){
        float shine=pow(max(dot(n,normalize(dir+eyeDir)),0.),22.);
        col+=vec3(.92,.53,.20)*(.26*shine+rim*.13+lamp*.054);
    }
    if(id>=6 && id<=12 && id!=9 && !brass){
        // A fine warm edge from the stove and a dark wash under the cape.
        // Keep the hands crimson and retain the angular knuckle creases.
        float glint=smoothstep(.56,.96,dot(n,normalize(vec3(-.53,-.81,.14))));
        float edge=pow(1.-face,2.)*smoothstep(-.58,.34,-n.y);
        col+=vec3(.55,.228,.049)*(.22*glint+.47*edge)*(.85+rag*.56);
        if(id==6)col*=1.-.41*smoothstep(211.,300.,bindPos.x);
        if(id==10)col*=.58+.42*smoothstep(472.,539.,bindPos.y);
        if(id==8 || id==12)col*=vec3(1.12,1.035,1.065);
    }
    if(emitLevel>0.){
        float heat=.94+.043*sin(8.*time)+.017*sin(19.*time+p.y*.09);
        vec3 em=albedo*(1.+.22*heat);
        if(paper){
            float core=halo((p.xy-light.xy)/vec2(42,53));
            em=vec3(.988,.477,.146)+vec3(.255,.325,.21)*core;
            em*=heat*(1.+.91*paint)*(.85+.15*face);
        }
        col=mix(col,em,min(1.,emitLevel*1.23));
    }
    if(!cat&&abs(p.y-actor.y)<3.1&&p.z> -65.&&actor.w<9.){
        col*=1.-.69*halo((p.xz-vec2(actor.x,125.*smoothstep(492.,620.,actor.y)))/vec2(37.,23.));
    }
    if(board&&id==20+int(prog.y))col+=vec3(.84,.52,.13)*prog.x;
    // Keep detail in the lit orange papers when the composite adds its glow.
    vec3 high=max(col-.76,vec3(0.));
    col=col-high+high/(1.+high*3.5);
    float z=dot(p-vec3(640,360,0),eyeDir);
    fragColor=TDOutputSwizzle(vec4(max(col,vec3(.008)),.5+z/3000.));
}

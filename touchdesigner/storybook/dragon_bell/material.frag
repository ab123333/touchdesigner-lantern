uniform sampler2D uRig;
uniform sampler2D uInk;
uniform sampler2D uScales;
uniform sampler2D uSource;
in vec3 bindPoint;
in vec3 world;
in vec3 pigment;
flat in int idx;
in float radiance;
layout(location=0) out vec4 fragColor;
float glow(vec2 d){return exp(-dot(d,d));}
vec3 paint(vec2 p,int k){
    if(k==27&&p.x<117.)p.x=117.-(117.-p.x)*.48;
    if(k==26&&p.x>1567.)p.x=3042.-p.x;
    vec2 u=p/vec2(1585.,992.);
    u.y=1.-u.y;
    if(k==23||k==24||k==22||k==26)return texture(uSource,u).rgb;
    return texture(uScales,u).rgb;
}
vec3 tile(vec2 uv,int i){
    vec2 q=abs(fract(.5*uv)*2.-1.);
    vec2 t=(vec2(i%2,i/2)+.035+.93*q)*.5;
    return texture(uInk,vec2(t.x,1.-t.y)).rgb;
}
float cut(float v){return 1.-smoothstep(-.68,.68,v);}
void main(){
    vec4 time=texelFetch(uRig,ivec2(0,30),0);
    vec4 cat=texelFetch(uRig,ivec2(0,31),0);
    vec4 info=texelFetch(uRig,ivec2(1,30),0);
    vec4 nose=texelFetch(uRig,ivec2(1,31),0);
    float t=time.x,b=time.z;
    float a=texelFetch(uRig,ivec2(0,32),0).x;
    vec3 view=normalize(vec3(sin(a),-.13,cos(a)));
    vec2 p=bindPoint.xy+vec2(0.,.13*bindPoint.z);
    vec2 screen=world.xy+vec2(0.,.13*world.z);
    vec3 n=normalize(cross(dFdx(world),dFdy(world)));
    if(dot(n,view)<0.)n=-n;
    vec3 normal=abs(normalize(cross(dFdx(bindPoint),dFdy(bindPoint))));
    vec3 col;
    if(idx>=21 && idx<=28){
        col=paint(p,idx);
        if(idx==26)col*=1.-.65*smoothstep(1568.,1690.,p.x);
        if(idx==27)col*=.91+.09*smoothstep(-48.,193.,p.x);
        if(idx==23){
            // The eyelids are two hooked ink strokes. The snout stays rigid.
            vec2 eye=p-vec2(706.,363.);
            vec2 d=mat2(.752,-.659,.659,.752)*eye;
            float blink=smoothstep(.0,.088,mod(t+1.31,5.17))*(1.-smoothstep(.102,.216,mod(t+1.31,5.17)));
            float shut=max(blink,smoothstep(.18,.41,time.y)*(1.-smoothstep(.25,.91,b)));
            float opening=7.2*sqrt(max(.0,1.-d.x*d.x/398.));
            float mask=cut(abs(d.x)-19.)*cut(abs(d.y)-opening);
            float close=cut(opening*(1.-shut)-abs(d.y));
            col=mix(col,vec3(.20,.089,.04)+vec3(.41,.23,.073)*smoothstep(.5,6.,abs(d.y)),mask*close*shut);
            col+=vec3(.54,.223,.02)*glow(d/vec2(14.,5.))*(1.-shut)*(.42+.4*info.w);
            col*=1.-.25*glow((p-vec2(732.,438.))/vec2(8.,4.))*nose.w;
        }
        if(idx==26){
            // Twin shutters slide apart within the opening; the shrine roof never bends.
            vec2 g=p-vec2(1521.,681.);
            float u=abs(g.x)-time.w*47.;
            float frame=cut(abs(g.x)-42.)*cut(abs(g.y)-67.);
            vec3 inside=mix(vec3(.78,.258,.046),vec3(1.,.93,.61),glow((g-vec2(0.,36.))/vec2(42.,78.)));
            vec3 panel=paint(vec2(1521.+sign(g.x)*(max(0.,u)*.68+5.),635.+mod(g.y+68.,35.)),26)*.76;
            panel+=vec3(.48,.24,.055)*cut(abs(u-3.)-1.3)+vec3(.175,.09,.024)*cut(abs(abs(g.y)-52.)-1.5);
            panel+=vec3(.76,.42,.146)*cut(abs(length(vec2(u,g.y))-15.)-2.);
            col=mix(col,mix(panel,inside,cut(u)),frame);
            col+=time.w*vec3(.25,.113,.037)*glow(g/vec2(71.,100.));
        }
        if(idx==28)col+=vec3(.19,.08,.02)*glow((p-vec2(798.,920.))/vec2(96.,75.));
    }else{
        vec3 q=bindPoint;
        bool isCat=idx==35;
        bool blade=idx>=2&&idx<=4;
        bool copper=idx==15||idx==16||pigment.r>.68&&pigment.g>.38;
        vec2 uv=normal.z>max(normal.x,normal.y)?q.xy:normal.y>normal.x?q.xz:q.zy;
        vec3 ink=tile(uv/(isCat?70.:blade?145.:189.),copper||blade?3:isCat?2:0);
        float grey=dot(ink,vec3(.37,.42,.21));
        float g=clamp((grey-(copper||blade?.83:isCat?.46:.36))*1.35,-.20,.23);
        float fiber=clamp((tile(uv*.017,3).g-.81)*3.9,-.33,.32);
        float face=abs(dot(view,n));
        float sky=dot(n,normalize(vec3(-.33,-.83,.48)));
        float key=.62*smoothstep(-.3,.67,sky)+.38*clamp(sky*.6+.5,.0,1.);
        float light=.56+.45*key;
        if(isCat)light=.64+.46*key;
        float layers=sin(2.21*(normal.x>.71?q.z:q.y)+g);
        float edge=pow(1.-face,3.);
        vec3 base=pigment*(1.+g*.77+fiber*.31+.088*layers*edge);
        col=base*vec3(1.02,.975,.95)*light;
        col+=vec3(.04,.027,.065)*(1.-key);
        col+=vec3(.33,.14,.052)*edge*(.51+.42*key);
        if(copper){
            float streak=pow(clamp(dot(n,normalize(vec3(-.46,-.315,1.))),.0,1.),20.);
            col+=vec3(.146,.117,.076)*streak;
        }
        if(blade){
            col=col*vec3(.917,.843,.82)+vec3(.034,.035,.057)*key;
            col+=vec3(.064,.031,.006)*info.w;
        }
        if(idx==15||idx==16)col+=vec3(.32,.148,.023)*step(.48,b)*exp(-max(0.,b-.48)*4.);
        col+=radiance*vec3(.42,.196,.047);
        if(isCat)col+=vec3(.043,.012,.001);
    }
    if(idx!=35 && world.z<110.){
        col*=1.-.63*glow((screen-cat.xy-vec2(0.,4.))/vec2(41.,7.5));
    }
    vec2 gleam=info.xy+vec2(44.,-16.+3.*sin(t*4.6))*(1.-smoothstep(0.,.62,(info.x-520.)/215.));
    col+=vec3(.155,.08,.012)*glow((screen-gleam)/vec2(37.,40.))*float(time.y<0.);
    float depth=dot(world-vec3(792.5,496.,0.),view);
    fragColor=TDOutputSwizzle(vec4(max(vec3(.004),col),.53+depth/2300.));
}

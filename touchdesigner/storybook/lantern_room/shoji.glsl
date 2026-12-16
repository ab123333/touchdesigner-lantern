// Lantern room, painted rear leaf. All dimensions are stage pixels.
// Only the joinery sees the receding perspective. Shadow coordinates stay
// in the same affine space as the paw cursor in compose.frag.
const vec3 sjInk=vec3(.093,.042,.063);
const vec3 sjWood=vec3(.275,.110,.101);
const vec3 sjCopper=vec3(.700,.345,.152);
const vec3 sjLight=vec3(1.,.747,.385);

float sjRect(vec2 v,vec2 b){
    vec2 t=abs(v)-b;
    return length(max(t,0.))+min(0.,max(t.x,t.y));
}
float sjMask(float d){return 1.-smoothstep(-.68,.68,d);}
void sjDab(inout vec3 c,float d,vec3 dye){c=mix(c,dye,sjMask(d));}
void sjLine(inout vec3 c,float d,vec3 dye,float w){
    sjDab(c,d-w,sjInk);
    sjDab(c,d,dye);
}
float sjGlow(vec2 v,vec2 radius){v/=radius;return exp(-dot(v,v));}
void sjRivet(inout vec3 c,vec2 q,float r){
    sjLine(c,length(q)-r,sjCopper,1.);
    sjDab(c,length(q+vec2(.23,.34)*r)-r*.5,sjLight);
}
float sjFur(vec2 q){
    vec2 uv=(q*1.59+vec2(240.,314.))/vec2(480.,360.);
    if(any(greaterThan(abs(uv-.5),vec2(.5))))return 0.;
    return texture(sTD2DInputs[1],vec2(uv.x,1.-uv.y)).a;
}
float sjSilhouette(vec2 pos){
    vec2 foot=uLight.xy+1.60*(uKnight.xy-uLight.xy)-vec2(190.,106.);
    // Establish the shadow play on the lift. The wedge then turns the
    // lamp and the puzzle takes over with its exact hand projection.
    if(uStage.x<5.)foot=vec2(1084.,368.)+(uKnight.xy-vec2(685.,478.))*vec2(.82,.67);
    vec2 q=(pos-foot)/1.60;
    vec2 offset=vec2(1.26,.24);
    return .46*sjFur(q)+.135*(sjFur(q+offset)+sjFur(q-offset)+
                             sjFur(q+offset.yx)+sjFur(q-offset.yx));
}
void sjBolt(inout vec3 c,vec2 pos,bool high){
    vec2 q=pos-(high?vec2(1165,169):vec2(1042,298));
    if(abs(q.x)>99.||abs(q.y)>60.)return;
    float low=uStage.x>=6.?smoothstep(210.,290.,uLight.y):0.;
    vec2 travel=high?vec2(0.,19.*uLight.z):vec2(-27.*low,0.);
    // Parallel keepers remain nailed to the screen. The bar and ring slide together.
    vec2 v=q-travel;
    v.y+=v.x*.064;
    vec2 bar=v+vec2(0,9);
    float anchor=high?30.:(q.x<0.?46.:35.);
    vec2 hasp=vec2(abs(q.x)-anchor,q.y+q.x*.064+(high?0.:8.));
    vec2 slot=vec2(5.6,high?24.:15.);
    float shadow=min(sjRect(bar-vec2(1,5),vec2(55,8)),sjRect(hasp-vec2(1,4),slot));
    c*=.58+.42*smoothstep(-1.,5.,shadow);
    sjLine(c,sjRect(bar,vec2(53.,6.5))-1.25,sjWood,1.8);
    sjDab(c,sjRect(bar+vec2(1,4),vec2(52.,1.)),sjCopper);
    sjDab(c,sjRect(bar-vec2(0,3),vec2(51.,1.95)),vec3(.199,.065,.067));
    sjLine(c,sjRect(hasp,slot)-.7,vec3(.325,.161,.124),1.7);
    sjDab(c,sjRect(hasp+vec2(3.6,0),vec2(.7,slot.y-.6)),sjCopper);
    sjRivet(c,vec2(hasp.x,abs(hasp.y)-slot.y+3.),1.68);
    float hoop=abs(length(v)-9.7);
    sjLine(c,hoop-2.05,mix(sjCopper,sjLight,clamp(.44+.049*v.y-.032*v.x,0.,1.)),1.5);
    sjRivet(c,bar,4.55);
    bool activeHere=high?(uStage.x>=6.&&uStage.x<8.):uStage.x==5.;
    if(activeHere)c+=vec3(.22,.099,.016)*sjGlow(v,vec2(27,24))*(.72+.28*sin(uMeta.x*4.));
}
void sjSanctuary(inout vec3 c,vec2 pos,float fiber){
    vec2 q=pos-vec2(1214.,414.);
    if(abs(q.x)>70.||q.y< -155.||q.y>1.)return;
    float openDoor=smoothstep(.47,1.,uLight.z);
    vec2 d=q+vec2(0,46);
    c*=1.-.42*sjMask(sjRect(d-vec2(3,1),vec2(56,48)));
    if(abs(d.x)<=46. && abs(d.y)<47.){
        // A second warm, moonlit passage emerges between the pocket doors.
        c=mix(vec3(.78,.285,.091),vec3(1.,.84,.416),sjGlow(d-vec2(0,18),vec2(35,53)));
        c+=vec3(.11,.08,.04)*sin(.14*d.y+sin(.028*d.x));
        vec2 k=d+vec2(1,6);
        sjDab(c,max(length(k)-12.,11.8-length(k-vec2(5.,-3.))),vec3(1.,.948,.761));
        vec2 door=vec2(abs(d.x)-22.5-47.*openDoor,d.y);
        if(abs(door.x)<22.7){
            float inset=abs(door.x)-19.;
            vec3 panel=mix(vec3(.423,.119,.074),vec3(.754,.290,.102),.7*sjGlow(door-vec2(-15,22),vec2(28.,41.)));
            sjLine(c,sjRect(door,vec2(21.,46.)),panel,1.3);
            sjDab(c,sjRect(door,vec2(18.3,43.)),panel*.69);
            sjDab(c,max(abs(mod(door.x+6.5,13.)-6.5)-1.2,inset),sjCopper);
            sjLine(c,abs(door.y)-2.8,sjCopper,1.15);
            sjRivet(c,door+vec2(14.,0.),3.);
            c+=vec3(.28,.088,.015)*exp(-abs(door.x+21.)*.16);
        }
    }
    vec2 post=vec2(abs(d.x)-49.,d.y);
    sjLine(c,sjRect(post,vec2(4.75,46.)),sjWood,2.);
    sjDab(c,sjRect(post+vec2(3.,0),vec2(.67,45.)),sjCopper);
    sjLine(c,sjRect(q+vec2(0,4),vec2(54,3.6)),sjWood,1.8);
    sjLine(c,sjRect(q+vec2(0,94),vec2(55,5.2)),sjWood,1.7);
    sjDab(c,sjRect(q+vec2(0,90),vec2(55,.55)),sjCopper);
    sjRivet(c,vec2(abs(q.x)-49.,q.y+93.),2.5);
    // Indigo glazed shingles fan out between a curved ridge and the bell eaves.
    vec2 e=q+vec2(0,98.);
    float u=abs(e.x)/60.;
    float lip=e.y+14.*u*u*u;
    float roof=max(max(-lip-35.+25.*u,lip),abs(e.x)-60.);
    sjLine(c,roof,vec3(.157,.094,.149),2.);
    if(roof<0.){
        float rib=mod(e.x*(1.-.023*lip)+6.,12.)-6.;
        c+=vec3(.056,.033,.066)*smoothstep(-5.,4.,rib);
        sjDab(c,abs(rib+4.)-.75,sjInk);
        sjDab(c,abs(rib+2.8)-.46,vec3(.405,.215,.227));
    }
    sjLine(c,max(abs(lip)-2.,abs(e.x)-60.),sjWood,1.8);
    sjDab(c,max(abs(lip+1.)-.64,abs(e.x)-60.),sjCopper);
    sjRivet(c,vec2(abs(e.x)-60.,e.y+14.),3.2);
    vec2 cap=e+vec2(0,30.);
    cap.y+=.0045*cap.x*cap.x;
    sjLine(c,sjRect(cap,vec2(32.,4.)),sjWood,1.8);
    sjDab(c,sjRect(cap+vec2(0,3.),vec2(32.,.81)),sjCopper);
    vec2 medallion=e+vec2(0.,18.);
    sjLine(c,length(medallion)-9.6,sjCopper,1.6);
    sjDab(c,length(medallion)-7.9,sjWood);
    float flower=length(medallion)-4.4-1.41*cos(5.*atan(medallion.y+.001,medallion.x));
    sjDab(c,flower,sjLight);
    sjDab(c,length(medallion)-1.9,sjWood);
    c+=vec3(.255,.112,.018)*openDoor*sjGlow(q+vec2(0,18),vec2(50,37))
       *(1.-smoothstep(46.,64.,abs(q.x)));
    c*=1.+fiber*.082;
}
vec3 shojiPage(vec3 base,vec2 pos){
    if(pos.x<862.||pos.x>1282.||pos.y<56.||pos.y>415.)return base;
    float x=pos.x-1072.;
    float top=103.-x*.178;
    float bottom=401.-x*.034;
    float d=max(abs(x)-197.,max(top-pos.y,pos.y-bottom));
    float fiber=rice(pos)-.5;
    float rough=.29*sin(.173*pos.x+.069*pos.y)+fiber*.85;
    vec3 c=base;
    if(d<9.){
        float flicker=.985+.017*sin(6.7*uMeta.x)+.012*cos(10.7*uMeta.x);
        vec2 lamp=vec2(1095.+.45*(uLight.x-302.),271.-.56*(uLight.y-210.));
        float light=sjGlow(pos-lamp,vec2(140,127))*flicker;
        vec3 plum=vec3(.303,.162,.184);
        vec3 umber=vec3(.623,.305,.184);
        vec3 paperColor=mix(plum,umber,sqrt(light));
        paperColor=mix(paperColor,vec3(1.14,.715,.342),light);
        vec2 grid=vec2((x+197.)/394.,(pos.y-top)/(bottom-top));
        grid.x+=.070*grid.x*(1.-grid.x);
        vec2 cell=grid*vec2(9.,6.);
        vec2 id=floor(cell);
        vec2 edge=abs(fract(cell+.5)-.5)*vec2(44.,48.);
        float stain=.034*sin(dot(id,vec2(1.7,8.29)));
        paperColor*=1.+.241*fiber+stain+.047*(rice(pos*.24)-.5);
        float showShadow=uStage.x>=5.?1.:
            smoothstep(605.,665.,uKnight.x)*(1.-smoothstep(745.,789.,uKnight.x));
        if(showShadow>0.)paperColor*=1.-vec3(.77,.80,.78)*showShadow*sjSilhouette(pos);
        // The paper panels are mounted behind the wooden grid. Leave their
        // uneven inner shadows on the lit side, even under the moving cat.
        float lineWidth=min(edge.x,edge.y)+.47*rough;
        paperColor*=.79+.21*smoothstep(.8,6.2,lineWidth);
        sjDab(paperColor,lineWidth-1.18,mix(sjInk,vec3(.341,.147,.099),light));
        float stile=abs(pos.x-965.+rough);
        sjLine(paperColor,stile-3.8,sjWood,1.5);
        sjDab(paperColor,abs(stile-2.7)-.45,sjCopper*.6);
        sjLine(c,d+rough-4.8,sjWood,2.);
        sjDab(c,abs(d+rough-1.6)-.95,vec3(.496,.228,.127));
        sjDab(c,d+rough+3.,paperColor);
        c*=1.+fiber*.046;
    }
    sjBolt(c,pos,false);
    sjBolt(c,pos,true);
    sjSanctuary(c,pos,fiber);
    return c;
}

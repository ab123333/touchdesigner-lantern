// Windbell School. A side-on timber theatre, with a 120-dot stage grid.
// Input 0 is the live cat, input 4 is the live crescent. All scenery is drawn here.
uniform vec4 uPieces;
uniform vec4 uGrip;
uniform vec4 uBook;   // page, destination page, turn phase, seconds
uniform vec4 uAction; // gesture charge, objective bit mask, flash, exit open
uniform vec4 uStage;  // bridge extension, selected upper bell, end, live pose
uniform vec4 uCast;  // Actor foot x/y, page landing progress, target x
uniform vec4 uBlade; // Crescent world position (xy) and active flag
uniform vec4 uWay; // time since unlock, last lamp, nearby lamp, next x
uniform vec4 uWind;   // plank fitted, fitting in progress, door open fraction
out vec4 fragColor;

const vec2 resolution = vec2(1280.,720.);
const float PI = 3.14159265;
const vec3 stock = vec3(.975,.876,.664);
const vec3 gold = vec3(.98,.75,.31);

float lineDist(vec2 p,vec2 a,vec2 b){
    vec2 d=b-a;
    return length(p-a-d*clamp(dot(p-a,d)/max(.001,dot(d,d)),0.,1.));
}
float boxDist(vec2 p,vec2 halfSize){
    vec2 q=abs(p)-halfSize;
    return min(max(q.x,q.y),0.)+length(max(q,0.));
}
float cover(float distance){ return 1.-smoothstep(-.55,.65,distance); }
void paint(inout vec3 dst,vec3 pigment,float dist){ dst=mix(dst,pigment,cover(dist)); }
float ring(vec2 p,float r,float w){return abs(length(p)-r)-w;}
vec2 world(float x,float y){return resolution*vec2(.5+x/20.,.3+y/11.25);}
float flag(float mask,int bit){return mod(floor(mask/exp2(float(bit))),2.);}
float grain(vec2 p){
    return fract(52.9829189*fract(dot(floor(p),vec2(.06711056,.00583715))));
}
mat2 rotateBy(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}

float clockS,pan;
const vec3 walnut = vec3(.209,.116,.092);
const vec3 vermilion = vec3(.77,.222,.108);
const vec3 peacock = vec3(.116,.351,.311);
const vec3 brass = vec3(.895,.592,.238);
const vec3 candle = vec3(1.,.91,.657);

float deckle(vec2 p){
    return .31*sin(.58*p.x+.23*p.y)+.19*sin(.59*p.y-.44*p.x);
}
float grainWood(vec2 p){
    float grainLine=p.y*.96+sin(.148*p.x+2.*sin(p.y*.34))*1.07;
    return .054*sin(grainLine)+.022*sin(3.2*grainLine+.84*cos(p.x*.63));
}
float lozenge(vec2 p,float size){
    return (abs(p.x)+abs(p.y)-size)*.707;
}
void brassStud(inout vec3 pigment,vec2 p,float size){
    float d=length(p)-size;
    paint(pigment,walnut,d-1.);
    paint(pigment,brass,d);
    paint(pigment,candle,length(p+vec2(.28,-.28)*size)-.43*size);
}

vec4 teaCrate(vec2 p){
    p.y-=33.;
    vec2 q=abs(p);
    float edge=boxDist(p,vec2(35.7,29.8))-1.8+deckle(p);
    vec3 c=mix(vec3(.435,.191,.098),vec3(.788,.464,.22),.55+p.y*.009);
    c+=grainWood(p.yx);
    float slat=abs(mod(p.x+8.1,16.2)-8.1);
    paint(c,walnut,slat-1.);
    paint(c,brass,abs(slat-1.9)-.55);
    float inset=boxDist(p,vec2(28.6,23.9));
    float crossbar=abs(q.y-.813*q.x);
    paint(c,walnut,crossbar-5.8);
    paint(c,vec3(.796,.486,.24)+grainWood(vec2(p.x,crossbar)),crossbar-4.1);
    paint(c,stock,abs(p.y+.813*p.x-3.)-.68);
    if(inset>-.8){
        vec3 wood=vec3(.7,.366,.17)+grainWood(q.y-23.9>q.x-28.6?p:p.yx);
        paint(c,walnut,-.8-inset);
        paint(c,wood,1.35-inset);
        paint(c,brass,abs(inset-2.2)-.63);
        paint(c,stock,max(edge+2.,abs(p.y-28.25)-.8));
        paint(c,walnut,max(17.-q.x,17.-q.y));
        paint(c,peacock,max(19.-q.x,18.-q.y));
        brassStud(c,q-vec2(30.8,24.2),2.95);
    }
    // Vermilion maker's stamp with a gilded knot.
    float tag=lozenge(p,12.5);
    paint(c,walnut,tag-1.6);
    paint(c,gold,tag);
    paint(c,vermilion,tag+1.6);
    paint(c,stock,abs(tag+5.)-.78);
    paint(c,walnut,-edge-1.6);
    return vec4(c,cover(edge));
}

vec4 silkSeal(vec2 p){
    // Ribbon tied between two turned bamboo pegs.
    vec2 s=p-vec2(0.,89.);
    float wave=(sin(.066*p.y+clockS*3.2)+.47*sin(.047*p.y-clockS*3.8));
    p.x+=wave*3.2*sin(.0157*p.y);
    float strip=boxDist(p-vec2(0,98),vec2(15.2,87.))+deckle(p)*.44;
    vec3 c=vermilion*(.836+.094*cos(.067*p.y-clockS*3.)+.16*cos(.175*p.x));
    paint(c,brass,abs(abs(p.x)-10.7)-1.15);
    paint(c,candle,abs(p.x+12.5)-.68);
    vec2 brocade=vec2(p.x,mod(p.y+5.,18.)-9.);
    c=mix(c,gold,.58*cover(abs(lozenge(brocade,5.7))-.68));
    paint(c,walnut,-strip-1.95);
    float d=strip;
    // Wooden top and foot with matching brass caps.
    vec2 q=vec2(p.x,abs(p.y-99.)-88.);
    float cap=min(boxDist(q,vec2(24,4)),boxDist(q,vec2(16.6,7)));
    paint(c,walnut,cap-2.);
    paint(c,vec3(.491,.259,.139)+grainWood(q),cap);
    paint(c,brass,max(18.-abs(q.x),cap));
    paint(c,stock,boxDist(q-vec2(0,2),vec2(22,.7)));
    d=min(d,cap-2.);
    s.x+=3.*sin(5.87+clockS*3.2);
    float r=length(s);
    float scallops=cos(9.*atan(s.y,s.x)+.86);
    float wax=r-32.-scallops*1.64+deckle(s);
    paint(c,walnut,wax-2.);
    paint(c,vec3(.52,.128,.076),wax);
    paint(c,vermilion,wax+3.4);
    paint(c,brass,r-26.);
    paint(c,candle,r-24.5);
    paint(c,vec3(.629,.123,.065),r-22.8);
    // A floral bookbinder's clasp, scored along the slash line.
    vec2 petal=abs(s);
    float knot=min(abs(length(petal-vec2(6.7))-6.56)-1.29,abs(lozenge(petal,13.7))-1.02);
    paint(c,gold,knot);
    brassStud(c,s,3.45);
    float sheen=1.-smoothstep(0.,5.,abs(s.x+.49*s.y-98.*(fract(clockS*.54)-.5)));
    c=mix(c,candle,sheen*.35*cover(r-25.));
    return vec4(c,cover(min(d,wax-2.)));
}

vec4 foldedCharm(vec2 p,bool star,bool live){
    int id=star?0:1;
    bool hover=live && uGrip.x>.5 && uGrip.z==float(id);
    bool held=live && uGrip.x>.5 && uGrip.w==float(id);
    p.y-=46.;
    p=rotateBy((held?.29:.052)*sin(clockS*(held?5.5:2.1)+float(id)))*p;
    p*=held?.903:hover?.963:1.;
    float a=atan(p.x,p.y+.001);
    float sectors=star?5.:4.;
    float fold=a*sectors;
    // Rounded points, with the round bottom petal resting on the ground.
    float r=length(p);
    float rim=star?31.+8.7*cos(fold)+2.3*cos(fold*2.):35.+6.*cos(fold);
    float shape=r-rim+deckle(p)*.62;
    float edge=shape+min(0.,.095*p.y-.067*p.x);
    vec3 dye=star?vec3(.895,.336,.148):vec3(.182,.58,.461);
    vec3 c=mix(dye*.704,dye*1.1,smoothstep(-.12,.05,sin(fold)));
    c*=.932+.113*cos(fold+1.2*r/rim);
    c=mix(c,stock,.40*cover(abs(sin(fold*.5))*r*.5-.86));
    float thread=abs(shape+6.1)-.87;
    paint(c,star?gold:stock,thread);
    paint(c,held?candle:walnut,-shape-1.94);
    if(hover || held)paint(c,gold,-shape-3.5);
    vec2 core=p*vec2(1.,1.075);
    float center=length(core)-11.1+.93*cos(fold);
    paint(c,walnut,center-1.);
    paint(c,brass,center+.7);
    paint(c,candle,center+2.3);
    brassStud(c,p,4.23);
    if(shape>0.)c=mix(walnut,dye*.53,cover(edge+2.));
    return vec4(c,cover(edge));
}

vec4 paperGust(vec2 p){
    float f=clamp(min(p.x+84.,84.-p.x)*.063,0.,1.);
    // Each wind stroke is a separately inked, tapering curl with a trailing glint.
    float row=floor(p.y/44.5);
    float z=mod(p.y,44.5)-22.;
    float age=fract(clockS*(.87+.07*row)+row*.31);
    float x=p.x-(97.-age*239.);
    vec2 q=vec2(x,z-3.1*cos(p.x*.057+clockS*3.+row));
    float curl=length(q)-11.85;
    float arc=max(abs(curl),min(q.x,q.y));
    float tail=max(-q.x,max(q.x-124.,abs(q.y-11.85+4.*sin(q.x*.052+clockS*2.))));
    float d=min(arc,tail)-3.1+clamp(q.x*.020,0.,2.8);
    float e=max(max(14.-q.x,q.x-94.),abs(q.y-.7+3.*sin(q.x*.071))-1.05);
    float knot=abs(length(q-vec2(-1.3,3.))-7.6)-1.;
    d=min(min(d,e),max(knot,-q.x));
    vec3 c=mix(vec3(.094,.427,.408),vec3(.63,.891,.737),cover(d));
    c=mix(c,candle,cover(d+1.1));
    float opacity=cover(d-1.1)*f*.96;
    // Wind carries flecks from the ginkgo bough in the illustration.
    float speck=fract(clockS*1.14+row*.57);
    vec2 chip=rotateBy(speck*6.2)*vec2(p.x-99.+193.*speck,z+8.+3.*sin(speck*8.));
    float leaf=length(chip*vec2(.58,1.))-4.;
    c=mix(c,mix(brass,gold,cover(chip.y)),cover(leaf));
    return vec4(c,max(opacity,cover(leaf)*f));
}

vec4 schoolBell(vec2 p){
    float hit=flag(uAction.y,4);
    float swing=.055*sin(clockS*2.4)+(uAction.y==31.?hit:0.)*uAction.z*.54*sin(23.*(1.-uAction.z));
    // Carved wooden bracket with brass finial, diagonal strut and broad feet.
    vec2 post=p-vec2(73,0);
    float shaft=boxDist(post-vec2(0,96),vec2(7,88));
    float support=lineDist(post,vec2(0,154),vec2(-46,195))-3.3;
    float arm=boxDist(p-vec2(31.,196),vec2(55,5.));
    float shoe=min(boxDist(post-vec2(0,6),vec2(20,4)),boxDist(post-vec2(0,14),vec2(13,6)));
    float cap=min(boxDist(post-vec2(0,207),vec2(10,4)),length(post-vec2(0,218))-7.);
    float d=min(min(min(arm,support),shaft),min(shoe,cap));
    vec3 c=walnut;
    paint(c,vec3(.548,.242,.123)+grainWood(post.yx),min(support,shaft));
    paint(c,brass,max(shaft,abs(post.x+4.2)-.95));
    paint(c,peacock,shoe);
    paint(c,brass,min(cap,boxDist(post-vec2(0,22),vec2(9,1.8))));
    paint(c,walnut,arm-1.4);
    paint(c,vec3(.59,.268,.108)+grainWood(p),arm);
    paint(c,brass,max(arm,abs(p.y-198.8)-.78));
    brassStud(c,post-vec2(0,196),3.15);
    vec2 s=rotateBy(swing)*(p-vec2(0,191))+vec2(0,59);
    float cord=lineDist(s,vec2(0,59),vec2(0,29))-1.53;
    float clapper=length(s-vec2(0,-29.5))-7.;
    vec2 streamer=rotateBy(-swing*.63-.11*sin(clockS*3.6))*(s+vec2(0,36));
    streamer.x+=sin(streamer.y*.106+clockS*2.)*2.;
    float ribbon=max(abs(streamer.x)-6.8,max(streamer.y,-streamer.y-39.+.66*streamer.x));
    float hanger=ring(s-vec2(0,38.),5.,2.);
    d=min(d,min(min(hanger,cord),min(clapper,ribbon)));
    paint(c,walnut,cord-1.);
    paint(c,walnut,min(ribbon,clapper)-2.);
    paint(c,brass,min(hanger,clapper));
    paint(c,vermilion,ribbon);
    paint(c,gold,max(ribbon+.9,abs(abs(streamer.x)-3.9)-.75));
    // Rolled lip and lotus fringe. The moving clapper has its own pivot.
    float span=19.+.0052*(s.y-19.)*(s.y-19.);
    float shell=max(abs(s.x)-span,max(-s.y-21.,s.y-31.+.031*s.x*s.x));
    float lip=boxDist(s-vec2(0,-22),vec2(33.,2.2))-1.68;
    d=min(d,min(shell,lip));
    paint(c,walnut,shell-2.);
    vec3 metal=mix(vec3(.631,.326,.099),vec3(1.,.795,.307),.60+.40*cos((s.x+7.)*.133));
    metal*=.87+.13*cos(s.y*.131);
    metal=mix(metal,candle,.23*hit+.31*hit*uAction.z);
    paint(c,metal,shell);
    paint(c,walnut,max(shell,abs(s.y+11.)-1.2));
    paint(c,stock,max(shell,abs(s.y+14.)-1.46));
    paint(c,candle,max(shell+2.,abs(s.x+span-3.)-1.15));
    paint(c,walnut,lip-1.8);
    paint(c,brass,lip);
    paint(c,candle,max(lip+1.,abs(s.y+21.)-.98));
    float crest=lozenge(s-vec2(0,5),10.2);
    paint(c,walnut,crest-1.6);
    paint(c,hit>.5?vermilion:peacock,crest);
    paint(c,gold,lozenge(s-vec2(0,5),4.1));
    return vec4(c,cover(d-2.));
}

vec4 bookmarkGate(vec2 p){
    float lit=uWind.x;
    float t=lit*smoothstep(0.,1.,uWind.z);
    vec2 q=abs(p);
    float feet=boxDist(q-vec2(50.,7.),vec2(17.,5.));
    float posts=boxDist(q-vec2(50.,78.),vec2(7.,69.));
    float rail=boxDist(p-vec2(0,147),vec2(66,7));
    float frame=min(rail,min(feet,posts));
    vec3 c=walnut;
    paint(c,vec3(.61,.194,.093)+grainWood(p.yx),posts);
    paint(c,brass,max(posts,abs(q.x-46.)-.81));
    paint(c,peacock,feet);
    paint(c,brass,min(boxDist(q-vec2(50.,13.),vec2(10,2)),rail));
    float d=min(frame,boxDist(p-vec2(0,71),vec2(45,69)));
    if(q.x<44. && p.y<144.){
        float openWidth=39.*t;
        float dx=q.x-openWidth;
        if(dx<0.){
            float shafts=.5+.5*cos(.398*p.x+.06*p.y+clockS*.98);
            c=mix(vec3(.956,.539,.158),candle,.58+.36*shafts);
            float edge=length((p-vec2(0,65.))*vec2(1.,.41));
            c=mix(c,vec3(1.,1.,.929),.84*(1.-smoothstep(14.,44.,edge)));
            // Brass inlay lights the way back to the map.
            vec2 arrow=vec2(mod(p.x-2.*sin(clockS*3.),20.)-10.,abs(p.y-68.));
            float mark=lineDist(arrow,vec2(-5.,10.),vec2(4.,0.));
            c=mix(c,peacock,cover(mark-2.5)*cover(abs(p.x)-18.5));
        }else{
            float u=dx/(44.-openWidth);
            c=vec3(.183,.355,.31)+grainWood(vec2(p.y,u*40.))*.52;
            float border=min(u,1.-u);
            if(border<.117||abs(p.y-76.)>47.)c=vec3(.131,.242,.214);
            if(abs(border-.12)<.026||abs(abs(p.y-76.)-47.)<1.)c=brass;
            if(abs(p.y-109.)<22.&&abs(u-.5)<.3){
                c=stock*.89;
                if(abs(mod(u*5.,1.)-.5)<.13 || abs(p.y-109.)<1.)c=walnut;
            }
            if(t<.8)brassStud(c,vec2(dx-6.,p.y-66.),3.);
        }
    }
    float rise=.00156*p.x*p.x;
    float roof=max(max(151.-p.y+rise,abs(p.x)-76.),p.y-181.+.326*abs(p.x));
    float eaves=max(abs(p.x)-78.,abs(p.y-152.-rise)-3.5);
    d=min(d,min(roof,eaves));
    paint(c,walnut,roof-2.);
    vec3 tile=vec3(.167,.355,.312)+.067*sin(p.x*.49+sign(p.x)*p.y*.168);
    paint(c,tile,roof);
    paint(c,walnut,eaves-2.);
    paint(c,brass,eaves);
    paint(c,stock,max(eaves,abs(p.y-153.-rise)-.88));
    vec2 badge=p-vec2(0,153.);
    float tag=length(badge)-14.;
    paint(c,walnut,tag-2.);
    paint(c,lit>.5?gold:brass,tag);
    paint(c,vermilion,tag+2.);
    paint(c,candle,abs(lozenge(badge,9.))-1.35);
    return vec4(c,cover(d-1.9));
}

// Four shallow, separately painted flats. Parallax comes from the stage camera,
// never from warping a landscape texture. Distances are in stage dots, +y up.

float wash(vec2 p,vec2 radius){
    vec2 q=p/radius;
    return exp(-dot(q,q));
}
void applyPaper(inout vec3 c,vec4 prop,vec2 p,float depth){
    float lint=grain(p)-.5;
    c=mix(c,prop.rgb+lint*.036+deckle(p)*.018,prop.a*depth);
}
void sparrow(inout vec3 c,vec2 p,float beat){
    float up=4.4+4.8*cos(beat);
    vec2 q=vec2(abs(p.x),p.y);
    float curve=q.x*.12+sin(q.x*.14)*up+.16*q.x;
    float feather=max(abs(q.y-curve)-1.64+q.x*.083,q.x-18.);
    c=mix(c,vec3(.204,.365,.353),cover(feather)*.77);
}
void cloud(inout vec3 c,vec2 p){
    // A single cut edge below each roll of scalloped paper cloud.
    if(abs(p.x)>146.||abs(p.y)>59.)return;
    float d=min(length(p-vec2(-36,-5))-43.,length(p-vec2(18,-21))-66.);
    d=min(d,length(p-vec2(72,-9))-34.);
    d=min(d,boxDist(p-vec2(6,4),vec2(122,1))-8.);
    d=max(-p.y,d);
    c=mix(c,vec3(1.,.996,.898),.63*cover(d+deckle(p)));
    c=mix(c,vec3(.888,.702,.437),.35*cover(abs(d)-.65));
    paint(c,vec3(.995,.949,.805),lineDist(p,vec2(-140,-9),vec2(12,-9))-.84);
}
vec3 landscape(vec2 p){
    vec2 a=p-vec2(pan*.91,0.);
    vec3 sky=mix(vec3(1.,.946,.79),vec3(.932,.935,.842),smoothstep(175.,585.,a.y));
    float sun=length(a-vec2(339,375))-62.+deckle(a);
    sky=mix(sky,vec3(.975,.557,.318),cover(sun)*.76);
    sky=mix(sky,stock,cover(abs(sun+6.)-.77)*.59);
    cloud(sky,a-vec2(405.+11.*sin(clockS*.13),355));
    cloud(sky,(a-vec2(-361.+14.*cos(clockS*.17),381))*1.27);
    vec2 b=a-vec2(-130+47.*sin(clockS*.14),314.+9.*sin(clockS*.54));
    if(abs(b.x)<135.&&abs(b.y)<84.){
        sparrow(sky,b,clockS*3.);
        sparrow(sky,(b-vec2(-52,19))*1.37,clockS*3.2+.72);
        sparrow(sky,(b-vec2(-105,-4))*1.61,clockS*2.6+2.);
    }
    // Haze separates the folded mountain ridge from the far riverbank.
    for(int i=0;i<2;i++){
        float t=float(i);
        float x=p.x-(.81-.191*t)*pan+374.*t;
        float y=167.-49.*t+60.*cos(.0102*x+2.91)+21.*sin(.021*x)+15.*cos(.033*x);
        y+=38.*sin(.0052*x+.49)+18.*sin(.017*x+1.61);
        y=max(82.,y)+.32*sin(x*.433)+.35*sin(x*.213);
        float edge=p.y-y;
        vec3 pigment=mix(vec3(.517,.715,.687),vec3(.328,.578,.573),t);
        // A sparse dry-brush pass follows each flank, staying clear of the lane.
        float scratch=sin(.026*x+.034*p.y+.87*sin(x*.047));
        float engraving=smoothstep(.66,.96,sin(.57*x+.51*edge+scratch*2.3));
        pigment+=.063*engraving*smoothstep(.4,.92,scratch)*smoothstep(-110.,-25.,edge);
        float haze=smoothstep(69.,y+18.,p.y);
        pigment=mix(vec3(.859,.871,.761),pigment,.18+.63*haze);
        sky=mix(sky,vec3(1.,.953,.812),cover(edge-2.4)*.82);
        sky=mix(sky,pigment,cover(edge));
    }
    if(p.y<80.){
        float ripple=sin(p.y*.24+a.x*.004+clockS*.73)+.4*cos(a.x*.054+clockS*.44);
        sky=vec3(.542,.747,.69)+.026*ripple;
        float wave=abs(mod(p.y+.83*cos(a.x*.038),12.)-6.)-.85;
        sky=mix(sky,candle,cover(wave)*.69*smoothstep(.18,.78,ripple));
        sky=mix(sky,stock,.67*cover(abs(p.y-79.)-.53));
    }
    return sky;
}

// The playable plane crosses the plank ends at y=0. Each ledge has a sawn
// face, mortise pins, a shallow brass rail and a separate shadow below its lip.
vec3 boards(vec2 p){
    float x=p.x+.00127*(p.x-pan)*(p.y+8.);
    float depth=p.y+43.;
    float row=floor(depth/28.);
    float seam=mod(depth,28.);
    float end=mod(x+row*174.,334.);
    float phase=floor((x+row*174.)/334.)*.69+row*1.4;
    float vein=seam+.52*sin(x*.017+phase)+.73*cos(x*.027+seam*.29);
    float wood=.021*cos(phase*3.28)+.015*sin(vein*.91)+.011*sin(vein*2.21)
              +.059*exp(-.22*abs(seam-26.));
    float edge=min(min(end,334.-end),min(seam,28.-seam));
    vec3 c=vec3(.831,.526,.295)+vec3(.081,.115,.082)*smoothstep(-42.,41.,p.y)+wood;
    c=mix(c,vec3(.537,.271,.149),cover(edge-.64)*.82);
    c=mix(c,candle,cover(abs(edge-1.69)-.54)*.55);
    float nail=length(vec2(end-10.,abs(seam-14.)-6.));
    c=mix(c,walnut,cover(nail-1.45)*.68);
    return c;
}

vec3 apron(vec2 p){
    // Recessed timber frame cut with half-round arches. Sparse gilded studs
    // follow the actual joints instead of a busy printed decoration.
    vec3 c=vec3(.347,.149,.106)+grainWood(p)*.38;
    float x=mod(p.x+126.,252.)-126.;
    float y=p.y+97.;
    float band=boxDist(vec2(x,y),vec2(96.,14.))-10.;
    c=mix(c,vec3(.608,.259,.137)+.60*grainWood(p),cover(band));
    paint(c,vec3(.84,.472,.198),abs(band+4.)-.82);
    paint(c,walnut,max(112.-abs(x),abs(y)-24.));
    paint(c,peacock,max(115.-abs(x),abs(y)-22.));
    brassStud(c,vec2(abs(x)-126.,y),5.4);
    if(p.y>-72.)c=mix(c,walnut,.75*cover(p.y+62.));
    paint(c,walnut,abs(p.y+55.)-13.);
    paint(c,vermilion+grainWood(p)*.7,abs(p.y+55.)-9.);
    paint(c,brass,abs(p.y+61.)-1.7);
    paint(c,candle,abs(p.y+47.)-.85);
    return c;
}
void contact(inout vec3 c,vec2 p,float w,float h,float opacity){
    c*=1.-vec3(.69,.82,.72)*opacity*wash(p,vec2(w,h));
}
void sceneResponse(inout vec3 c,vec2 p){
    // Every effect starts at the actual event, not at a looping screen position.
    float t=1.-uAction.z;
    int m=int(uAction.y+.5);
    if(m==0||m>31||t>=.998)return;
    vec2 origin=120.*(m==1?vec2(-6.12,.08):m==3?vec2(-4.695,.6):
                      m==7?vec2(-2.59,.786):m==15?vec2(.01,.82):vec2(4.15,1.13));
    vec2 q=p-origin;
    if(any(greaterThan(abs(q),vec2(196.,188.))))return;
    float fade=1.-smoothstep(.49,1.,t);
    vec3 col=c;
    vec3 eventInk=m==7?vermilion:m==15?peacock:brass;
    if(m==7){
        // A diagonally split wax seal falls away in two separate halves.
        for(int i=0;i<2;i++){
            float side=i==0?-1.:1.;
            vec2 drift=vec2(78.*side,110.-213.*t+25.*side)*t;
            vec2 piece=rotateBy(side*t*4.)*(q-drift);
            float cut=side*(piece.x-.59*piece.y);
            float d=max(length(piece)-31.,-cut);
            paint(col,walnut,d-1.85);
            paint(col,vermilion,d);
            paint(col,gold,max(abs(length(piece)-23.5)-1.6,-cut));
            paint(col,candle,max(abs(cut-1.8)-1.,d));
        }
    }
    if(m==31){
        // Two expanding pairs of sound marks give a visible response even muted.
        for(int i=0;i<2;i++){
            float delay=.19*float(i);
            float beat=clamp((t-delay)*1.48,0.,1.);
            float d=max(ring(q,35.+71.*beat,1.37),abs(q.y)-abs(q.x)*.81);
            col=mix(col,candle,cover(d)*(1.-beat)*smoothstep(0.,.15,beat));
        }
    }
    float size=m==1?.49:m==3?.77:1.;
    for(int i=0;i<12;i++){
        float n=float(i);
        float angle=.524*n+.6+.13*sin(n*5.1);
        float radius=19.+(78.+44.*sin(n*3.62))*t;
        vec2 loc=vec2(cos(angle),sin(angle))*radius;
        loc.y+=t*(146.-165.*t);
        if(m==15)loc.x+=74.*t;
        vec2 s=q-size*loc;
        if(max(abs(s.x),abs(s.y))>15.)continue;
        s=rotateBy(angle+sin(n+2.)*t*3.)*s/size;
        float d=lozenge(s*vec2(1.,.52),4.6-2.64*t);
        if(i%3==0){
            vec2 a=abs(s);
            d=min(d,lozenge(a.yx*vec2(1.6,.55),3.3));
        }
        paint(col,walnut,d-.85);
        paint(col,i%3==0?candle:i%3==1?gold:eventInk,d);
    }
    c=mix(c,col,fade);
}
// Only the current exercise gets moving wind and an active feedback mark.
void turbine(inout vec3 c,vec2 p,int m){
    if(m<7 || m>15 || abs(p.x)>166. || p.y>222. || p.y< -24.)return;
    vec2 post=p-vec2(89.,7.);
    float t=m==7?smoothstep(.0,.42,1.-uAction.z):1.;
    float tail=m==15?smoothstep(.0,.59,1.-uAction.z):0.;
    float height=mix(-72.,95.,t*(1.-tail));
    vec2 axle=post-vec2(0,height);
    contact(c,post-vec2(0,-7),37.,8.,.51);
    float shoe=boxDist(post-vec2(0,-3),vec2(22,4));
    paint(c,walnut,shoe-2.);
    paint(c,peacock,shoe);
    if(p.y<7. || tail>=.999)return;
    if(height>0.){
        float shaft=lineDist(post,vec2(0,-2),vec2(0,height))-4.9;
        paint(c,walnut,shaft-2.);
        paint(c,vec3(.545,.228,.126)+grainWood(post.yx),shaft);
        paint(c,brass,max(abs(post.x+2.4)-.73,shaft));
    }
    // Five rigid blades revolve on the bronze hub. When the dash succeeds,
    // the wheel coasts to a stop while the whole assembly sinks below the deck.
    float phase=clockS*4.87;
    if(m==15){
        float elapsed=(1.-uAction.z)/1.65;
        phase-=4.87*elapsed*elapsed*.825;
    }
    for(int i=0;i<5;i++){
        vec2 s=rotateBy(phase+float(i)*2.*PI/5.)*axle;
        float blade=max(max(-s.y,s.y-52.),abs(s.x+5.-s.y*.23)-7.-s.y*.142);
        blade=max(blade,s.y-.75*s.x-46.);
        paint(c,walnut,blade-1.8);
        paint(c,s.x>s.y*.06?vec3(.219,.589,.519):peacock,blade);
        paint(c,brass,max(blade+1.5,abs(s.y-39.)-1.14));
    }
    brassStud(c,axle,14.);
    paint(c,vermilion,length(axle)-7.);
    paint(c,candle,lozenge(axle,3.8));
    if(t>.36 && tail<.64){
        vec2 flow=p-vec2(-20.,8.);
        if(flow.y>0. && flow.y<178.){
            vec4 gust=paperGust(flow);
            applyPaper(c,gust,flow,smoothstep(.36,.99,t*(1.-tail)));
        }
    }
}

// The ring and board space are drawn in world coordinates at the hero's feet.
const float gapLeft=4.55*120.,gapRight=6.10*120.;
const float midSpan=(gapLeft+gapRight)*.5,halfSpan=(gapRight-gapLeft)*.5;
void socket(inout vec3 c,vec2 p){
    if(p.y>44.)return;
    // The open well and the two supporting cheeks remain behind the board.
    float depth=smoothstep(-118.,32.,p.y);
    c=mix(vec3(.162,.229,.321),vec3(.375,.489,.53),depth);
    c*=.82+.18*smoothstep(0.,18.,halfSpan-abs(p.x));
    if(uWind.x<.5)return;
    vec2 q=vec2(abs(p.x),p.y);
    float swivel=1.-smoothstep(.14,.5,uWind.w);
    vec2 mount=vec2(97,-91);
    vec2 endPoint=mount+102.55*vec2(-sin(.806*swivel),cos(.806*swivel));
    float brace=lineDist(q,mount,endPoint)-7.;
    paint(c,walnut,brace-2.);
    paint(c,vec3(.569,.251,.144)+grainWood(rotateBy(.79)*q),brace);
    paint(c,brass,abs(brace+3.)-.85);
    brassStud(c,q-endPoint,4.);
    float board=abs(p.y+11.)-11.;
    paint(c,walnut,board-1.6);
    paint(c,vec3(.704,.272,.13)+grainWood(p),board);
    paint(c,brass,abs(board+2.)-1.3);
    paint(c,stock,abs(p.y+1.)-.97);
    brassStud(c,q-vec2(77,-12),5.);
    vec2 star=abs(p+vec2(0,12.));
    float d=min(lozenge(star*vec2(1.,2.5),10.),lozenge(star*vec2(2.5,1.),10.));
    paint(c,walnut,d-1.);
    paint(c,gold,d);
    c+=vec3(.48,.37,.15)*uWind.w*exp(-dot(star,star)*.00045);
}
void stage(inout vec3 c,vec2 p){
    bool gap=p.x>gapLeft && p.x<gapRight;
    if(gap){socket(c,p-vec2(midSpan,0.));return;}
    float edge=42.+deckle(p)*.36;
    if(p.y>edge+2.)return;
    if(p.y< -42.)c=apron(p);
    else{
        c=boards(p);
        paint(c,walnut,abs(p.y-edge)-2.);
        paint(c,brass,abs(p.y-38.)-1.24);
    }
    float inset=abs(p.x-midSpan)-halfSpan;
    paint(c,walnut,abs(inset)-2.6);
    if(p.y<40.){
        paint(c,vec3(.483,.217,.116),abs(inset-6.)-3.6);
        paint(c,brass,abs(inset-8.)-1.);
    }
}
void propStand(inout vec3 c,vec2 p,int m){
    vec2 q=p+vec2(4.695*120.,1.);
    if(abs(q.x)<96.){
        contact(c,q,49.,7.,.60);
        if(q.y>=0.&&q.y<68.)applyPaper(c,teaCrate(q),q,m<=1?1.:.82);
    }
    if(m<7){
        q=p+vec2(2.59*120.,0.);
        if(abs(q.x)<64.&&q.y<211.){
            float reveal=m==3?smoothstep(.0,.30,1.-uAction.z):0.;
            float up=198.*(1.-reveal);
            contact(c,q,36.,6.,.46);
            vec2 s=q+vec2(0,up);
            if(q.y>0.)applyPaper(c,silkSeal(s),s,1.);
            float cap=boxDist(q-vec2(0,4),vec2(26,3));
            paint(c,walnut,cap-1.8);
            paint(c,brass,cap);
        }
    }
    turbine(c,p,m);
    q=p-vec2(4.15*120.,0);
    if(abs(q.x)<128.&&q.y<245.){
        float height=m==15?smoothstep(.0,.42,1.-uAction.z):m<15?0.:1.;
        if(height>.0 && q.y>=0.){
            vec2 k=vec2(-q.x,q.y+(1.-height)*230.);
            applyPaper(c,schoolBell(k),k,1.);
        }
        contact(c,q+vec2(73,0),34.,6.,.49*height);
    }
    q=p-vec2(6.75*120.,0);
    if(abs(q.x)<116.&&q.y<213.){
        contact(c,q,77.,9.,.58);
        if(q.y>=0.)applyPaper(c,bookmarkGate(q),q,1.);
    }
}
void charm(inout vec3 c,vec2 p,int id){
    vec2 foot=id==0?uPieces.xy:uPieces.zw;
    bool hover=uGrip.x>.5 && (uGrip.w==float(id)||uGrip.z==float(id));
    float r=hover?1.:uGrip.x>.5?.79:.60;
    // Same paper interaction plane as the two fingertip rays in PaperPieces.
    vec2 pt=p*.99505+vec2(pan*.00495,.1305*120.)-(foot+vec2(0,.037))*120.;
    if(abs(pt.x)>78.)return;
    contact(c,vec2(pt.x,p.y+11.),33.*r,7.,.42*exp(-3.7*foot.y));
    pt.y-=46.;
    if(hover) {
        c+=(1.-c)*vec3(.94,.81,.33)*wash(pt,vec2(50.));
        paint(c,candle,lozenge((abs(pt)-vec2(41,33.+3.*sin(clockS*4.)))*vec2(1.,.52),4.));
    }
    // On the floor tuck the smaller charm down to the lip of the stage.
    pt.y+=37.*(1.-r);
    vec2 local=pt/r+vec2(0,46.);
    if(local.y> -9. && local.y<103.)applyPaper(c,foldedCharm(local,id==0,true),local,hover?1.:.83);
}
void actor(inout vec3 c,vec2 p){
    vec2 pt=p/120.;
    vec2 q=(pt-uCast.xy)*vec2(124,-124);
    vec2 st=(q+vec2(240.,314.))/vec2(480.,360.);
    if(all(lessThan(abs(st-.5),vec2(.5)))){
        vec4 cat=texture(sTD2DInputs[0],vec2(st.x,1.-st.y));
        c=c*(1.-cat.a)+cat.rgb*vec3(1.,.975,.916);
    }
    if(uBlade.z>.3 && all(lessThan(abs(pt-uBlade.xy),vec2(1.68,1.3)))){
        vec4 arc=texture(sTD2DInputs[4],world(pt.x,pt.y)/resolution);
        float a=max(arc.a,.93*smoothstep(.025,.55,max(max(arc.r,arc.g),arc.b)));
        c=c*(1.-a)+arc.rgb*vec3(1.,.95,.84);
    }
}
void main(){
    clockS=uBook.w;
    pan=120.*3.03*tanh(.42*(uCast.x+.82));
    vec2 p=vec2(pan,0.)+(vUV.st-vec2(.5,.165))*vec2(10.6,5.9625)*120.;
    int m=int(uAction.y+.5);
    vec3 c=landscape(p);
    stage(c,p);
    propStand(c,p,m);
    if(uWind.y<.5)for(int id=0;id<2;id++)if(uGrip.w!=float(id))charm(c,p,id);
    sceneResponse(c,p);
    contact(c,p-vec2(120.*uCast.x,0.),55.,9.,.64/(1.+1.68*uCast.y));
    actor(c,p);
    if(uWind.y<.5 && uGrip.w>=0.)charm(c,p,int(uGrip.w));
    fragColor=TDOutputSwizzle(vec4(c+(grain(p)-.5)*.025,1.));
}

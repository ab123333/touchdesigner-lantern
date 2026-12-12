uniform vec4 uKnight;
uniform vec4 uStage;
uniform vec4 uLight;
uniform vec4 uMeta;
uniform vec4 uHint;
uniform vec4 uJoin;  // installed plank bits and placement mode
out vec4 fragColor;

const vec2 canvas=vec2(1280.,720.);
const vec3 cream=vec3(.99,.86,.66);
const vec3 amber=vec3(.96,.67,.39);
const vec3 ink=vec3(.138,.071,.068);
vec2 p;
vec3 color;

void paint(vec3 pigment,float opacity){
    color=mix(color,pigment,clamp(opacity,0.,1.));
}
float box(vec2 point,vec2 lo,vec2 hi){
    vec2 d=max(lo-point,point-hi);
    return 1.-smoothstep(-.6,.6,max(d.x,d.y));
}

float lineDistance(vec2 point,vec2 a,vec2 b){
    vec2 edge=b-a;
    float t=clamp(dot(point-a,edge)/max(1e-5,dot(edge,edge)),0.,1.);
    return length(point-a-edge*t);
}

float mask(float d){
    return 1.-smoothstep(-.72,.72,d);
}
float halo(vec2 origin,vec2 size){
    vec2 q=(p-origin)/size;
    return exp(-dot(q,q));
}

// Indigo and shellac, drawn in stage pixels. No room or puppet plates.
const vec3 gold=vec3(.984,.659,.20), copper=vec3(.66,.31,.112);
const vec3 lacquer=vec3(.733,.205,.106), russet=vec3(.40,.114,.082);
const vec3 walnut=vec3(.33,.154,.111), plank=vec3(.57,.273,.134);
const vec3 blue=vec3(.082,.245,.263), mint=vec3(.137,.437,.413);
const vec3 navy=vec3(.066,.143,.192);
const float tau=6.2831853;
mat2 rotate(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float h(vec2 key){
    vec3 q=fract(vec3(key.xyx)*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float slab(vec2 q,vec2 extent,float r){
    vec2 v=abs(q)-extent+r;
    return length(max(v,0.))+min(max(v.x,v.y),0.)-r;
}
void outline(float d,vec3 fill,float width){
    paint(ink,mask(d-width));
    paint(fill,mask(d));
}
void fill(float d,vec3 pigment){paint(pigment,mask(d));}
void rivet(vec2 q,float r){
    float d=length(q);
    outline(d-r,copper,1.4);
    fill(length(q+r*.24)-r*.72,gold);
    fill(length(q+r*.43)-r*.28,cream);
}
void star(vec2 q,float r,vec3 dye){
    vec2 d=sqrt(abs(q));
    fill((d.x+d.y-sqrt(r))*sqrt(r),dye);
}
vec3 woodcut(vec2 v,vec3 timber){
    float wave=v.y+1.8*sin(.024*v.x+.089*v.y)+.58*sin(.074*v.x-.11*v.y);
    float grain=h(vec2(floor(.018*v.x),floor(wave*.8)));
    float stripe=.5+.5*sin(wave*1.84);
    return timber*(.941+.105*grain+.052*stripe-.115*step(.82,grain)*stripe);
}
void timber(vec2 q,vec2 extent,vec3 dye){
    if(any(greaterThan(abs(q),extent+9.)))return;
    float d=slab(q,extent,3.);
    paint(ink,.53*mask(slab(q-vec2(2.,5.),extent,3.)-2.));
    vec3 c=woodcut(q,dye);
    c*=1.-.36*smoothstep(extent.y-10.,extent.y-3.,q.y);
    outline(d,c,2.65);
    paint(amber,.68*mask(d+.7)*mask(abs(q.y+extent.y-2.)-.75));
    paint(ink,.65*mask(d+.7)*mask(abs(q.y-extent.y+5.)-.66));
}
void rope(vec2 a,vec2 b,float radius,float travel){
    float d=lineDistance(p,a,b);
    if(d>radius+3.)return;
    float t=dot(p-a,normalize(b-a))+d-travel;
    outline(d-radius,mix(copper,gold,.55+.35*sin(t*.99)),1.42);
}
void gear(vec2 q,float radius,float count,float angle,vec3 metal){
    float r=length(q);
    if(r>radius+10.)return;
    float a=atan(q.y,q.x+.0001)+angle;
    float slot=abs(fract(a/tau*count+.5)-.5);
    float tooth=radius*(1.-.151*smoothstep(.17,.31,slot));
    float outer=max(r-tooth,radius*.65-r);
    float spoke=abs(sin(a*3.))*r*.333-radius*.057;
    float body=min(outer,max(spoke,r-radius*.75));
    vec3 c=metal*(.84-.16*q.y/radius);
    outline(body,c,2.3);
    paint(cream,.51*mask(abs(r-radius*.736)-.81));
    paint(ink,.76*mask(abs(r-radius*.787)-.81));
    float hole=length(vec2(cos(a*6.)-1.,sin(a*6.)));
    fill(max(abs(r-radius*.728)-2.,hole*radius*.12-2.),ink);
    outline(r-radius*.28,copper,2.);
    fill(r-radius*.195,gold);
    outline(r-radius*.112,walnut,1.);
    fill(max(abs((rotate(angle)*q).x)-1.,r-radius*.08),gold);
}
void bookcase(vec2 pt,float stepY){
    // Cloth-bound volumes rest on staggered shelves. Stitching, foil and slips.
    vec2 cell=floor(pt/vec2(18.,stepY));
    vec2 q=mod(pt,vec2(18.,stepY));
    float n=h(cell);
    float top=11.+36.*n;
    q.x-=9.+(q.y-stepY)*.068;
    vec3 dye=n<.32?vec3(.197,.445,.425):n<.52?vec3(.63,.25,.135):n<.8?vec3(.209,.266,.345):vec3(.68,.465,.26);
    float cover=slab(q-vec2(0.,.5*(top+stepY)),vec2(7.4,.5*(stepY-top)),2.);
    outline(cover,dye*(.73-.25*smoothstep(3.,8.,q.x)),1.39);
    float line=min(abs(q.y-top-6.),abs(q.y-stepY+14.));
    paint(gold,.65*mask(cover)*mask(line-.82));
    float slip=slab(q-vec2(-1.,top+18.),vec2(3.4,8.),.5);
    paint(cream,.61*mask(slip)*step(.43,n));
    paint(ink,.75*mask(slip+1.5)*step(.43,n)*mask(abs(mod(q.y,3.)-1.5)-.38));
    timber(vec2(0.,q.y-stepY+4.),vec2(140.,5.),walnut);
}

// A regulating pendulum drives two counter-rotating gears on the bookcase.
// Its suspension, bob and hand all pivot from the same escapement.
void regulator(){
    vec2 q=p-vec2(127.,281.);
    if(abs(q.x)>101.||abs(q.y)>200.)return;
    float theta=.23*sin(uMeta.x*3.12);
    vec2 end=vec2(127.,281.)+rotate(theta)*vec2(0.,156.);
    outline(lineDistance(p,vec2(127.,281.),end)-3.3,copper,2.);
    fill(lineDistance(p,vec2(127.,281.),end)-1.,gold);
    float r=length(p-end);
    outline(r-20.,copper,3.);
    fill(r-17.,gold);
    outline(r-13.,russet,1.);
    star(p-end,11.,cream);
    float radius=length(q);
    if(radius>51.)return;
    outline(radius-47.,copper,2.7);
    fill(radius-44.,vec3(.865,.638,.335));
    outline(radius-41.,vec3(.106,.247,.25),1.6);
    float marks=abs(sin(6.*atan(q.y,q.x+.0001)))*radius/6.;
    paint(cream,mask(marks-1.2)*mask(abs(radius-35.)-2.8));
    float tick=floor(uMeta.x)+smoothstep(.0,.13,fract(uMeta.x));
    vec2 minute=rotate(.74+tick*.10472)*vec2(0.,-30.);
    vec2 hour=rotate(-1.17+uMeta.x*.008727)*vec2(0.,-20.);
    outline(lineDistance(q,vec2(0.),hour)-2.5,gold,1.5);
    outline(lineDistance(q,vec2(0.),minute)-1.6,cream,1.5);
    rivet(q,4.);
}
void tower(vec2 q){
    // A darker tiered silhouette interrupts the rhythm of the rooftops.
    q-=vec2(-79.,-71.);
    if(abs(q.x)>43.||q.y< -50.||q.y>97.)return;
    vec3 stone=vec3(.139,.302,.339);
    fill(lineDistance(q,vec2(0.,-41.),vec2(0.,25.))-1.3,stone);
    fill(length(q+vec2(0.,32.))-4.25,stone);
    for(int i=0;i<4;i++){
        float j=float(i);
        vec2 t=q-vec2(0.,j*26.);
        float w=22.+6.*j;
        float f=abs(t.x)/w;
        float top=1.-(i==0?19.:9.)*(1.-f)*(1.-f)-6.*f*f;
        float bottom=6.-8.*f*f;
        fill(max(abs(t.x)-w*.56,abs(t.y-13.)-12.),stone);
        paint(amber,.85*mask(max(abs(abs(t.x)-5.)-2.,abs(t.y-11.)-3.8)));
        fill(max(abs(t.x)-w,max(top-t.y,t.y-bottom)),stone*.74);
        fill(max(abs(t.x)-w,abs(t.y-bottom)-.83),stone*1.37);
    }
}

void workbench(){
    vec2 q=p-vec2(1161.,638.);
    if(abs(q.x)>90.||q.y< -123.||q.y>6.)return;
    for(int i=0;i<3;i++){
        float j=float(i);
        vec2 v=rotate(.024*sin(6.9*j))*(q+vec2(6.*j,9.+j*18.));
        outline(slab(v,vec2(58.-j*3.,7.5),3.),i==0?russet:i==1?mint:plank,1.85);
        fill(slab(v-vec2(5.,0.),vec2(54.-j*3.,4.4),1.2),vec3(.82,.619,.37));
        paint(walnut,.67*mask(abs(v.y-.18)-.53)*mask(abs(v.x-5.)-52.+j*3.));
        fill(slab(v-vec2(-11.+j*14.,4.),vec2(4.,4.),.3),lacquer);
    }
    vec2 b=q-vec2(17.,-64.);
    for(int k=0;k<3;k++){
        float a=float(k-1)*.33-.24;
        vec2 brush=rotate(a)*b;
        outline(slab(brush+vec2(0.,29.),vec2(1.55,20.),1.),copper,1.25);
        fill(slab(brush+vec2(0.,49.),vec2(1.55,4.),1.),ink);
    }
    float pot=max(abs(b.x)-16.+b.y*.16,abs(b.y+3.)-13.);
    outline(pot,mint,2.);
    outline(slab(b+vec2(0.,15.),vec2(21.,2.4),1.7),gold,1.65);
    star(b+vec2(2.,3.),7.,cream);
}

void observatory(){
    // A cut-out moon over a tiered village seen through the big escapement.
    vec2 q=p-vec2(611.,311.);
    float r=length(q);
    if(r>226.)return;
    float a=atan(q.y,q.x+.00001);
    float tooth=abs(fract(a*48./tau+.5+uMeta.x*.085)-.5);
    outline(r-211.-10.*smoothstep(.2,.32,tooth),walnut,3.);
    outline(r-203.,copper,2.);
    fill(r-200.,blue);
    fill(abs(r-190.)-1.3,amber);
    paint(cream,mask(abs(r-191.)-7.)*mask(abs(sin(a*24.))*7.8-1.25));
    outline(r-176.,plank,2.);
    if(r>170.)return;
    color=mix(vec3(.098,.25,.36),vec3(.58,.785,.664),smoothstep(-151.,122.,q.y));
    vec2 id=floor(q/41.);
    float n=h(id);
    vec2 dust=mod(q,41.)-vec2(7.+n*25.,6.+fract(n*31.)*28.);
    star(dust,2.6+3.*sin(uMeta.x*2.+n*18.)+2.,cream);
    vec2 luna=q-vec2(41.,-56.);
    float moon=length(luna);
    color+=vec3(.19,.107,.02)*exp(-moon*moon*.00018);
    fill(moon-55.,vec3(1.,.867,.544));
    fill(length(luna+vec2(4.,6.))-50.,vec3(1.,.936,.711));
    for(int i=0;i<3;i++){
        float j=float(i);
        float x=q.x+25.*sin(j*8.+uMeta.x*.09);
        float y=q.y+37.-23.*j;
        float v=abs(mod(x+91.*j,350.)-150.)-41.;
        float d=min(max(v,abs(y)-2.2),length(vec2(v+20.,y+2.))-10.);
        d=min(d,length(vec2(v+36.,y+3.))-15.);
        paint(cream,.48*mask(d));
    }
    for(int i=0;i<3;i++){
        if(i==1)tower(q);
        float k=float(i);
        float pitch=52.+22.*k;
        float x=q.x+38.*k;
        float u=mod(x,pitch)-.5*pitch;
        float n=h(vec2(floor(x/pitch),k));
        float y=q.y+17.-k*41.-28.*n;
        float f=abs(u)/pitch;
        vec3 tint=mix(vec3(.249,.483,.48),navy,k*.45);
        float roof=max((y-31.)+f*f*35.,max(-y+f*39.-f*f*22.,abs(u)-pitch*.5));
        fill(max(abs(u)-pitch*.38,10.-y),tint);
        fill(roof,tint*.82);
        fill(max(abs(y-28.+f*f*35.)-1.1,abs(u)-pitch*.50),tint*.62);
        float pane=slab(vec2(abs(u)-9.,y-40.),vec2(4.,6.),1.);
        paint(gold,mask(pane)*(.33+.57*step(.30,n)));
    }
    paint(ink,.27*mask(abs(r-170.)-11.));
    paint(ink,.72*mask(abs(r-166.)-1.5));
}
void background(){
    vec2 q=p;
    color=woodcut(q.yx,mix(navy,blue,.66+.26*sin(p.y*.017)));
    float d=abs(mod(q.x,44.)-22.);
    paint(ink,.42*mask(d-1.4));
    paint(cream,.09*mask(abs(d-3.)-.78));
    if(q.x<261.||q.y>458.){
        color=vec3(.085,.095,.129);
        bookcase(q+vec2(18.,0.),105.);
        color*=.71;
    }
    observatory();
    // Tie beams and braces in the attic; leave the sill beneath the screen clear.
    for(int i=0;i<2;i++){
        vec2 t=vec2(i==0?243.:886.,0.);
        vec2 v=p-t;
        timber(v.yx,vec2(678.,16.),vec3(.312,.18,.128));
        timber(rotate(i==0?-.78:.78)*(v-vec2(i==0?68.:-68.,120.)),vec2(126.,12.),walnut);
        timber(v-vec2(0.,179.),vec2(22.,10.),copper);
        rivet(v-vec2(0.,179.),4.);
    }
    timber(p-vec2(639.,66.),vec2(680.,25.),walnut);
    vec2 hole=vec2(mod(p.x,90.)-45.,p.y-66.);
    rivet(hole,4.1);
    if(p.x<267.){
        gear(p-vec2(127.,281.),90.,22.,uMeta.x*.16+uStage.y*.52,vec3(.45,.27,.134));
        gear(p-vec2(69.,387.),43.,11.,-uMeta.x*.32-uStage.y*1.04,vec3(.53,.327,.174));
    }
    if(p.y>441.){
        gear(p-vec2(957.,575.),107.,26.,-uMeta.x*.094-(478.-uStage.z)*.011,vec3(.54,.314,.143));
        gear(p-vec2(1094.,524.),53.,13.,uMeta.x*.188+(478.-uStage.z)*.022,vec3(.626,.373,.188));
    }
    regulator();
    workbench();
    float edge=dot((p/canvas-.5),(p/canvas-.5));
    color*=.99-.67*edge;
}

void drawChest(){
    if(p.x>466.||p.y<433.||p.y>660.)return;
    timber(p-vec2(323.,552.),vec2(124.,85.),walnut);
    vec2 support=p-vec2(418.,560.);
    timber(support.yx,vec2(93.,11.),plank);
    for(int i=2;i>=0;i--){
        float n=float(i);
        float start=n*.135;
        float t=clamp((uStage.y-start)/.71,0.,1.);
        // Each drawer runs along a separate rail, with a small rubber-stop rebound.
        float f=smoothstep(0.,.92,t)+.047*sin(clamp((t-.72)*3.57,0.,1.)*3.14159);
        float left=mix(205.+n*55.,i==0?36.:i==1?128.:252.,f);
        float right=i==0?188.:i==1?295.:438.;
        float top=i==0?563.:i==1?503.:462.;
        float height=i==0?76.:i==1?58.:40.;
        if(p.y<top-9.||p.y>top+height+6.)continue;

        vec2 q=p-vec2((left+439.)*.5,top+.5*height);
        float span=.5*(439.-left);
        vec3 timberDye=i==0?vec3(.658,.26,.129):i==1?vec3(.655,.314,.158):vec3(.695,.369,.179);
        timber(q,vec2(span,height*.5-1.),timberDye*.77);
        vec2 rib=vec2(.0,q.y);
        if(abs(q.x)<span-6.){
            fill(slab(rib,vec2(1.,height*.28),1.),walnut);
            fill(slab(rib+vec2(0.,height*.28),vec2(1.,1.),.4),copper);
            float rail=abs(mod(p.x-448.,18.)-9.);
            paint(ink,.45*mask(rail-1.1)*mask(abs(q.y)-height*.21));
        }
        vec2 face=vec2(p.x-left-59.,q.y);
        timber(face,vec2(57.,height*.5-1.),timberDye);
        vec2 corner=vec2(abs(face.x)-47.,abs(face.y)-height*.5+10.);
        rivet(corner,2.8);
        float trim=slab(face,vec2(39.,height*.5-6.),7.);
        paint(amber,.76*mask(abs(trim)-.81));
        vec2 handle=face+vec2(0.,2.);
        float angle=.3*sin(14.*t)*sin(t*3.14159);
        vec2 hook=rotate(angle)*handle;
        outline(abs(length(hook-vec2(0.,5.))-8.3)-2.,copper,1.65);
        rivet(handle-vec2(0.,-3.),4.);
        float lip=.5*max(118.,right-left);
        vec2 cap=p-vec2(left+lip,top+3.);
        timber(cap,vec2(lip,3.2),copper);
        fill(slab(cap+vec2(0.,1.),vec2(lip-2.,1.45),.9),gold);
    }
}
void elevator(){
    vec2 q=p-vec2(705.,uStage.z);
    if(abs(q.y)>87.||abs(q.x)>92.)return;
    // Rope eyes ride with the brass apron.
    vec2 eye=vec2(abs(q.x-1.)-63.,q.y);
    outline(abs(length(eye+vec2(0.,3.))-8.)-2.,gold,1.55);
    float hull=max(abs(q.y-22.)-19.,abs(q.x)+.41*q.y-85.);
    outline(hull,woodcut(q,russet),3.);
    fill(abs(hull+5.)-1.,gold);
    vec2 ornament=vec2(mod(q.x+26.,52.)-26.,q.y-23.);
    if(abs(q.x)<46.){
        float leaf=abs(ornament.x)+1.6*abs(ornament.y);
        outline(leaf-14.,mint,1.8);
        star(ornament,6.,cream);
    }
    rivet(vec2(abs(q.x)-60.,q.y-24.),5.);
    timber(q-vec2(0.,4.),vec2(85.,5.),plank);
    fill(slab(q-vec2(0.,2.),vec2(82.,2.),1.),gold);
    outline(length(q-vec2(0.,27.))-14.,gold,2.);
    fill(length(q-vec2(0.,27.))-11.,blue);
    star(q-vec2(0.,27.),9.,cream);
}
void shelf(){
    if(p.x<735.||p.y<368.||p.y>650.)return;
    for(int i=0;i<2;i++){
        vec2 q=p-vec2(i==0?846.:1232.,462.);
        vec2 brace=rotate(i==0?-.78:.78)*(q-vec2(i==0?39.:-39.,19.));
        timber(brace,vec2(66.,8.),walnut);
        timber(q.yx-vec2(79.,0.),vec2(104.,13.),plank);
        timber(q,vec2(22.,14.),copper);
        rivet(q,5.);
    }
    timber(p-vec2(1028.,440.),vec2(234.,13.),plank);
    fill(slab(p-vec2(1028.,429.),vec2(234.,2.),1.),gold);
    float move=clamp((uLight.x-302.)/63.,0.,1.);
    vec2 hinge=p-vec2(828.,420.);
    vec2 bolt=rotate(.78-move*.78)*hinge;
    outline(lineDistance(bolt,vec2(-5.,0.),vec2(42.,0.))-5.,copper,2.2);
    rivet(hinge,7.);
    outline(length(bolt-vec2(42.,0.))-8.,lacquer,2.);
    fill(length(bolt-vec2(40.,-2.))-2.6,amber);
    vec2 wedge=p-vec2(840.-33.*move,409.+8.*move);
    float shape=max(abs(wedge.y)-13.,max(wedge.x-23.,-wedge.x-wedge.y*1.65-1.));
    outline(shape,woodcut(wedge,plank),2.);
    fill(max(shape+3.,abs(wedge.y-9.)-1.2),gold);
}
void floorboards(){
    if(p.y<628.)return;
    timber(p-vec2(640.,648.),vec2(642.,9.),plank);
    fill(abs(p.y-640.)-1.1,amber);
    if(p.y<660.)return;
    vec2 q=vec2(mod(p.x,143.)-71.5,p.y-688.);
    timber(q,vec2(70.5,30.),walnut);
    paint(ink,.42*mask(abs(q.y)-32.));
    rivet(vec2(abs(q.x)-57.,q.y+14.),3.);
    float braid=abs(q.y+9.-7.*sin(q.x*.044+3.14159));
    paint(copper,.54*mask(braid-1.1));
    paint(ink,.64*smoothstep(671.,720.,p.y));
}
void curtain(){
    // Scalloped valance, brass beads and the folds cut into its hem.
    if(p.y>138.)return;
    float x=mod(p.x+160.,320.)-160.;
    float f=x/160.;
    float y=51.-43.*f*f;
    vec2 v=vec2(x,p.y-y);
    vec3 dye=mix(russet,lacquer,.5+.5*cos(f*14.+v.y*.056));
    paint(ink,.48*mask(v.y-8.));
    outline(v.y,dye,3.);
    fill(abs(v.y+7.)-1.8,gold);
    fill(abs(v.y+12.)-.67,copper);
    if(abs(x)<144.){
        float b=round(x/27.)*27.;
        vec2 bead=vec2(x-b,p.y-57.+43.*b*b/25600.);
        rivet(bead,3.6);
    }
    vec2 pin=vec2(abs(x)-159.,p.y-14.);
    outline(length(pin)-15.,gold,2.);
    fill(length(pin)-11.,blue);
    star(pin,10.,cream);
}

// Installed planks remain at the bottom landing while the lift rises.
void bridge(){
    vec2 v=p-vec2(438.,478.);
    if(v.x< -3.||v.x>185.||abs(v.y-12.)>22.)return;
    int j=v.x<91.?0:1;
    if((int(uJoin.x)&(1<<j))==0)return;
    vec2 q=v-vec2(45.5+91.*float(j),12.);
    timber(q,vec2(44.,10.5),j==0?russet:mint);
    fill(abs(slab(q,vec2(42.5,10.2),2.))-.99,gold);
    rivet(vec2(abs(q.x)-33.,q.y),3.1);
    float d=j==0?abs(dot(abs(q),vec2(1.,1.))-7.)-1.6:abs(length(q)-5.5)-1.7;
    outline(d,gold,1.3);
    if(int(uJoin.w)==j)color+=vec3(.64,.52,.17)*uJoin.z*exp(-dot(q,q)*.0012);
}

void lamplight(){
    float t=uMeta.x;
    vec2 source=uLight.xy;
    float flutter=.91+.053*sin(t*4.9)+.037*sin(t*11.35);
    float fire=halo(vec2(127.-35.*sin(t*3.12),437.),vec2(63.,45.));
    float window=halo(vec2(1100.,390.-source.y*.43),vec2(143.,118.));
    float lit=halo(source,vec2(212.,176.));
    float travel=clamp((p.x-source.x)/max(1.,1100.-source.x),0.,1.);
    float center=mix(source.y,390.-source.y*.43,travel);
    float dist=abs(p.y-center);
    float width=23.+95.*travel;
    float cone=mask((dist-width)/4.)*smoothstep(0.,.11,travel)*(1.-smoothstep(.73,1.,travel));
    color+=(1.-color)*vec3(1.,.48,.13)*(
        (.2*lit+.19*window)*flutter+.08*cone+fire*(.27+.11*sin(t*9.7)));
    // One particle per jittered paper cell. Use the same time base as the game.
    vec2 v=p+vec2(-t*12.,t*17.);
    vec2 id=floor(v/48.);
    float n=fract(sin(dot(id,vec2(51.92,21.07)))*3257.);
    vec2 mote=mod(v,48.)-vec2(9.+n*26.+4.*sin(t*1.7+13.*n),9.+28.*fract(n*23.));
    float twinkle=.5+.5*sin(t*3.1+47.*n);
    float strength=clamp(cone*.87+window*.55+fire+lit*.94,0.,1.);
    paint(cream,twinkle*strength*(mask(length(mote)-.35-n*.97)+.25*mask(length(mote)-2.35)));
}

// The brass pin now sits over the first *actual* interaction point, then jumps free.
void pin(float phase){
    if(phase>1.)return;
    float f=uStage.y;
    vec2 keeper=p-vec2(206.,609.);
    float plate=slab(keeper,vec2(9.,16.),4.);
    paint(ink,mask(plate-2.)*(1.-f));
    paint(copper,mask(plate)*(1.-f));
    paint(gold,mask(abs(plate+2.)-.64)*(1.-f));
    paint(ink,mask(length(keeper)-4.)*(1.-f));
    vec2 d=p-vec2(184.+32.*f,609.-59.*sin(f*3.12)+12.*f);
    if(any(greaterThan(abs(d),vec2(55.))))return;
    float a=2.2*f;
    vec2 q=mat2(cos(a),-sin(a),sin(a),cos(a))*d;
    float bar=lineDistance(q,vec2(-20.,0.),vec2(11.,0.));
    float ring=length(q-vec2(13.,0.));
    float s=min(bar-3.4,abs(ring-8.)-2.35);
    float opacity=1.-smoothstep(.58,1.,f);
    paint(ink,.42*mask(s-4.)*opacity);
    paint(ink,mask(s-1.7)*opacity);
    paint(mix(vec3(.5,.205,.072),amber,mask(q.y*.32)),mask(s)*opacity);
    paint(cream,mask(s)*mask(abs(q.y+1.62)-.65)*opacity);
    float tassel=lineDistance(q,vec2(14.,8.),vec2(13.,21.));
    paint(ink,mask(tassel-3.65)*opacity);
    paint(vec3(.82,.184,.086),mask(tassel-2.8)*opacity);
    paint(amber,mask(abs(q.y-12.)-.8)*mask(abs(q.x-14.)-3.)*opacity);
    float flash=mask(dot(abs(q-vec2(-14.,-3.)),vec2(.64,1.))-3.);
    paint(cream,flash*opacity*(.55+.45*sin(4.*uMeta.x)));
}

// Small desk bell, fixed to the moving tray. Ring once when the cat taps it.
void deskBell(float phase){
    vec2 q=p-vec2(685.,uStage.z);
    if(abs(q.x)>65.||abs(q.y)>85.)return;
    float f=phase==3.?uHint.x:0.;
    float ping=sin(3.14159*f);
    float tilt=ping*sin(f*28.)*.18;
    vec2 b=mat2(cos(tilt),sin(tilt),-sin(tilt),cos(tilt))*(q+vec2(0.,16.));
    float head=max(length((b-vec2(0.,6.))*vec2(1.,.79))-15.,b.y-6.);
    float brim=lineDistance(b,vec2(-16.,6.),vec2(16.,6.))-2.65;
    float key=length(b+vec2(0.,15.))-3.65;
    float shape=min(key,min(brim,head));
    paint(ink,.58*halo(vec2(685.,uStage.z-1.),vec2(23.,4.)));
    paint(ink,mask(lineDistance(q,vec2(-20.,-3.),vec2(20.,-3.))-4.1));
    paint(vec3(.59,.2,.087),mask(lineDistance(q,vec2(-19.,-3.),vec2(19.,-3.))-2.));
    paint(ink,mask(shape-1.85));
    vec3 bronze=mix(vec3(.6,.21,.065),vec3(1.,.73,.3),1.-smoothstep(-5.,7.,b.x));
    paint(bronze,mask(shape));
    paint(cream,mask(brim+1.85)+.84*mask(length((b+vec2(6.,6.))*vec2(.76,1.))-2.6));
    paint(ink,.9*mask(abs(b.y-2.)-.72)*mask(head));
    if(f>0.){
        float wave=abs(length(q+vec2(0.,17.))-20.-36.*f);
        paint(cream,mask(wave-1.2)*ping*mask(q.y+12.));
    }
}

// Small, sloping gilded lips mark the surfaces the physics solver can land on.
void tread(vec2 a,vec2 b,float j){
    vec2 e=b-a;
    float k=clamp(dot(p-a,e)/dot(e,e),0.,1.);
    float d=length(p-a-e*k);
    float shine=.5+.5*sin(uMeta.x*4.8-2.2*j-k*3.1);
    float alpha=.5+.36*shine;
    paint(amber,alpha*(.3*mask(d-4.)+.85*mask(d-.9)));
    paint(cream,mask(d-.7)*shine*shine*.79);
}

void footShadow(float phase){
    float y=640.,x=uKnight.x,h=uKnight.y;
    if(phase>=2.){
        if(x>=30.&&x<=194.&&h<=563.1)y=563.;
        if(x>=122.&&x<=301.&&h<=503.1)y=503.;
        if(x>=246.&&x<=444.&&h<=462.1)y=462.;
        if(x>=438.&&x<=620.&&h<=478.1&&(int(uJoin.x)&(x<529.?1:2))!=0)y=min(y,478.);
        if(x>=614.&&x<=797.&&h<=uStage.z+.1)y=min(y,uStage.z);
    }
    if(x>=789.&&h<=427.1)y=427.;
    float strength=1.-smoothstep(0.,170.,max(0.,y-h));
    paint(ink,strength*.72*halo(vec2(x,y),vec2(29.,5.)));
    paint(ink,strength*.63*halo(vec2(x,y),vec2(16.,2.5)));
}

// A point follows the same hand projection and wall registration as shadow_hand().
void shadowCue(float phase){
    if(phase<5.||phase>=8.)return;
    vec2 target=phase==5.?vec2(1042.,298.):vec2(1165.,169.+19.*uLight.z);
    float confirm=max(uStage.w,step(7.,phase));
    vec2 hand=uKnight.xy+vec2(45.*uKnight.z,-96.+56.*uLight.z);
    vec2 paw=uLight.xy+(hand-uLight.xy)*1.60+vec2(-190.,-106.);
    vec2 q=p-target;
    // Gold on the latch, light along the path, jade when the grip has registered.
    vec3 dye=mix(vec3(1.,.68,.17),vec3(.49,1.,.84),confirm);
    if(paw.x>=919. && paw.x<=1241. && paw.y<371.){
        float gap=length(paw-target);
        float d=lineDistance(p,paw,target);
        float dash=mask(abs(mod(length(q),10.)-5.)-1.4);
        paint(ink,.66*mask(d-1.6)*dash*smoothstep(24.,54.,gap));
        paint(cream,.9*mask(d-.69)*dash*smoothstep(24.,54.,gap));
        float cursor=length(p-paw);
        paint(ink,mask(cursor-5.1));
        paint(dye,mask(cursor-3.35));
    }
    float d=dot(abs(q),vec2(1.));
    paint(ink,mask(d-10.4));
    paint(dye,mask(d-7.75));
    paint(ink,mask(d-3.7));
    paint(cream,mask(d-2.)*.95);
    paint(dye,.24*halo(target,vec2(20.,16.)));
}

vec4 hero(vec2 point,vec2 foot){

    vec2 st=((point-foot)*1.59+vec2(240,314))/vec2(480,360);
    if(any(greaterThan(abs(st-.5),vec2(.5))))return vec4(0.);
    return texture(sTD2DInputs[3],vec2(st.x,1.-st.y));
}

void screenShadow(){
    const float magnification=1.60;
    const vec2 offset=vec2(-190.,-106.);
    vec2 foot=uLight.xy+(uKnight.xy-uLight.xy)*magnification+offset;
    vec2 source=(p-foot)/magnification+uKnight.xy;
    float alpha=.47*hero(source,uKnight.xy).a;
    alpha+=.1325*(hero(source+vec2(1.4,0.),uKnight.xy).a+
                  hero(source-vec2(1.4,0.),uKnight.xy).a+
                  hero(source+vec2(0.,1.4),uKnight.xy).a+
                  hero(source-vec2(0.,1.4),uKnight.xy).a);
    float border=box(p,vec2(916.,87.),vec2(1244.,377.));
    paint(color*vec3(.16,.15,.19),alpha*border*.85);
}

void hoist(){
    float rise=478.-uStage.z;
    float x=uLight.x, y=uLight.y;
    // A traveling pulley and a geared drum share the same length of cord.
    rope(vec2(220.,104.),vec2(x,104.),2.1,x-302.);
    rope(vec2(x,117.),vec2(x,y-59.),2.05,y);
    gear(p-vec2(212.,108.),37.,12.,(y+x-602.)/31.,gold);
    gear(p-vec2(x-14.,118.),19.,8.,-(y+x-602.)/15.,gold);
    vec2 drum=p-vec2(x-14.,118.);
    fill(abs(length(drum)-11.)-2.,russet);
    for(int k=0;k<2;k++){
        float s=k==0?-1.:1.;
        float xx=706.+s*63.;
        float tether=xx+s*34.;
        vec2 top=vec2(xx,110.);
        vec2 rigging=vec2(xx,uStage.z);
        rope(rigging,top,2.1,rise);
        rope(top+vec2(s*17.,-17.),vec2(tether,267.+rise),2.3,-rise);
        gear(p-(top+vec2(s*17.,0.)),23.,10.,-s*rise/17.,copper);
        vec2 w=p-vec2(tether,272.+rise);
        outline(slab(w,vec2(9.,23.),6.),walnut,2.3);
        fill(slab(vec2(w.x,abs(w.y)-13.),vec2(10.,3.8),2.),gold);
        rivet(w,5.);
    }
}
void lantern(){
    vec2 q=p-uLight.xy;
    if(abs(q.x)>85.||abs(q.y)>126.)return;
    float t=uMeta.x;
    float swing=.034*sin(t*1.84)+.022*sin(t*3.01);
    q=rotate(swing)*(q+vec2(0.,64.))-vec2(0.,64.);
    outline(abs(length(q+vec2(0.,58.))-8.)-2.,gold,1.6);
    vec2 tassel=rotate(.14*sin(t*1.84-.9))*(q-vec2(0.,48.));
    outline(lineDistance(tassel,vec2(0.),vec2(0.,27.))-2.,gold,1.6);
    float skirt=max(abs(tassel.x)-.22*(tassel.y-16.),abs(tassel.y-32.)-11.);
    outline(skirt,lacquer,1.85);
    fill(max(abs(tassel.x+1.)-.76,skirt),gold);
    rivet(tassel-vec2(0.,21.),4.);
    float d=length(q*vec2(1.02,.84));
    float o=1.-smoothstep(15.,50.,d);
    vec3 glass=mix(vec3(.901,.239,.076),vec3(1.,.76,.29),o);
    outline(d-48.,glass,3.35);
    paint(russet,.52*mask(abs(length(q*vec2(1.57,.84))-47.)-1.03));
    paint(copper,.28*mask(abs(mod(q.y-.002*q.x*q.x,10.)-5.)-.50)*mask(d-48.));
    paint(cream,.85*mask(d-41.)*mask(abs(d-38.)-1.8)*mask(q.y+9.)*mask(q.x+17.));
    vec2 cap=vec2(q.x,abs(q.y)-48.);
    outline(slab(cap,vec2(30.,6.),3.),mint,2.85);
    fill(slab(cap-vec2(0.,1.),vec2(28.,1.1),1.),gold);
    float gem=dot(abs(q),vec2(1.,.67));
    outline(gem-15.,russet,1.75);
    star(vec2(q.x,.65*q.y),13.2,cream);
}

void paperWall(){
    if(p.x<890.)return;
    vec2 q=p-vec2(1080.,232.);
    vec2 a=abs(q);
    float canvasD=slab(q,vec2(164.,145.),6.);
    float spill=halo(vec2(1099.,390.-uLight.y*.43),vec2(171.,167.));
    vec3 ivory=mix(vec3(.709,.465,.254),vec3(1.,.91,.638),spill);
    outline(canvasD-15.,walnut,4.);
    fill(abs(canvasD+9.)-1.,gold);
    outline(canvasD,ivory,2.7);
    if(canvasD<0.){
        vec2 grid=abs(mod(q+vec2(24.,29.),vec2(48.,58.))-vec2(24.,29.));
        paint(walnut,.23*mask(min(grid.x,grid.y)-1.75));
        float cloud=mod(q.y,21.);
        float k=floor(q.y/21.);
        vec2 wave=vec2(mod(q.x+k*19.,38.)-19.,cloud-23.);
        float stroke=abs(mod(length(wave),6.)-3.);
        paint(russet,.105*mask(stroke-.28));
        paint(copper,.68*mask(abs(canvasD+10.)-.75));
        vec2 j=vec2(a.x-137.,a.y-119.);
        paint(walnut,.62*mask(abs(slab(j,vec2(14.,14.),.3))-1.35));
    }
    if(uStage.x>=5.)screenShadow();
    for(int i=0;i<2;i++){
        float xx=i==0?902.:1259.;
        timber((p-vec2(xx,244.)).yx,vec2(176.,10.),plank);
        rivet(p-vec2(xx,234.),5.);
    }
    timber(p-vec2(1080.,383.),vec2(192.,10.),plank);
}
void bolts(){
    if(p.x<964.)return;
    for(int i=0;i<2;i++){
        bool high=i==1;
        float shift=high?uLight.z:clamp((uLight.y-210.)/96.,0.,1.)*float(uStage.x>=6.);
        vec2 q=p-(high?vec2(1165.,169.):vec2(1042.,298.));
        if(abs(q.x)>81.||abs(q.y)>67.)continue;
        float displacement=high?shift*19.:0.;
        vec2 bar=q-vec2(high?0.:-shift*23.,displacement);
        if(high){
            float run=max(abs(abs(q.x)-27.)-4.,abs(q.y-9.)-29.);
            outline(run,walnut,2.4);
            fill(max(abs(abs(q.x)-27.)-1.36,abs(q.y-9.)-21.),ink);
        }
        timber(bar,vec2(43.,6.),plank);
        vec2 clampPt=vec2(abs(q.x)-27.,q.y-displacement);
        outline(slab(clampPt,vec2(5.,13.5),2.),gold,1.95);
        fill(slab(clampPt-vec2(2.,0.),vec2(2.3,12.),1.),copper);
        rivet(vec2(clampPt.x,abs(clampPt.y)-9.),1.35);
        outline(abs(length(bar-vec2(0.,10.))-10.)-2.,gold,1.85);
        rivet(bar,5.);
    }
}
void gatepost(){
    vec2 q=p-vec2(1216.,365.);
    if(abs(q.x)>79.||abs(q.y)>84.)return;
    float arch=max(length(vec2(q.x,min(q.y,0.)))-38.,q.y-62.);
    outline(arch-8.,plank,3.);
    fill(abs(arch+5.)-.82,gold);
    outline(arch,blue,2.1);
    if(arch<0.){
        paint(ink,.52*mask(abs(mod(q.x+9.,18.)-9.)-1.1));
        outline(abs(length(q)-17.)-2.,copper,1.);
        rivet(q,5.);
    }
    float roof=max(abs(q.y+49.-.0048*q.x*q.x)-10.,abs(q.x)-60.);
    outline(roof,mint,3.);
    fill(max(roof+1.,abs(q.y+43.-.0048*q.x*q.x)-1.1),gold);
    rivet(vec2(abs(q.x)-58.,q.y+36.),4.2);
    rivet(q+vec2(0.,62.),6.);
    if(uLight.z<=0.)return;
    float f=smoothstep(0.,1.,uLight.z);
    float d=max(arch,abs(q.x)-44.*f);
    vec3 glow=mix(gold,cream,smoothstep(-22.,43.,q.y));
    fill(d,glow);
    float moon=max(length(q)-17.,16.-length(q-vec2(8.,-5.)));
    paint(russet,mask(moon)*mask(d));
    if(f>.8)star(q-vec2(7.,-6.+sin(uMeta.x*3.)),5.,cream);
    color+=(1.-color)*vec3(.99,.55,.25)*halo(vec2(1216.,387.),vec2(58.,65.))*.46*f;
}

float textMask(vec2 dest,vec2 source,vec2 size){
    vec2 q=p-dest;
    if(any(lessThan(q,vec2(0.)))||any(greaterThanEqual(q,size)))return 0.;
    vec2 uv=(source+q)/1024.;
    return texture(sTD2DInputs[0],vec2(uv.x,1.-uv.y)).r;
}

// Folded title ribbon, with a cut-paper moon pierced through the vermilion tab.
void titleRibbon(){
    if (p.y>76. || p.x>388.) return;
    vec2 q=p-vec2(174.,38.);
    float notch=13.-.6*abs(q.y);
    float d=max(abs(q.y)-23.,max(-q.x-165.,q.x-203.+notch));
    paint(ink,.54*(1.-smoothstep(2.,6.,d-1.)));
    paint(vec3(.16,.075,.083),1.-smoothstep(-.7,.7,d));
    paint(amber,.62*(1.-smoothstep(.35,1.27,abs(d+3.8))));
    vec2 j=p-vec2(31.,38.);
    float t=max(abs(j.x)-13.5,max(-j.y-29.,j.y-30.+.6*(12.-abs(j.x))));
    paint(ink,1.-smoothstep(.5,2.,t));
    paint(vec3(.71,.187,.104)*(1.-.18*smoothstep(3.,13.,abs(j.x))),1.-smoothstep(-.7,.7,t));
    float moon=max(length(j)-8.5,7.8-length(j-vec2(4.,-3.)));
    paint(cream,1.-smoothstep(-.7,.7,moon));
    paint(cream,1.-smoothstep(1.6,3.1,dot(abs(j-vec2(4.,-4.)),vec2(1.))));
    paint(cream,textMask(vec2(55.,23.),vec2(0.,0.),vec2(298.,33.)));
}

void hud(){
    titleRibbon();
    // A small drawcord under the tray gives immediate feedback if the cat steps off.
    if(uStage.x==3. || uStage.x==1.){
        vec2 start=uStage.x==3.?vec2(656.,uStage.z+21.):vec2(114.,655.);
        vec2 q=p-start;
        float t=uHint.x;
        float track=lineDistance(q,vec2(0.),vec2(101.,0.));
        paint(ink,mask(track-4.2)*.94);
        paint(amber,mask(track-2.25)*mask(q.x-t*101.));
        float bead=dot(abs(q-vec2(101.*t,0.)),vec2(1.));
        paint(ink,mask(bead-7.5));
        paint(cream,mask(bead-5.35));
    }
}

void main(){
    p=vec2(vUV.x,1.-vUV.y)*canvas;
    float phase=uStage.x;
    background();
    hoist();
    paperWall();
    bolts();
    lamplight();
    gatepost();
    lantern();
    drawChest();
    floorboards();
    elevator();
    bridge();
    shelf();
    pin(phase);
    deskBell(phase);
    if(phase==2. && uStage.w<.5){
        tread(vec2(40.,563.),vec2(185.,563.),0.);
        tread(vec2(135.,503.),vec2(286.,503.),1.);
        tread(vec2(254.,462.),vec2(431.,462.),2.);
    }
    if(phase==4.){
        float glint=halo(vec2(834.,409.),vec2(30.,16.));
        paint(amber,glint*(.28+.18*sin(uMeta.x*5.)));
    }
    shadowCue(phase);
    curtain();
    color+=(h(floor(p))-.5)*.042;
    footShadow(phase);

    vec4 rider=hero(p,uKnight.xy);
    // Warm lantern key and a violet floor bounce on the moving figure.
    vec3 tint=mix(vec3(.98,.86,.79),vec3(1.,.95,.83),
                  halo(uLight.xy,vec2(415.,290.))+.57*halo(vec2(1120.,305.),vec2(200.,177.)));
    float edge=clamp(rider.a-hero(p+vec2(2.,-1.4),uKnight.xy).a,0.,1.);
    vec3 litRider=rider.rgb*tint+edge*vec3(.30,.123,.037);
    color=color*(1.-rider.a)+litRider;
    hud();
    if(uLight.w>.0){
        float edge=mix(1290.,-35.,smoothstep(0.,1.,uLight.w));
        float cover=smoothstep(-9.,9.,p.x-edge);
        vec3 paper=mix(vec3(.16,.10,.113),vec3(.52,.34,.22),exp(-abs(p.x-edge-25.)*.020));
        paint(paper,cover);
        paint(cream,exp(-abs(p.x-edge)*.30)*.42);
    }
    fragColor=TDOutputSwizzle(vec4(clamp(color,0.,1.),1.));
}

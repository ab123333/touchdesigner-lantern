// East gate crest, in the same 1672 x 941 paper coordinates as the island.
void dragonSign(vec2 w){
    vec2 p=w-vec2(1462.,296.);
    if(any(greaterThan(abs(p),vec2(103.,88.))))return;
    float grain=fibres(w),nearGate=on(2),lit=islandClear(2)?1.:0.;
    vec2 q=p+.32*sin(.17*p.yx)+2.*grain;
    // Carved, gilded lacquer with a bowed rail and four brass pins.
    q.y+=.00073*q.x*q.x;
    float panel=box(q,vec2(66.,51.))-18.;
    if(panel>11.)return;
    vec3 wine=vec3(.305,.093,.089),brass=vec3(.984,.671,.212);
    col*=1.-.22*fill(box(q-vec2(3.,7.),vec2(66.,51.))-18.);
    stroke(panel-1.,chestnut,2.6);
    put(panel+1.,brass);
    put(panel+3.,copper);
    put(panel+5.,ink);
    put(panel+7.,mix(wine,garnet,.65-.005*q.y-.003*abs(q.x)));
    put(abs(panel+11.)-.72,mix(copper,brass,lit));
    vec2 corner=abs(q)-vec2(69.,54.);
    stroke(length(corner)-3.5,brass,1.4);
    put(length(corner+1.)-1.4,ivory);
    vec2 f=vec2(abs(q.x),q.y);
    for(int i=0;i<2;i++){
        vec2 curl=f-vec2(56.,float(i)*54.-30.);
        curl.y*=i==0?1.:-1.;
        float cloud=min(length(curl)-8.,length(curl-vec2(9.,4.))-5.);
        cloud=min(cloud,lineD(curl,vec2(-9.,8.),vec2(15.,8.))-1.6);
        put(cloud,mix(chestnut,copper,.64));
        put(length(curl-vec2(2.,1.))-4.,wine);
        put(length(curl-vec2(3.,2.))-2.,copper);
    }
    // Swing at the top pin. The clapper trails the bell by a fraction of a beat.
    float swing=nearGate*.102*sin(t*4.2);
    vec2 b=rot(swing)*(p+vec2(0.,53.))-vec2(0.,53.)+grain*1.8;
    vec2 ring=b+vec2(0.,45.);
    stroke(abs(length(ring)-8.)-2.6,brass,1.8);
    stroke(box(ring+vec2(0.,9.),vec2(7.,2.))-1.,copper,1.6);
    put(lineD(ring,vec2(-5.,-10.),vec2(1.,-10.))-.9,ivory);
    float x=abs(b.x),y=b.y;
    float dome=length(vec2(x,min(y+6.,0.)))-31.;
    float bell=max(dome-.082*max(y+6.,0.)-.013*pow(max(y-6.,0.),2.),y-31.);
    float shine=1.-smoothstep(0.,23.,abs(b.x+10.));
    vec3 metal=mix(vec3(.727,.317,.074),brass,.43+.46*shine-.007*y);
    metal+=vec3(.125,.16,.125)*(1.-smoothstep(0.,5.,abs(b.x+18.+.09*y)));
    if(b.x>17.+.11*y)metal*=vec3(.89,.79,.71);
    stroke(bell,metal,2.9);
    put(max(abs(bell+3.)-1.,b.x+1.),paper);
    float arc=y-.0039*x*x;
    put(max(abs(arc+24.)-1.45,bell+.6),chestnut);
    put(max(abs(arc+22.)-.88,bell+1.),paper);
    // Enamel flame echoed by the pair of paper lanterns below the lintel.
    vec2 a=b-vec2(0.,5.);
    float flame=min(length(a-vec2(0.,3.))-10.,lineD(a,vec2(-3.,-4.),vec2(4.,-12.))-4.);
    flame=min(flame,lineD(a,vec2(4.,-12.),vec2(1.,-18.))-1.7);
    flame=max(flame,5.-length(a-vec2(-5.,2.)));
    put(flame-1.,paper);
    put(flame,mix(garnet,red,lit));
    put(length(a-vec2(-4.,3.))-2.4,red);
    put(length(a-vec2(10.,-10.))-2.,garnet);
    float brim=oval(b-vec2(0.,31.),vec2(47.,12.));
    stroke(brim,copper,2.8);
    put(brim+1.4,brass);
    put(max(brim+2.6,abs(b.x+17.)-6.),paper);
    put(oval(b-vec2(0.,35.),vec2(43.,8.)),ink);
    put(oval(b-vec2(0.,37.),vec2(38.,4.)),wine);
    vec2 clapper=b-vec2(nearGate*7.*sin(4.2*t-.82),39.);
    stroke(length(clapper)-8.,copper,2.);
    put(length(clapper+vec2(1.,2.))-6.,brass);
    put(length(clapper+vec2(3.,3.))-2.4,ivory);
    float halo=lit*.28+nearGate*(.17+.09*sin(4.2*t));
    col+=vec3(1.,.62,.19)*halo*(1.-smoothstep(3.,31.,length(clapper)));
    col+=grain*.71*fill(panel-2.);
}

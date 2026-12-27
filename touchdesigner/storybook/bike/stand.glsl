// A painted delivery bicycle parked on the open book. The handlebar bell
// responds to approach. The building, wheels and ground do not deform.
void cycleStand(vec2 w){
    vec2 q=w-vec2(121.,535.);
    if(abs(q.x)>75.||abs(q.y)>73.)return;
    vec3 jade=mix(vec3(.085,.51,.429),vec3(.055,.28,.271),uFestival.y);
    vec3 cream=paper*mix(1.,.81,uFestival.y);
    col*=1.-.29*fill(oval(q-vec2(0.,27.),vec2(64.,7.)));
    vec2 d=vec2(abs(q.x)-35.,q.y-6.);
    float r=length(d);
    if(r<21.){
        for(int i=0;i<4;i++)put(abs((rot(.785398*float(i))*d).x)-.86,chestnut);
    }
    stroke(abs(r-20.)-1.72,cream,2.05);
    stroke(abs(r-17.4)-.79,copper,.34);
    vec2 rear=vec2(-35.,6.),axle=vec2(-2.,6.),front=vec2(35.,6.);
    vec2 seat=vec2(-16.,-27.),stem=vec2(24.,-22.);
    float frame=min(min(lineD(q,rear,seat),lineD(q,rear,axle)),lineD(q,seat,axle));
    frame=min(frame,min(lineD(q,axle,stem),lineD(q,stem,seat)));
    frame=min(frame,lineD(q,front,vec2(19.,-39.)));
    stroke(frame-2.43,jade,1.72);
    stroke(lineD(q,vec2(19.,-39.),vec2(31.,-39.))-1.53,cream,1.44);
    stroke(length(d)-3.2,gold,1.51);
    stroke(oval(q-vec2(-17.,-31.),vec2(12.,3.6)),chestnut,1.81);
    stroke(length(q-axle)-7.,gold,1.5);
    put(lineD(q,axle,vec2(4.,14.))-1.65,ink);
    stroke(box(q-vec2(4.,14.),vec2(4.,1.33)),garnet,1.12);
    stroke(box(q-vec2(-42.,-24.),vec2(13.,8.))-1.8,red,1.6);
    put(box(q-vec2(-42.,-25.),vec2(2.1,8.)),gold);
    put(box(q-vec2(-42.,-25.),vec2(14.,1.65)),gold);
    vec2 chime=q-vec2(25.,-42.);
    stroke(max(length(chime)-6.,chime.y),gold,1.25);
    put(length(chime+vec2(2.,3.))-1.55,cream);
    if(islandClear(0)||nearID==0){
        float k=fract(t*.73);
        vec2 rays=vec2(abs(chime.x),chime.y);
        if(rays.y< -2.&&rays.x>6.)
            col=mix(col,gold,fill(abs(length(rays)-10.-13.*k)-1.52)*(1.-k));
    }
}

// STOPS[13] is the landing at (1248,576). Draw after the race gate, before the cat.
void sumpGate(vec2 w){
    vec2 p=w-vec2(1248.,535.);
    if(p.x< -88.||p.x>82.||p.y< -119.||p.y>49.)return;
    float paperGrain=fibres(w);
    vec2 q=p+1.6*paperGrain+.22*sin(p.yx*.2);
    float nearby=on(13), night=uFestival.y, flash=.5+.5*sin(4.*t);
    vec3 chalk=vec3(.985,.949,.848), zinc=vec3(.757,.763,.727);
    vec3 steel=vec3(.396,.446,.456), graphite=vec3(.165,.185,.19);
    vec3 yellow=vec3(1.,.734,.118), teal=vec3(.184,.821,.699);
    vec3 lamp=mix(yellow,teal,nearby);
    // Soft contact under a low cylindrical concrete curb.
    col*=1.-.21*fill(oval(q-vec2(-9.,13.),vec2(67.,20.)));
    col*=1.-.19*fill(oval(q-vec2(-5.,10.),vec2(60.,19.)));
    vec3 shadow=col;
    vec2 mirrored=vec2(abs(q.x),q.y);
    vec2 post=mirrored-vec2(35.,-48.);
    stroke(box(post,vec2(3.5,29.)),steel,1.8);
    put(box(post-vec2(1.,0.),vec2(1.3,29.)),chalk);
    for(int i=0;i<3;i++)
        put(box(post-vec2(0.,-10.+10.*float(i)),vec2(3.6,1.9)),yellow);
    // Riveted enamel nameplate, with the same atlas as the other island signs.
    vec2 tag=q+vec2(0.,83.);
    float plate=box(tag,vec2(41.,13.))-5.;
    stroke(plate-1.,steel,2.4);
    put(plate+1.,chalk);
    put(plate+3.,graphite);
    col=mix(col,chalk,title(tag*1.01,78));
    vec2 bolt=abs(tag)-vec2(39.,11.);
    put(length(bolt)-1.5,zinc);
    float bulb=length(vec2(abs(tag.x)-34.,tag.y));
    put(bulb-4.1,ink);
    put(bulb-2.7,lamp*(.87+.21*flash));
    // Hinged cast-iron lid. Foreshorten the ribs in the lid's own plane.
    vec2 lid=q+vec2(0.,38.);
    float cap=oval(lid,vec2(42.,23.));
    stroke(oval(lid-vec2(0.,4.),vec2(42.,23.)),steel,2.3);
    stroke(cap,chalk,1.85);
    put(cap+2.,zinc);
    put(cap+5.,graphite);
    put(cap+6.3,steel);
    vec2 disk=lid*vec2(1.,1.78);
    for(int i=0;i<4;i++){
        vec2 spoke=rot(.785398*float(i))*disk;
        put(max(cap+6.,abs(spoke.x)-2.6),graphite);
        put(max(cap+6.,abs(spoke.x-1.)-1.3),zinc);
    }
    stroke(oval(lid,vec2(10.,6.)),zinc,1.5);
    put(oval(lid,vec2(5.,2.8)),graphite);
    // A thick drum with a wraparound safety stripe and recessed iron lining.
    vec2 rim=q+vec2(0.,7.);
    float top=oval(rim,vec2(57.,23.));
    float base=oval(vec2(rim.x,max(rim.y-14.,0.)),vec2(57.,23.));
    base=max(base,-rim.y);
    stroke(base,mix(steel,zinc,smoothstep(-49.,39.,q.x)),2.2);
    float tape=max(base+3.,-top+2.);
    float stripe=sin(.29*q.x+.27*q.y);
    put(tape,mix(graphite,yellow,smoothstep(-.23,.23,stripe)));
    stroke(top,chalk,1.9);
    put(top+2.,zinc);
    put(oval(rim,vec2(46.,17.)),graphite);
    put(oval(rim-vec2(0.,2.),vec2(44.,15.)),steel);
    float shaft=oval(rim-vec2(0.,5.),vec2(43.,12.));
    put(shaft,mix(vec3(.05,.081,.09),vec3(.07,.27,.27),.38+nearby*.6));
    for(int i=-1;i<=1;i++){
        float j=float(i);
        vec2 pin=mirrored-vec2(50.*cos(j*.9),-7.+19.8*sin(j*.9));
        put(length(pin)-2.2,graphite);
        put(length(pin+vec2(0.,.5))-1.4,steel);
    }
    // Fixed ladder disappears behind the near rim. A lit chevron points down.
    vec2 rail=vec2(abs(q.x)-15.,q.y+7.);
    stroke(box(rail,vec2(2.,12.))-1.,yellow,1.5);
    put(lineD(rail,vec2(0.,-9.),vec2(0.,6.))-1.,chalk);
    for(int i=0;i<2;i++){
        vec2 rung=q+vec2(0.,14.-8.*float(i));
        stroke(box(rung,vec2(14.,1.2)),zinc,1.15);
    }
    vec2 arrow=mirrored+vec2(0.,6.-2.5*nearby*sin(3.6*t));
    stroke(lineD(arrow,vec2(0.,5.),vec2(7.,0.))-1.6,lamp,1.2);
    // The map has already received its dusk wash. Tint just the new drawing.
    vec3 painted=col-shadow;
    float inside=step(.0001,dot(painted,painted));
    col=mix(col,col*vec3(.57,.62,.82)+vec3(.04,.029,.07),night*inside);
    col+=inside*paperGrain*.68;
    col+=lamp*(.13+.19*flash+.24*nearby+.20*night)*exp(-.011*bulb*bulb);
}

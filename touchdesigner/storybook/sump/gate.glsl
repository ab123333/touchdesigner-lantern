// Fixed cut-paper version of the cathedral and eclipse. Only lanterns flicker.
// STOPS[13] remains (1248,576), at the bottom of the little stair.
void sumpGate(vec2 w){
    vec2 p=w-vec2(1248.,535.);
    if(p.x< -89.||p.x>85.||p.y< -124.||p.y>50.)return;
    float tooth=fibres(w);
    vec2 q=p+1.27*tooth;
    float nearGate=on(13), night=uFestival.y, blink=.5+.5*sin(3.2*t);
    vec3 stone=vec3(.733,.581,.444), lit=vec3(.964,.832,.598);
    vec3 iron=vec3(.238,.224,.252), tile=vec3(.348,.42,.395);
    vec3 lamp=mix(vec3(1.,.747,.214),vec3(.53,1.,.79),nearGate);
    float ground=oval(q-vec2(-3.,18.),vec2(70.,18.));
    col*=1.-.25*fill(ground);
    vec3 under=col;
    // Sun disc behind the western bell tower.
    vec2 sun=q+vec2(39.,43.);
    float r=length(sun);
    col+=vec3(.27,.145,.027)*exp(-.00157*r*r);
    for(int i=0;i<9;i++){
        vec2 ray=rot(float(i)*.349066)*sun;
        stroke(box(ray,vec2(1.,26.-2.*float(i%2))),gold,.7);
    }
    stroke(r-19.,lit,1.7);
    put(r-16.,gold);
    put(length(sun+vec2(1.1,1.3))-14.,iron);
    vec2 a=vec2(abs(q.x),q.y);
    stroke(oval(q-vec2(0.,11.),vec2(63.,16.)),tile,2.);
    stroke(box(q-vec2(0.,-6.),vec2(49.,19.)),stone,2.);
    // Mirrored stepped aisles, roofs and heraldic spires.
    for(int i=0;i<3;i++){
        float j=float(i);
        float base=-11.-12.*j;
        vec2 b=a-vec2(45.-14.*j,base);
        stroke(box(b-vec2(0.,10.+5.*j),vec2(8.,13.+5.*j)),lit,1.82);
        put(box(b-vec2(4.,10.+5.*j),vec2(3.75,13.+5.*j)),stone);
        float roof=max(abs(b.x)-10.-.419*b.y,max(b.y,-b.y-24.));
        stroke(roof,tile,1.7);
        put(max(roof+.81,b.x),iron);
        stroke(box(b,vec2(10.,1.4)),gold,1.38);
        float slit=box(b-vec2(0.,8.),vec2(1.42,4.57));
        stroke(slit,lamp,1.16);
        if(i<2)stroke(box(b-vec2(0.,20.),vec2(4.,3.2)),red,1.22);
        stroke(length(b+vec2(0.,23.))-1.58,gold,1.);
    }
    // A central pointed arch with a short stair to the island path.
    vec2 v=q+vec2(0.,11.);
    float face=max(max(abs(v.x)-20.,v.y-25.),abs(v.x)*.787-v.y-28.);
    stroke(face,lit,2.17);
    put(max(face+1.6,-v.x),stone);
    stroke(max(max(abs(v.x)-21.,abs(v.x)*.787-v.y-31.),v.y+25.-abs(v.x)*.787),iron,1.5);
    float door=max(max(abs(v.x)-12.,v.y-26.),abs(v.x)*.95-v.y-9.);
    stroke(door,stone,1.86);
    put(door+2.,iron);
    put(door+4.,vec3(.144,.112,.164));
    stroke(length(v+vec2(0.,17.))-4.65,iron,1.2);
    put(abs(length(v+vec2(0.,17.))-2.72)-.69,lamp);
    for(int j=0;j<3;j++){
        float h=float(j);
        stroke(box(q-vec2(0.,14.+h*4.),vec2(15.+4.*h,1.83)),lit-stone*.091*h,1.3);
    }
    vec2 f=a-vec2(27.,6.);
    stroke(box(f,vec2(3.,6.5)),iron,1.3);
    stroke(oval(f+vec2(0.,8.),vec2(3.8,5.4)),lamp,1.38);
    vec2 tag=q+vec2(.0,88.);
    float plate=box(tag,vec2(49.,11.))-4.;
    stroke(plate,iron,2.27);
    put(plate+1.,lit);
    put(plate+2.6,iron);
    col=mix(col,lit,title(tag*1.28,78));
    put(length(abs(tag)-vec2(45.,.0))-2.,gold);
    float mask=step(.0001,dot(col-under,col-under));
    col=mix(col,col*vec3(.63,.66,.8)+vec3(.04,.029,.07),night*mask);
    col+=mask*tooth*.68;
    float wick=length(f+vec2(0.,8.));
    col+=lamp*(.16+.12*blink+.23*nearGate+.21*night)*exp(-.012*wick*wick);
}

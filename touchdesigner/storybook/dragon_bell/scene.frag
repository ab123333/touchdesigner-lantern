// Orthographic pop-up theatre. The animated meshes carry view depth in alpha.
out vec4 fragColor;
const vec2 sizePx=vec2(1280.,720.);
const vec3 night=vec3(.115,.065,.083), cream=vec3(1.,.91,.72), gilt=vec3(1.,.69,.29);
vec2 p,screen;
vec3 col;
vec4 cam,center;
float grain(vec2 pos){return fract(52.982*fract(dot(pos,vec2(.06711,.005837))));}
float cut(float x){return 1.-smoothstep(-.76,.76,x);}
float glow(vec2 d){return exp(-dot(d,d));}
void paint(vec3 c,float a){col=mix(col,c,clamp(a,0.,1.));}
vec4 paramAt(int row,int i){return texelFetch(sTD2DInputs[3],ivec2(i,row),0);}
vec2 projectPoint(vec2 xy,float z){
    vec3 d=vec3(xy.x,xy.y-.13*z,z)-center.xyz;
    float c=cos(cam.x),s=sin(cam.x);
    return sizePx*.5+vec2(c*d.x-s*d.z,d.y+cam.y*(s*d.x+c*d.z))*cam.z*(720./992.);
}
vec4 stage(vec2 pos){
    vec2 st=pos/sizePx;
    return texture(sTD2DInputs[2],clamp(vec2(st.x,1.-st.y),vec2(.001),vec2(.999)));
}
float typeAt(int row,vec2 origin,float mag){
    vec2 q=(screen-origin)/mag;
    if(abs(q.x)>224.||abs(q.y)>31.)return 0.;
    vec2 st=(q+vec2(512.,float(row)*64.+32.))/1024.;
    return texture(sTD2DInputs[1],vec2(st.x,1.-st.y)).r;
}
void label(vec2 xy,int row,float mag,vec3 color){
    paint(night,.8*typeAt(row,xy+vec2(1.,1.45),mag));
    paint(color,typeAt(row,xy,mag));
}
void plaque(vec2 xy,vec2 halfSize,float amount){
    vec2 q=abs(screen-xy);
    vec2 h=q-halfSize;
    float shape=max(max(h.x,h.y),.7071*(h.x+h.y+8.));
    paint(night,.52*cut(shape-2.)*amount);
    paint(gilt,.86*cut(shape)*amount);
    paint(vec3(.18,.085,.082)-q.y*.0018+grain(screen)*.024,.997*cut(shape+1.25)*amount);
    vec2 j=q-vec2(halfSize.x-14.,0.);
    paint(gilt,amount*cut(abs(j.x)+abs(j.y*.78)-3.4));
}
void cues(vec4 cat,vec4 fan,vec4 hand,vec4 flags,float t){
    if(cam.w>.5)return;
    float phase=cat.w;
    if(phase<2.||phase>=5.){
        // Flat lettering stays outside both moving mechanisms.
        vec2 xy=vec2(107.,38.);
        plaque(xy,vec2(85.,22.),.96);
        label(xy,0,.57,cream);
        label(vec2(1178.,33.),9,.49,cream);
    }
    if(phase<2.){
        bool raised=hand.z>.5, tracking=hand.x>=0.;
        int row=tracking?2:10;
        if(raised)row=fan.w>.5?5:fan.z>.705?4:3;
        vec2 xy=vec2(640.,687.);
        float w=row==3?82.:row==4?94.:row==5?107.:135.;
        plaque(xy,vec2(w,19.),1.);
        label(xy,row,.57,fan.w>.5?gilt:cream);
        // The fingertips collapse onto a single bead as the pinch closes.
        if(tracking){
            vec2 q=p-projectPoint(hand.xy,0.);
            float r=flags.y>.5?4.:hand.w>.5?12.:9.;
            float ring=abs(length(q)-r);
            vec3 tone=hand.w>.5||flags.y>.5?gilt:cream;
            paint(night,.73*cut(ring-2.45));
            paint(tone,cut(ring-1.04));
            paint(cream,cut(length(q)-1.85));
        }
    }else if(phase==5.){
        plaque(vec2(640.,676.),vec2(114.,21.),1.);
        label(vec2(640.,676.),6,.58,cream);
    }else if(phase==6.){
        plaque(vec2(640.,658.),vec2(147.,38.),1.);
        label(vec2(640.,645.),7,.69,gilt);
        label(vec2(640.,675.),8,.48,cream);
    }
}
// A two-tone kite, with the two halves catching different amounts of light.
void leaflet(vec2 xy,float w,float a,float fade,float bright){
    vec2 q=p-xy;
    if(length(q)>w*3.8+2.)return;
    float c=cos(a),s=sin(a);
    q=mat2(c,-s,s,c)*q;
    float h=w*(.43+.19*cos(a*2.));
    float m=(abs(q.x)/w+abs(q.y+.07*q.x)/h-1.)*h;
    col+=vec3(.29,.12,.025)*glow(q/(w*1.55))*fade*bright;
    paint(vec3(.38,.16,.052),fade*cut(m-.93)*bright);
    vec3 tint=mix(vec3(1.,.71,.28),vec3(1.,.96,.67),cut(q.y+.07*q.x));
    paint(tint,fade*cut(m));
    if(w>9.){
        paint(cream,cut(abs(m+.5)-.55)*fade);
        paint(vec3(.86,.396,.083),fade*cut(abs(q.x)+1.78*abs(q.y)-w*.4));
    }
}
// Paths are specified by their two anchors, a lift and a wave phase.
void stream(vec2 a,vec2 b,float arc,float wobble,float offset,float width,float alpha){
    float u=(p.x-a.x)/max(1.,b.x-a.x);
    if(u<=0.||u>=1.)return;
    float f=sin(u*3.14159);
    float y=mix(a.y,b.y,u)+f*(arc+sin(6.3*u+offset)*wobble);
    float d=abs(p.y-y);
    paint(cream,alpha*.095*cut(d-5.*width*f));
    paint(vec3(1.,.958,.83),alpha*cut(d-width*f)*smoothstep(.0,.23,f));
}
void wind(vec4 clock,vec4 fan,vec4 cat,vec4 muzzle){
    float t=clock.x,b=clock.z,z=cam.z;
    vec2 tip=projectPoint(muzzle.xy,-174.);
    vec2 bell=projectPoint(vec2(1132.,596.),-30.);
    vec2 paper=projectPoint(fan.xy,20.);
    float flight=clamp((fan.x-520.)/215.,0.,1.);
    float gust=(.44*fan.z+.55*flight)*(1.-smoothstep(0.,.42,clock.y));
    if(gust>.005){
        vec2 start=projectPoint(vec2(452.-43.*fan.z,635.-137.*fan.z),43.);
        for(int i=0;i<3;i++){
            float j=float(i)-1.;
            stream(start+z*vec2(-5.,j*18.),paper+z*vec2(10.,4.*j),z*(j*16.-7.),3.*z,-5.*t+j,1.18*z,.75*gust);
        }
    }
    paper+=vec2(44.,-16.+3.*sin(t*4.6))*cam.z*(1.-smoothstep(.0,.62,flight));
    if(clock.y>=0.)paper=tip+vec2(-3.,.7)*z;
    if(b>=0.)paper=mix(tip,bell,min(b/.48,1.))+z*vec2(0.,-sin(b*7.)*26.);
    float a=-.34+.16*sin(t*2.9)+flight*.26*sin(t*11.)+max(0.,b)*11.;
    float fade=1.-smoothstep(.4,.53,b);
    if(fade>.001)leaflet(paper,z*(15.3+1.7*sin(4.*t)),a,fade,1.);
    // A faint exhale points to the clapper before the sneeze.
    float breathe=.34+.105*sin(t*2.16);
    float force=smoothstep(.0,.15,b)*(1.-smoothstep(.46,.94,b));
    float idle=breathe*(1.-smoothstep(.0,.28,clock.y)+smoothstep(1.5,3.,b));
    vec2 end=mix(tip,bell,.68+.07*cos(t*2.16));
    if(idle>.01){
        stream(tip,end,-8.*z,4.*z,-t*2.,.85*z,idle*1.6);
        stream(tip,end,6.*z,5.*z,-t*2.+.72,1.08*z,idle*1.4);
    }
    if(force>0.){
        vec2 hit=mix(tip,bell,clamp(b/.43,0.,1.));
        for(int i=0;i<5;i++){
            float j=float(i)-2.;
            stream(tip+vec2(0.,j*2.),hit+z*vec2(0.,j*14.),j*z*10.,z*7.,-b*15.+j,z*(3.4-abs(j)),force*.84);
        }
        for(int i=0;i<12;i++){
            float j=float(i);
            float u=fract(b*1.84+j*.247);
            vec2 q=mix(tip,hit,u)+z*vec2(0.,sin(j*14.12)*u*47.);
            leaflet(q,z*(4.1+3.1*cos(j*4.2)),j+5.6*b,force*sin(u*3.14),.15);
        }
        col+=vec3(.22,.096,.041)*force*glow((p-tip)/(z*57.));
    }
    float ring=b-.48;
    if(ring>=0.&&ring<1.74){
        vec2 q=(p-bell)/z;
        float r=length(q*vec2(.83,1.07));
        for(int i=0;i<3;i++){
            float u=ring-.184*float(i);
            float width=44.+u*114.;
            float amp=smoothstep(0.,.09,u)*(1.-smoothstep(.09,1.04,u));
            paint(gilt,amp*.8*cut(abs(r-width)-1.5)*smoothstep(.3,.94,abs(q.x)/(r+1.)));
        }
        col+=vec3(.44,.221,.071)*glow(q/104.)*exp(-3.*ring);
    }
    if(cat.w<2.&&fan.w<.5){
        vec2 wheel=projectPoint(vec2(263.,700.),32.);
        col+=vec3(.26,.135,.035)*glow((p-wheel)/30.)*(.7+.3*sin(5.*t));
    }
    for(int i=0;i<6;i++){
        float j=float(i),u=fract(.22*t+.355*j);
        vec2 xy=vec2(308.+258.*u,768.-102.*u+42.*cos(j*63.74+u*4.));
        leaflet(projectPoint(xy,66.),z*(4.4+3.5*sin(4.*j)),sin(t*3.+j)*.76,sin(3.14159*u)*.87,.27);
    }
}
void main(){
    cam=paramAt(32,0);
    center=paramAt(32,1);
    vec4 timing=paramAt(30,0),fan=paramAt(30,1),hand=paramAt(30,2);
    vec4 cat=paramAt(31,0),muzzle=paramAt(31,1),flags=paramAt(32,2);
    float t=timing.x,b=timing.z;
    screen=vec2(vUV.x,1.-vUV.y)*sizePx;
    float shake=smoothstep(0.,.06,b)*exp(-max(0.,b-.12)*7.);
    p=(screen-.5*sizePx)*(1.-.016*shake)+.5*sizePx+vec2(2.86*sin(b*66.),4.72*sin(b*47.))*shake;
    vec2 uv=(p/sizePx-.5)/(1.+.28*(cam.z-1.))+.5;
    uv.x-=.12*cam.x;
    uv=1.-abs(1.-abs(uv));
    vec3 back=texture(sTD2DInputs[0],vec2(uv.x,1.-uv.y)).rgb;
    vec2 haze=(uv-vec2(.6,.515))*vec2(7.,5.);
    back+=vec3(.11,.046,.008)*glow(haze)*(.85+.27*sin(t*6.)+.18*sin(8.*t));
    // Pop-up cut edges and a small drop shadow follow the depth of the actors.
    vec4 obj=stage(p);
    float occ=0.,rim=0.,contact=0.,shadow=0.;
    for(int i=0;i<8;i++){
        float a=float(i)*.78539816;
        vec2 d=vec2(cos(a),sin(a));
        float delta=obj.a-stage(p+d*1.24).a;
        occ=max(occ,smoothstep(.017,.063,delta));
        rim=max(rim,smoothstep(.02,.057,delta)*max(.0,dot(d,vec2(-.66,-.75))));
        contact+=.125*smoothstep(.013,.056,stage(p+d*5.).a-obj.a);
        shadow+=.125*smoothstep(.032,.15,stage(p-vec2(3.,6.)+d*3.).a-obj.a);
    }
    float coverage=smoothstep(.003,.335,obj.a);
    float ply=smoothstep(.11,.33,stage(p-vec2(1.,2.)).a-obj.a);
    float grit=grain(floor(p));
    back=mix(back,vec3(.276,.143,.092),.83*ply);
    back*=1.-.5*shadow;
    col=obj.rgb*(1.-.15*occ-.32*contact-.18*shadow);
    col+=coverage*rim*vec3(.146,.086,.027);
    col+=back*(1.-coverage);
    col=col*vec3(.987,.975,.948)+vec3(.017,.012,.028);
    // The corners tuck under the frame, keeping the front edge in shadow.
    vec2 q=abs(2.*screen/sizePx-1.);
    float edge=smoothstep(.8,1.25,length(q*vec2(.95,.64)));
    col*=1.-.35*edge;
    col*=1.-.47*smoothstep(.82,1.02,q.y)*smoothstep(.6,.94,q.x);
    col+=.029*(grit-.5);
    wind(timing,fan,cat,muzzle);
    if(flags.z>.5&&flags.w<1.75){
        vec2 door=projectPoint(vec2(1518.,673.),0.);
        for(int i=0;i<18;i++){
            float j=float(i),u=flags.w*.86-.17*fract(j*.262);
            if(u<=0.||u>=1.)continue;
            float rise=108.+107.*fract(2.173*j);
            vec2 dotPos=door+cam.z*vec2(sin(j*75.31)*162.*u,-u*rise+u*u*236.);
            leaflet(dotPos,cam.z*(5.8+2.1*cos(j)),7.*u+j,sin(3.14159*u),.52);
        }
    }
    cues(cat,fan,hand,flags,t);
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

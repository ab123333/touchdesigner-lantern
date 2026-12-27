// TouchDesigner receives one UE frame and the controller's corresponding data.
// Coordinates below are native 1280 x 720 pixels, origin at the top left.
out vec4 fragColor;
const vec3 pale=vec3(.973,.921,.789);
const vec3 gold=vec3(.886,.72,.406);
const vec3 dark=vec3(.053,.046,.038);
const vec3 ember=vec3(1.,.57,.29);
const vec3 mist=vec3(.58,.922,.876);
const float turn=6.283185307;
vec2 p;
vec3 col;
vec4 dataAt(int r,int c){return texelFetch(sTD2DInputs[3],ivec2(c,r),0);}
vec2 tileUV(vec2 a){return vec2(a.x*(1./4096.),1.-a.y*(1./3072.));}
float matte(vec2 xy){return textureLod(sTD2DInputs[1],tileUV(xy),0.).r;}
float edge(float sd){return 1.-smoothstep(-.68,.68,sd);}
float box(vec2 d,vec2 radius){vec2 v=abs(d)-radius;return edge(max(v.x,v.y));}
float ring(vec2 d,float r,float w){return edge(abs(length(d)-r)-.5*w);}
float gem(vec2 d,float r){return edge(dot(abs(d),vec2(1.,.747))-r);}
void ink(vec3 c,float k){col=mix(col,c,clamp(k,0.,1.));}
void sprite(vec2 pos,vec2 sampleAt,vec2 size,vec3 c,float amount){
    vec2 d=p-pos;
    if(any(greaterThan(abs(d),size)))return;
    vec2 uv=d+sampleAt;
    float m=matte(uv);
    ink(dark,amount*.87*matte(uv-vec2(-.4,1.3)));
    ink(c,m*amount);
}
void word(int column,int i,vec2 where,vec3 c,float opacity){
    sprite(where,vec2(256.+512.*float(column),744.+32.*float(i)),vec2(254.,15.),c,opacity);
}
void icon(int i,vec2 where,vec3 c,float opacity){
    sprite(where,vec2(3416.+95.*float(i),856.),vec2(39.),c,opacity);
}
void lineFade(vec2 where,float w,vec3 c,float k){
    vec2 d=abs(p-where);
    ink(c,(1.-smoothstep(w*.32,w,d.x))*edge(d.y-.49)*k);
}
void shade(vec2 where,vec2 radius,float opacity){
    vec2 d=(p-where)/radius;
    ink(dark,opacity*(1.-smoothstep(.24,1.,abs(d.x)))*(1.-smoothstep(.38,1.,abs(d.y))));
}
void label(vec2 where,int i,vec3 c,float k){
    shade(where,vec2(302.,45.),k*.78);
    sprite(where,vec2(2298.,752.+50.*float(i)),vec2(224.,24.),c,k);
    lineFade(where+vec2(0.,25.),203.,gold,k);
    ink(gold,gem(p-where-vec2(0.,25.),3.4)*k);
}
void crest(int i,vec2 where,float k){
    sprite(where,vec2(2952.,774.+102.*float(i)),vec2(355.,31.),pale,k);
    sprite(where+vec2(0.,41.),vec2(2952.,815.+102.*float(i)),vec2(355.,15.),gold,k);
    for(int s=-1;s<=1;s+=2){
        vec2 pos=where+vec2(236.*float(s),3.);
        lineFade(pos,79.,gold,k);
        ink(gold,gem(p-pos,3.5)*k);
    }
}
void number(vec2 right,float v,vec3 c){
    vec2 d=right-p;
    if(d.x< -7.||d.x>74.||abs(d.y)>13.)return;
    float shift=floor(d.x/14.+.5);
    float value=floor(v*pow(.1,shift)+.0001);
    if(shift>0.&&value<.5)return;
    sprite(right-vec2(shift*14.,0.),vec2(3392.+28.*mod(value,10.),746.),vec2(7.2,12.9),c,1.);
}
void bar(vec2 centre,float width,float height,float frac,vec3 tint){
    vec2 d=p-centre;
    vec2 h=vec2(width,height)*.5;
    if(abs(d.y)>h.y+6.||abs(d.x)>h.x+9.)return;
    ink(vec3(.008),.72*box(d-vec2(.0,1.),h+3.));
    ink(gold*.77,box(d,h+1.72));
    ink(dark,box(d,h+.9));
    ink(vec3(.108,.082,.079),box(d,h));
    float start=h.x*(frac-1.);
    float ramp=.77+.3*smoothstep(-h.y,h.y,-d.y);
    ink(tint*ramp,box(d-vec2(start,0.),vec2(h.x*frac,h.y)));
    ink(pale,box(d-vec2(width*frac-h.x,0.),vec2(.65,h.y))*.82*step(.002,frac));
    ink(gold*.91,gem(vec2(abs(d.x)-h.x-3.,d.y),2.31));
}
vec3 projectAt(vec3 world){
    vec2 a=dataAt(28,1).xy;
    vec3 q=world-dataAt(28,0).xyz;
    float u=dot(q.xz,vec2(cos(a.x),-sin(a.x)));
    float z=dot(q.xz,vec2(sin(a.x),cos(a.x)));
    float v=cos(a.y)*q.y+sin(a.y)*z;
    float depth=cos(a.y)*z-sin(a.y)*q.y;
    float focal=640./tan(radians(.5*dataAt(143,0).y));
    return vec3(vec2(640.,360.)+vec2(u,-v)*focal/max(.02,depth),depth);
}
void direction(vec2 u,vec2 dest,float yaw,vec3 c,float strength){
    vec2 v=dest-u;
    if(length(v)<1.)return;
    float heading=mod(atan(v.x,v.y)-yaw+.5*turn,turn)-.5*turn;
    if(abs(heading)>1.49)return;
    vec2 d=p-vec2(640.+heading*100.,61.);
    ink(dark,gem(d,5.61)*strength);
    ink(c,gem(d,4.41)*strength);
    ink(dark,gem(d,2.14)*strength);
}
void compass(vec4 hero,vec4 seals,bool outside){
    if(p.y>79.||p.y<12.||abs(p.x-640.)>179.)return;
    float yaw=hero.z;
    vec2 d=p-vec2(640.,47.);
    float k=1.-smoothstep(129.,172.,abs(d.x));
    shade(vec2(640.,44.),vec2(176.,34.),.54);
    lineFade(vec2(640.,47.),186.,pale,.86);
    float div=turn/32.;
    float a=yaw+d.x*.01;
    float tick=mod(a+.5*div,div)-.5*div;
    ink(gold,box(vec2(tick*100.,d.y),vec2(.54,2.5))*k);
    for(int i=0;i<4;i++){
        a=mod(.25*turn*float(i)-yaw+turn*.5,turn)-turn*.5;
        sprite(vec2(640.+a*100.,32.),vec2(3392.+36.*float(i),784.),vec2(11.,12.),pale,k);
    }
    ink(gold,gem(p-vec2(640.,48.),3.65));
    vec4 loss=dataAt(532,0);
    if(loss.w>0.)direction(hero.xy,loss.xz,yaw,mist,k);
    if(outside){
        vec4 relic=dataAt(554,0);
        if(relic.w>.5)direction(hero.xy,relic.xz,yaw,vec3(.78,.97,.62),k);
        if((int(seals.x)&1)==0)direction(hero.xy,dataAt(536,1).xz,yaw,ember,k);
        if((int(seals.x)&2)==0)direction(hero.xy,dataAt(536,2).xz,yaw,mist,k);
        if(seals.x>2.5)direction(hero.xy,hero.y<126.?vec2(0.,126.):vec2(0.,196.),yaw,gold,k);
    }else if(hero.w> -14.){
        vec4 a=dataAt(523,0);
        direction(hero.xy,a.x<.5?vec2(-20.,17.6):a.y<.5?vec2(19.6,0.):vec2(0.,-17.),yaw,gold,k);
    }
}
vec2 chart(vec3 coords,int layer){
    if(layer==0)return vec2(640.,606.)+vec2(2.56,-2.56)*coords.xz;
    if(layer==1){
        float j=step(2.5,-coords.y)+step(7.5,-coords.y);
        return vec2(245.+395.*j,365.)+vec2(7.36,-7.36)*coords.xz;
    }
    return vec2(354.,157.)+vec2(20.,-20.)*(coords.xz+vec2(0.,19.));
}
void pinDrop(vec2 where,float on,vec3 c){
    float r=length(p-where);
    ink(c,edge(r-5.)*(.13+.87*on));
    ink(c,(1.-smoothstep(6.,24.,r))*.27*on);
}
vec2 coastUV(vec3 a){return vec2(639.,174.)+vec2(.5,-.5)*a.xz;}
void traveller(vec2 d,float yaw){
    vec2 q=vec2(dot(d,vec2(cos(yaw),sin(yaw))),dot(d,vec2(sin(yaw),-cos(yaw))));
    float shape=max(.374*q.y+abs(q.x)-6.64,-q.y-4.+.39*abs(q.x));
    ink(dark,edge(length(q)-10.5));
    ink(gold,ring(d,10.7,1.46));
    ink(dark,edge(shape-1.37));
    ink(vec3(.82,1.,.934),edge(shape));
}
void coastMap(vec4 hero,vec4 seals){
    col=textureLod(sTD2DInputs[1],tileUV(p+vec2(2560.,1320.)),0.).rgb;
    int selected=clamp(int(dataAt(538,0).w+.5),0,12);
    float time=dataAt(534,0).w;
    word(3,46+selected,vec2(1086.,139.),pale,1.);
    if(p.x<349.||p.x>929.||p.y<44.||p.y>623.)return;
    const vec2 titleOffset[13]=vec2[13](
        vec2(2.,25.),vec2(-18.,24.),vec2(0.,24.),vec2(-8.,-35.),
        vec2(4.,-30.),vec2(-1.,-28.),vec2(0.,-36.),vec2(3.,-28.),
        vec2(22.,-36.),vec2(6.,24.),vec2(-13.,-22.),vec2(8.,24.),vec2(36.,-17.));
    // A small set of landmarks stays legible before the first journey.
    for(int j=0;j<13;++j){
        vec4 site=dataAt(540+j,1);
        vec2 point=coastUV(site.xyz);
        if(j==3||j==6){
            float got=j==3?mod(seals.x,2.):step(1.5,seals.x);
            vec2 d=p-point-vec2(0.,-8.);
            vec3 c=(j==3?ember:mist);
            ink(dark,ring(d,15.,2.74));
            ink(c,ring(d,15.,1.15));
            ink(c,gem(d,4.41)*got+ring(d,17.,1.42)*got);
        }
        if(j==12&&dataAt(554,1).w>.5)ink(mist,ring(p-point+vec2(.0,6.),5.86,1.92));
        if(site.w<.5&&j!=3&&j!=5&&j!=6)continue;
        vec2 title=point+titleOffset[j];
        if(abs(p.y-title.y)<14.&&abs(p.x-title.x)<52.){
            shade(title,vec2(53.,18.),.79);
            word(3,59+j,title,site.w>.5?pale:gold,1.);
        }
    }
    // The armillary reveals unclaimed treasure. Arriving also notes the site.
    int relicPlace[7]=int[7](4,9,7,8,10,11,2);
    for(int i=0;i<7;i++){
        vec4 item=dataAt(540+i,2);
        if(item.w>.5||dataAt(540+relicPlace[i],1).w<.5)continue;
        vec2 v=p-coastUV(item.xyz);
        ink(dark,gem(v,4.65));
        ink(ember,gem(v,3.26));
    }
    for(int i=0;i<13;i++){
        vec4 place=dataAt(540+i,0);
        if(place.w<.5)continue;
        vec2 v=p-coastUV(place.xyz);
        ink(dark,edge(length(v)-6.27));
        ink(gold,ring(v,5.15,1.26)+gem(v,2.35));
        if(i==selected){
            float r=15.1+2.66*sin(4.21*time);
            ink(dark,ring(v,r,3.19));
            ink(pale,ring(v,r,1.52)+gem(abs(v)-vec2(r,0.),2.56));
        }
    }
    vec4 loss=dataAt(532,0);
    if(loss.w>.5){
        vec2 delta=p-coastUV(loss.xyz);
        ink(dark,ring(delta,10.,3.99)+gem(delta,6.44));
        ink(mist,ring(delta,10.,1.6)+gem(delta,4.21));
    }
    traveller(p-coastUV(hero.xwy),hero.z);
}
vec2 choirUV(vec2 xz){
    return vec2(640.,341.)+vec2(10.35,-10.35)*(xz-dataAt(556,1).xz);
}
void choirMap(vec4 hero){
    col=vec3(.045,.048,.043);
    vec4 hall=dataAt(556,0);
    vec4 drive=dataAt(556,2);
    int marks=int(hall.x+.5);
    bool opened=(marks&1)!=0, rung=(marks&4)!=0;
    if(p.y<80.||p.y>=640.){
        if(p.y<80.){
            lineFade(vec2(640.,62.),241.,gold,.69);
            int hint=rung?57:opened?(hall.y>.7?60:59):hall.y>.7?53:52;
            if(opened&&!rung&&hall.y>.7&&hero.y< -511.)hint=52;
            if(!rung&&hero.w>81.)hint=71;
            if(!opened&&hero.x<8.&&hero.w<75.)hint=58;
            word(2,hint,vec2(640.,44.),pale,1.);
        }else{
            if((marks&2)==0)word(2,72,vec2(640.,675.),gold,1.);
            else if(rung)word(3,72,vec2(640.,675.),mist,1.);
            else word(2,53,vec2(640.,675.),pale,1.);
        }
        return;
    }
    col=textureLod(sTD2DInputs[1],tileUV(p+vec2(2560.,2426.)),0.).rgb;
    vec2 delta=p-vec2(640.,341.);
    vec2 axis=vec2(cos(hall.y),-sin(hall.y));
    vec2 deck=vec2(dot(delta,axis),dot(delta,vec2(-axis.y,axis.x)));
    ink(gold,box(deck,vec2(72.45,14.59)));
    ink(vec3(.19,.157,.099),box(deck,vec2(72.45,13.1)));
    ink(gold,box(deck,vec2(69.,1.57)));
    ink(gold,box(vec2(abs(deck.x)-63.,deck.y),vec2(.83,14.58)));
    ink(dark,edge(length(delta)-26.3));
    ink(gold,ring(delta,26.2,1.4)+ring(delta,22.7,.7)+ring(delta,9.1,1.2));
    ink(mist,gem(delta,4.1));
    vec2 gate=p-choirUV(vec2(23.,-517.64));
    ink(dark,box(gate,vec2(21.,4.4)));
    ink(opened?mist:ember,box(gate,vec2(20.9,2.3))*step(18.5*smoothstep(0.,1.,drive.z),abs(gate.x)));
    if(hall.z>0.)ink(mist,ring(p-choirUV(vec2(14.,-501.)),9.,1.96));
    for(int i=0;i<3;i++){
        vec2 at=choirUV(vec2(14.,i==0?-495.:i==1?-526.8:-534.));
        vec2 marker=p-vec2(990.,211.+float(i)*83.);
        bool earned=(marks&(1<<i))!=0;
        vec3 tint=earned?mist:gold;
        ink(tint,ring(p-at,9.7,1.51)+ring(marker,7.4,1.21));
        if(earned)ink(mist,gem(p-at,4.3)+gem(marker,3.75));
        else if(i==int(opened)*2)ink(pale,ring(p-at,16.7,1.19));
    }
    bar(vec2(1094.,522.),146.,3.85,drive.y/16.,mist);
    vec2 cage=p-choirUV(vec2(5.,-534.));
    ink(rung?mist:gold*.7,box(cage-vec2(0.,6.-12.*drive.y/16.),vec2(5.,1.4)));
    vec4 debt=dataAt(532,0);
    if(debt.w>.5&&debt.y>61.&&debt.y<85.&&abs(debt.x-14.)<25.5&&abs(debt.z+514.)<26.){
        vec2 lost=p-choirUV(debt.xz);
        ink(dark,ring(lost,15.,4.4));
        ink(mist,ring(lost,15.,2.12)+gem(lost,5.31));
    }
    traveller(p-choirUV(hero.xy),hero.z);
}
void mapView(vec4 hero,vec4 seals,bool outside){
    if(outside&&dataAt(538,0).z>.5){coastMap(hero,seals);return;}
    if(outside&&dataAt(556,1).w>.5){choirMap(hero);return;}
    int layer=outside?0:dataAt(535,1).w>.5?2:1;
    col=textureLod(sTD2DInputs[1],tileUV(p+vec2(float(layer)*1280.,0.)),0.).rgb;
    if(outside){
        pinDrop(chart(vec3(-52.,57.,101.),layer),mod(seals.x,2.),ember);
        pinDrop(chart(vec3(47.,67.,105.),layer),step(1.5,seals.x),mist);
        pinDrop(chart(dataAt(536,0).xyz,layer),seals.y,mist);
        float span=166.4*dataAt(535,1).x;
        ink(gold,box(p-vec2(640.,475.44-span*.5),vec2(1.54,span*.5))*step(1.,span));
    }else if(layer==1){
        vec4 valves=dataAt(523,0);
        pinDrop(chart(vec3(-20.,-5.,17.6),layer),valves.x,ember);
        pinDrop(chart(vec3(19.6,-10.,0.),layer),valves.y,mist);
        pinDrop(chart(vec3(0.,0.,5.8),layer),valves.z,mist);
        pinDrop(chart(vec3(5.8,0.,0.),layer),valves.w,mist);
    }else pinDrop(chart(vec3(2.55,-32.75,-22.),layer),dataAt(523,1).x,mist);
    vec4 loss=dataAt(532,0);
    if(loss.w>.5&&(outside||(layer==2)==(loss.z< -18.&&loss.y< -13.))){
        vec2 d=p-chart(loss.xyz,layer);
        ink(mist,ring(d,12.,1.5)+gem(d,4.2));
    }
    if(outside&&dataAt(538,0).y>.5&&
            (hero.y< -4.||abs(hero.x)>100.||hero.y>219.))return;
    traveller(p-chart(hero.xwy,layer),hero.z);
}

// Etching and type for the first-use installation. The ring represents
// accepted payload bytes only. Starting Unreal is an indeterminate phase.
void passageText(int row,vec2 pos,vec3 color,float opacity){
    vec2 at=vec2(row>=12?3790.:2690.,2118.+33.*float(row%12));
    sprite(pos,at,vec2(row==11?15.:275.,15.),color,opacity);
}
void lancet(vec2 q,float r,float sill,float opacity){
    float y=q.y-sill;
    vec2 arch=vec2(abs(q.x)+.5*r,min(0.,y));
    float dist=abs(length(arch)-1.5*r);
    float pulse=.74+.26*cos(max(0.,y)*.026);
    float weight=1.-smoothstep(0.,.96,dist);
    ink(gold,weight*opacity*pulse*(1.-smoothstep(376.,632.,q.y)));
}
void passageVault(float t){
    vec2 q=vec2(abs(p.x-640.),p.y);
    // A pair of pointed window bays flanks the brass orrery.
    if(q.x>300.){
        q.x-=495.;
        float a=.36+.13*sin(t*.29);
        lancet(q,119.,232.,.31*a);
        lancet(q,112.,232.,.57*a);
        lancet(vec2(abs(q.x)-54.,q.y),49.,289.,.51*a);
        vec2 rose=q-vec2(0.,168.);
        ink(gold,ring(rose,37.,1.)*.58*a);
        ink(gold,ring(rose,42.,1.)*.32*a);
        ink(gold,ring(abs(rose)-vec2(12.,12.),15.,1.)*.51*a);
        ink(gold,gem(rose,5.)*.98*a);
        vec2 base=vec2(abs(q.x)-112.,q.y-232.);
        ink(gold,box(base,vec2(13.,.55))*.84*a);
        ink(gold,gem(base,3.)*a);
    }
}
void opening(vec4 status){
    float t=status.z;
    vec4 reading=dataAt(534,1);
    bool failed=status.y>.5;
    int phase=int(abs(reading.x)+.5);
    bool installing=!failed&&(phase==1||phase==2||phase==4);
    float progress=clamp(reading.y,0.,1.);
    vec2 centre=vec2(640.,223.);
    vec2 u=p-centre;
    float d=length(u);
    float a=atan(u.y,u.x);
    float breath=.92+.051*sin(1.36*t)+.034*cos(2.*t);
    float spokes=.89+.087*cos(a*19.+t*.47)+.042*sin(a*49.-t*.65);
    float grain=fract(52.982*fract(dot(p,vec2(.06711056,.00583715))))-.5;
    col=vec3(.044,.043,.039)+vec3(.111,.084,.052)*exp(-.0027*d)+grain*.013;
    col+=vec3(.53,.38,.168)*exp(-abs(d-52.)*.021)*spokes*breath;
    passageVault(t);
    vec3 tint=failed?ember:gold;
    ink(tint,ring(u,107.,.77)*.27);
    ink(tint,ring(u,95.,1.)*.64);
    ink(tint,ring(u,83.,1.)*.55);
    ink(tint,ring(u,77.,1.)*.31);
    ink(pale,ring(u,52.,2.46));
    ink(dark,edge(d-51.));
    float arc=fract(a/turn+.25);
    float mark=floor(arc*60.+.5);
    float inner=mod(mark,5.)==0.?8.:3.3;
    float graduation=abs(arc*60.-mark)*9.3;
    ink(tint,edge(graduation-.55)*edge(abs(d-94.+inner*.5)-inner*.5)*.86);
    ink(tint,gem(vec2(abs(u.x),abs(u.y)-107.),4.3));
    ink(tint,gem(vec2(abs(u.x)-107.,abs(u.y)),4.3));
    if(installing){
        float theta=turn*progress;
        float fill=1.-smoothstep(progress-.0009,progress+.0009,arc);
        ink(gold,ring(u,101.,2.3)*(.14+.86*fill));
        vec2 hand=u-101.*vec2(sin(theta),-cos(theta));
        ink(pale,gem(hand,3.7));
        col+=vec3(.56,.356,.09)*exp(-.13*length(hand))*breath;
        float pc=progress>=1.?100.:min(99.,floor(progress*100.));
        float unit=pc<10.?0.:pc<100.?1.:2.;
        number(centre+vec2(unit*7.-10.,0.),pc,pale);
        passageText(11,centre+vec2(9.+unit*7.,1.),gold,1.);
    }else{
        // Warm boots and the renderer hand-off have no measurable byte count.
        for(int j=0;j<7;j++){
            float angle=float(j)*turn/7.+(failed?0.:.33*t);
            vec2 v=u-101.*vec2(sin(angle),cos(angle));
            ink(pale,edge(length(v)-1.7));
        }
        if(!failed&&phase==3&&reading.z>=12.){
            float elapsed=min(999.,floor(reading.z));
            float shift=elapsed<100.?0.:7.;
            number(centre+vec2(shift-4.,0.),elapsed,pale);
            sprite(centre+vec2(shift+15.,0.),vec2(2800.,2481.),vec2(14.,15.),gold,1.);
        }else icon(0,centre,tint,.94*breath);
    }
    crest(failed?1:0,vec2(640.,397.),1.);
    if(failed){
        if(phase==0)word(3,16,vec2(640.,516.),ember,1.);
        else passageText(phase==5?22:11+phase*2,vec2(640.,516.),ember,1.);
        passageText(phase==5?23:12+phase*2,vec2(640.,558.),pale,1.);
        passageText(21,vec2(640.,650.),gold,1.);
    }else{
        passageText(phase==4?0:phase,vec2(640.,504.),gold,1.);
        lineFade(vec2(640.,535.),177.,gold,.51);
        ink(gold,gem(p-vec2(640.,535.),2.65));
        float hint=t/7.;
        float k=1.-smoothstep(.934,1.,fract(hint));
        if(hint>=1.)k*=smoothstep(0.,.071,fract(hint));
        passageText(4+int(mod(floor(hint),6.)),vec2(640.,571.),pale,k*.96);
        passageText(10,vec2(640.,653.),gold,.9);
    }
}
void meters(vec4 health,vec4 guard,vec4 bag,vec4 hero,vec4 seals,bool outside){
    if(p.x<416.&&p.y<126.){
        shade(vec2(90.,51.),vec2(354.,69.),.71);
        vec2 u=p-vec2(61.,58.);
        ink(dark,edge(length(u)-27.));
        icon(0,vec2(61.,58.),gold,1.);
        float span=219.+19.*bag.z;
        bar(vec2(90.+span*.5,46.),span,10.,health.x,mix(vec3(.766,.157,.137),ember,.43*health.z));
        bar(vec2(90.+span*.386,65.),span*.772,5.,health.y,mix(vec3(.47,.657,.406),ember,step(.08,dataAt(522,2).w)));
        if(guard.y>.5||guard.z>.0)word(3,10,vec2(120.,91.),guard.z>.0?mist:gold,.94);
    }
    if(p.y>610.&&p.x<285.){
        shade(vec2(116.,664.),vec2(159.,59.),.77);
        icon(1,vec2(54.,660.),bag.x>.5?mist:gold,.97);
        number(vec2(86.,660.),bag.x,pale);
        ink(gold,box(p-vec2(112.,660.),vec2(.55,13.))*.64);
        icon(2,vec2(144.,660.),ember,1.);
        number(vec2(186.,660.),bag.y,pale);
        for(int i=0;i<3;i++){
            vec2 d=p-vec2(46.+float(i)*10.,688.);
            ink(gold,gem(d,2.99));
            if(float(i)>=bag.z)ink(dark,gem(d,1.94));
        }
    }
    if(p.x>1014.&&p.y>602.){
        shade(vec2(1177.,660.),vec2(150.,54.),.7);
        if(outside){
            float distance=dataAt(531,0).y;
            number(vec2(1199.,661.),distance,pale);
            word(3,3,vec2(1224.,661.),gold,1.);
            icon(3,vec2(1078.,661.),mod(seals.x,2.)>.5?ember:gold,.97);
            icon(3,vec2(1120.,661.),seals.x>1.5?mist:gold,.97);
            pinDrop(vec2(1078.,661.),mod(seals.x,2.),ember);
            pinDrop(vec2(1120.,661.),step(1.5,seals.x),mist);
        }else{
            word(3,12,vec2(1189.,661.),pale,.93);
            vec4 valves=dataAt(523,0);
            pinDrop(vec2(1090.,661.),valves.x,ember);
            pinDrop(vec2(1114.,661.),valves.y,mist);
        }
    }
    compass(hero,seals,outside);
}
void combat(vec4 hero,vec4 guard,bool outside,bool duel){
    vec3 foot=hero.xwy;
    int lock=int(guard.x+.5)-1;
    for(int i=0;i<7;++i){
        vec4 e=dataAt(524+i,0);
        vec4 move=dataAt(524+i,2);
        if(move.x<.5||distance(e.xyz,foot)>13.2||abs(e.y-foot.y)>3.2)continue;
        if(i!=lock&&move.y<.5)continue;
        vec3 head=projectAt(e.xyz+vec3(0.,2.25*move.z,0.));
        if(head.z<.15)continue;
        vec4 act=dataAt(524+i,1);
        if(i==lock){
            vec3 mark=projectAt(e.xyz+vec3(.0,1.27*move.z,.0));
            vec2 d=p-mark.xy;
            float r=length(d);
            if(r<29.){
                ink(dark,edge(r-5.)*.66);
                ink(pale,edge(r-3.)+.76*ring(d,8.,1.05));
                ink((act.z>.5&&act.y>.63)?ember:pale,ring(d,11.,1.3)*edge(abs(d.x)-5.));
            }
        }
        if(i!=4||!duel){
            vec2 xy=vec2(head.x,max(head.y,87.));
            bar(xy,92.,3.5,e.w,mix(vec3(.85,.202,.117),pale,act.x*.66));
        }
    }
    if(duel&&p.y>510.){
        vec4 e=dataAt(528,0);
        shade(vec2(640.,621.),vec2(552.,83.),.67);
        vec4 vow=dataAt(557,0);
        int phase=int(vow.x+.5);
        bool awakened=vow.y>.5&&phase>0;
        int title=awakened?68+phase:outside?(dataAt(539,0).z>.5?39:8):9;
        if(awakened){
            float pulse=clamp(vow.w*.42,.0,1.);
            ink(gold,gem((p-vec2(461.,600.))*vec2(1.,.58),5.+pulse));
            ink(gold,gem((p-vec2(819.,600.))*vec2(1.,.58),5.+pulse));
        }
        word(awakened?1:3,title,vec2(640.,600.),awakened?gold:pale,1.);
        if(vow.z>.5) {
            vec4 timing=dataAt(557,1);
            vec2 centre=vec2(640.,554.);
            vec2 offset=p-centre;
            float radius=mix(35.,12.,smoothstep(.0,.89,timing.x));
            vec3 hue=timing.y>.5?pale:gold;
            ink(dark,edge(length(offset)-18.)*.69+ring(offset,radius,2.25)*.51);
            ink(hue,ring(offset,12.,1.07)*.81);
            ink(hue,ring(offset,radius,1.39));
            ink(hue,gem(offset*vec2(1.,.57),4.22+timing.y*1.28));
        }
        bar(vec2(640.,628.),662.,8.,e.w,vec3(.673,.118,.079));
        float breaking=dataAt(523,2).y;
        if(breaking>.02)bar(vec2(640.,641.),201.,2.,breaking,gold);
    }
}
void guidance(vec4 hero){
    vec4 echo=dataAt(538,2);
    float left=max(echo.x,echo.y);
    if(left>.01){
        vec2 centre=vec2(640.,180.);
        shade(centre,vec2(171.,36.),.9);
        word(3,echo.x>.0?42:43,centre-vec2(18.,4.),gold,1.);
        number(centre+vec2(53.,-4.),ceil(left),pale);
        bar(centre+vec2(0.,14.),158.,3.,left/17.,gold);
        vec4 bell=dataAt(553,0);
        vec3 target=projectAt(bell.xyz+vec3(0.,3.14,0.));
        vec2 d=p-target.xy;
        if(target.z>1.2&&target.y>78.&&target.y<550.){
            ink(dark,gem(d,8.7));ink(gold,gem(d,7.12));ink(dark,gem(d,4.28));
        }else{
            vec2 delta=bell.xz-hero.xy;
            float x=mod(atan(delta.x,delta.y)-hero.z+turn*.5,turn)-turn*.5;
            d=p-vec2(640.+95.*sign(x),176.);
            d.x*=sign(x);
            ink(pale,edge(abs(d.y)-5.75+.68*d.x)*edge(abs(d.x)-5.4));
        }
    }
    if(int(dataAt(532,1).w+.5)==326){
        int aligned=int(dataAt(538,1).z+.5);
        vec2 centre=vec2(640.,479.);
        shade(centre,vec2(228.,56.),.87);
        for(int j=0;j<2;j++){
            vec2 goal=(j==0?dataAt(553,1):dataAt(539,2)).xz-hero.xy;
            float a=mod(atan(goal.x,goal.y)-hero.z+turn*.5,turn)-turn*.5;
            vec2 loc=centre+vec2(float(2*j-1)*87.,0.);
            bool done=(aligned&(1<<j))!=0;
            bool ready=abs(a)<.211;
            vec3 color=done?mist:ready?gold:pale;
            word(3,j==0?62:65,loc-vec2(0.,17.),color,1.);
            if(done)word(3,44,loc+vec2(0.,16.),mist,.87);
            else if(ready)word(3,45,loc+vec2(0.,16.),gold,1.);
            else{
                vec2 v=p-loc-vec2(0.,17.);
                ink(gold,box(v,vec2(48.,.43)));
                ink(pale,box(v,vec2(.72,6.2)));
                ink(gold,gem(v-vec2(clamp(a*39.,-51.,51.),0.),4.3));
            }
        }
    }
}
void captions(vec4 info,vec4 hero,vec4 state,vec4 extra,bool duel){
    bool outside=state.z>.5;
    int region=int(info.y+.5);
    int prompt=int(info.z+.5);
    int notice=int(info.w+.5);
    float age=extra.y;
    vec4 motion=dataAt(535,0);
    int cue=int(motion.x+.5);
    if(prompt==24&&!outside)prompt=49;
    if(notice!=0){
        float k=smoothstep(0.,.19,motion.y);
        shade(vec2(640.,116.),vec2(334.,40.),.88*k);
        word(1,notice,vec2(640.,115.),pale,k);
        lineFade(vec2(640.,136.),238.,gold,k*.73);
    }else if(outside&&dataAt(556,0).w>.0&&!duel){
        float t=dataAt(556,0).w;
        label(vec2(640.,128.),39,pale,smoothstep(.0,.86,t)*(1.-smoothstep(2.56,3.48,t)));
    }else if(age<3.6&&!duel&&state.w<.05&&dataAt(520,1).x<.5){
        float k=smoothstep(.25,.91,age)*(1.-smoothstep(2.58,3.6,age));
        if(info.x<4.&&outside){
            shade(vec2(640.,177.),vec2(454.,108.),k*.65);
            crest(0,vec2(640.,158.),k);
        }else label(vec2(640.,128.),region,pale,k);
    }
    if(state.w>0.){
        shade(vec2(640.,599.),vec2(512.,128.),.971);
        lineFade(vec2(640.,554.),294.,gold,.63);
        word(3,outside?18:19,vec2(640.,536.),gold,.92);
        word(3,outside?20:22,vec2(640.,583.),pale,1.);
        word(3,outside?21:23,vec2(640.,614.),pale,1.);
        word(3,24,vec2(640.,661.),gold,.91);
        return;
    }
    if(prompt>0&&!duel){
        bool locked=prompt==6||prompt==10||prompt==11||prompt==22||prompt==28||
                    prompt==30||prompt==32||prompt==35||prompt==47||prompt==48||prompt==63;
        shade(vec2(640.,601.),vec2(350.,43.),.94);
        lineFade(vec2(640.,577.),302.,gold,.52);
        lineFade(vec2(640.,625.),302.,gold,.52);
        if(!locked){
            word(3,13,vec2(489.,601.),gold,1.);
            ink(gold,box(p-vec2(540.,601.),vec2(.58,9.)));
        }
        word(0,prompt,vec2(locked?640.:680.,601.),locked?gold:pale,1.);
    }
    if(cue>0){
        vec2 centre=vec2(640.,duel?678.:659.);
        shade(centre,vec2(320.,37.),.9);
        word(2,cue,centre,cue==6||cue==7||cue==8||cue==16||cue==17?ember:pale,.98);
        if(cue==68){
            float window=clamp((.885-dataAt(557,1).x)/.425,0.,1.);
            bar(centre+vec2(0.,19.),193.,1.8,window,pale);
        }
        if(cue==54)bar(centre+vec2(0.,22.),144.,1.3,clamp(dataAt(556,0).z/3.72,0.,1.),mist);
        if(cue==15)bar(centre+vec2(0.,22.),144.,1.3,clamp(dataAt(522,0).w/2.11,0.,1.),mist);
    }
}
void portraitView(vec4 shot){
    col=texture(sTD2DInputs[2],vUV.st).rgb;
    if(shot.y<.5)return;
    float kind=round(shot.x);
    shade(vec2(640.,42.),vec2(145.,39.),.84);
    sprite(vec2(640.,40.),vec2(3250.,2100.+40.*kind),vec2(106.,17.),pale,1.);
    lineFade(vec2(640.,60.),101.,gold,.8);
    ink(gold,gem(p-vec2(640.,60.),3.7));
    float wash=smoothstep(622.,689.,p.y);
    ink(dark,.9*wash);
    lineFade(vec2(640.,657.),612.,gold,.63);
    sprite(vec2(212.,685.),vec2(3250.,2280.),vec2(222.,16.),gold,1.);
    float row=(kind>2.5?2.:1.)+(dataAt(555,0).w>.5?3.:0.);
    sprite(vec2(613.,685.),vec2(3250.,2280.+40.*row),vec2(224.,16.),pale,1.);
    sprite(vec2(1055.,685.),vec2(3250.,2400.),vec2(224.,16.),pale,1.);
}
void main(){
    p=vec2(vUV.s,1.-vUV.t)*vec2(1280.,720.);
    vec4 status=dataAt(534,0);
    vec4 state=dataAt(522,1);
    vec4 seals=dataAt(522,0);
    vec4 extra=dataAt(522,2);
    vec4 hero=dataAt(521,2);
    bool outside=state.z>.5;
    if(status.x<.5)opening(status);
    else if(dataAt(537,2).x>.5)portraitView(dataAt(537,2));
    else if(state.x>.5)mapView(hero,seals,outside);
    else{
        vec4 health=dataAt(520,0);
        vec4 guard=dataAt(520,1);
        vec4 bag=dataAt(520,2);
        vec4 info=dataAt(521,0);
        vec4 opponent=dataAt(528,0);
        bool duel=opponent.w>0.&&abs(opponent.y-hero.w)<2.83&&distance(hero.xy,opponent.xz)<10.8&&
                  (outside||(hero.w< -31.7&&dataAt(523,1).x>.5));
        col=texture(sTD2DInputs[2],vUV.st).rgb;
        vec2 d=(p-vec2(640.,360.))/vec2(752.,469.);
        float rim=smoothstep(.46,1.42,dot(d,d));
        col*=1.-rim*.17;
        ink(vec3(.57,.026,.006),rim*(health.z*.75+.155*(1.-smoothstep(.10,.3,health.x))));
        col+=vec3(.053,.224,.16)*rim*bag.w;
        if(state.y>.5||health.w<.5){
            ink(dark,.6);
            if(state.y>.5){
                crest(3,vec2(640.,309.),1.);
                word(3,28,vec2(640.,443.),pale,1.);
                word(3,26,vec2(640.,608.),gold,1.);
            }else crest(2,vec2(640.,333.),1.);
        }else{
            combat(hero,guard,outside,duel);
            meters(health,guard,bag,hero,seals,outside);
            captions(info,hero,state,extra,duel);
            if(outside&&dataAt(538,0).y>.5)guidance(hero);
        }
        col*=smoothstep(.0,.43,status.w)*(1.-.84*smoothstep(.0,1.,extra.z));
    }
    vec4 warning=dataAt(537,1);
    if(warning.x>0.){
        shade(vec2(640.,342.),vec2(354.,59.),.99);
        word(3,40,vec2(640.,329.),ember,1.);
        bar(vec2(640.,358.),298.,5.,warning.x,ember);
    }else if(warning.y>.5){
        shade(vec2(1110.,59.),vec2(186.,44.),.81);
        word(3,41,vec2(1110.,59.),ember,1.);
    }
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

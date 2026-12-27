// Sump HUD, 1280 x 720, origin top left. Atlas layout: tools/sump_type.py.
vec4 dataAt(int row,int col);
const vec3 shInk = vec3(.042,.052,.059);
const vec3 shWhite = vec3(.963,.966,.94);
const vec3 shAmber = vec3(1.,.776,.148);
const vec3 shOrange = vec3(1.,.43,.11);

float shMask(vec2 a){
    vec2 uv = a/vec2(2048.,2048.);
    return texture(sTD2DInputs[1],vec2(uv.x,1.-uv.y)).r;
}
float shType(vec2 q,vec2 center,vec2 ext){
    if(any(greaterThan(abs(q),ext)))return 0.;
    return shMask(center+q);
}
float shAA(float d){
    return 1.-smoothstep(-.7,.7,d);
}
float shBox(vec2 q,vec2 ext){
    vec2 d=abs(q)-ext;
    return shAA(max(d.x,d.y));
}
float shPlate(vec2 q,vec2 ext){
    vec2 d=abs(q)-ext;
    return shAA(max(max(d.x,d.y),d.x+d.y+6.));
}
vec3 shValve(vec3 c,vec2 q,float opened){
    float d=length(q);
    vec3 signal=mix(shOrange,shAmber,opened);
    c=mix(c,shInk,shAA(d-13.));
    c=mix(c,signal,shAA(abs(d-10.)-1.7));
    return mix(c,signal,opened*shAA(d-5.5));
}
vec3 shGate(vec3 c,vec2 q,float opened){
    c=mix(c,shInk,shPlate(q,vec2(11.)));
    if(opened>.5){
        float tick=max(abs(q.x+q.y-2.)-2.,max(abs(q.x-3.)-5.,abs(q.y+1.)-5.));
        float tail=max(abs(q.x-q.y+6.)-2.,max(abs(q.x+4.)-3.,abs(q.y-2.)-3.));
        return mix(c,shAmber,shAA(min(tick,tail)));
    }
    return mix(c,shOrange,shAA(max(abs(abs(q.x)-abs(q.y))-2.,max(abs(q.x),abs(q.y))-7.)));
}
vec3 shArrow(vec3 c,vec2 q,float yaw,float t){
    float a=cos(yaw),b=sin(yaw);
    vec2 h=vec2(a*q.x+b*q.y,-b*q.x+a*q.y);
    float radius=length(h);
    float arrow=max(abs(h.x)*2.-h.y-14.,h.y-.55*abs(h.x)-5.);
    float ring=shAA(abs(radius-18.-1.5*sin(t*3.))-.92);
    c=mix(c,shInk,.72*shAA(radius-15.));
    c=mix(c,shAmber,.72*ring);
    return mix(c,shAmber,shAA(arrow*.52));
}

vec3 shReadout(vec3 c,vec2 p,vec2 counts){
    vec2 q=p-vec2(1111.,55.);
    if(abs(q.x)>144.||abs(q.y)>28.)return c;
    c=mix(c,shInk,.93*shPlate(q,vec2(142.,25.)));
    c=mix(c,shWhite,.34*shBox(q,vec2(.65,12.)));
    for(int i=0;i<2;++i){
        float n=float(i);
        vec2 d=q-vec2(142.*n-71.,0.);
        float title=shType(d+vec2(36.,0.),vec2(1410.+90.*n,620.),vec2(24.,18.));
        float val=shType(d-vec2(26.,0.),vec2(1780.+110.*n,420.+40.*counts[i]),vec2(42.,18.));
        c=mix(c,shWhite,title);
        c=mix(c,i==0?shAmber:shWhite,val);
    }
    return c;
}

vec3 shPlan(vec3 c,vec2 p,float t,float level,vec4 player,vec4 locks){
    // Matching north-up panels. The exit lift continues beneath deck three.
    c=mix(c,shInk,.96);
    float center=244.+396.*level;
    c+=vec3(.025,.024,.015)*shBox(p-vec2(center,340.),vec2(187.,221.));
    c=mix(c,shAmber,shBox(p-vec2(center,115.),vec2(166.,1.8)));
    vec3 tint=shWhite;
    if(p.y>120.&&p.y<168.&&abs(p.x-center)<180.)tint=shAmber;
    if(p.y<100.&&p.x<147.)tint=shAmber;
    if(p.y>650.)tint=shAmber;
    c=mix(c,tint,shMask(p));
    c=shValve(c,p-vec2(490.,220.),locks.x);
    c=shValve(c,p-vec2(1171.,340.),locks.y);
    c=shGate(c,p-vec2(244.,280.),locks.z);
    c=shGate(c,p-vec2(312.,340.),locks.w);
    c=shValve(c,p-vec2(295.,609.),0.);
    c=shValve(c,p-vec2(473.,609.),1.);
    c=shGate(c,p-vec2(645.,609.),0.);
    c=shGate(c,p-vec2(824.,609.),1.);
    c=shArrow(c,p-vec2(96.,609.),.46,0.);
    vec4 supply=dataAt(39,1);
    for(int i=0;i<3;++i){
        if((i==0 && supply.y>.5)||(i==1 && supply.z>.5))continue;
        vec2 q=p-(i==0?vec2(542.5,250.):i==1?vec2(1073.5,287.5):vec2(126.,675.));
        c=mix(c,shInk,shBox(q,vec2(9.,10.)));
        c=mix(c,vec3(.35,.94,.74),max(shBox(q-vec2(0.,2.),vec2(5.,5.)),shBox(q+vec2(0.,5.),vec2(3.,3.))));
    }
    vec2 position=vec2(center,340.)+vec2(7.5,-7.5)*player.xy;
    return shArrow(c,p-position,player.z,t);
}

vec3 torchPrompt(vec3 c, vec2 p, vec4 fire, bool compact){
    bool lit=fire.x>.5;
    vec2 q=p-vec2(640.,lit||compact?55.:74.);
    vec2 halfSize=lit?vec2(103.,24.):compact?vec2(206.,24.):vec2(247.,47.);
    if(any(greaterThan(abs(q),halfSize+1.)))return c;
    vec3 before=c;
    c=mix(c,vec3(.055,.074,.091),.96*shPlate(q,halfSize));
    float y=lit||compact?0.:-17.;
    float icon=shType(q-vec2(lit?-68.:-halfSize.x+32.,y),vec2(84.,960.),vec2(18.,20.));
    c=mix(c,shAmber,icon);
    if(lit){
        c=mix(c,shWhite,shType(q-vec2(15.,0.),vec2(360.,979.),vec2(78.,17.)));
        return mix(before,c,smoothstep(0.,.28,fire.z));
    }
    c=mix(c,shWhite,shType(q-vec2(-halfSize.x+157.,y),vec2(360.,936.),vec2(106.,18.)));
    c=mix(c,shAmber,shType(q-vec2(halfSize.x-72.,y),vec2(360.,1020.),vec2(66.,16.)));
    if(compact)return c;
    int stepId=clamp(int(fire.y),0,2);
    for(int i=0;i<3;i++){
        vec2 d=q-vec2(-155.+161.*float(i),18.);
        vec3 ink=i==stepId?shAmber:i<stepId?vec3(.36,.93,.75):vec3(.76,.79,.81);
        c=mix(c,ink,shType(d,vec2(140.+220.*float(i),1060.),vec2(73.,15.)));
        if(i<2){
            vec2 a=d-vec2(82.,0.);
            c=mix(c,vec3(.45,.53,.58),shAA(max(abs(a.y)-5.,abs(a.x+abs(a.y)-2.)-1.)));
        }
    }
    return c;
}

vec3 furnacePlan(vec3 rgb,vec2 p,vec4 player,float t){
    vec3 c=mix(rgb,shInk,.968);
    vec4 state=dataAt(128,0);
    int stepId=player.w> -22.7?0:player.w> -26.6?1:player.w> -31.9?2:3;
    float activeY=178.+108.*float(stepId);
    c=mix(c,shAmber,shBox(p-vec2(702.,activeY+15.),vec2(1.4,36.)));
    vec3 dye=p.x>710.&&abs(p.y-activeY)<20.?shAmber:shWhite;
    c=mix(c,dye,shMask(p+vec2(0.,1280.)));
    c=shGate(c,p-vec2(325.,219.),state.z);
    c=shValve(c,p-vec2(454.,573.),step(2.,state.y));
    c=mix(c,state.z>.5?shAmber:shWhite,shType(p-vec2(368.,624.),
          vec2(1390.,state.z>.5?1830.:1870.),vec2(74.,17.)));
    vec2 hint=p-vec2(376.+player.x*22.,366.-(player.y+30.5)*22.);
    return shArrow(c,hint,player.z,t);
}

vec3 furnaceCues(vec3 c,vec2 p,vec4 h0,vec4 h2,vec4 fire,bool nearby){
    vec4 trip=dataAt(128,0), floorState=dataAt(128,1), place=dataAt(128,2);
    vec4 shock=dataAt(130,0);
    vec4 boss=dataAt(119,0);
    int bits=int(trip.x+.5);
    bool duel=place.x>.5&&h2.w< -31.95&&h2.y< -24.8&&boss.w>0.;
    if(duel&&abs(p.x-640.)<322.&&abs(p.y-543.)<40.){
        vec2 v=p-vec2(640.,544.);
        c=mix(c,shInk,.89*shPlate(v,vec2(318.,36.)));
        c=mix(c,shWhite,shType(v+vec2(249.,2.),vec2(1390.,1750.),vec2(64.,19.)));
        vec2 d=v-vec2(59.,-5.);
        c=mix(c,vec3(.235,.158,.137),shBox(d,vec2(239.,6.)));
        if(d.x<478.*boss.w-239.)
            c=mix(c,boss.w>.5?vec3(.79,.218,.119):shOrange,shBox(d,vec2(239.,5.)));
        d.y-=16.;
        c=mix(c,vec3(.27,.233,.177),shBox(d,vec2(239.,2.2)));
        if(d.x<478.*shock.w-239.)c=mix(c,shAmber,shBox(d,vec2(239.,2.2)));
    }
    if(p.y>123.||abs(p.x-640.)>188.||h0.w>0.||fire.x<.5||fire.z>.15)return c;
    int cue=-1;
    float bar=0.;
    bool critical=false;
    if(duel&&shock.z>=0.&&shock.z<1.22){
        cue=1;
        critical=true;
        bar=1.-min(1.,shock.z/.32);
    }else if(floorState.z>.0&&dataAt(32,2).x<.01){
        cue=0;
        bar=floorState.z/.94;
    }else if(place.x>.5){
        float crack=h2.w> -20.?floorState.x:floorState.y;
        if(crack>=0.&&crack<1.&&(bits&1)!=0){
            cue=2;bar=1.-crack;critical=true;
        }else if(place.y>=0.){
            vec4 vent=dataAt(129,int(place.y));
            if(vent.x>.5){cue=3;critical=true;}
            else if((bits&8)!=0){
                cue=vent.y<1.25?(place.y>.5&&dataAt(129,2).x>.5?4:5):6;
                bar=clamp(vent.y/3.08,.0,1.);
                critical=cue!=6;
            }else if(place.y>.5&&(bits&4)!=0)cue=11;
        }else if(h0.y==14.&&h2.w>-16.6)cue=7;
        else if(h0.y==17.&&trip.z<.5)cue=8;
        else if(h0.y==17.&&boss.w<.01&&trip.w<0.)cue=9;
        else if(duel&&dataAt(119,1).z>.5)cue=10;
    }
    if(cue>=0){
        vec2 q=p-vec2(640.,64.);
        vec3 dye=critical?vec3(1.,.428,.198):cue==6?vec3(.375,.967,.786):shAmber;
        vec2 cell=cue==11?vec2(1390.,1950.):vec2(1753.,1580.+40.*float(cue));
        c=mix(c,shInk,.925*shPlate(q,vec2(166.,24.)));
        c=mix(c,dye,shType(q,cell,vec2(155.,16.)));
        if(bar>.0&&q.x<316.*bar-158.)
            c=mix(c,dye,shBox(q-vec2(0.,20.),vec2(158.,1.5)));
    }
    return c;
}

vec3 sumpHUD(vec3 rgb,vec2 p,vec4 h0,vec4 h1,vec4 h2,vec4 h3){
    float t=h0.x;
    int area=clamp(int(h0.y+.5),0,17);
    int action=clamp(int(h0.z+.5),0,24);
    int notice=clamp(int(h0.w+.5),0,16);
    // Deck elevations are 0, -5 and -10. The final -15 m landing shares
    // the bottom plan. The long east ladder skips the middle deck.
    float level=area<=3?0.:area<=8?1.:2.;
    if(area==3||area==6)level=step(h2.w,-2.5);
    if(area==8)level=1.+step(h2.w,-7.5);
    if(h2.x>14.&&abs(h2.y)<4.)level=2.*step(h2.w,-5.);
    vec2 scores=clamp(floor(h1.xy+.5),vec2(0.),vec2(2.,3.));
    if(h1.z>.5){
        if(area>=14)return furnacePlan(rgb,p,h2,t);
        return shReadout(shPlan(rgb,p,t,level,h2,h3),p,scores);
    }
    vec3 c=shReadout(rgb,p,scores);

    // Zone stencil and deck index.
    if(p.y<83.&&p.x<334.){
        vec2 q=p-vec2(173.,55.);
        float chars=(area==3||area==6)?5.:(area==2||area==12)?4.:
                    (area==5||area==7||area==10)?3.:2.;
        if(area>=14)chars=area==14||area==16?4.:3.;
        float halfWidth=60.+11.5*chars;
        c=mix(c,shInk,.93*shPlate(q+vec2(142.-halfWidth,0.),vec2(halfWidth,25.)));
        c=mix(c,shAmber,shPlate(q+vec2(94.,0.),vec2(48.,25.)));
        float title=shType(q+vec2(112.,0.),vec2(1320.,620.),vec2(24.,18.));
        title+=shType(q+vec2(68.,0.),area>=14?vec2(1972.,1300.):vec2(1980.,420.+40.*level),vec2(19.,18.));
        c=mix(c,shInk,min(1.,title));
        vec2 cell=area>=14?vec2(1374.,1580.+40.*float(area-14)):vec2(1368.,20.+40.*float(area));
        c=mix(c,shWhite,shType(q-vec2(47.,0.),cell,vec2(90.,18.)));
    }
    if(h1.w>.5){
        vec2 q=p-vec2(640.,345.);
        c=mix(c,shInk,.94*shPlate(q,vec2(207.,61.)));
        c=mix(c,shAmber,shBox(q+vec2(0.,59.),vec2(196.,2.)));
        c=mix(c,shWhite,shType(q+vec2(0.,14.),vec2(1560.,688.),vec2(190.,25.)));
        return mix(c,shAmber,shType(q-vec2(0.,29.),vec2(1920.,688.),vec2(75.,18.)));
    }
    vec4 fire=dataAt(31,1),status=dataAt(32,0),combat=dataAt(32,1);
    bool nearby=false;
    vec3 player=dataAt(28,2).xyz;
    for(int i=0;i<5;i++){
        int slot=i==4?119:33+i;
        vec4 enemy=dataAt(slot,0);
        if(enemy.w<=0. || abs(enemy.y-player.y)>2.)continue;
        bool locked=int(combat.x)==i+1;
        float range=length(enemy.xyz-player);
        if(fire.x<.5 && range>2.5)continue;
        if(range<7.)nearby=true;
        vec4 strike=dataAt(slot,1);
        if(!locked && (range>6.5 || dataAt(slot,2).y<.5))continue;
        vec3 chest=toPixels(enemy.xyz+vec3(0.,i==4?1.68:1.22,0.));
        if(chest.z<.24)continue;
        vec2 d=p-chest.xy;
        vec3 signal=strike.z>.5?vec3(1.,.23,.09):shWhite;
        if(locked){
            float r=length(d);
            c=mix(c,shInk,.7*shAA(abs(r-10.)-2.5));
            c=mix(c,signal,shAA(abs(r-10.)-1.));
            c=mix(c,shWhite,shAA(r-2.25));
        }
        if(i==4)continue;
        vec2 q=p-toPixels(enemy.xyz+vec3(0.,2.07,0.)).xy;
        float w=locked?66.:42.;
        c=mix(c,shInk,shBox(q,vec2(w+2.,5.)));
        c=mix(c,vec3(.44,.09,.072),shBox(q,vec2(w,3.)));
        if(q.x<w*(2.*enemy.w-1.))c=mix(c,vec3(.95,.24,.13),shBox(q,vec2(w,3.)));
        if(strike.z>.5)c=mix(c,shAmber,shBox(q+vec2(0.,-7.),vec2(w*strike.y,1.5)));
        if(locked)c=mix(c,signal,shType(q+vec2(0.,19.),vec2(1430.,1005.+40.*i),vec2(38.,14.)));
    }
    vec4 guard=dataAt(39,0);
    if(p.x<300.&&p.y>=125.&&p.y<168.){
        vec2 q=p-vec2(73.,142.);
        c=mix(c,shInk,.86*shPlate(q-vec2(35.,0.),vec2(76.,15.)));
        c=mix(c,shWhite,shType(q,vec2(1710.,805.),vec2(38.,14.)));
        for(int j=0;j<int(dataAt(39,1).x+dataAt(128,2).w);++j){
            vec2 d=q-vec2(44.+float(j)*17.,0.);
            c=mix(c,float(j)<guard.w?vec3(.35,.97,.71):vec3(.21,.25,.24),
                  max(shBox(d-vec2(0.,2.),vec2(5.,5.)),shBox(d+vec2(0.,5.),vec2(3.,3.))));
        }
        if(guard.x>.5||guard.y>.45)
            c=mix(c,shAmber,shType(p-vec2(206.,142.),vec2(1710.,guard.y>.45?845.:885.),vec2(28.,15.)));
    }
    if(p.x<294.&&p.y>85.&&p.y<127.){
        vec2 q=p-vec2(32.,99.);
        c=mix(c,shInk,shBox(q-vec2(120.,0.),vec2(121.,6.)));
        c=mix(c,shInk,shBox(q-vec2(98.,15.),vec2(99.,4.5)));
        if(q.x>=1.&&q.x<239.*status.x)c=mix(c,vec3(.9,.205,.15),shBox(q,vec2(240.,4.)));
        if(q.x>=1.&&q.x<195.*status.y)c=mix(c,combat.y>.0?shOrange:vec3(.29,.824,.58),shBox(q-vec2(0.,15.),vec2(196.,2.7)));
    }
    if(dataAt(32,2).w>.5){
        vec2 q=p-vec2(640.,356.);
        c*=.63;
        c=mix(c,shInk,.86*shPlate(q,vec2(183.,58.)));
        c=mix(c,shOrange,shType(q+vec2(0.,13.),vec2(1430.,885.),vec2(146.,19.)));
        return mix(c,shWhite,shType(q-vec2(0.,25.),vec2(1430.,925.),vec2(130.,15.)));
    }
    bool talking=dataAt(31,2).w>0.;
    if(talking){
        vec2 q=p-vec2(640.,567.);
        c=mix(c,shInk,.93*shPlate(q,vec2(287.,68.)));
        c=mix(c,vec3(.36,.97,.85),shType(q+vec2(0.,39.),vec2(1430.,965.),vec2(100.,16.)));
        c=mix(c,shWhite,shType(q,vec2(515.,1110.),vec2(248.,16.)));
        c=mix(c,shWhite,shType(q-vec2(0.,35.),vec2(515.,1150.),vec2(241.,16.)));
    }
    if(notice>0&&p.y<124.){
        vec2 q=p-vec2(640.,80.);
        c=mix(c,shInk,.95*shPlate(q,vec2(146.,22.)));
        c=mix(c,shAmber,shBox(q+vec2(0.,21.),vec2(138.,1.)));
        vec2 cell=notice>=9?vec2(1774.,1260.+40.*float(notice-9)):vec2(1880.,20.+40.*float(notice));
        c=mix(c,shWhite,shType(q,cell,vec2(143.,18.)));
    }else if((fire.x<.5 || fire.z>0.)&&p.y<124.&&!talking){
        c=torchPrompt(c,p,fire,nearby||combat.x>.5);
    }
    if(action>0&&p.y>550.&&p.y<644.&&!talking){
        vec2 q=p-vec2(640.,599.);
        bool denied=action==6||action==10||action==11||action==22;
        vec3 accent=denied?shOrange:shAmber;
        vec2 key=q+vec2(107.,0.);
        c=mix(c,shInk,.96*shPlate(q,vec2(151.,26.)));
        c=mix(c,accent,shPlate(key,vec2(39.,20.)));
        float icon=denied?1810.:action==14?1710.:1600.;
        c=mix(c,shInk,shType(key,vec2(icon,620.),vec2(38.,18.)));
        vec2 cell=action==16?vec2(1710.,765.):action==15?vec2(1430.,765.):vec2(1610.,20.+40.*float(action));
        if(action>=17)cell=vec2(1416.,1260.+40.*float(action-17));
        c=mix(c,shWhite,shType(q-vec2(42.,0.),cell,vec2(107.,18.)));
    }
    if(abs(p.y-676.)<27.&&abs(p.x-640.)<495.){
        vec2 q=p-vec2(640.,676.);
        bool captured=dataAt(30,1).x>.5;
        float row=captured?(nearby||combat.x>.5?1200.:840.):760.;
        c=mix(c,shInk,.93*shPlate(q,vec2(491.,24.)));
        c=mix(c,shWhite,shType(q,vec2(640.,row),vec2(476.,17.)));
        c=mix(c,shAmber,shType(q,vec2(640.,row+40.),vec2(476.,17.)));
    }
    return furnaceCues(c,p,h0,h2,fire,nearby);
}

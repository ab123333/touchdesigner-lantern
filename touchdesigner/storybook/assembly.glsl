// In bridge mode the five per-page vectors describe the two boards and the hand.
// Coordinates match the top-left origin in PlankPuzzle and the collision surfaces.
void joineryMark(vec2 d,int id,bool school,vec3 dye){
    float v=length(d);
    float glyph=school?abs(d.x)+abs(d.y)+.31*abs(d.x*d.y)-9.:
                id==0?abs(abs(d.x)+abs(d.y)-7.)-1.6:abs(v-6.5)-1.6;
    paint(dye,edgeAA(glyph));
}
void looseBoard(vec2 p,vec2 center,int id,bool school,float angle,float pulse){
    bool held=id==int(uFair.z);
    bool hovering=id==int(uFair.w);
    bool ready=held&&uEvent.z>.5;
    vec2 q=spin(-angle)*(p-center);
    float hw=school?93.:45.;
    if(abs(q.x)>hw+25.||abs(q.y)>56.)return;
    vec3 wood=id==0?vec3(.60,.246,.105):vec3(.075,.379,.336);
    vec3 rim=ready?vec3(.49,1.,.78):hovering||held?butter:cream;
    if(!school){
        // The attic carries real 3D planks while the fingers move them.
        if(hovering||held)paint(rim,rect(q,vec2(50.,23.),5.)-rect(q,vec2(47.,20.),4.));
        if(!held){
            vec2 m=q+vec2(0,34.+3.*pulse);
            paint(dark,edgeAA(max(abs(m.x)+m.y-3.,abs(m.y)-6.)-1.6));
            paint(rim,edgeAA(max(abs(m.x)+m.y-3.,abs(m.y)-6.)));
        }
        return;
    }
    paint(dark,.30*rect(q-vec2(2,held?12.:6.),vec2(hw,13),6.));
    if(hovering||held)paint(rim,rect(q,vec2(hw+5.,18.),6.));
    paint(dark,rect(q,vec2(hw+2.,14.),4.));
    paint(wood*.61,rect(q,vec2(hw,12.),3.));
    paint(wood*(1.+.045*sin(q.y*2.1+.72*sin(q.x*.17))),rect(q+vec2(0,2),vec2(hw,9.5),3.));
    paint(brassColor,rect(q+vec2(0,9),vec2(hw,2.),1.));
    paint(rim,rect(q+vec2(0,10),vec2(hw,1.),1.));
    vec2 bolt=vec2(abs(q.x)-hw+10.,q.y);
    paint(dark,rect(bolt,vec2(6.,12.),2.));
    paint(brassColor,rect(bolt,vec2(4.,11.),2.));
    paint(dark,edgeAA(length(bolt)-3.9));
    paint(cream,edgeAA(length(bolt+vec2(.5,.6))-2.5));
    paint(dark,edgeAA(length(q)-12.));
    joineryMark(q,id,school,butter);
    if(!held){
        vec2 m=q+vec2(0,29.+4.*pulse);
        paint(dark,edgeAA(max(abs(m.x)+m.y-3.,abs(m.y)-6.)-1.6));
        paint(rim,edgeAA(max(abs(m.x)+m.y-3.,abs(m.y)-6.)));
    }
}
// Two independent spring reels suspend each board by its end bolts. Lifting
// the board out of the clips retracts the cords behind the instruction banner.
void hangBoard(vec2 p,vec2 pos,bool school,int i,bool held){
    vec2 rack=school?vec2(532,293):i==0?vec2(388,245):vec2(672,272);
    float amount=smoothstep(3.,87.,length(pos-rack));
    float top=school?123.:0.;
    float bottom=mix(rack.y-10.,top,amount);
    vec2 q=vec2(abs(p.x-rack.x)-(school?83.:35.),p.y-bottom);
    if(abs(q.x)>11.||p.y<top||q.y>9.)return;
    if(q.y<0.){
        paint(dark,edgeAA(abs(q.x)-2.15));
        paint(mix(brassColor,butter,.38+.33*sin(q.y*1.4+q.x)),edgeAA(abs(q.x)-1.02));
    }
    paint(dark,rect(q+vec2(0,7),vec2(5,6),2.));
    paint(brassColor,rect(q+vec2(0,7),vec2(3.5,4.),1.));
    float eye=abs(length(q)-4.);
    paint(dark,edgeAA(eye-2.7));
    paint(held?butter:brassColor,edgeAA(eye-1.25));
}
void workbench(vec2 p,bool school,float pulse){
    int count=school?1:2;
    int held=int(uFair.z);
    int fitted=int(uFair.y);
    for(int i=0;i<count;i++){
        vec2 goal=uEvent.xy+vec2(91.*float(i),0);
        vec2 d=p-goal;
        bool match=held==i && uEvent.z>.5;
        if((fitted & (1<<i))!=0){
            if(uLedger.z>0. && i==int(uLedger.w)){
                for(int k=0;k<6;k++){
                    float a=6.283185*float(k)/6.;
                    vec2 f=d-vec2(cos(a),sin(a))*(61.-76.*uLedger.z);
                    paint(butter,kite(f,12.*uLedger.z));
                }
            }
            continue;
        }
        hangBoard(p,i==0?uValues.xy:uValues.zw,school,i,held==i);
        float hw=school?94.:45.;
        vec3 color=match?vec3(.39,1.,.74):butter;
        paint(dark,.83*rect(d,vec2(hw-1.,16.),4.));
        paint(i==0?cinnabar:jade,.64*rect(d,vec2(hw-3.,13.),4.));
        if(mod(d.x+d.y+uMenu.y*13.,14.)<8.||match){
            float rim=rect(d,vec2(hw-1.,16.),4.)-rect(d,vec2(hw-4.,13.),4.);
            paint(color,rim);
        }
        joineryMark(d,i,school,cream);
        if(match){
            c+=vec3(.16,.40,.20)*exp(-dot(d,d)*.00043);
            stamp(d-vec2(0,32.),9.,color);
        }
        if(held==i || (held<0&&i==(fitted==1?1:0))){
            vec2 origin=i==0?uValues.xy:uValues.zw;
            for(int j=1;j<12;j++){
                float z=(float(j)+fract(uMenu.y*1.7))/12.;
                vec2 q=p-mix(origin,goal,z);
                q.y+=sin(z*3.14159)*36.;
                if(z<.1||z>.88||length(origin-goal)<80.)continue;
                paint(dark,edgeAA(length(q)-3.3)*.70);
                paint(color,edgeAA(length(q)-2.1));
            }
        }
    }
    for(int j=0;j<count;j++){
        int i=count==2&&held==0?1-j:j;
        if((fitted & (1<<i))!=0)continue;
        looseBoard(p,i==0?uValues.xy:uValues.zw,i,school,uLedger[i],pulse);
    }
    if(uHand.z>.5){
        vec2 d=p-uHand.xy;
        float gap=uHand.z==2.?5.:17.;
        for(int k=-1;k<=1;k+=2){
            vec2 q=d-vec2(gap*k,-2.*k);
            float ring=abs(length(q)-10.);
            paint(dark,edgeAA(ring-3.5));
            paint(k==1?vec3(.52,1.,.91):butter,edgeAA(ring-1.9));
        }
        paint(cream,edgeAA(length(d)-2.3));
    }
    smallTag(p-vec2(645.,678.),uHand.w>.5?65:64,134.);
}

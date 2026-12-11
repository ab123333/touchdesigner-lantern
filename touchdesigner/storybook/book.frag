// Pop-up greeting card. Inputs: knight, three sprite atlases, crescent.
uniform vec4 uPieces; // two draggable paper charms, world X and height above page
uniform vec4 uGrip; // visible, pinched, hovered ID, held ID
uniform vec4 uBook;   // page, destination page, turn phase, seconds
uniform vec4 uAction; // gesture charge, objective bit mask, flash, exit open
uniform vec4 uStage;  // bridge extension, selected upper bell, end, live pose
uniform vec4 uCast;  // Knight foot x/y, page landing progress, reserved
uniform vec4 uBlade; // Crescent world position (xy) and active flag
uniform vec4 uWay; // time since unlock, last lamp, nearby lamp, next x
out vec4 fragColor;

const vec2 resolution = vec2(1280.,720.);
const float PI = 3.14159265;
const vec3 ink = vec3(.13,.18,.20);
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

void lantern(inout vec3 color,vec2 pixel,float x,float charge,float lit,float clock){
    vec2 p=pixel-world(x,1.12);
    if(abs(p.x)>53.||p.y< -78.||p.y>55.)return;
    // The cord and bracket have a visible cut edge. A folded foot stands on the stage.
    float pole=lineDist(p,vec2(27,-69),vec2(25,38))-2.6;
    float arm=lineDist(p,vec2(26,38),vec2(-7,38))-2.6;
    float brace=lineDist(p,vec2(25,21),vec2(9,37))-1.7;
    float structure=min(min(pole,arm),brace);
    paint(color,ink,structure-1.);
    paint(color,vec3(.52,.35,.22),structure+.4);
    paint(color,stock,lineDist(p,vec2(24,-67),vec2(23,34))-.55);
    paint(color,vec3(.34,.25,.21),lineDist(p,vec2(-8,37),vec2(-1,20))-.75);
    float wave=sin(clock*1.6+x)*.025 + sin(clock*5.)*.028*charge;
    p=rotateBy(wave)*(p-vec2(0,19))+vec2(0,19);
    float warmth=clamp(.78*charge+.98*lit,0.,1.);
    // Octagonal sides and pleated ribs of a real paper lantern.
    float shade=boxDist(p-vec2(2,-3),vec2(12,16));
    color=mix(color,ink,.34*cover(shade));
    float shell=max(max(abs(p.x)-14.,abs(p.y)-16.),abs(p.x)*.71+abs(p.y)*.62-16.);
    paint(color,ink,shell-1.6);
    vec3 paper=mix(vec3(.71,.34,.20),vec3(1.,.81,.39),warmth);
    paper*=.90+.10*cos(p.x*.22);
    paint(color,paper,shell);
    if(shell<0.){
        color=mix(color,vec3(1.,.95,.67),.65*warmth*exp(-dot(p,p)/112.));
        float ribs=min(abs(abs(p.x)-7.)-.5,abs(abs(p.y)-9.)-.36);
        color=mix(color,vec3(.58,.30,.16),cover(ribs)*.56);
        float emblem=abs(abs(p.x)+abs(p.y)-5.3)-.8;
        paint(color,mix(stock,vec3(1.,1.,.78),warmth),emblem);
    }
    for(int k=0;k<2;k++){
        float y=(float(k)*2.-1.)*16.7;
        paint(color,ink,boxDist(p-vec2(0,y),vec2(8.8,1.6)));
    }
    paint(color,gold,lineDist(p,vec2(0,-18.),vec2(0,-25.))-.8);
    paint(color,vec3(.72,.30,.19),max(abs(p.x)-2.,abs(p.y+27.)-3.6));
    if(charge>.22&&lit<.5){
        vec2 ray=abs(p-vec2(0.,1.));
        float mark=lineDist(ray,vec2(17.5,7.),vec2(18.,7.)+vec2(6.,3.)*charge)-.85;
        paint(color,mix(gold,stock,charge),mark);
    }
    if(lit>.5){
        float spark=abs(p.x-17.)+abs(p.y-18.)*.65-(1.7+.85*sin(clock*3.+x));
        paint(color,stock,spark);
    }
}

void tideBridge(inout vec3 color,vec2 pixel,float extension,float clock){
    vec2 p=pixel-world(0.,0.);
    if(abs(p.x)>107.||p.y< -74.||p.y>25.)return;
    // The paper fan on each bank unfurls towards the rushing centre seam.
    float lengthNow=5.+86.*extension;
    float fromBank=93.-abs(p.x);
    float fold=sin(PI*clamp(fromBank/max(lengthNow,.1),0.,1.));
    float surface=fold*9.*(1.-extension);
    float span=max(-fromBank,fromBank-lengthNow);
    float flap=max(span,max(p.y-surface,surface-p.y-6.5));
    color=mix(color,vec3(.12,.28,.32),cover(max(span,abs(p.y-surface+7.)-3.))*.65);
    vec3 tone=mix(vec3(.67,.61,.40),vec3(.91,.80,.53),step(.48,fract(fromBank/17.)));
    paint(color,ink,flap-1.3); paint(color,tone,flap);
    paint(color,stock,max(span,abs(p.y-surface+.7)-.6));
    if(abs(p.x)<87.&&p.y< -13.&&p.y> -48.){
        float wave=sin(p.x*.10+clock*2.+floor(p.y/10.)*1.5)*1.6;
        float w=abs(mod(p.y+wave+clock*2.2,11.)-5.5)-.65;
        float dots=smoothstep(.4,.9,sin(p.x*.09-clock*1.7));
        color=mix(color,vec3(.72,.84,.74),cover(w)*dots*.56);
    }
    if(extension>.68&&abs(p.x)<43.){
        vec2 q=vec2(mod(p.x+400.,20.)-9.,p.y-8.);
        float arrow=min(lineDist(q,vec2(-2.,3.),vec2(2.,0.)),lineDist(q,vec2(2.,0.),vec2(-2.,-3.)))-1.;
        color=mix(color,stock,cover(arrow)*(.60+.25*sin(clock*3.-p.x*.05))*smoothstep(.69,.96,extension));
    }
}

void festivalBell(inout vec3 color,vec2 pixel,int idx,float selected,float hit,float flash,float clock){
    float y=idx==0?1.:2.45;
    vec2 p=pixel-world(2.3,y);
    if(abs(p.x)>53.||p.y< -33.||p.y>48.)return;
    paint(color,vec3(.42,.22,.23),lineDist(p,vec2(38,34),vec2(-5,34))-2.);
    paint(color,stock,lineDist(p,vec2(32,35),vec2(-5,35))-.65);
    paint(color,ink,lineDist(p,vec2(0,33),vec2(0,19))-.95);
    p=rotateBy(sin(clock*2.+float(idx))*.024 + sin(clock*26.)*(hit*flash)*.31)*(p-vec2(0,18))+vec2(0,18);
    float body=max(abs(p.x)-(10.-p.y*.25),max(p.y-13.,-p.y-8.));
    float shoulder=length(p-vec2(0,11.))-7.3;
    float bell=min(body,shoulder);
    color=mix(color,ink,cover(bell-3.)*.42);
    paint(color,ink,bell-1.3);
    vec3 metal=mix(vec3(.65,.39,.19),vec3(.99,.76,.36),.25+.75*max(hit,selected*.70));
    metal*=.88+.14*cos((p.x+2.)*.17);
    paint(color,metal,bell);
    paint(color,stock,max(abs(p.x)-7.,abs(p.y-3.)-.7));
    paint(color,ink,boxDist(p+vec2(0,9.),vec2(14.8,1.8)));
    paint(color,gold,boxDist(p+vec2(0,8.3),vec2(14.4,.8)));
    paint(color,ink,length(p+vec2(0,13.))-3.);
    paint(color,vec3(.78,.32,.22),lineDist(p,vec2(0,-15.),vec2(2,-21.))-.9);
    if(selected>.5||hit>.5){
        float a=ring(p,21.+2.*sin(clock*2.+float(idx)),.8);
        float side=max(11.-abs(p.x),abs(p.y)-10.);
        paint(color,mix(stock,gold,hit),max(a,side));
    }
}

void leafDoor(inout vec3 color,vec2 pixel,float opened,float clock,int page){
    // A standing die-cut arch with consecutive chevron lamps.
    vec2 p=pixel-world(6.75,0.);
    if(abs(p.x)>37.||p.y< -8.||p.y>92.)return;
    float alpha=opened>.5?1.:.73;
    vec2 q=p-vec2(0,47.);
    float outer=max(abs(p.x)-23.,-p.y);
    outer=max(outer,q.y>0.?length(vec2(q.x,q.y*.78))-23.:-1e3);
    float inner=max(abs(p.x)-16.,-p.y-2.);
    inner=max(inner,q.y>0.?length(vec2(q.x,q.y*.78))-16.:-1e3);
    float frame=max(outer,-inner);
    float frameAge=uWay.x - clamp(p.y/71.,0.,1.)*.53;
    float frameGlow=opened * smoothstep(0.,.23,frameAge);
    vec3 edge=mix(vec3(.48,.43,.33),gold,frameGlow);
    color=mix(color,ink,cover(frame-1.6)*alpha);
    color=mix(color,edge,cover(frame)*alpha);
    if(opened>.5){
        float glow=exp(-pow(p.x/16.,2.)-pow((p.y-28.)/36.,2.));
        color=mix(color,vec3(.99,.78,.43),glow*.46*smoothstep(0.,.36,uWay.x));
        for(int i=0;i<2;i++){
            vec2 arrow=p-vec2(float(i)*8.-5.,30.);
            float d=min(lineDist(arrow,vec2(-2.,5.),vec2(2.,0.)),lineDist(arrow,vec2(2.,0.),vec2(-2.,-5.)))-1.6;
            float beat=uWay.x<.31 ? -1. : mod(uWay.x-.31,1.65)-.30*float(i);
            float flash=smoothstep(0.,.13,beat)*(1.-smoothstep(.24,.52,beat));
            paint(color,mix(vec3(.46,.30,.18),stock,flash),d);
        }
    }
}

// Each fragment casts an orthographic-oblique projective ray through two actual
// leaves and all attached cutouts. The spine is the z-axis; y is height off paper.
vec3 rayO,rayD,bestColor;
float bestDepth;
vec2 pixelUV;
float clockS,nearView;
const float frontZ=-3.57, backZ=6.85, bookWidth=8.84;
const vec3 ivory=vec3(.936,.854,.687);
const vec3 forest=vec3(.104,.204,.192);

vec3 leaf(vec3 p,float angle){
    float a=cos(angle),b=sin(angle);
    return vec3(p.x*a-p.y*b,p.x*b+p.y*a,p.z);
}
vec3 cardUp(float yaw,float direction,float opening){
    float bend=opening*.5*PI;
    return vec3(-sin(yaw)*direction*cos(bend),sin(bend),cos(yaw)*direction*cos(bend));
}
bool hitRect(vec3 root,vec3 across,vec3 up,out vec2 coord,out float distanceZ){
    vec3 normal=cross(across,up);
    float denominator=dot(normal,rayD);
    if(abs(denominator)<.00005)return false;
    distanceZ=dot(root-rayO,normal)/denominator;
    if(distanceZ>bestDepth+.022)return false;
    vec3 loc=rayO+rayD*distanceZ-root;
    float aa=dot(across,across),bb=dot(up,up),ab=dot(across,up);
    float va=dot(loc,across),vb=dot(loc,up);
    coord=vec2(va*bb-vb*ab,vb*aa-va*ab)/max(.0000001,aa*bb-ab*ab);
    return all(greaterThanEqual(coord,vec2(0)))&&all(lessThanEqual(coord,vec2(1)));
}
void put(vec3 color,float z,float bias){
    if(z+bias<bestDepth){
        bestDepth=z+bias;
        bestColor=color;
    }
}
vec4 sprite(int chapter,int tile,vec2 pos){
    // Top-down layout, four 320px cells per row, each containing a 304px die-cut.
    vec2 px=vec2(float(tile%4)*320.+8.5+303.*pos.x,
                 float(tile/4)*320.+8.5+303.*(1.-pos.y));
    vec2 st=vec2(px.x,1280.-px.y)/1280.;
    if(chapter==0)return texture(sTD2DInputs[1],st);
    if(chapter==1)return texture(sTD2DInputs[2],st);
    return texture(sTD2DInputs[3],st);
}
vec3 edgeInk(int chapter){
    if(chapter==0)return vec3(.44,.56,.44);
    if(chapter==1)return vec3(.34,.55,.59);
    return vec3(.64,.41,.44);
}
void folioBoard(int chapter,float side,float ang,float rise,bool moving){
    float thick=moving?.046:.13;
    vec3 root=leaf(vec3(min(side,0.)*bookWidth,rise,frontZ),ang);
    vec3 A=leaf(vec3(bookWidth,0,0),ang);
    vec3 B=vec3(0,0,backZ-frontZ);
    vec2 uv;float d;
    if(hitRect(root,A,B,uv,d)){
        float x=(uv.x+min(side,0.))*bookWidth;
        float z=mix(frontZ,backZ,uv.y);
        float f=grain(floor(pixelUV*resolution))-.5;
        vec3 paper=ivory+f*.026;
        paper=mix(paper,vec3(.989,.917,.742),.21+uv.y*.13);
        float leafCrease=exp(-abs(x)/.13);
        paper*=1.-.19*leafCrease;
        float stitch=max(abs(x)-.046,abs(mod(z+.13,.43)-.215)-.083);
        paper=mix(paper,vec3(.48,.38,.24),1.-smoothstep(-.008,.008,stitch));
        // Fine two-colour plate ruling, blind-scored lines and a pale ink wash.
        float edge=min(bookWidth-abs(x),min(z-frontZ,backZ-z));
        paper=mix(paper,vec3(.57,.46,.31),1.-smoothstep(.007,.026,abs(edge-.17)));
        paper=mix(paper,edgeInk(chapter),.61*(1.-smoothstep(.006,.018,abs(edge-.23))));
        if(z> -1.18&&edge>.29){
            vec3 lawn=mix(ivory,edgeInk(chapter),.20+.09*sin(.52*x+z*.61));
            float score=abs(fract(z*1.82+.12*sin(x*.38))-.50);
            lawn*=.985+.014*smoothstep(.0,.03,score);
            // Sweeping blind-embossed border follows the stage instead of a grid.
            float etched=abs(z+.74+.16*cos(x*.79))-.010;
            lawn=mix(lawn,stock,.52*(1.-smoothstep(-.004,.012,etched)));
            float motif=abs(z+.82+.16*cos(x*.79))-.012;
            lawn=mix(lawn,edgeInk(chapter),.30*(1.-smoothstep(-.004,.012,motif))*smoothstep(.05,.7,sin(x*8.)));
            paper=mix(paper,lawn,smoothstep(-1.18,-1.08,z));
            if(chapter==1&&abs(x)<1.45&&z<1.28&&z>-.47){
                paper=mix(vec3(.28,.49,.52),vec3(.62,.75,.70),.28+.18*sin(z*26.+x*2.+clockS*1.2));
            }
        }
        // From the playing lane the paper reads as the landscape under the
        // knight. The binder's ruling and colophon return on the pullback.
        vec3 field=mix(ivory,edgeInk(chapter),.31+.075*sin(.67*x+z*.44));
        field+=vec3(.03,.024,.012)*sin(z*7.+sin(x*.49))*.15;
        float trail=1.-smoothstep(.045,.18,abs(z+.36+.10*sin(.61*x)));
        field=mix(field,stock,.22*trail);
        if(chapter==1 && abs(x)<1.45 && z<1.28 && z>-.47)
            field=mix(vec3(.19,.49,.53),vec3(.61,.81,.74),.30+.15*sin(z*21.+x*2.+clockS));
        paper=mix(paper,field+f*.022,nearView);
        // Side lighting increases with the physical angle of the sheet.
        paper*=.83+.17*cos(ang)+.07*sin(ang);
        put(paper,d,moving?-.014:.002);
    }
    // Crisp gold fore-edge and a clearly visible block of stacked signatures.
    vec3 E=leaf(vec3(0,-thick*(moving?1.:2.5),0),ang);
    if(hitRect(root,A,E,uv,d)){
        vec3 edge=mix(vec3(.62,.49,.32),vec3(.88,.75,.55),.45+.3*cos(uv.y*40.));
        put(edge,d,-.008);
    }
    vec3 outerFoot=leaf(vec3(side*bookWidth,rise,frontZ),ang);
    if(hitRect(outerFoot,B,E,uv,d))put(mix(vec3(.62,.50,.34),ivory,.47),d,-.008);
}
void caseBoard(){
    vec2 uv;float d;
    float w=bookWidth+.15;
    vec3 start=vec3(-w,-.35,frontZ-.19);
    if(hitRect(start,vec3(w*2.,0,0),vec3(0,0,backZ-frontZ+.4),uv,d)){
        vec3 col=mix(forest,vec3(.25,.30,.24),.2+.13*cos(uv.y*4.));
        float edge=min(min(uv.x,1.-uv.x)*w*2.,min(uv.y,1.-uv.y)*(backZ-frontZ));
        col=mix(col,vec3(.73,.58,.34),1.-smoothstep(.001,.016,abs(edge-.063)));
        put(col,d,0.);
    }
    if(hitRect(start,vec3(w*2.,0,0),vec3(0,-.09,0),uv,d))put(forest*.75,d,-.002);
}

// Positive IDs index original illustrated physical pieces. Negative IDs are
// live cutouts, with artwork driven directly by the gesture and gameplay state.
vec4 cardInk(int chapter,int tile,vec2 uv,vec4 bounds,bool live){
    if(tile==-6 || tile==-8){
        // Two folded paper charms, a vermilion star and a jade four-petal flower.
        bool star=tile==-6;
        float id=star?0.:1.;
        vec2 q=(uv-.5)*2.;
        float a=atan(q.y,q.x);
        float r=length(q);
        float wave=cos((star?5.:4.)*(a-PI*.5));
        float edge=star?.72+.22*wave:.77+.17*wave;
        if(r>edge)return vec4(0.);
        bool selected=live && uGrip.x>.5 && (uGrip.z==id || uGrip.w==id);
        vec3 dye=star?vec3(.80,.26,.12):vec3(.13,.54,.48);
        vec3 color=mix(dye,stock,.24*step(0.,sin((star?5.:4.)*(a-PI*.5))));
        if(r>edge-.085 || r<.135)color=selected?vec3(1.,.89,.46):stock;
        return vec4(color,1.);
    }
    if(tile>=0){
        vec4 painted=sprite(chapter,tile==15?6:tile,uv);
        if(tile==15)painted.rgb*=vec3(.84,.91,.83);
        return painted;
    }
    vec2 point=bounds.xy+vec2((uv.x-.5)*bounds.z,uv.y*bounds.w);
    vec2 screen=world(point.x,point.y);
    if(tile== -10||tile== -12){
        vec4 sampleInk;
        if(tile== -10)sampleInk=texture(sTD2DInputs[0],screen/resolution);
        else sampleInk=texture(sTD2DInputs[4],screen/resolution);
        float coverage=max(sampleInk.a, smoothstep(.025,.55,max(max(sampleInk.r,sampleInk.g),sampleInk.b))*.93);
        if(coverage<.035)return vec4(0.);
        vec3 pigment=sampleInk.rgb/max(coverage,.22);
        vec3 light=chapter==0?vec3(1.,.95,.82):chapter==1?vec3(.84,.96,1.):vec3(1.,.89,.85);
        return vec4(pigment*light,coverage);
    }
    vec3 color=vec3(-2.);
    float mask=live?uAction.y:0., charge=live && uAction.w<.5?.53:0.;
    if(tile== -1||tile== -2){
        int k=tile== -1?0:1;
        lantern(color,screen,k==0?-3.1:2.6,charge,flag(mask,k),clockS);
    }else if(tile== -3){
        tideBridge(color,screen,live?uStage.x:0.,clockS);
    }else if(tile== -4){
        vec2 stand=screen-world(2.3,0.);
        float post=lineDist(stand,vec2(38,0),vec2(38,194))-2.7;
        paint(color,ink,post-1.);paint(color,vec3(.63,.32,.24),post);
        float tuned=live && uAction.w<.5?1.:0.;
        festivalBell(color,screen,0,(1.-uStage.y)*tuned,flag(mask,0),uAction.z,clockS);
        festivalBell(color,screen,1,uStage.y*tuned,flag(mask,1),uAction.z,clockS);
    }else if(tile== -5){
        leafDoor(color,screen,live?uAction.w:0.,clockS,chapter);
    }else if(tile<=-13 && tile>=-15){
        int i=-13-tile;
        float x=2.15+1.50*float(i);
        float lit=flag(mask,i+1);
        bool ready=flag(mask,0)>.5;
        float isNext=float(ready&&abs(uWay.w-x)<.05&&lit<.5);
        float nearLamp=float(ready&&abs(uWay.z-float(i))<.1&&lit<.5);
        lantern(color,screen,x,max(isNext*.65,nearLamp),lit,clockS);
        if(isNext>.5||nearLamp>.5){
            vec2 mark=screen-world(x,1.93+.03*sin(clockS*3.));
            paint(color,stock,abs(mark.x)+abs(mark.y)*1.15-4.4);
        }
    }else if(tile== -16 && live && uWay.y>=0.){
        float x=2.15+1.50*uWay.y;
        float target=uWay.w;
        float dx=target-x;
        float t=(point.x-x)/(abs(dx)<.01?.01:dx);
        if(t>=0.&&t<=1.){
            float cordY=1.72-.24*sin(PI*t);
            float running=1.-smoothstep(.035,.16,abs(t-fract(clockS*.76)));
            paint(color,mix(vec3(.51,.34,.20),stock,running),abs(point.y-cordY)*64.-.85);
        }
    }else if(tile== -7){
        // A little freestanding arrow shows where to cast the crescent.
        float stem=lineDist(uv,vec2(.50,.0),vec2(.50,.66))-.045;
        float sign=abs(uv.x-.49)+abs(uv.y-.72)*1.15-.28;
        paint(color,ink,min(stem,sign)*35.);
        paint(color,gold,sign*35.+1.3);
    }
    if(max(color.r,max(color.g,color.b))<.0)return vec4(0.);
    return vec4(max(vec3(0.),color),1.);
}
void cutout(int chapter,int tile,float x,float z,float width,float height,
            float restY,float ang,float opening,float side,bool live,float elevation){
    if((x<0.?-1.:1.)!=side)return;
    float bend=.5*PI*opening;
    float sn=sin(bend),cs=cos(bend);
    float foldDirection=z>2.5?-1.:1.;
    float layer=.018+.018*clamp(1.-z/7.,0.,1.);
    float yaw=tile==15?side*1.21:(tile>=4&&tile!=7)?(.26*sin(x*9.+float(tile))):0.;
    vec3 widthDir=vec3(cos(yaw),0,sin(yaw));
    vec3 hingeForward=vec3(-sin(yaw),0,cos(yaw));
    vec3 vertical=cardUp(yaw,foldDirection,opening);
    vec3 rootL=vec3(x,elevation+layer,z)-widthDir*(width*.5)+vertical*restY;
    vec3 upL=vertical*height;
    vec3 axis=widthDir*width;
    vec3 A=leaf(axis,ang),V=leaf(upL,ang),root=leaf(rootL,ang);
    vec4 bounds=vec4(x,restY,width,height);
    if(tile== -10&&!live){bounds.x=uCast.x;bounds.y=uCast.y-.16;}
    vec2 local;float d;
    // Project the actual alpha silhouette onto the host leaf along the lamp ray.
    // Shadow vectors A,S are skew and therefore need a 2x2 solve on the leaf.
    vec3 shadowRoot=leaf(vec3(rootL.x+.54*(layer+restY*sn),elevation+.006,rootL.z+.47*(layer+restY*sn)),ang);
    vec3 shadowLocal=vec3(upL.x+.54*height*sn,0.,upL.z+.47*height*sn);
    vec3 shadowUp=leaf(shadowLocal,ang);
    vec3 normal=cross(A,shadowUp);
    float denom=dot(normal,rayD);
    if(abs(denom)>.00005){
        float zd=dot(shadowRoot-rayO,normal)/denom;
        vec3 offset=rayO+rayD*zd-shadowRoot;
        float aa=dot(A,A),bb=dot(shadowUp,shadowUp),ab=dot(A,shadowUp);
        float det=max(.000001,aa*bb-ab*ab);
        float sx=(dot(offset,A)*bb-dot(offset,shadowUp)*ab)/det;
        float sy=(dot(offset,shadowUp)*aa-dot(offset,A)*ab)/det;
        float shadowX=rootL.x+.54*(layer+restY*sn)+axis.x*sx+shadowLocal.x*sy;
        if(sx>=0.&&sx<=1.&&sy>=0.&&sy<=1.&&shadowX*side>=0.&&abs(shadowX)<bookWidth&&zd<bestDepth+.02){
            vec4 silhouette=cardInk(chapter,tile,vec2(sx,sy),bounds,live);
            if(silhouette.a>.10&&zd>=frontZ&&zd<=backZ){
                float strength=mix(.12,.43,sn)*silhouette.a;
                bestColor=mix(bestColor,vec3(.24,.28,.22),strength);
            }
        }
    }
    // Every scenic card has an adhesive tab on the paper and a triangular gusset.
    // Small narrow objects get proportionally smaller, equally visible tabs.
    float tabW=min(width*.64,1.5);
    vec3 contactRoot=leaf(vec3(x,elevation+.009,z)-widthDir*(tabW*.81)-hingeForward*.17,ang);
    if(restY<.05&&hitRect(contactRoot,leaf(widthDir*tabW*1.62,ang),leaf(hingeForward*.52,ang),local,d)){
        float contact=exp(-dot((local-vec2(.55,.46))*vec2(1.55,2.53),(local-vec2(.55,.46))*vec2(1.55,2.53))*3.0);
        bestColor=mix(bestColor,vec3(.23,.24,.19),.18*contact*sn);
    }
    vec3 tabRoot=leaf(vec3(x,elevation+.014,z)-widthDir*(tabW*.5)-hingeForward*.19,ang);
    if(hitRect(tabRoot,leaf(widthDir*tabW,ang),leaf(hingeForward*.33,ang),local,d)){
        float slant=abs(local.x-.5)*2.+.22*(1.-local.y);
        if(slant<1.&&tile!= -12&&restY<.05){
            vec3 p=mix(ivory,edgeInk(chapter),.19);
            if(abs(local.y-.60)<.05) p*=.82;
            put(p,d,-.009);
        }
    }
    if(tile>=0&&sn>.02){
        vec3 strutRoot=leaf(vec3(x+width*.14,elevation+.023,z+.012),ang);
        vec3 strutUp=leaf(vec3(0,min(.41,height*.21)*sn,foldDirection*.28*cs),ang);
        if(hitRect(strutRoot,vec3(0,0,.34),strutUp,local,d)&&local.x+local.y<1.)
            put(mix(ivory,edgeInk(chapter),.36),d,-.007);
    }
    if(!hitRect(root,A,V,local,d))return;
    vec4 pigment=cardInk(chapter,tile,local,bounds,live);
    if(pigment.a<.19)return;
    vec3 surfaceNormal=normalize(cross(A,V));
    float illumination=.79+.21*abs(dot(surfaceNormal,normalize(vec3(-.30,.70,-.83))));
    vec3 paintColor=clamp(pigment.rgb*illumination+.025*stock,0.,1.);
    if(tile>=0){
        // Physically thin but readable unprinted bevel along each individually cut edge.
        vec4 nearInk=cardInk(chapter,tile,max(local-vec2(.004,.006),vec2(0.)),bounds,live);
        paintColor=mix(paintColor,stock,.68*(1.-nearInk.a));
    }
    put(mix(bestColor,paintColor,clamp(pigment.a*1.6,0.,1.)),d,-.015);
}

void houseFace(int kind,int chapter,vec3 p,vec3 a,vec3 b){
    vec2 uv;float depth;
    if(!hitRect(p,a,b,uv,depth))return;
    vec3 col;
    if(kind==4){
        if(uv.y>1.-abs(uv.x*2.-1.))return;
        col=mix(vec3(.76,.54,.33),vec3(.90,.69,.46),uv.y*.38);
        if(abs(uv.x-.50)<.065&&abs(uv.y-.38)<.16)col=vec3(.27,.37,.34);
        if(uv.y<.055||uv.y>1.-abs(uv.x*2.-1.)-.067)col=vec3(.53,.39,.27);
    }else if(kind<2){
        col=kind==0?vec3(.85,.64,.40):vec3(.63,.45,.32);
        if(chapter==2)col=mix(col,vec3(.85,.50,.43),.29);
        if(uv.y<.13)col*=.74;
        if(kind==0){
            float dx=abs(uv.x-.50);
            if(dx<.135&&uv.y<.64)col=vec3(.26,.33,.31);
            if(dx>.22&&dx<.434&&uv.y>.29&&uv.y<.75){
                col=vec3(.99,.78,.44);
                if(abs(fract(uv.x*20.)-.50)<.085||abs(uv.y-.52)<.027)col=vec3(.42,.33,.26);
            }
        }else if(abs(uv.x-.36)<.17&&abs(uv.y-.53)<.21)col=vec3(.31,.36,.34);
        if(uv.x<.038||uv.x>.96||uv.y>.93)col*=.66;
    }else{
        col=kind==2?vec3(.26,.43,.43):vec3(.19,.32,.34);
        float folds=abs(fract(uv.y*9.)-.5);
        col+=vec3(.11,.10,.065)*(1.-smoothstep(.01,.055,folds));
        if(uv.x<.045||uv.x>.965||uv.y<.025||uv.y>.98)col=vec3(.80,.64,.39);
    }
    put(col+(grain(pixelUV*resolution)-.5)*.014,depth,-.018);
}
void foldedHouse(int chapter,float x,float z,float scale,float angle,float opening,float lift){
    float yaw=-.39;
    vec3 foot=leaf(vec3(x,lift+.036,z),angle);
    vec3 xAxis=leaf(vec3(cos(yaw),0.,sin(yaw)),angle)*scale;
    vec3 zAxis=leaf(vec3(-sin(yaw),0.,cos(yaw)),angle)*scale;
    vec3 yAxis=leaf(cardUp(yaw,1.,opening),angle)*scale;
    // A connected folded-paper house. Front and back hang on parallel scores.
    // The two mitred roof facets share a ridge and descend with the wall tops.
    vec3 front=foot-.68*xAxis-.35*zAxis;
    houseFace(0,chapter,front,1.36*xAxis,.76*yAxis);
    houseFace(4,chapter,front+.76*yAxis,1.36*xAxis,.405*yAxis);
    houseFace(1,chapter,front+1.36*xAxis,.70*zAxis,.76*yAxis);
    houseFace(1,chapter,front,.70*zAxis,.76*yAxis);
    vec3 leftEave=foot-.84*xAxis-.49*zAxis+.73*yAxis;
    vec3 ridge=foot-.49*zAxis+1.18*yAxis;
    vec3 rightEave=foot+.84*xAxis-.49*zAxis+.73*yAxis;
    houseFace(2,chapter,leftEave,ridge-leftEave,zAxis*.98);
    houseFace(3,chapter,ridge,rightEave-ridge,zAxis*.98);
}
void modelLeaf(int chapter,float side,float angle,float opening,bool live,float lift){
    float x=side;
    // Separate silhouettes occupy distinct rows from the rear crease to the apron.
    // At 90 degrees each vertical axis is (0,h,0) in the book leaf's own frame.
    float farHeight=side<0.?(chapter==1?2.45:3.09):(chapter==2?1.80:1.54);
    cutout(chapter,side<0.?0:1,x*4.43,6.05,8.62,farHeight,0.,angle,opening,side,live,lift);
    cutout(chapter,2,x*(side<0.?4.72:5.64),4.60,side<0.?7.96:5.96,side<0.?1.47:1.09,0.,angle,opening,side,live,lift);
    if((chapter==1?1.:-1.)==side)
        cutout(chapter,3,x*(chapter==1?4.92:4.45),6.38,2.75,4.18,0.,angle,opening,side,live,lift);
    if((chapter==1?-1.:1.)==side)
        cutout(chapter,7,x*(chapter==1?3.74:2.95),4.78,3.55,4.04,0.,angle,opening,side,live,lift);
    cutout(chapter,4,-6.35,2.65,chapter==2?3.09:2.70,chapter==1?2.64:3.30,0.,angle,opening,side,live,lift);
    if(chapter==1){
        cutout(chapter,5,1.95,2.42,1.38,1.49,0.,angle,opening,side,live,lift);
        cutout(chapter,10,-1.38,3.64,.69,1.96,0.,angle,opening,side,live,lift);
    }else{
        if(side<0.)foldedHouse(chapter,-1.80,2.37,1.21,angle,opening,lift);
        if(side>0.)foldedHouse(chapter,2.04,3.22,.77,angle,opening,lift);
    }
    cutout(chapter,6,x*8.04,1.45,1.87,2.46,0.,angle,opening,side,live,lift);
    if(side<0.)cutout(chapter,15,-8.04,1.45,1.87,2.46,0.,angle,opening,side,live,lift);
    cutout(chapter,8,x*8.20,-.81,1.30,1.04,0.,angle,opening,side,live,lift);
    cutout(chapter,11,side<0.?-4.75:4.32,-.85,side<0.?1.17:.74,side<0.?.53:.36,0.,angle,opening,side,live,lift);
    if(side>0.)cutout(chapter,11,7.58,2.41,.86,.44,0.,angle,opening,side,live,lift);
    cutout(chapter,9,(chapter==1?1.:-1.)*3.02,2.71,1.88,1.68,0.,angle,opening,side,live,lift);
    if(chapter==0){
        cutout(chapter,-1,-3.1,.02,1.39,1.85,0.,angle,opening,side,live,lift);
        cutout(chapter,-2,2.6,.02,1.39,1.85,0.,angle,opening,side,live,lift);
    }else if(chapter==1){
        cutout(chapter,-3,x*.76,-.045,1.52,.44,-.05,angle,opening,side,live,lift);
        if(side>0.){
            for(int i=0;i<3;i++){
                cutout(chapter,-13-i,2.15+1.50*float(i),.02,1.39,2.08,0.,angle,opening,side,live,lift);
            }
            cutout(chapter,-16,4.45,.05,4.9,.60,1.36,angle,opening,side,live,lift);
        }
    }else{
        cutout(chapter,-4,2.63,.02,1.70,3.16,0.,angle,opening,side,live,lift);
        cutout(chapter,-7,-.8,.14,.59,.31,0.,angle,opening,side,live,lift);
    }
    cutout(chapter,-6,live?uPieces.x:-4.8,-.45,.82,.82,live?uPieces.y:0.,angle,opening,side,live,lift);
    cutout(chapter,-8,live?uPieces.z:1.65,-.45,.82,.82,live?uPieces.w:0.,angle,opening,side,live,lift);
    cutout(chapter,-5,6.75,.025,1.21,1.53,0.,angle,opening,side,live,lift);
    bool resetSpawn=!live&&abs(uBook.x-uBook.y)>.5;
    cutout(chapter,-10,resetSpawn?-6.8:uCast.x,-.055,5.60,4.35,(resetSpawn?0.:uCast.y)-.16,angle,opening,side,live,lift);
    if(live&&uBlade.z>.3)cutout(chapter,-12,uBlade.x,-.079,3.35,2.20,uBlade.y-.91,angle,opening,side,live,lift);
}
float cameraRays(vec2 uv,out vec3 origin,out vec3 direction){
    float progress=clamp(uBook.z,0.,1.);
    float swing=smoothstep(0.,1.,progress);
    float dolly=1.-.255*pow(sin(swing*PI),2.);
    vec2 wideUV=vec2(.50,.115)+(uv-vec2(.50,.115))/dolly;
    vec2 wideOrigin=vec2((wideUV.x-.5)*20.,(wideUV.y-.30)*11.25);
    // Look slightly into the route. Near either end the lens stops panning
    // before the side edges of the leaf enter the field of view.
    float focusX=3.03*tanh(.42*(uCast.x+.82));
    vec2 nearOrigin=vec2(focusX,0.)+(uv-vec2(.50,.165))*vec2(10.60,5.9625);
    float closeness=smoothstep(0.,1.,uCast.z)*(1.-smoothstep(0.,.32,progress));
    if(uStage.z>.5)closeness=0.;
    origin=vec3(mix(wideOrigin,nearOrigin,closeness),0.);
    vec2 wideSlope=wideOrigin*.021-vec2(0.,.50625);
    vec2 nearSlope=(nearOrigin-vec2(focusX,0.))*.011-vec2(0.,.29);
    direction=vec3(mix(wideSlope,nearSlope,closeness),1.);
    return closeness;
}

vec3 stageSky(int page,vec2 uv,float fiber){
    vec3 zenith=page==0?vec3(.244,.44,.462):
                page==1?vec3(.086,.30,.394):vec3(.227,.225,.342);
    vec3 horizon=page==0?vec3(.92,.792,.619):
                 page==1?vec3(.57,.76,.736):vec3(.88,.615,.58);
    float vapor=.13*sin(uv.x*4.6+uv.y*6.)+.045*sin(uv.x*21.-uv.y*8.);
    float wash=smoothstep(.18,1.10,uv.y+vapor*.23);
    vec3 sky=mix(horizon,zenith,wash);
    float brush=.5+.5*sin(uv.y*51.+vapor*6.);
    sky+=vec3(.031,.025,.017)*pow(brush,12.)*(1.-wash*.6);
    return sky+fiber*.022;
}

void main(){
    pixelUV=vUV.st;clockS=uBook.w;
    nearView=cameraRays(pixelUV,rayO,rayD);
    bestDepth=999.;
    float noise=grain(pixelUV*resolution)-.5;
    float vignette=clamp(1.05-.62*length((pixelUV-vec2(.45,.58))*vec2(1.,.86)),.38,1.);
    float halo=exp(-dot((pixelUV-vec2(.31,.75))*vec2(1.8,1.55),(pixelUV-vec2(.31,.75))*vec2(1.8,1.55))*2.8);
    bestColor=mix(vec3(.045,.096,.105),vec3(.15,.25,.218),vignette*.85)+vec3(.034,.032,.015)*halo+noise*.019;
    // Soft shadow of the complete volume on the worktable, below its book cloth.
    float deskZ=(-.50-rayO.y)/min(-.001,rayD.y);
    vec3 deskPos=rayO+rayD*deskZ;
    vec2 shadow=max(abs(deskPos.xz-vec2(.12,1.58))-vec2(9.5,5.43),vec2(0));
    bestColor*=1.-.46*exp(-dot(shadow,shadow)*4.);
    int page=clamp(int(floor(uBook.x+.5)),0,2),dest=clamp(int(floor(uBook.y+.5)),0,2);
    bestColor=mix(bestColor,stageSky(page,pixelUV,noise),nearView);
    if(nearView<.9999)caseBoard();
    float t=clamp(uBook.z,0.,1.);

    bool turning=t>=.0001;
    int leafCount=turning?3:2;
    float phase=t*t*(3.-2.*t);
    float theta=phase*PI;
    float oldOpen=1.-smoothstep(.025,.465,t), newOpen=smoothstep(.52,.985,t);
    // The ordered board pass must finish before the surface decorations cast shadows.
    for(int pass=0;pass<2;pass++){
        for(int i=0;i<leafCount;i++){
            bool moving=i==2;
            bool live=!turning||i==0||(moving&&t<.5);
            int chapter=live?page:dest;
            float side=i==0?-1.:i==1?1.:t<.5?1.:-1.;
            float ang=moving?(t<.5?theta:theta-PI):0.;
            float lift=moving?.072:0.;
            if(pass==0)folioBoard(chapter,side,ang,lift,moving);
            else modelLeaf(chapter,side,ang,!turning?1.:live?oldOpen:newOpen,live,lift);
        }
    }
    fragColor=TDOutputSwizzle(vec4(bestColor,1.));
}

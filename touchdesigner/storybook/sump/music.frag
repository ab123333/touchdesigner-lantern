// Composited only while the F2 menu is open. All positions are in panel pixels.
uniform vec4 uMusic;     // manual limit, loop level, audible level, mute
uniform vec4 uSelection; // hovered button and input device
out vec4 fragColor;

vec3 paper(vec2 p) {
    return texture(sTD2DInputs[1],vec2(p.x/704.,1.-p.y/488.)).rgb;
}
float rounded(vec2 p,vec2 center,vec2 halfSize,float radius) {
    vec2 d=abs(p-center)-halfSize+radius;
    return 1.-smoothstep(-.65,.65,length(max(d,vec2(0.)))-radius);
}
vec3 valueLabel(vec3 base,vec2 p,float value,bool large) {
    float stepX=large?24.:16.;
    float height=large?42.:32.;
    float cell=large?32.:22.;
    int n=int(value+.5);
    int place=int(floor(-p.x/stepX));
    if (abs(p.y)>=height*.5 || place<0 || place>3 ||
        (place==3 && n<100) || (place==2 && n<10)) return base;
    int i=place==3?n/100:place==2?(n/10)%10:place==1?n%10:10;
    float x=p.x+(float(place)+.5)*stepX+(float(i)+.5)*cell;
    return paper(vec2(x,p.y+(large?407.:456.)));
}
void main() {
    vec2 p=vec2(vUV.x,1.-vUV.y)*vec2(1280.,720.)-vec2(288.,174.);
    vec3 scene=texture(sTD2DInputs[0],vUV.st).rgb;
    vec3 color=mix(scene,vec3(.06,.043,.046),.60);
    color*=1.-.46*rounded(p,vec2(352.,195.),vec2(354.,188.),25.);
    float card=rounded(p,vec2(352.,186.),vec2(352.,186.),24.);
    if (card>0.) {
        vec3 c=paper(p);
        c=valueLabel(c,p-vec2(644.,126.),uMusic.x,true);
        c=valueLabel(c,p-vec2(395.,252.),uMusic.y,false);
        c=valueLabel(c,p-vec2(592.,252.),uMusic.z,false);
        float hover=uSelection.x;
        bool mute=uMusic.w>.5;
        if (p.x>=58. && p.x<194. && p.y>=228. && p.y<276.)
            c=paper(p-vec2(58.,228.)+vec2(mute?526.:370.,384.));
        if (uSelection.y>.5 && p.x>44. && p.x<660. && p.y>303. && p.y<343.)
            c=abs(p.x-352.)<192.?paper(p-vec2(352.,324.)+vec2(456.,461.)):paper(vec2(50.,315.));
        float x=146.+4.12*uMusic.x;
        vec3 fill=mute?vec3(.52,.46,.36):vec3(.75,.24,.12);
        if (p.x>=146. && p.x<x && abs(p.y-180.)<5.) c=fill;
        float r=length(p-vec2(x,180.));
        c=mix(c,vec3(.25,.15,.11),1.-smoothstep(15.,16.,r));
        c=mix(c,vec3(1.,.73,.28),1.-smoothstep(12.,13.,r));
        c=mix(c,fill,1.-smoothstep(6.,7.,r));
        if (hover==1.) c+=.14*rounded(p,vec2(86.,180.),vec2(27.,27.),10.);
        if (hover==2.) c+=.14*rounded(p,vec2(618.,180.),vec2(27.,27.),10.);
        if (hover==3.) c+=.14*rounded(p,vec2(126.,252.),vec2(66.,22.),9.);
        if (hover==4.) c+=.14*rounded(p,vec2(595.,56.),vec2(53.,20.),9.);
        if (hover==5.) c+=.12*(1.-smoothstep(12.,13.,r));
        color=mix(color,c,card);
    }
    fragColor=TDOutputSwizzle(vec4(color,1.));
}

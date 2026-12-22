// The Web Render stays at 960 x 540. Compose text at native PLAY resolution.
uniform vec4 uBike;  // loading state, input layout, show controls, has stamp
uniform vec4 uPulse; // loading clock, hold to reload
out vec4 fragColor;

vec3 ticket(vec2 p) {
    return texture(sTD2DInputs[1], vec2(p.x/1280., 1.-p.y/1600.)).rgb;
}

float box(vec2 p, vec2 a, vec2 b) {
    vec2 q = abs(p - (a+b)*.5) - (b-a)*.5 + 10.;
    return 1. - smoothstep(9., 10., length(max(q,vec2(0.))));
}

void main() {
    vec2 p = vec2(vUV.x,1.-vUV.y)*vec2(1280.,720.);
    float pad = uBike.y;
    vec3 col;
    if (uBike.x > 0.) {
        col = ticket(p);
        if (p.x>100. && p.x<1180. && p.y>441. && p.y<554.)
            col = ticket(vec2(p.x,p.y-441.+720.+pad*124.));
        if (p.y>578. && p.y<626.) {
            if (p.x>102. && p.x<720.)
                col = ticket(vec2(p.x,p.y-578.+1424.+(uBike.x-1.)*48.));
            if (p.x>740. && p.x<1180.)
                col = ticket(vec2(p.x,p.y-578.+1092.+pad*56.));
        }
        vec2 r = p - vec2(127.,601.);
        float dial = abs(length(r)-10.);
        float phase = fract(atan(r.y,r.x)/6.28318-uPulse.x*.82);
        col = mix(col,vec3(.70,.23,.13),(1.-smoothstep(1.,2.5,dial))*(.2+.8*phase));
    } else {
        col = texture(sTD2DInputs[0],vUV.st).rgb;
        float badge = box(p,vec2(24.,21.),vec2(uBike.w>.5?228.:282.,67.));
        if (badge>0.) col = mix(col,ticket(vec2(p.x+720.,p.y-21.+1424.+uBike.w*48.)),badge*.96);
        float left = pad==1. ? 890. : (pad==2. ? 908. : 953.);
        float back = box(p,vec2(left,21.),vec2(1256.,67.));
        if (back>0.) col = mix(col,ticket(vec2(p.x-left-3.,p.y-21.+1095.+pad*56.)),back*.96);
        if (uBike.z>.5) {
            float bar = box(p,vec2(132.,81.),vec2(1148.,129.));
            if (bar>0.) col = mix(col,ticket(vec2(p.x,p.y-81.+1260.+pad*48.)),bar*.96);
        }
    }
    if (uPulse.y>0. && p.y>=715. && p.x<1280.*uPulse.y)
        col = vec3(.99,.69,.22);
    fragColor = TDOutputSwizzle(vec4(col,1.));
}

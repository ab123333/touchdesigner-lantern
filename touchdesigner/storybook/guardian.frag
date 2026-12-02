// The guardian is cut from several values of the same metallic paper.
// Deformation remains in the skinned FBX vertex material.
uniform vec4 uHit;
in vec3 vNormal;
out vec4 fragColor;

void main() {
    vec3 normal = normalize(vNormal);
    float light = dot(normal, normalize(vec3(-.50, .64, .72)));
    float aa = max(fwidth(light), .012);
    float face = smoothstep(-.16-aa, -.16+aa, light);
    float crown = smoothstep(.53-aa, .53+aa, light);
    vec3 ink = vec3(.08,.17,.20);
    vec3 mid = vec3(.33,.47,.45);
    vec3 gold = vec3(.93,.70,.41);
    vec3 sheet = mix(mix(ink,mid,face), gold, crown);
    float hatch = smoothstep(.28,.73,fract((gl_FragCoord.x+gl_FragCoord.y*.68)*.17));
    sheet *= 1.-.095*hatch*(1.-crown);
    float cutEdge = 1.-smoothstep(.04,.20,abs(normal.z));
    sheet = mix(sheet,vec3(.98,.86,.63),cutEdge*.75);
    fragColor = TDOutputSwizzle(vec4(sheet,1.));
}

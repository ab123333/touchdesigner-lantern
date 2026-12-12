in vec3 lightColor;
in vec3 normalWorld;
layout(location = 0) out vec4 fragColor;
void main(){
    vec3 n=normalize(normalWorld);
    float d=dot(n,normalize(vec3(-.38,.73,.68)));
    vec3 col=lightColor*mix(vec3(.73,.59,.58),vec3(1.),smoothstep(.09,.19,d));
    col+=lightColor*vec3(.12,.10,.08)*smoothstep(.78,.84,d);
    col=mix(vec3(.18,.076,.048),col,smoothstep(.02,.26,abs(n.z)));
    fragColor=TDOutputSwizzle(vec4(col,1.));
}

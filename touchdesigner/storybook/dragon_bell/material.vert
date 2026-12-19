uniform sampler2D uRig;
uniform sampler2D uBones;
out vec3 bindPoint;
out vec3 world;
out vec3 pigment;
flat out int idx;
out float radiance;
mat4 rig(sampler2D s,int i){
    return transpose(mat4(texelFetch(s,ivec2(0,i),0),texelFetch(s,ivec2(1,i),0),
        texelFetch(s,ivec2(2,i),0),vec4(0.,0.,0.,1.)));
}
void main(){
    vec3 data=uv[0];
    pigment=Cd.rgb;
#ifdef DRAGON_CAT
    idx=35;
    radiance=0.;
    vec4 foot=texelFetch(uRig,ivec2(0,31),0);
    mat4 skin=mix(1.,0.,data.z)*rig(uBones,int(data.x+.5))+data.z*rig(uBones,int(data.y+.5));
    bindPoint=P;
    world=(skin*vec4(P,1.)).xyz*vec3(.732,-.732,.732)+vec3(foot.xy-vec2(0.,10.),105.);
#else
    idx=int(data.x+.5);
    radiance=data.y;
    bindPoint=P*vec3(100.,-100.,100.)+vec3(792.5,800.,0.);
    world=(rig(uRig,idx)*vec4(bindPoint,1.)).xyz;
#endif
    vec4 cam=texelFetch(uRig,ivec2(0,32),0);
    vec3 v=world-texelFetch(uRig,ivec2(1,32),0).xyz;
    float c=cos(cam.x),s=sin(cam.x);
    float z=s*v.x+c*v.z;
    gl_Position=vec4(cam.z*(c*v.x-s*v.z)/881.77778,-cam.z*(v.y+cam.y*z)/496.,.5-(z-cam.y*v.y)/3900.,1.);
#ifdef DRAGON_CAT
    if(abs(determinant(mat3(skin)))<.00001)gl_Position=vec4(2.,2.,2.,1.);
#endif
}

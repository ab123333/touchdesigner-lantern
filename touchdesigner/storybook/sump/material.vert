uniform sampler2D uRig;
uniform sampler2D uBones;
out vec3 world;
out vec3 pigment;
out float dist;
flat out int groupId;
flat out int surface;
mat4 transformAt(sampler2D s,int j){
    return transpose(mat4(texelFetch(s,ivec2(0,j),0),texelFetch(s,ivec2(1,j),0),
                       texelFetch(s,ivec2(2,j),0),vec4(0.,0.,0.,1.)));
}
void main(){
    vec4 eye=texelFetch(uRig,ivec2(0,28),0);
    vec4 a=texelFetch(uRig,ivec2(1,28),0);
    vec4 cat=texelFetch(uRig,ivec2(2,28),0);
    vec3 tag=uv[0];
    pigment=Cd.rgb;
    surface=0;
#ifdef SUMP_CAT
    groupId=35;
    mat4 bone=(1.-tag.z)*transformAt(uBones,int(tag.x+.5))+tag.z*transformAt(uBones,int(tag.y+.5));
    if(eye.w<1.43 || abs(determinant(mat3(bone)))<.000001){
        gl_Position=vec4(2.,2.,2.,1.);
        return;
    }
    vec3 q=(bone*vec4(P,1.)).xyz*.0094;
    world=(transformAt(uRig,37)*vec4(q,1.)).xyz;
#else
    groupId=int(.5+tag.x);
    surface=int(.5+tag.y);
    vec3 local=P;
    if(surface==11)local.xz+=vec2(.018*sin(a.w*2.+P.y*4.),.027*sin(a.w*2.15+P.y*3.+P.x));
    world=(transformAt(uRig,groupId)*vec4(local,1.)).xyz;
    if(groupId>=22 && groupId<=24){
        float t=a.w*9.6+float(groupId)*2.;
        world.xz+=P.y*P.y*vec2(.24*sin(t+P.y*6.4),.16*cos(t*.67+P.y*8.))*
                  texelFetch(uRig,ivec2(1,31),0).w;
    }
#endif
    vec3 d=world-eye.xyz;
    float x=dot(d.xz,vec2(cos(a.x),-sin(a.x)));
    float z=dot(d.xz,vec2(sin(a.x),cos(a.x)));
    float y=cos(a.y)*d.y+sin(a.y)*z;
    dist=cos(a.y)*z-sin(a.y)*d.y;
    gl_Position=vec4(x*.884,y*1.572,dist*.999-.075,dist);
}

uniform sampler2D uPalette;
out vec3 lightColor;
out vec3 normalWorld;
mat4 joint(float jf){
    int j=int(jf+.5);
    return transpose(mat4(texelFetch(uPalette,ivec2(0,j),0),texelFetch(uPalette,ivec2(1,j),0),
                          texelFetch(uPalette,ivec2(2,j),0),vec4(0,0,0,1)));
}
void main(){
    vec3 weights=uv[0];
    mat4 m=joint(weights.x)*(1.-weights.z)+joint(weights.y)*weights.z;
    vec3 pos=(m*vec4(P,1.)).xyz;
    // Fixed orthographic stage, with depth toward camera.
    gl_Position=vec4(pos.x/240.,(pos.y-134.)/180.,.5-pos.z/680.,1.);
    if(m[3].w==0. || abs(determinant(mat3(m)))<1.e-10){gl_Position=vec4(2.,2.,2.,1.);return;}
    normalWorld=normalize(transpose(inverse(mat3(m)))*N);
    lightColor=Cd.rgb;
}

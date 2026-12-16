uniform sampler2D uRig;
uniform sampler2D uBones;
out vec3 bindPos;
out vec3 pointPos;
out vec3 tint;
out vec3 eyeDir;
flat out int groupID;
out float emitLevel;
mat4 readMat(sampler2D tex,int j){
    return transpose(mat4(texelFetch(tex,ivec2(0,j),0),texelFetch(tex,ivec2(1,j),0),
                          texelFetch(tex,ivec2(2,j),0),vec4(0,0,0,1)));
}
void projectStage(vec3 pos) {
    vec4 lens=texelFetch(uRig,ivec2(0,32),0);
    vec3 center=texelFetch(uRig,ivec2(1,32),0).xyz;
    vec3 d=pos-center;
    float a=lens.x,b=lens.y;
    float x=cos(a)*d.x-sin(a)*d.z;
    float z=sin(a)*d.x+cos(a)*d.z;
    eyeDir=normalize(vec3(sin(a),-b,cos(a)));
    gl_Position=vec4(lens.z*x/640.,-lens.z*(d.y+b*z)/360.,.5-(z-b*d.y)/3400.,1.);
    pointPos=pos;
    tint=Cd.rgb;
}
void main(){
    groupID=int(uv[0].x+.5);
    emitLevel=uv[0].y;
    bindPos=P*vec3(100,-100,100)+vec3(640,640,0);
    mat4 frame=readMat(uRig,groupID);
    projectStage((frame*vec4(bindPos,1.)).xyz);
    if(dot(frame[0].xyz,frame[0].xyz)<.00001)gl_Position=vec4(2.,2.,2.,1.);
}

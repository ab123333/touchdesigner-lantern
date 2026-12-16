// Cut paper on seven separate pins. All parts of the face share one rigid
// transform, including the contours of the cheeks, horns and beard.
uniform sampler2D uRig;
out vec2 art;
out vec3 world;
flat out int sheet;
const vec2 toStage=vec2(1280./1670.,720./942.);

vec2 pivot(vec2 p,vec2 at,float a){
    return at+mat2(cos(a),sin(a),-sin(a),cos(a))*(p-at);
}
void main(){
    vec4 lamp=texelFetch(uRig,ivec2(0,31),0);
    vec4 cat=texelFetch(uRig,ivec2(1,31),0);
    vec4 lens=texelFetch(uRig,ivec2(0,32),0);
    vec3 center=texelFetch(uRig,ivec2(1,32),0).xyz;
    float t=lamp.w;
    art=uv[0].xy;
    sheet=int(uv[0].z+.5);
    vec2 q=art;
    float restZ=100.*P.z;
    float depth=restZ;
    // The cape and head share the shoulder lift. The skirt is planted.
    float breath=sin(t*1.8)+.21*sin(t*3.6-.36);
    float lower=smoothstep(307.,421.,lamp.y);
    float reach=smoothstep(308.,420.,lamp.y)*smoothstep(303.,352.,lamp.x);
    float follow=smoothstep(222.,963.,cat.x);
    if(sheet==4 || sheet==5) {
        float side=sheet==4?-1.:1.;
        float a=.029*sin(t*2.15+.36*side)+.017*sin(t*3.6)+.034*lower;
        q=pivot(q,vec2(635.,400.),a);
    }
    if(sheet==6){
        float lift=1.-smoothstep(223.,308.,lamp.y);
        // Hinge about the stitched diagonal. Register the seam even as
        // the sleeve pushes the tips of the straw toward the audience.
        vec2 across=normalize(vec2(-80.,111.));
        float h=dot(q-vec2(440.,296.),across);
        float tilt=.44*reach+.12*lift;
        q+=across*h*(cos(tilt)-1.);
        depth+=h*toStage.y*sin(tilt);
    }
    if(sheet==2 || sheet==3){
        if(sheet==2)q=pivot(q,vec2(552.,243.),.023*sin(t*2.1-.73));
        // Incline the chin toward the traveller, then bow as the lamp drops.
        float nod=.018*sin(t*1.82-.38)+.011*sin(t*.72)+.030*lower
                 +.022*(1.-follow)+.017*smoothstep(438.,630.,cat.y);
        q=pivot(q,vec2(579.,319.),nod);
        q+=vec2(4.3*follow-2.1,-1.65*breath+1.7*lower);
    }
    if(sheet!=0){
        q=pivot(q,vec2(583.,396.),.004*sin(1.8*t-.68)-.009*lower);
        q+=vec2(.87*sin(t*.9),-3.25*breath+2.*lower);
    }
    world=vec3(q*toStage-vec2(0.,.15*restZ),depth);
    vec3 d=world-center;
    float c=cos(lens.x), s=sin(lens.x);
    float x=c*d.x-s*d.z, z=s*d.x+c*d.z;
    gl_Position=vec4(lens.z*x/640.,-lens.z*(d.y+lens.y*z)/360.,
                     .5-(z-lens.y*d.y)/3400.,1.);
}

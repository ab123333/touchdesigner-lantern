// Inserted into cardInk. All teaching objects stand on the leaf beside the actor.
    if(tile==-20){
        vec2 q=uv*vec2(76.,65.);
        vec3 c=vec3(.92,.53,.21);
        vec2 d=abs(q-vec2(38.,32.5));
        if(d.x>34.||d.y>29.)c=ink;
        else if(d.x>28.||d.y>23.)c=gold;
        else if(abs(d.x-.95*d.y)<4.)c=stock;
        else c*=.80+.12*sin(q.x*.48);
        if(length(d-vec2(29,23))<2.6)c=ink;
        return vec4(c,1.);
    }
    if(tile==-21){
        vec2 q=uv*vec2(82,200)-vec2(41,0);
        q.x+=sin(q.y*.09+clockS*3.)*3.;
        float seal=length(q-vec2(0,86));
        vec3 c=vec3(.79,.13,.067);
        if(seal<32.){
            if(seal>28.)c=ink;
            else if(seal>24.||abs(abs(q.x)+abs(q.y-86.)-14.)<3.)c=gold;
        }else if(abs(q.x)<14.&&q.y>abs(q.x)){
            if(abs(q.x)>11.)c=stock;
        }else return vec4(0.);
        return vec4(c,1.);
    }
    if(tile==-22){
        vec2 q=uv*vec2(163.,176.);
        float curl=mod(q.y,30.)-15.;
        float v=fract(q.x/163.+clockS*1.23+.13*floor(q.y/30.));
        float dist=length(vec2((v-.5)*120.,curl-4.*sin(q.x*.049+clockS*4.))*vec2(.092,1.));
        float edge=clamp(min(uv.x,1.-uv.x)*7.,0.,1.);
        return vec4(mix(stock,vec3(.10,.69,.74),step(3.55,dist)),edge*cover(dist-5.1)*.96);
    }
    if(tile==-23){
        vec2 q=(uv-.5)*vec2(104.,144.);
        if(abs(q.x-39.)<3.&&q.y<38.)return vec4(ink,1.);
        vec3 c=vec3(-2.);
        festivalBell(c,world(2.3,1.)+q,0,1.,flag(uAction.y,4),uAction.z,clockS);
        if(c.r<0.)return vec4(0.);
        return vec4(c,1.);
    }

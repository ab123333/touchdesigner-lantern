#pragma once
#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
#include <cstdio>
#include <limits>

// Planar bicycle with load transfer and a kinematic blend at parking speeds.
// SI units, +yaw turns right in UE. The road surface is sampled at all four tyres.
namespace Raven {
constexpr double Pi=3.141592653589793;
constexpr double Axle=1.47356, Track=.7862, Radius=.3419;
inline double Clamp(double x,double l=0,double h=1){return std::min(h,std::max(l,x));}
inline double Ease(double x,double target,double k,double dt){return target+(x-target)*std::exp(-k*dt);}
inline double Wrap(double x){return std::remainder(x,2*Pi);}
struct V{
 double x=0,y=0;
 V operator+(V b)const{return {x+b.x,y+b.y};}
 V operator-(V b)const{return {x-b.x,y-b.y};}
 V operator*(double s)const{return {x*s,y*s};}
 double Dot(V b)const{return x*b.x+y*b.y;}
 double Len()const{return std::sqrt(Dot(*this));}
 V Side()const{return {-y,x};}
 V Unit()const{return (*this)*(1./std::max(.00001,Len()));}
 double Angle()const{return std::atan2(y,x);}
};
inline V Facing(double a){return {std::cos(a),std::sin(a)};}
struct Road {
 struct Cell { float z,space; };
 int32_t w=0,h=0;
 float ox=0,oy=0,dx=0;
 std::vector<Cell> cells;
 std::vector<V> route;
 // Asphalt and solid clearance are independent. Zero is the kerb in this
 // 4 cm fixed-point mask. A walkable pavement still supports the tyres.
 std::vector<int8_t> kerbs;
 double Paving(V p)const{
    if(kerbs.empty())return At(p).space;
    double x=(p.x-ox)/dx,y=(p.y-oy)/dx;
    if(!(x>=0&&y>=0&&x<w-1&&y<h-1))return -6.;
    int i=int(x),j=int(y);x-=i;y-=j;
    const int8_t* a=&kerbs[j*w+i];
    return .04*((a[0]*(1-x)+a[1]*x)*(1-y)+(a[w]*(1-x)+a[w+1]*x)*y);
 }
 int N()const{return int(route.size());}
 V Point(int i)const{return route[(i%N()+N())%N()];}
 Cell At(V p)const{
    double x=(p.x-ox)/dx,y=(p.y-oy)/dx;
    if(!(x>=0&&y>=0&&x<w-1&&y<h-1))return {0,-6};
    int i=int(x),j=int(y);x-=i;y-=j;
    const Cell* c=&cells[j*w+i];
    auto mix=[x,y](float a,float b,float d,float e){return float(((1.-x)*a+x*b)*(1.-y)+((1.-x)*d+x*e)*y);};
    return {mix(c->z,c[1].z,c[w].z,c[w+1].z),mix(c->space,c[1].space,c[w].space,c[w+1].space)};
 }
 int Nearest(V p)const{
    int best=0;double d=1e12;
    for(int i=0;i<N();i++){auto r=Point(i)-p;if(r.Dot(r)<d){d=r.Dot(r);best=i;}}
    return best;
 }
};
struct Control{double steer=0,gas=0,brake=0;bool hand=false;};
// Only the player's analog controls need compensation for heavy springs.
// The simulation, keyboard endpoints and controller used to verify laps stay in SI units.
inline Control PadResponse(double stick,double r2,double l2,double speed,bool reverse){
    const double v=std::abs(speed);
    const double steerGain=.43-.50*Clamp((v-6.)/37.);
    const double steer=stick*(1.+steerGain*(1.-std::abs(stick)));
    auto gas=[v](double x){return x+(.30-.17*Clamp(v/29.))*x*(1.-x);};
    // Keep the 0.22 hold-to-reverse threshold fixed while improving metering
    // below it and giving a firmer mid-stroke once the brakes bite.
    auto brake=[](double x){return x+.40*x*(1.-x)*(x-.22);};
    return {steer,reverse?brake(r2):gas(r2),reverse?gas(l2):brake(l2),false};
}
// A little free travel filters hand tremor. The stick progressively takes
// priority when the player deliberately countersteers, without doubling lock.
inline double WheelSteer(double degrees, double fullLock, double stick){
    const double a=Clamp((std::abs(degrees)-1.35)/(fullLock-1.35));
    const double tilt=std::copysign(a*(1.10-.10*a),degrees);
    const double mix=Clamp((std::abs(stick)-.10)/.49);
    return tilt+(stick-tilt)*(mix*mix*(3.-2.*mix));
}
struct Car {
 V pos{};
 double yaw=0,speed=0,side=0,rate=0,lock=0,spin[4]{},patch[4]{};
 double push=0;
 double z=0,pitch=0,bank=0,heave=0,dive=0,roll=0,throttle=0,braking=0,hand=0;
 double rpm=850,change=0,slip=0,impact=0,rumble=0,absLevel=0,travel=0,hold=0,load=0,brakeLight=0;
 int gear=1;bool reverse=false;
 int bumps=0,shifts=0;
 double clearFor=1.,lastImpact=0,kerbDelay=0,kerbDrag=0,kick=0,offRoad=0;
 bool stone[4]{};
 int crossings=0;
 // Fitted to the CT5 body in axle coordinates. Corners follow the rounded
 // bumpers; the much narrower mirror caps do not make the whole car wider.
 double Clearance(const Road& road,V& contact)const{
    const V forward=Facing(yaw),across=forward.Side();
    double gap=1.e7;
    auto disc=[&](double x,double y,double radius){
       V p=pos+forward*x+across*y;
       double g=road.At(p).space-radius;
       if(g<gap){gap=g;contact=p;}
    };
    disc(-1.71,0,.86); disc(-1.45,0,.941);disc(-1.,0,.932);
    disc(-.55,0,.915);disc(-.1,0,.913);disc(.34,0,.91);
    disc(.77,0,.923);disc(1.20,0,.937);disc(1.49,0,.86);
    for(double sign:{-1.,1.}){
       disc(-2.10,.506*sign,.354);disc(-1.77,.50*sign,.43);
       disc(2.005,.49*sign,.339);disc(1.71,.5*sign,.425);
       disc(.369,.802*sign,.178);
    }
    return gap;
 }
 void Reset(const Road& road,int index){
    *this=Car{};pos=road.Point(index);
    yaw=(road.Point(index+1)-pos).Angle();
    Ground(road,1.);
 }
 void Ground(const Road& road,double dt){
    V f=Facing(yaw),r=f.Side();
    int outside=0;
    kerbDelay=std::max(0.,kerbDelay-dt);
    kerbDrag=Ease(kerbDrag,0.,16.,dt);
    kick=Ease(kick,0.,24.,dt);
    for(int k=0;k<4;k++){
       V p=pos+f*(k<2?Axle:-Axle)+r*((k&1)?Track:-Track);
       double a=road.At(p).z;
       double edge=road.Paving(p);
       bool onStone=stone[k]?edge<.041:edge<-.041;
       if(onStone!=stone[k] && dt<.1 && kerbDelay<=0. && std::abs(speed)>.64){
           // Only a tyre crossing a physical step can produce a kerb pulse.
           V dir=(f*speed+r*side).Unit();
           double step=road.At(p+dir*.345).z-road.At(p-dir*.345).z;
           if(std::abs(step)>.047){
                double intensity=Clamp((std::abs(step)-.029)*6.8)*Clamp(.16+std::abs(speed)*.071);
                rumble=std::max(rumble,intensity);
                kick=std::copysign(.022*intensity,step);
                kerbDrag=std::max(kerbDrag,intensity);
                kerbDelay=.115;++crossings;
           }
       }
       stone[k]=onStone; outside+=onStone?1:0;
       patch[k]=Ease(patch[k],a,71.,dt);
    }
    offRoad=Ease(offRoad,.25*outside,11.,dt);
    double front=(patch[0]+patch[1])*.5,rear=(patch[2]+patch[3])*.5;
    double next=(front+rear)*.5-.006;
    pitch=Clamp(std::atan2(front-rear,Axle*2),-.475,.475);
    bank=Clamp(std::atan2(patch[1]+patch[3]-patch[0]-patch[2],4*Track),-.31,.31);
    double prev=z;z=next;
    heave=Ease(heave,Clamp((prev-z)*.26+kick,-.029,.029),17.,dt);
 }
 double MaxSteer()const{return .055+.538/(1.+.0064*speed*speed);}
 void Tick(const Road& road,const Control& in,double dt){
    double v=std::abs(speed),sgn=speed<0?-1.:1.;
    const V f=Facing(yaw),r=f.Side();
    double s=in.steer;
    double aimed=MaxSteer()*(.48*s+.52*s*std::abs(s));
    // Opposite lock catches a slide faster. Smooth small corrections at speed.
    double counter=Clamp((std::abs(side)-.69)*.53)*double(side*s>0.);
    double response=(std::abs(aimed)<std::abs(lock)?20.:16.)-4.1*Clamp(v/39.)+counter*8.5;
    lock=Ease(lock,aimed,response,dt);
    hand=Ease(hand,in.hand?1.:0.,in.hand?18.:9.,dt);
    if(in.gas>.06 && speed>-.35){reverse=false;hold=0;}
    if(!reverse && in.brake>.22 && in.gas<.04 && v<.24 && hand<.1){
        hold+=dt;if(hold>.43)reverse=true;
    }else hold=0;
    if(reverse && v<.08 && in.brake<.05 && in.gas<.05)reverse=false;
    double accelInput=reverse?in.brake:in.gas, brakeInput=reverse?in.gas:in.brake;
    // Extra resolution at low pedal travel, with the original full-scale output.
    accelInput*=.79+.21*accelInput;
    brakeInput*=.72+.28*brakeInput;
    throttle=Ease(throttle,accelInput*(1.-Clamp(2.*brakeInput)),accelInput>throttle?12.8:16.,dt);
    braking=Ease(braking,brakeInput,19.,dt);
    brakeLight=Ease(brakeLight,Clamp(3.6*braking+hand),25.,dt);
    change=std::max(0.,change-dt*5.);
    const double top[]={0,14.0,23.6,33.7,44.4,57.,73.};
    int old=gear;
    if(reverse)gear=1;
    else if(gear<6 && change<.01 && v>top[gear]*(.84+.16*throttle))gear++;
    else if(gear>1 && change<.01 && v<top[gear-1]*.71)gear--;
    if(old!=gear){change=1.;shifts++;}
    rpm=Ease(rpm,Clamp(820.+(reverse?4100.*v/10.:5570.*v/top[gear])+throttle*620.,800.,6780.),16.,dt);
    double pull=reverse?-3.95:std::min(7.45,175./std::max(v,1.));
    if(!reverse&&hand<.1)pull+=Clamp(push)*6.8*Clamp((62.5-v)*.135);
    pull*=throttle*(1.-.54*change)*(1.-.82*hand);
    double decel=(.23+.0011*v*v+.32*(1.-throttle))+11.65*braking+5.7*hand;
    decel+=4.25*kerbDrag+offRoad*(.41+.0016*v*v);
    absLevel=Clamp((braking-.72)*4.)*Clamp((v-2.)*.4);
    double a=pull-9.806*std::sin(pitch)*Clamp(v*.72+throttle*2.);
    double u=speed+a*dt;
    u=std::copysign(std::max(0.,std::abs(u)-decel*dt),u);
    u=Clamp(u,-9.75,63.);
    if(std::abs(u)<.12 && throttle<.025)u=0;
    double longAccel=(u-speed)/dt;
    double steerLimit=10.7*(1.-.23*braking)*(1.-.136*offRoad);
    double frontSlip=lock*sgn-std::atan2(side+Axle*rate,std::max(v,2.));
    double rearSlip=-std::atan2(side-Axle*rate,std::max(v,2.));
    double loadF=Clamp(.52-.013*longAccel,.41,.69);
    double af=loadF*steerLimit*std::tanh(12.*frontSlip);
    double ar=(1.-loadF)*steerLimit*std::tanh(13.8*rearSlip)*(1.-.85*hand);
    double newRate=rate+((af-ar)*Axle/1.95-rate*(.86-.46*hand))*dt;
    double newSide=side+(af+ar-rate*speed)*dt;
    // Stabilise at the limit without steering towards the suggested route.
    double targetRate=u*std::tan(lock)/(2.*Axle);
    double targetSide=targetRate*Axle;
    double blend=Clamp((v-3.2)/4.8);
    double limit=(10.7+5.*hand)/std::max(7.,v);
    double assisted=Clamp(targetRate,-limit,limit);
    newRate=Ease(newRate,assisted,3.35*(1.-.79*hand),dt);
    newSide=Ease(newSide,0.,.9*(1.-.78*hand),dt);
    rate=Clamp(assisted*(1.-blend)+newRate*blend,-1.85,1.85);
    side=Clamp(targetSide*(1.-blend)+newSide*blend,-v*.59,v*.59);
    double lateral=af+ar;
    double slipDemand=Clamp((std::abs(rearSlip)-.09)*3.8+hand*.63+std::max(0.,std::abs(frontSlip)-.14)*1.4)*Clamp(v*.18);
    slip=Ease(slip,slipDemand,12.,dt);
    roll=Ease(roll,-Clamp(lateral*.00445,-.056,.056),9.3,dt);
    dive=Ease(dive,Clamp(.00322*longAccel,-.044,.028),11.2,dt);
    load=Ease(load,longAccel,6.,dt);
    impact=std::max(0.,impact-4.6*dt);
    rumble=std::max(0.,rumble-8.*dt);
    V oldPos=pos;double oldYaw=yaw;
    yaw=Wrap(yaw+rate*dt);speed=u;
    V movement=(f*speed+r*side)*dt;
    pos=pos+movement;
    // At 120 Hz a vehicle advances at most 0.525 m per step.
    double nearest=1e8;
    for(int iter=0;iter<6;iter++){
       V corner; double spare=Clearance(road,corner);
       nearest=std::min(nearest,spare);
       if(spare>=0)break;
       double b=.28;
       V g=V{road.At(corner+V{b,0}).space-road.At(corner-V{b,0}).space,road.At(corner+V{0,b}).space-road.At(corner-V{0,b}).space}.Unit();
       if(g.Len()<.45 || iter==5){
          pos=oldPos;yaw=oldYaw;speed=0;rate=0;side=0;break;
       }
       auto vel=f*speed+r*side;
       double closing=std::max(0.,-vel.Dot(g));
       pos=pos+g*(-spare+.012);
       if(closing>.2){
           if(clearFor>.17 || closing>lastImpact+2.5){
              ++bumps;impact=std::max(impact,Clamp(.175+closing*.067));
              lastImpact=closing;
           }
           clearFor=0;
           vel=vel+g*(closing*1.09);
           double drag=Clamp(1.-closing*.014,.81,.998);
           speed=vel.Dot(f)*drag;side=vel.Dot(r)*drag;
           rate*=.56;
           yaw=Wrap(yaw+Clamp((corner-pos).Dot(f)*r.Dot(g)*.014,-.026,.026));
       }
    }
    if(nearest>.09)clearFor+=dt;

    for(int k=0;k<4;++k){
       double along=(speed-rate*((k&1)?Track:-Track));
       if(k>=2)along*=1.-hand;
       spin[k]=Wrap(spin[k]+along*dt/Radius);
    }
    travel+=(pos-oldPos).Len();
    Ground(road,dt);
 }
};
}

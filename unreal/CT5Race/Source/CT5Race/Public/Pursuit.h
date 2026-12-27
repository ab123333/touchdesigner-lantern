#pragma once
#include "CT5Route.h"
#include <algorithm>
#include <cmath>

// A race against two pace cars. Distances are directed arc lengths, in metres.
// The AI and road pickup tests use the surveyed line, including its Z coordinate.
namespace LanternRace
{
inline double sat(double x){return (std::max)(0.,(std::min)(1.,x));}
inline double toward(double x,double y,double step){return x+std::clamp(y-x,-step,step);}
inline double wrap(double x,double n){return x-n*std::floor((x+.5*n)/n);}
struct Driver
{
    double s=0., lane=0., speed=0., brake=0., steer=0., wheels=0., rate=0.;
    bool wasAhead=true;
};
struct State
{
    Driver cars[2]{};
    bool active=false, following=false, burst=false;
    double charge=0., power=0., travel=0., last=0., flash=0., safe=0.;
    double center=0., radius=0., lane=0., span=0., reach=0., entry=0., lastGap=0.;
    double contact=0., duelEnd=0., elapsed=0., cue=0.;
    int course=-1, chain=0, perfect=0, pickups=0, passes=0, place=3, event=0;
    int bumps=0, next=0, count=0, finish=0, laps=0;
    bool ready=false;
    static CT5Route::Vec perpendicular(CT5Route::Vec v){return CT5Route::Vec{-v.y,v.x,0}.unit();}
    void signal(int k){event=k;flash=1.26;}
    double gateSide(int i) const
    {
        // Small city roads use a slalom within the surveyed lane width.
        int j=(i%count)%6;
        return (j==0||j==3||j==4?-1.:1.)*(course==3?2.82:1.41);
    }
    void setGate()
    {
        center=entry+next*span;
        lane=gateSide(next);
    }
    void start(const CT5Route::Session& race,double offset,bool compete=true)
    {
        *this=State{};
        const auto& r=race.State();
        course=r.route;
        active=compete&&r.valid&&r.length>=150.;
        if(!active)return;
        last=offset;
        radius=course==3?2.24:1.17;
        count=std::max(2,int(std::round(r.length/(course==3?178.:88.))));
        span=r.length/count;
        entry=span*.63;
        next=std::max(0,int(std::ceil((offset+10.-entry)/span)));
        travel=offset;
        setGate();
        reach=center-travel;
        for(int i=0;i<2;i++){
            auto& v=cars[i];
            v.s=offset+(i?23.:10.5);
            v.lane=(i?1.:-1.)*(course==3?1.56:1.21);
        }
        ready=true;
    }
    static double limit(const CT5Route::Session& race,double s,double v,int k)
    {
        // Look ahead far enough to slow before the apex, then accelerate out.
        double top=race.State().route==3?(k?54.9:43.2):(k?28.61:23.1);
        double grip=k?8.38:6.42;
        const double ds=race.State().route==3?7.:3.1;
        auto a=race.At(s-ds).position, b=race.At(s).position;
        for(double d=0.;d<25.+.087*v*v;d+=ds)
        {
            auto c=race.At(s+d+ds).position;
            const double bend=((c-b).unit()-(b-a).unit()).length()/ds;
            top=(std::min)(top,std::sqrt(grip/(std::max)(bend,.00001)+14.*(std::max)(d-ds,0.)));
            a=b; b=c;
        }
        return (std::max)(6.5,top);
    }
    double distanceTo(int i,double length) const{return wrap(cars[i].s-travel,length);}
    void update(const CT5Route::Session& race,CT5Route::Vec p,double speed,
                int hits,double dt,bool boost,bool braking)
    {
        if(!active||!ready||dt<=0.||dt>.2)return;
        const auto& r=race.State();
        if(course!=r.route||!r.valid){active=false;return;}
        const auto loc=race.At(r.metres);
        const double lateral=(p-loc.position).dot(perpendicular(loc.forward));
        const double ds=wrap(r.metres-last,r.length);
        const bool continuous=std::abs(ds)<(std::abs(speed)+14.)*dt+1.5;
        // Returning to the road after R is an out-lap. The official lap timer
        // remains strict, but the local slalom and drafting challenge resume.
        const bool moving=r.onRoute&&!r.wrongWay&&continuous&&speed>3.&&ds>=0.;
        const bool forward=moving&&ds>0.;
        const double old=travel;
        if(continuous)travel+=ds;
        else travel+=wrap(r.metres-travel,r.length);
        last=r.metres;
        elapsed+=dt;
        if(flash>0.)flash-=dt;
        if(cue>0.)cue-=dt;
        if(safe>0.)safe-=dt;
        if(duelEnd>0.)duelEnd-=dt;
        const bool crash=hits!=bumps;
        if(crash||!continuous){
            chain=0; charge=(std::max)(0.,charge-.21);flash=0.; safe=1.2;burst=false;
        }
        bumps=hits;
        if(travel>=center){
            const double fraction=ds>0.?sat((center-old)/ds):0.;
            const double error=std::abs(lastGap+(lateral-lastGap)*fraction-lane);
            if(forward&&old<center&&error<=radius&&safe<=0.){
                pickups++;chain++;
                const bool exact=error<=radius*.37;
                if(exact)perfect++;
                charge=sat(charge+(exact?.64:.43)+.06*(std::min)(chain-1,3));
                signal(exact?2:1);
                cue=.18;
            }else chain=0;
            next+=1+int((travel-center)/span);
            setGate();
        }
        reach=center-travel;
        lastGap=lateral;
        contact=0.; following=false;
        for(int i=0;i<2;++i){
            auto& v=cars[i];
            const double gap=distanceTo(i,r.length);
            const double centerline=course==3?1.57:1.15;
            const double sign=i==0?-1.:1.;
            const auto front=race.At(v.s);
            const auto look=race.At(v.s+(course==3?29.:14.));
            const double bend=front.forward.x*look.forward.y-front.forward.y*look.forward.x;
            double target=sign*(centerline+(course==3?.54:.24)*std::sin(.016*v.s+i*1.8));
            if(std::abs(gap)>18.)target+=std::clamp(1.13*bend,-.51,.51);
            // Yield space on a contested lane instead of following a scripted rail.
            if(std::abs(gap)<12.&&std::abs(lateral-v.lane)<2.48){
                const double avoid=v.lane>=lateral?1.:-1.;
                target=std::clamp(lateral+avoid*2.5,course==3?-5.1:-2.,course==3?5.1:2.);
            }
            const auto& peer=cars[1-i];
            double cap=limit(race,v.s,v.speed,i);
            const double peerGap=wrap(peer.s-v.s,r.length);
            if(std::abs(peerGap)<10.&&std::abs(v.lane-peer.lane)<2.5)target=sign*(course==3?2.7:1.7);
            if(-gap>0.&&-gap<10.&&std::abs(lateral-v.lane)<2.17)cap=(std::min)(cap,(std::max)(0.,speed+(-gap-6.)*2.));
            const double prev=v.speed;
            const double push=i?7.09*std::clamp(1.42-v.speed*.019,.321,1.):5.79*std::clamp(1.377-v.speed*.021,.25,1.);
            if(elapsed>.15+i*.133)v.speed=toward(v.speed,cap,dt*(v.speed>cap?8.4:push));
            v.brake=toward(v.brake,prev>v.speed?1.:0.,dt*5.5);
            double prior=v.lane;
            v.lane=toward(v.lane,target,dt*(std::min)(2.87,v.speed*.15));
            v.rate=toward(v.rate,(v.lane-prior)/dt,dt*9.);
            v.steer=std::clamp(.25*bend+.04*v.rate,-.32,.32);
            v.s+=v.speed*dt;
            v.wheels+=v.speed*dt/.342;
            const double side=std::abs(lateral-v.lane);
            if(moving&&speed>9.&&gap>=4.85&&gap<32.&&side<1.67&&safe<=0.){
                following=true;
            }
            if(gap>6.&&gap<60.&&moving&&v.s>travel)v.wasAhead=true;
            if(gap< -3.1&&gap> -20.&&v.wasAhead){
                v.wasAhead=false;
                if(forward&&safe<=0.&&speed>8.&&v.s-old> -7.){
                    ++passes;
                    charge=sat(charge+.19);
                    signal(3);
                    cue=.24;
                }
            }
            // A bumper only limits speed on the same carriageway. Side passes stay clear.
            if(moving&&gap>1.5&&gap<5.25&&side<1.88&&speed>v.speed){
                contact=(std::max)(contact,speed-v.speed+1.);
                safe=.68;
            }
        }
        place=1+int(cars[0].s>travel)+int(cars[1].s>travel);
        if(r.finished&&r.laps>laps){
            finish=place;duelEnd=5.;laps=r.laps;
            // Keep physical gaps for the rolling start, convert lap time deficit
            // to a fresh handicap only on the far side of the circuit.
            for(auto& car:cars){
                if(std::abs(car.s-travel)>.5*r.length)
                    car.s=travel+wrap(car.s-travel,r.length);
                car.wasAhead=car.s>travel+3.;
            }
        }
        if(!moving||braking||safe>0.||!boost||charge<.0001)burst=false;
        else if(charge>=.16||burst)burst=true;
        if(burst)charge=sat(charge-dt*.34);
        else if(following)charge=sat(charge+dt*.44);
        power=toward(power,burst?1.:0.,dt*(burst?5.:9.));
    }
};
}

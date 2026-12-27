#pragma once

#include <cmath>

// SI vehicle state in, normalized DualSense requests out. No engine, OS or HID
// dependencies. The hand motors are event driven; pedal resistance is separate.
namespace CT5Pad
{
    struct Demand
    {
        float Left=0.f, Right=0.f;
        float Gas=0.f, Brake=0.f, ABS=0.f;
        bool Reverse=false;
        bool Push=false; // identifies a delivered torque pulse in the software replay
    };

    class PedalFeel
    {
        struct Edge
        {
            bool Latched=false;
            double Quiet=0.;
            bool Rise(double Value,double Threshold,double Release,double Rearm,double Dt)
            {
                if(Value < Release)
                {
                    Quiet+=Dt;
                    if(Quiet >= Rearm) Latched=false;
                }
                else Quiet=0.;
                if(Latched || Value<Threshold) return false;
                Latched=true;
                return true;
            }
        };
        bool Ready=false;
        int Changes=0, Contacts=0;
        Edge Kerb, Slide, AbsEdge;
        double GearAge=1., HitAge=1., KerbAge=1., SlideAge=1., AbsAge=1.;
        double PushAge=1., Pending=0., GasBase=0., KickLevel=0.;
        Edge Launch;
        bool WasReverse=false;
        float Impact=0.f, KerbLevel=0.f;

        static float Unit(double X){return X>0. ? (X<1. ? static_cast<float>(X):1.f):0.f;}
        static double Age(double T,double Dt){return T<1. ? T+Dt:1.;}
        // A quick roll-on or a standing start opens one short opportunity.
        // Delay the pulse until the drivetrain actually accelerates the car.
        template<class Vehicle>
        void ObserveDrive(const Vehicle& Car, double Dt, double Gas, double Brake)
        {
            PushAge=Age(PushAge,Dt);
            Pending-=Dt;
            const double Rise=Gas-GasBase;
            GasBase+=Rise*(1.-std::exp(-(Rise<0.?16.:4.)*Dt));
            const bool Start=Launch.Rise(Gas,.28,.16,.13,Dt);
            const bool Cancel=Car.reverse || WasReverse!=Car.reverse ||
                Brake>.085 || Car.hand>.12 || Gas<.17 || HitAge<.16;
            WasReverse=Car.reverse;
            if(Cancel)
            {
                Pending=0.;
                if(PushAge<.19)PushAge=.19;
                return;
            }
            if(PushAge>.60 && (Start || (Rise>.285 && Gas>.48)))Pending=.32;
            if(Pending>0. && Car.speed>.12 && Car.load>.58 && Car.throttle>.15)
            {
                KickLevel=(.30+.44*Unit((Gas-.18)/.82)+.26*Unit(Car.load/5.5))
                    *(1.-.30*Unit(Car.speed/48.));
                PushAge=0.;
                Pending=0.;
            }
        }
    public:
        void Reset(){ *this=PedalFeel{}; }

        template <class Vehicle>
        Demand Update(const Vehicle& Car,double Dt,float R2,float L2)
        {
            if(!(Dt>0. && Dt<=.25)){Reset();return {};}
            const double Speed=std::fabs(Car.speed);
            const float Gas=Car.reverse ? L2:R2;
            const float Brake=Car.reverse ? R2:L2;
            const float Abs=Brake>.04f && Speed>2. ? Unit(Car.absLevel):0.f;

            // Preload both mechanisms while driving, even at zero input. Do
            // not cycle the servos on every lift, shift or sustained press.
            Demand Out{};
            Out.Reverse=Car.reverse;
            Out.Gas=1.f;
            Out.Brake=1.f;
            Out.ABS=Abs>.08f ? Abs:0.f;

            if(!Ready)
            {
                // Suppress historical state when connecting, unpausing or
                // re-enabling feedback. Fresh event edges must follow.
                Ready=true; Changes=Car.shifts; Contacts=Car.bumps;
                GasBase=Gas;WasReverse=Car.reverse;Launch.Latched=Gas>.16;
                Kerb.Latched=Car.rumble>.09;
                Slide.Latched=Car.slip>.08;
                AbsEdge.Latched=Abs>.04;
                return Out;
            }
            GearAge=Age(GearAge,Dt); HitAge=Age(HitAge,Dt);
            KerbAge=Age(KerbAge,Dt); SlideAge=Age(SlideAge,Dt); AbsAge=Age(AbsAge,Dt);
            if(Car.shifts>Changes && Speed>1.) GearAge=0.;
            if(Car.bumps>Contacts)
            {
                HitAge=0.; Impact=.32f+.68f*Unit(Car.impact);
            }
            Changes=Car.shifts; Contacts=Car.bumps;
            if(Kerb.Rise(Speed>2. ? Car.rumble:0.,.19,.06,.18,Dt))
            {
                KerbAge=0.; KerbLevel=.32f+.28f*Unit(Car.rumble);
            }
            if(Slide.Rise(Speed>3. ? Car.slip:0.,.22,.08,.23,Dt)) SlideAge=0.;
            if(AbsEdge.Rise(Abs,.11,.04,.16,Dt)) AbsAge=0.;

            ObserveDrive(Car,Dt,Gas,Brake);

            // Crash can stop the car instantly. All other effects require motion.
            if(HitAge<.16)
            {
                Out.Left=Impact*Unit(1.-HitAge/.16);
                if(HitAge<.052) Out.Right=.74f*Impact;
                return Out;
            }
            if(Speed<=.12) return Out;
            if(AbsAge<.332 && Abs>.08f)
            {
                // Four short pulses, then the brake trigger alone continues ABS.
                if(std::fmod(AbsAge,.091)<.038) Out.Right=.28f+.32f*Abs;
                return Out;
            }
            if(KerbAge<.12)
            {
                if(KerbAge<.037) Out.Left=KerbLevel;
                else if(KerbAge>=.068 && KerbAge<.108) Out.Right=KerbLevel*.84f;
                return Out;
            }
            if(SlideAge<.186)
            {
                if(std::fmod(SlideAge,.068)<.037)
                    Out.Right=.48f*Unit(1.-.56*SlideAge/.186);
                return Out;
            }
            if(GearAge<.069)
            {
                Out.Left=GearAge<.041 ? .47f:.22f;
                if(GearAge<.028) Out.Right=.15f;
                return Out;
            }
            if(PushAge<.19)
            {
                // One low-frequency kick with a short leading edge on the
                // other grip. No RPM component or retrigger on a held pedal.
                const double Tail=Unit((.19-PushAge)/.135);
                const double Attack=.78+.22*Unit(PushAge/.025);
                Out.Left=Unit(KickLevel*Attack*Tail);
                Out.Right=Unit(.47*KickLevel*(1.-PushAge/.074));
                Out.Push=Out.Left>0.f;
            }
            return Out;
        }
    };
}

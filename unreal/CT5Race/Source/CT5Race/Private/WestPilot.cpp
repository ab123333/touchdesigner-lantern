#include "WestPilot.h"

#include "CT5Body.h"
#include "CT5Dash.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/SceneComponent.h"
#include "Engine/HitResult.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

DEFINE_LOG_CATEGORY_STATIC(LogWestPilot, Log, All);

namespace CT5West
{
    constexpr double Dt=1./120.;
    constexpr double Sink=.006;
    static CT5Route::Vec Position(const Raven::Car& C) { return {C.pos.x,C.pos.y,C.z+Sink}; }
    static CT5Route::Vec Heading(const Raven::Car& C) { return {std::cos(C.yaw),std::sin(C.yaw),0.}; }
    static FVector World(const Raven::Car& C) { return FVector(C.pos.x,C.pos.y,C.z)*100.; }
    static FQuat Basis(const Raven::Car& C,bool Lean=false)
    {
        const auto F=Raven::Facing(C.yaw);
        return FRotationMatrix::MakeFromXY(
            FVector(F.x,F.y,std::tan(C.pitch+(Lean?C.dive:0.))),
            FVector(-F.y,F.x,std::tan(C.bank+(Lean?C.roll:0.)))).ToQuat();
    }
    static Raven::V Patch(const Raven::Car& C,int K)
    {
        const auto F=Raven::Facing(C.yaw);
        return C.pos+F*(K<2?Raven::Axle:-Raven::Axle)+F.Side()*((K&1)?Raven::Track:-Raven::Track);
    }
}

FWestPilot::~FWestPilot() { Close(); }

bool FWestPilot::Start(AActor* Vehicle, ACameraActor* Camera, APlayerController* PC,
                       FCT5Body* Body, bool bAutomated)
{
    Close();
    if(!IsValid(Vehicle)||!Vehicle->GetRootComponent()||!Vehicle->GetWorld()||
        !IsValid(Camera)||!IsValid(PC)||!Race.State().valid)
        return false;
    Root=Vehicle;
    Eye=Camera;
    Controller=PC;
    Visuals=Body;
    Automated=bAutomated;
    Paused=Lost=WasConnected=WheelOn=false;
    WheelGain=0; WheelZero=0.;
    LastButtons=UnsupportedSteps=CameraRetractions=0;
    HadFocus=FApp::HasFocus();
    Clock=NoticeUntil=0.;
    Notice.Reset();
    const TCHAR* Cmd=FCommandLine::Get();
    Solo=FParse::Param(Cmd,TEXT("WestSolo"))||FParse::Param(Cmd,TEXT("WestOrbitTake"));
    MapOn=!FParse::Param(Cmd,TEXT("NoHUD"));
    FeedbackOn=!FParse::Param(Cmd,TEXT("NoPadFX"));
    Pad.SetMotorsEnabled(!FParse::Param(Cmd,TEXT("NoPadMotors")));
    // The SI integrator needs a local tangent for its trial step. No old-city
    // data or obstacle mask is ever loaded. Only Chaos queries commit motion.
    Tangent.w=Tangent.h=2;
    Tangent.dx=8.f;
    Tangent.cells.resize(4);
    if(!Reset(true))
    {
        Close();
        return false;
    }
    if(!Automated)
    {
        PC->bShowMouseCursor=false;
        PC->SetInputMode(FInputModeGameOnly());
    }
    PC->SetViewTarget(Camera);
    Sound.Start(Vehicle);
    UpdateHud();
    UE_LOG(LogWestPilot,Display,TEXT("CT5 ground at %.2f %.2f %.2f m, yaw %.1f, route %d, %.1f m, auto %d"),
        Car.pos.x,Car.pos.y,Car.z,FMath::RadiansToDegrees(Car.yaw),Race.State().route,Race.State().length,int32(Automated));
    return true;
}

void FWestPilot::Close()
{
    if(auto* Dash=Hud.Get(); Dash&&Dash->Race==&Race) Dash->Race=nullptr;
    ClearField();
    Hud.Reset();
    Pad.Close();
    Sound.Close();
    Root.Reset();
    Eye.Reset();
    Controller.Reset();
    Visuals=nullptr;
}

void FWestPilot::Mute()
{
    Pad.Feedback(0,0,0,0,0);
    Sound.Update(0.f,800.f,0.f,0.f,0.f,0.f,0.f,true);
    Accumulator=0.;
}

void FWestPilot::Announce(const TCHAR* Message)
{
    Notice=Message;
    NoticeUntil=Clock+1.8;
}

void FWestPilot::UpdateHud()
{
    auto* PC=Controller.Get();
    auto* Dash=PC?Cast<ACT5Dash>(PC->GetHUD()):nullptr;
    if(auto* Prior=Hud.Get(); Prior&&Prior!=Dash&&Prior->Race==&Race) Prior->Race=nullptr;
    Hud=Dash;
    if(!Dash)return;
    Dash->Race=&Race;
    Dash->Duel=Duel;
    Dash->Gear=Car.reverse?-1:Car.gear;
    Dash->SpeedKmh=Car.speed*3.6;
    Dash->Rpm=Car.rpm;
    Dash->Visible=MapOn;
    Dash->Paused=Paused;
    Dash->Connected=!Automated&&Pad.Connected;
    Dash->WheelDegrees=WheelOn&&Pad.MotionReady?(WheelGain==1?25:WheelGain==2?50:35):0;
    Dash->WheelPosition=Dash->WheelDegrees?float(Raven::Clamp((Pad.RollDegrees-WheelZero)/Dash->WheelDegrees,-1.,1.)):0.f;
    Dash->Haptics=FeedbackOn;
    Dash->Motors=Pad.AreMotorsEnabled();
    Dash->Lost=Lost;
    Dash->Handbrake=Car.hand>.2;
    Dash->AbsActive=Car.absLevel>.08;
    Dash->Sliding=Car.slip>.22;
    Dash->Lights=GreenAt<0.||Clock>=GreenAt+1.?0:
        Clock>=GreenAt?-1:FMath::Clamp(FMath::CeilToInt32(GreenAt-Clock),1,3);
    Dash->PositionM=CT5West::World(Car)*.01;
    Dash->Forward=FVector(std::cos(Car.yaw),std::sin(Car.yaw),0.);
    if(Clock<NoticeUntil) Dash->Notice=Notice;
    else Dash->Notice.Reset();
}

bool FWestPilot::Reset(bool ToStart)
{
    using namespace CT5West;
    if(!Root.IsValid()||!Eye.IsValid()||!Race.State().valid)return false;
    // Recovering while staged must not allow an early launch.
    if(Race.State().route==CT5Route::ApexCircuit&&GreenAt>Clock)ToStart=true;
    Pad.Feedback(0,0,0,0,0);
    const Raven::Car Saved=Car;
    const auto Origin=ToStart?Race.At(0.):Race.Project(Position(Car),Heading(Car));
    if(!Origin.valid)return false;
    FContact Last[4];
    for(int K=0;K<4;++K) Last[K]=Tyres[K];
    // Follow this route on the correct storey. No vertical search from sky,
    // no nearest-in-XY teleport through an underpass or into a parked car.
    for(double Delta:{0.,-2.,-4.,-7.,-10.,2.,4.,7.,10.})
    {
        const auto P=Race.At(Origin.metres+Delta);
        Car={};
        Car.pos={P.position.x,P.position.y};
        Car.yaw=std::atan2(P.forward.y,P.forward.x);
        Car.z=P.position.z-Sink;
        Car.pitch=std::asin(Raven::Clamp(P.forward.z,-.45,.45));
        const Raven::Car Trial=Car;
        if(!Ground(Trial,true)) continue;
        FHitResult Hit;
        if(Sweep(Car,Car,Hit,true)) continue;
        Race.Reset(ToStart&&Delta==0.,Position(Car),Heading(Car));
        Duel.start(Race,Race.State().metres,!Solo);
        BoostHeld=false;
        MoveField();
        GreenAt=ToStart&&Delta==0.&&(!Automated||FParse::Param(FCommandLine::Get(),TEXT("WestShowGrid")))&&Race.State().route==CT5Route::ApexCircuit?Clock+3.:-1.;
        NoticeUntil=0.;
        Accumulator=KeySteer=Look=0.;
        Cut=true;
        Pose(0.,false);
        UpdateHud();
        return true;
    }
    Car=Saved;
    for(int K=0;K<4;++K) Tyres[K]=Last[K];
    Announce(TEXT("ROAD NOT CLEAR"));
    UE_LOG(LogWestPilot,Warning,TEXT("No supported, clear CT5 spawn near %.2f %.2f %.2f m, route %d"),
        Origin.position.x,Origin.position.y,Origin.position.z,Race.State().route);
    return false;
}

Raven::Control FWestPilot::ReadControls(double Dt,double& Pan,bool& Back)
{
    APlayerController* PC=Controller.Get();
    Pad.Poll();
    const int32 Now=(Pad.Options?1:0)|(Pad.Cross?2:0)|(Pad.Triangle?4:0)|(Pad.Touch?8:0)|
        (Pad.Circle?16:0)|(Pad.R1?32:0)|(Pad.Up?64:0)|(Pad.Down?128:0)|
        (Pad.GyroToggle?256:0)|(Pad.GyroGain?512:0)|(Pad.Recenter?1024:0)|(Pad.Solo?2048:0);
    const int32 Edge=(WasConnected&&Pad.Connected&&HadFocus)?(Now&~LastButtons):0;
    LastButtons=Now;
    const bool Focus=FromTD?TDFocus:FApp::HasFocus(), Disconnected=WasConnected&&!Pad.Connected;
    if(Disconnected)WheelOn=false;
    if(Disconnected||(!Focus&&HadFocus))
    {
        Paused=true;
        Lost=Disconnected||Lost;
    }
    HadFocus=Focus;
    WasConnected=Pad.Connected;
    if(!Focus||Disconnected)return {};

    const auto Bit=[](const FKey& K)->uint32
    {
        if(K==EKeys::W)return 1u; if(K==EKeys::S)return 2u;
        if(K==EKeys::A)return 4u; if(K==EKeys::D)return 8u;
        if(K==EKeys::SpaceBar)return 16u; if(K==EKeys::Q)return 32u;
        if(K==EKeys::E)return 64u; if(K==EKeys::B)return 128u;
        if(K==EKeys::C)return 256u; if(K==EKeys::R)return 512u;
        if(K==EKeys::H)return 1024u; if(K==EKeys::M)return 2048u;
        if(K==EKeys::V)return 4096u; if(K==EKeys::F)return 8192u;
        if(K==EKeys::P)return 16384u; if(K==EKeys::Home)return 32768u;
        if(K==EKeys::LeftShift)return 65536u; if(K==EKeys::Tab)return 131072u;
        return 0;
    };
    auto Held=[PC,this,&Bit](const FKey& K){return FromTD?(TDHeld&Bit(K))!=0:PC->IsInputKeyDown(K);};
    auto Press=[PC,this,&Bit](const FKey& K){return FromTD?(TDEdge&Bit(K))!=0:PC->WasInputKeyJustPressed(K);};
    BoostHeld=Held(EKeys::LeftShift)||Held(EKeys::RightShift)||(Pad.Connected&&Pad.Boost);
    if((Edge&2048)||Press(EKeys::Tab)){
        Solo=!Solo;
        if(!Reset(true))Solo=!Solo;
        Announce(Solo?TEXT("SOLO  /  TIME TRIAL"):TEXT("PURSUIT  /  THREE CARS"));
    }
    if((Edge&1)||Press(EKeys::P)||Press(EKeys::Escape)) { Paused=!Paused; Lost=false; }
    if((Edge&8)||Press(EKeys::H)) MapOn=!MapOn;
    if((Edge&32)||Press(EKeys::F))
    {
        FeedbackOn=!FeedbackOn;
        Announce(FeedbackOn?TEXT("HAPTICS ON"):TEXT("HAPTICS OFF"));
    }
    if((Edge&128)||Press(EKeys::V))
    {
        Pad.SetMotorsEnabled(!Pad.AreMotorsEnabled());
        Announce(Pad.AreMotorsEnabled()?TEXT("MOTORS + PEDALS"):TEXT("PEDALS ONLY"));
    }
    if((Edge&64)||Press(EKeys::M))
    {
        const int Current=Race.State().route;
        const int Next=Race.NextRoute();
        if(Next!=Current)
        {
            auto Saved=Race;
            Race.Select(Next);
            if(!Reset(true)) Race=std::move(Saved);
            else if(Next!=CT5Route::ApexCircuit)
                Announce(Next==2?TEXT("MARKET STREET"):Next==1?TEXT("SWITCHBACK"):TEXT("WEST LOOP"));
        }
    }
    constexpr double Ranges[3]={35.,25.,50.};
    if(Edge&256)
    {
        WheelOn=!WheelOn&&Pad.MotionReady;
        WheelZero=Pad.RollDegrees;
        Announce(!Pad.MotionReady?TEXT("GYRO NOT READY"):!WheelOn?TEXT("GYRO OFF"):
            WheelGain==0?TEXT("GYRO ON 35 DEG"):WheelGain==1?TEXT("GYRO ON 25 DEG"):TEXT("GYRO ON 50 DEG"));
    }
    else if(Edge&512)
    {
        WheelGain=(WheelGain+1)%3;
        Announce(WheelGain==0?TEXT("GYRO 35 DEG"):WheelGain==1?TEXT("GYRO 25 DEG"):TEXT("GYRO 50 DEG"));
    }
    else if((Edge&1024)&&WheelOn&&Pad.MotionReady)
    {
        WheelZero=Pad.RollDegrees;
        Announce(TEXT("GYRO CENTERED"));
    }
    if((Edge&2)||Press(EKeys::C)) { ViewMode=(ViewMode+1)%3; Cut=true; }
    if((Edge&4)||Press(EKeys::R)) Reset(false);
    if((Edge&16)||Press(EKeys::Home)) Reset(true);
    if(Paused)return {};
    const double Keys=double(Held(EKeys::D)||Held(EKeys::Right))-double(Held(EKeys::A)||Held(EKeys::Left));
    const double Rise=10.5-2.5*Raven::Clamp(std::abs(Car.speed)/43.);
    KeySteer=Raven::Ease(KeySteer,Keys,Keys==0.?17.:KeySteer*Keys<0.?15.:Rise,Dt);
    const double Axis=WheelOn&&Pad.MotionReady ?
        Raven::WheelSteer(Pad.RollDegrees-WheelZero,Ranges[WheelGain],Pad.Steer):Pad.Steer;
    auto In=Raven::PadResponse(Axis,Pad.Throttle,Pad.Brake,Car.speed,Car.reverse);
    In.steer=Raven::Clamp(In.steer+KeySteer,-1.,1.);
    if(Held(EKeys::W)||Held(EKeys::Up)) In.gas=1.;
    if(Held(EKeys::S)||Held(EKeys::Down)) In.brake=1.;
    In.hand=Held(EKeys::SpaceBar)||Pad.Square;
    Pan=Raven::Clamp(Pad.Look+double(Held(EKeys::E))-double(Held(EKeys::Q)),-1.,1.);
    Back=Pad.L1||Held(EKeys::B);
    return In;
}

Raven::Control FWestPilot::Follow() const
{
    using namespace Raven;
    const auto Here=Race.Project(CT5West::Position(Car),CT5West::Heading(Car));
    if(!Here.valid)return {0.,0.,0.,true};
    auto Point=[&](double Offset)
    {
        const auto P=Race.At(Here.metres+Offset).position;
        return V{P.x,P.y};
    };
    // Pure pursuit and the inverse of the player's nonlinear steering curve.
    // Distances, including curvature samples, are independent of CSV spacing.
    const double Speed=FMath::Max(0.,Car.speed);
    // Pure pursuit rotates about the rear axle. Using the body centre here
    // cuts too far inside compact right-angle junctions.
    const V Rel=Point(2.4+.37*Speed)-Car.pos+Facing(Car.yaw)*Axle;
    const double Curvature=2.*Facing(Car.yaw).Side().Dot(Rel)/FMath::Max(1.,Rel.Dot(Rel));
    const double Want=std::atan(2.*Axle*Curvature)*(1.+.36*Clamp((Speed-4.)/9.));
    const double Ratio=Clamp(std::abs(Want)/Car.MaxSteer());
    const double Axis=std::copysign((std::sqrt(.48*.48+2.08*Ratio)-.48)/1.04,Want);
    double Desired=Clamp(CruiseMps,1.,63.);
    const double Grip=Clamp(CornerGrip,1.,9.);
    const double Decel=Clamp(BrakeAccel,1.,10.);
    const double Horizon=FMath::Min(Race.State().length*.75,24.+Speed*Speed/(2.*Decel)+Speed*.5);
    constexpr double Pitch=2.75;
    V Prev=Point(-2.*Pitch), Mid=Point(-Pitch);
    for(double D=-Pitch;D<Horizon;D+=Pitch)
    {
        const V Next=Point(D+Pitch);
        const double Bend=((Next-Mid).Unit()-(Mid-Prev).Unit()).Len()/Pitch;
        const double Room=FMath::Max(0.,D-4.-Speed*.18);
        Desired=FMath::Min(Desired,std::sqrt(Grip/FMath::Max(Bend,.00001)+2.*Decel*Room));
        Prev=Mid;
        Mid=Next;
    }
    const double Error=Desired-Speed;
    return {Axis,Clamp(.18+Error*.46),Clamp(-Error*.51),false};
}

void FWestPilot::Tick(float Dt,const Raven::Control* Override)
{
    using namespace Raven;
    if(!Root.IsValid()||!Eye.IsValid()||!Controller.IsValid()||!Root->GetWorld())
    {
        Close();
        return;
    }
    if(!FMath::IsFinite(Dt)||Dt<=0.f)
    {
        Mute();
        return;
    }
    const double FrameDt=FMath::Min(double(Dt),.1);
    double Pan=AutoLook;
    bool Back=AutoBack;
    Control In;
    if(!Automated) In=ReadControls(FrameDt,Pan,Back);
    if(Paused||(!Automated&&!HadFocus))
    {
        Mute();
        UpdateHud();
        return;
    }
    if(Override) In=*Override;
    Look=Ease(Look,Clamp(Pan,-1.,1.)*Pi,7.6,FrameDt);
    const bool WasStaged=GreenAt>Clock;
    Clock+=FrameDt;
    // Count down on the same unpaused clock as the vehicle. If a frame
    // straddles green, only the time after the lights change can move the car.
    double DriveDt=FrameDt;
    if(WasStaged)
    {
        if(Clock<GreenAt)
        {
            Car.rpm=Ease(Car.rpm,850.+2750.*In.gas,7.,FrameDt);
            Pose(FrameDt,Back);
            if(FeedbackOn&&Pad.Connected&&!Override) Pad.DriveFeedback(Car,FrameDt);
            else Pad.Feedback(0,0,0,0,0);
            Sound.Update(float(FrameDt),float(Car.rpm),0.f,float(In.gas),0.f,0.f,0.f,false);
            UpdateHud();
            return;
        }
        Race.ReleaseGrid();
        DriveDt=Clock-GreenAt;
    }
    Accumulator+=DriveDt;
    int Steps=0;
    while(Accumulator>=CT5West::Dt-1.e-9)
    {
        Step(Automated&&!Override?Follow():In);
        Accumulator-=CT5West::Dt;
        ++Steps;
    }
    if(Steps>0) Race.Update(CT5West::Position(Car),CT5West::Heading(Car),Car.speed,Steps*CT5West::Dt);
    if(Steps>0&&Duel.active){
        Duel.update(Race,CT5West::Position(Car),Car.speed,Car.bumps,Steps*CT5West::Dt,
                    BoostHeld&&Car.throttle>.1,Car.hand>.15||Car.braking>.06);
        if(Duel.contact>0.)Car.speed=FMath::Max(0.,Car.speed-Duel.contact);
        MoveField();
    }
    Pose(FrameDt,Back);
    if(!Automated&&FeedbackOn&&Pad.Connected&&!Override)
        Pad.DriveFeedback(Car,FrameDt,float(Duel.power),Duel.cue>0.?1.f:0.f);
    else if(!Automated) Pad.Feedback(0,0,0,0,0);
    Sound.Update(float(FrameDt),float(Car.rpm),float(std::abs(Car.speed)*3.6),float(Car.throttle),
        float(Car.slip),float(Car.change),float(Car.impact),false);
    UpdateHud();
}

void FWestPilot::Step(const Raven::Control& Input)
{
    const Raven::Car Before=Car;
    const auto F=Raven::Facing(Car.yaw);
    Tangent.ox=float(Car.pos.x-4.);
    Tangent.oy=float(Car.pos.y-4.);
    // Predict on the current deck only. The unmodified powertrain, tyre
    // forces, gearbox, slip, steering and reverse state use their original
    // 120 Hz integration. Obstacle clearance belongs to Sweep, not this plane.
    for(int K=0;K<4;++K)
    {
        Raven::V D{Tangent.ox+((K&1)?8.:0.)-Car.pos.x,Tangent.oy+((K&2)?8.:0.)-Car.pos.y};
        const double Grade=D.Dot(F)*std::tan(Car.pitch)+D.Dot(F.Side())*std::tan(Car.bank);
        Tangent.cells[K]={float(Car.z+CT5West::Sink+Grade),10.f};
        Car.stone[K]=false;
    }
    Car.push=(Duel.active&&BoostHeld&&!Car.reverse&&Input.brake<.05&&!Input.hand)?Duel.power:0.;
    Car.Tick(Tangent,Input,CT5West::Dt);
    Collide(Before);
    if(!Ground(Before,false))
    {
        // Never fall through a missing streaming cell onto the lower deck.
        // Retain the last supported transform and allow backing out.
        ++UnsupportedSteps;
        if(UnsupportedSteps==1)
            UE_LOG(LogWestPilot,Warning,TEXT("Missing wheel support at %.2f %.2f %.2f m"),Car.pos.x,Car.pos.y,Before.z);
        Car.pos=Before.pos;
        Car.yaw=Before.yaw;
        Car.speed=Car.side=Car.rate=0.;
        Car.z=Before.z;
        Car.pitch=Before.pitch;
        Car.bank=Before.bank;
        Car.heave=Before.heave;
        Car.offRoad=Before.offRoad;
        for(int K=0;K<4;++K) {Car.patch[K]=Before.patch[K];Car.stone[K]=Before.stone[K];}
    }
    Car.travel=Before.travel+(Car.pos-Before.pos).Len();
    // The trial spin can include a blocked portion of a sweep. Recompute
    // after collision response so bracing a bumper cannot turn the wheels.
    for(int K=0;K<4;++K)
    {
        double Along=Car.speed-Car.rate*((K&1)?Raven::Track:-Raven::Track);
        if(K>=2)Along*=1.-Car.hand;
        Car.spin[K]=Raven::Wrap(Before.spin[K]+Along*CT5West::Dt/Raven::Radius);
    }
}

bool FWestPilot::Ground(const Raven::Car& Before,bool Spawn)
{
    using namespace Raven;
    constexpr double Dt=CT5West::Dt;
    auto* Scene=Root->GetWorld();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(WestTyre),true,Root.Get());
    FContact Next[4];
    double Kerb=0., StepHeight=0.;
    int Outside=0;
    for(int K=0;K<4;++K)
    {
        const V P=CT5West::Patch(Car,K);
        const V D=P-CT5West::Patch(Before,K);
        const FVector N=Tyres[K].Normal;
        const double PriorGrade=-(D.x*N.X+D.y*N.Y)/FMath::Max(.7,N.Z);
        const double Base=Spawn ? Car.z+CT5West::Sink+(K<2?Axle:-Axle)*std::tan(Car.pitch)
                                : Tyres[K].Height+PriorGrade;
        const FVector Point=FVector(P.x,P.y,Base)*100.;
        const FVector Up=FVector::UpVector*(Spawn?120.:34.);
        const FVector Down=FVector::UpVector*(Spawn?140.:54.);
        FHitResult Hit;
        if(!Scene->LineTraceSingleByChannel(Hit,Point+Up,Point-Down,ECC_Vehicle,Query)||
            Hit.bStartPenetrating||Hit.ImpactNormal.Z<.7)
        {
            // A tyre can straddle a narrow gap between adjacent road meshes.
            // Require actual support within half a tread, never a virtual floor.
            constexpr float HalfTread=11.f;
            if(!Scene->SweepSingleByChannel(Hit,Point+Up+FVector::UpVector*HalfTread,Point-Down,
                FQuat::Identity,ECC_Vehicle,FCollisionShape::MakeSphere(HalfTread),Query)||
                Hit.bStartPenetrating||Hit.ImpactNormal.Z<.7) return false;
        }
        const double Z=Hit.ImpactPoint.Z*.01;
        Next[K]={Z,Hit.ImpactNormal};
        const double NewGrade=-(D.x*Hit.ImpactNormal.X+D.y*Hit.ImpactNormal.Y)/Hit.ImpactNormal.Z;
        // Subtract both surface slopes. Driving on a ramp, or parallel to a
        // kerb with two tyres on it, must never produce a repeated impact.
        const double StepZ=Spawn?0.:Z-Tyres[K].Height-.5*(PriorGrade+NewGrade);
        if(!Spawn&&std::abs(StepZ)>.255) return false;
        const bool Crossed=std::abs(StepZ)>.047&&D.Len()>.001;
        Car.stone[K]=!Spawn&&(Crossed?StepZ>0.:Before.stone[K]);
        Outside+=int(Car.stone[K]);
        if(Crossed&&Car.kerbDelay<=0.&&std::abs(Car.speed)>.64&&std::abs(StepZ)>std::abs(StepHeight))
        {
            StepHeight=StepZ;
            Kerb=Clamp((std::abs(StepZ)-.029)*6.8)*Clamp(.16+std::abs(Car.speed)*.071);
        }
        Car.patch[K]=Spawn?Z:Ease(Before.patch[K],Z,71.,Dt);
    }
    const double Front=(Car.patch[0]+Car.patch[1])*.5;
    const double Rear=(Car.patch[2]+Car.patch[3])*.5;
    const double Pitch=std::atan2(Front-Rear,2.*Axle);
    const double Bank=std::atan2(Car.patch[1]+Car.patch[3]-Car.patch[0]-Car.patch[2],4.*Track);
    if(std::abs(Pitch)>.475||std::abs(Bank)>.31) return false;
    for(int K=0;K<4;++K) Tyres[K]=Next[K];
    if(Kerb>0.)
    {
        Car.rumble=FMath::Max(Car.rumble,Kerb);
        Car.kick=std::copysign(.022*Kerb,StepHeight);
        Car.kerbDrag=FMath::Max(Car.kerbDrag,Kerb);
        Car.kerbDelay=.115;
        ++Car.crossings;
    }
    Car.offRoad=Spawn?0.:Ease(Before.offRoad,.25*Outside,11.,Dt);
    Car.pitch=Pitch;
    Car.bank=Bank;
    Car.z=.5*(Front+Rear)-CT5West::Sink;
    Car.heave=Spawn?0.:Ease(Before.heave,Clamp((Before.z-Car.z)*.26+Car.kick,-.029,.029),17.,Dt);
    return true;
}

bool FWestPilot::Sweep(const Raven::Car& From,const Raven::Car& To,FHitResult& Hit,bool Spawn) const
{
    // Centimetres, in the surveyed axle frame. Narrower bumpers and greenhouse
    // follow the body footprint. Leave low, driveable pavement to the tyres.
    struct FPart { double CenterX, CenterZ, HalfX, HalfY, HalfZ; };
    static constexpr FPart Parts[]={
        {-6.,65.,195.,92.,38.}, {211.,58.,23.5,82.,30.},
        {-228.,61.,28.,83.,33.}, {-23.,118.,122.,77.,25.}
    };
    const auto* Scene=Root->GetWorld();
    const auto A=CT5West::Basis(From), B=CT5West::Basis(To);
    const auto Facing=FQuat::Slerp(A,B,.5);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(WestChassis),true,Root.Get());
    Query.bFindInitialOverlaps=true;
    bool Blocked=false;
    for(const auto& Part:Parts)
    {
        const FVector Offset(Part.CenterX,0.,Part.CenterZ);
        const FVector Start=CT5West::World(From)+A.RotateVector(Offset);
        const FVector End=CT5West::World(To)+B.RotateVector(Offset)+(Spawn?FVector::UpVector:FVector::ZeroVector);
        if(!Spawn&&(End-Start).SizeSquared()<1.e-8)continue;
        const auto Shape=FCollisionShape::MakeBox(FVector(Part.HalfX,Part.HalfY,Part.HalfZ));
        FHitResult Result;
        if(!Scene->SweepSingleByChannel(Result,Start,End,Facing,ECC_Vehicle,Shape,Query))continue;
        if(!Spawn&&Result.ImpactNormal.Z>.68)continue;
        if(!Blocked||Result.Time<Hit.Time) { Hit=Result; Blocked=true; }
    }
    return Blocked;
}

void FWestPilot::Collide(const Raven::Car& Before)
{
    using namespace Raven;
    FHitResult Hit;
    if(!Sweep(Before,Car,Hit,false)) return;
    const V F=Facing(Before.yaw), R=F.Side();
    V Velocity=F*Car.speed+R*Car.side;
    const V Wall=V{Hit.ImpactNormal.X,Hit.ImpactNormal.Y}.Unit();
    const double Closing=FMath::Max(0.,-Velocity.Dot(Wall));
    const V Move=Car.pos-Before.pos;
    const double Fraction=Clamp(Hit.Time-.012/FMath::Max(.012,Move.Len()));
    const V Remaining=Move*(1.-Fraction);
    // Keep the tangential component when brushing brickwork or guard rails.
    // Check the entire corrected path too, so sliding cannot cross a corner.
    Car.pos=Before.pos+Move*Fraction+(Remaining-Wall*Remaining.Dot(Wall));
    Car.yaw=Wrap(Before.yaw+Wrap(Car.yaw-Before.yaw)*Fraction);
    Raven::Car Clear=Before;
    if(Hit.bStartPenetrating)
    {
        const V Delta=Wall*Clamp((Hit.PenetrationDepth+1.)*.01,0.,.14);
        FHitResult Probe;
        Clear.pos=Before.pos+Delta;
        if(Sweep(Clear,Clear,Probe,true)) Clear=Before;
        else Car.pos=Car.pos+Delta;
    }
    if(Closing>.2&&(Before.clearFor>.17||Closing>Before.lastImpact+2.5))
    {
        ++Car.bumps;
        Car.impact=FMath::Max(Car.impact,Clamp(.175+Closing*.067));
        Car.lastImpact=Closing;
    }
    Car.clearFor=0.;
    Velocity=(Velocity+Wall*(Closing*(Closing>1.?1.09:1.)))*Clamp(1.-Closing*.014,.81,.998);
    Car.speed=Velocity.Dot(F);
    Car.side=Velocity.Dot(R);
    Car.rate*=.56;
    FHitResult Check;
    if(Wall.Len()<.5||Sweep(Clear,Car,Check,false))
    {
        Car.pos=Clear.pos+Move*Fraction;
        Car.yaw=Before.yaw;
        Car.speed=Car.side=Car.rate=0.;
    }
    if(std::abs(Car.speed)<.12) { Car.load=0.; Car.slip=0.; }
}

void FWestPilot::Pose(double Dt,bool Back)
{
    using namespace Raven;
    const FVector Base=CT5West::World(Car);
    const auto Surface=CT5West::Basis(Car), Body=CT5West::Basis(Car,true);
    const FVector Hinge(0.,0.,46.);
    const FVector Coach=Base+FVector::UpVector*(100.*Car.heave)+Surface.RotateVector(Hinge)-Body.RotateVector(Hinge);
    Root->SetActorLocationAndRotation(Coach,Body,false,nullptr,Cut?ETeleportType::TeleportPhysics:ETeleportType::None);
    if(Visuals)
    {
        FCT5WheelPose Wheel[4];
        const double Tan=std::tan(Car.lock);
        for(int K=0;K<4;++K)
        {
            const FVector Rest=FCT5Body::RestWheelCm(K);
            const double Angle=K<2?std::atan2(2.*Axle*Tan,2.*Axle-.01*Rest.Y*Tan):0.;
            const double Target=(Car.patch[K]-CT5West::Sink)*100.+Rest.Z;
            const double BodyZ=Coach.Z+Body.RotateVector(Rest).Z;
            Wheel[K].SteerDeg=FMath::RadiansToDegrees(Angle);
            Wheel[K].SpinRad=Car.spin[K];
            Wheel[K].TravelCm=Clamp((Target-BodyZ)/FMath::Max(.75,Body.GetUpVector().Z),-16.,16.);
        }
        Visuals->Update(Wheel,float(Car.brakeLight),Car.reverse);
    }

    const double T=Clamp(std::abs(Car.speed)/42.);
    const bool Snap=Cut||Back!=LastBack||LastView!=ViewMode;
    const double Heading=Car.yaw+(.117+.088*T)*Car.rate+Clamp(Car.side*.011,-.067,.067);
    CameraYaw=Snap?Heading:Wrap(CameraYaw+Wrap(Heading-CameraYaw)*(1.-std::exp(-6.9*Dt)));
    const double Angle=CameraYaw+Look+(Back?Pi:0.);
    const FVector Dir(std::cos(Angle),std::sin(Angle),0.);
    const double Grade=Car.pitch*std::cos(Angle-Car.yaw)+Car.bank*std::sin(Angle-Car.yaw);
    FVector Location, Aim;
    double Fov;
    if(ViewMode==2&&!Back)
    {
        Location=Coach+Body.RotateVector(FVector(102.,0.,116.5));
        Aim=Location+FVector(std::cos(Car.yaw+Look*.55),std::sin(Car.yaw+Look*.55),Car.pitch-.045)*100.;
        Fov=78.+7.*T;
    }
    else
    {
        double Distance=ViewMode==0?673.+78.*T:544.+52.*T;
        if(!Back) Distance+=Clamp(Car.load*2.6,-11.5,17.)*std::cos(Look);
        const double Height=ViewMode==0?226.+47.*T:155.+24.*T;
        const double DesiredZ=Base.Z+Height-std::sin(Grade)*Distance;
        CameraZ=Snap?DesiredZ:Ease(CameraZ,DesiredZ,14.+46.*Clamp(std::abs(Grade)*3.),Dt);
        const FVector Target=Base-Dir*Distance+
            FVector::UpVector*(CameraZ-Base.Z+Car.impact*4.2*std::sin(Clock*105.));
        const FVector Pivot=Base+FVector::UpVector*145.;
        const FVector Arm=Target-Pivot;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(WestCamera),true,Root.Get());
        Query.AddIgnoredActor(Eye.Get());
        FHitResult Block;
        double Available=Arm.Size();
        if(Root->GetWorld()->SweepSingleByChannel(Block,Pivot,Target,FQuat::Identity,ECC_Camera,
                                                  FCollisionShape::MakeSphere(18.f),Query))
        {
            Available=FMath::Max(0.,Available*Block.Time-3.);
            ++CameraRetractions;
        }
        // Retract immediately, ease only on return. No one-frame wall clipping.
        ArmLength=Snap||Available<ArmLength?Available:Ease(ArmLength,Available,4.8,Dt);
        Location=Pivot+Arm.GetSafeNormal()*ArmLength;
        Aim=Base+Dir*(155.+125.*T)+FVector::UpVector*(82.+Grade*145.);
        Fov=ViewMode==0?64.+10.*T:69.+9.*T;
    }
    if(Snap&&Controller.IsValid()&&Controller->PlayerCameraManager)
        Controller->PlayerCameraManager->SetGameCameraCutThisFrame();
    Eye->SetActorLocationAndRotation(Location,(Aim-Location).Rotation());
    Eye->GetCameraComponent()->SetFieldOfView(float(Fov+Duel.power*7.8));
    LastBack=Back;
    LastView=ViewMode;
    Cut=false;
}

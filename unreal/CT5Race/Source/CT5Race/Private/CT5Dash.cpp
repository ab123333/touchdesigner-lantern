#include "CT5Dash.h"
#include "CT5Route.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "CanvasItem.h"
#include "Framework/Application/SlateApplication.h"
#include "Fonts/FontMeasure.h"
#include "Styling/CoreStyle.h"
#include "HAL/PlatformTime.h"

namespace CT5DashDetail
{
    static FString LapTime(double Seconds)
    {
        const int32 N=FMath::FloorToInt32(FMath::Clamp(Seconds,0.,59999.99)*100.);
        return FString::Printf(TEXT("%02d:%02d.%02d"),N/6000,(N/100)%60,N%100);
    }

    // Clip long sampled road segments, including segments straddling the
    // viewport with both ends outside it. Coordinates are in design pixels.
    static bool ClipAxis(double Start,double Step,double Extent,double& Enter,double& Leave)
    {
        if(FMath::Abs(Step)<1.e-7)return FMath::Abs(Start)<=Extent;
        double A=(-Extent-Start)/Step,B=(Extent-Start)/Step;
        if(A>B)Swap(A,B);
        Enter=FMath::Max(A,Enter); Leave=FMath::Min(B,Leave);
        return Enter<Leave;
    }
}

void ACT5Dash::DrawHUD()
{
    Super::DrawHUD();
    if(!Canvas||!GEngine||(!Visible&&!Paused&&!Lights)||Canvas->SizeX<=0||Canvas->SizeY<=0)return;
    UFont* Font=GEngine->GetMediumFont();
    if(!Font)Font=GEngine->GetSmallFont();
    if(!Font)return;

    // Fit the same layout to split viewports and ultrawide windows.
    const float U=FMath::Min(Canvas->SizeX/1600.f,Canvas->SizeY/900.f);
    const float W=Canvas->SizeX/U,H=Canvas->SizeY/U;
    const FLinearColor Ink(.004f,.009f,.013f,.89f),Bright(.98f,.99f,1.f),Muted(.56f,.67f,.72f);
    const FLinearColor Aqua(.13f,.92f,.73f),Amber(1.f,.53f,.105f),Hot(1.f,.14f,.055f);
    const FLinearColor Rule(.14f,.21f,.25f,.86f);
    const auto Box=[&](float X,float Y,float Width,float Height,FLinearColor Tint)
    {
        if(Width>0.f&&Height>0.f)DrawRect(Tint,X*U,Y*U,Width*U,Height*U);
    };
    const auto Line=[&](float X,float Y,float EndX,float EndY,FLinearColor Tint,float Thickness=2.f)
    {
        DrawLine(X*U,Y*U,EndX*U,EndY*U,Tint,FMath::Max(1.f,U*Thickness));
    };
    // Use actual glyph metrics. HUD text stays legible across engine fonts
    // without relying on editor-only font assets or a particular DPI.
    const auto Label=[&](const FString& Value,float X,float CentreY,float DesiredH,float Width,
                         FLinearColor Color,float Align=0.f)
    {
        if(Value.IsEmpty())return;
        if(FSlateApplication::IsInitialized() && Font->FontCacheType==EFontCacheType::Runtime)
        {
            const int32 Pt=FMath::Clamp(FMath::RoundToInt(U*DesiredH*.62f),8,100);
            const FSlateFontInfo Face(Font,float(Pt));
            const auto Size=FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Value,Face);
            const float Scl=FMath::Min(1.f,FMath::Min(Width*U/FMath::Max(1.f,float(Size.X)),DesiredH*U/FMath::Max(1.f,float(Size.Y))));
            const FVector2D Pos(FMath::RoundToFloat(float(X*U-Size.X*Scl*Align)),FMath::RoundToFloat(float(CentreY*U-Size.Y*Scl*.5f)));
            FCanvasTextItem TextItem(Pos,FText::FromString(Value),Face,Color);
            TextItem.Scale=FVector2D(Scl,Scl);
            Canvas->DrawItem(TextItem);
            return;
        }
        float TW=0.f,TH=0.f;
        GetTextSize(Value,TW,TH,Font,1.f);
        if(TW<=0.f||TH<=0.f)return;
        const float Scale=U*FMath::Min(DesiredH/TH,Width/TW);
        const float PX=FMath::RoundToFloat(X*U-TW*Scale*Align);
        const float PY=FMath::RoundToFloat(CentreY*U-TH*Scale*.5f);
        DrawText(Value,Color,PX,PY,Font,Scale,false);
    };

    const CT5Route::Status S=Race?Race->State():CT5Route::Status{};
    const bool Mapped=Race&&S.valid&&S.length>0.&&Race->Points().size()>=3;
    const bool Circuit=Mapped&&S.route==CT5Route::ApexCircuit;
    const TCHAR* Course=Circuit?TEXT("APEX CIRCUIT"):Mapped?(S.route==2?TEXT("MARKET STREET"):S.route==1?TEXT("SWITCHBACK"):TEXT("WEST LOOP")):TEXT("FREE DRIVE");
    const TCHAR* PadMode=!Haptics?TEXT("HAPTICS OFF"):Motors?TEXT("MOTORS + PEDALS"):TEXT("PEDALS ONLY");
    if(Paused)
    {
        Box(0,0,W,H,FLinearColor(.001f,.004f,.008f,.61f));
        const float X=(W-618.f)*.5f,Y=(H-650.f)*.5f;
        Box(X,Y,618,650,Ink); Box(X,Y,618,4,Lost?Amber:Aqua);
        Label(TEXT("CT5"),X+30,Y+29,19,58,Aqua);
        Label(Course,X+588,Y+29,18,290,Muted,1);
        Label(Lost?TEXT("CONTROLLER DISCONNECTED"):TEXT("PAUSED"),X+30,Y+73,42,558,Lost?Amber:Bright);
        Label(Lost?TEXT("Reconnect via USB or use the keyboard. Press P or Options to resume."):
            TEXT("Press P, Esc or Options to resume."),X+30,Y+110,18,558,Muted);
        Box(X+30,Y+135,558,1,Rule);
        const float Keys=X+283,Pad=X+588;
        Label(TEXT("CONTROL"),X+30,Y+157,16,208,Muted);
        Label(TEXT("KEYBOARD"),Keys,Y+157,16,139,Connected?Muted:Aqua);
        Label(TEXT("DUALSENSE"),Pad,Y+157,16,145,Connected?Aqua:Muted,1);
        struct FEntry { const TCHAR* Action; const TCHAR* Keyboard; const TCHAR* Controller; };
        static constexpr FEntry Rows[]={
            {TEXT("Throttle / brake"),TEXT("W / S"),TEXT("R2 / L2")},
            {TEXT("Steer / look"),TEXT("A D / Q E"),TEXT("L / R stick")},
            {TEXT("Handbrake"),TEXT("Space"),TEXT("Square")},
            {TEXT("Boost / hold"),TEXT("Shift"),TEXT("D-pad right")},
            {TEXT("Pursuit / solo"),TEXT("Tab"),TEXT("D-pad left")},
            {TEXT("Camera / rear view"),TEXT("C / B"),TEXT("Cross / L1")},
            {TEXT("Recover / restart"),TEXT("R / Home"),TEXT("Triangle / Circle")},
            {TEXT("Switch route"),TEXT("M"),TEXT("D-pad up")},
            {TEXT("Show / hide HUD"),TEXT("H"),TEXT("Touchpad")},
            {TEXT("All haptics"),TEXT("F"),TEXT("R1")},
            {TEXT("Grip motors"),TEXT("V"),TEXT("D-pad down")},
            {TEXT("Gyro steering"),TEXT("-"),TEXT("R3 + D-pad left")},
            {TEXT("Recenter wheel"),TEXT("-"),TEXT("L3")},
            {TEXT("Wheel sensitivity"),TEXT("-"),TEXT("R3 + D-pad right")}
        };
        int32 Index=0;
        for(const auto& Entry:Rows)
        {
            const float CY=Y+184+27*Index++;
            Label(Entry.Action,X+30,CY,20,230,Bright);
            Label(Entry.Keyboard,Keys,CY,19,135,Connected?Muted:Bright);
            Label(Entry.Controller,Pad,CY,19,164,Connected?Bright:Muted,1);
        }
        Box(X+30,Y+558,558,1,Rule);
        Label(TEXT("Hold brake at a stop to reverse."),X+30,Y+584,18,307,Bright);
        Label(PadMode,X+588,Y+584,17,212,Connected&&Haptics?Aqua:Muted,1);
        Label(Mapped?TEXT("Switching routes restarts the car at the selected start line."):
            TEXT("Free driving is available without a recorded route."),X+30,Y+617,17,558,Muted);
        return;
    }

    const float Edge=34.f;
    const double Speed=FMath::IsFinite(SpeedKmh)?FMath::Abs(SpeedKmh):0.;
    const double Rev=FMath::IsFinite(Rpm)?FMath::Clamp(Rpm,0.,10000.):0.;
    const auto Clock=[](double T){return CT5DashDetail::LapTime(T);};
    const auto Delta=[](double T){return FString::Printf(TEXT("%+.2f"),FMath::Abs(T)<.005?0.:T);};
    const auto Gain=[&](double T){return T<-.005?Aqua:T>.005?Amber:Bright;};
    const bool Staged=Circuit&&Lights>0;
    if(Circuit&&Lights)
    {
        const float X=W*.5f,Y=H*.294f; // Below the five physical gantry lamps.
        Box(X-114,Y-12,228,97,Ink);
        for(int32 I=0;I<3;++I)
            Box(X-96+66*I,Y,60,13,Staged?(I<=3-Lights?Hot:Rule):Aqua);
        Label(Staged?FString::FromInt(Lights):FString(TEXT("GO")),X,Y+46,51,154,Staged?Bright:Aqua,.5f);
        if(Staged)Label(Connected?TEXT("HOLD  R2"):TEXT("HOLD  W"),X,Y+73,15,168,Muted,.5f);
    }
    if(!Visible)return;

    if(Duel.active&&Mapped)
    {
        const float X=W-Edge-274,Y=Edge;
        const FLinearColor Blue(.055f,.59f,1.f), Sky(.19f,.82f,1.f);
        const FLinearColor Cool=Duel.power>.01?Bright:Sky;
        Box(X,Y,274,129,Ink);
        Box(X,Y,4,83,Duel.place==1?Aqua:Amber);
        Label(FString::Printf(TEXT("P%d"),Duel.place),X+19,Y+33,43,69,Bright);
        Label(TEXT("/ 3"),X+85,Y+38,18,41,Muted);
        Label(TEXT("PURSUIT"),X+256,Y+18,17,122,Amber,1.);
        Label(FString::Printf(TEXT("%d  PASS   %d  ARC"),Duel.passes,Duel.pickups),X+256,Y+45,15,138,Bright,1.);
        Box(X+15,Y+62,243,1,Rule);
        const FString Next=Duel.lane>0.?TEXT("RIGHT"):TEXT("LEFT");
        Label(FString::Printf(TEXT("%s   %d M"),*Next,FMath::CeilToInt(Duel.reach)),X+16,Y+81,17,145,Sky);
        Label(FString::Printf(TEXT("x%d"),Duel.chain),X+256,Y+81,18,55,Bright,1.);
        Box(X+16,Y+100,242,9,Rule);
        if(Duel.charge>.001)Box(X+16,Y+100,float(242.*Duel.charge),9,Cool);
        for(int I=1;I<5;I++)Box(X+16+48.4f*I,Y+100,2,9,Ink);
        const TCHAR* Cue=Duel.burst?TEXT("BOOST"):Duel.following?TEXT("SLIPSTREAM"):
            Duel.charge>.155?(Connected?TEXT("D-PAD RIGHT    BOOST"):TEXT("SHIFT    BOOST")):TEXT("DRAFT OR TAKE A BLUE ARC");
        Box(X,Y+122,274,32,Duel.burst?Bright:Duel.following?Aqua:Blue);
        Label(Cue,X+137,Y+138,17,247,Ink,.5f);
        if(!Lights&&(Duel.flash>0.||Duel.duelEnd>0.)&&Notice.IsEmpty()){
            const bool End=Duel.duelEnd>0.;
            const FString Award=End?FString::Printf(TEXT("FINISH   %d / 3"),Duel.finish):
                Duel.event==3?TEXT("OVERTAKE"):Duel.event==2?TEXT("PERFECT ARC"):TEXT("CHARGED");
            Box(W*.5f-110,142,220,37,Ink);
            Box(W*.5f-110,177,220,3,Duel.event==3||End?Amber:Aqua);
            Label(Award,W*.5f,160,19,196,Bright,.5f);
        }
        if(Duel.power>.02){
            for(int I=0;I<11;++I){
                const float A=float(Duel.power)*.33f*(1.-I/11.f);
                const FLinearColor Tint(.015f,.53f,.97f,A);
                Box(I*3,0,3,H,Tint);Box(W-3-I*3,0,3,H,Tint);
            }
        }
    }

    // Timing strip. Never invent distance, gates or best laps for an unsurveyed road.
    if(Circuit)
    {
        const float X=Edge,Y=Edge;
        Box(X,Y,318,143,Ink);
        for(int32 I=0;I<8;++I)
            Box(X+15+5*(I%4),Y+14+5*(I/4),5,5,((I+I/4)%2)?Rule:Aqua);
        Label(Course,X+43,Y+19,18,165,Aqua);
        Label(FString::Printf(TEXT("%.2f KM"),S.length*.001),X+303,Y+19,17,89,Muted,1);
        const bool Armed=S.running||Staged||S.metres<1.;
        Label(Armed?Clock(S.timer):FString(TEXT("OUT LAP")),X+14,Y+53,38,182,Bright);
        Label(FString::Printf(TEXT("LAP  %02d"),S.laps+1),X+303,Y+53,21,100,Bright,1);
        Label(S.best>0.?FString(TEXT("BEST  "))+Clock(S.best):FString(TEXT("BEST  --:--.--")),
            X+15,Y+85,16,139,Muted);
        Label(S.last>0.?FString(TEXT("LAST  "))+Clock(S.last):FString(TEXT("LAST  --:--.--")),
            X+303,Y+85,16,139,Muted,1);
        Box(X+15,Y+101,288,1,Rule);
        for(int32 I=0;I<3;++I)
        {
            const float SX=X+15+40*I;
            const bool Current=I+1==S.sector;
            Box(SX,Y+109,36,22,Current?Aqua:Rule);
            Label(FString::Printf(TEXT("S%d"),I+1),SX+18,Y+120,15,32,Current?Ink:Bright,.5f);
            Box(X+107*I,Y+139,104,4,Rule);
            const float Filled=FMath::Clamp(float(3.*S.progress-I),0.f,1.f);
            if(Filled>0.f)Box(X+107*I,Y+139,104*Filled,4,Aqua);
        }
        if(S.hasDelta)
        {
            Label(TEXT("VS LAST"),X+154,Y+120,15,75,Muted);
            Label(Delta(S.delta),X+303,Y+120,20,80,Gain(S.delta),1);
        }
        else
            Label(FString::Printf(TEXT("GATE  %02d / %02d"),S.checkpoint,S.checkpoints),
                  X+303,Y+120,16,134,Muted,1);
    }
    else if(Mapped)
    {
        const float X=Edge,Y=Edge;
        Box(X,Y,303,108,Ink);
        Label(Course,X+15,Y+19,18,178,Aqua);
        Label(FString::Printf(TEXT("%.2f KM"),S.length*.001),X+287,Y+19,17,89,Muted,1);
        Label(S.running?Clock(S.timer):FString(TEXT("FREE DRIVE")),X+14,Y+53,35,180,Bright);
        Label(FString::Printf(TEXT("LAP %02d"),S.laps+1),X+287,Y+53,22,90,Bright,1);
        Label(S.best>0.?FString(TEXT("BEST   "))+Clock(S.best):FString(TEXT("BEST   --:--.--")),
            X+15,Y+85,17,168,Muted);
        Label(FString::Printf(TEXT("GATE  %02d / %02d"),S.checkpoint,S.checkpoints),
            X+287,Y+85,16,115,Muted,1);
        Box(X,Y+104,303,4,Rule);
        Box(X,Y+104,303.f*float(FMath::Clamp(S.progress,0.,1.)),4,Aqua);
    }
    else
    {
        Box(Edge,Edge,182,43,Ink);Box(Edge,Edge,4,43,Aqua);
        Label(TEXT("FREE DRIVE"),Edge+19,Edge+21,21,148,Bright);
    }

    if(Mapped&&!Circuit&&S.finished)
    {
        LastLapRoute=S.route;
        ShowLapUntil=FPlatformTime::Seconds()+2.5;
    }
    const bool ShowLap=Mapped&&S.route==LastLapRoute&&S.running&&S.last>0.&&
        FPlatformTime::Seconds()<ShowLapUntil;
    if(Circuit&&!Lights&&S.running&&S.split&&S.splitAge<3.4&&Notice.IsEmpty())
    {
        const bool Lap=S.split==3;
        const float X=.5f*W,Y=Edge;
        const FLinearColor Tint=Lap&&S.personalBest?Aqua:S.hasDelta?Gain(S.splitDelta):Bright;
        Box(X-152,Y,304,72,Ink);
        Box(X-152,Y+69,304,3,Tint);
        Label(Lap?S.personalBest?TEXT("PERSONAL BEST"):TEXT("LAP TIME"):TEXT("SECTOR SPLIT"),
              X-135,Y+19,16,145,Tint);
        Label(FString::Printf(TEXT("S%d   "),S.split)+Clock(S.splitSeconds),
              X-135,Y+45,22,148,Bright);
        if(Lap)Label(Clock(S.last),X+135,Y+45,22,118,Tint,1);
        if(S.hasDelta)
            Label(Delta(S.splitDelta),X+135,Y+(Lap?19:45),Lap?17:22,116,Gain(S.splitDelta),1);
    }
    else if((Mapped&&S.wrongWay)||!Notice.IsEmpty()||ShowLap)
    {
        const bool Wrong=Mapped&&S.wrongWay;
        const FString Banner=Wrong?FString(TEXT("WRONG WAY")):!Notice.IsEmpty()?Notice:
            FString(TEXT("LAP   "))+Clock(S.last);
        Box(W*.5f-178,Edge,356,47,Ink);
        Box(W*.5f-178,Edge+44,356,3,Wrong?Hot:Aqua);
        Label(Banner,W*.5f,Edge+22,23,318,Wrong?Amber:Bright,.5f);
    }
    else if(Circuit&&!Lights&&!S.running&&S.metres>=1.&&S.onRoute)
    {
        Box(W*.5f-178,Edge,356,39,Ink);
        Label(Connected?TEXT("CROSS THE LINE  /  CIRCLE TO RESTART"):
              TEXT("CROSS THE LINE  /  HOME TO RESTART"),W*.5f,Edge+19,17,328,Amber,.5f);
    }

    if(Circuit&&!Forward.ContainsNaN()&&!PositionM.ContainsNaN())
    {
        const float X=Edge,Y=H-Edge-182.f,Width=254.f;
        Box(X,Y,Width,182,Ink);
        const auto& Pts=Race->Points();
        double MinX=Pts.front().x,MaxX=MinX,MinY=Pts.front().y,MaxY=MinY;
        for(const auto& P:Pts)
        {
            MinX=FMath::Min(MinX,P.x);MaxX=FMath::Max(MaxX,P.x);
            MinY=FMath::Min(MinY,P.y);MaxY=FMath::Max(MaxY,P.y);
        }
        const double Scale=FMath::Min(210./FMath::Max(1.,MaxX-MinX),140./FMath::Max(1.,MaxY-MinY));
        const auto Local=[&](double PX,double PY)
        {
            return FVector2D(X+Width*.5f+(PX-.5*(MaxX+MinX))*Scale,Y+91.+(PY-.5*(MaxY+MinY))*Scale);
        };
        // Arc-length samples bound the number of draw calls even when a
        // detailed road survey contains thousands of centreline points.
        const auto At=[&](double Ratio)
        {
            const auto P=Race->At(Ratio*S.length).position;
            return Local(P.x,P.y);
        };
        constexpr int32 Segments=204;
        auto A=At(0.);
        for(int32 I=1;I<=Segments;++I)
        {
            const auto B=At(double(I)/Segments);
            const auto Tint=I<=Segments*S.progress?Aqua:FLinearColor(.33f,.42f,.46f);
            Line(float(A.X),float(A.Y),float(B.X),float(B.Y),Tint,3.7f);
            A=B;
        }
        for(int32 I=0;I<3;++I)
        {
            const auto P=At(I/3.);
            Box(float(P.X)-5,float(P.Y)-5,10,10,Ink);
            Box(float(P.X)-3,float(P.Y)-3,6,6,I?Aqua:Bright);
        }
        if(Duel.active)for(int I=0;I<2;++I){
            const auto Rival=Race->At(Duel.cars[I].s).position;
            const auto Dot=Local(Rival.x,Rival.y);
            Box(float(Dot.X)-5,float(Dot.Y)-5,10,10,Ink);
            Box(float(Dot.X)-3,float(Dot.Y)-3,6,6,I?FLinearColor(.08f,.52f,1.f):Hot);
        }
        const auto Marker=Local(PositionM.X,PositionM.Y);
        const float MX=FMath::Clamp(float(Marker.X),X+11,X+Width-11);
        const float MY=FMath::Clamp(float(Marker.Y),Y+11,Y+171);
        const float FX=float(Forward.X),FY=float(Forward.Y);
        for(int32 Pass=0;Pass<2;++Pass)
            for(float Side:{-6.f,6.f})
                Line(MX+FX*8,MY+FY*8,MX-FX*6+Side*FY,MY-FY*6-Side*FX,
                     Pass?S.wrongWay?Hot:Bright:Ink,Pass?3.8f:7.f);

        if(S.turn&&S.onRoute&&!S.wrongWay&&S.targetKmh>0)
        {
            const double V=Speed/3.6,Target=S.targetKmh/3.6;
            // Estimate braking room at 7 m/s² plus driver reaction. This is
            // only a cue. The simulation never steers or slows a human car.
            const bool Brake=Speed>S.targetKmh+7.&&S.turnDistance<.42*V+(V*V-Target*Target)/14.;
            const float Sign=S.turn>0?1.f:-1.f;
            const float TX=X+24,TY=Y-37;
            const FLinearColor Tint=Brake?Hot:S.turnDistance<40.?Amber:Aqua;
            Box(X,Y-68,Width,62,Ink);
            Box(X,Y-68,4,62,Tint);
            Line(TX-8*Sign,TY+9,TX-8*Sign,TY-4,Tint,3.f);
            Line(TX-8*Sign,TY-4,TX+10*Sign,TY-4,Tint,3.f);
            for(int32 K:{-1,1})Line(TX+10*Sign,TY-4,TX+2*Sign,TY-4+K*7,Tint,3.f);
            Label(Sign>0?TEXT("RIGHT"):TEXT("LEFT"),X+47,TY-12,16,82,Tint);
            Label(S.turnDistance<7.?FString(TEXT("NOW")):FString::Printf(TEXT("%d M"),
                5*FMath::RoundToInt32(S.turnDistance/5.)),X+47,TY+10,22,88,Bright);
            Box(X+127,TY-20,1,40,Rule);
            Label(Brake?TEXT("BRAKE"):TEXT("TARGET"),X+239,TY-12,16,100,Tint,1);
            Label(FString::Printf(TEXT("%d KM/H"),S.targetKmh),X+239,TY+10,21,101,Bright,1);
        }
        else if(!S.onRoute)
        {
            Box(X,Y-43,Width,37,Ink);
            Label(TEXT("OFF TRACK"),X+13,Y-25,17,106,Amber);
            Label(Connected?TEXT("TRIANGLE"):TEXT("R TO RESET"),X+239,Y-25,17,112,Bright,1);
        }
    }
    else if(Mapped&&!Forward.ContainsNaN()&&!PositionM.ContainsNaN())
    {
        const float X=Edge,Y=H-Edge-169.f;
        const float CX=X+109.f,CY=Y+84.f;
        Box(X,Y,218,169,Ink);
        const double Range=1.02+FMath::Min(Speed/170.,1.)*.59;
        const FVector F=Forward.GetSafeNormal2D(1.e-7,FVector::ForwardVector);
        const auto Local=[&](const CT5Route::Vec& P)
        {
            const double DX=P.x-PositionM.X,DY=P.y-PositionM.Y;
            return FVector2D((DY*F.X-DX*F.Y)/Range,21.-(DX*F.X+DY*F.Y)/Range);
        };
        const auto& Pts=Race->Points();
        FVector2D A=Local(Pts.back());
        double Z=Pts.back().z;
        // Other levels stay visible as thin grey lines. Paint the active
        // layer last so an underpass never occludes the player's route.
        for(int32 Layer=0;Layer<2;++Layer)
        {
            for(const auto& P:Pts)
            {
                const FVector2D B=Local(P);
                const bool SameDeck=FMath::Abs(.5*(P.z+Z)-PositionM.Z)<3.6;
                const FVector2D D=B-A;
                double Enter=0.,Leave=1.;
                if(SameDeck==(Layer==1)&&CT5DashDetail::ClipAxis(A.X,D.X,101.,Enter,Leave)&&
                    CT5DashDetail::ClipAxis(A.Y,D.Y,76.,Enter,Leave))
                {
                    const FVector2D Start=A+D*Enter,End=A+D*Leave;
                    Line(CX+float(Start.X),CY+float(Start.Y),CX+float(End.X),CY+float(End.Y),
                         SameDeck?Aqua:Rule,SameDeck?4.f:2.5f);
                }
                A=B; Z=P.z;
            }
        }
        const FVector2D StartDot=Local(Pts.front());
        if(FMath::Abs(StartDot.X)<95.&&FMath::Abs(StartDot.Y)<70.)
        {
            const float X0=CX+float(StartDot.X),Y0=CY+float(StartDot.Y);
            Box(X0-5,Y0-5,10,10,Bright); Box(X0-2,Y0-2,4,4,Ink);
        }
        for(int32 Pass=0;Pass<2;++Pass)
        {
            const FLinearColor Tint=Pass?Bright:Ink;
            const float Thick=Pass?3.8f:8.f;
            Line(CX-8,CY+30,CX,CY+10,Tint,Thick);
            Line(CX+8,CY+30,CX,CY+10,Tint,Thick);
            Line(CX-8,CY+30,CX,CY+26,Tint,Thick);
            Line(CX+8,CY+30,CX,CY+26,Tint,Thick);
        }
        if(S.turn&&S.onRoute&&!S.wrongWay)
        {
            const float Sign=S.turn>0?1.f:-1.f;
            const float TX=X+26,TY=Y-28;
            const FLinearColor Tint=S.turnDistance<40.?Amber:Aqua;
            Box(X,Y-50,218,44,Ink);
            Line(TX-9*Sign,TY+10,TX-9*Sign,TY-4,Tint,3.5f);
            Line(TX-9*Sign,TY-4,TX+10*Sign,TY-4,Tint,3.5f);
            for(int32 K:{-1,1})Line(TX+10*Sign,TY-4,TX+2*Sign,TY-4+K*7,Tint,3.5f);
            const bool Return=S.route==1&&S.metres+S.turnDistance>=470.&&S.metres+S.turnDistance<515.;
            Label(Return?TEXT("U-TURN"):Sign>0?TEXT("RIGHT"):TEXT("LEFT"),X+50,TY,19,73,Tint);
            Label(S.turnDistance<7.?FString(TEXT("NOW")):FString::Printf(TEXT("%d M"),
                5*FMath::RoundToInt32(S.turnDistance/5.)),X+204,TY,22,77,Bright,1);
        }
        else if(!S.onRoute)
        {
            Box(X,Y-43,218,37,Ink);
            Label(TEXT("OFF ROUTE"),X+13,Y-25,17,103,Amber);
            Label(FString::Printf(TEXT("%.0f M"),S.gap),X+204,Y-25,17,83,Bright,1);
        }
    }

    // A single tachometer bar and large, stable speed readout.
    const float X=W-Edge-263.f,Y=H-Edge-142.f;
    Box(X,Y,263,142,Ink);
    const int32 Lit=FMath::RoundToInt32(32.*FMath::Min(Rev/6800.,1.));
    for(int32 I=0;I<32;++I)
        Box(X+13+7.45f*I,Y+13,6,7,I>=Lit?Rule:I>=29?Hot:I>=25?Amber:Aqua);
    Label(FString::FromInt(FMath::Clamp(FMath::RoundToInt32(Speed),0,999)),X+130,Y+61,81,118,Bright,1);
    Label(TEXT("KM/H"),X+139,Y+78,17,50,Muted);
    Box(X+204,Y+36,45,52,Gear<0?Amber:Aqua);
    Label(Gear<0?FString(TEXT("R")):Gear==0?FString(TEXT("N")):FString::FromInt(Gear),
          X+226.5f,Y+62,35,36,Ink,.5f);
    Box(X+13,Y+103,236,1,Rule);
    if(WheelDegrees>0)
    {
        Label(FString::Printf(TEXT("GYRO %d"),WheelDegrees),X+13,Y+122,16,75,Aqua);
        Box(X+92,Y+121,44,2,Rule);
        Box(X+113,Y+118,2,8,Muted);
        Box(X+111+21*WheelPosition,Y+117,6,10,Aqua);
    }
    else Label(Connected?TEXT("DUALSENSE"):TEXT("KEYBOARD"),X+13,Y+122,16,106,Muted);
    const bool Warning=AbsActive||Handbrake||Sliding;
    const FString Detail=AbsActive?FString(TEXT("ABS")):Handbrake?FString(TEXT("E-BRAKE")):
        Sliding?FString(TEXT("SLIP")):FString::Printf(TEXT("%d RPM"),10*FMath::RoundToInt32(Rev/10.));
    Label(Detail,X+249,Y+122,17,112,Warning?Amber:Bright,1);
    if(Connected&&(!Haptics||!Motors))
    {
        Box(X+102,Y-37,161,31,Ink);
        Label(PadMode,X+182.5f,Y-21,16,139,Haptics?Muted:Amber,.5f);
    }
}

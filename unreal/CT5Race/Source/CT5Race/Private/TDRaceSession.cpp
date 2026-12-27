#include "TDRaceSession.h"
#include "WestPilot.h"
#include "HAL/PlatformTime.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/App.h"
#include "Engine/Engine.h"
#include "Windows/WindowsHWrapper.h"

bool FTDRaceSession::Open(UGameViewportClient* Viewport)
{
    FString Tag;
    if(!FParse::Value(FCommandLine::Get(),TEXT("TDRace="),Tag))return true;
    Enabled=true;
    if(Tag.IsEmpty()||Tag.Len()>80)return false;
    for(TCHAR C:Tag)if(!FChar::IsAlnum(C)&&C!=TEXT('_'))return false;
    Handle=::OpenFileMappingW(FILE_MAP_ALL_ACCESS,false,*(FString(TEXT("TDRaceControl_"))+Tag));
    if(!Handle)return false;
    Data=static_cast<volatile uint32*>(::MapViewOfFile(Handle,FILE_MAP_ALL_ACCESS,0,0,256));
    if(!Data||Data[0]!=0x35445443u||Data[1]!=1u||(Data[3]&1u))return false;
    if(!Video.Start(Tag,Viewport))return false;
    LastSeen=FPlatformTime::Seconds();
    Heartbeat=Data[2];
    Data[8]=1;
    FApp::SetUnfocusedVolumeMultiplier(1.f);
    if(GEngine)GEngine->SetMaxFPS(60.f);
    if(auto* Var=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))
        Var->Set(FParse::Param(FCommandLine::Get(),TEXT("WestFast"))?70:90,ECVF_SetByCode);
    return true;
}

bool FTDRaceSession::Poll(FWestPilot& Pilot)
{
    if(!Enabled)return true;
    if(!Data)return false;
    const double Now=FPlatformTime::Seconds();
    if(Heartbeat!=Data[2]){Heartbeat=Data[2];LastSeen=Now;}
    const uint32 Flags=Data[3];
    if((Flags&1u)||Now-LastSeen>10.)return false;
    Pilot.FromTD=true;
    Pilot.TDFocus=(Flags&2u)!=0&&Now-LastSeen<.75;
    Pilot.TDHeld=Pilot.TDFocus?Data[4]:0;
    const uint32 Toggles=Data[5];
    Pilot.TDEdge=Pilot.TDFocus?(Toggles^LastToggles):0;
    LastToggles=Toggles;
    const auto& S=Pilot.Race.State();
    // The first countdown waits until the receiving TOP has actually seen the car.
    Ready|=bool((Flags&4u)!=0&&Video.Sent()>=3);
    if(Pilot.Pad.Options&&Pilot.TDFocus)
    {
        if(BackSince==0.)BackSince=Now;
        if(Now-BackSince>=1.1){Data[8]=3;return false;}
    }
    else BackSince=0.;
    Data[9]=uint32(Video.Sent());
    Data[10]=uint32(FMath::Abs(Pilot.Car.speed)*3600.);
    Data[11]=uint32(Pilot.Car.rpm);
    Data[12]=S.route;Data[13]=S.laps;
    Data[14]=uint32(S.timer*1000.);Data[15]=uint32(S.best*1000.);
    Data[16]=Pilot.Pad.Connected;Data[17]=Pilot.Paused;
    Data[18]=uint32(S.metres*100.);Data[19]=uint32(S.length*100.);
    Data[20]=S.checkpoint;Data[21]=S.checkpoints;
    Data[22]=uint32(S.last*1000.);
    Data[23]=Pilot.Car.bumps;Data[24]=Pilot.UnsupportedSteps;
    Data[25]=Pilot.ViewMode;
    const auto& D=Pilot.Duel;
    Data[26]=0x50525331u;
    Data[27]=uint32(D.active);
    Data[28]=uint32(D.place);Data[29]=uint32(D.pickups);Data[30]=uint32(D.passes);
    Data[31]=uint32(D.charge*1000.);
    Data[32]=uint32(D.following);Data[33]=uint32(D.burst);
    Data[34]=uint32(D.perfect);Data[35]=uint32(D.finish);
    Data[36]=uint32(D.reach*100.);Data[37]=uint32(D.lane>0.);
    Data[38]=uint32(D.chain);Data[39]=uint32(D.cars[0].speed*3600.);
    Data[40]=uint32(D.cars[1].speed*3600.);
    Data[41]=uint32(int32(D.lastGap*1000.));
    Data[42]=uint32(int32(D.lane*1000.));
    Data[43]=uint32(D.elapsed*1000.);
    Data[44]=uint32(S.running);
    Data[45]=uint32(int32((D.cars[0].s-D.travel)*100.));
    Data[46]=uint32(int32((D.cars[1].s-D.travel)*100.));
    Data[8]=Ready?2:1;
    return true;
}

void FTDRaceSession::Close()
{
    if(Data)Data[8]=3;
    Video.Stop();
    if(Data){::UnmapViewOfFile(const_cast<uint32*>(Data));Data=nullptr;}
    if(Handle){::CloseHandle(Handle);Handle=nullptr;}
}

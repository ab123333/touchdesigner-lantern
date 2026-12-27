#include "WestMode.h"
#include "TDRaceSession.h"
#include "ApexTrack.h"

#include "CT5Body.h"
#include "CT5Dash.h"
#include "WestPilot.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "Interfaces/IPluginManager.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogWestMode, Log, All);

#include "OrbitCapture.inl"

namespace WestModeDetail
{
    constexpr double FrameTime=1./30.;

    // Keep presets local to the standalone game. Never write UE editor
    // preferences, and leave the explicit offline capture settings intact.
    static void ApplyRoadPreset()
    {
        const TCHAR* Cmd=FCommandLine::Get();
        const bool Fast=FParse::Param(Cmd,TEXT("WestFast"));
        const bool Ultra=FParse::Param(Cmd,TEXT("WestUltra"));
#if WITH_EDITOR
        if(!Fast&&!Ultra&&!FParse::Param(Cmd,TEXT("WestBalanced"))) return;
#endif
        const auto Set=[](const TCHAR* Name, int32 Value)
        {
            if(IConsoleVariable* Var=IConsoleManager::Get().FindConsoleVariable(Name))
                Var->Set(Value,ECVF_SetByCode);
        };
        const int32 Q=Fast?1:Ultra?3:2;
        Set(TEXT("sg.ViewDistanceQuality"),Fast?2:3);
        Set(TEXT("sg.AntiAliasingQuality"),Ultra?3:2);
        Set(TEXT("sg.ShadowQuality"),Q);
        Set(TEXT("sg.GlobalIlluminationQuality"),Ultra?3:1);
        Set(TEXT("sg.ReflectionQuality"),Q);
        Set(TEXT("sg.PostProcessQuality"),Q);
        Set(TEXT("sg.TextureQuality"),3);
        Set(TEXT("sg.EffectsQuality"),Q);
        Set(TEXT("sg.FoliageQuality"),Q);
        Set(TEXT("sg.ShadingQuality"),Q);
        Set(TEXT("r.MotionBlurQuality"),0);
        Set(TEXT("r.ScreenPercentage"),Fast?55:Ultra?90:70);
        Set(TEXT("r.Streaming.PoolSize"),Ultra?3100:2700);
        if(!Ultra)
        {
            Set(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"),Fast?1:0);
            Set(TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional"),2);
            Set(TEXT("r.Shadow.Virtual.SMRT.SamplesPerRayDirectional"),2);
        }
        if(IConsoleVariable* Sharp=IConsoleManager::Get().FindConsoleVariable(TEXT("r.Tonemapper.Sharpen")))
            Sharp->Set(Ultra?.32f:.55f,ECVF_SetByCode);
        IConsoleManager::Get().CallAllConsoleVariableSinks();
    }

    static bool ReadCourse(CT5Route::Session& Race, int32 Id, const FString& Path,
                           double HalfWidth, double Deck)
    {
        FString Csv;
        if(!FFileHelper::LoadFileToString(Csv,*Path) ||
           !Race.LoadCsv(Id,TCHAR_TO_UTF8(*Csv),HalfWidth,Deck))
        {
            UE_LOG(LogWestMode,Error,TEXT("WEST cannot read course %d: %s. Expected x,y,z in metres."),Id,*Path);
            return false;
        }
        UE_LOG(LogWestMode,Display,TEXT("WEST course %d loaded from %s"),Id,*Path);
        return true;
    }

    // A synchronous pipe bounds memory and makes a slow encoder slow the render,
    // never the drive simulation or the alignment of PCM samples to video.
    struct FVideo
    {
        FString Directory, Encoder;
        FIntPoint Size=FIntPoint::ZeroValue;
        TArray<FColor> Pixels;
        FProcHandle Process;
        void* Feed=nullptr;
        int32 Count=0;

        bool OpenEncoder()
        {
            if((Size.X&1)||(Size.Y&1)) return false;
            void* ChildRead=nullptr;
            if(!FPlatformProcess::CreatePipe(ChildRead,Feed,true)) return false;
            const FString Output=Directory/TEXT("Take0000.mp4");
            const FString Args=FString::Printf(
                TEXT("-v error -y -f rawvideo -pixel_format bgra -video_size %dx%d -framerate 30 -i pipe:0 ")
                TEXT("-vf scale=iw:ih:out_color_matrix=bt709,format=yuv420p -threads 8 -c:v libx264 -crf 14 ")
                TEXT("-preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart \"%s\""),
                Size.X,Size.Y,*Output);
            Process=FPlatformProcess::CreateProc(*Encoder,*Args,false,true,true,nullptr,0,nullptr,nullptr,ChildRead);
            FPlatformProcess::ClosePipe(ChildRead,nullptr);
            return Process.IsValid();
        }

        bool Write(FViewport& View)
        {
            const FIntPoint Actual=View.GetSizeXY();
            if(Count==0) Size=Actual;
            if(Size!=Actual||Size.X<=0||Size.Y<=0||int64(Size.X)*Size.Y>MAX_int32/4 ||
               !View.ReadPixels(Pixels)||Pixels.Num()!=Size.X*Size.Y) return false;
            if(Encoder.IsEmpty())
            {
                const FString File=Directory/FString::Printf(TEXT("Frame%06d.bmp"),Count);
                if(!FFileHelper::CreateBitmap(*File,Size.X,Size.Y,Pixels.GetData())) return false;
            }
            else
            {
                if(Count==0&&!OpenEncoder()) return false;
                const uint8* Raw=reinterpret_cast<const uint8*>(Pixels.GetData());
                int32 Left=Pixels.Num()*4;
                while(Left>0)
                {
                    int32 Written=0;
                    if(!FPlatformProcess::WritePipe(Feed,Raw,Left,&Written)||Written<=0) return false;
                    Left-=Written;
                    Raw+=Written;
                }
            }
            ++Count;
            return true;
        }

        bool Close(FDriveSound& Sound)
        {
            bool Ok=true;
            if(Feed)
            {
                FPlatformProcess::ClosePipe(nullptr,Feed);
                Feed=nullptr;
            }
            if(Process.IsValid())
            {
                FPlatformProcess::WaitForProc(Process);
                int32 Result=-1;
                Ok=FPlatformProcess::GetProcReturnCode(Process,&Result)&&Result==0;
                FPlatformProcess::CloseProc(Process);
                UE_LOG(LogWestMode,Display,TEXT("WEST encoder exit %d"),Result);
            }
            if(Count>0)
            {
                const FString Audio=Directory/TEXT("Engine.s16le");
                Sound.SaveSoundtrack(Audio);
                Ok=Ok&&IFileManager::Get().FileSize(*Audio)==int64(Count)*1600;
                UE_LOG(LogWestMode,Display,TEXT("WEST video frames=%d size=%dx%d fps=30 PCM=24000Hz mono output=%s"),
                    Count,Size.X,Size.Y,*Directory);
            }
            return Ok;
        }
    };
}

struct FWestModeState
{
    FCT5Body Body;
    FTDRaceSession TD;
    FWestPilot Pilot;
    ApexTrack::FSignals Signals;
    TWeakObjectPtr<APawn> Axle;
    TWeakObjectPtr<ACameraActor> Camera;
    TWeakObjectPtr<APlayerController> Driver;
    TWeakObjectPtr<UGameViewportClient> Viewport;
    FDelegateHandle DrawHandle;
    WestModeDetail::FVideo Video;
    bool Test=false, Record=false, Auto=false, Started=false, Done=false, Pending=false;
    bool ChangedClock=false, WasFixed=false, OrbitTake=false;
    int32 Frames=660, Laps=1, Warmup=45, Step=0, Retry=0, Stalls=0, LastLap=0;
    double Limit=300., PriorDelta=0., LastWall=0., Peak=0., MaxGap=0., LastAdvance=0., LastDistance=0.;
    TArray<float> WallMs;
    FString TracePath, Rows;

    bool Configure()
    {
        const TCHAR* Cmd=FCommandLine::Get();
        Test=FParse::Param(Cmd,TEXT("WestTest"));
        Record=!Test&&FParse::Value(Cmd,TEXT("WestCapture="),Video.Directory);
        Auto=Test||Record||FParse::Param(Cmd,TEXT("WestAuto"));
        OrbitTake=Record&&FParse::Param(Cmd,TEXT("WestOrbitTake"));
        if(OrbitTake)
            if(auto* Scale=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))
                Scale->Set(100.f,ECVF_SetByCode);
        FParse::Value(Cmd,TEXT("WestFrames="),Frames);
        FParse::Value(Cmd,TEXT("WestLaps="),Laps);
        FParse::Value(Cmd,TEXT("WestLimit="),Limit);
        FParse::Value(Cmd,TEXT("WestWarmup="),Warmup);
        FParse::Value(Cmd,TEXT("WestCruise="),Pilot.CruiseMps);
        FParse::Value(Cmd,TEXT("WestGrip="),Pilot.CornerGrip);
        FParse::Value(Cmd,TEXT("WestBrake="),Pilot.BrakeAccel);
        FParse::Value(Cmd,TEXT("WestView="),Pilot.ViewMode);
        if(Frames<1||Frames>108000||Laps<1||Laps>100||!(Limit>0.&&Limit<=3600.)||
           Warmup<0||Warmup>3600||Pilot.ViewMode<0||Pilot.ViewMode>2||
           !(Pilot.CruiseMps>=1.&&Pilot.CruiseMps<=63.)||!(Pilot.CornerGrip>=1.&&Pilot.CornerGrip<=9.)||
           !(Pilot.BrakeAccel>=1.&&Pilot.BrakeAccel<=10.)) return false;
        if(!Test&&!Record) Warmup=0;
        if(Record)
        {
            if(Video.Directory.IsEmpty()) return false;
            Video.Directory=FPaths::ConvertRelativePathToFull(Video.Directory);
            if(!IFileManager::Get().MakeDirectory(*Video.Directory,true)) return false;
            if(FParse::Value(Cmd,TEXT("Encoder="),Video.Encoder) &&
               (!FPaths::GetBaseFilename(Video.Encoder).Equals(TEXT("ffmpeg"),ESearchCase::IgnoreCase)||
                !IFileManager::Get().FileExists(*Video.Encoder))) return false;
            TracePath=Video.Directory/TEXT("Drive.csv");
        }
        if(Test) TracePath=FPaths::ProjectSavedDir()/TEXT("West/Drive.csv");
        FParse::Value(Cmd,TEXT("WestTrace="),TracePath);
        if(!TracePath.IsEmpty())
        {
            TracePath=FPaths::ConvertRelativePathToFull(TracePath);
            if(!IFileManager::Get().MakeDirectory(*FPaths::GetPath(TracePath),true)) return false;
            Rows=TEXT("frame,t_s,x_m,y_m,z_m,yaw_rad,kmh,rpm,gear,throttle,brake,steer_rad,course,along_m,gap_m,gate,lap,lap_s,hits,unsupported,cam_retracts,step_ms\n");
        }

        const auto Plugin=IPluginManager::Get().FindPlugin(TEXT("CT5Race"));
        if(!Plugin.IsValid()) return false;
        const FString Root=Plugin->GetContentDir()/TEXT("Routes");
        FString Primary=Root/TEXT("West.csv"), Second=Root/TEXT("West2.csv");
        const FString Market=Root/TEXT("Market.csv");
        const FString Circuit=Root/TEXT("Apex.csv");
        int32 Course=IFileManager::Get().FileExists(*Circuit)?3:0;
        double HalfWidth=7., Deck=2.1;
        FParse::Value(Cmd,TEXT("WestWidth="),HalfWidth);
        FParse::Value(Cmd,TEXT("WestDeck="),Deck);
        FParse::Value(Cmd,TEXT("WestCourse="),Course);
        const bool Custom=FParse::Value(Cmd,TEXT("WestRoute="),Primary);
        const bool Other=FParse::Value(Cmd,TEXT("WestRoute2="),Second);
        // An explicit single-route survey must not pick up another map's loop.
        if(Custom&&!FParse::Value(Cmd,TEXT("WestCourse="),Course)) Course=0;
        if(!WestModeDetail::ReadCourse(Pilot.Race,0,Primary,HalfWidth,Deck)) return false;
        if((Other||(!Custom&&IFileManager::Get().FileExists(*Second)))&&
           !WestModeDetail::ReadCourse(Pilot.Race,1,Second,FMath::Min(5.,HalfWidth),Deck)) return false;
        if(!Custom&&IFileManager::Get().FileExists(*Market)&&
           !WestModeDetail::ReadCourse(Pilot.Race,2,Market,FMath::Min(5.,HalfWidth),Deck)) return false;
        if(!Custom&&IFileManager::Get().FileExists(*Circuit)&&!WestModeDetail::ReadCourse(Pilot.Race,3,Circuit,8.8,Deck)) return false;
        return Pilot.Race.Select(Course);
    }

    void Measure()
    {
        const auto& C=Pilot.Car;
        const auto& S=Pilot.Race.State();
        const double Now=FPlatformTime::Seconds();
        const double Ms=LastWall>0.?(Now-LastWall)*1000.:0.;
        LastWall=Now;
        if((Test||Record)&&Step>1) WallMs.Add(float(Ms));
        Peak=FMath::Max(Peak,C.speed*3.6);
        MaxGap=FMath::Max(MaxGap,S.gap);
        if(C.travel>LastDistance+.5) { LastAdvance=Pilot.Clock; LastDistance=C.travel; }
        if(!TracePath.IsEmpty()&&Step<=108000)
        {
            Rows.Appendf(TEXT("%d,%.6f,%.4f,%.4f,%.4f,%.6f,%.3f,%.1f,%d,%.4f,%.4f,%.5f,%d,%.3f,%.3f,%d,%d,%.4f,%d,%d,%d,%.3f\n"),
                Step-1,Pilot.Clock,C.pos.x,C.pos.y,C.z,C.yaw,C.speed*3.6,C.rpm,C.reverse?-1:C.gear,
                C.throttle,C.braking,C.lock,S.route,S.metres,S.gap,S.checkpoint,S.laps,S.timer,
                C.bumps,Pilot.UnsupportedSteps,Pilot.CameraRetractions,Ms);
        }
        if(S.finished)
        {
            LastLap=S.laps;
            UE_LOG(LogWestMode,Display,TEXT("WEST LAP route=%d lap=%d time=%.3f best=%.3f hits=%d"),S.route,S.laps,S.last,S.best,C.bumps);
        }
        if((Auto||!TracePath.IsEmpty())&&(Step==1||Step%30==0))
            UE_LOG(LogWestMode,Display,TEXT("WEST frame=%d t=%.2f xyz=%.2f,%.2f,%.2f kmh=%.2f m=%.2f gap=%.2f gate=%d/%d hits=%d unsupported=%d"),
                Step,Pilot.Clock,C.pos.x,C.pos.y,C.z,C.speed*3.6,S.metres,S.gap,S.checkpoint,S.checkpoints,C.bumps,Pilot.UnsupportedSteps);
    }

    bool Close()
    {
        if(auto* Client=Viewport.Get()) Client->OnEndDraw().Remove(DrawHandle);
        TD.Close();
        bool Ok=Video.Close(Pilot.Sound);
        if(!Rows.IsEmpty())
        {
            const bool Saved=FFileHelper::SaveStringToFile(Rows,*TracePath,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            UE_LOG(LogWestMode,Display,TEXT("WEST trace saved=%d %s"),int32(Saved),*TracePath);
            Ok=Ok&&Saved;
        }
        double TotalMs=0.;
        for(float T:WallMs) TotalMs+=T;
        WallMs.Sort();
        const double Fps=TotalMs>0.?1000.*WallMs.Num()/TotalMs:0.;
        const float P95=WallMs.IsEmpty()?0.f:WallMs[(WallMs.Num()-1)*95/100];
        const auto& C=Pilot.Car;
        const auto& S=Pilot.Race.State();
        UE_LOG(LogWestMode,Display,TEXT("WEST RESULT mode=%s steps=%d sim=%.3f laps=%d last=%.3f length=%.2f travel=%.2f peak_kmh=%.2f max_gap=%.3f hits=%d unsupported=%d camera=%d shifts=%d fps=%.2f p95_ms=%.2f pad_reports=%llu pad_writes=%llu"),
            Test?TEXT("test"):Record?TEXT("capture"):Auto?TEXT("auto"):TEXT("play"),
            Step,Pilot.Clock,S.laps,S.last,S.length,C.travel,Peak,MaxGap,C.bumps,Pilot.UnsupportedSteps,
            Pilot.CameraRetractions,C.shifts,Fps,P95,(unsigned long long)Pilot.Pad.Reports,(unsigned long long)Pilot.Pad.Writes);
        Pilot.Close();
        Body.Detach();
        if(ChangedClock)
        {
            FApp::SetFixedDeltaTime(PriorDelta);
            FApp::SetUseFixedTimeStep(WasFixed);
            ChangedClock=false;
        }
        return Ok;
    }
};

AWestMode::AWestMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=ACT5Dash::StaticClass();
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
}

void AWestMode::BeginPlay()
{
    Super::BeginPlay();
    if(GetWorld()->WorldType==EWorldType::Game) WestModeDetail::ApplyRoadPreset();
    Run=MakeShared<FWestModeState>();
    auto& R=*Run;
    if(!R.TD.Open(GetWorld()->GetGameViewport()) || !R.Configure() || (R.Pilot.Race.Has(3) && !ApexTrack::Build(GetWorld(),R.Pilot.Race,R.Signals)))
    {
        Finish(false,TEXT("Check route CSV, course, capture path and command-line parameters"));
        return;
    }
    if((R.Record||R.Test)&&GetWorld()->WorldType!=EWorldType::PIE)
    {
        R.WasFixed=FApp::UseFixedTimeStep();
        R.PriorDelta=FApp::GetFixedDeltaTime();
        R.ChangedClock=true;
        FApp::SetFixedDeltaTime(WestModeDetail::FrameTime);
        FApp::SetUseFixedTimeStep(true);
    }
    if(R.Record)
    {
        auto* Client=GetWorld()->GetGameViewport();
        if(!Client)
        {
            Finish(false,TEXT("Capture requires a rendered viewport"));
            return;
        }
        R.Viewport=Client;
        R.DrawHandle=Client->OnEndDraw().AddUObject(this,&AWestMode::CaptureViewport);
    }
    StartDriver();
}

void AWestMode::StartDriver()
{
    auto& R=*Run;
    auto* World=GetWorld();
    auto* PC=World->GetFirstPlayerController();
    if(!PC||!PC->IsLocalController()) return;

    if(!R.Axle.IsValid())
    {
        // Place the streaming source at the surveyed elevation before the
        // first wheel trace. There is no implicit sea level or fallback floor.
        const CT5Route::Pose Start=R.Pilot.Race.At(0.);
        const FVector P=FVector(Start.position.x,Start.position.y,Start.position.z)*100.;
        const FRotator Yaw(0.,FMath::RadiansToDegrees(FMath::Atan2(Start.forward.y,Start.forward.x)),0.);
        FActorSpawnParameters Spawn;
        Spawn.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        Spawn.ObjectFlags|=RF_Transient;
        auto* Axle=World->SpawnActor<APawn>(APawn::StaticClass(),P,Yaw,Spawn);
        auto* Camera=World->SpawnActor<ACameraActor>(ACameraActor::StaticClass(),P+FVector(0.,0.,220.),Yaw,Spawn);
        if(!Axle||!Camera)
        {
            Finish(false,TEXT("Unable to spawn the CT5 or camera"));
            return;
        }
        auto* Ground=NewObject<USceneComponent>(Axle,TEXT("CT5Axle"),RF_Transient);
        Axle->AddInstanceComponent(Ground);
        Ground->SetMobility(EComponentMobility::Movable);
        Axle->SetRootComponent(Ground);
        Ground->SetWorldLocationAndRotation(P,Yaw);
        Ground->RegisterComponent();
        Axle->SetActorEnableCollision(false);
        Camera->GetCameraComponent()->bConstrainAspectRatio=false;
        PC->bAutoManageActiveCameraTarget=false;
        PC->Possess(Axle);
        PC->SetViewTarget(Camera);
        if(!Cast<ACT5Dash>(PC->GetHUD())) PC->ClientSetHUD(ACT5Dash::StaticClass());
        AddTickPrerequisiteActor(PC);
        R.Axle=Axle;
        R.Camera=Camera;
        R.Driver=PC;
        if(!R.Body.Attach(Ground))
        {
            Finish(false,TEXT("CT5 body or paint material missing"));
            return;
        }
#if WITH_EDITOR
        if(R.Record||R.Test) FAssetCompilingManager::Get().FinishAllCompilation();
#endif
    }
    // Level streaming can finish after BeginPlay. Retry without teleporting
    // through buildings or accepting the wrong side of a bridge.
    if(!R.Pilot.Start(R.Axle.Get(),R.Camera.Get(),PC,&R.Body,R.Auto)) return;
    if(R.OrbitTake)
    {
        if(auto* Dash=Cast<ACT5Dash>(PC->GetHUD())) {Dash->Visible=false; Dash->Lights=0;}
        PositionOrbitCamera(R.Camera.Get(),R.Pilot,0.);
    }
    R.Started=true;
    UE_LOG(LogWestMode,Display,TEXT("WEST READY course=%d auto=%d capture=%d test=%d warmup=%d cruise=%.2f"),
        R.Pilot.Race.State().route,int32(R.Auto),int32(R.Record),int32(R.Test),R.Warmup,R.Pilot.CruiseMps);
}

void AWestMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(!Run||Run->Done) return;
    auto& R=*Run;
    if(!R.Started)
    {
        if(++R.Retry>600) Finish(false,TEXT("No supported CT5 spawn near the start of this route"));
        else if(R.Retry%10==0) StartDriver();
        return;
    }
    if(!R.Driver.IsValid()||!R.Camera.IsValid()||!R.Axle.IsValid()||!R.Body.IsReady())
    {
        Finish(false,TEXT("Driver, camera or CT5 was unloaded"));
        return;
    }
    if(R.TD.Enabled)
    {
        if(!R.TD.Poll(R.Pilot)){Finish(true,TEXT("Returned to TouchDesigner"));return;}
        if(!R.TD.Ready)return;
    }
    if(R.Warmup>0)
    {
        --R.Warmup;
        return;
    }
    if(R.Pending)
    {
        if(++R.Stalls>180) Finish(false,TEXT("No rendered frames received from game viewport"));
        return;
    }
    if(R.OrbitTake)
        PositionOrbitCamera(R.Camera.Get(),R.Pilot,R.Step*WestModeDetail::FrameTime);
    else R.Pilot.Tick((R.Test||R.Record)?float(WestModeDetail::FrameTime):DeltaSeconds);
    if(auto* Dash=Cast<ACT5Dash>(R.Driver->GetHUD())) R.Signals.Set(Dash->Lights);
    ++R.Step;
    R.Measure();
    if(R.Record)
    {
        // Read back only once the viewport has drawn this exact step, HUD
        // included. A skipped render cannot silently drop a telemetry frame.
        R.Pending=true;
        R.Stalls=0;
    }
    else if(R.Test)
    {
        const auto& S=R.Pilot.Race.State();
        if(S.laps>=R.Laps)
            Finish(R.Pilot.Car.bumps==0&&R.Pilot.UnsupportedSteps==0,TEXT("Lap check complete"));
        else if(R.Pilot.Clock>=R.Limit||R.Pilot.Clock-R.LastAdvance>6.)
            Finish(false,TEXT("Lap stalled or exceeded -WestLimit"));
    }
}

void AWestMode::CaptureViewport()
{
    if(!Run||Run->Done||!Run->Pending) return;
    auto& R=*Run;
    auto* Client=R.Viewport.Get();
    if(!Client||!Client->Viewport) return;
    R.Pending=false;
    if(!R.Video.Write(*Client->Viewport))
    {
        Finish(false,TEXT("Viewport readback or output failed. Check dimensions, disk space and encoder."));
        return;
    }
    const auto& C=R.Pilot.Car;
    R.Pilot.Sound.RecordFrame(float(C.rpm),float(FMath::Abs(C.speed)*3.6),float(C.throttle),
                              float(C.slip),float(C.change),float(C.impact));
    if(R.Video.Count>=R.Frames) Finish(true,TEXT("Capture complete"));
}

void AWestMode::Finish(bool bSuccess,const TCHAR* Reason)
{
    if(!Run||Run->Done) return;
    auto& R=*Run;
    R.Done=true;
    const bool Closed=R.Close();
    bSuccess=bSuccess&&Closed;
    if(bSuccess)
    {
        UE_LOG(LogWestMode,Display,TEXT("WEST PASS %s"),Reason);
    }
    else
    {
        UE_LOG(LogWestMode,Error,TEXT("WEST FAIL %s (output closed=%d)"),Reason,int32(Closed));
        if(GEngine) GEngine->AddOnScreenDebugMessage(-1,60.f,FColor::Red,Reason);
    }
    if((R.Record||R.Test||R.TD.Enabled)&&GetWorld()->WorldType!=EWorldType::PIE)
        FPlatformMisc::RequestExitWithStatus(false,bSuccess?0:1);
}

void AWestMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if(Run&&!Run->Done)
    {
        Run->Done=true;
        Run->Close();
    }
    Run.Reset();
    Super::EndPlay(EndPlayReason);
}

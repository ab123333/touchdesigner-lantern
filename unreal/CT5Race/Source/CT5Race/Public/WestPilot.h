#pragma once

#include "CoreMinimal.h"
#include "CT5Route.h"
#include "DriveSim.h"
#include "DrivePad.h"
#include "DriveSound.h"
#include "Pursuit.h"
#include "CT5Body.h"
class UProceduralMeshComponent;

class AActor;
class ACameraActor;
class APlayerController;
class ACT5Dash;
class FCT5Body;
struct FHitResult;

// Game thread only. The game mode owns the movable axle-root actor, the
// attached visual body, camera and controller. Close before releasing them.
class CT5RACE_API FWestPilot final
{
public:
    FWestPilot() = default;
    ~FWestPilot();
    FWestPilot(const FWestPilot&) = delete;
    FWestPilot& operator=(const FWestPilot&) = delete;

    // Preload Race in metres in UE world axes. Start returns false if neither
    // the requested start nor a nearby clear, supported pose is loaded yet.
    bool Start(AActor* Vehicle, ACameraActor* Camera, APlayerController* PC,
               FCT5Body* Body, bool bAutomated=false);
    void Close();
    bool Reset(bool ToStart);
    void Tick(float Dt, const Raven::Control* Override=nullptr);

    CT5Route::Session Race;
    LanternRace::State Duel;
    bool Solo=false, BoostHeld=false;
    Raven::Car Car;
    FDrivePad Pad;
    FDriveSound Sound;

    // Automated mode drives with normal pedals/steering. No physical HID I/O.
    // Override can instead supply one explicit input sample for this frame.
    double CruiseMps=22., CornerGrip=5.2, BrakeAccel=6., AutoLook=0.;
    bool AutoBack=false;
    int32 ViewMode=0;
    bool FromTD=false,TDFocus=false;
    uint32 TDHeld=0,TDEdge=0;
    bool MapOn=true, Paused=false, Lost=false, FeedbackOn=true;
    int32 UnsupportedSteps=0, CameraRetractions=0;
    double Clock=0.;

private:
    TWeakObjectPtr<AActor> Root;
    TWeakObjectPtr<ACameraActor> Eye;
    TWeakObjectPtr<APlayerController> Controller;
    TWeakObjectPtr<ACT5Dash> Hud;
    FCT5Body* Visuals=nullptr;
    Raven::Road Tangent;
    struct FContact
    {
        double Height=0.;
        FVector Normal=FVector::UpVector;
    };
    FContact Tyres[4];
    double Accumulator=0., KeySteer=0., Look=0., CameraYaw=0., CameraZ=0., ArmLength=0.;
    double NoticeUntil=0.;
    double GreenAt=-1.;
    FString Notice;
    int32 LastButtons=0, LastView=-1;
    bool WheelOn=false;
    double WheelZero=0.;
    int32 WheelGain=0;
    bool Automated=false, WasConnected=false, HadFocus=false, LastBack=false, Cut=true;

    FCT5Body Challengers[2];
    TWeakObjectPtr<USceneComponent> Axles[2];
    TWeakObjectPtr<UProceduralMeshComponent> Hoops[2];
    void SetupField();
    void ClearField();
    void MoveField();
    void Announce(const TCHAR* Message);
    void UpdateHud();
    void Mute();
    Raven::Control ReadControls(double Dt, double& Pan, bool& Back);
    Raven::Control Follow() const;
    void Step(const Raven::Control& Input);
    bool Ground(const Raven::Car& Before, bool Spawn);
    bool Sweep(const Raven::Car& From, const Raven::Car& To, FHitResult& Hit, bool Spawn) const;
    void Collide(const Raven::Car& Before);
    void Pose(double Dt, bool Back);
};

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "Pursuit.h"
#include "CT5Dash.generated.h"

namespace CT5Route { class Session; }

// Player-owned telemetry is read on the game thread. The owner must detach
// its session before destroying it or handing the HUD to another vehicle.
UCLASS()
class CT5RACE_API ACT5Dash : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;

    const CT5Route::Session* Race=nullptr;
    double SpeedKmh=0., Rpm=0.;
    int32 WheelDegrees=0;
    float WheelPosition=0.f;
    int32 Gear=1; // negative is reverse, zero is neutral
    int32 Lights=0; // seconds to go, -1 green, 0 off
    bool Visible=true, Paused=false, Connected=false, Haptics=true, Motors=true, Lost=false;
    bool Handbrake=false, AbsActive=false, Sliding=false;
    FVector PositionM=FVector::ZeroVector, Forward=FVector::ForwardVector;
    FString Notice;
    LanternRace::State Duel;
private:
    int32 LastLapRoute=-1;
    double ShowLapUntil=0.;
};

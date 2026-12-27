#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "WestMode.generated.h"

struct FWestModeState;

// A single local driver. The level owns the environment and road collision.
// Routes/West.csv and the optional West2.csv use UE world axes in metres.
UCLASS()
class CT5RACE_API AWestMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AWestMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    TSharedPtr<FWestModeState> Run;
    void StartDriver();
    void CaptureViewport();
    void Finish(bool bSuccess, const TCHAR* Reason);
};

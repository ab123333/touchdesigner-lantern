#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "CairnMode.generated.h"
struct FCrypt;
UCLASS()
class ACairnMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACairnMode();
    void BeginPlay() override;
    void Tick(float Second) override;
    void EndPlay(const EEndPlayReason::Type Reason) override;
    TSharedPtr<FCrypt> Crypt;
};

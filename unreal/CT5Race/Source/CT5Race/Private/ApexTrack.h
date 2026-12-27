#pragma once
#include "CoreMinimal.h"
class UWorld;
class UPrimitiveComponent;
namespace CT5Route { class Session; }
namespace ApexTrack
{
    struct FSignals
    {
        TWeakObjectPtr<UPrimitiveComponent> Panel[4];
        int32 Last=99;
        void Set(int32 Phase);
    };
    bool Build(UWorld* World,const CT5Route::Session& Source,FSignals& Signals);
}

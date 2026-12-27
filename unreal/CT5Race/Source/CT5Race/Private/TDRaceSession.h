#pragma once
#include "CoreMinimal.h"
#include "TDRaceVideo.h"
class FWestPilot;
class UGameViewportClient;

// Optional local bridge. The normal game never opens a mapping or reads TD input.
class FTDRaceSession
{
public:
    ~FTDRaceSession(){Close();}
    bool Open(UGameViewportClient* Viewport);
    bool Poll(FWestPilot& Pilot);
    void Close();
    bool Enabled=false, Ready=false;
private:
    FTDRaceVideo Video;
    void* Handle=nullptr;
    volatile uint32* Data=nullptr;
    uint32 Heartbeat=0, LastToggles=0;
    double LastSeen=0., BackSince=0.;
};

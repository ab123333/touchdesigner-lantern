#pragma once
#include "CoreMinimal.h"

class UGameViewportClient;

// Local sender for TouchDesigner's Shared Mem In TOP. Start/Stop on the game thread.
class FTDRaceVideo final
{
public:
    FTDRaceVideo() = default;
    ~FTDRaceVideo();
    FTDRaceVideo(const FTDRaceVideo&) = delete;
    FTDRaceVideo& operator=(const FTDRaceVideo&) = delete;
    bool Start(const FString& Channel, UGameViewportClient* Viewport);
    void Stop();
    uint64 Sent() const;

private:
    struct FSender;
    TSharedPtr<FSender, ESPMode::ThreadSafe> Sender;
    TWeakObjectPtr<UGameViewportClient> Client;
    FDelegateHandle Hook;
    uint64 PreviousCount = 0;
};

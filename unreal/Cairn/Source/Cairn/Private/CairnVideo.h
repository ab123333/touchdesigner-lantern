#pragma once
#include "CoreMinimal.h"

class UGameViewportClient;

// Local sender for TouchDesigner's Shared Mem In TOP. Start/Stop on the game thread.
class FCairnVideo final
{
public:
    FCairnVideo() = default;
    ~FCairnVideo();
    FCairnVideo(const FCairnVideo&) = delete;
    FCairnVideo& operator=(const FCairnVideo&) = delete;
    bool Start(const FString& Channel, UGameViewportClient* Viewport,float RenderLimit);
    void Stop();
    uint64 Sent() const;

private:
    struct FSender;
    TSharedPtr<FSender, ESPMode::ThreadSafe> Sender;
    TWeakObjectPtr<UGameViewportClient> Client;
    FDelegateHandle Hook;
    uint64 PreviousCount = 0;
};

#include "CairnVideo.h"
#include "Engine/GameViewportClient.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RenderingThread.h"
#include "RHIGPUReadback.h"
#include "UnrealClient.h"
#include "Windows/WindowsHWrapper.h"
#include <atomic>

namespace CairnVideo
{
    // Fixed-width interop layout for TD's Windows local TOP protocol. The two
    // padding fields do not change TOP offsets. Script TOP can observe Frame.
    struct FHeader
    {
        uint32 Magic = 0xd95ef835;
        int32 Version = 1, Width = 0, Height = 0;
        float AspectX = 0.f, AspectY = 0.f;
        uint32 Format = 44, Padding = 0;
        int64 Bytes = 0;
        int32 Offset = 48;
        uint32 Frame = 0;
    };
    static_assert(sizeof(FHeader)==48 && offsetof(FHeader,Bytes)==32);
    struct FInfo
    {
        uint32 Magic = 0x56ed34ba, Version = 2;
        uint8 Acknowledged = 0, Reserved = 0;
        uint16 Suffix[32] = {};
        uint8 Detached = 0, Padding = 0;
    };
    static_assert(sizeof(FInfo)==76 && offsetof(FInfo,Detached)==74);

    struct FMapping
    {
        void* Object=nullptr;
        void* Gate=nullptr;
        void* Address=nullptr;
        uint32 Capacity=0;

        ~FMapping()
        {
            if(Address) ::UnmapViewOfFile(Address);
            if(Object) ::CloseHandle(Object);
            if(Gate) ::CloseHandle(Gate);
        }
        bool Create(const FString& Name,uint32 Bytes)
        {
            Gate=::CreateMutexW(nullptr,false,*(Name+TEXT("Mutex")));
            if(!Gate)return false;
            Object=::CreateFileMappingW(INVALID_HANDLE_VALUE,nullptr,PAGE_READWRITE,0,Bytes,*Name);
            if(!Object||::GetLastError()==ERROR_ALREADY_EXISTS)return false;
            Address=::MapViewOfFile(Object,FILE_MAP_ALL_ACCESS,0,0,Bytes);
            Capacity=Bytes;
            return Address!=nullptr;
        }
        bool Lock(uint32 WaitMs=0) const
        {
            const auto Code=::WaitForSingleObject(Gate,WaitMs);
            return Code==WAIT_OBJECT_0||Code==WAIT_ABANDONED;
        }
        void Unlock() const {::ReleaseMutex(Gate);}
    };

    struct FPending
    {
        TUniquePtr<FRHIGPUTextureReadback> Buffer;
        FIntPoint Size=FIntPoint::ZeroValue;
        EPixelFormat Format=PF_Unknown;
        bool InFlight=false;
        bool WasLate=false;
        double Requested=0.;
    };

    // Output is opaque BGRA8, with the low Y row first as expected by TD.
    static void Row(uint32* Out,const uint32* In,int32 Width,EPixelFormat Format)
    {
        if(Format==PF_B8G8R8A8)
        {
            for(int32 X=0;X<Width;++X) Out[X]=In[X]|0xff000000u;
        }
        else if(Format==PF_R8G8B8A8)
        {
            for(int32 X=0;X<Width;++X)
            {
                const uint32 C=In[X];
                Out[X]=0xff000000u|((C&255u)<<16)|(C&0xff00u)|((C>>16)&255u);
            }
        }
        else // DXGI_FORMAT_R10G10B10A2_UNORM
        {
            for(int32 X=0;X<Width;++X)
            {
                const uint32 C=In[X];
                Out[X]=0xff000000u|((C&0x3fcu)<<14)|((C>>4)&0xff00u)|((C>>22)&255u);
            }
        }
    }
}

struct FCairnVideo::FSender
{
    std::atomic<uint64> Counter{0};
    std::atomic<bool> Closing{false};
    CairnVideo::FMapping Pixels;
    CairnVideo::FMapping Info;
    CairnVideo::FPending Slots[3];
    int32 Next=0,Pending=0;
    double Interval=0.,Deadline=0.,Period=1./60.;
    bool FormatWarning=false;
    double PreviousPair=-1., LastPair=-1., SmoothUntil=-1.;

    bool Open(const FString& Channel,FIntPoint Target)
    {
        if(Channel.IsEmpty()||Channel.Len()>120||Channel.Contains(TEXT("\\")))return false;
        int32 Rate=60;
        FParse::Value(FCommandLine::Get(),TEXT("TDVideoFPS="),Rate);
        Interval=Rate>0 ? 1./FMath::Min(240,Rate) : 0.;
        // Reserve space for the final window size even when booting at a
        // temporary resolution. No CPU commit beyond the rows actually used.
        const FString Main=FString(TEXT("TouchSHM"))+Channel;
        const int64 Area=FMath::Max<int64>(1920*1080,int64(Target.X)*Target.Y);
        if(Area>8192*8192 || !Pixels.Create(Main,uint32(Area*4+48)))return false;
        if(!Pixels.Lock())return false;
        CairnVideo::FHeader Head;
        Head.Width=Head.Height=1;
        Head.AspectX=Head.AspectY=1.f;
        Head.Bytes=4;
        FMemory::Memcpy(Pixels.Address,&Head,sizeof(Head));
        FMemory::Memzero(static_cast<uint8*>(Pixels.Address)+48,4);
        Pixels.Unlock();
        if(!Info.Create(FString(TEXT("TouchSHM"))+Main+TEXT("4jhd783h"),sizeof(CairnVideo::FInfo)))return false;
        if(!Info.Lock())return false;
        const CairnVideo::FInfo Data;
        FMemory::Memcpy(Info.Address,&Data,sizeof(Data));
        Info.Unlock();
        return true;
    }
    ~FSender()
    {
        if(Info.Address&&Info.Lock())
        {
            static_cast<CairnVideo::FInfo*>(Info.Address)->Detached=1;
            Info.Unlock();
        }
    }
    void Publish(CairnVideo::FPending& Item)
    {
        // The 60 Hz TD reader may still be finishing its channel copy.
        // Bound the wait so a slow or suspended receiver cannot stall play.
        if(!Pixels.Lock(1))return;
        int32 Pitch=0;
        const auto* Src=static_cast<const uint32*>(Item.Buffer->Lock(Pitch));
        const int32 W=Item.Size.X,H=Item.Size.Y;
        if(Src && Pitch>=W)
        {
            auto* Base=static_cast<uint8*>(Pixels.Address);
            auto* Dest=reinterpret_cast<uint32*>(Base+48);
            for(int32 Y=0;Y<H;++Y)
                CairnVideo::Row(Dest+(H-1-Y)*W,Src+Y*Pitch,W,Item.Format);
            CairnVideo::FHeader Head;
            Head.Width=W; Head.Height=H; Head.Bytes=int64(W)*H*4;
            Head.AspectX=float(W); Head.AspectY=float(H);
            Head.Frame=uint32(Counter.load(std::memory_order_relaxed)+1);
            FMemory::Memcpy(Base,&Head,sizeof(Head));
            Counter.fetch_add(1,std::memory_order_relaxed);
        }
        if(Src)Item.Buffer->Unlock();
        Pixels.Unlock();
    }
    void Capture(FRHICommandListImmediate& Cmd,FViewport* GameViewport)
    {
        if(Closing.load(std::memory_order_acquire))return;
        // The ring and readbacks belong to the render thread exclusively.
        // DX11 can finish two adjacent copies on one tick and none on
        // the next. Repeatedly discarding the first then halves the visible
        // camera rate. Only absorb recurring pairs, tracking real GPU misses
        // separately from a frame we deliberately left in the queue.
        const double Now=FPlatformTime::Seconds();
        CairnVideo::FPending* Latest=nullptr;
        while(Pending>0)
        {
            auto& Item=Slots[(Next+3-Pending)%3];
            if(!Item.InFlight)break;
            if(!Item.Buffer->IsReady()){
                Item.WasLate=true;
                break;
            }
            if(Latest && Pending==1 && Now-Item.Requested<1.4*Period && Now-Latest->Requested<2.53*Period){
                if(Latest->WasLate && !Item.WasLate){
                    // Measure the burst window in render ticks. At 30 Hz
                    // even a perfectly punctual copy is already 33 ms old.
                    // A single late frame never forces an extra queued frame.
                    if(Now-PreviousPair<9.*Period)SmoothUntil=Now+9.*Period;
                    PreviousPair=LastPair;
                    LastPair=Now;
                }
                // Leave at most one fresh frame for the next tick. A slow
                // frame, pause or a return to regular cadence drains the
                // queue as usual. No busy-wait, duplicated frame or GPU flush.
                if(Now<SmoothUntil)break;
            }
            Latest=&Item;
            Item.InFlight=false;
            --Pending;
        }
        if(Latest)Publish(*Latest);
        if(Pending>=3)return;
        const double Time=FPlatformTime::Seconds();
        if(Time<Deadline)return;
        const FTextureRHIRef& Target=GameViewport->GetRenderTargetTexture();
        auto* Texture=Target.GetReference();
        if(!Texture)return;
        const FIntPoint Size=Texture->GetDesc().Extent;
        const EPixelFormat Format=Texture->GetFormat();
        if(Size.X<1||Size.Y<1||int64(Size.X)*Size.Y*4+48>Pixels.Capacity||
           (Format!=PF_B8G8R8A8&&Format!=PF_R8G8B8A8&&Format!=PF_A2B10G10R10))
        {
            if(!FormatWarning) UE_LOG(LogTemp,Warning,TEXT("TD TOP unsupported source: %dx%d format %d"),Size.X,Size.Y,int32(Format));
            FormatWarning=true;
            return;
        }
        auto& Item=Slots[Next];
        if(!Item.Buffer||Item.Size!=Size||Item.Format!=Format)
            Item.Buffer=MakeUnique<FRHIGPUTextureReadback>(FName(TEXT("RaceTDStaging")));
        Item.Size=Size;
        Item.Format=Format;
        Cmd.Transition(FRHITransitionInfo(Texture,ERHIAccess::Unknown,ERHIAccess::CopySrc));
        Item.Buffer->EnqueueCopy(Cmd,Texture);
        Cmd.Transition(FRHITransitionInfo(Texture,ERHIAccess::CopySrc,ERHIAccess::RTV));
        Item.Requested=Now;
        Item.WasLate=false;
        Item.InFlight=true;
        ++Pending;
        Next=(Next+1)%3;
        Deadline=FMath::Max(Deadline+Interval,Time);
        if(Deadline<=Time) Deadline=Time+Interval;
    }
};

FCairnVideo::~FCairnVideo(){Stop();}

bool FCairnVideo::Start(const FString& Channel,UGameViewportClient* Viewport,float RenderLimit)
{
    check(IsInGameThread());
    Stop();
    PreviousCount=0;
    if(!Viewport)return false;
    auto State=MakeShared<FSender,ESPMode::ThreadSafe>();
    if(!State->Open(Channel,Viewport->Viewport?Viewport->Viewport->GetSizeXY():FIntPoint::ZeroValue))return false;
    State->Period=1./FMath::Clamp(double(RenderLimit),24.,60.);
    Client=Viewport;
    Sender=State;
    Hook=Viewport->OnEndDraw().AddLambda([State,Viewport]()
    {
        // Works with -RenderOffscreen. No window presentation is required.
        FViewport* Surface=Viewport->Viewport;
        if(!Surface||State->Closing.load(std::memory_order_acquire))return;
        ENQUEUE_RENDER_COMMAND(CT5PublishToTD)([State,Surface](FRHICommandListImmediate& Cmd)
        {
            State->Capture(Cmd,Surface);
        });
    });
    return true;
}

uint64 FCairnVideo::Sent() const
{
    return Sender.IsValid()? Sender->Counter.load(std::memory_order_relaxed):PreviousCount;
}

void FCairnVideo::Stop()
{
    if(!Sender.IsValid())return;
    check(IsInGameThread());
    Sender->Closing.store(true,std::memory_order_release);
    if(Client.IsValid()) Client->OnEndDraw().Remove(Hook);
    Hook.Reset();
    Client.Reset();
    PreviousCount=Sent();
    // A final render command owns the last reference. Outstanding readbacks
    // cannot outlive their ring, nor dereference a destroyed game mode.
    ENQUEUE_RENDER_COMMAND(CT5RetireTD)([KeepAlive=MoveTemp(Sender)](FRHICommandListImmediate& Cmd)
    {
        for(auto& Slot:KeepAlive->Slots) Slot.Buffer.Reset();
    });
}

#pragma once
#include "CoreMinimal.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "GameFramework/Actor.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Sound/SoundWaveProcedural.h"
#include "Misc/FileHelper.h"
#include <atomic>

// Mono near-car perspective. The audio thread synthesizes requested frames at
// its own rate. No readback, sample files or UObject callbacks into gameplay.
class FDriveSound final
{
    static constexpr int32 Rate = 24000;
    struct FSynth
    {
        std::atomic<float> RPM{780.f}, Road{0.f}, Load{0.f}, Skid{0.f}, Shift{0.f}, Hit{0.f};
        std::atomic<bool> Muted{true};
        TArray<int16> Buffer;
        uint32 Seed=0x15392f7u;
        float Crank=0, Motor=780, Pedal=0, Speed=0, Scrub=0, ShiftEnv=0, Knock=0, Gain=0;
        float Bass=0, Low=0, Mid=0, Air=0, Tread=0, Flutter=0, ThudPhase=0;
        void Fill(USoundWaveProcedural* Stream, int32 Count)
        {
            if(Count<=0)return;
            Buffer.SetNumUninitialized(Count,EAllowShrinking::No);
            const float TargetRPM=RPM.load(), TargetSpeed=Road.load(), TargetPedal=Load.load();
            const float TargetScrub=Skid.load(), TargetGain=Muted.load()?0.f:1.f;
            ShiftEnv=FMath::Max(ShiftEnv,Shift.exchange(0.f));
            Knock=FMath::Max(Knock,Hit.exchange(0.f));
            constexpr float Turn=6.28318530718f;
            for(int32 I=0; I<Count; ++I)
            {
                Gain+=.006f*(TargetGain-Gain);
                Motor+=.00135f*(TargetRPM-Motor);
                Pedal+=.001f*(TargetPedal-Pedal);
                Speed+=.00065f*(TargetSpeed-Speed);
                Scrub+=.0014f*(TargetScrub-Scrub);
                ShiftEnv*=.99927f;
                Knock*=.99953f;

                Seed=1664525u*Seed+1013904223u;
                const float Noise=float(Seed>>8)*(2.f/16777216.f)-1.f;
                Bass+=.016f*(Noise-Bass);
                Low+=.057f*(Noise-Low);
                Mid+=.146f*(Noise-Mid);
                Air+=.411f*(Noise-Air);
                Tread+=.236f*(Noise-Tread);
                Flutter+=.001f*(Noise-Flutter);

                // A four-stroke inline four fires twice per crank turn. Uneven
                // cylinder contribution and a filtered intake keep idle soft.
                Crank+=(Turn/(60.f*Rate))*Motor*(1.f+.11f*Flutter+.009f*Bass);
                if(Crank>=Turn)Crank-=Turn;
                float S,C;
                FMath::SinCos(&S,&C,Crank);
                const float Firing=2.f*S*C, CosFire=C*C-S*S;
                const float DoubleFire=2.f*Firing*CosFire;
                const float TripleFire=DoubleFire*CosFire+(2.f*CosFire*CosFire-1.f)*Firing;
                const float High=(Motor-780.f)/6020.f;
                const float Pressure=(.017f+.048f*Pedal+.027f*High)*(1.f-.56f*ShiftEnv);
                const float Exhaust=(.43f*Firing+(.36f-.21f*High)*DoubleFire+
                    (.27f-.19f*High)*TripleFire+.17f*S)*(1.f+.36f*Low+.14f*C);
                const float Intake=(Low-Bass)*(.36f+.8f*Pedal)+
                    (Mid-Low)*(.45f+.7f*High)*(.68f+.32f*Firing);
                const float MotorMix=Pressure*(Exhaust+Intake);
                const float Surface=Speed*(.098f*(Low-Bass)+.039f*(Tread-Mid))+
                    Speed*Speed*.071f*(Mid-Bass);
                const float SlipMix=Scrub*((Air-Low)*.189f+.08f*(Tread-Mid))*(1.f+2.f*Flutter);
                ThudPhase+=(Turn/Rate)*(43.f+29.f*Knock);
                if(ThudPhase>=Turn)ThudPhase-=Turn;
                const float Impact=(Knock+.25f*ShiftEnv)*(.44f*Low+.095f*FMath::Sin(ThudPhase))+
                    .1f*Knock*Knock*(Air-Mid);
                const float Mix=(MotorMix+Surface+SlipMix+Impact)*Gain;
                Buffer[I]=static_cast<int16>(FMath::Clamp(Mix,-.78f,.78f)*32767.f);
            }
            if(Stream) Stream->QueueAudio(reinterpret_cast<const uint8*>(Buffer.GetData()),Count*int32(sizeof(int16)));
        }
    };

    TSharedPtr<FSynth,ESPMode::ThreadSafe> Synth;
    TWeakObjectPtr<UAudioComponent> Component;
    bool IsMuted=true;
    TUniquePtr<FSynth> Recording;
    TArray<int16> FilmAudio;
public:
    void Start(AActor* RootActor)
    {
        if(!IsValid(RootActor)||!GEngine||!GEngine->UseSound()||
            FParse::Param(FCommandLine::Get(),TEXT("nosound"))||Component.IsValid())return;
        auto* Audio=NewObject<UAudioComponent>(RootActor);
        Audio->bAutoActivate=false;
        Audio->bAutoDestroy=false;
        Audio->bStopWhenOwnerDestroyed=true;
        Audio->bAllowSpatialization=false;
        Audio->bIsUISound=false;
        RootActor->AddInstanceComponent(Audio);
        if(RootActor->GetRootComponent())Audio->SetupAttachment(RootActor->GetRootComponent());
        auto* Stream=NewObject<USoundWaveProcedural>(Audio);
        Stream->SetSampleRate(Rate);
        Stream->NumChannels=1;
        Stream->Duration=10000.f;
        Stream->bLooping=false;
        Synth=MakeShared<FSynth,ESPMode::ThreadSafe>();
        // Hold only DSP state from the render thread, even if the world ends.
        Stream->OnSoundWaveProceduralUnderflow.BindLambda([State=Synth](USoundWaveProcedural* Wave,int32 Samples)
        {
            State->Fill(Wave,Samples);
        });
        Audio->SetSound(Stream);
        Audio->RegisterComponent();
        Component=Audio;
        IsMuted=true;
    }
    void Update(float DeltaSeconds,float EngineRPM,float SpeedKmh,float Throttle,float Slip,float Shift,float Hit,bool Paused)
    {
        (void)DeltaSeconds;
        auto* Audio=Component.Get();
        if(!Audio||!Synth.IsValid())return;
        Synth->RPM.store(FMath::Clamp(EngineRPM,780.f,6800.f));
        Synth->Road.store(FMath::Clamp(FMath::Abs(SpeedKmh)/175.f,0.f,1.15f));
        Synth->Load.store(FMath::Clamp(Throttle,0.f,1.f));
        Synth->Skid.store(FMath::Clamp(Slip,0.f,1.f));
        if(Shift>0.f&&!Paused)Synth->Shift.store(FMath::Min(1.f,Shift));
        if(Hit>0.f&&!Paused)Synth->Hit.store(FMath::Min(1.f,Hit));
        if(IsMuted!=Paused)
        {
            IsMuted=Paused;
            Synth->Muted.store(Paused);
            if(Paused) Audio->SetPaused(true);
            else if(Audio->IsPlaying()) Audio->SetPaused(false);
            else Audio->Play();
        }
    }
    // One 30 Hz frame of synchronous audio from the runtime DSP. Avoid recording
    // the desktop or depending on real-time audio during offline video readback.
    void RecordFrame(float EngineRPM,float SpeedKmh,float Throttle,float Slip,float Shift,float Hit)
    {
        if(!Recording) Recording=MakeUnique<FSynth>();
        auto& A=*Recording;
        A.Muted.store(false);
        A.RPM.store(FMath::Clamp(EngineRPM,780.f,6800.f));
        A.Road.store(FMath::Clamp(FMath::Abs(SpeedKmh)/175.f,0.f,1.15f));
        A.Load.store(Throttle);A.Skid.store(Slip);A.Shift.store(Shift);A.Hit.store(Hit);
        A.Fill(nullptr,Rate/30);
        FilmAudio.Append(A.Buffer);
    }
    void SaveSoundtrack(const FString& File) const
    {
        if(FilmAudio.Num()>0) FFileHelper::SaveArrayToFile(
            TArrayView<const uint8>(reinterpret_cast<const uint8*>(FilmAudio.GetData()),FilmAudio.Num()*sizeof(int16)),*File);
    }
    void Close()
    {
        if(Synth.IsValid())Synth->Muted.store(true);
        if(auto* Audio=Component.Get())
        {
            Audio->Stop();
            Audio->DestroyComponent();
        }
        Component.Reset();
        Synth.Reset();
        IsMuted=true;
    }
};

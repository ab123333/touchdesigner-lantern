#pragma once
#if defined(CT5_PAD_STANDALONE)
#include <cstdint>
using uint64 = std::uint64_t;
#else
#include "CoreTypes.h"
#endif
#include "PedalFeel.h"

// Game-thread facade. The worker owns the device, so no HID call runs on a UE tick.
class FDrivePad final
{
public:
    FDrivePad() = default;
    ~FDrivePad();
    FDrivePad(const FDrivePad&) = delete;
    FDrivePad& operator=(const FDrivePad&) = delete;

    void Poll();
    // Low-level normalised 0..1. Send all zeros while paused or unfocused.
    void Feedback(float LeftMotor, float RightMotor, float ThrottleResistance, float BrakeResistance, float ABS);
    void SetMotorsEnabled(bool Enabled);
    bool AreMotorsEnabled() const { return MotorsEnabled; }
    template <class Vehicle>
    void DriveFeedback(const Vehicle& Car,double Seconds,float Jet=0.f,float Gate=0.f)
    {
        if(!Connected){ Feedback(0,0,0,0,0); return; }
        auto D=Feel.Update(Car,Seconds,Throttle,Brake);
        if(Jet>0.f)D.Left=D.Left+(1.f-D.Left)*.32f*Jet;
        if(Gate>0.f)D.Right=D.Right+(1.f-D.Right)*.58f*Gate;
        Submit(D);
    }
    void Close();

    bool Connected = false;
    float Steer = 0.f, Look = 0.f, Throttle = 0.f, Brake = 0.f;
    bool Cross = false, Circle = false, Square = false, Triangle = false;
    bool Up = false, Down = false, Boost=false, Solo=false;
    bool GyroToggle=false, GyroGain=false, Recenter=false, MotionReady=false;
    double RollDegrees=0.;
    bool Options = false, L1 = false, R1 = false, Touch = false;
    uint64 Reports = 0, Writes = 0;
    // Uninterpreted trigger feedback bytes for USB diagnostics only.
    unsigned char TriggerR=0, TriggerL=0;

private:
    struct FWorker;
    FWorker* Worker = nullptr;
    CT5Pad::PedalFeel Feel;
    bool MotorsEnabled=true;
    bool ChordHeld=false;
    void Submit(const CT5Pad::Demand& Request);
};

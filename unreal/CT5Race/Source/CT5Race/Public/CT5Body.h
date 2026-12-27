#pragma once

#include "CoreMinimal.h"

class USceneComponent;
class UProceduralMeshComponent;
class UMaterialInstanceDynamic;

// Relative to the static wheel center. Positive values steer right,
// roll forward and compress the suspension, respectively.
struct CT5RACE_API FCT5WheelPose
{
    double SteerDeg=0.;
    double SpinRad=0.;
    double TravelCm=0.;
};

// Purely visual. The owning pawn's chassis and Chaos wheels supply all physics.
// GroundLocal positions the midpoint of the two axles on the rest ground plane.
// Wheel order is front left, front right, rear left, rear right (X forward).
class CT5RACE_API FCT5Body
{
public:
    bool Attach(USceneComponent* Chassis, const FTransform& GroundLocal=FTransform::Identity, int32 Livery=0);
    void Update(const FCT5WheelPose* Wheels, float Brake01, bool Reverse);
    void Detach();
    bool IsReady() const { return Meshes[0].IsValid() && Surface.IsValid(); }
    static FVector RestWheelCm(int32 Index);

private:
    TWeakObjectPtr<UProceduralMeshComponent> Meshes[9];
    TWeakObjectPtr<UMaterialInstanceDynamic> Surface;
    float PreviousBrake=-1.f;
    int32 PreviousReverse=-1;
};

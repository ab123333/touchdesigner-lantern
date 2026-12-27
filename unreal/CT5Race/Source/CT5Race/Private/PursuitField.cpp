#include "WestPilot.h"
#include "ProceduralMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/Actor.h"

// Each pair of posts is a world-space mesh at the measured road height.
// Recycle only the two nearest pairs even on the longest circuit.
namespace
{
    void Beacon(FProcMeshSection& S)
    {
        auto Bar=[&](FVector A,FVector B,double R,FColor Tint,double Power)
        {
            const FVector Normal=(B-A).GetSafeNormal();
            const FVector U=FVector::CrossProduct(Normal,FMath::Abs(Normal.Z)>.88?FVector::RightVector:FVector::UpVector).GetSafeNormal();
            const FVector V=FVector::CrossProduct(Normal,U);
            constexpr int32 N=8;
            const int32 Start=S.ProcVertexBuffer.Num();
            for(int32 I=0;I<2;I++)for(int32 J=0;J<N;J++){
                const double T=J*(UE_DOUBLE_PI*2./N);
                FProcMeshVertex P;
                P.Normal=U*std::cos(T)+V*std::sin(T);
                P.Position=(I?B:A)+P.Normal*R;
                P.Tangent=FProcMeshTangent(Normal,false);
                P.Color=Tint;
                P.UV0=FVector2D(.23,.17);
                P.UV1=FVector2D(70.,Power);
                P.UV2=P.UV3=FVector2D::ZeroVector;
                S.ProcVertexBuffer.Add(P);
                S.SectionLocalBox+=P.Position;
            }
            for(int32 J=0;J<N;J++){
                uint32 L=Start+J,H=Start+(J+1)%N;
                S.ProcIndexBuffer.Append({L,L+N,H,H,L+N,H+N});
            }
        };
        FColor Glass(28,190,250), Core(192,253,255), Foot(11,28,32);
        for(double k:{-1.,1.}){
            const double y=k*224.;
            Bar({0.,y,0.},{0.,y,25.},17.,Foot,0.);
            Bar({0.,y,21.},{0.,y,260.},9.,Glass,2.);
            Bar({0.,y,28.},{0.,y,48.},10.,Core,2.);
            Bar({0.,y,212.},{0.,y,232.},10.,Core,2.);
            Bar({0.,y,260.},{0.,y-k*37.,306.},9.,Glass,2.);
            Bar({0.,y-k*37.,306.},{0.,k*93.,306.},7.,Glass,2.);
            for(int j=0;j<2;++j){
                const double z=113.+56.*j;
                Bar({0.,y,z-23.},{0.,y-k*37.,z},6.,Core,2.4);
                Bar({0.,y,z+23.},{0.,y-k*37.,z},6.,Core,2.4);
            }
            Bar({-257.,y,5.},{-11.,y,5.},4.,Glass,1.4);
            for(int i=0;i<3;++i){
                const double x=-146.-90.*i;
                Bar({x,-k*67.,5.},{x+39.,0.,5.},4.8,Glass,1.75);
            }
        }
        S.bEnableCollision=false;
        S.bSectionVisible=true;
    }
}

void FWestPilot::SetupField()
{
    auto* Actor=Root.Get();
    if(!Actor||Axles[0].IsValid())return;
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/CT5Race/CT5Body/M_CT5.M_CT5"));
    if(!Material)return;
    FProcMeshSection Gate;
    Beacon(Gate);
    for(int i=0;i<2;i++){
        USceneComponent* Axle=NewObject<USceneComponent>(Actor,NAME_None,RF_Transient);
        Actor->AddInstanceComponent(Axle);
        Axles[i]=Axle;
        Axle->SetMobility(EComponentMobility::Movable);
        Axle->SetAbsolute(true,true,true);
        Axle->RegisterComponent();
        Challengers[i].Attach(Axle,FTransform::Identity,i+1);
        auto* Mesh=NewObject<UProceduralMeshComponent>(Actor,NAME_None,RF_Transient);
        Actor->AddInstanceComponent(Mesh);
        Hoops[i]=Mesh;
        Mesh->SetAbsolute(true,true,true);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCastShadow(false);
        Mesh->SetReceivesDecals(false);
        Mesh->SetMaterial(0,Material);
        Mesh->SetProcMeshSection(0,Gate);
        Mesh->RegisterComponent();
    }
}

void FWestPilot::ClearField()
{
    for(int i=0;i<2;i++){
        Challengers[i].Detach();
        if(Axles[i].IsValid())Axles[i]->DestroyComponent();
        if(Hoops[i].IsValid())Hoops[i]->DestroyComponent();
        Axles[i].Reset();
        Hoops[i].Reset();
    }
}

void FWestPilot::MoveField()
{
    if(Duel.active)SetupField();
    auto Move=[&](USceneComponent* Part,double S,double Side,double Turn)
    {
        const auto Pose=Race.At(S);
        const auto Dir=(Race.At(S+1.7).position-Race.At(S-1.7).position).unit();
        const auto Right=LanternRace::State::perpendicular(Dir);
        auto Loc=Pose.position+Right*Side;
        FVector Forward(Dir.x+Right.x*Turn,Dir.y+Right.y*Turn,Dir.z);
        Part->SetWorldLocationAndRotation(FVector(Loc.x,Loc.y,Loc.z+.012)*100.,Forward.Rotation());
    };
    for(int i=0;i<2;i++){
        auto* A=Axles[i].Get();
        auto* Hoop=Hoops[i].Get();
        if(!A||!Hoop)continue;
        const bool Active=Duel.active;
        const auto& V=Duel.cars[i];
        const bool Seen=Active&&FMath::Abs(Duel.distanceTo(i,Race.State().length))<245.;
        if(A->IsVisible()!=Seen)A->SetVisibility(Seen,true);
        if(Seen){
            Move(A,V.s,V.lane,std::clamp(V.rate/std::max(V.speed,7.),-.15,.15));
            FCT5WheelPose Wheel[4];
            for(int j=0;j<4;j++){
                Wheel[j].SteerDeg=j<2?FMath::RadiansToDegrees(V.steer):0.;
                Wheel[j].SpinRad=V.wheels;
            }
            Challengers[i].Update(Wheel,float(V.brake),false);
        }
        const bool Show=Active&&Duel.reach+i*Duel.span<335.;
        Hoop->SetVisibility(Show);
        if(Show){
            Move(Hoop,Duel.center+i*Duel.span,Duel.gateSide(Duel.next+i),0.);
            Hoop->SetWorldScale3D(FVector(1.,Duel.radius/2.24,1.));
        }
    }
}

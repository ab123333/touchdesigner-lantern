#include "CT5Body.h"

#include "Components/SceneComponent.h"
#include "GameFramework/Actor.h"
#include "Interfaces/IPluginManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/Crc.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/MemoryReader.h"

DEFINE_LOG_CATEGORY_STATIC(LogCT5Body, Log, All);

namespace CT5BodyData
{
    // Packed vertex data in centimetres, local to each moving part.
    struct FStoredVertex
    {
        float X,Y,Z,NX,NY,NZ;
        float Roughness,Metal,Finish,Intensity;
        uint8 R,G,B,A;
    };
    static_assert(sizeof(FStoredVertex)==44);
    static constexpr int32 Groups=9;
    // Measured centres in the original 97-piece asset.
    static const FVector Axles[]={
        FVector(147.3513595,-78.6155275,34.2082959),
        FVector(147.3513595, 78.6145706,34.1781509),
        FVector(-147.3619525,-78.6266219,34.1859287),
        FVector(-147.3619038, 78.6254046,34.1859287)
    };

    static bool ReadGeometry(TArray<FProcMeshSection>& Sections)
    {
        const auto Plugin=IPluginManager::Get().FindPlugin(TEXT("CT5Race"));
        if (!Plugin.IsValid()) return false;
        TArray<uint8> Bytes;
        const FString Path=Plugin->GetContentDir()/TEXT("CT5Body/CT5_Black.ct5");
        if (!FFileHelper::LoadFileToArray(Bytes,*Path) || Bytes.Num()<16) return false;
        FMemoryReader Reader(Bytes);
        uint32 Tag=0,Version=0,Num=0,Checksum=0;
        Reader<<Tag<<Version<<Num<<Checksum;
        if (Tag!=0x42355443u || Version!=1 || Num!=Groups ||
            Checksum!=FCrc::MemCrc32(Bytes.GetData()+16,Bytes.Num()-16)) return false;
        Sections.SetNum(Groups);
        int32 TriangleCount=0;
        for (int32 Group=0;Group<Groups;++Group)
        {
            int32 Count=0,Indices=0;
            Reader<<Count<<Indices;
            const int64 Size=int64(Count)*sizeof(FStoredVertex)+int64(Indices)*4;
            if (Reader.IsError() || Count<3 || Count>300000 || Indices<3 ||
                Indices>750000 || (Indices%3)!=0 || Size>Reader.TotalSize()-Reader.Tell()) return false;
            TArray<FStoredVertex> Vertices;
            Vertices.SetNumUninitialized(Count);
            Reader.Serialize(Vertices.GetData(),int64(Count)*sizeof(FStoredVertex));
            FProcMeshSection& Section=Sections[Group];
            Section.bEnableCollision=false;
            Section.bSectionVisible=true;
            Section.ProcIndexBuffer.SetNumUninitialized(Indices);
            Reader.Serialize(Section.ProcIndexBuffer.GetData(),int64(Indices)*4);
            if (Reader.IsError()) return false;
            for (uint32 Index:Section.ProcIndexBuffer)
                if(Index>=uint32(Count)) return false;
            TriangleCount+=Indices/3;
            Section.ProcVertexBuffer.SetNumUninitialized(Count);
            for (int32 J=0;J<Count;++J)
            {
                const FStoredVertex& V=Vertices[J];
                FProcMeshVertex& P=Section.ProcVertexBuffer[J];
                P.Position=FVector(V.X,V.Y,V.Z);
                P.Normal=FVector(V.NX,V.NY,V.NZ);
                const FVector Reference=FMath::Abs(P.Normal.Z)>.97 ? FVector::RightVector:FVector::UpVector;
                P.Tangent=FProcMeshTangent(FVector::CrossProduct(Reference,P.Normal).GetSafeNormal(),false);
                P.Color=FColor(V.R,V.G,V.B,V.A);
                P.UV0=FVector2D(V.Roughness,V.Metal);
                P.UV1=FVector2D(V.Finish,V.Intensity);
                P.UV2=FVector2D((V.X+V.Z*.63)*.01,(V.Y-V.Z*.74)*.01);
                P.UV3=FVector2D(V.Z*.01,0.);
                Section.SectionLocalBox+=P.Position;
            }
        }
        return TriangleCount==226534 && Reader.AtEnd() && !Reader.IsError();
    }
}

FVector FCT5Body::RestWheelCm(int32 Index)
{
    return Index>=0 && Index<4 ? CT5BodyData::Axles[Index] : FVector::ZeroVector;
}

bool FCT5Body::Attach(USceneComponent* Chassis,const FTransform& GroundLocal,int32 Livery)
{
    if (!IsValid(Chassis) || !IsValid(Chassis->GetOwner())) return false;
    TArray<FProcMeshSection> Sections;
    if (!CT5BodyData::ReadGeometry(Sections))
    {
        UE_LOG(LogCT5Body,Error,TEXT("Check UFS staging of CT5Race/Content/CT5Body/CT5_Black.ct5"));
        return false;
    }
    UMaterialInterface* Paint=LoadObject<UMaterialInterface>(nullptr,TEXT("/CT5Race/CT5Body/M_CT5.M_CT5"));
    if (!Paint)
    {
        UE_LOG(LogCT5Body,Error,TEXT("Missing /CT5Race/CT5Body/M_CT5. Generate and cook the CT5 material."));
        return false;
    }
    if(Livery){
        for(auto& Piece:Sections){
            for(auto& Vertex:Piece.ProcVertexBuffer){
                if(FMath::Abs(Vertex.UV1.X-60.)<.1){
                    const bool Band=FMath::Abs(FMath::Abs(Vertex.Position.Y+19.)-9.)<5.5 && Vertex.Position.Z>78.;
                    Vertex.Color=Band?FColor(237,216,170):Livery==1?FColor(201,53,21):FColor(30,145,218);
                }
            }
        }
    }
    AActor* Owner=Chassis->GetOwner();
    UMaterialInstanceDynamic* Material=UMaterialInstanceDynamic::Create(Paint,Owner);
    if (!Material) return false;
    Detach();
    Surface=Material;
    for (int32 I=0;I<CT5BodyData::Groups;++I)
    {
        auto* Mesh=NewObject<UProceduralMeshComponent>(Owner,NAME_None,RF_Transient);
        Owner->AddInstanceComponent(Mesh);
        Meshes[I]=Mesh;
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetupAttachment(I==0 ? Chassis:static_cast<USceneComponent*>(Meshes[0].Get()));
        Mesh->SetRelativeTransform(I==0 ? GroundLocal:FTransform(RestWheelCm((I-1)%4)));
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCastShadow(true);
        // The original street uses deep decal volumes for road stripes.
        Mesh->SetReceivesDecals(false);
        Mesh->SetMaterial(0,Material);
        Mesh->SetProcMeshSection(0,Sections[I]);
        Mesh->RegisterComponent();
    }
    Update(nullptr,0.f,false);
    UE_LOG(LogCT5Body,Display,TEXT("Black CT5 ready: 97 sections, 9 moving groups, 226534 triangles, visual collision off"));
    return true;
}

void FCT5Body::Update(const FCT5WheelPose* Wheels,float Brake01,bool Reverse)
{
    if (!IsReady())return;
    if (Wheels)
    {
        for (int32 I=0;I<4;++I)
        {
            const FCT5WheelPose& Wheel=Wheels[I];
            const FVector Center=RestWheelCm(I)+FVector::UpVector*Wheel.TravelCm;
            const FQuat Hub(FVector::UpVector,FMath::DegreesToRadians(Wheel.SteerDeg));
            // In UE a positive rotation around Y moves the top of the tyre forward.
            const FQuat Rolling(FVector::RightVector,Wheel.SpinRad);
            if (auto* WheelMesh=Meshes[1+I].Get())WheelMesh->SetRelativeLocationAndRotation(Center,Hub*Rolling);
            if (auto* Carrier=Meshes[5+I].Get())Carrier->SetRelativeLocationAndRotation(Center,Hub);
        }
    }
    Brake01=FMath::Clamp(Brake01,0.f,1.f);
    if (FMath::Abs(Brake01-PreviousBrake)>.001f || int32(Reverse)!=PreviousReverse)
    {
        Surface->SetVectorParameterValue(TEXT("DriveState"),FLinearColor(Brake01,Reverse?1.f:0.f,0.f,0.f));
        PreviousBrake=Brake01;
        PreviousReverse=int32(Reverse);
    }
}

void FCT5Body::Detach()
{
    for (int32 I=CT5BodyData::Groups-1;I>=0;--I)
    {
        if (auto* Mesh=Meshes[I].Get()) Mesh->DestroyComponent();
        Meshes[I].Reset();
    }
    Surface.Reset();
    PreviousBrake=-1.f;
    PreviousReverse=-1;
}

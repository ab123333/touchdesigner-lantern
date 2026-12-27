#include "ApexTrack.h"
#include "ApexScenery.h"
#include "CT5Route.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Interfaces/IPluginManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/MemoryReader.h"

namespace ApexTrack
{
struct FPoint
{
    float X,Y,Z,Nx,Ny,Nz;
    uint8 R,G,B,A;
};
static_assert(sizeof(FPoint)==28);

void FSignals::Set(int32 Phase)
{
    if(Phase==Last)return;
    Last=Phase;
    for(int32 I=0;I<4;++I)
        if(Panel[I].IsValid())
            Panel[I]->SetHiddenInGame(!(I==3 ? Phase<0 : Phase>0 && I<=3-Phase));
}

static bool Road(AActor* Owner,FSignals& Signals)
{
    const auto Plugin=IPluginManager::Get().FindPlugin(TEXT("CT5Race"));
    TArray<uint8> Bytes;
    if(!Plugin.IsValid()||!FFileHelper::LoadFileToArray(Bytes,*(Plugin->GetContentDir()/TEXT("Routes/Apex.track"))))return false;
    FMemoryReader File(Bytes,true);
    uint32 Magic=0,Count=0;
    File<<Magic<<Count;
    if(Magic!=0x58504132||Count<2||Count>600)return false;
    UMaterialInterface* Paint=LoadObject<UMaterialInterface>(nullptr,TEXT("/CT5Race/CT5Body/M_CT5.M_CT5"));
    UMaterialInterface* Asphalt=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Downtown_West/Materials/Ground_Shared/MI_Asphault_A.MI_Asphault_A"));
    if(!Paint||!Asphalt)return false;
    int32 CollisionTris=0,RenderTris=0;
    for(uint32 SectionIndex=0;SectionIndex<Count;++SectionIndex)
    {
        uint32 Kind=0,N=0,NI=0;
        File<<Kind<<N<<NI;
        if(File.IsError()||Kind>7||N<3||N>1200000||NI<3||NI%3||NI>3600000||
           File.Tell()+int64(N)*int64(sizeof(FPoint))+int64(NI)*4>File.TotalSize())return false;
        const bool Physics=Kind==2;
        const bool Paved=Kind==1;
        TArray<FPoint> Points;
        Points.SetNumUninitialized(N);
        File.Serialize(Points.GetData(),N*sizeof(FPoint));
        FProcMeshSection Part;
        Part.bEnableCollision=Physics;
        Part.bSectionVisible=!Physics;
        Part.ProcIndexBuffer.SetNumUninitialized(NI);
        File.Serialize(Part.ProcIndexBuffer.GetData(),NI*4);
        for(uint32 K:Part.ProcIndexBuffer)if(K>=N)return false;
        Part.ProcVertexBuffer.SetNumUninitialized(N);
        for(uint32 K=0;K<N;++K)
        {
            const FPoint& Src=Points[K];
            auto& V=Part.ProcVertexBuffer[K];
            V.Position=FVector(Src.X,Src.Y,Src.Z)*100.;
            V.Normal=FVector(Src.Nx,Src.Ny,Src.Nz);
            const FVector Axis=FMath::Abs(V.Normal.Z)>.98?FVector::RightVector:FVector::UpVector;
            V.Tangent=FProcMeshTangent(FVector::CrossProduct(Axis,V.Normal).GetSafeNormal(),false);
            V.UV0=Paved?FVector2D(Src.X*.1,Src.Y*.1):FVector2D(Src.A/255.f,0.);
            V.UV1=FVector2D::ZeroVector;
            V.UV2=FVector2D(Src.X,Src.Y);
            V.UV3=FVector2D::ZeroVector;
            V.Color=FColor(Src.R,Src.G,Src.B,255);
            Part.SectionLocalBox+=V.Position;
        }
        auto* Piece=NewObject<UProceduralMeshComponent>(Owner,NAME_None,RF_Transient);
        Owner->AddInstanceComponent(Piece);
        Piece->SetMobility(EComponentMobility::Static);
        Piece->SetupAttachment(Owner->GetRootComponent());
        Piece->SetRelativeLocation(FVector(320000.,0.,0.));
        Piece->SetCanEverAffectNavigation(false);
        Piece->SetCastShadow(Kind!=3&&!Physics);
        Piece->SetReceivesDecals(false);
        Piece->SetCollisionObjectType(ECC_WorldStatic);
        Piece->SetCollisionEnabled(Physics?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision);
        Piece->SetCollisionResponseToAllChannels(ECR_Ignore);
        if(Physics)
        {
            Piece->SetCollisionResponseToChannel(ECC_Vehicle,ECR_Block);
            Piece->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
            Piece->bUseAsyncCooking=false;
            Piece->bUseComplexAsSimpleCollision=true;
            Piece->SetHiddenInGame(true);
            CollisionTris+=NI/3;
        }
        else RenderTris+=NI/3;
        Piece->SetMaterial(0,Paved?Asphalt:Paint);
        Piece->SetProcMeshSection(0,Part);
        if(Kind>=4)
        {
            Signals.Panel[Kind-4]=Piece;
            Piece->SetHiddenInGame(true);
            Piece->SetCastShadow(false);
        }
        Piece->RegisterComponent();
    }
    UE_LOG(LogTemp,Display,TEXT("APEX road sections=%u triangles=%d collision=%d"),Count,RenderTris,CollisionTris);
    return File.AtEnd()&&!File.IsError()&&CollisionTris>0;
}

bool Build(UWorld* World, const CT5Route::Session& Source,FSignals& Signals)
{
    CT5Route::Session Track=Source;
    if(!Track.Select(3))return false;
    FActorSpawnParameters Args;
    Args.ObjectFlags|=RF_Transient;
    Args.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* Owner=World->SpawnActor<AActor>(AActor::StaticClass(),FVector::ZeroVector,FRotator::ZeroRotator,Args);
    if(!Owner)return false;
    auto* Root=NewObject<USceneComponent>(Owner,TEXT("ApexCircuit"),RF_Transient);
    Owner->AddInstanceComponent(Root);
    Owner->SetRootComponent(Root);
    Root->SetMobility(EComponentMobility::Static);
    Root->RegisterComponent();
    if(!Road(Owner,Signals)){Owner->Destroy();return false;}
    ApexScenery::Build(Owner,Track);
    return true;
}
}

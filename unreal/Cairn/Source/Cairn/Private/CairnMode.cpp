#include "CairnMode.h"
#include "CairnVideo.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "Misc/FileHelper.h"
#include "HAL/FileManager.h"
#include "Misc/Parse.h"
#include "Misc/Compression.h"
#include "Serialization/MemoryReader.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "MeshDescriptionBuilder.h"
#include "StaticMeshResources.h"
#include "Misc/Paths.h"
#include "Windows/WindowsHWrapper.h"

#include "Heath.inl"

namespace
{
    constexpr int32 Palettes=640;
    struct FRow { float M[3][4]; };
    struct FVertex {
        float P[3], N[3], T[3];
        float UV[8];
        uint8 Colour[4];
    };
    static_assert(sizeof(FVertex)==72);
    static FVector Vector(const float* P){return FVector(P[2],P[0],P[1]);}
    static FVector Point(const float* P){return Vector(P)*100.;}
    static FTransform Pose(const FRow& Frame)
    {
        const auto& B=Frame.M;
        FMatrix Rot=FMatrix::Identity;
        const int Index[3]={2,0,1};
        for(int J=0;J<3;J++){
            const auto& Src=B[Index[J]];
            for(int K=0;K<3;K++)Rot.M[K][J]=Src[Index[K]];
            Rot.M[3][J]=100.*Src[3];
        }
        return FTransform(Rot);
    }
    #include "Train.inl"
    #include "Coat.inl"
    #include "Strikes.inl"
    struct FDraw
    {
        UProceduralMeshComponent* Mesh=nullptr;
        int32 Zone=0,Joint=0;
        bool Visible=true;
        int32 Train=INDEX_NONE;
        bool Coat=false;
    };
    struct FCandle
    {
        FVector P;
        FLinearColor Colour;
        float Watt,Radius;
        int Zone,Key;
    };
    constexpr int32 LightCount=16;
    struct FGlow
    {
        UPointLightComponent* Lamp=nullptr;
        int32 Index=INDEX_NONE;
    };
}

struct FCrypt
{
    FCairnVideo Video;
    void* Control=nullptr;
    void* Mailbox=nullptr;
    volatile uint32* Data=nullptr;
    uint8* Memory=nullptr;
    double Last=0.;
    uint32 Beat=0,Read=0;
    FRow Rows[Palettes]{};
    AActor* Space=nullptr;
    ACameraActor* Camera=nullptr;
    UDirectionalLightComponent *Sun=nullptr,*Bounce=nullptr;
    USkyLightComponent* Sky=nullptr;
    UExponentialHeightFogComponent* Fog=nullptr;
    UPointLightComponent *Torch=nullptr,*Halo=nullptr,*Shock=nullptr,*Edge=nullptr;
    UPointLightComponent *Throat=nullptr,*Ritual=nullptr;
    FGlow Points[LightCount]{};
    TArray<FCandle> Lights;
    TArray<FDraw> Chunks;
    TArray<FTrain> Trains;
    FCoat Mare;
    FSteelScatter Strikes;
    FGrassField Turf;
    UMaterialInterface* Reed=nullptr;
    bool Coast=false;
    TMap<int32,UMaterialInterface*> Cache;
    int32 Zone=-1;
    int32 PhotoSubject=0;
    ~FCrypt(){Close();}
    void Close()
    {
        if(Data){Data[8]=3;::UnmapViewOfFile((const void*)Data);Data=nullptr;}
        if(Memory){::UnmapViewOfFile(Memory);Memory=nullptr;}
        if(Control){::CloseHandle(Control);Control=nullptr;}
        if(Mailbox){::CloseHandle(Mailbox);Mailbox=nullptr;}
        Video.Stop();
    }
    template<class T>T* Component(){
        T* Value=NewObject<T>(Space,NAME_None,RF_Transient);
        Space->AddInstanceComponent(Value);
        Value->SetupAttachment(Space->GetRootComponent());
        Value->SetMobility(EComponentMobility::Movable);
        return Value;
    }
    UMaterialInterface* Surface(int32 Index)
    {
        if(auto** Hit=Cache.Find(Index))return *Hit;
        const TCHAR* Masters[]={
            TEXT("M_Heath"),TEXT("M_Sundown"),TEXT("M_Prairie"),TEXT("M_Reed"),TEXT("M_Mere"),
            TEXT("M_Bough"),TEXT("M_Shrub"),TEXT("M_Cairn"),TEXT("M_Shrub"),TEXT("M_Weave"),
            TEXT("M_Ember"),TEXT("M_Litter"),TEXT("M_Pelt"),TEXT("M_Strata"),TEXT("M_Flux"),
            TEXT("M_Vapour"),TEXT("M_Standard"),TEXT("M_Surf"),TEXT("M_Flame"),TEXT("M_Ash"),TEXT("M_Haze"),
            TEXT("M_Coat"),TEXT("M_Leadlight")
        };
        if(Index<0||Index>=100+int32(UE_ARRAY_COUNT(Masters)))return nullptr;
        FString Id=Index>=100?Masters[Index-100]:(Index==27||Index==28)?TEXT("M_Forged"):
                   (Index>=23&&Index<=26)?TEXT("M_Habit"):TEXT("M_Cairn");
        UMaterialInterface* M=LoadObject<UMaterialInterface>(nullptr,*(TEXT("/Game/Crypt/")+Id+TEXT(".")+Id));
        if(!M)return nullptr;
        if(Index<100){
            auto* Dynamic=UMaterialInstanceDynamic::Create(M,Space);
            if(!Dynamic)return nullptr;
            for(int k=0;k<3;k++){
                const FString Set=FString::Printf(TEXT("T_%02d_%c"),Index,TEXT("ANR")[k]);
                UTexture2D* Tex=LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/Crypt/")+Set+TEXT(".")+Set));
                if(!Tex)return nullptr;
                Dynamic->SetTextureParameterValue(k==0?TEXT("Grain"):k==1?TEXT("Relief"):TEXT("Cavity"),Tex);
            }
            // The texture type is stable even on meshes mixing many batches.
            // Use it to separate slate, soft timber, iron and glazed windows.
            if(Id==TEXT("M_Cairn") || Id==TEXT("M_Habit") || Id==TEXT("M_Forged")){
                Dynamic->SetScalarParameterValue(TEXT("SurfaceNumber"),float(Index));
            }
            M=Dynamic;
        }
        Cache.Add(Index,M);
        return M;
    }
    #include "Woods.inl"
    bool ReadSite(const FString& File)
    {
        // Read one draw batch at a time. A whole-world byte array would
        // coexist with all CPU mesh copies, 2K textures and GPU uploads.
        TUniquePtr<FArchive> Reader(IFileManager::Get().CreateFileReader(*File));
        if(!Reader||Reader->TotalSize()<24)return false;
        FArchive& R=*Reader;
        uint32 Id=0,Rev=0,Num=0,Emitters=0;
        R<<Id<<Rev<<Num<<Emitters;
        if(R.IsError())return false;
        Coast=Rev==4;
        if(Id!=0x43414952||(Rev!=3&&!Coast)||Num>16384||Emitters>8000)return false;
        for(uint32 i=0;i<Num;i++){
            int32 ZoneId,Joint,Texture,N,K;
            R<<ZoneId<<Joint<<Texture<<N<<K;
            if(R.IsError()||K<3||N<3||K>9000000||N>3000000||K%3||Joint<0||Joint>=Palettes||
                int64(N)*72+int64(K)*4>R.TotalSize()-R.Tell())return false;
            TArray<FVertex> Src;
            Src.SetNumUninitialized(N);
            R.Serialize(Src.GetData(),N*72);
            FProcMeshSection Section;
            Section.bSectionVisible=true;
            Section.bEnableCollision=false;
            Section.ProcIndexBuffer.SetNumUninitialized(K);
            R.Serialize(Section.ProcIndexBuffer.GetData(),K*4);
            if(R.IsError())return false;
            for(uint32 V:Section.ProcIndexBuffer)if(V>=uint32(N))return false;
            Section.ProcVertexBuffer.SetNumUninitialized(N);
            for(int32 j=0;j<N;j++){
                const auto& S=Src[j];
                auto& V=Section.ProcVertexBuffer[j];
                V.Position=Point(S.P);
                V.Normal=Vector(S.N);
                V.Tangent=FProcMeshTangent(Vector(S.T),S.Colour[3]!=0);
                V.UV0=FVector2D(S.UV[0],S.UV[1]);
                V.UV1=FVector2D(S.UV[2],S.UV[3]);
                V.UV2=FVector2D(S.UV[4],S.UV[5]);
                V.UV3=FVector2D(S.UV[6],S.UV[7]);
                if(Coast&&Texture==102)Turf.Survey(S.P[0],S.P[2],V.Normal,V.UV1);
                V.Color=FColor(S.Colour[0],S.Colour[1],S.Colour[2],255);
                Section.SectionLocalBox+=V.Position;
            }
            auto* Material=Surface(Texture);
            if(!Material)return false;
            auto* Mesh=Component<UProceduralMeshComponent>();
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetGenerateOverlapEvents(false);
            Mesh->SetCastShadow(Texture!=101&&Texture!=100&&Texture!=104&&Texture!=110&&Texture!=115&&Texture!=117&&Texture!=118&&Texture!=119&&Texture!=120&&ZoneId!=4);
            if(Texture==110||Texture==115||(Texture>=118&&Texture<=120))Mesh->SetBoundsScale(2.23f);
            Mesh->SetMaterial(0,Material);
            Mesh->SetProcMeshSection(0,Section);
            Mesh->SetReceivesDecals(false);
            if(Texture==100)Mesh->SetBoundsScale(1.1f);
            Mesh->SetVisibility(false);
            Mesh->RegisterComponent();
            if(Coast&&ZoneId==2&&Joint==502&&Texture==3)Strikes.Attach(Mesh,Section);
            FDraw Part{Mesh,ZoneId,Joint,false,INDEX_NONE};
            if(Texture==109){
                if(Joint<=0||Joint+3>=Palettes)return false;
                Part.Train=Trains.AddDefaulted();
                Trains.Last().Init(Section);
                Mesh->SetBoundsScale(1.14f);
            }
            if(Texture==121&&Joint==FCoat::Root){
                if(!Mare.Init(Section))return false;
                Part.Coat=true;
                Mesh->SetBoundsScale(1.42f);
            }
            Chunks.Add(Part);
        }
        for(uint32 i=0;i<Emitters;i++){
            float Light[8];int32 InZone,Id1;
            if(R.Tell()+40>R.TotalSize())return false;
            R.Serialize(Light,32);R<<InZone<<Id1;
            if(R.IsError())return false;
            Lights.Add(FCandle{Point(Light),FLinearColor(Light[3],Light[4],Light[5]),Light[6],Light[7]*100.f,InZone,Id1});
        }
        if(!R.AtEnd()||R.IsError()||!R.Close())return false;
        if(Coast){
            const FString Folder=FPaths::GetPath(File);
            Reed=Surface(103);
            if(!Reed||!Turf.Load(FPaths::Combine(Folder,TEXT("World.clumps")))||
               !ReadStands(FPaths::Combine(Folder,TEXT("World.stands"))))return false;
        }
        return true;
    }
    UPointLightComponent* Bulb(const FLinearColor& Colour,float Distance,bool Shadows)
    {
        auto* Light=Component<UPointLightComponent>();
        Light->SetCastShadows(Shadows);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetLightColor(Colour);
        Light->SetAttenuationRadius(Distance);
        Light->SetSourceRadius(7.f);
        Light->SetSoftSourceRadius(19.f);
        Light->SetIntensity(0.f);
        Light->SetVolumetricScatteringIntensity(Shadows?.67f:.19f);
        Light->RegisterComponent();
        return Light;
    }
    void BuildLights()
    {
        Sun=Component<UDirectionalLightComponent>();
        Sun->SetWorldRotation(FRotator(-14.2f,166.f,0.f));
        Sun->SetAtmosphereSunLight(false);
        Sun->SetLightColor({1.f,.801f,.583f});
        Sun->SetIntensity(5.1f);
        Sun->SetLightSourceAngle(1.36f);
        Sun->ContactShadowLength=.028f;
        Sun->SetDynamicShadowDistanceMovableLight(12400.f);
        Sun->SetDynamicShadowCascades(3);
        Sun->SetCascadeDistributionExponent(2.58f);
        Sun->SetVolumetricScatteringIntensity(.97f);
        Sun->RegisterComponent();
        Bounce=Component<UDirectionalLightComponent>();
        Bounce->SetWorldRotation(FRotator(-53.,-41.,0.));
        Bounce->SetLightColor({.457f,.584f,.768f});
        Bounce->SetCastShadows(false);
        Bounce->SetIntensity(1.87f);
        Bounce->SetAtmosphereSunLight(false);
        Bounce->RegisterComponent();
        Fog=Component<UExponentialHeightFogComponent>();
        Fog->SetWorldLocation({0.,0.,5200.});
        Fog->SetFogDensity(.052f);
        Fog->SetFogHeightFalloff(.11f);
        Fog->SetStartDistance(700.f);
        Fog->SetFogMaxOpacity(.985f);
        Fog->SetFogCutoffDistance(320000.);
        Fog->SetFogInscatteringColor({.271f,.313f,.305f});
        Fog->SetDirectionalInscatteringColor({.194f,.146f,.089f});
        Fog->SetDirectionalInscatteringExponent(10.);
        Fog->SetVolumetricFog(true);
        Fog->SetVolumetricFogDistance(12300.);
        Fog->SetVolumetricFogExtinctionScale(.837f);
        Fog->SetVolumetricFogScatteringDistribution(.611f);
        Fog->RegisterComponent();
        Sky=Component<USkyLightComponent>();
        Sky->SetCastShadows(false);
        Sky->SetIntensity(1.096f);
        Sky->SkyDistanceThreshold=102000.f;
        Sky->RegisterComponent();
        Torch=Bulb({1,.37f,.103f},1050.f,true);
        Halo=Bulb({.641f,.767f,.93f},433.f,false);
        Edge=Bulb({1.f,.768f,.479f},572.f,false);
        Edge->SetSourceRadius(64.f);
        Halo->SetSourceRadius(71.f);
        Halo->SetSoftSourceRadius(42.f);
        Edge->SetVolumetricScatteringIntensity(0.f);
        Halo->SetVolumetricScatteringIntensity(0.f);
        Throat=Bulb({1.f,.282f,.054f},481.f,false);
        Throat->SetSourceRadius(43.f);
        Throat->SetSoftSourceRadius(59.f);
        Throat->SetVolumetricScatteringIntensity(.173f);
        Ritual=Bulb({.49f,.87f,1.f},542.f,false);
        Ritual->SetSourceRadius(66.f);
        Ritual->SetSoftSourceRadius(71.f);
        Ritual->SetVolumetricScatteringIntensity(.092f);
        Shock=Bulb({1.f,.15f,.014f},750.f,false);
        for(auto& S:Points)S.Lamp=Bulb({1,.45f,.17f},650.f,false);
    }
    void SetZone(int Outside)
    {
        Zone=Outside;
        for(auto* S:Stands)S->SetVisibility(Zone!=0);
        Sun->SetVisibility(Outside!=0);
        Bounce->SetIntensity(Outside?1.87f:.014f);
        Sky->SetVisibility(Outside!=0);
        Fog->SetWorldLocation({0.,0.,Outside?5100.:-950.});
        Fog->SetFogDensity(Outside?(Coast?.012f:.048f):.041f);
        Fog->SetStartDistance(Outside?750.f:220.f);
        Fog->SetVolumetricFogDistance(Outside?12300.f:2900.f);
        Fog->SetFogInscatteringColor(Outside?FLinearColor(.33f,.343f,.279f):FLinearColor(.012f,.023f,.032f));
        Fog->SetFogHeightFalloff(Outside?.087f:.027f);
        // Keep backlit cloaks and the undercuts of tall arches legible.
        // The foundry has no sky fill. Only the torch lights the tunnel.
        auto& Grade=Camera->GetCameraComponent()->PostProcessSettings;
        Grade.bOverride_ColorGammaShadows=true;
        Grade.ColorGammaShadows=Outside?FVector4(1.004,1.009,1.016,1.076):FVector4(1.,1.,1.,1.);
        Grade.AutoExposureBias=Outside?.093f:0.f;
        if(Outside)Sky->RecaptureSky();
    }
    void Lighting(const FVector& Feet,const FVector& Eye)
    {
        const auto& Info=Rows[31].M[0];
        const float T=Rows[28].M[1][3];
        float Flame=FMath::Clamp(Info[3],0.f,1.f);
        const float Wobble=1.f+.08f*FMath::Sin(12.3f*T)+.033f*FMath::Sin(29.1f*T);
        Torch->SetWorldLocation(Point(Info)+FVector(0,0,26.));
        Torch->SetIntensity((Zone?14.67f:21.32f)*Flame*Wobble);
        const FVector Dir=(Eye-Feet).GetSafeNormal2D();
        const FVector Across(-Dir.Y,Dir.X,0.);
        Halo->SetWorldLocation(Feet+FVector(0.,0.,Zone?228.:151.)+
                 (Zone?Dir*161.-Across*101.:(Eye-Feet).GetSafeNormal()*82.));
        Halo->SetIntensity(Zone?13.07f:.617f);
        Edge->SetWorldLocation(Feet+FVector(0.,0.,298.)-Dir*122.+Across*179.);
        Edge->SetIntensity(Zone?16.42f:0.f);
        // A light follows the moving emitter, never the centre of the arena.
        // Test visibility on the actual pose row so death and zone changes
        // cannot leave an invisible actor's light suspended in the air.
        const int Boss=Zone==0?368:Rows[539].M[0][2]>.5f?560:176;
        const bool Star=Boss==560,Blaze=Boss!=176;
        const FTransform Chest=Pose(Rows[Boss+1]);
        if(FVector(Rows[Boss+1].M[0][0],Rows[Boss+1].M[0][1],Rows[Boss+1].M[0][2]).SizeSquared()>.01){
            const float Charge=Rows[528].M[1][2]*Rows[528].M[1][1]+Rows[528].M[1][3]*(1.f-Rows[528].M[1][1]);
            const FVector Heat=Star?FVector(48.,0.,32.):FVector(42.,0.,53.);
            const FVector Secondary=Star?FVector(43.,-8.,9.):Blaze?FVector(42.,0.,0.):FVector(7.,0.,-38.);
            Throat->SetLightColor(Blaze?FLinearColor(1.f,.244f,.053f):FLinearColor(.51f,.771f,.68f));
            Throat->SetWorldLocation(Chest.TransformPosition(Heat));
            Throat->SetIntensity(((Blaze?3.87f:1.32f)+Charge*5.64f)*Wobble);
            Ritual->SetWorldLocation(Pose(Rows[Boss+16]).TransformPosition(Secondary));
            Ritual->SetLightColor(Blaze?FLinearColor(1.f,.376f,.109f):FLinearColor(.253f,.866f,.813f));
            Ritual->SetIntensity((Blaze?3.63f:4.15f)*(1.f+1.42f*Charge));
        }else{
            Throat->SetIntensity(0.f);
            Ritual->SetIntensity(0.f);
        }
        const auto& H=Rows[143].M[1];
        Shock->SetWorldLocation(Point(H));
        Shock->SetIntensity(FMath::Max(0.f,H[3]));
        TArray<TPair<double,int32>,TInlineAllocator<128>> Near;
        for(int32 j=0;j<Lights.Num();j++){
            const auto& Q=Lights[j];
            if(Q.Zone!=Zone)continue;
            if(Q.Key>0&&Q.Key<Palettes&&FMath::Abs(Rows[Q.Key].M[0][0])+FMath::Abs(Rows[Q.Key].M[0][1])+FMath::Abs(Rows[Q.Key].M[0][2])<.0001f)continue;
            const double D2=(Feet-Q.P).SizeSquared();
            if(D2<36000000.)Near.Emplace(D2,j);
        }
        Near.Sort([](const auto& A,const auto& B){return A.Key<B.Key;});
        for(int32 k=0;k<LightCount;k++){
            auto& S=Points[k];
            if(k>=Near.Num()){if(S.Index>=0){S.Lamp->SetIntensity(0.f);S.Index=-1;} continue;}
            int j=Near[k].Value;
            const auto& Q=Lights[j];
            if(S.Index!=j){
                S.Index=j;S.Lamp->SetWorldLocation(Q.P);S.Lamp->SetLightColor(Q.Colour);
                S.Lamp->SetAttenuationRadius(Q.Radius);
            }
            S.Lamp->SetIntensity(Q.Watt*(.97f+.056f*FMath::Sin(8.1f*T+3.71f*j))*float(FMath::Clamp((6000.-FMath::Sqrt(Near[k].Key))/1100.,0.,1.)));
        }
    }
    bool Open(UWorld* World)
    {
        FString Tag,File;
        if(!FParse::Value(FCommandLine::Get(),TEXT("TDRace="),Tag)||
            !FParse::Value(FCommandLine::Get(),TEXT("CourtSite="),File))return false;
        if(Tag.IsEmpty()||Tag.Len()>76)return false;
        for(TCHAR C:Tag)if(!FChar::IsAlnum(C)&&C!=TEXT('_'))return false;
        Control=::OpenFileMappingW(FILE_MAP_ALL_ACCESS,false,*(FString(TEXT("TDRaceControl_"))+Tag));
        Mailbox=::OpenFileMappingW(FILE_MAP_READ,false,*(FString(TEXT("CairnPose_"))+Tag));
        if(!Control||!Mailbox)return false;
        Data=static_cast<volatile uint32*>(::MapViewOfFile(Control,FILE_MAP_ALL_ACCESS,0,0,256));
        Memory=static_cast<uint8*>(::MapViewOfFile(Mailbox,FILE_MAP_READ,0,0,sizeof(Rows)+16));
        if(!Data||Data[0]!=0x35445443u||Data[1]!=1u||!Memory)return false;
        Data[8]=1;
        APlayerController* PC=World->GetFirstPlayerController();
        if(!PC)return false;
        Space=World->SpawnActor<AActor>();
        auto* Root=NewObject<USceneComponent>(Space,TEXT("Court"),RF_Transient);
        Space->AddInstanceComponent(Root);
        Root->SetMobility(EComponentMobility::Movable);
        Space->SetRootComponent(Root);
        Root->RegisterComponent();
        Space->SetActorEnableCollision(false);
        Camera=World->SpawnActor<ACameraActor>();
        PC->bAutoManageActiveCameraTarget=false;
        PC->SetViewTarget(Camera);
        auto* Lens=Camera->GetCameraComponent();
        Lens->bConstrainAspectRatio=false;
        Lens->SetFieldOfView(96.f);
        auto& FX=Lens->PostProcessSettings;
        Lens->PostProcessBlendWeight=1.f;
        FX.bOverride_AutoExposureMethod=true;
        FX.AutoExposureMethod=AEM_Manual;
        FX.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
        FX.AutoExposureApplyPhysicalCameraExposure=false;
        FX.bOverride_AutoExposureBias=true;FX.AutoExposureBias=.0f;
        FX.bOverride_BloomIntensity=true;FX.BloomIntensity=.479f;
        FX.bOverride_BloomThreshold=true;FX.BloomThreshold=1.037f;
        FX.bOverride_VignetteIntensity=true;FX.VignetteIntensity=.286f;
        FX.bOverride_ColorSaturation=true;FX.ColorSaturation=FVector4(1.,1.,1.,.907);
        FX.bOverride_ColorContrast=true;FX.ColorContrast=FVector4(1.,1.,1.,1.017);
        FX.bOverride_AmbientOcclusionIntensity=true;FX.AmbientOcclusionIntensity=1.311f;
        FX.bOverride_AmbientOcclusionRadius=true;FX.AmbientOcclusionRadius=74.f;
        FX.bOverride_AmbientOcclusionRadiusInWS=true;FX.AmbientOcclusionRadiusInWS=true;
        FX.bOverride_AmbientOcclusionPower=true;FX.AmbientOcclusionPower=1.94f;
        FX.bOverride_MotionBlurAmount=true;FX.MotionBlurAmount=0.;
        if(!ReadSite(File)){Data[10]=1;return false;}
        if(Coast){
            if(auto* Air=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Crypt/M_Inversion.M_Inversion"))){
                FX.WeightedBlendables.Array.Emplace(1.f,Air);
            }
        }
        BuildLights();
        float RenderLimit=60.f;
        FParse::Value(FCommandLine::Get(),TEXT("CairnFPS="),RenderLimit);
        RenderLimit=FMath::Clamp(RenderLimit,24.f,60.f);
        if(!Video.Start(Tag,World->GetGameViewport(),RenderLimit)){Data[10]=2;return false;}
        if(GEngine)GEngine->SetMaxFPS(RenderLimit);
        Last=FPlatformTime::Seconds();
        return true;
    }
    bool Draw()
    {
        if(!Data||Data[3]&1u)return false;
        double Now=FPlatformTime::Seconds();
        if(Beat!=Data[2]){Beat=Data[2]; Last=Now;}
        if(Now-Last>14.)return false;
        auto* Header=reinterpret_cast<volatile uint32*>(Memory);
        const uint32 Number=Header[0];
        Data[9]=uint32(Video.Sent());
        Data[8]=Data[9]>=2?2:1;
        if(!Number||Number==Read||Number%2)return true;
        FPlatformMisc::MemoryBarrier();
        FMemory::Memcpy(Rows,Memory+16,sizeof(Rows));
        FPlatformMisc::MemoryBarrier();
        if(Header[0]!=Number)return true;
        Read=Number;
        const int32 Outside=Rows[143].M[0][0]>.5?1:0;
        const auto& View=Rows[28].M;
        const FVector Eye=Point(View[0]);
        const FRotator Angles(-FMath::RadiansToDegrees(View[1][1]),FMath::RadiansToDegrees(View[1][0]),0.);
        // A change of subject invalidates temporal history, even across a
        // short pan inside a tunnel. Ordinary play keeps its original lens.
        const int32 Subject=FMath::Clamp(FMath::RoundToInt(Rows[537].M[2][0]),0,3);
        const bool Cut=Outside!=Zone||Subject!=PhotoSubject||
                       (Eye-Camera->GetActorLocation()).SizeSquared()>420.*420.;
        PhotoSubject=Subject;
        Camera->SetActorLocationAndRotation(Eye,Angles);
        Camera->GetCameraComponent()->SetFieldOfView(FMath::Clamp(Rows[143].M[0][1],Subject?21.f:55.f,108.f));
        if(Cut){
            if(APlayerCameraManager* Manager=Camera->GetWorld()->GetFirstPlayerController()->PlayerCameraManager)Manager->SetGameCameraCutThisFrame();
        }
        if(Coast)Strikes.Tick(Rows,Outside,Subject);
        for(auto& C:Chunks){
            if(C.Mesh==Strikes.Mesh)continue;
            bool Show=C.Zone==Outside||C.Zone==2||(Outside&&C.Zone==3)||C.Zone==4;
            if(C.Joint>0&&Show){
                const auto& Joint=Rows[C.Joint];
                const auto& M=Joint.M;
                Show=std::abs(M[0][0])+std::abs(M[0][1])+std::abs(M[0][2])>.0001;
                if(Show&&C.Train!=INDEX_NONE)Trains[C.Train].Update(C.Mesh,&Joint,Rows[28].M[1][3],Cut||!C.Visible);
                if(Show&&C.Coat)Mare.Update(C.Mesh,&Joint);
                if(Show)C.Mesh->SetWorldTransform(Pose(Joint),false,nullptr,Cut?ETeleportType::TeleportPhysics:ETeleportType::None);
            }
            if(C.Zone==3&&Show)C.Mesh->SetWorldLocation(Eye);
            if(C.Visible!=Show){C.Mesh->SetVisibility(Show);C.Visible=Show;}
        }
        if(Zone!=Outside)SetZone(Outside);
        if(Coast){
            FVector Feet=Point(View[2]);
            Turf.Tick(Space,Feet,Eye,Reed,Outside!=0,Cut);
            Data[13]=Turf.Pool.Num();
            Data[14]=Stands.Num();
            if(Outside){
                const float Passage=FMath::Clamp(float((Feet.X+3400.)/13300.),0.f,1.f);
                const float Shore=FMath::Clamp(float((3400.-Feet.Z)/1800.),0.f,1.f);
                const float Sunfall=FMath::Clamp(float((Feet.Y-8700.)/24100.),0.f,1.f);
                const float Basin=FMath::Clamp(float((7600.-Feet.Z)/4800.),0.f,1.f);
                const float Veil=.0294f+Passage*.00731f+Shore*.0123f+Basin*.0078f;
                Fog->SetFogDensity(Veil);
                Fog->SetFogInscatteringColor(FLinearColor(.114f+Sunfall*.041f+Passage*.037f,.141f-Shore*.016f+Passage*.035f,.177f-Sunfall*.028f+Passage*.059f));
                Fog->SetStartDistance(943.f-203.f*Passage);
                Fog->SetFogHeightFalloff(.04425f+.027f*Passage);
                Sun->SetIntensity(3.68f+Passage*.54f-Shore*.23f);
                // A soft reflection from the water opens up the sheltered cliffs,
                // decreasing continuously with altitude and distance inland.
                Bounce->SetIntensity(1.54f+.147f*Passage+.279f*Shore+.083f*Basin);
            }
        }
        // Move the two soft outdoor reflectors with the portrait subject.
        // Keep the torch and the dark interior anchored to the player.
        const bool FieldPortrait=Outside&&Subject==2;
        Lighting(FieldPortrait?Point(Rows[555].M[0]):Point(View[2]),Eye);
        Data[11]=Read;
        Data[12]=uint32(Chunks.Num());
        return true;
    }
};
ACairnMode::ACairnMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=nullptr;
    PrimaryActorTick.bCanEverTick=true;
}
void ACairnMode::BeginPlay()
{
    Super::BeginPlay();
    Crypt=MakeShared<FCrypt>();
    if(!Crypt->Open(GetWorld())){Crypt.Reset();FPlatformMisc::RequestExit(false);}
}
void ACairnMode::Tick(float Second)
{
    Super::Tick(Second);
    if(Crypt&&!Crypt->Draw()){Crypt.Reset();FPlatformMisc::RequestExit(false);}
}
void ACairnMode::EndPlay(const EEndPlayReason::Type Reason)
{
    Crypt.Reset();
    Super::EndPlay(Reason);
}

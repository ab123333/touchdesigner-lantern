#include "ApexScenery.h"
#include "CT5Route.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "ProceduralMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "GameFramework/Actor.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"

namespace ApexScenery
{
namespace
{
    // Lots are authoring coordinates in metres around the dedicated track.
    // All source actors stay at their original coordinates in Downtown West.
    constexpr double OriginX=3200., Ground=-.25;
    static FVector ToWorld(FVector2D P,double Height=Ground)
    {
        return FVector((OriginX+P.X)*100.,P.Y*100.,Height*100.);
    }

    // A block of skyline is a single render primitive. The rear towers have
    // stepped roofs and a handful of curtain-wall strips rather than hundreds
    // of individual window components. No textures or collision data required.
    struct FCityMesh
    {
        FProcMeshSection Section;
        FVector Centre;

        explicit FCityMesh(FVector2D P):Centre(ToWorld(P,0.)) {}

        void Panel(FVector C,FVector U,FVector V,FColor Dye)
        {
            const int32 I=Section.ProcVertexBuffer.Num();
            const FVector Normal=FVector::CrossProduct(U,V).GetSafeNormal();
            for(const auto& P : {C-U-V,C+U-V,C+U+V,C-U+V})
            {
                auto& A=Section.ProcVertexBuffer.AddDefaulted_GetRef();
                A.Position=P*100.;
                A.Normal=Normal;
                A.Tangent=FProcMeshTangent(U.GetSafeNormal(),false);
                A.Color=FColor(Dye.R,Dye.G,Dye.B,255);
                A.UV0=FVector2D(Dye.A/255.,0.);
                Section.SectionLocalBox+=A.Position;
            }
            for(int32 Idx:{0,2,1,0,3,2})Section.ProcIndexBuffer.Add(I+Idx);
        }

        void Solid(FVector C,FVector E,FColor Dye)
        {
            const FVector X(E.X,0,0),Y(0,E.Y,0),Z(0,0,E.Z);
            Panel(C+X,Y,Z,Dye);Panel(C-X,-Y,Z,Dye);
            Panel(C+Y,-X,Z,Dye);Panel(C-Y,X,Z,Dye);
            Panel(C+Z,X,Y,Dye);
        }

        void Tower(double X,double Y,double W,double D,double H,int32 Style,bool Far)
        {
            static const FColor Shell[]={
                {101,94,85,184},{58,66,70,152},{90,55,36,194},
                {50,64,70,118},{128,122,107,170},{84,90,92,164}};
            static const FColor Glass[]={
                {18,36,45,83},{25,44,54,84},{29,33,35,87},
                {16,32,45,73},{35,55,63,80},{23,40,54,78}};
            const auto Base=FVector(X,Y,0.);
            const int32 K=Style%6;
            const FColor Skin=Shell[K],Windows=Glass[K];
            Solid(Base+FVector(0,0,H*.5-.4),FVector(W,D,H*.5+.4),Skin);
            // Flush bands of glass on all four faces, with exposed corners and
            // a few uninterrupted piers. Spacing grows in the outer district.
            const int32 Count=FMath::Max(3,FMath::RoundToInt(H/(Far?5.4:3.65)));
            const double Step=(H-3.)/Count;
            const FVector Z(0.,0.,Step*(K%2?.39:.29));
            for(int32 J=0;J<Count;++J)
            {
                const auto C=Base+FVector(0.,0.,2.5+(J+.5)*Step);
                const FVector XH(W-.8,0.,0.),YH(0.,D-.8,0.);
                const FVector AX(W+.12,0.,0.),AY(0.,D+.12,0.);
                Panel(C+AX,YH,Z,Windows);Panel(C-AX,-YH,Z,Windows);
                Panel(C+AY,-XH,Z,Windows);Panel(C-AY,XH,Z,Windows);
            }
            const FColor Edge(141,137,124,165);
            // Vertical bays break up the glazing without using a window mesh per floor.
            const int32 Bays=Far?2:3+K%2;
            const FVector Mid=Base+FVector(0,0,H*.5),Up(0,0,H*.5);
            for(int32 L=-Bays;L<=Bays;++L)
            {
                const double T=L/(Bays+1.);
                const double Radius=(L%3==0)?.325:(Far?.19:.125);
                const FVector A(Radius,0,0),B(0,Radius,0);
                const FColor Bar=K%2?Skin:Edge;
                Panel(Mid+FVector(T*W,D+.23,0),-A,Up,Bar);
                Panel(Mid+FVector(T*W,-D-.23,0),A,Up,Bar);
                Panel(Mid+FVector(W+.23,T*D,0),B,Up,Bar);
                Panel(Mid+FVector(-W-.23,T*D,0),-B,Up,Bar);
            }
            Solid(Base+FVector(0,0,1.1),FVector(W+.6,D+.6,1.8),Windows);
            Solid(Base+FVector(0,0,2.96),FVector(W+1.2,D+1.2,.19),Edge);
            Solid(Base+FVector(0,0,H-.22),FVector(W+.32,D+.32,.45),Edge);
            Solid(Base+FVector(-W*.13,0,H+1.2),FVector(W*.63,D*.66,1.33),Skin);
            if(K==3||K==4)
                Solid(Base+FVector(-W*.22,0,H+3.4),FVector(W*.38,D*.41,1.4),Windows);
        }

        void Finish(AActor* Owner,UMaterialInterface* Paint,int32 Range,bool Shadow)
        {
            if(!Paint||Section.ProcVertexBuffer.IsEmpty())return;
            auto* Piece=NewObject<UProceduralMeshComponent>(Owner,NAME_None,RF_Transient);
            Piece->SetupAttachment(Owner->GetRootComponent());
            Piece->SetMobility(EComponentMobility::Static);
            Piece->SetRelativeLocation(Centre);
            Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Piece->SetGenerateOverlapEvents(false);
            Piece->SetCanEverAffectNavigation(false);
            Piece->SetReceivesDecals(false);
            Piece->SetCastShadow(Shadow);
            Piece->SetAffectDistanceFieldLighting(false);
            Piece->SetMaterial(0,Paint);
            Section.bEnableCollision=false;
            Piece->SetProcMeshSection(0,Section);
            Piece->SetCullDistance(Range*100.f);
            Piece->RegisterComponent();
        }
    };

    struct FBatch
    {
        UStaticMesh* Mesh=nullptr;
        TArray<UMaterialInterface*> Mats;
        TArray<FTransform> Places;
        int32 Range=0;
        bool Shadows=false;
    };

    struct FFront
    {
        FName Name;
        UStaticMeshComponent* Source;
        FVector2D XY;
    };

    struct FBlocks
    {
        AActor* Owner;
        TMap<FName,UStaticMeshComponent*> Library;
        TArray<FFront> Architecture;
        TArray<FBatch> Batches;
        TMap<UStaticMesh*,TArray<int32>> Lookup;
        TArray<FVector2D> Road;
        TArray<FBox2D> Reserved;
        TArray<FVector2D> Trunks;
        FRandomStream Dice{136517};
        int32 Stores=0,Clusters=0;
        UMaterialInterface* Paint=nullptr;

        explicit FBlocks(AActor* Actor,const CT5Route::Session& Race):Owner(Actor)
        {
            for(double S=0.; S<Race.State().length; S+=2.)
            {
                auto P=Race.At(S).position;
                Road.Emplace(P.x-OriginX,P.y);
            }
            Reserved.Emplace(FVector2D(-309.,-226.),FVector2D(-219.,-201.));
            Paint=LoadObject<UMaterialInterface>(nullptr,TEXT("/CT5Race/CT5Body/M_CT5.M_CT5"));
        }

        void Survey()
        {
            for(TActorIterator<AActor> It(Owner->GetWorld()); It; ++It)
            {
                if(*It==Owner)continue;
                if(auto* Fog=It->FindComponentByClass<UExponentialHeightFogComponent>())
                {
                    // Preserve distance haze, keep storefronts clear at race speeds.
                    Fog->SetFogDensity(Fog->FogDensity*.52f);
                    Fog->SetFogMaxOpacity(.82f);
                    Fog->SetStartDistance(FMath::Max(3600.f,Fog->StartDistance));
                }
                TInlineComponentArray<UStaticMeshComponent*> Parts;
                It->GetComponents(Parts);
                for(UStaticMeshComponent* Part:Parts)
                {
                    UStaticMesh* M=Part->GetStaticMesh();
                    if(!M||!Part->IsRegistered()||Part->IsA<UInstancedStaticMeshComponent>())continue;
                    const FVector C=Part->Bounds.Origin*.01;
                    if(C.X>1450.||C.X< -1100.||FMath::Abs(C.Y)>1650.)continue;
                    const FString Key=M->GetName();
                    if(!Key.StartsWith(TEXT("SM_")))continue;
                    // Other districts stay playable but leave the main circuit's draw list.
                    if(Part->Bounds.SphereRadius<35000.f)
                    {
                        const float MaxCm=Part->Bounds.SphereRadius<170.f?17500.f:58000.f;
                        if(Part->LDMaxDrawDistance<=0.f || Part->LDMaxDrawDistance>MaxCm)
                            Part->SetCullDistance(MaxCm);
                    }
                    if(!Library.Contains(M->GetFName()))Library.Add(M->GetFName(),Part);
                    if(Key.StartsWith(TEXT("SM_build"))||Key.StartsWith(TEXT("SM_signs_")))
                        Architecture.Add(FFront{M->GetFName(),Part,FVector2D(C.X,C.Y)});
                }
            }
        }

        void Add(UStaticMeshComponent* Template,const FTransform& Pose,int32 Range,bool Shadow)
        {
            if(!Template)return;
            UStaticMesh* Mesh=Template->GetStaticMesh();
            TArray<int32>& Keys=Lookup.FindOrAdd(Mesh);
            const int32 Slots=Template->GetNumMaterials();
            for(int32 I:Keys)
            {
                FBatch& B=Batches[I];
                if(B.Range!=Range||B.Shadows!=Shadow||B.Mats.Num()!=Slots)continue;
                bool Match=true;
                for(int32 J=0;J<Slots;++J)if(B.Mats[J]!=Template->GetMaterial(J)){ Match=false;break; }
                if(Match){B.Places.Add(Pose);return;}
            }
            Keys.Add(Batches.Num());
            FBatch& B=Batches.AddDefaulted_GetRef();
            B.Mesh=Mesh;
            B.Range=Range;
            B.Shadows=Shadow;
            for(int32 J=0;J<Slots;++J)B.Mats.Add(Template->GetMaterial(J));
            B.Places.Add(Pose);
        }

        void Prop(FName Key,FVector2D P,double Yaw,double Scale,int32 Range,bool Shadow=false,
                  double Z=Ground)
        {
            Add(Library.FindRef(Key),FTransform(FRotator(0.,Yaw,0.),ToWorld(P,Z),FVector(Scale)),Range,Shadow);
        }

        bool Room(const FVector2D& P,double R) const
        {
            const double D=11.+R;
            for(const auto& V:Road)if((V-P).SizeSquared()<D*D)return false;
            for(const auto& Box:Reserved)if(Box.ComputeSquaredDistanceToPoint(P)<=R*R)return false;
            return true;
        }

        // Read whole storefronts from the original level. Component transforms
        // include prop attachments. Material overrides distinguish the brick,
        // wood and awning variants of otherwise identical modules.
        void Shop(int32 Block,FVector2D Centre,bool North,bool CrossStreet=false)
        {
            static constexpr double X[]={-176.5,-178.,-53.5,-55.5,62.};
            static constexpr double Y[]={-15.49,12.16,-12.79,10.66,12.31};
            const bool Top=Y[Block]<0.;
            const double Side=North?-1.:1.;
            const double Extra=CrossStreet?90.:0.;
            const auto Offset=[CrossStreet](double A,double B)
            {
                return CrossStreet?FVector2D(-B,A):FVector2D(A,B);
            };
            const FQuat Turn=FRotator(0.,(Top==North?0.:180.)+Extra,0.).Quaternion();
            const double Face=Y[Block];
            const FVector Anchor(X[Block]*100.,Face*100.,0.);
            const FVector Destination=ToWorld(Centre,Ground+.015);
            const FVector2D Pivot=Centre+Offset(0.,21.*Side);
            const FVector2D Extent=CrossStreet?FVector2D(27.,50.):FVector2D(50.,27.);
            const FBox2D Parcel(Pivot-Extent,Pivot+Extent);
            for(const auto& P:Road)if(Parcel.ComputeSquaredDistanceToPoint(P)<11.*11.)return;
            for(const auto& Box:Reserved)if(Box.Intersect(Parcel))return;
            for(const auto& Item:Architecture)
            {
                if(FMath::Abs(Item.XY.X-X[Block])>49.5)continue;
                if(Top?(Item.XY.Y< -50.||Item.XY.Y> -4.):(Item.XY.Y<5.||Item.XY.Y>57.))continue;
                const double Depth=(Item.XY.Y-Face)*(Top?-1.:1.);
                if(Depth>31.||Depth< -6.1)continue;
                const auto& Src=Item.Source->GetComponentTransform();
                const FTransform Pose(Turn*Src.GetRotation(),Destination+Turn.RotateVector(Src.GetTranslation()-Anchor),Src.GetScale3D());
                const bool Detail=Item.Source->Bounds.SphereRadius<100.||Item.Name.ToString().StartsWith(TEXT("SM_signs_"));
                if(Depth>17.&&Detail)continue;
                Add(Item.Source,Pose,Detail?118:(Depth>17.?184:294),!Detail&&Depth<17.);
            }
            ++Stores;
            Reserved.Add(Parcel);
            // One low-cost concrete plinth caps the foundation and joins the
            // pavement to the rear of the track barrier. The paving and street
            // trees retain the original hand-authored assets at eye level.
            FCityMesh Slab(Centre);
            Slab.Solid(FVector(Offset(0.,Side*8.),-.55),CrossStreet?FVector(16.2,51.6,.345):FVector(51.6,16.2,.345),FColor(80,79,74,213));
            Slab.Solid(FVector(Offset(0.,-Side*7.76),-.39),CrossStreet?FVector(.32,51.6,.26):FVector(51.6,.32,.26),FColor(116,113,103,199));
            Slab.Finish(Owner,Paint,290,false);
            // A continuous raised promenade with the native six-metre paving.
            for(int32 I=0;I<16;++I)
            {
                const FVector2D P=Centre+Offset(-45.+6.*I,-Side*2.38);
                Prop(TEXT("SM_ground_mod_tile_a"),P,Extra,1.,178,false,Ground-.16);
                if(I==1||I==12)
                {
                    const auto Verge=P-Offset(0.,Side*3.3);
                    Prop(TEXT("SM_tree_narrowleaf_a"),Verge,39.*I,.63,179,true,Ground+.03);
                    Prop(TEXT("SM_bush_b"),Verge,90.*I,.48,94,false,Ground+.02);
                }
                if(I%4==1)Prop(TEXT("SM_bench_wood_a"),P,Extra+(North?0.:180.),1.,98,true,Ground+.02);
                if(I%4==2)Prop(TEXT("SM_prop_recycle_bin"),P,90.,1.,82,true,Ground+.02);
                if(I%4==3)
                {
                    Prop(TEXT("SM_pot_b"),P,0.,1.,95,true,Ground+.02);
                    Prop(TEXT("SM_bush_b"),P,47.*I,.52,95,false,Ground+.69);
                }
            }
        }

        void Skyline(FVector2D P,double Height,int32 Style,bool Far)
        {
            FCityMesh Mesh(P);
            FRandomStream Seed(9245+Style*457);
            bool Occupied=false;
            // One land parcel per cluster. Omit an individual building if its
            // footprint would overlap a curved ramp or a storefront parcel.
            for(int32 I=-1;I<=1;++I)
            {
                const double X=I*30.,Y=Seed.FRandRange(-6.f,6.f);
                const double W=Seed.FRandRange(9.f,13.5f),D=Seed.FRandRange(9.f,14.f);
                const double H=Height*(I==0?1.:Seed.FRandRange(.45f,.88f));
                const FVector2D At=P+FVector2D(X,Y);
                const double Radius=FMath::Sqrt(W*W+D*D)+1.;
                if(!Room(At,Radius))continue;
                Mesh.Tower(X,Y,W,D,H,Style+I+1,Far);
                Occupied=true;
            }
            if(Occupied)
            {
                Reserved.Emplace(P-FVector2D(45.,21.),P+FVector2D(45.,21.));
                Mesh.Finish(Owner,Paint,Far?985:595,!Far);
                ++Clusters;
            }
        }

        void City()
        {
            // Both long streets point east. The opening straight passes a short
            // grandstand, then the rows close in on either side of the car.
            // The other street starts on a tree-lined approach before crossing
            // a second retail district. Leave room for the junctions at each end.
            for(int32 I=0;I<7;++I)
            {
                const double X=-313.+104.*I;
                Shop((I*3+1)%5,{X,-253.8},true);
                if(I>=2)Shop((I+2)%5,{X+4.,-216.6},false);
                if(I!=0&&I!=3)Shop((I*2+3)%5,{X+2.,253.7},false);
                if(I>=2&&I!=5)Shop((I*3)%5,{X-4.,216.4},true);
            }

            // Face the outside of the four turns and frame both bridge landings.
            Shop(3,{528.,-153.},true,true);
            Shop(0,{487.,166.},true,true);
            Shop(2,{-540.,161.},false,true);
            Shop(1,{-522.,-148.},false,true);
            Shop(2,{-326.,42.},true);
            Shop(4,{-328.,110.},false);
            Shop(1,{-219.,93.},false);
            Shop(3,{321.,-35.},false);
            Shop(0,{317.,-91.},true);
            Shop(2,{264.,42.},true);
            Shop(4,{-228.,-20.},false);
            Skyline({-436.,20.},39.,132,false);
            Skyline({419.,7.},48.,138,false);
            Skyline({-550.,55.},72.,140,true);
            Skyline({574.,40.},88.,147,true);
            // The crossing is approached from the east; mass the tallest
            // silhouettes ahead in the line of travel, not beside the camera.
            for(int32 I=0;I<7;++I)
            {
                const double X=-313.+104.*I;
                const double Rise=I<3?24.+5.*I:41.+9.*(I%3);
                Skyline({X,-330.},Rise,10+I,false);
                Skyline({X,332.},I==0?24.:Rise*.82,20+I,false);
                if(I>0)Skyline({X,-143.},Rise*.85,30+I,false);
                if(I>1)Skyline({X,143.},Rise,40+I,false);
            }
            // Low-poly outlying districts, only on the horizon at the ends
            // of the boulevards. No duplicate interiors, shadows or furniture.
            for(int32 K:{-1,1})
            {
                Skyline({595.,K*226.},87.,52+K,true);
                Skyline({612.,K*135.},65.,62+K,true);
                Skyline({673.,K*191.},123.,72+K,true);
                Skyline({551.,K*305.},59.,82+K,true);
                Skyline({442.,K*343.},72.,92+K,true);
                Skyline({-602.,K*169.},59.,102+K,true);
                Skyline({-521.,K*318.},83.,112+K,true);
                Skyline({-343.,K*416.},96.,122+K,true);
            }
        }

        void Lamps(const CT5Route::Session& Race)
        {
            // The native lamppost's arm extends along +Y.
            for(double S=0.;S<Race.State().length;S+=28.)
            {
                const auto Here=Race.At(S);
                const FVector2D P(Here.position.x-OriginX,Here.position.y);
                if(Here.position.z>.4)continue;
                const FVector2D N=FVector2D(-Here.forward.y,Here.forward.x).GetSafeNormal();
                const double Yaw=FMath::RadiansToDegrees(FMath::Atan2(Here.forward.y,Here.forward.x));
                for(int32 K:{-1,1})
                {
                    const FVector2D Q=P+N*(K*12.8);
                    if(!Room(Q,.44))continue;
                    Prop(TEXT("SM_light_streetlight"),Q,Yaw+(K==1?180.:0.),.95,212,true);
                }
            }
        }

        void Grove(FVector2D P,bool Pine,bool Far)
        {
            // Keep even the widest crown away from the race envelope.
            if(!Room(P,8.))return;
            for(const auto& T:Trunks)if((T-P).SizeSquared()<81.)return;
            const int32 V=Dice.RandRange(0,2);
            static const FName Pines[]={TEXT("SM_tree_pine_a"),TEXT("SM_tree_pine_b"),TEXT("SM_tree_pine_c")};
            static const FName Maples[]={TEXT("SM_tree_narrowleaf_a"),TEXT("SM_tree_narrowleaf_b"),TEXT("SM_tree_narrowleaf_c")};
            const double Size=Dice.FRandRange(.7f,1.04f);
            Prop(Pine?Pines[V]:Maples[V],P,Dice.FRandRange(0.f,360.f),Size,Far?375:242,!Far,Ground-.08);
            Trunks.Add(P);
            if(Far)return;
            for(int J=0;J<3;++J)
            {
                const auto A=P+FVector2D(Dice.FRandRange(-4.f,4.f),Dice.FRandRange(-4.f,4.f));
                if(J==0&&Pine)
                    Prop(TEXT("SM_rock_medium_b_low"),A,42.*V,1.35,130,true,Ground-.28);
                else
                    Prop(TEXT("SM_bush_b"),A,69.*J, Dice.FRandRange(.55f,1.15f),118,false,Ground-.04);
            }
        }

        void Parks(const CT5Route::Session& Race)
        {
            // Native cafe kiosks and seating in a pair of spectator lawns.
            for(const FVector2D P:{FVector2D(-304.,186.),FVector2D(-303.,274.),FVector2D(-94.,275.)})
            {
                if(!Room(P,12.))continue;
                Reserved.Emplace(P-FVector2D(12.,10.),P+FVector2D(12.,10.));
                Prop(TEXT("SM_food_cart"),P+FVector2D(0.,-5.),90.,1.,135,true);
                for(int32 K:{-1,1})
                {
                    const auto Centre=P+FVector2D(6.*K,0.);
                    Prop(TEXT("SM_prop_table_umbrella_a"),Centre,45.,1.,138,true);
                    Prop(TEXT("SM_prop_dining_table_a"),Centre,0.,1.,92,true);
                    Prop(TEXT("SM_prop_dining_chair_a"),Centre+FVector2D(1.05,0.),180.,1.,83,true);
                    Prop(TEXT("SM_prop_dining_chair_b"),Centre-FVector2D(1.05,0.),0.,1.,83,true);
                }
            }

            for(double S=7.;S<Race.State().length;S+=14.)
            {
                const auto Here=Race.At(S);
                const FVector2D P(Here.position.x-OriginX,Here.position.y);
                const auto Normal=FVector2D(-Here.forward.y,Here.forward.x).GetSafeNormal();
                for(int32 K:{-1,1})
                {
                    const float Habitat=Dice.FRand();
                    if(Habitat<.28f)continue;
                    const bool Pine=P.X< -344.||P.X>405.;
                    const FVector2D Q=P+Normal*(K*Dice.FRandRange(21.f,34.f));
                    Grove(Q,Pine,false);
                    if(Habitat>.68f)
                    {
                        Grove(Q+Normal*(K*13.),Pine,true);
                        Grove(Q+Normal*(K*25.)+FVector2D(5.,6.),Pine,true);
                    }
                    if(Pine&&Habitat>.42f)
                    {
                        auto R=P+Normal*(K*16.7);
                        if(Room(R,4.))
                            Prop(TEXT("SM_rock_large_a_low"),R,147.*Habitat,2.65,165,true,Ground-1.65);
                    }
                }
            }

            for(int32 I=0;I<78;++I)
            {
                const FVector2D P(Dice.FRandRange(-450.f,450.f),Dice.FRandRange(-371.f,371.f));
                Grove(P,P.Y>55.||FMath::Abs(P.X)>318.,true);
            }
            // The landscape mesh has a 163 m half span. Sink its skirt and
            // leave clear sight lines from both decks of the overpass.
            for(int32 I=0;I<14;++I)
            {
                const double Angle=UE_TWO_PI*I/14.;
                const FVector2D D(FMath::Cos(Angle),FMath::Sin(Angle));
                const double R=Dice.FRandRange(864.f,997.f);
                Prop(TEXT("SM_background_mountains"),D*R,93.*I,Dice.FRandRange(.8f,1.28f),1800,false,-14.);
            }
        }

        void Publish()
        {
            int32 Instances=0, IndividuallyDrawn=0;
            const FTransform Base=Owner->GetRootComponent()->GetComponentTransform();
            for(auto& Batch:Batches)
            {
                // Never dirty the supplied materials to request a new shader.
                // The pre-cooked building masters without an instancing
                // permutation use UE's regular cached static mesh draw path.
                bool CanInstance=Batch.Places.Num()>1;
                for(auto* Slot:Batch.Mats)
                {
                    const auto* Mat=Slot?Slot->GetMaterial():nullptr;
                    if(Mat&&!Mat->GetUsageByFlag(MATUSAGE_InstancedStaticMeshes))CanInstance=false;
                }
                const auto Configure=[&](UStaticMeshComponent* Part)
                {
                    Part->SetupAttachment(Owner->GetRootComponent());
                    Part->SetMobility(EComponentMobility::Static);
                    Part->SetStaticMesh(Batch.Mesh);
                    Part->SetCanEverAffectNavigation(false);
                    Part->SetGenerateOverlapEvents(false);
                    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                    Part->SetCollisionResponseToAllChannels(ECR_Ignore);
                    Part->SetCastShadow(Batch.Shadows);
                    Part->SetAffectDistanceFieldLighting(false);
                    Part->SetWorldPositionOffsetDisableDistance(6800);
                    Part->SetReceivesDecals(false);
                    for(int32 J=0;J<Batch.Mats.Num();++J)
                        if(Batch.Mats[J]&&Batch.Mats[J]!=Batch.Mesh->GetMaterial(J))Part->SetMaterial(J,Batch.Mats[J]);
                };
                if(CanInstance)
                {
                    auto* Component=NewObject<UInstancedStaticMeshComponent>(Owner,NAME_None,RF_Transient);
                    Configure(Component);
                    for(auto& T:Batch.Places)T=T.GetRelativeTransform(Base);
                    Component->AddInstances(Batch.Places,false,false,false);
                    Component->SetCullDistances(Batch.Range*85,Batch.Range*100);
                    Component->RegisterComponent();
                    Instances+=Batch.Places.Num();
                }
                else
                {
                    for(const FTransform& T:Batch.Places)
                    {
                        auto* Component=NewObject<UStaticMeshComponent>(Owner,NAME_None,RF_Transient);
                        Configure(Component);
                        Component->SetRelativeTransform(T.GetRelativeTransform(Base));
                        Component->SetCullDistance(Batch.Range*100.f);
                        Component->RegisterComponent();
                        ++IndividuallyDrawn;
                    }
                }
            }
            UE_LOG(LogTemp,Display,TEXT("APEX scenery stores=%d skyline=%d trees=%d batches=%d instanced=%d static=%d"),
                Stores,Clusters,Trunks.Num(),Batches.Num(),Instances,IndividuallyDrawn);
        }
    };
}

void Build(AActor* Owner,const CT5Route::Session& Race)
{
    if(!Owner||!Owner->GetWorld()||!Owner->GetRootComponent()||!Race.State().valid||
        Race.State().route!=CT5Route::ApexCircuit)return;
    FBlocks Blocks(Owner,Race);
    Blocks.Survey();
    Blocks.City();
    Blocks.Lamps(Race);
    Blocks.Parks(Race);
    Blocks.Publish();
}
}

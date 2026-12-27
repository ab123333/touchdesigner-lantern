// A rolling set of metre-grid tiles. The survey stores only 8 bytes per crown.
// Normals, UVs and ground contact all come from the actual collision triangle.
struct FRootSeed {
    uint16 X,Z;
    uint8 Red,Green,Blue,Height;
};
static_assert(sizeof(FRootSeed)==8);
struct FGrassTile {
    UProceduralMeshComponent* Patch=nullptr;
    int Key=INDEX_NONE;
    bool Fine=false;
};
struct FGrassField {
    // Reuse the same road edge, slope and smoothed normals that arrived
    // with the visible terrain. These are not in the compressed seed file.
    struct FSoil {
        FVector2f Weight;
        FVector3f Normal;
    };
    TArray<FSoil> Beds;
    void Survey(float X,float Z,const FVector& Normal,const FVector2D& Weight) {
        if(!Beds.Num())Beds.SetNumZeroed(577*577);
        const int32 I=FMath::RoundToInt((X+576.f)*.5f);
        const int32 J=FMath::RoundToInt((Z+896.f)*.5f);
        if(I>=0&&I<=576&&J>=0&&J<=576){
            auto& At=Beds[J*577+I];
            At.Weight=FVector2f(Weight);
            At.Normal=FVector3f(Normal);
        }
    }
    TArray<float> H;
    TArray<FRootSeed> Seeds;
    TArray<int32> Offset;
    TArray<FGrassTile> Pool;
    int32 Previous=INDEX_NONE;
    static constexpr int32 Side=72;
    static constexpr int32 Count=Side*Side;
    bool Load(const FString& Path) {
        TArray<uint8> Bytes;
        if(!Beds.Num()||!FFileHelper::LoadFileToArray(Bytes,*Path)||Bytes.Num()<16+577*577*4+4*Count)return false;
        FMemoryReader R(Bytes);
        uint32 Header,Version,Width,Span;
        R<<Header<<Version<<Width<<Span;
        if(Header!=0x54465554||Version!=1||Width!=Side||Span!=16)return false;
        H.SetNumUninitialized(577*577);
        R.Serialize(H.GetData(),4*H.Num());
        Seeds.Reserve((Bytes.Num()-16-577*577*4-4*Count)/8);
        for(int32 i=0;i<Count;i++) {
            Offset.Add(Seeds.Num());
            int32 N=0; R<<N;
            if(N<0||N>8192||int64(N)*8>R.TotalSize()-R.Tell())return false;
            if(N>0) {
                const int32 Start=Seeds.AddUninitialized(N);
                R.Serialize(Seeds.GetData()+Start,8*N);
            }
        }
        Offset.Add(Seeds.Num());
        return !R.IsError()&&R.AtEnd();
    }
    FORCEINLINE float Surface(float U,float V,FVector& Axis,FVector2D& Weight) const {
        float X=.5f*(U+576.f),Z=.5f*(V+896.f);
        int I=FMath::Clamp(int(X),0,575),J=FMath::Clamp(int(Z),0,575);
        float A=X-I,B=Z-J;
        const float *Q=H.GetData()+J*577+I;
        float DX,DZ,Y;
        if(A+B<=1.f){DX=Q[1]-Q[0];DZ=Q[577]-Q[0];Y=Q[0]+A*DX+B*DZ;}
        else{DX=Q[578]-Q[577];DZ=Q[578]-Q[1];Y=Q[578]+(A-1.f)*DX+(B-1.f)*DZ;}
        const auto* Soil=Beds.GetData()+J*577+I;
        const float C=FMath::Max(0.f,A+B-1.f);
        const auto& Corner=Soil[C>0.f?578:0];
        const float D=FMath::Abs(1.f-A-B);
        Weight=FVector2D(Corner.Weight*D+Soil[1].Weight*(A-C)+Soil[577].Weight*(B-C));
        Axis=FVector(Corner.Normal*D+Soil[1].Normal*(A-C)+Soil[577].Normal*(B-C)).GetSafeNormal();
        if(Axis.Z<=0.)Axis=FVector(-DZ,-DX,2.f).GetSafeNormal();
        return Y;
    }
    void Grow(UProceduralMeshComponent* Mesh,int32 Key,bool Fine) const {
        const int32 Start=Offset[Key],N=Offset[Key+1]-Start;
        const float Left=-576.f+16.f*(Key%Side),Bottom=-896.f+16.f*(Key/Side);
        FProcMeshSection Batch;
        Batch.bEnableCollision=false;
        Batch.bSectionVisible=true;
        const int Rings=Fine?4:2;
        const int Stride=Rings*2+1;
        Batch.ProcVertexBuffer.SetNumUninitialized(N*8*Stride);
        Batch.ProcIndexBuffer.SetNumUninitialized(N*8*(Stride-2)*3);
        auto* Write=Batch.ProcIndexBuffer.GetData();
        auto* V=Batch.ProcVertexBuffer.GetData();
        FRandomStream RNG(4181+Key*4883);
        for(int32 i=0;i<N;i++) {
            const auto& R=Seeds[Start+i];
            float X=Left+R.X/4095.f,Z=Bottom+R.Z/4095.f;
            for(int j=0;j<8;j++) {
                float Az=RNG.FRand()*6.283185f;
                float A,B; FMath::SinCos(&A,&B,Az);
                float d=.235f*FMath::Sqrt(RNG.FRand());
                float U=X+B*d,W=Z+A*d;
                FVector Ground;
                FVector2D Weight;
                float Y=Surface(U,W,Ground,Weight);
                FVector Feet(W*100.f,U*100.f,Y*100.f-1.21f);
                float L=R.Height*(.259f+.222f*RNG.FRand());
                float Bend=L*(.095f+.447f*RNG.FRand());
                FVector Lean(A*Bend+.104f*L,B*Bend+.19f*L,L);
                // Bend away from the base instead of folding at midpoint.
                // A reed keeps the same tip, width and colour across LODs.
                FVector Bow=FVector(-.062f*L,-.068f*L,.078f*L)-FVector(A,B,0.)*(Bend*.21f);
                FVector Sideways(B,-A,0.);
                FVector Radius=Sideways*(.49f+.684f*RNG.FRand());
                FVector Blade=FVector(-A,-B,.65f+RNG.FRand()*.87f).GetSafeNormal();
                uint32 Index=(i*8+j)*Stride;
                float Gain=.79f+RNG.FRand()*.32f;
                auto Leaf=[&](const FVector& P,float T,float K,float Axis) {
                    V->Position=P;
                    V->Normal=Blade;
                    V->Tangent=FProcMeshTangent(Sideways,false);
                    V->UV0=FVector2D(U/5.72f,W/5.72f);
                    V->UV1=FVector2D(Ground.X,Ground.Y);
                    V->UV2=FVector2D(T,Axis);
                    V->UV3=Weight;
                    float Shade=Gain*K;
                    V->Color=FColor(uint8(FMath::Min(255.f,R.Red*Shade)),uint8(FMath::Min(255.f,R.Green*Shade)),uint8(FMath::Min(255.f,R.Blue*Shade)),255);
                    V++;
                };
                for(int k=0;k<Rings;k++) {
                    const float T=k*(Fine?.25f:.5f);
                    const float Crown=4.f*T*(1.f-T);
                    FVector Centre=Feet+Lean*T+Bow*Crown;
                    const float Broad=(1.f-T)*(.881f+1.21f*T);
                    FVector Wing=Radius*Broad+FVector(A,B,-.19)*(A*.256f*Crown*Broad);
                    const float Light=.544f+T*.609f;
                    Leaf(Centre-Wing,T,Light*.957f,-Broad);
                    Leaf(Centre+Wing,T,Light,Broad);
                    const uint32 Base=Index+k*2;
                    *Write++=Base;*Write++=Base+2;*Write++=Base+1;
                    if(k+1<Rings){*Write++=Base+1;*Write++=Base+2;*Write++=Base+3;}
                }
                Leaf(Feet+Lean,1.f,1.16f,0.f);
                Batch.SectionLocalBox+=Feet;
                Batch.SectionLocalBox+=Feet+Lean;
            }
        }
        Batch.SectionLocalBox=Batch.SectionLocalBox.ExpandBy(50.);
        Mesh->SetProcMeshSection(0,Batch);
    }
    void Tick(AActor* Space,const FVector& Feet,const FVector& Eye,UMaterialInterface* Material,bool Active,bool Cut) {
        if(Offset.Num()==0)return;
        float X=float(Feet.Y*.01+576.)/16.f;
        float Z=float(Feet.X*.01+896.)/16.f;
        int32 Cell=Active?(FMath::FloorToInt(Z*3.f)*Side*3+FMath::FloorToInt(X*3.f)):-1;
        if(!Cut&&Previous==Cell)return;
        Previous=Cell;
        TArray<TPair<float,int>,TInlineAllocator<96>> Pending;
        if(Active) {
            for(int j=FMath::Max(0,int(Z)-4);j<=FMath::Min(Side-1,int(Z)+4);j++)
                for(int i=FMath::Max(0,int(X)-4);i<=FMath::Min(Side-1,int(X)+4);i++) {
                    int Key=j*Side+i;
                    if(Offset[Key]==Offset[Key+1])continue;
                    float D=FMath::Square(i+.5f-X)+FMath::Square(j+.5f-Z);
                    if(D<17.64f)Pending.Emplace(D,Key);
                }
        }
        TArray<FGrassTile*,TInlineAllocator<12>> Retessellate;
        for(auto& Slot:Pool) {
            if(Slot.Key<0)continue;
            int k=Pending.IndexOfByPredicate([&](const auto& Pair){return Pair.Value==Slot.Key;});
            if(k==INDEX_NONE){Slot.Key=INDEX_NONE;Slot.Patch->SetVisibility(false);}
            else {
                // Hysteresis prevents rebuilding at each stride on a boundary.
                if(Slot.Fine?Pending[k].Key>3.61f:Pending[k].Key<1.69f)
                    Retessellate.Add(&Slot);
                Pending.RemoveAtSwap(k,1,EAllowShrinking::No);
            }
        }
        Pending.Sort([](const auto& A,const auto& B){return A.Key<B.Key;});
        int Budget=Cut?5:2;
        // Retessellate at most one occupied tile at a time. Complete this
        // pass before adding slots because growing Pool invalidates references.
        if(Retessellate.Num()>0){
            auto& Slot=*Retessellate[0];
            Slot.Fine=!Slot.Fine;
            Grow(Slot.Patch,Slot.Key,Slot.Fine);
            Budget--;
            if(Retessellate.Num()>1)Previous=-2;
        }
        for(const auto& K:Pending) {
            if(Budget--<=0){Previous=-2;break;}
            FGrassTile* Slot=Pool.FindByPredicate([](const FGrassTile& S){return S.Key<0;});
            if(!Slot){
                auto* Mesh=NewObject<UProceduralMeshComponent>(Space,NAME_None,RF_Transient);
                Space->AddInstanceComponent(Mesh);
                Mesh->SetupAttachment(Space->GetRootComponent());
                Mesh->SetMobility(EComponentMobility::Movable);
                Mesh->SetCanEverAffectNavigation(false);
                Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Mesh->SetGenerateOverlapEvents(false);
                Mesh->SetCastShadow(false);
                Mesh->SetMaterial(0,Material);
                Mesh->SetReceivesDecals(false);
                Mesh->RegisterComponent();
                Slot=&Pool.Add_GetRef(FGrassTile{Mesh,INDEX_NONE});
            }
            Slot->Fine=K.Key<1.69f;
            Grow(Slot->Patch,K.Value,Slot->Fine);
            Slot->Key=K.Value;
            Slot->Patch->SetVisibility(true);
        }
    }
};

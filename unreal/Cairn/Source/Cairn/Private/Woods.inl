// Called from FCrypt. One UE mesh per distinct stem/stone silhouette. The
// planted positions are the same ones that produced the TD collision index.
TArray<UHierarchicalInstancedStaticMeshComponent*> Stands;
bool ReadStands(const FString& Path) {
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*Path)||Bytes.Num()<12)return false;
    FMemoryReader R(Bytes);
    int32 Id,Rev,Count;
    R<<Id<<Rev<<Count;
    if(Id!=0x444E5453||Rev!=1||Count<1||Count>256)return false;
    for(int32 j=0;j<Count;j++){
        int32 Texture,Levels,N;
        R<<Texture<<Levels<<N;
        if(R.IsError()||Levels<1||Levels>4||N<1||N>32000)return false;
        // A shingle uses the same stratified rock surface as the cliff.
        // Its own tag keeps a much shorter draw radius.
        const bool IsHerb=Texture==106||Texture==108;
        const bool IsChip=Texture==107;
        const bool IsLitter=Texture==111;
        auto* Material=Surface(IsChip?19:Texture);
        if(!Material)return false;
        UStaticMesh* Static=NewObject<UStaticMesh>(Space,NAME_None,RF_Transient);
        const FName SlotName(TEXT("Bark"));
        Static->GetStaticMaterials().Add(FStaticMaterial(Material,SlotName));
        TArray<FMeshDescription> LevelsData;
        TArray<const FMeshDescription*> Sources;
        LevelsData.SetNum(Levels);
        for(int32 l=0;l<Levels;l++){
            int32 P,K;
            R<<P<<K;
            if(P<3||K<3||P>500000||K>3000000||K%3||int64(P)*72+int64(K)*4>R.TotalSize()-R.Tell())return false;
            auto& L=LevelsData[l];
            FStaticMeshAttributes Attrib(L);
            Attrib.Register();
            FMeshDescriptionBuilder Builder;
            Builder.SetMeshDescription(&L);
            Builder.SetNumUVLayers(4);
            FPolygonGroupID Group=Builder.AppendPolygonGroup(SlotName);
            TArray<FVertexInstanceID> InstancesByVertex;
            InstancesByVertex.Reserve(P);
            for(int32 p=0;p<P;p++){
                FVertex S;
                R.Serialize(&S,sizeof(S));
                const auto V=Builder.AppendInstance(Builder.AppendVertex(Point(S.P)));
                Builder.SetInstanceTangentSpace(V,Vector(S.N),Vector(S.T),S.Colour[3]?-1.f:1.f);
                for(int u=0;u<4;u++)Builder.SetInstanceUV(V,FVector2D(S.UV[u*2],S.UV[u*2+1]),u);
                Builder.SetInstanceColor(V,FVector4f(S.Colour[0]/255.f,S.Colour[1]/255.f,S.Colour[2]/255.f,1.f));
                InstancesByVertex.Add(V);
            }
            for(int32 k=0;k<K;k+=3){
                uint32 A,B,C;
                R<<A<<B<<C;
                if(A>=uint32(P)||B>=uint32(P)||C>=uint32(P)||A==B||B==C||C==A)return false;
                Builder.AppendTriangle(InstancesByVertex[A],InstancesByVertex[B],InstancesByVertex[C],Group);
            }
            Sources.Add(&L);
        }
        UStaticMesh::FBuildMeshDescriptionsParams Params;
        Params.bFastBuild=true;
        Params.bBuildSimpleCollision=false;
        Params.bCommitMeshDescription=false;
        Params.bMarkPackageDirty=false;
        if(!Static->BuildFromMeshDescriptions(Sources,Params))return false;
        auto* RD=Static->GetRenderData();
        if(!RD||!RD->LODResources.Num())return false;
        for(int l=0;l<Levels;l++){
            // Screen-space thresholds follow the bounding radius of each
            // prototype. The outermost tree mesh retains a closed crown.
            const float Screen[]={1.f,.253f,.067f,.042f};
            const float Decor[]={1.f,.192f,.058f,.033f};
            const float Understory[]={1.f,.108f,.033f,.014f};
            const float Shingle[]={1.f,.163f,.075f,.041f};
            RD->ScreenSize[l].Default=(j<15?Screen:IsHerb?Understory:(IsChip||IsLitter)?Shingle:Decor)[l];
        }
        if(int64(N)*7*4>R.TotalSize()-R.Tell())return false;
        TArray<FTransform> Poses;
        Poses.Reserve(N);
        for(int32 i=0;i<N;i++){
            float S[7];R.Serialize(S,28);
            Poses.Emplace(FQuat(FVector::UpVector,S[3]),Point(S),Vector(S+4));
        }
        auto* Grove=Component<UHierarchicalInstancedStaticMeshComponent>();
        Grove->SetCanEverAffectNavigation(false);
        Grove->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Grove->SetGenerateOverlapEvents(false);
        // Bound the cost of seeing several districts through the tide gate.
        // Retain longer ranges for crowns and plants near the camera. These
        // scales affect only instanced scenery, never characters or fixtures.
        const float DistanceScale=Texture==105?.81f:
            (IsHerb?.64f:(IsChip||IsLitter)?.62f:Texture==113?.61f:.51f);
        Grove->SetLODDistanceScale(DistanceScale);
        Grove->SetStaticMesh(Static);
        Grove->SetMaterial(0,Material);
        Grove->SetReceivesDecals(false);
        Grove->SetCastShadow(true);
        if(IsLitter){Grove->SetCullDistances(1950,3690);Grove->SetCastShadow(false);}
        if(IsHerb||IsChip){
            Grove->SetCullDistances(IsChip?2920:5640,IsChip?4260:8310);
            Grove->SetCastShadow(Texture==108);
        }
        Grove->SetVisibility(false);
        Grove->AddInstances(Poses,false,false,false);
        Grove->RegisterComponent();
        Stands.Add(Grove);
    }
    return R.AtEnd()&&!R.IsError();
}

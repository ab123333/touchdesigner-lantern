// Each section is a single, continuously skinned textile. The four pose rows
// specify its articulated guide in world space. Bake misalignment-free weave,
// frays, tattered pennants and embroidery into the same rest coordinates.
struct FTrain {
    struct FStation {
        FVector Spine;
        FQuat Bend;
        double Amplitude,Phase;
    };
    struct FRest {
        FVector P,N,T;
        bool Reverse;
        int Station;
        float U;
    };
    static constexpr int32 Count=146;
    TArray<FRest> Rest;
    TArray<FVector> Positions,Normals;
    TArray<FProcMeshTangent> Tangents;
    double Prev=-1.;
    FVector PrevFoot=FVector::ZeroVector;
    FVector2D Trail=FVector2D::ZeroVector;
    FVector2D Speed=FVector2D::ZeroVector;
    void Init(const FProcMeshSection& Section) {
        const int32 Num=Section.ProcVertexBuffer.Num();
        Rest.Reserve(Num);
        Positions.SetNumUninitialized(Num);
        Normals.SetNumUninitialized(Num);
        Tangents.SetNumUninitialized(Num);
        for(const auto& V:Section.ProcVertexBuffer){
            // U spans -1..1, V is arc length along the guide. Store the
            // residual after removing the local length, so tears can vary.
            const double S=FMath::Clamp(V.UV3.X,0.,1.12);
            const int32 K=FMath::Clamp(FMath::RoundToInt(S*128.),0,Count-1);
            const double Local=K/128.;
            const FVector P=V.Position+FVector(0.,0.,118.5*Local);
            Rest.Add(FRest{P,V.Normal,V.Tangent.TangentX,V.Tangent.bFlipTangentY,K,float(V.UV3.Y)});
        }
    }
    void Update(UProceduralMeshComponent* Mesh,const FRow* Guide,double Clock,bool Cut) {
        const FTransform Root=Pose(*Guide);
        const FVector Anchor=Root.GetTranslation();
        const double Dt=Clock-Prev;
        if(Cut||Prev<0.||Dt<0.||Dt>.18||(Anchor-PrevFoot).SizeSquared()>320.*320.){
            Speed=Trail=FVector2D::ZeroVector;
        }else if(Dt>.00001){
            // Dimensioned, damped transverse lag at the free hem. A hard turn
            // bends the train but its top cannot pull away from the clasps.
            const FVector V=Root.InverseTransformVector(Anchor-PrevFoot)/Dt;
            const FVector2D Aim(FMath::Clamp(-.029*V.Y,-21.,21.),FMath::Clamp(-.014*V.Z,-9.,11.));
            const int32 N=FMath::CeilToInt(Dt*112.);
            const double Step=Dt/double(N);
            for(int32 k=0;k<N;k++){
                Speed+=((Aim-Trail)*135.-Speed*15.2)*Step;
                Trail+=Speed*Step;
            }
        }
        Prev=Clock;PrevFoot=Anchor;
        FTransform Link[4];
        FVector P[5],T[5];
        FQuat Q[5];
        constexpr double Span[]={27.8,29.5,29.9,31.3};
        const FVector Down(0.,0.,-1.);
        for(int i=0;i<4;i++) {
            Link[i]=Pose(Guide[i]).GetRelativeTransform(Root);
            P[i]=Link[i].GetTranslation();
        }
        P[4]=Link[3].TransformPosition(Down*Span[3]);
        for(int i=0;i<5;i++){
            const FQuat A=Link[FMath::Max(i-1,0)].GetRotation();
            const FQuat B=Link[FMath::Min(i,3)].GetRotation();
            Q[i]=FQuat::Slerp(A,B,.5);
            T[i]=Q[i].RotateVector(Down);
        }
        FStation Stations[Count];
        for(int k=0;k<Count;k++){
            const double S=k/128.;
            const int32 i=FMath::Clamp(int(S*4.),0,3);
            const double F=S*4.-i;
            const double G=F*F*(3.-2.*F);
            auto& A=Stations[k];
            A.Spine=FMath::Lerp(P[i],P[i+1],G)+(T[i]*(1.-F)-T[i+1]*F)*(Span[i]*F*(1.-F));
            A.Bend=FQuat::Slerp(Q[i],Q[i+1],F);
            A.Phase=Clock*4.28-6.84*S;
            A.Amplitude=S*S;
            A.Spine.Y+=A.Amplitude*(Trail.X+2.46*FMath::Sin(A.Phase));
            A.Spine.Z+=A.Amplitude*(Trail.Y+1.38*FMath::Sin(A.Phase*1.31));
        }
        for(int32 j=0;j<Rest.Num();j++) {
            const auto& V=Rest[j];
            const auto& A=Stations[V.Station];
            FVector Offset=V.P;
            Offset.X+=A.Amplitude*(2.59*FMath::Sin(A.Phase+V.U*4.61)+.79*FMath::Cos(A.Phase*2.11-7.*V.U));
            Positions[j]=A.Spine+A.Bend.RotateVector(Offset);
            Normals[j]=A.Bend.RotateVector(V.N);
            Tangents[j]=FProcMeshTangent(A.Bend.RotateVector(V.T),V.Reverse);
        }
        Mesh->UpdateMeshSection(0,Positions,Normals,TArray<FVector2D>(),TArray<FColor>(),Tangents);
    }
};

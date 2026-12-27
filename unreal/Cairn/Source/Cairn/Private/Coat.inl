// One continuous barrel, neck and four legs. Each station is influenced by
// a parent and its child, pivoting about their *shared* joint. The reference
// mesh is in saddle space. The packed UV3 carries the child row and weight.
// Keeping the rigid hooves, horse tack and the rider on their original joints
// preserves the contact points computed in TouchDesigner.
struct FCoat
{
    static constexpr int32 Root = 392, Neck = 393, FirstLeg = 400, Links = 14;
    struct FRest {
        FVector Offset, Normal, Along;
        float Weight;
        uint8 Link;
        bool Flip;
    };
    struct FBone {
        FVector Pivot;
        FQuat Rotation;
        FVector Scale;
    };
    TArray<FRest> Rest;
    TArray<FVector> Positions, Normals;
    TArray<FProcMeshTangent> Tangents;

    static int32 Child(int32 Link) {
        if (Link < 2) return Root + Link;
        return FirstLeg + 4*((Link-2)/3) + (Link-2)%3;
    }

    static int32 Parent(int32 Link) {
        return (Link < 2 || (Link-2)%3 == 0) ? 0 : Link-1;
    }

    static FVector Bind(int32 Link) {
        if (Link == 0) return FVector::ZeroVector;
        if (Link == 1) return FVector(48.1, 0., 14.8);
        const int32 Leg = (Link-2)/3;
        constexpr double Heights[] = {-1.6, -47.1, -88.3};
        return FVector(Leg < 2 ? 52.6 : -62.3, Leg%2 ? 19.9 : -19.9, Heights[(Link-2)%3]);
    }

    bool Init(const FProcMeshSection& Section) {
        const int32 Num = Section.ProcVertexBuffer.Num();
        if (!Rest.IsEmpty() || Num > 80000) return false;
        Rest.Reserve(Num);
        Positions.SetNumUninitialized(Num);
        Normals.SetNumUninitialized(Num);
        Tangents.SetNumUninitialized(Num);
        for (const auto& V : Section.ProcVertexBuffer) {
            const double Index = V.UV3.X;
            const double Weight = V.UV3.Y;
            if (!FMath::IsFinite(Index) || !FMath::IsFinite(Weight) || Weight < 0. || Weight > 1.) return false;
            int32 Link = 0;
            while (Link < Links && Child(Link) != Index) ++Link;
            if (Link == Links) return false;
            Rest.Add(FRest{V.Position - Bind(Link), V.Normal, V.Tangent.TangentX,
                           float(Weight), uint8(Link), V.Tangent.bFlipTangentY});
        }
        return true;
    }

    void Update(UProceduralMeshComponent* Mesh, const FRow* Body) {
        const FTransform Saddle = Pose(*Body);
        FBone Bone[Links];
        Bone[0] = FBone{FVector::ZeroVector, FQuat::Identity, FVector::OneVector};
        for (int32 K = 1; K < Links; ++K) {
            const FTransform T = Pose(Body[Child(K)-Root]).GetRelativeTransform(Saddle);
            Bone[K] = FBone{T.GetTranslation(), T.GetRotation(), T.GetScale3D()};
        }
        // Interpolate rotations instead of positions to keep volume at
        // flexed knees. Counter stretched bones with inverse-scaled normals.
        for (int32 J = 0; J < Rest.Num(); ++J) {
            const auto& V = Rest[J];
            const auto& A = Bone[Parent(V.Link)];
            const auto& B = Bone[V.Link];
            const double W = V.Weight;
            const FQuat R = W >= 1. ? B.Rotation :
                            W <= 0. ? A.Rotation : FQuat::FastLerp(A.Rotation, B.Rotation, W).GetNormalized();
            const FVector S = FMath::Lerp(A.Scale, B.Scale, W).ComponentMax(FVector(.001));
            Positions[J] = B.Pivot + R.RotateVector(V.Offset * S);
            Normals[J] = R.RotateVector((V.Normal / S).GetSafeNormal());
            Tangents[J] = FProcMeshTangent(R.RotateVector((V.Along * S).GetSafeNormal()), V.Flip);
        }
        Mesh->UpdateMeshSection(0, Positions, Normals, TArray<FVector2D>(), TArray<FColor>(), Tangents);
    }
};

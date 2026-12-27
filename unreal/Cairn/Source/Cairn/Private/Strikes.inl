// The contact mesh in the fourth revision of the coast consists of 28
// four-sided rods. Keep the authored UVs, hot-metal material and single draw.
// Advance them in world space from the combat clock, even when video frames
// are skipped. A stationary clock in inspection mode freezes every fragment.
struct FSteelScatter
{
    static constexpr int32 Count=28;
    static constexpr int32 Stride=10;
    struct FChip {
        FVector Start=FVector::ZeroVector;
        FVector Velocity=FVector::ZeroVector;
        double Birth=-1.,Life=0.,Width=0.,Floor=0.;
        int32 Grade=0;
    };
    FChip Chips[Count];
    TArray<FVector> Vertices,Normals;
    TArray<FProcMeshTangent> Tangents;
    TArray<FColor> Colours;
    TArray<FVector2D> UV0,UV1,HotMetal,UV3;
    UProceduralMeshComponent* Mesh=nullptr;
    double Previous=-1.,Flare=0.,Guard=0.,Echo=0.;
    int32 Region=-1,Cursor=0;
    bool Showing=false,Emitted=false;
    FVector Anchor=FVector::ZeroVector,LastFeet=FVector::ZeroVector;
    enum { Block=1, Hit=2, Perfect=3, Answer=4 };
    bool Attach(UProceduralMeshComponent* Target,const FProcMeshSection& Section)
    {
        if(Mesh || Section.ProcVertexBuffer.Num()!=Count*Stride ||
            Section.ProcIndexBuffer.Num()!=Count*24)return false;
        // A different authoring layout should still get its original effect.
        for(int32 J=0;J<Section.ProcIndexBuffer.Num();++J)
            if(int32(Section.ProcIndexBuffer[J])/Stride!=J/24)return false;
        Mesh=Target;
        Mesh->SetCastShadow(false);
        Vertices.SetNumUninitialized(Count*Stride);
        Normals.SetNumUninitialized(Count*Stride);
        Tangents.SetNumUninitialized(Count*Stride);
        Colours.SetNumUninitialized(Count*Stride);
        for(const auto& V:Section.ProcVertexBuffer){
            UV0.Add(V.UV0);
            UV1.Add(V.UV1);
            HotMetal.Add(V.UV2);
            UV3.Add(V.UV3);
        }
        return true;
    }
    void Throw(int32 Kind,double Time,const FVector& Origin,const FVector& Normal,double Ground)
    {
        // cm / s. Striking the guard sheds few low chips. Catching the
        // incoming weapon throws a brighter transverse fan across the blade.
        const int32 Amount=Kind==Block?8:Kind==Hit?14:Kind==Perfect?23:Count;
        const double Force=Kind==Block?.79:Kind==Hit?1.:Kind==Perfect?1.17:1.23;
        const FVector Across(-Normal.Y,Normal.X,0.);
        FRandomStream Random(1717+Kind*73+FMath::RoundToInt(FMath::Fmod(Time,600.)*240.));
        Anchor=Origin;
        Emitted=true;
        for(int32 J=0;J<Amount;++J){
            FChip& C=Chips[Cursor];
            Cursor=(Cursor+1)%Count;
            double A=Random.FRandRange(-1.32f,1.32f);
            // Deflections skim back across the hilt, clear of the opposing
            // breastplate. A few glancing chips also leave along the edge.
            if(Kind==Perfect||Kind==Block)
                A=(J%2?1.:-1.)*Random.FRandRange(.84f,1.68f);
            if(Kind==Hit&&J%3)A=(J%2?1.:-1.)*Random.FRandRange(.69f,1.51f);
            if(Kind==Answer)A=6.283185307*(double(J)+Random.FRand())/Count;
            const FVector Dir=Normal*FMath::Cos(A)+Across*FMath::Sin(A);
            const double Speed=Force*Random.FRandRange(343.f,809.f);
            C.Grade=Kind;
            C.Start=Origin+Dir*Random.FRandRange(1.f,7.f)+FVector::UpVector*Random.FRandRange(-3.f,3.f);
            const double Lift=J%4==0?Random.FRandRange(222.f,412.f):
                               Random.FRandRange(-397.f,Kind==Answer?268.f:183.f);
            C.Velocity=Dir*Speed+FVector::UpVector*(Force*Lift);
            C.Floor=Ground+1.4;
            C.Width=Random.FRandRange(1.08f,1.72f)*(Kind>=Perfect?1.17:.94);
            C.Birth=Time;
            C.Life=Random.FRandRange(.248f,.512f)*(Kind==Block?.81:1.);
        }
    }
    static FVector Flight(const FChip& C,double Age)
    {
        // Horizontal drag, vertical gravity, one damped ricochet at the
        // local contact plane. Extinguish before a second ground crossing.
        const double Vz=C.Velocity.Z;
        const double Fall=FMath::Max(.0,C.Start.Z-C.Floor);
        const double Land=(Vz+FMath::Sqrt(Vz*Vz+1960.*Fall))/980.;
        const double T=FMath::Min(Age,Land);
        const double After=Age-T;
        FVector P=C.Start+C.Velocity*(T/(1.+.91*T)+After*.29);
        P.Z=After>0.?C.Floor+After*((980.*Land-Vz)*.24-490.*After):C.Start.Z+T*(Vz-490.*T);
        return P;
    }
    bool Shape(int32 J,double Time)
    {
        const FChip& C=Chips[J];
        const double Age=Time-C.Birth;
        const int32 Base=J*Stride;
        if(C.Birth<0.||Age<0.||Age>=C.Life)return false;
        const FVector Head=Flight(C,Age);
        if(Head.Z<C.Floor)return false;
        const double Heat=1.-Age/C.Life;
        const double Shutter=.011+.024*Heat;
        const FVector Tail=Flight(C,FMath::Max(-.009,Age-Shutter));
        const FVector Axis=(Head-Tail).GetSafeNormal();
        FVector Side,Up;
        Axis.FindBestAxisVectors(Side,Up);
        const FVector Radial[5]={Side,Up,-Side,-Up,Side};
        const double Width=C.Width*(.27+.73*Heat);
        const double W=FMath::Min(1.,1.55*Heat);
        const double Cold=C.Grade==Answer?1.:C.Grade==Perfect?.41:.0;
        const double Red=FMath::Lerp(1.,.76,Cold)*W;
        const double Green=FMath::Lerp(.22+.68*Heat,.96,Cold)*W;
        const double Blue=FMath::Lerp(.066+.53*Heat*Heat,1.,Cold)*W;
        for(int32 K=0;K<Stride;++K){
            const bool Leading=K<5;
            const double Tint=Leading?255.:182.;
            // Tempered steel glows through the second material coordinate.
            // Send it explicitly on each update, including the cooling tail.
            HotMetal[Base+K].X=(Leading?85.:14.)*(.03+Heat*Heat)*(.9+.21*C.Grade);
            Vertices[Base+K]=(Leading?Head:Tail)-Anchor+Radial[K%5]*(Leading?Width:Width*.31);
            Normals[Base+K]=Radial[K%5];
            Tangents[Base+K]=FProcMeshTangent(Axis,false);
            Colours[Base+K]=FColor(uint8(Tint*Red),uint8(Tint*Green),uint8(Tint*Blue),255);
        }
        return true;
    }
    void Tick(const FRow* Packet,int32 Outside,int32 Photo)
    {
        if(!Mesh)return;
        const double Now=Packet[521].M[0][0];
        const FVector Feet=Point(Packet[28].M[2]);
        const auto& Flash=Packet[502].M;
        const double Power=FVector(Flash[0][0],Flash[0][1],Flash[0][2]).Size();
        const double Parry=Packet[520].M[1][2];
        const double Reply=Packet[557].M[1][2];
        const bool Reset=Region!=Outside||Previous<0.||Now<Previous||Now-Previous>1.||
                         (Feet-LastFeet).SizeSquared()>460.*460.;
        if(Reset){
            for(auto& C:Chips)C.Birth=-1.;
        }else if(!Photo){
            const bool Strike=Power>Flare+.075;
            const bool Catch=Parry>Guard+.04;
            if(Strike||Catch){
                const auto& H=Packet[167].M;
                const FVector Grip(100.*H[2][3],100.*H[0][3],100.*H[1][3]);
                const FVector Blade=FVector(H[2][1],H[0][1],H[1][1]).GetSafeNormal();
                const FVector Target(100.*Flash[2][3],100.*Flash[0][3],100.*Flash[1][3]);
                const double Yaw=Packet[28].M[1][2];
                const FVector Ahead(FMath::Cos(Yaw),FMath::Sin(Yaw),0.);
                const bool BladeVisible=!Blade.IsNearlyZero()&&(Grip-Feet).SizeSquared()<250.*250.;
                const int32 Kind=Catch?(Parry>.47?Perfect:Block):(Reply>Echo+.08?Answer:Hit);
                FVector Where=Target;
                FVector Push=Ahead;
                if(Catch){
                    Push=-Ahead;
                    Where=BladeVisible?Grip+Blade*36.:Feet+Ahead*55.+FVector::UpVector*137.;
                }else{
                    // Clamp to the front of the cuirass. A long thrust may
                    // reach beyond the drawn blade, especially on a slope.
                    FVector Face=(Target-Feet).GetSafeNormal2D();
                    if(!Face.IsNearlyZero())Push=-Face;
                    if(Kind==Answer && BladeVisible){
                        Where=Grip+Blade*27.;
                    }else if(BladeVisible){
                        const double Reach=FMath::Clamp(FVector::DotProduct(Target-Grip,Blade),26.,144.);
                        Where+=((Grip+Blade*Reach)-Target).GetClampedToMaxSize(23.);
                        Where+=Push*FMath::Min(31.,(Target-Grip).Size()*.68);
                    }
                }
                if((Where-Feet).SizeSquared()<850.*850. && Where.Z>Feet.Z+12.)
                    Throw(Kind,Now,Where,Push,Feet.Z);
            }
        }
        const bool Still=Now==Previous&&Power==Flare&&Parry==Guard&&Reply==Echo;
        Previous=Now;Flare=Power;Guard=Parry;Echo=Reply;Region=Outside;LastFeet=Feet;
        if((Still&&!Reset&&!Emitted)||(!Showing&&!Emitted))return;
        Emitted=false;
        bool Live=false;
        for(int32 J=0;J<Count;++J){
            if(Shape(J,Now)){
                Live=true;
            }else{
                for(int32 I=J*Stride;I<(J+1)*Stride;++I){
                    Vertices[I]=FVector::ZeroVector;
                    Normals[I]=FVector::UpVector;
                    Tangents[I]=FProcMeshTangent(FVector::ForwardVector,false);
                    Colours[I]=FColor::Black;
                }
            }
        }
        if(Live){
            Mesh->SetWorldLocation(Anchor);
            Mesh->UpdateMeshSection(0,Vertices,Normals,UV0,UV1,HotMetal,UV3,Colours,Tangents);
        }
        if(Live!=Showing){Mesh->SetVisibility(Live);Showing=Live;}
    }
};

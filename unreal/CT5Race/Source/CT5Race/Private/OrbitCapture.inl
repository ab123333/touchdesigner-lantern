// Off-line camera pass for the Paper Island transition. Only -WestCapture
// together with -WestOrbitTake selects this path. No input, physics or lap time.
static void PositionOrbitCamera(ACameraActor* Camera,const FWestPilot& Driver,double T)
{
    if(Driver.Race.State().route==2)
    {
        // Western end of the actual Market Street level, looking toward the setting sun.
        double V=FMath::Clamp(T/3.9,0.,1.);
        double U=V*V*(3.-2.*V);
        double X=34.-39.*T+3.*T*T;
        double H=3.4+17.8*FMath::Pow(1.-V,2.4);
        FVector At(X,2.5-3.3*FMath::Sin(UE_PI*U),H);
        FVector Focus(X-41.,-.6,1.96+4.*(1.-U));
        FRotator Rot=(Focus-At).Rotation();
        Rot.Roll=4.8*FMath::Cos(UE_PI*V);
        Camera->SetActorLocationAndRotation(At*100.,Rot);
        Camera->GetCameraComponent()->SetFieldOfView(float(63.-9.*U));
        return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("WestSkyline")))
    {
        // Aerial pass between the tower rows and over the shops on the grid straight.
        double U=FMath::Clamp(T/3.2,0.,1.);
        double X=274.-53.*T;
        FVector At(3200.+X,-235.+26.*FMath::Pow(1.-U,2.),12.+22.*(1.-U));
        FVector Focus(3200.+X-82.,-239.,7.+6.*U);
        FRotator Rot=(Focus-At).Rotation();
        Rot.Roll=-3.8*FMath::Sin(UE_PI*U);
        Camera->SetActorLocationAndRotation(At*100.,Rot);
        Camera->GetCameraComponent()->SetFieldOfView(float(60.-4.*U));
        return;
    }
    const auto& Car=Driver.Car;
    const FVector P(Car.pos.x*100.,Car.pos.y*100.,Car.z*100.);
    auto Ease=[](double V){ V=FMath::Clamp(V,0.,1.);return V*V*(3.-2.*V); };
    // The descent follows the street canyon, staying below the grid gantry.
    double U=FMath::Clamp(T/3.28,0.,1.);
    double V=FMath::Clamp((T-2.3)/4.12,0.,1.);
    double A=Ease(V);
    double E=Ease((T-1.4)/1.88);
    double Tail=Ease((T-4.05)/2.37);
    double Radius=5.38+205.*FMath::Pow(1.-U,2.68)+1.35*Tail+1.8*FMath::Sin(A*UE_PI);
    double Yaw=-.13*E-(UE_PI-.13)*A;
    double Side=FMath::Lerp(4.,-1.6,E)*FMath::Sin(UE_PI*U);
    double Height=.91+39.*FMath::Pow(1.-U,3.06)+1.35*Tail;
    FVector Eye=FVector(Radius*FMath::Cos(Yaw),Radius*FMath::Sin(Yaw)+Side,Height);
    double Horizon=FMath::Pow(1.-U,2.2);
    FVector Aim(-24.*Horizon+1.55*Tail,0.,.76+.06*Tail+3.6*Horizon);
    auto Rot=(Aim-Eye).Rotation();
    Rot.Roll=-4.1*FMath::Sin(U*UE_PI)+1.45*FMath::Sin(UE_PI*A);
    Camera->SetActorLocationAndRotation(P+Eye*100.,Rot);
    Camera->GetCameraComponent()->SetFieldOfView(float(43.+16.*(1.-E)+21.*Tail+10.*FMath::Sin(UE_PI*A)));
}

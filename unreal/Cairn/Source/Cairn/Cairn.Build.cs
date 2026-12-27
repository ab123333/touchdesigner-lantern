using UnrealBuildTool;
public class Cairn : ModuleRules {
    public Cairn(ReadOnlyTargetRules Target) : base(Target) {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        bUseUnity = false;
        PublicDependencyModuleNames.AddRange(new[]{"Core","CoreUObject","Engine","InputCore","RHI","RenderCore","ProceduralMeshComponent","Projects","MeshDescription","MeshConversion","StaticMeshDescription"});
    }
}

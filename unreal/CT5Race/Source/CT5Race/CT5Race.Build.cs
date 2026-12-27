using UnrealBuildTool;
using System.IO;
public class CT5Race : ModuleRules {
 public CT5Race(ReadOnlyTargetRules Target):base(Target) {
  PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
  bUseUnity=false;
  PublicDependencyModuleNames.AddRange(new[]{"Core","CoreUObject","Engine","InputCore","PhysicsCore","ProceduralMeshComponent","Projects","RHI","RenderCore","Slate","SlateCore"});
  if (Target.Platform == UnrealTargetPlatform.Win64) PublicSystemLibraries.AddRange(new[]{"hid.lib","setupapi.lib"});
  RuntimeDependencies.Add("$(PluginDir)/Content/CT5Body/CT5_Black.ct5",StagedFileType.UFS);
  RuntimeDependencies.Add("$(PluginDir)/Content/CT5Body/CREDITS.txt",StagedFileType.UFS);
  RuntimeDependencies.Add("$(PluginDir)/Content/Routes/*.csv",StagedFileType.UFS);
  RuntimeDependencies.Add("$(PluginDir)/Content/Routes/Apex.track",StagedFileType.UFS);
 }
}

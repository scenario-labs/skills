using UnrealBuildTool;

public class AtlasTerrain : ModuleRules
{
	public AtlasTerrain(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivateDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "UnrealEd", "Json", "Landscape", "RenderCore" });
	}
}

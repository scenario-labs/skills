using UnrealBuildTool;

public class AtlasWalkTarget : TargetRules
{
	public AtlasWalkTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
		ExtraModuleNames.Add("AtlasWalk");
	}
}

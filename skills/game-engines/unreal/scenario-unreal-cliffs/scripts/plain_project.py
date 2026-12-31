"""An empty Unreal 5.9 project, content only, to try a rock in before it enters a game.

	python plain_project.py <folder> [<name>] [--overwrite]		(system Python; then unreal/*.py are played in it: the line it prints)

WRITES		<name>.uproject, Config/DefaultEngine.ini (Lumen by ray tracing, virtual shadow maps, Nanite, shader model 6, a luminance range that holds the sun), an empty Content. 60 KB; the first start fills
			some hundred MB of its own cache, and shaders take their minutes once a machine.
REFUSED		a folder that holds a project, or a Config/DefaultEngine.ini: nothing is written there. --overwrite writes both files again, and what they said is lost."""
import json
import os
import sys

ENGINE = """[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Engine/Maps/Templates/OpenWorld
GameDefaultMap=/Engine/Maps/Templates/OpenWorld

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
-D3D12TargetedShaderFormats=PCD3D_SM5
+D3D12TargetedShaderFormats=PCD3D_SM6

[/Script/Engine.RendererSettings]
r.AllowStaticLighting=False
r.GenerateMeshDistanceFields=True
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.RayTracing=True
r.RayTracing.RayTracingProxies.ProjectEnabled=True
r.Lumen.HardwareRayTracing=True
r.Shadow.Virtual.Enable=1
r.Nanite.ProjectEnabled=True
r.AntiAliasingMethod=4
r.Substrate=True
r.SkinCache.CompileShaders=True
r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange=True
r.DefaultFeature.MotionBlur=False

[SystemSettings]
r.EyeAdaptation.CachedLightingPreExposure=8
"""


def main():
	args = [a for a in sys.argv[1:] if a != "--overwrite"]
	if len(args) not in (1, 2) or any(a.startswith("--") for a in args):
		sys.exit(__doc__)
	folder = os.path.abspath(args[0]).replace("\\", "/")
	name = args[1] if len(args) > 1 else "RockTrial"
	there = [f for f in (os.listdir(folder) if os.path.isdir(folder) else []) if f.lower().endswith(".uproject")] + [f for f in ("Config/DefaultEngine.ini",) if os.path.exists(folder + "/" + f)]
	if there and "--overwrite" not in sys.argv:
		sys.exit("REFUSED: %s holds %s, and nothing was written: name an empty folder, or say --overwrite" % (folder, " and ".join(there)))
	for part in ("Config", "Content"):
		os.makedirs(folder + "/" + part, exist_ok=True)
	with open("%s/%s.uproject" % (folder, name), "w", encoding="utf-8", newline="\n") as f:
		json.dump({"FileVersion": 3, "EngineAssociation": "5.9", "Category": "", "Description": "", "Plugins": [{"Name": n, "Enabled": True} for n in ("PythonScriptPlugin", "EditorScriptingUtilities")]}, f, indent="\t")
	with open(folder + "/Config/DefaultEngine.ini", "w", encoding="utf-8", newline="\n") as f:
		f.write(ENGINE)
	print('<engine>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe "%s/%s.uproject" -ExecutePythonScript="<script.py> <words>" -RenderOffscreen -unattended -nosplash -nosound -stdout' % (folder, name))


if __name__ == "__main__":
	main()

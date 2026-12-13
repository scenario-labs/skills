---
name: scenario-unreal-terrain
description: "Use when importing two adjacent atlas regions into Unreal Engine 5.8 as walkable Landscapes, checking the crossing for gaps or blocked movement, blending a coast into a snowy upland, adding local rocks and trees, or updating relief and surface details independently."
license: MIT
---

# Unreal terrain

Build a small walking test from two regional exports. Start with a new project and the supplied
material. Check the saved level, then inspect the crossing in play before adding your own assets.
This example targets Windows, Unreal Engine 5.8.4 with its C++ build tools, and Python 3.13.

Use `scenario-unreal-cartography` for the map and its layer exports. Both skills install locally.
Use the local install option below for expert tools because `skill_get` cannot fetch them.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Quick reference

- The [converter](scripts/prepare/) checks each layer against its manifest. It takes the western
  export first, the eastern export second and a dedicated output folder last.
- The [editor kit](scripts/editor/) includes a new C++ project, a first-person character and the
  `AtlasTerrain` editor plugin. The [project creator](scripts/editor/create_project.py) refuses to
  replace an existing folder.
- The commandlet owns the generated actors in `/Game/AtlasDemo/World`. Keep your own work outside
  the generated map. Run the import with the project closed. Run `-Verify` in a fresh process.
- Keep the two region IDs and the same project when revising an export. Supply the complete pair on
  every pass, including the tile that did not change.

## Walk from Fern Coast to Frost Shelf

In PowerShell, start in this skill's directory with a Python 3.13 virtual environment active. Point
`$ue` at the engine installation containing `Engine`. Use a short, writable folder outside the
installed skills. Choose a new path for the first run.

```powershell
$ue = 'C:\Program Files\Epic Games\UE_5.8'
$work = 'C:\AtlasTrial'
$atlas = (Resolve-Path '..\scenario-unreal-cartography\scripts\atlas').Path
$map = "$work\Map"
$project = "$work\Walk\AtlasWalk.uproject"
$spec = "$work\Terrain\world.json"

python -m pip install -r "$atlas\requirements.txt"
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
python "$atlas\starter.py" $map
if ($LASTEXITCODE) { throw 'Map generation failed' }
python scripts/prepare/prepare.py "$map\layers\terrace_coast" "$map\layers\back_country" "$work\Terrain"
if ($LASTEXITCODE) { throw 'Conversion failed' }
python scripts/editor/create_project.py "$work\Walk"
if ($LASTEXITCODE) { throw 'Project creation failed' }
```

Stop on any error. Inspect `Map\world\sample_en.jpg`. The crossing goes east from the coast to the
plateau. The starter needs no settlement, external assets or online service.

Build the editor target. Import once, then reopen the saved map to check collision.

```powershell
& "$ue\Engine\Build\BatchFiles\Build.bat" AtlasWalkEditor Win64 Development "-Project=$project" -WaitMutex
if ($LASTEXITCODE) { throw 'Editor build failed' }
$cmd = "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$flags = @($project, '-run=AtlasTerrain', "-Spec=$spec", '-unattended', '-NoSound', '-nosplash', '-nop4', '-NullRHI')
& $cmd @flags
if ($LASTEXITCODE) { throw 'Import failed' }
& $cmd @flags -Verify
if ($LASTEXITCODE) { throw 'Saved crossing failed verification' }
```

Read the capsule count and worst height error in the project log. The check traces the ground at the
start, along the pass and between successive samples. It checks clearance for a character capsule. A
headless run cannot show a material seam or prove the controls work.

Open `AtlasWalk.uproject` in the editor and press Play. Look east along the trail. Move with `WASD`,
`ZQSD` or the arrow keys, look with the mouse and jump with Space. Inspect the ground on both sides
of the crossing. Look for an abrupt color change, a step, a hole or a blocked path. The sea is a
visual plane. Only the terrain provides collision in this example.

The starter places the crossing on a broad shelf at 44 m. A clear path here tests movement. Check
the view from the start as well as the whole map. Measure how far the player travels before the next
change in elevation and how close the nearest trees and rocks stand. A low regional percentage of
flat ground can still leave this particular view empty. For a different approach, edit the relief
and woods in the map inputs, then export again. The simple ground colors and optional scatter only
show where the biomes meet.

### Change one summit

Close the test project. Copy `$atlas\starter.json` to `$work\brief.json` and change only
`back_country.summit_m` from 92 to 88. Leave the two IDs and the crossing in place.

```powershell
python "$atlas\starter.py" $map --brief "$work\brief.json" --update
if ($LASTEXITCODE) { throw 'Map generation failed' }
python scripts/prepare/prepare.py "$map\layers\terrace_coast" "$map\layers\back_country" "$work\Terrain"
if ($LASTEXITCODE) { throw 'Conversion failed' }
& $cmd @flags
if ($LASTEXITCODE) { throw 'Import failed' }
& $cmd @flags -Verify
if ($LASTEXITCODE) { throw 'Saved crossing verification failed' }
```

Compare the two R16 files with their previous hashes. Only the eastern height field should change.
Check the import log for reuse of the western Landscape. Repeat the import with the same files.
Expect two `Reused` entries with the same Landscape IDs and `No changes, skipped map save`. A change
to a shared border can legitimately affect both tiles. The converter recomputes both grids but
writes only changed files. Unreal tracks geometry, surface and decoration separately.

To try a surface edit, copy `world.json` to `palette.json` beside it. Change `secondary_color` on
both tiles to the same RGB value. Replace the `-Spec` argument with the path to the copy and repeat
the import and verification. Expect `Updated surface` with the original Landscape IDs. Restore the
original specification for the next import. The converter checks its previous output and refuses to
overwrite a modified set.

### Add local decoration

Use existing assets in the test project with their dependencies. Give the
[converter](scripts/prepare/prepare.py) an extra `--bindings "$work\bindings.json"`. Use your own
package paths in place of these examples. Each side and role is optional.

```json
{
  "west": { "rock": "/Game/Examples/CoastRock", "tree": "/Game/Examples/Pine" },
  "east": { "rock": "/Game/Examples/Slate", "tree": "/Game/Examples/SnowPine" }
}
```

Use static meshes for rocks and skeletal meshes for trees. Check that the project can load each mesh
and its materials, skeleton and required plugins first. The converter samples dry, gentle ground
away from trails. Tree positions also require vegetation. Import and verify again. Compare the same
landmarks and confirm the extra actors did not replace the terrain.

## Common mistakes

- Use two exports from the same world, grid and sea level. The example expects a western owner and
  one shared land passage running west to east. It does not assemble arbitrary regions.
- Each tile edge must have between 64 and 2017 vertices after padding. The converter fits the
  eastern ground to dry western contacts and fades out the correction inland. Inspect steep
  coastlines separately. Verification covers the crossing only.
- Keep the raw files beside `world.json`. Atlas samples are cell centers in meters. Unreal vertices
  use centimeters, X east and Y south. Each tile has 63 quads per component edge and one extra
  vertex. The shared column belongs to both meshes.
- Read R16 as little-endian unsigned values. A value of 32768 is zero elevation and one step is 2
  cm. Never import an atlas height PNG directly as this vertex grid.
- Keep the same linear `color` and `secondary_color` on both tiles. The 8-bit `Biome` mask follows
  land ownership and snow across the tile cut. `Rock` and `Trail` mark surface details. A different
  palette per tile introduces a visible line even when heights match.

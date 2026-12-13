# Standalone map example

From the installed skill directory run `python scripts/atlas/init.py ../frozen-trial`. Change to
`../frozen-trial` before running the commands below. This workspace has a private copy of the runner
and a two-region sample with settlements. Keep it separate from the starter without towns. The
initializer refuses an existing path.

## Requirements

Use Python 3.13 with NumPy 2.3.3, SciPy 1.16.1 and Pillow 11.3.0. In a clean environment install the
pins with `python -m pip install -r requirements.txt`. No editor, cloud service or account is
required. The painter uses the host's Georgia faces, then DejaVu Serif, Arial or Pillow's default.
To compare exact JPEG bytes, keep fonts, libraries and platform the same. Check the supplied freeze
before using a new platform. A failed terrain sum is a reason to investigate numerical differences,
never to silently replace the freeze.

## First run

The seed workspace contains only inputs. The first map is frozen, the second is editable. Both are
drawn from their geometry, with English lettering by default. Always pass the two directory options
before the command. Each run uses its own temporary directory for the layer check. Run one change at
a time in a workspace.

```text
python Tools/world/atlas.py --maps world --kept kept check
python Tools/world/atlas.py --maps world --kept kept change --sheet
python Tools/world/atlas.py --maps world --kept kept stale
python Tools/world/atlas.py --maps world --kept kept export --map terrace_coast --cell 4 --to layers
python Tools/world/atlas.py --maps world --kept kept export --map back_country --cell 4 --to layers
```

Read both region sheets against the check before using `--sheet` to acknowledge that review. Look in
`world/` for the three English pictures. Each layer directory has a manifest with the frame, scale,
north-to-south rows, input signatures, file hashes and known omissions. The map check covers the
frozen coast and the two-region layout. A missing ford recipe is reported as skipped. This map-only
sample cannot certify a terrain crossing.

## Add a language

The sample already has French translations. To use them, set `"languages": ["en", "fr"]` in
`world/atlas.json` after the first run. Run `stale` to see which pictures are missing. Run
`change --cached-pictures` with the same directory options to add the three `_fr.jpg` files from the
saved ground. Compare the three `_en.jpg` hashes before and after. Use `change` without the cache
option if a base is missing. Removing a language from the list stops future updates to its files.
Keep old pictures separate from the current delivery.

## Reproduce an edit

In the editable example alone, save the original bytes of `world/back_country/names.json`. Change
`Shelf Town` to `Shelf Market` in the English label. Run `stale` and expect the region to be out of
date. Run `change --map back_country --sheet` with the same options after reviewing the unchanged
geography. The English region image changes. The frozen coast and the two regions' terrain layers
stay identical. Restore the file byte for byte and repeat. The three original pictures return, and
another `change` has nothing to do. Never edit the freeze to silence a failed check.

## Transfer a continuous land border

The ordinary check compares nearby cell centers on opposite sides, so it includes the natural grade
between them. Measure common vertices separately. For a land border where the earlier region owns
the ground, ask for a new receiver patch. Choose the taper width from the design. This trial uses
the 40 m slope window.

```text
python Tools/world/atlas.py --maps world seam --map back_country --against terrace_coast --cell 4 --strip-m 40 --to join.json
```

The two maps must declare a land connection. A declared rock face or sea arm, an overlap, a frozen
receiver or moving a town or water surface at the edge prevents transfer. Verify the freeze before
any correction. Sample both fields on the receiver's frame and spacing. A shared node ends a full
common cell edge. A corner touch alone makes no connection. On each side project incident cell
centers to the node, averaging the projections. Per axis use the smaller of two successive slopes
that agree in sign, zero at a reversal or if the second slope is absent. This keeps a single cliff
step from digging a trench.

At every shared node pin the editable side to the owner. Taper the displacement on connected
receiver vertices inside the strip by averaging its four axial neighbors to equilibrium, holding
zero at and beyond the strip limit, at towns and at water. Only edges of receiver cells carry this
correction. The map supplies the heights. The solver interpolates the **difference**.

The new JSON is an optional vertex transfer, separate from the center-sampled raster. Each
`boundary` and `interior` row holds east, north, target height and original receiver height in
meters. Use `atlas_seams.trace` to sample the receiver's owned corners on that lattice, then
`atlas_seams.apply` on the resulting dictionary keyed by (east, north). A changed source requires a
fresh transfer. Missing or inconsistent receiver values fail. Neither map input is edited and an
existing destination is refused.

The example's 131 common nodes match after transfer. A short scarp remains beside the join, well
away from its crossing. Recheck slopes and reachable exits at the final terrain spacing. The map
transfer alone cannot certify them.

## What remains with the receiving project

Keep the map data and the renderer separate from the game. Map-specific authoring may use the
included rules. Supplying a building library, binding roads to that library's plan, testing a ford
against a terrain recipe, fitting the final grid and importing the layers all need the receiving
project's adapter. The game-map command is outside this example. No playable level, fonts, assets,
credentials or engine settings are bundled.

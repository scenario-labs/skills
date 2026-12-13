---
name: scenario-unreal-cartography
description: "Use when designing or revising an authored Unreal Engine open world from a regional brief, diagnosing terrain, river, road or border defects, adding a region beside a frozen neighbor, or preparing multilingual maps and terrain layers for Unreal."
license: MIT
---

# Unreal cartography

Use a shared set of region files to produce both the map a player reads and the layers an Unreal
project consumes. Keep the terrain, water, routes, places and names in world coordinates. Change a
rule or an input once and rebuild only the outputs that depend on it.

This skill provides a method, checks, data formats and a worked example. It includes no Python
runner or Unreal importer. Use an existing project adapter if available. Otherwise start with the
paper review below, record the missing tools and agree on the scope before implementing them. The
method assumes a known, authored world. Generating new worlds at runtime is outside its scope.

## Start with the two-region example

1. Open the [world map](assets/sample/world/sample_en.jpg) and read the
   [Terrace Coast](assets/sample/world/terrace_coast.md) and
   [Back Country](assets/sample/world/back_country.md) sheets. Trace the player's route through Back
   Pass. Which side owns the ground at the boundary? Where can the player climb onto the terrace?
2. Compare the [one-region brief](assets/sample/brief_one_region.json) with the
   [expanded brief](assets/sample/world/sample/brief.json). The coast is frozen. Treat its
   [recorded inputs and terrain](assets/sample/world/terrace_coast/frozen.json) as invariants while
   reviewing the new region. Confirm that the connection exists on both sides.
3. Read the [coast manifest](assets/sample/layers/terrace_coast/manifest.json). Locate the frame,
   north row, sample spacing, height encoding and omissions before interpreting a raster. Trace one
   place from its ID to the export and its label. An image is a view of those data.
4. Predict the effect of renaming Shelf Town in English. Its English label should change while the
   French labels, frozen coast and terrain layers stay identical. Compare with the
   [reversible edit](references/standalone.md#reproduce-an-edit). The commands in that reference
   require a separate implementation. Without it, report the prediction as untested.

The [sample folder](assets/sample/) includes inputs and selected outputs from an earlier renderer.
Check file hashes against the included manifest. For a new renderer establish a separate baseline
with pinned libraries, fonts and settings. Keep the old freeze intact.

## Design or change a region

Agree on the coordinate frame, region order, travel constraints, biomes, sizes, level ranges,
required sites and languages. Record missing decisions and assumptions in the
[brief](references/brief.md). Keep game-specific spacing and progression rules with the project.

1. **Lay out the borders.** Name what each side touches, which region owns each shared edge, what
   blocks travel and where a path can cross. A land connection needs a continuous stretch of shared
   ground. A single corner cannot carry a route.
2. **Build the relief.** Give the region a geological history. Use it to choose the heights, breaks
   in slope and climbable approaches. Measure heights in meters above sea level. Keep the same
   numbers in the relief model, pictures and export. Start with a coarse preview of one region at 2
   or 4 meters per pixel.
3. **Follow the water.** Trace every river from a plausible source to an outlet. Verify bank
   heights, lake rims and ford approaches on the final grid. A valid centerline can still leave the
   banks under water.
4. **Walk the routes.** Check grades, crossings and clearance from the player's perspective. Match
   the town entrance to its approach. Give each place a stable ID, footprint and owner. Keep the
   reason for its location on the regional sheet.
5. **Validate and publish.** Run the project's map update command. Regenerate stale pictures, labels
   and layers. Recheck all frozen neighbors and repeat the update to confirm that no work remains.
   Fix failures in the rule or generator responsible. Preserve thresholds and retain the failing
   case for regression checks.

Use the [field guide](references/field-guide.md) for the full sequence, example operations, observed
costs and common mistakes. The [process](references/process.md) lists inputs and checks per step.
The measurements describe one implementation. Adapt design assumptions to the target world.

## Review and hand off

- Compare frozen files byte for byte and verify their terrain independently. At a continuous land
  seam compare common vertices. Adjacent cell centers naturally differ on a slope.
- Inspect the picture without a legend. Ask a reader to point to the higher plateau and trace a way
  up. A passing numerical score cannot establish that the route is legible.
- Deliver the brief, regional data, a sheet explaining relief and placement, maps in each requested
  language, the layer manifest and a list of failed or untested checks. State which outputs changed
  and which were reused.
- Give the engine team the frame, units, row order, sample spacing, stable IDs and omitted layers.
  Verify import and player movement separately. A checked export alone proves neither.

## References

| Decision                            | Read                                                                                                                                                                                                                                                                                        |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check a crossing or bank            | [Ford W11](references/rules-water.md#ford-approaches), [bank W12](references/rules-water.md#ordinary-bank-contact), [lake W13](references/rules-water.md#lake-rim-support), [early screen W14](references/rules-water.md#screen-before-generation), [test inputs](assets/sample/water.json) |
| Route through a place               | [Town and bridge P1](references/rules-places.md#town-access-and-bridges), [exclusions P6](references/rules-places.md#exclusion-zones), [trail P10](references/rules-places.md#trail-grades-and-clearance), [cave P13](references/caves.md)                                                  |
| Move a site or change shared relief | [Ownership, habitat and footprints](references/rules-places.md#site-ownership-and-footprints), [shared previews, repairs, slopes and scree](references/checks.md#checking-a-feature-across-tiles)                                                                                           |
| Assign a PCG seed                   | [Mixed terrain](references/layers.md#mixed-ground-on-one-terrain-tile), [wood P12](references/rules-places.md#woods), [tree candidates](references/layers.md#from-a-named-wood-to-tree-candidates-p12)                                                                                      |
| Respond to a playtest               | [Stone spacing and support](references/layers.md#scattered-stones-and-slab-support), [fog and cloud banks](references/layers.md#mapped-fog-and-cloud-banks), [snow depth and feet](references/layers.md#snow-depth-and-foot-contact)                                                        |
| Change a name                       | [Language rules](references/pictures.md#names-signs-and-languages), [reversible example](references/standalone.md#reproduce-an-edit)                                                                                                                                                        |
| Test a land seam                    | [Ownership](references/rules-water.md#coast-and-borders), [vertex transfer](references/standalone.md#transfer-a-continuous-land-border)                                                                                                                                                     |
| Try a neutral world                 | [Inputs and earlier outputs](assets/sample/), [first run in the optional workspace](references/standalone.md#first-run)                                                                                                                                                                     |

For the underlying specifications, consult the [terrain model](references/model.md),
[relief rules](references/rules.md), [water rules](references/rules-water.md),
[place rules](references/rules-places.md), [rule index](references/rules-water-places.md),
[checks](references/checks.md), [layer formats](references/layers.md),
[map rendering](references/pictures.md) and [growth and freezing](references/growing.md). The
[open fault example](assets/sample/open_fault.json) illustrates two surface entrances.

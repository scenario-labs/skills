# In Unreal Engine 5.9

E, O, S, K, C: as in the [entry page](../SKILL.md); S here is the engine's own source, 5.9.0. Read
it again on another version.

## What the Water plugin gives, and what not

| Body                   | Gives                                                                                                         | Does not                                                                                                                                                                                                                       |
| ---------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Ocean, lake, river** | One grid of tiles (`WaterMeshComponent`), buoyancy and queries, one material by `Absorption` and `Scattering` | A tile stands at one height: the river's slope is put back by the _material_, from the water info texture (`WaterBodyData`, `WaterHeightMappingVS`). A material of your own that does not call these is a stair of flat plates |
| `WaterBodyCustom`      | A static mesh in the plugin's material, with queries                                                          | It is not in the water info, casts no shadow                                                                                                                                                                                   |
| The `Wetness` function | Darkens by height over a body                                                                                 | Knows nothing of a fall                                                                                                                                                                                                        |
| `WaterAdvanced`        | A flow round things                                                                                           | Experimental; one square picture round the whole river (63 MB for a winding kilometer)                                                                                                                                         |

So, as it was built (E):

| Water             | Worn by                                                                                                                                                                                                                                   |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Sea, lakes, pools | The plugin's bodies, colors by instance: `Absorption = travel_cm, 1`; `Scattering = 1000 / scatter_cm, 1` (S, its material's graph)                                                                                                       |
| Rivers            | **Our own ribbon**, Single Layer Water, reading the solved flow. The plugin's river stays, unseen, for buoyancy: it answers with the line's level, off by the rise at a stone                                                             |
| Falls, steps      | Meshes ([falls](falls.md), [low steps](low-steps.md))                                                                                                                                                                                     |
| Lava, tar         | Our ribbon and curtain, opaque. No plugin body: buoyancy does not know it                                                                                                                                                                 |
| Ice, crust, steam | Opaque Nanite meshes; **bare ice** a thin translucent mesh, not Nanite, no shadow; steam one marched box ([ice](ice.md), [warm springs](warm-springs.md)). A sheet in Single Layer Water holds on a bench, and hides the water's own skin |

A water material must be flagged for water, and a river's bodies have `affects_landscape` **off**:
the ground is cut by its own data.

## Single Layer Water, its limits

- Its node `SingleLayerWaterMaterial` must be in the graph **before** anything compiles, or the log
  fills with an error that is gone once the graph is finished. Read the state at the end, not the
  log.
- **What is seen through is moved by the slope alone**, not by the depth. Give refraction as depth
  over distance.
- One layer: a fall in front of a pool in front of a bed is sorted by hand. The surface takes each
  lamp with a shadow map only; **its body takes sun and sky alone**.
- `r.Water.SingleLayer.Refraction.DepthCulling` is off by default: a saving on a deep sea, to be
  proven by a before and an after (not done).
- Not in Nanite. Pieces of 64 m or so.

**The plugin's material is not edited: it is copied, with one node put before its end.** Its last
node is the one that feeds no other. So the horizon hold, the lean of far waves and a river's change
into the sea were added ([sea](sea-and-shore.md)). When the parent changes, the copy is older than
it: make it again.

## Substrate, for ice

With the project setting `ProjectGBufferFormat=0` a slab falls back to the older shading models:
light that goes through, or a clear coat, never both, and the mean free path a pixel is not carried
(S). Light through was taken; the two were never seen side by side.

## Movement that is true

**A picture that slides on a still mesh has no motion vector.** At 28 m/s the temporal filter
averaged a fall to a veil (E). So **the mesh rides the water**:

1. V holds the seconds since the lip; each point carries its speed (UV4 to UV6).
2. The material moves the point along its speed for 0.25 s, then sets it back where another stood,
   and slides the picture by as much.
3. `PreviousFrameSwitch` says where it was; the instant of setting back counts as no movement.

A cover given by the engine's dither stays as a screen of dots on fast water: use translucency with
a depth. **A clock of 256 s, every period a power of two**: nothing jumps when it comes round.

## Order of drawing

1. Opaque: rock, bed, ice.
2. Single Layer Water: river, pool, sea, the clear tongue.
3. Translucent, by sort priority: bare ice before the steam that hangs over it; the three sheets,
   then the cloud, always after the drops.
4. The wet decal, as a decal: 0.02 to 0.03 ms close to it. A decal's camera-relative position reads
   a mesh's data it has not: use the world's.

Off: `visible_in_ray_tracing` for every masked or translucent sheet (rays see whole cards); shadows
from drops, cloud and foam. A box wound the wrong way is lit from inside.

## The laying

1. **Read again what stands**: heights, rock as cut, piers as built. The flow is solved on _that_
   ground; a laying that finds another ground is refused, or the brook lies in the wrong bed.
2. Remove what you laid before, **by tag**, with the actors of a partitioned map loaded first:
   unloaded, they were not found and a second water lay on the first (E). The tag is on what the
   laying made, and on nothing else. Keep a record of each actor as laid (place, mesh, material):
   one that no longer matches it was changed by hand. Name it and ask before it goes; unattended,
   stop there and say which. A sheet has no body, said by its profile: scenario-unreal-environment,
   `references/order.md`, "What has no body".
3. Falls first, then rivers, stones, white, springs, wet; clearing once.
4. The plugin's bodies, their waves off on lakes, their colors.
5. Look at each point: one water.
6. A rendering editor: with rendering unavailable, the plugin builds no mesh for a body and says
   nothing.

**Key each part on what it read.** One character changed in code that all rivers share makes every
map due: a new behavior enters by a word in the place's file, so that a place without the word keeps
its key.

## The sheet nobody sees, and that is drawn

The plugin's grid covers its whole zone, **the land too**. Where the water info holds no water, the
sheet is set 2.56 m under the _ground_ (`WaterDataFunctions.ush`, `DecodeWaterInfoZHeight`). So
under a hill the sea climbs with the hill, and at any place hollowed deeper than that (a cave's
mouth, a crypt, a door dug in a slope) it stands across the way, nearly upright. It has no color. It
writes its depth.

- **Known in a minute, walking**: all that is seen through it blurs more and more as the eye comes
  near, the walker too, and is sharp the instant the eye is through; from both sides. Water and mist
  behind it are missing. The lens blurs by the false depth, and the upscaler drags by it. A still
  picture with no lens shows nothing.
- **Proved in one run**: `r.Water.WaterMesh.Enabled 0` at that spot, then the ocean hidden. Measured
  at one mouth, eye 0.9 m from the sheet: detail (the mean step between neighbor pixels) 3.4 with
  it, 9.3 without (E).
- **Mended in the sea's material**, once for every opening to come: before its end,
  `WorldPositionOffset.z` is held at 0 or less wherever `WaterBodyData`'s Terrain Z Height is above
  the sea's level. The sheet then lies flat under the land. The strand and its foam are not touched:
  there the sheet was already lower. A river or a lake keeps its own rise: the word is a dial, at 1
  on the sea alone.
- **What it does not cover**: a room _below_ the sea's level still meets the flat sheet. It needs an
  exclusion of its own (not tried).
- **Refuse** a sea whose material lacks that dial at 1.

## What fails in silence, and the refusal that catches it

| Fails                                                    | One sees                          | Refuse unless                                                   |
| -------------------------------------------------------- | --------------------------------- | --------------------------------------------------------------- |
| A body with no mesh in the water info                    | A dry sea, no error               | Each body in the zone has its primary mesh                      |
| A lake's outline turned the wrong way                    | No water at all                   | Its area is positive                                            |
| A lake with the default waves                            | It heaves over its rim            | Its wave source is none                                         |
| A material missing, without shader, or hidden            | A gray or absent sheet            | Each is asked for its state after laying                        |
| A material that compiles for the screen and not for rays | Right in view, black in a mirror  | `get_statistics` is called on each: it raises, the log does not |
| `cond ? a : b` on a vector in custom code                | The same                          | `select`                                                        |
| An instance older than its parents                       | Yesterday's sea                   | Dates compared, or made with them                               |
| Bodies laid over bodies                                  | A shimmer, double white           | A count by tag, before and after                                |
| Laying while the solver writes                           | Half a river                      | One lock for both; written aside, then changed over             |
| A pier whose river or level is not this one's            | A bridge the water ignores        | Each pier read, or named as left out                            |
| An atlas that reads its neighbor                         | A line across the river each 64 m | A rim round each picture                                        |

These refusals read states. **None of them looks at a picture**: one picture from the bank, after
each laying, is still opened.

## In a cooked game

Check the sea, one lake, one river and one fall once in the packaged game: an assembled map makes an
ocean of its own and may lose its mesh while each region's is right (E).

# Mist and relief

## Why mist lies where it does

On a clear calm night the ground loses its heat, and the air on it cools, grows heavy and runs
downhill like water. It gathers in the low places, cools to the point where its water comes out as
drops, and lies there with a nearly level top. The sun warms the ground and it goes, from its edges
in. So a mist has four causes: damp, calm, cold and a hollow. Wind, a slope or a dry day takes one
of them away.

A marsh is its own hollow. A cloud on a mountain is another thing: wind pushes damp air up the
slope, and it lasts all day.

## Read the hollows

`python hollows.py height.png ... --out ground.json`, for each square of land, after each change of
the relief.

| It writes        | How it is read                                                       | Why                                                            |
| ---------------- | -------------------------------------------------------------------- | -------------------------------------------------------------- |
| `level_m`        | The lowest 8% of the ground within 240 m, softened over 40 m         | Not the lowest point: one ditch would be the floor of a valley |
| `pool`, 0 to 1   | High ground minus low ground there: nothing under 6 m, whole at 24 m | Flat land has nowhere for cold air to gather                   |
| `ground_m`       | The ground softened over 25 m                                        | Near air starts from it                                        |
| `crowns`, 0 to 1 | The mask of the wood, softened over 25 m                             | Damp air stays under a closed wood                             |

A square of 1 km2 is about 7 KB, one sample every 63 m, and is read straight between samples in the
game. **Neighbors must agree along their edge**: give each picture 420 m of the land beside it
(`--margin 420`), or the mist steps at every border. An edge reads the 240 m of the floor, then 160
m more for its softening; the script refuses less.

**In a land laid square by square, the making of these files is a step of the laying, never a
command to remember.** All four numbers read the ground or the wood of the neighbors, so:

1. Generate every ground of the batch first, then make the files. Made before its neighbor's ground,
   a square guesses that side: up to 21 m of level were measured.
2. Make again the file of each standing square beside a new one.
3. Key the step on the nine grounds, the square's and those round it, and on the script and its
   rule: when one moves, the file is due. `--overwrite` is for that step; without it a file that
   stands is refused.

**A square with no ground file has no mist and no near air, and nothing says so.** Left to memory,
five squares of sixteen had none. Count the files against the squares after each laying, and make
the game log what it lacks.

## Give it numbers

| Word     | Choose by                                                               | Seen                                                                        |
| -------- | ----------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| `per_m`  | How far one sees inside. 4% of contrast is left at 3.2 / `per_m` meters | 0.025 in hollows, 0.022 in a marsh, 0.012 on a cloudy pass, 0.006 in a wood |
| `half_m` | 5 m or more. 4 in a marsh so that a tower clears it, 14 in a cloud      | Under 5 it begins to be a sheet                                             |
| `over_m` | Where the thick part ends over the floor                                | 0.5 to 1.5 m; 25 on a pass                                                  |

**It must thin slowly.** A mist that halved every 1.5 m with its top at the eye drew a ruled line
across the whole picture: every level plane near the eye's height falls on the horizon. Real mist
has a soft top for the same reason a player needs one.

**When it stands.** The strength follows the humidity of the hour: none under 68%, whole over 88%.
With ordinary damp it is there before sunrise and gone by mid-morning, and no file says an hour.
`all_day` keeps it. A drier region (`damp` 0.2) never has any: do not force it.

## In the engine

The mist is the **second layer of the height fog**: its own density, falloff and height, set on
`level_m` where the eye stands. The near air is the first layer. Because floor and share glide with
the ground file, one walks down into a mist and out of the next. Seen at dawn, climbing every 8 m to
32 m: the mean of the picture went 165, 140, 127, 122, 120, each step smaller than the last. A
steady walk was not filmed.

It is one mist around one eye. A valley far below, seen from a crest, has the floor of the eye's own
hollow, not its own: from 2 km that was enough for hills as islands. Where a far bank must stand on
its own ground, lay a field.

## Fields laid on the ground: banks and summit clouds

For a bank with holes, or a cloud that clings to one summit: a box with a **volume material**, one a
square, that reads a picture of its ground. Seen in the game; the script that made the pictures is
that project's own, and this is what it does.

- **One texture of four 8-bit channels, linear, bilinear, clamped**: the floor's height in
  centimeters on two channels (high byte, low byte: filtering stays exact across them), a share for
  summits, a share for the low mist. First and last samples stand on the square's edges, shared with
  the neighbors.
- **The material** works out height over the floor, then density per meter: whole to 0.4 of the
  bank's height, gone at its top. Multiply by a slow noise moved by the wind, in world space so that
  squares join.
- **Summit cloud**: where ground passes a height, fading over 150 m around it; 30 m thick, eased in
  over a quarter of its thickness at top and floor. Keep it over every height people look out from:
  at 150 to 180 m it was a flat brown sheet across each crest's view, at 205 to 235 m it was a
  cloud.
- **Nothing thinner than a slice of the fog's grid.** A sheet of 30 cm was drawn as long smears and
  a bright line at the ankle. Chest height, with lumps and holes, is the least.
- Its light: [mist light](mist-light.md), last part. It must be hidden from the sky's capture.

`LocalFogVolume` is the engine's ready-made bank. Outside the volumetric grid
(`r.LocalFogVolume.RenderIntoVolumetricFog=0`), as used here, it is a far white and shows no beam.
Inside, it is drawn only where the grid is, and one thinner than a cell is lost: computed, not seen.

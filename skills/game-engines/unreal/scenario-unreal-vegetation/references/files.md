# The files that carry a ground

Data says the place; one method answers it. This page gives the words. They are one project's, and
they work: keep them or map them to yours, but keep **one place for each fact**.

## What comes in

**A patch of the map**, one line of `patches.json`, from who draws the map. A field left out is not
known: say what you took. Every file says its `axes`. Here a point is `[east, north]`, in meters;
the rock's and the water's files say `[north, east, up]`: turn them once, on reading.

```json
{
  "id": "west_wood",
  "outline": [
    [0, 0],
    [90, 0],
    [90, 70]
  ],
  "soil": "clay",
  "depth": "deep",
  "sour": 0.2,
  "damp": 0.6,
  "salt": 0,
  "light": "shade",
  "wind": "sheltered",
  "height_m": 42,
  "history": "left",
  "years": 120,
  "next_to": ["meadow"],
  "passage_m": 90
}
```

`history` is one of cut, grazed, sown, burned, left. It decides as much as the rock.

**Also read**: the walls' feet and heads, and the ledges that can hold a root (`seats.json` of
scenario-unreal-cliffs); the wet lines (`wet.json`: level, still or running, bank, damp by distance,
spray, flood height); ways, yards, doors, eaves, roofs, years, heaps
([built ground](built-ground.md)). And, from the map's side, once for everybody, **the ground a
spring warms**, by cell: `warm_w_m2`, the watts a square meter it gives, and `bare`, 0 to 1, the
share of the falling snow they melt. No snow lies where `bare` is 1, moss is green there, and the
white starts again on a thick edge ([weather](weather.md)).

**Every tree that stands** is a line of `standing.json`, written when the trees are laid, those of
scenario-unreal-fantasy-trees among them, and read by the ground, the air (its crowns) and the
ruins:

```json
{ "id": "great_oak", "of": "oak", "at": [-60.5, 111.0], "crown_m": 13, "years": 300 }
```

`at` is the trunk's middle as laid, `crown_m` the crown from side to side, `roots_m` how far from it
a great foot shows, when it does. A trunk that was drawn and then taken away for a wall or a way is
not in it.

## A soil = a form, a palette, a few numbers

Nothing is painted twice. **A form** is a shape true of any rock. For example round pebbles, worn
gravel, cobbles, level sand, soft mud, chips in earth, trodden rock, angular scree, short sward. **A
palette** is the one place where a rock's color is said. **A soil** joins them:

```json
{
  "id": "earth_worn",
  "form": "earth_trodden",
  "grain_mm": [0.2, 3, 30],
  "relief_cm": 2,
  "holds_deg": 38,
  "fills": false,
  "moss": 0,
  "drinks_mm_h": 1.5,
  "states": {
    "wet": { "tone": 0.53, "roughness": 0.7 },
    "snow": { "takes": 1.0, "none_past_deg": 45 }
  }
}
```

- `fills`: a fine matter that lies level in a coarse one's hollows. `holds_deg`: the slope the soil
  itself stands at; `none_past_deg`: the one past which no snow lies on it. `drinks_mm_h`: how fast
  it takes the rain. `over`: what lies under a thin sheet, and drinks for it.
- `relief_cm` never says more than its form holds: 6 cm written over a form of 3.1 gave pebbles like
  teeth (E).
- An unknown word is refused.

**A rock says what it becomes**, one soil a word. This is what makes a new country one file:

| Word                                             | Limestone, for example | Slate, for example           |
| ------------------------------------------------ | ---------------------- | ---------------------------- |
| scree, bed, shingle, gravel, sand, silt          | The six grains         | Slivers for its scree        |
| thin                                             | Chips in earth         | Thin turf                    |
| deep                                             | Green sward            | Sward of a sour, wet country |
| worn                                             | Trodden rock           | Trodden earth                |
| shade (under crowns)                             | Black crumb            | Dark raw humus               |
| earth (laid open), rock, blown sand, plowed land |                        |                              |
| heath                                            | None: lime             | Raw humus                    |

**`shade` is made by the wood, not by the rock.** With the rock's chips there, a whole oak wood
stood on white stones (E).

**A palette** holds: the rock's stones as a run of 4 to 8 colors with their shares, the odd guest of
another rock, its fines, its earth damp and dry, how much rust it holds. The wall, its heap, the
beach, the bed and the masonry read the same one.

## What goes out

Pictures of one texel a meter, then a small table:

| Picture                       | Channels                                                                                                                                                                                             |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Soil, read with no smoothing  | First soil, second soil, share of the second (never over half), the cover                                                                                                                            |
| Cover, smoothed               | Litter's thickness, moss, feet, sky seen                                                                                                                                                             |
| States                        | Wet, ash, snow, and any blight of your world                                                                                                                                                         |
| Floor of a wood               | Holes in the leaves, twigs, tufts. Where a line narrower than a texel runs (a rut, an eave's drops), the last two channels are its depth and **the distance to its middle**: [ruts](built-ground.md) |
| Why, never loaded by the game | The cause and its two numbers                                                                                                                                                                        |
| Masks for the plants          | Shore sand, shore gravel, shore mud                                                                                                                                                                  |

- **No alpha is ever 0**: Unreal's import repaints the color of a clear texel. Store it turned round
  or moved by one (S, engine source; met).
- Raw bytes: no sRGB, no compression. Sides that are powers of two: the importer refused others (E).
- The same slot number means the same soil over a whole country. Two countries of different rock
  differ by their table's rows alone.
- Each picture carries a rim of two texels of its neighbor's, or the border shows.

## A community

One file, one kind of growth, no name of a place in it:

```json
{
  "id": "closed_wood",
  "why": "soil deep enough for oak, out of the first wind, that nobody has cut for a lifetime.",
  "asks": {
    "soil": ["clay", "loam"],
    "depth": "deep",
    "damp": [0.35, 0.75],
    "wind": ["half", "sheltered"],
    "history": "left",
    "years": [60, 150]
  },
  "stand": { "per_ha": 165 },
  "outlier_m": 18,
  "layers": [
    {
      "of": "crown",
      "id": "oaks",
      "at": "wood",
      "avoid": ["path"],
      "plants": { "oak_roof_a": 3, "oak_roof_d": 6, "ash_tall_b": 1 },
      "spacing_m": 5.5,
      "scale": [0.85, 1.12],
      "sink_m": [0.2, 0.4],
      "tilt_deg": 2.5,
      "seed": 1281,
      "gives": "wood"
    },
    {
      "of": "low",
      "id": "ferns",
      "at": "wood",
      "plants": { "bracken_a": 3, "bracken_b": 2 },
      "per_100m2": 54,
      "spacing_m": 0.65,
      "scale": [0.75, 1.35],
      "near_m": 130,
      "seed": 1290
    }
  ],
  "empty": {
    "under_storey": "cut from this example: thorn",
    "floor": "cut from this example: dead branches, stumps",
    "climbs": "cut from this example: ivy",
    "edge": "cut from this example: low broad oaks, thorn, bramble"
  },
  "missing": { "hazel": "thorn stands for it" },
  "keeps_out": { "wood": ["*"] }
}
```

- **Six kinds of layer**: `crown`, `under_storey`, `low`, `floor`, `climbs`, `edge`. Each is held,
  or said `empty` with its reason (in a true file the place's own: "under the snow till April"); or
  the file is refused.
- `keeps_out` says which other plants stay out of its ground. Forgotten, moor grows under the oaks
  (E).
- `missing` says what stands in for a plant nobody has made. It is the shopping list.
- Which community a patch wears is found by comparing the patch with `asks`. If none fits, say so:
  never the nearest in silence.
- One dial for density, `per_ha`. A reader turns it into layers.

Proof of the form: a wood first written as 23 layers of its own went through its file and came out
the same byte for byte; other communities were then laid from files alone (E).

## Season, rock and warmth

| Word                                                 | Where                                                      | Says                                                                                        |
| ---------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `soils.rock`                                         | The country                                                | Its rock. **Without it no ground is made at all**: the maker and the check say so in a line |
| `soils.season`                                       | The country, once                                          | `leaf`, `middle`, `fallen`, `midwinter`. Any other word is refused                          |
| `season`, `rests`                                    | A community, or one of its layers                          | When it is seen; why a layer is not                                                         |
| `cold.snow_cm`                                       | The place                                                  | Open snow, in centimeters. Read, never guessed                                              |
| `mask_warm.png`, `mask_bare.png`, `mask_snow_cm.png` | Beside the relief, from the map's field of warmth and snow | Heat (white: 200 W/m²), no snow lies (white), depth (white: 200 cm)                         |
| `warm_hot`, `warm_hand`, `warm_cool`, `melt_edge`    | Given back by the ground                                   | The belts, for the plants' layers: [winter and warm ground](winter-and-warm-ground.md)      |

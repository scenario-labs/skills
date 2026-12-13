# The pictures

A picture is drawn from the data and judged by a person; nothing is ever read back from it
([`rules.md`](rules.md), M1). Three kinds: a region's own (a meter a pixel), the world's (two meters
a pixel), and a trial at a coarse scale. The web map and the in-game map are targets
`[stage 3, not built]`.

The sample's:
[`../assets/sample/world/terrace_coast_en.jpg`](../assets/sample/world/terrace_coast_en.jpg),
[`back_country_en.jpg`](../assets/sample/world/back_country_en.jpg),
[`sample_en.jpg`](../assets/sample/world/sample_en.jpg) (the world).

## One painter

One hand for the whole picture (I1). The painter computes one field of heights, of grounds and of
water over the whole frame, in the world's meters, then paints it once:

1. **The ground by country**: each country has its tone and its shares (heath, rock, wood); two
   countries blend over tens of meters; a grain read at world positions, so that a ground is the
   same on every picture it appears on (M2).
2. **The tone by height**: the higher, the lighter, one rule for every region (H2).
3. **The rock faces**: a dark band of one width where a plateau's edge stands over the ground, with
   its cast shadow; a shade at the foot of every drop, on its low side. A gentle side has no face:
   its tone fades.
4. **Water**: the sea by depth with a pale line at the shore; rivers at their width; lakes; a wet
   ground's pools; ice.
5. **What stands on it**: woods as a darker ground with a grain; a town drawn from its ring (a wall,
   blocks of roofs, its gates), never a symbol; fields; ways (a road full, a path dashed).
6. **Mist** over a ground that waits: a pale bank, light, with the land faint under it.
7. **Over the ground**: the signs, the spot heights, the zones, the names, the cartouche (title,
   scale, north), the legend.

Steps 1 to 6 are **the ground**: kept as a file under a key of everything it is made from (the
region's data, what the regions share, the painter's own code). Step 7 is laid over a kept ground in
a few seconds: a name moved, a sign added, another language cost nothing of the ground. A region's
own picture and the world's are cut from grounds drawn region by region: the cost of one region does
not grow with the world.

### Compute one region at full resolution

1. For a regular grid, precompute each height control's squared east and north offsets along the two
   axes separately. Add them per pixel in row strips. For each control in input order, use
   `w = 1 / (1 + (east2 + north2) / reach2)^2`, accumulate `w * height` and `w`, then divide the two
   sums. Preserve the denominator's initial value and all rounding steps. Every control contributes
   even at the far shore. Parallelise disjoint strips, never the reduction across controls. Apply
   the same rule to a regular terrain mesh in its own precision. Share squared column offsets across
   workers. Compute squared row offsets once per control per strip. Size the strip for three live
   arrays (numerator, denominator, weight) and reuse the engine's worker pool. Add each weight to
   the denominator before reusing its buffer for the weighted height. Compare bytes against the
   original full-array formula on a small asymmetric grid, then on an interior strip and a boundary
   strip with the complete control list. Keep the original coordinate arrays when the mesh is warped
   and offsets cannot be separated by axis.
2. Share a seeded field between features only when the grid, seed, wavelengths and octaves agree.
   Sample each mountain's own window from those fields.
3. Filter sparse masks in their nonzero bounding rectangle expanded by the filter's full support on
   each side. Clip to the original frame and keep the original edge mode there. Leave zeros outside.
   For a Gaussian truncated at four standard deviations, use the implementation's exact pixel radius
   (e.g. `floor(4 * sigma + 0.5)`). Do not truncate a filter with infinite support by this rule.
4. Compare the height bytes against a direct sum for distant and irregular controls, including a
   partial final strip. Compare the filtered masks with full-frame filtering for empty, edge and
   interior cases. Require matching full-resolution ground, ownership and final picture digests.

### Redraw one region without repainting the world

1. Finish one full-size ground per changed region, including its ownership mask. Share it before
   starting regional lettering and world compositing in parallel. Keep heavy model builds sequential
   on constrained machines. Use one immutable base for all languages of the same view. Copy before
   lettering.
2. Keep the region's projection under its full-size key, output dimensions and resampling code.
   Preserve unassociated RGB filtered with Lanczos and an independent 8-bit ownership mask filtered
   by area (box). Filtering a combined transparent image or thresholding each mask early changes
   coast pixels.
3. Compose the masks in map order, pasting each mask through itself at its rounded offset. Threshold
   the result at 127. Keep the sea and mountain background under a digest of those exact bits, the
   frame, scale, closure, arms of the sea, painter and library versions. An inland edit can reuse
   the background. A moved coast can change the sea depth away from it and must invalidate the
   background.
4. Paste each projected region through its mask in the original order. Keep height candidates per
   region under its model key, sample spacing, minimum area and selection code. Place names and
   resolve collisions again for each language. Never keep final label positions across languages.
5. Test a cold draw, the same view with one region missing and a fully warm draw. Compare every
   output's digest at fixed resolution and encoder settings. Confirm only affected layers change and
   no name edit draws terrain. Count actual elapsed time, listing concurrent tasks separately.

**The trap of the key:** it reads the painter's code. An edit of the model, however small, draws
every ground again (five regions: three minutes on the first project). Tune one region at two or
four meters a pixel in a trial folder, then draw it once.

### Verify the final pictures

Keep a separate fingerprint for each region or overview and each language. Include the region's
source data, its expected ground key at the published resolution, the overlay renderer, legend and
language, and the digest of the published image bytes. For an overview, also include its frame,
names and the keys of every contributing region. Check these fingerprints from the inputs and
published files alone. A discarded working cache should cost nothing at verification. A changed
shared ridge can invalidate a neighbor's image even when no local source changed.

A missing file, old unverified record or changed digest needs a new drawing. If only lettering is
due, reuse the verified lossless ground and refuse a missing or stale base when operating in
cache-only mode. Compare the encoded output before replacing an image. Publish the image atomically
before recording its fingerprint. Interruptions then leave a detectable mismatch. Verify on two
neighboring frames in two languages by changing the shared backdrop, then by removing just one
translation. The first change must reach both frames and the overview. The second must only restore
the missing file.

## Heights on a picture

**Named elevations.** Bind the subtitle and key to stable identifiers before composing type. Use the
same fields in each translation. Resolve `{height:bed:id}` from a nominal bed top,
`{height:steps:id}` from a massif's ordered supporting beds, and `{height:summit:id}` from its last
bed plus the rise above that bed. Never add the tops together. A neutral ridge on beds of 22 and 45
m with a 13 m rise reads 58 m. Raising the last bed to 51 m and the rise to 15 m must change both
the title's elevation and the key to 66 m. `{height:range}` spans nominal bed tops outside stepped
massifs. `{height:town}` lists the rounded median spot on each actual town footprint, after coastal
fitting. Neither the nominal beds nor the designed summit should be substituted for measured local
spots. Keep contour intervals, map scales, proper names and progression levels independent. Reject
missing references, ambiguous peak bindings and mismatched translations. Redraw the lettering after
a correction without repainting a valid ground.

Said twice, because a person must know which of two levels is the higher without the legend (H2):

- **a number**: a small spot height, in meters above the sea, on every level: each block's top (two
  on a tilted one: its high and its low side), each stretch of low ground, each lake, each summit,
  each town's plot. Read from the model, never typed (H1);
- **a tone**: the higher, the lighter; the shade always at the foot of the drop.

The legend says both in two lines ("Height, in meters above the sea"; "Higher: lighter") and the two
notes a reader needs ("The shade always lies at the foot of a drop; an edge that fades: a gentle
slope").

A dark ground (lava, a burnt country) hides its relief: there the tone by height and the faces' band
carry it, not the shading.

### Snow highlights

Bright snow can exceed the paper's white even with a contour printed across it. Keep a snow fraction
beside the color. Follow the same rock, forest, settlement, water and mountain overlays as the
visible material. A bright beach or a roof alone never qualifies.

After light and shadows, before contour strokes and lettering, use the brightest channel `p` on a 0
to 255 scale. Above 210, compress the range from 210 to the maximum possible lit value
`255 * max_light` into 210 to 252. Blend that result with the original peak by
`min(1, 2 * snow_fraction)`. Multiply all three channels by the resulting peak divided by `p`. Skip
black, shadow and uncovered ground. This preserves hue and the order of slopes under the same cover.
Keep the existing stroke widths, height intervals and legend colors.

Check a neutral snow ramp from flat to full sun and a profile crossing shaded snow, exposed stone
and mixed snow. The brightest snow must still show a contour. Compare against the old uncompressed
raster before lossy encoding. Check the regional and world pictures, including snow on a distant
range that may appear in several frames.

## Names, signs and languages

The runner reads `languages` from `world/atlas.json`. Omitting the list selects English alone.
Choose one or more distinct codes from `en`, `fr`, `es`, `pt-BR` and `ja`. The bundled sample has
English and French text. For other languages provide translations and check the font coverage.
Include the height legend in the world's `index.json` and any cave or fissure captions. The
`--height-key` helper writes English and French notes only. For other languages write the height
fields directly.

Both `draw` and `change` use the project list. To preview a subset, pass `draw --lang en` when
English is in that list. Every JPEG ends in its language code, such as `_en.jpg` or `_fr.jpg`. Keep
one `names.json` per region and one for the world. The following excerpt shows labels for a project
that selected `["en", "fr"]`.

```json
{
  "labels": {
    "reach_m": 60,
    "list": [
      {
        "text": { "fr": "la Table du guet", "en": "the Watch Table" },
        "of": "bed/watch",
        "off": [0, -14],
        "style": "key",
        "anchor": "ma"
      },
      { "text": { "fr": "la mer", "en": "the sea" }, "at": [400, 180], "style": "sea" }
    ]
  },
  "legend": {
    "title": { "fr": "Legende", "en": "Legend" },
    "countries": { "terrace_coast/shore": { "fr": "...", "en": "..." } }
  }
}
```

- A label has its text by language, its position in the world's meters, a style (the region's name
  in spaced capitals, a town, a place, a river, a note) and, where it must not center, an anchor.
- **A feature carries its caption.** Keep geographic context at a fixed `at`. For a named feature
  store `of` (kind and stable id) and `off` (east and north in meters), shared across translations.
  At each check and draw add the offset to the current point, summit center, first lake lobe center
  or middle of the outline's bounds. On a line or a bed rim use `along`, the fraction of cumulative
  length from its start. Close a rim and skip zero-length segments. Retain the start and direction
  when editing. A moved or resampled line then carries its name.
- To bind an existing inscription, give the subject explicitly. Never guess from the nearest hill.
  Project to the nearest point on a line or rim, keep the old offset within the map's `reach_m` and
  center an outlier on the feature. After binding reject excess offsets, missing or duplicate
  targets, invalid lengths and positions beyond the frame. An explicit `retire_missing` policy lets
  the mend remove captions whose feature has gone, including all translations. Keep fixed context.
  Recheck descriptions referring to the vanished subject.
- Verify with a moved summit and a river of the same id. Bending the river must move its own
  caption. Deleting the summit must leave both the river caption and the sea name untouched.
- A sign is a kind and a point of the places' data; the kinds form one family of round signs, each
  with its line in the legend.
- **A picture is drawn in the language asked. A map whose names lack it is not drawn**, and the
  command lists every text that lacks. A language added is a few seconds a picture.
- A text is as long as its language makes it: after a translation, look at the picture. Two labels
  that fitted in one language overlapped in the other, twice, on the first project.
- **A lettering's place is judged by legibility alone** (I3): a region's name that runs into the sea
  is no defect; a name under the cartouche or over another name is.

## Zones and notes

A zone with no enemy is a dashed ring with its name in small letters, and a line of the legend's
notes says what the dashes are (P6). A constraint that a picture cannot show (a region held to
another's elements) is a note of the legend, in every language.

## Judging a picture

The check passing is where judging starts (M4). Ask of each picture, in this order:

1. Blocks and steps: a crisp edge, a flat top, a tone a level. A lump, a rim, a worm along a river
   is the relief of R1 back.
2. Which of two neighbors is the higher, without reading a number.
3. Where each block is climbed: a ramp, a breach, a gentle side seen as a fading edge.
4. The water: in the low, between blocks, a meander every hundred meters; none on a top.
5. The shore and the borders: no straight run, on the world's picture above all.
6. One hand: no square, no seam, no ground that changes at a region's edge without a border.
7. Against the brief's words: the broad shape asked, what each side ends on, the way in.

Then the open-ground picture ([`checks.md`](checks.md)) beside it: where the red lies.

## Cost, measured

| Picture                                                                    | Cost                                                        |
| -------------------------------------------------------------------------- | ----------------------------------------------------------- |
| A region's ground at a meter a pixel, 2 to 4 km2                           | 26 to 71 s, then kept                                       |
| A picture over a kept ground                                               | a few seconds                                               |
| Two languages of the world at two meters a pixel, five regions, coast kept | 2.4 s with one projected layer missing, 1.1 s with all kept |
| Every picture of five regions after an edit of the model                   | about 3 min                                                 |
| Another language, every picture of five regions                            | about 25 s                                                  |
| A trial at two meters a pixel                                              | about 20 s                                                  |

Drawn twice from the same data, a picture is the same file to the byte: a picture that changed says
the data or the painter changed, and is how a change of the tools is proven harmless.

## The web map and the in-game map

The portable atlas supplies the image layers. The receiving project supplies the interface.

| Target                              | What it reads                                                                                                                                                                            | What is missing                                                                        |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| A web map that is panned and zoomed | the ground with no text, cut in tiles at several scales (the painter is anchored in meters: a tile is a frame); the names, signs and zones as data laid over it in the reader's language | the tiles' cutting; a lettering that changes with the zoom; a search by name           |
| The in-game map                     | the same ground, or one painted in the game's own style from the same layers; the places by id ([`layers.md`](layers.md)); the player's position in the same meters                      | what a player has discovered (the game's state, by place id); the game's own interface |

The rule that makes both possible is already held: the ground and the lettering are two things, and
every name is data with its languages. A picture with its names burnt in is for a person who judges
a layout, never an input of these two.

An unlettered page is a separate output. Derive it from the shared overview before names, never by
removing text. Bind its proof to the selected world's ordered regions, the overview inputs, the
final language proofs, its own bytes and the projection. Keep the whole-pixel raster extent when
scaling the picture. For a north-up image the horizontal fraction is (east - west edge) / width, the
vertical fraction (north edge - north) / height. Apply the engine's axis order, scale and origin
exactly once. Test a non-origin tile center and the inverse click both in isolation and in the
assembled frame. A stale page must not pass because its labeled neighbors are current. The texture
importer should reject a mismatched handover before retiring the previous texture.

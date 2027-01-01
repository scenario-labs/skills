---
name: scenario-threejs-look
description: Use when a three.js scene looks flat, gray, plastic, washed out, blown out, too dark or "like default three.js", or when light, materials, shadows or color must reach photo quality. Covers product shots, watches, car paint, packshots, portraits and skin, interiors, furniture, cloth, rugs, polished stone, window light, golden hour, overcast, night, toon and ink styles; studio environments, HDRI, softboxes, PMREM, RoomEnvironment; metal that looks black, navy or like gray plastic, blued steel, brass, glass domes, leather; exposure, tone mapping, ACES, AgX, Neutral; a brand hex color that comes out wrong, on WebGLRenderer or WebGPURenderer; shadow acne, stripes, dotted edges, light leaks, floating objects, contact shadows, ambient occlusion on r188; light maps, light probes, baked rooms. Also to measure light, key to fill ratio or clipping, or say why a render looks fake.
license: MIT
---

# Three.js Look

A default page has light everywhere and no decision. A photograph has one light you can point at, a
second level that fills the shade at a known ratio, and dark areas left dark on purpose. This skill
replaces taste with a meter: put a gray ball where the subject stands, read it, then change one
light at a time.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                     | Default                                                                                                                                                                                |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Which picture must it match? | A reference photo. Name its key direction, its ratio and its darkest area before writing a light                                                                                       |
| Is there a brand color?      | Get the hex, and whether it is a flat logo, a page background or a lit material                                                                                                        |
| Which renderer?              | Light map bakes and masks need `WebGPURenderer`. AO runs on both. `WebGLRenderer` is enough for a product on a page, and for a room where nothing moves, with `scripts/still_light.js` |
| Does the camera move?        | Fixed or a small orbit: aim cards at faces. Full orbit: cards on all sides                                                                                                             |
| Which look?                  | Product, character, outdoor, toon, ink, room: its block in [recipes.md](references/recipes.md)                                                                                         |
| Which hard material?         | Sofa, rug, stone table, indoor tree: [interior-set.md](references/interior-set.md). Car, face: [paint-skin-panorama.md](references/paint-skin-panorama.md)                             |

## The meter

```bash
node scripts/look.mjs meter page.html --subject watch --out shots/          # reads the light and the picture
node scripts/look.mjs meter page.html --subject watch --ratio 2.5 --apply   # solves the intensities, then reads again
node scripts/look.mjs meter page.html --subject watch --set key=20          # tries a value without editing the page
node scripts/look.mjs meter page.html --brand "boucle=#1f4e5a" --views all   # a color on all its large faces, from every named camera
node scripts/look.mjs shadows page.html --subject watch                     # stripes, texel size, view of the base
```

It drives the page through the lead skill's toolkit and works on both renderers, on the fallback and
on a bundled React page. It hides the subject, renders a gray ball of reflectance 0.18, and turns
the lights on one by one. Set `TJ_HOME` if the lead skill is elsewhere.

**Exit code 2** means a brand color that is off, a console error, stripes, or a shadow that could
not be measured. Everything else is in `findings`: empty that list or explain each line. `--strict`
makes them fail too.

| Field                                     | Meaning                                                                  | Aim                                                                           |
| ----------------------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| `ball.value`                              | Light on the subject                                                     | 0.18. A finding outside 0.15 to 0.21. Night and low key stay under on purpose |
| `ball.keyToFill`                          | Key plus fill, over fill                                                 | 2 to 3 product, 2.5 portrait, 4 or more for drama                             |
| `ball.lights`                             | Share of each light                                                      | One light leads. A light under 2% is removed, or is there for a reflection    |
| `subject.clipped`, `subject.dark`         | Share of the subject blown out or black                                  | Under 1% clipped                                                              |
| `metal.stops`, `parts[].clouds`           | Range from the darkest to the brightest metal; patches in its base color | Polished 5 or more, satin or brushed 3; clouds under 0.08                     |
| `brand.deltaE2000`, `faces.lightest.pale` | Distance to the hex; colorless light over the lightest faces             | 0 for flat color, under 3 for a lit material; `pale` under 0.06               |

## Workflow

Do not pass a step while its gate fails. Later steps never repair earlier ones.

1. **Scale, color inputs, lens.** One unit is one meter. Color maps are `SRGBColorSpace`, data maps
   `NoColorSpace`. Product 15 to 20 degrees vertical, cars 11 to 14, portrait 24, room 50. Move the
   camera back instead of widening. _Gate: real size in meters; the subject fills 50 to 70% of the
   height._
2. **Tone curve and exposure, once.** Take the pair from the table below and never touch it again.
   From here, brightness means light intensity. _Gate: the pair is one line in the code._
3. **Environment.** Build a studio with [`scripts/studio.js`](scripts/studio.js): dark room, soft
   cards on 15 to 40% of the directions. For each flat glossy face, `aimCard()` puts the edge of a
   card in its mirror direction, so the face shows a gradient. Delete `HemisphereLight` and
   `AmbientLight`: on r188 they also reflect on metal. _Gate: `metal.stops` at 5 on polished metal,
   3 on satin, and no flat metal face of a single tone._
4. **Key light.** Place it where the brightest card already is, 45 to 50 degrees off the side you
   want to show, 35 for a head. Then run `--ratio 2.5 --apply` and copy the numbers. _Gate: ball
   near 0.18, ratio as asked, and you can point at the main light in the picture._
5. **Shadow.** `fitShadow()` fits the shadow camera to the subject, then picks the map size from the
   softness you want in meters. The light itself stays as it is; `cone: true` also narrows a spot to
   the box, so run it before the meter. _Gate: `shadows` under 1% speckle, and the base is dark
   where it touches the ground._
6. **Grounding.** `WebGPURenderer`: `finish()` from
   [`scripts/finish_webgpu.js`](scripts/finish_webgpu.js), which darkens ambient light only.
   `WebGLRenderer`: `n8ao`, see `chain-webgl.md` in `scenario-threejs-post-cameras`, or a weak
   overhead light, 5% of the total, with a wide shadow. On a page color, both: `contactShade()` in
   [materials.md](references/materials.md). _Gate: at 200%, a thin dark line under the subject and
   no halo around it._
7. **Brand color.** After the light is final. Procedure below. _Gate: `brand.deltaE2000`._
8. **Lens finish.** Depth of field, bloom, vignette, tone curve, grain, in that order. _Gate: turn
   it all off. If the picture falls apart, go back to step 4._
9. **Look.** Both backends, full size, then one close view and one from the side. Walk through
   [references/critique.md](references/critique.md). List what a client would point out, correct one
   or two rounds, keep the best.

## Brand color

| The color is               | `WebGLRenderer`                                                                                                      | `WebGPURenderer`                                                                             |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Page background            | `scene.background = null`, `alpha: true`, CSS color, `onPaper()`                                                     | Same, or `finish(..., { page })`                                                             |
| Flat logo or label         | `MeshBasicMaterial`, `toneMapped = false`, without a composer only. With one, draw it after `OutputPass`, or in HTML | `toneMapped` is ignored: `finish(..., { exact: [material] })` masks it out of the tone curve |
| Lit paint, leather, fabric | Neutral curve, then one correction                                                                                   | Same                                                                                         |

The first two gave the exact hex on all three backends. For the third, the meter prints
`nextBaseColor`:

1. Set the material to the hex and finish the light.
2. Run `meter --brand "strap leather=#c4501e"`. It reads the median of that material on screen.
3. Use `nextBaseColor`, run again, stop under 3.

A lit surface has no single color: agree on the median, and show it beside a flat swatch. Then check
every large face, tops included. Correct each backend once. Any later change of light or AO undoes
it. A saturated blue ended 1.6 away with Neutral, 16 to 20 with ACES and 37 to 39 with AgX (CIE76),
whatever the light.

## Numbers

| Tone curve              | Exposure for gray 0.18 | Use                                                             |
| ----------------------- | ---------------------- | --------------------------------------------------------------- |
| `NeutralToneMapping`    | 1.22                   | Products and brand colors                                       |
| `AgXToneMapping`        | 0.81                   | People, rooms, sunsets: soft roll-off to white, less saturation |
| `ACESFilmicToneMapping` | 0.88                   | Only to match an existing ACES picture                          |

| Value                                                                          | Relative to                                                                  |
| ------------------------------------------------------------------------------ | ---------------------------------------------------------------------------- |
| Card value 3 to 12, front fill 0.4 to 1, floor bounce 0.15 to 0.25, room 0.004 | 1 is white paper in a white room                                             |
| `RoomEnvironment` is right at `environmentIntensity` 0.57                      | No other light, gray at 0.18. Judge raw materials here, before the studio    |
| Shadow `bias` 0                                                                | Closed meshes with `FrontSide`                                               |
| `normalBias` = texel x max(1.5, radius)                                        | Double-sided meshes only. Keep it under the thickness of the caster          |
| `shadow.radius` 1 to 2                                                         | In texels. Above 2, a dot pattern shows unless TRAA averages it              |
| AO radius: a quarter of the gap that must read, up to a seventh of the subject | With `finish()`: 11 mm for a watch, 0.12 m for a room, 0.45 m for a building |
| Roughness 0.15 and more on parts that move or turn                             | Lower values shimmer. 0.05 to 0.1 only on large smooth parts                 |
| Bulb: `emissiveIntensity` = candela / (3.14 x radius²)                         | For a bake and for reflections. A bulb in the picture stays near 14          |

Materials, shadow widths, costs: [references/numbers.md](references/numbers.md).

## What goes wrong

| Symptom                                                        | Cause                                                                                     | Fix                                                                                                 |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Everything looks like gray plastic                             | White room environment, one roughness everywhere                                          | Dark studio with cards; roughness per part                                                          |
| Dark steel turns navy, black or marbled                        | Neutral takes up to 0.04 from each channel, so tints and clouds grow in shade             | `wornMetal()`: one near-gray base, broad variation in roughness only                                |
| Car paint like anodized metal, skin like plastic               | One lobe, one roughness                                                                   | `carPaint()`, `skinMaterial()`                                                                      |
| Dyed cloth goes gray on its top faces, or looks like plastic   | Pale sheen on a dark dye, no hollows in the color                                         | `cloth()`, then `--views all`                                                                       |
| Rug like a crust or like rice                                  | Open tufts, dark holes, curls too large                                                   | `pile()`, closed curls of 11 mm                                                                     |
| A vase floats on a polished table                              | An environment map cannot show it                                                         | `mirrorTop()`                                                                                       |
| Noon sun in a living room                                      | Plain spot or directional light                                                           | `windowLight()`: panes, leaves, edges softer with distance                                          |
| A lamp globe like a paper disc, or with a wrong shadow         | Flat emissive color; the globe does not cast                                              | `globeLamp()`                                                                                       |
| A glass dome burns white, or turns black on a page color       | Its edges mirror the cards; the canvas adds encoded colors; additive alpha hides the page | `domeGlass()`, not `reflectionGlass()`                                                              |
| The object floats on a page color                              | `ShadowMaterial` draws the key shadow only                                                | `contactShade()`                                                                                    |
| Upright round metal is one flat gray on a page color           | It mirrors the page, just under the horizon                                               | `roundCards()` in the studio                                                                        |
| A furnished room without bounce, as if each object stood alone | The environment passes through furniture and carries no color from it                     | [`scripts/still_light.js`](scripts/still_light.js), once                                            |
| A plant like plastic                                           | Few large green leaves, thick smooth stems                                                | [`scripts/potted_tree.js`](scripts/potted_tree.js)                                                  |
| A gray shape with a straight edge on the floor                 | A backdrop casts, or the far plane cuts the shadow                                        | `castShadow = false` outside the subject; `fitShadow()`                                             |
| Fine stripes on every lit surface                              | Imported meshes are `DoubleSide`                                                          | `FrontSide` on closed meshes, before any bias                                                       |
| Shadow edge made of dots                                       | `shadow.radius` above 2                                                                   | Smaller `mapSize`, radius 1 to 2                                                                    |
| Bright lines in the corners of a room                          | Walls cast with their inner face                                                          | Walls overlap or are mitered, `shadowSide = FrontSide` on walls and ceiling, sun `normalBias` 0.004 |
| A glowing ball hangs in the air                                | A light was given a visible bulb, but no lamp                                             | Every visible source sits in a lamp, a window or a flame. Hide the bulb of a light that only helps  |
| Script changes a light, picture or shadow stays                | `WebGPURenderer` updates lights once per frame, a shadow map once per camera and frame    | Wait for two animation frames                                                                       |

## Generated assets

Light, studio and backdrop stay in code: they must reach the meter's targets. Generate what code
draws badly, through Scenario MCP:

- **Reference photo** before lighting: `scenario-image`.
- **Surface maps** (leather, stone, plaster): `scenario-textures`. Set the average color with
  `material.color` after the map is on, or the brand color shifts.
- **Sky and location panoramas**: `scenario-skyboxes`. An 8-bit panorama clips the sun to 1, so it
  gives no key: add a `DirectionalLight` in the same direction. With an HDR file, `sunlitPanorama()`
  takes the sun out of the picture and gives it to a light.
- **Hero props and characters**: `scenario-3d`.

For each: `recommend` with quality priority plus a search of the newest models, `model_schema_get`,
`dry_run`, `model_run`, then `jobs_wait` until nothing is pending. On `no_match`, stop and say so.
When nobody can approve a paid run, build with code and list the asset as missing.

Before a generated model ships, look for painted light: capture it with
`new MeshBasicMaterial({ map: material.map })`. Every highlight or shadow that remains is paint. Ask
for a flat, unlit base color.

## Hand over

- Pass order, TRAA, cameras and moves: `scenario-threejs-post-cameras`. Node materials and porting:
  `scenario-threejs-webgpu`.
- Frame cost and phones: `scenario-threejs-performance`. Judge `frame.sustainedMs` against the
  budget.
- Models with open or double-sided meshes: `scenario-threejs-assets`. Skies and terrain:
  `scenario-threejs-worlds`.

References: [recipes](references/recipes.md), [furniture set](references/interior-set.md),
[car paint, skin, HDR sun, area lights](references/paint-skin-panorama.md),
[worn metal, curved glass, page contact](references/materials.md),
[critique](references/critique.md), [numbers](references/numbers.md),
[sources](references/sources.md).

Files used by the commands above: [scripts/ink_webgpu.js](scripts/ink_webgpu.js),
[scripts/interior.js](scripts/interior.js), [scripts/look.mjs](scripts/look.mjs),
[scripts/look_probe.js](scripts/look_probe.js).

---
name: scenario-retro-diffusion
description: "Use when making pixel art with Retro Diffusion models on Scenario via MCP: sprites, icons, item sheets, turnarounds, backgrounds, isometric or top-down assets drawn at their real pixel size, transparent sprites, image-to-image restyle into pixel art, palette-guided color, walk, idle and VFX animations as GIF or sprite sheet, animating an existing sprite, Wang tilesets, single tiles, tile variations. Keywords: Retro Diffusion Plus, Animation, Tile, pixel art, tileset, spritesheet."
license: MIT
---

# Scenario Retro Diffusion

## Overview

Retro Diffusion is a pixel-art family on Scenario with three members: a still generator, an
animation generator, and a tile generator. All three draw on the final pixel grid, so `width` and
`height` are the real size of the asset in pixels (at authoring time 16 to 384 on the still and tile
members, 24 to 96 on animation), never a resolution to scale down from. Each member also takes an
image in, so the family restyles a picture into pixel art, animates an existing sprite, and varies
an existing tile, on top of generating from text.

The family is the wrong instrument for anything that is not pixel art, for canvases past its pixel
ceiling, and for motion outside its fixed animation types.

Discover members with `search` (`target="models"`, `query="retro diffusion"`, `public=true`) and
treat `model_schema_get` as the contract. Connection and the core loop: see the `scenario` skill in
this repo; model-agnostic game art and pixel cleanup: `scenario-game-assets`; every animation lane
and frame packaging: `scenario-sprite-animation`. If a sibling skill named here is missing from your
available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Jobs and the input that triggers each (names and caps from the live schema, at authoring time):

| Job                                    | Member    | Trigger                                                    |
| -------------------------------------- | --------- | ---------------------------------------------------------- |
| Sprite, icon, scene from text          | Plus      | `prompt`, `style`, `width`, `height`                       |
| Transparent sprite                     | Plus      | `removeBg: true`                                           |
| Item sheet or turnaround, one image    | Plus      | `style: "item_sheet"` or `"character_turnaround"`          |
| Restyle a picture into pixel art       | Plus      | `image` plus `strength`                                    |
| Colors from a palette image            | Plus      | `inputPalette`                                             |
| Still that repeats on one or both axes | Plus      | `tileX`, `tileY`                                           |
| Animated character or effect from text | Animation | `prompt`, `style` (the animation type)                     |
| Animate an existing sprite             | Animation | the same call plus `image`                                 |
| Frames as one PNG sheet                | Animation | `returnSpritesheet: true`                                  |
| Wang tileset with terrain transitions  | Tile      | `style: "tileset"`                                         |
| Tileset from two terrains              | Tile      | `style: "tileset_advanced"`, `extraPrompt` or `extraImage` |
| One tile, or a variation of your tile  | Tile      | `style: "single_tile"`; `"tile_variation"` needs `image`   |
| Map props                              | Tile      | `style: "tile_object"` (small) or `"scene_object"` (large) |

Member differences:

| Contract | Plus                         | Animation                    | Tile                            |
| -------- | ---------------------------- | ---------------------------- | ------------------------------- |
| Size     | 16 to 384 px per side        | locked by `style`, see below | 16 to 384 px, per tile          |
| `style`  | a default plus 18 presets    | 4 animation types            | 6 tile modes                    |
| Image in | `image`, `inputPalette`      | `image`                      | `image`, `extraImage`           |
| Outputs  | `numOutputs` 1 to 10         | one per run                  | `numOutputs` 1 to 10            |
| Output   | still, optional transparency | animated GIF or PNG sheet    | sheet larger than the tile size |

All three share `prompt` (required, 2,048 characters), `seed`, and `bypassPromptExpansion`. All
three also take an image input, although the catalog lists them under `txt2img` only. With a source
image, find them by `search`: `recommend` with `img2img` may leave them out.

## Size is the asset, and the style can lock it

Set `width` and `height` to the size the engine will draw. A 64 px sprite is requested at 64, and a
side-view background is requested at its screen size (384 by 216 for a stage background). Nothing in
the family upscales: when a larger canvas is needed, generate at the native size and run `recommend`
for a pixel-preserving upscale after.

On the animation member the `style` decides the canvas:

| `style`                                  | Canvas        |
| ---------------------------------------- | ------------- |
| `four_angle_walking`, `walking_and_idle` | 48 by 48 only |
| `small_sprites`                          | 32 by 32 only |
| `vfx`                                    | 24 to 96 px   |

A 64 px walk cycle is a schema limit, never a prompt problem. `dry_run` prices a size the style
excludes without an error, so check the table yourself. Frame count, frame rate and loop closure are
not inputs: read them from the returned file. The four animation types are the whole motion
vocabulary. Walk styles draw the four cardinal directions; a scripted action, an exact frame count
or a diagonal walk belong to another lane (see `scenario-sprite-animation`).

On the tile member `width` and `height` are the size of one tile. The returned tileset sheet is
larger: with `style: "tileset"` and 16 by 16 it came back as 64 by 80 px, 4 by 5 tiles, mixing grass
and dirt with transition tiles.

## Prompt, palette and expansion

- Describe the subject and the scene in a few words. The provider's own guide says to describe the
  subject and leave the words "pixel art" out; the `style` preset carries the look.
- Prompt expansion is on by default on all three members. Set `bypassPromptExpansion: true` when the
  wording is deliberate and must run as written.
- Pick the `style` by asset type first (`ui_element`, `skill_icon`, `isometric_asset`,
  `topdown_map`, `environment` and so on, read off the schema), then word the subject.
- `inputPalette` takes an image of a palette and guides color choices. It is a color input, with no
  subject or style role. An approved sprite passed as the palette keeps a pose set in one color
  family (one run at authoring time).
- `image` with `strength` on the still member: higher values follow the prompt, lower values keep
  more of the picture (default 0.8). The input is converted to RGB, so its transparency is lost. At
  authoring time, one run at `strength` 0.4 and 64 by 64 turned a bottle photo into a 64 by 64
  pixel-art bottle at the same place and silhouette.
- `removeBg` returns the generated sprite on transparency. It does not cut out a picture you supply.
- `numOutputs` returns candidates of one prompt, never a matching set: ask for several per sprite
  and keep one.
- Fix a `seed` whenever a run may need to be repeated with one setting changed.

## Animation: preview, then the sheet

The default output is an animated GIF. `returnSpritesheet: true` returns the frames as one PNG in
its place. Set an explicit `seed` on the GIF run, then repeat the identical payload with
`returnSpritesheet: true`: a seedless preview cannot be re-run to match. Judge the animation from
the downloaded file (`asset_download` with `format="gif"`), since `asset_display` shows a still.
Read the sheet's grid from the file. At authoring time one `vfx` run returned 16 frames in a 4 by 4
sheet. A `four_angle_walking` sheet had 4 frames per row, the rows facing up, right, down, left. Its
first "up" frame faced the viewer on both authoring-time runs, so check that every frame of a row
faces the same way. When one does not, re-roll the `seed`, or replace it with the mirrored opposite
stride of the same row, which costs nothing.

With `image`, the animation is based on your sprite and a prompt is still required. Transparency is
removed from the input, so send the sprite on a plain background. Held props are the weak point: at
authoring time a prop stayed in one animation type and disappeared or flickered in another. Check
every frame of a character that carries something.

## Worked example: a hero sprite, then its walk and idle sheet

1. `search` with `target="models"`, `query="retro diffusion"`, `public=true`. Take the still member,
   e.g. `model_retrodiffusion-plus` (a live hit at authoring time: re-discover each session), and
   the animation member. No hit: stop and report.
2. `model_schema_get` on the still member and on the animation member. Read the `style` values and
   the size bounds.
3. `model_run` on the still member with `dry_run=true` and
   `parameters={"prompt": "young courier, red scarf, satchel, side view, standing", "style": "default", "width": 48, "height": 48, "numOutputs": 4, "seed": 11}`.
   Unattended, run billed work only inside a budget or count the task states; otherwise report the
   price and stop. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with
   `pending_job_ids` on timeout. `asset_display` the four candidates and keep one.
4. `model_run` on the animation member with `dry_run=true`, then with `wait=false` under the same
   rule, with
   `parameters={"prompt": "young courier, red scarf, satchel", "image": "<kept sprite asset id>", "style": "walking_and_idle", "width": 48, "height": 48, "seed": 23}`.
   `jobs_wait` (re-called with `pending_job_ids` on timeout), then `asset_download` with
   `format="gif"` and watch the loop.
5. When the motion holds, repeat step 4 unchanged plus `"returnSpritesheet": true`. `asset_get` the
   PNG for its size and derive the frame grid before slicing.
6. If the scarf or the satchel drops out in some frames, change the `seed` and repeat steps 4 and 5
   as a pair. Do not slice the GIF for engine frames.

## When to pick this family, when to look elsewhere

Two lanes reach pixel art, and `recommend` orders them for the request at hand:

- Purpose-built, this family: true pixel grid at the final size, fixed asset presets, fixed
  animation types, Wang tilesets. Suited to volume and to a pipeline step with a known output shape.
- General-purpose image and video members: a pixel-art look at high resolution, free composition,
  exact text or counts, scripted motion, then a pixel cleanup pass (grid snapping, palette
  reduction).

Call `recommend` with `capability="txt2img"` (or `"img2img"` with a source) and the user's own
words, and price the exact payload with `dry_run`. Look elsewhere when the request needs one of
these:

- more than 384 px per side natively;
- an animation outside the four types, or more than four walk directions;
- a character holding a prop through an action;
- a tileset that must follow a detailed layout brief.

At authoring time, one tileset run returned a different set from the brief and one character run got
a prop wrong. These are single runs: when the output matters and the lanes look close, run one
same-input test.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Read the size with PIL: `width` and `height` are the real pixels (a 16 px tileset came back 64x80,
  4x5 tiles; a restyle at 64 came back 64x64).
- Transparent sprite: PIL mode `RGBA` and a corner alpha of 0.
- Slice a tile or animation sheet along its grid and count the tiles or frames against what was
  asked; read the grid from the file.
- Restyle: the silhouette and position match the input photo. Animation: `asset_download` with
  `format="gif"` and watch the loop, only when the brief depends on the loop.

## What you can control and keep consistent

- **Style preset** (`style`): 18 asset presets on Plus, four animation types on Animation, six tile
  modes on Tile; one preset per set keeps the look and, on Animation, locks the canvas.
- **Exact pixel size** (`width`, `height`): the real size the engine draws, the same for every
  sprite of a set.
- **Palette image** (`inputPalette` on Plus): keeps colors in one family; an approved sprite passed
  as palette held a pose set together.
- **Existing sprite or tile** (`image`): animate a given sprite, restyle a picture with `strength`,
  or vary your own tile.
- **Second texture** (`extraImage`, `extraPrompt` on Tile, `tileset_advanced`): two terrains in one
  tileset.
- **Seed** (`seed`): the same seed on the GIF preview and the sheet run keeps their frames matching.

## Related skills

- `scenario-sprite-animation`: when a walk needs more than four directions, or motion falls outside
  the fixed types.
- `scenario-game-assets`: when grid snapping, palette reduction or engine-ready sets come next.

## Common mistakes

- Asking the animation member for a size its `style` does not allow. Read the lock from the schema.
- Running the sheet without the seed of the approved GIF: the frames no longer match the preview.
- Reading `width` on the tile member as the sheet size. It is the size of one tile.
- Using `tile_variation` without `image`: the style needs a tile to vary.
- Sending a transparent sprite as `image` and expecting the alpha to survive. It is removed.
- Expecting `removeBg` to cut out a supplied picture. Run `recommend` for background removal.
- Treating `numOutputs` as a consistent set. Each output is an independent candidate.
- Writing a long styled prompt with expansion on. Keep it short, or set `bypassPromptExpansion`.
- Naming an effect without isolating it: add "isolated effect" to a `vfx` prompt.
- Re-running because `jobs_wait` timed out. Re-call it with `pending_job_ids`.

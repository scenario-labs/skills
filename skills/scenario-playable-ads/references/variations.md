# Variations: reskins of a finished playable

A variation is the same finished game with another look: a time of day, a season, a holiday, or
another cast. It changes pictures, colors, weather and, if wanted, words and music. It changes no
rule, no number, no position and no timing.

Ask for it in the first round of questions ("Do you also want variations of the finished ad:
seasons, holidays, day or night, other characters?"). Unattended, or when the user does not say,
make none.

## Before any art

- **Start only from a build that is finished:** QA passes and the user has accepted it. A later fix
  goes into the base game, and every variation is rebuilt from it.
- **Never edit `src/game.js` for one skin.** What a skin needs from the code (a color, a weather
  layer) is read from `GAME_CFG`, so the same code runs every skin. A skin that seems to need new
  code is a new feature of the base game, or out of scope.
- **The logo and the game's name stay.** So do the words on the CTA, and the size, position and
  outline of everything the viewer aims at or reads.
- **Restyled characters need the owner's approval.** Say so in the hand-over. Never reskin toward
  another company's characters.

## A skin changes everything the viewer sees

A skin is a whole theme with its own colors, not a tint. Go through every row for every skin. A row
may stay only for a reason you can write down.

| Layer                | What changes                                              |
| -------------------- | --------------------------------------------------------- |
| Place                | the plate, in another material and color, ground included |
| The player's machine | the cannon, car or hero, in the skin's team color         |
| Player's units       | restyled, in the skin's team color                        |
| Enemies              | another creature, in the same poses                       |
| Boss                 | restyled in every frame                                   |
| Signs and props      | gates, rings, pads, pickups                               |
| Drawn in code        | banners, HUD pills, counters, through the game's palette  |
| Buttons and panels   | colors only, through `GAME_CFG.theme`                     |
| Weather              | `GAME_CFG.ambient`                                        |

- `theme` takes `button` and `endCard` (each `[top, bottom]`, the end card's backdrop) and
  `bannerPlate`.
- A genre preset keeps its own colors and strings in `config.json`: a skin changes them through the
  variant's `preset` overrides, not `GAME_CFG`.
- A game that draws its units, enemies or machine in code changes those rows through
  `GAME_CFG.palette`. A new creature there is new game code: out of scope, and said in the
  hand-over.

Count the rows that changed and put the count in the hand-over. A skin that changes two rows is a
color theme, not a variation.

**Write a color plan for every skin before any art,** and compare the plans side by side:

| Skin      | Ground                    | Player's side | Enemies    | Button |
| --------- | ------------------------- | ------------- | ---------- | ------ |
| base      | gray stone, blue sea      | light blue    | red        | orange |
| winter    | white snow, turquoise ice | red           | green      | red    |
| halloween | dark purple cobbles       | orange        | pale green | green  |

- No two skins of a set, and not the base, share a ground color or a player color.
- In each row the ground, the player's side and the enemies are three colors far apart: units must
  read on the ground, and the sides against each other.
- The player's machine, the player's units and the code-drawn pickups share the team color.

## Get the game ready, once per game

1. **Move the colors that belong to the art into a palette.** Search the game for hex colors. A
   color that describes a picture (a team's burst colors, a sign drawn in code, a HUD pill, the
   shadow tint) goes into one `PAL` object, with the base values as defaults and `GAME_CFG.palette`
   over them. Feedback colors every skin keeps (a white flash, the danger red) stay where they are,
   unless one vanishes on a skin's ground (a pale aim glow on snow): it goes into `PAL` too.
2. **Draw the weather where it belongs.** The runtime draws `GAME_CFG.ambient` over the whole frame.
   A game with a HUD calls `PA.ambient.draw(c)` itself, after the world and before the HUD, in view
   units and outside any world transform. The runtime then skips its own pass.
3. **Rebuild and QA the base.** Both changes must leave the base build exactly as it was. Copy the
   accepted `qa/` and `dist/` first. Then prove it: the same checks pass, both bots end the same way
   at the same times, and each `qa/story_*.png` matches the accepted one side by side. A visible
   difference changes the accepted ad: show it to the user, unattended report it.

## How a skin is stored

```
skins/
  winter/
    skin.json          what the skin is and what it sets
    raw/               files that replace the ones of the same name in assets/raw/
      plate.png
      blue_sheet.png
```

```json
{
  "label": "Winter",
  "window": "1 December to 28 February",
  "note": "Snow on the platforms, ice on the sea, falling snow.",
  "cfg": {
    "clearColor": "#4f7fa6",
    "ambient": { "kind": "snow", "density": 1 },
    "theme": { "button": ["#ff5a5a", "#c81e1e"], "bannerPlate": "rgba(20,70,40,0.86)" },
    "palette": { "shadow": "#2c4a78" }
  },
  "manifest": { "blue": { "height": 104 } },
  "art": { "plate.png": { "of": "assets/raw/plate.png", "job": "job_...", "asset": "asset_..." } }
}
```

- `raw/` holds only what changes, under the same file name as the base file. The base manifest then
  cuts it exactly as it cuts the base file. A sound or the music is replaced the same way.
- `cfg` merges into `window.GAME_CFG`. The cell's own `cfg` in `variants.json` goes on top.
- `manifest` overrides manifest entries by name, for the rare sheet that needs another cut.
- `art` records where each file came from. Copy the same lines into `notes.md`.
- `window` is the dates a seasonal skin should run. Put it in the hand-over: a holiday ad still
  running a month later is a mistake no network catches.
- `ambient.kind` is one of `snow`, `rain`, `leaves`, `petals`, `embers`, `fireflies`, `confetti`. It
  draws at most 160 particles and no sound. Keep `density` at 1 or below over small text.

A skin is a cell of `variants.json`, next to any other cell:

```json
{
  "skin_check": { "pairs": [["blue", "red"]], "plate": "bg" },
  "variants": [
    { "name": "winter_en", "skin": "winter", "note": "winter reskin" },
    { "name": "winter_fr", "skin": "winter", "lang": "fr" }
  ]
}
```

A cell may also carry `"cfg"` (overrides of `GAME_CFG`) and `"lang"` without a skin: `variants.py`
builds any cell.

## Make the art

Edit the base art; never generate from nothing. Pick the edit model the base art was made with
(`recommend` for `img2img`, per [scenario-assets.md](scenario-assets.md)), with the base file as the
reference, at the same pixel size and the same background setting. `dry_run` each payload and state
the sum first; unattended, run them only within the build's stated budget, else report and stop.
When the budget cannot cover every layer, spend it on the plate first, then the player's units, then
the enemies. The palette, `recolor.py` and the weather cost nothing.

**A plate.** Say what must not move before saying what changes, then name a new material for each
structure:

> Edit this mobile game background plate into a [Halloween world] with completely different colors.
> Keep exactly the same camera, perspective, framing and composition: every edge of [the structures]
> stays in exactly the same position, size and shape. Change all the materials and colors: [the play
> surface] is [dark purple cobblestones], clearly [purple] and not gray, evenly lit so small
> characters read on it; [the surroundings] become [a green swamp]. [Dressing] sits on [the outer
> platforms] only. Nothing sits on [the play surface]. No characters, no text, no UI.

- "Change only the lighting" returns the same surface in another light. Name the material.
- Keep dressing (snow drifts, pumpkins, lanterns) off the play surface.
- At night, ask for the play surface to stay lighter than its surroundings. Sprites are not relit.

**A character sheet:**

> Edit this sprite sheet for a [winter] version of the game. Keep the [4 by 2] grid on a fully
> transparent background, and keep every character in exactly the same cell, pose, view, position
> and size. [Add the same small hat to all 8 characters, without making the character taller | In
> every cell draw the same small kitten in the pose of the character there now]. The legs and arms
> keep their run-cycle poses. No grid lines, no text, no shadows.

- Ask for clothing that makes the figure no taller or wider: the game scales a sprite by its frame.
- Never give one team the other team's color through an accessory.
- Describe the views and the cycle again. The edit keeps poses only when told.

**A sheet of props:** name every object and its place, then give each its own clause. The player's
machine keeps its outline. A sign keeps its panel flat and plain where the game writes on it.

**A color change needs no job.** `recolor.py` moves one hue family to another and keeps the shading:

```bash
python3 "$SKILL/scripts/recolor.py" in.png out.png --from blue --to green --sat 1.25 --val 0.8
python3 "$SKILL/scripts/recolor.py" props.png out.png --from blue --to red --box 0,0,560,512 # one object of a sheet
```

It is exact on glossy single-color art and poor on skin, wood and anything with many hues. Tune
`--sat` and `--val` by eye, and write the command in `skin.json`.

**A sheet cut as a fixed grid** may come back on another canvas, and the grid then cuts through the
figures. Put it back on the base grid, one scale for all frames, each figure's feet where the base
figure's feet are:

```bash
python3 "$SKILL/scripts/align_sheet.py" base.png edited.png 8 2 --out skins/winter/raw/boss_sheet.png
```

Look at every image before using it: the base and the skins side by side, sheets on gray.

## Build and check

```bash
python3 "$SKILL/scripts/variants.py" "$P" --networks all # every cell: its assets, the build, QA
python3 "$SKILL/scripts/skin_check.py" "$P"              # each skin against the base
```

`--networks` takes the same list as `build.py` (`meta,mintegral`); the `web` page QA loads is always
built. `variants.py` builds each cell in `variants/<project>-<cell>/`, a mirror of the project that
links its files and never edits them. A skin with art gets its own `assets/`, run through
`prep_assets.py`. Per cell it runs the QA runs a cell can change; `--full-qa` runs them all. It
writes `variants/summary.md`.

`skin_check.py` compares each skin cell with the base build and fails on:

- `same_sheets`: a reskinned sheet has the same animations, views and frame counts. A declared sheet
  that `sheets.js` lacks fails;
- `same_size`: each sprite frame and each cut-out keeps its proportions within 15%. A cut-out named
  in `skin.json` `"size_ok"`, with the reason and what compensates, becomes a warning;
- `same_layout`: a plate keeps its structure, with the base picture's edges where they were;
- `same_game`: the careful bot and the careless bot end as in the base, and the careful run is
  within 15% of its length. A base or cell without both runs fails: a `--no-qa` build cannot pass;
- `teams_apart`: each pair in `skin_check.pairs` stays 40 degrees of hue or 25 points of lightness
  apart. A pair names web images, or `palette:<key>` for a color drawn in code
  (`["palette:team", "palette:enemy"]`). A name it cannot find fails.

It warns with `stands_out` when a sheet reads against the plate neither by lightness nor by color.
It writes `variants/skin_check.md` and `variants/skins.jpg`: the base and every skin at the same
storyboard moments. Look at that image yourself. The checks cannot see a pumpkin where the hint
points, weather that hides the hook line, a hint or aim line drawn in code that vanishes on the new
ground, or a hat that reads as the other team.

## Hand-over

- One bundle per skin in `variants/<project>-<cell>/dist/`. The build stamp names the cell and the
  skin. Analytics events carry only the build id and the cell, so map a cell to its skin with
  `variants/summary.md`.
- `variants/summary.md`, `variants/skin_check.md` and `variants/skins.jpg`.
- In `notes.md`: each skin's files with their job ids, which layers changed, what stayed and why,
  each seasonal skin's run window, and that restyled characters need the owner's approval.

## Mistakes seen

- **A skin that only changes the background and adds hats.** It reads as the same ad.
- **Every layer changed, same colors.** Write the color plan first.
- **Dressing on the play surface,** which changes what the viewer thinks is passable.
- **A night that hides the units.**
- **A skin with its own game code.** It misses the next fix to the base.
- **Team colors crossed** by a holiday accessory.
- **A holiday skin with no run window** in the hand-over.
- **A restyled logo.**
- **A grid sheet used as the edit returned it,** on another canvas.

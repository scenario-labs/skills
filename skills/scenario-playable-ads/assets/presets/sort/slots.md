# Sort puzzle preset: asset slots

Every slot is in `assets/manifest.json` and named in `config.json` (`images`, `sounds`). Make each
one from the client's recording (see the skill's `references/scenario-assets.md`): export the
sharpest key frames, upload them, and run an instruction-editing image model (pick it with
`recommend`) with the frames as references. Add to every prompt: "the frames are small and a little
soft: redraw at full detail, same design". Write the frame(s) each slot was made from in its
manifest entry as `"from"` (and in `notes.md`): a network build refuses a slot without one, and an
element no frame shows is not in the game, so it leaves the level instead of getting a slot.

**No sheets.** Pieces, containers, the lid, the mascot and the HUD are stills; every motion (lift,
hop, the train, the pour, the lid drop, the pop, the hidden piece's flip, the ice and the lock) is a
tween in code (`references/sprite-motion.md`, "Does it need a sheet?": sort needs none).

Placeholders for every slot:
`python3 $SKILL/scripts/preset_placeholders.py <project> --font <font>`.

## The plate

| Slot | File                   | Size        | Prompt template                                                                                                                                                                                                                                |
| ---- | ---------------------- | ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bg` | `assets/raw/plate.png` | 1152 x 2048 | Edit of the clearest frame: "REMOVE every <container>, every <piece>, the mascot, every effect and the whole HUD. KEEP the backdrop and the table or counter. The center of the scene must be empty. Same camera, same colors, same lighting." |

The board is laid out by the engine (`world.top` / `world.bottom`, the level's `layout`), not traced
on the plate: set `world.bottom` to the table edge the containers stand on.

## Pieces (stills)

| Slot                            | Max px | Prompt template                                                                                                                                                                                                                                              |
| ------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| one per color (`jr`, `jy`, ...) | 128    | Transparent sheet from frame <t>: "exactly the <piece> from the reference, one per color: <colors>. Same shape and size in every cell, only the color changes; front view, no shadow, no text." Cut each cell with `"blob": n`; set `colors.<letter>.image`. |
| `nut` (or any `piece.image`)    | 160    | One piece, light gray: "the <nut> from frame <t>, front view, plain light gray, no color, transparent background". The engine tints it per color (`colors.<letter>.hue`), so a game with eight colors needs one slot.                                        |

The piece's drawn size is the container kind's `piece` [w, h] (times `piece.size`): match the
still's aspect to it. Hidden pieces ("?") are the same still grayed in code; liquid layers are drawn
in code (no slot).

The tint darkens the gray still: a mid-gray `nut` comes out duller than the recording. Brighten it
locally until its lightest face is near white (Pillow's `ImageEnhance.Brightness`; no new job), and
say so in `notes.md`.

## Containers (stills, always)

| Slot                              | Max px | Prompt template                                                                                                                                                                                                                                                                      |
| --------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `bolt` (or any `container.image`) | 360    | "the <bolt / tube / shelf> from frame <t>, empty, front view, full, transparent background". Drawn at the kind's natural size (`w` x `pad + capacity x step + head`): make the still at that aspect. `container.front` is an optional overlay drawn over the pieces (a glass front). |
| `lid`                             | 200    | "the lid that closes a completed <container> in frame <t>, front view, transparent background". `container.lid: null` for none.                                                                                                                                                      |

Every container is a still from the recording: `container.image` (the empty container) and, for
glass, an optional `container.front` (the glass front alone, drawn over the pieces). In an earlier
build one glass sprite never matched the recording's glass: cut the back and the front as two stills
from the same frame. `container.image` is core: a sort game whose recording shows no container is
not this preset.

## Mascot, HUD, boosters

| Slot                     | Max px | Prompt template                                                                                                                                                                                                                                            |
| ------------------------ | ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `mascot`                 | 300    | "The <mascot> from frame <t>, full body, happy, transparent background." Its cheer is a jump and squash in code. `mascot: null` for none.                                                                                                                  |
| `coin`                   | 64     | A crop of the HUD frame (`"crop"`, `"mask": "ellipse"`), about 45 px, no baked number.                                                                                                                                                                     |
| booster icons (optional) | 128    | Crops of the recording's tray buttons, numbers painted out; name them in `boosters[].icon`. Without one the label is drawn.                                                                                                                                |
| `logo`                   | 560    | The client's logo (`intake/logo.png`, `"key": true`). **No logo supplied:** generate one (transparent background, a frame as style reference), point `src` at `assets/raw/logo.png` and remove `key` and `key_tol`: keying cuts lines through its letters. |

Planks, the progress panel, MOVES and timer pills, banners, callouts, confetti, ice and locks are
code.

## Sound and font

| Slot          | Length       | Prompt template                                                                                                                   |
| ------------- | ------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| `pick`        | 0.4 s        | "a soft squishy pick-up pop, game UI, no reverb tail" (also the reveal and thaw, pitched up)                                      |
| `drop`        | 0.5 s        | "a satisfying <jelly bloop / metal clink / glass clink> landing", played once per move, pitched up for longer runs                |
| `complete`    | 1.6 s        | "<container> complete: lid, pop and a bright chime"                                                                               |
| `error`       | 0.6 s        | "a soft cartoon spring bounce for a move that is not allowed"                                                                     |
| `win`, `fail` | 2.5 s, 1.5 s | "short level-clear fanfare"; "so close, descending sting". Boost quiet takes with `boost_db`.                                     |
| `music`       | 30 s loop    | "<mood of the recording> loop, starts at full groove on the first beat, no intro, no outro"                                       |
| `font`        |              | an OFL font from the skill's `assets/fonts/` near the recording's HUD (Lilita One for chunky rounded type), subset by prep_assets |

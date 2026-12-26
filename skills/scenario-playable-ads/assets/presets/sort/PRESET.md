# Sort puzzle preset

Tap a container, then another: the top run of one color moves over (ball, jelly, water, nut, card or
fruit sort). A new sort playable is built by filling `config.json` and making the assets in
`slots.md`, not by writing a new `game.js`. `config.example.json` holds two boards, the group move
included (a tap on a run and a tap on a target move the whole same-color run, with one sound).

## Start a project

```bash
SKILL="<path to the skill>"
P="<new project dir>"
# one chain: a failed copy stops it, so no half-made project goes on to the scripts
mkdir -p "$P/runtime" && cp -Rn "$SKILL/assets/presets/sort/." "$P/" &&
  cp -n "$P/config.example.json" "$P/config.json" && cp "$SKILL/assets/runtime/runtime.js" "$P/runtime/"
python3 "$SKILL/scripts/preset_placeholders.py" "$P" --font "$SKILL/assets/fonts/lilita-one/LilitaOne-Regular.woff2" # until the real assets exist
python3 "$SKILL/scripts/prep_assets.py" "$P"
python3 "$SKILL/scripts/tune.py" "$P" # writes difficulty.spare into config.json
python3 "$SKILL/scripts/build.py" "$P" --networks all
# while placeholders remain only a test build runs: add --draft (never delivered). A delivered build needs
# every image made from the recording, its frame in the manifest entry's "from" ([qa-checks.md](../../../references/qa-checks.md), "What `build.py` refuses")
python3 "$SKILL/scripts/qa.py" "$P" --speed 2
```

`build.py` inlines `config.json` as `window.PRESET_CONFIG`, and the `{{asset}}` tokens inside it.
Store links, font and colors stay in `src/index.src.html`.

## How the ad plays (every config)

- **Never autoplay.** Before the first touch the board waits, alive: the solver's first run hops and
  glows, its target pulses, pieces breathe and blink, the hook pops in, and the hand loops tap-tap
  on that move. Nothing ever moves a piece for the player.
- **The hint hand always points at a move from the solver**: after 2.5 s without input, the solver's
  next move (or the best target for a lifted run); at the last move, that move.
- **One solver for everything.** A BFS on the state (one string per container) drives the hint, the
  move limit (optimum + `difficulty.spare`, tuned so the optimum leaves 40 to 70% of the moves: a
  person plays half as fast as the bot and wastes a few). A MOVES count the recording shows is the
  game's, not the ad's: keep the tuned limit and write both in `notes.md`. Then the last-move
  moment, the generator and the honest result text: "SO CLOSE! 1 jelly left!" only when one move
  remains, else "NICE TRY! 3 jars to go!"; "TIME'S UP!" for a timer or the round cap.
- **Three endings:** the level's own ending (all sorted / move limit / timer), the round cap 60 s
  after the first touch (`rules.roundCap`; the good bot ends at about 32 s, so a slower player still
  finishes), 10 s without input (the end card at once when nothing was moved, else one honest line
  for 1.4 s). The `result` event carries `goal` (the ending level's optimum) and `score` (how much
  of it the board covered), so `qa.py` checks that the careless run ends one move short.
- **Sound:** one `drop` per move, pitched up by how many pieces traveled (never one per piece); no
  sound repeats faster than about 3 a second. The mute button is the runtime's.
- **Sprites:** no sheets. Pieces and containers are stills from the recording (liquid layers are
  poured color); every motion is a tween.

## What the recording must show

Check this against the recording before writing any config. A **core** element the recording does
not show means this preset is not the game: pick the right genre, give the preset a part whose logic
works without it, or build from the template. Never fake it. An **optional** element the recording
does not show stays out of `config.json`; the preset works without it (and the engine also leaves
out any optional element whose art is missing, with a console warning). Everything kept gets a slot
made from its frame, named in the manifest entry's `"from"`.

- **Core:** containers (`container.image`) and pieces (one image per color, or liquid colors);
  moving the top piece or run from one container to another.
- **Optional:** the lid, the mascot, boosters, hidden, frozen and locked pieces, a second level. One
  exception: a short board gets a warm-up board before it (What still needs code).
- **Boosters:** list only the ones the recording shows, and `"boosters": []` when it shows none.
  Without the key, the default Undo, Extra and Restart appear.

## What the config controls

Anything left out takes the `DEFAULTS` at the top of `src/game.js`; objects merge, arrays replace.

| Key                | What it sets                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `world`            | plate name; `top` / `bottom`: the band the containers' bases fill (720 x 1280 units), `rowGap`, `lift` (space above a lifted piece), `bias` (where spare space goes), `hookY`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `rules`            | `roundCap`, `onto` (`same`: onto an empty container or the same color on top; `any`: anywhere with room), `maxPerRow` (auto layout), `coins`, `coinsPerContainer`, `winHold` / `loseHold` / `idleHold` / `preBanner` (seconds), `maxNodes` (BFS cap)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `feel`             | every animation time: `lift`, `hop`, `drop`, `train` (gap between pieces of a run), `pourGo` / `pourPer` / `pourBack`, `lid`, `pop`, `levelOut` / `levelIn`, `callout`, `confetti`, `shake`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `difficulty`       | `spare`: moves beyond the solver's optimum on a `moves` level (`tune.py` writes it; default 9); `timeSpare` + `secPerMove`: a `timer` level's seconds = optimum x secPerMove + timeSpare (defaults 8 and 3.2: the good bot, about 2 s a move, ends with about half the clock left)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `kinds.containers` | the container kinds table (see below); override any number, or add a kind (its look is always `container.image`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `kinds.pieces`     | the piece kinds table (see below)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `container`        | `kind`, `capacity`, `image` (a still; else the kind's code drawing), `front` (an overlay over the pieces), `lid` (a still for completed containers, `null` for none), `size`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `piece`            | `kind`, `image` (one gray still tinted per color, optional), `size`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `colors`           | letter -> `{hue, image}`: the letters used in boards; `image` = a still for that color, else `piece.image` tinted with `hue`, else a code disc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `levels`           | played in order. `board: ["GGYY", ...]` (bottom first, `""` = empty, a lowercase letter = a hidden piece of that color) or `generate: {colors, keys, empty, optimal: [lo, hi], minMulti, hidden, seed, tries}` (the first `colors` letters of this config's own `colors`, or `keys`; no board in range is a load error); `layout: [4, 3]` (containers per row, any number of rows: `[2, 2, 2, 2, 2]` is five rows of two) and `rowShift`, or `positions: [[x, base], ...]` (one per container, measured on the plate in 720 x 1280 units: split groups, two columns, an arc) with an optional `scale`; `ending`: `sorted`, `moves` (`moves`: a fixed limit, else optimum + spare) or `timer` (`time`); `frozen: [{at: [container, slot], until: n}]`, `locked: [{c, after: n}]` (open once n containers are complete); `label` (the level plank), `intro: {text, sub}` (the banner between levels) |
| `boosters`         | left to right: `undo` (`charges`), `restart`, `extra` (one empty container, once per level; a booster never opens the store, even when the source's does); `icon` = an image slot; `[]` = none, no key = all three                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `mascot`           | `{image, x, y (negative = from the bottom), h}` or `null`; cheers on every completion                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `text`             | every line shown, with `{n}`, `{piece}`, `{pieces}`, `{container}`, `{containers}` filled in: hook (one or two lines), promise (untouched end card), win, close, nice, timeUp, outOfMoves, stuck, lastMove, left / oneLeft, toGo / oneToGo, callouts, stat labels, booster labels                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `theme`            | ink, plank, panel, button, hook / win / lose colors, dim, glass, ring, confetti                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `hud`, `endcard`   | coin slot, which HUD parts show; end-card logo and its max height                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `images`, `sounds` | slot name -> `{{file}}` token                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `tune`             | `tune.py`'s knob: `{path: "difficulty.spare", bot: "active", lo: 24, hi: 4, target: [0.4, 0.7]}`: the good bot's margin is the share of the moves left . More spare is easier, so `lo` (the easy end) is the larger number; the bisection works the same way. The careless bot needs no knob: it wastes moves while the level can still be won, so it always ends one move short. On a `timer` level, tune `difficulty.timeSpare` the same way (`bot: "active"`, target `[0.4, 0.7]`, the share of the level's seconds left)                                                                                                                                                                                                                                                                                                                                                                       |

### Part tables

| Table                                    | Entries                                                                                                                                                                        | Each sets                                                                                                                                                                                                                                    |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| container kinds (`kinds.containers`)     | `jar`, `tube`, `bottle`, `bolt` (for nuts), `shelf` (horizontal)                                                                                                               | `shape` (jar / tube / bottle: the outline for the glow and the liquid; the look is `container.image`), `w`, `step` (one piece), `pad`, `head` (space above the top piece), `piece` [w, h], `r`, `neck`, `orient` (`h` = pieces side by side) |
| piece kinds (`kinds.pieces`)             | `ball` (jelly), `liquid` (layers), `nut`, `card`, `fruit`                                                                                                                      | `motion` (`hop`: rise, arc, drop, a run as a train; `pour`: the container tilts over the target), `breathe`, `blink`, `spin`, `tilt`                                                                                                         |
| move rules (`parts.rule` + `rules.onto`) | `run` (the top run moves together, as many as fit), `single` (one piece at a time); `onto`: `same` or `any`                                                                    |                                                                                                                                                                                                                                              |
| special pieces (per level)               | hidden (`?`, lowercase in the board: shows when it reaches the top, breaks a run), frozen (`frozen`: cannot move until n containers are complete), locked container (`locked`) | all in the solver's state, so hints and the generator respect them                                                                                                                                                                           |
| boosters (`boosters`)                    | `undo`, `restart`, `extra` (adds a container)                                                                                                                                  | `charges`, `icon`                                                                                                                                                                                                                            |
| levels (`levels`)                        | fixed (`board`) or generated (`generate`: random fill the solver accepts, guaranteed solvable, optimum in a range, at least `minMulti` group moves)                            |                                                                                                                                                                                                                                              |
| endings (`levels[].ending`)              | `sorted`, `moves`, `timer`                                                                                                                                                     | the scripted near-fail: MOVES = optimum + spare, so a player who wastes moves ends one short                                                                                                                                                 |

## Parts you can swap

The engine is five parts; `config.parts` names one of each. To swap one, register it in
`src/parts.js` (included before `game.js`) and name it in the config: the rest of the engine is
untouched. Each part gets `api` (`api.G` is the live state, `G.st` one string per container;
`api.solve`, `api.legal`, `api.apply`, `api.count`, `api.move`, `api.select`, `api.putBack`,
`api.tap`, `api.contAt`, `api.finish`, `api.hint`, `api.world`, `api.fx`).

| Part     | Default                                                                    | Contract                                                                                                                | Other built-in                                                          |
| -------- | -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| `input`  | `tapTap` (tap source, tap target; tap it again or empty space to put back) | `{down(x, y, api), move, up, cancel?, drawHint(c, hint, api)}`                                                          | `drag` (press a container, drag, release on the target; the hand drags) |
| `rule`   | `run`                                                                      | `{count(st, i, j, ctx) -> pieces moved, legal?(st, i, j, ctx)}`; the solver uses it too                                 | `single`                                                                |
| `level`  | `standard`                                                                 | `(levelDef, api) -> {board, frozen, locked}`                                                                            | (a fixed board, or the built-in generator)                              |
| `payoff` | `lidPop` (lid drops, pop, confetti, coins, callout, mascot cheer)          | `{complete(i, api), win(api)}`                                                                                          | `sparkle` (no lid: glow and sparkles)                                   |
| `win`    | `level`                                                                    | `(api) -> null, {result: "win"} (level sorted; the engine goes to the next level or the win) or {result: "close", why}` |                                                                         |

`window.PRESET_PARTS.endings` and `.boosters` add entries to those tables (an ending is
`{init(level), check() -> null or why}`; a booster `{label, enabled(b), run(b, api), badge?}`).

## What still needs code

- A goal other than sorting every container (clear N containers, collect a target color, match-3 on
  a shelf where three alike vanish): a `win` part, and for match-3 a `rule` part plus a clear step
  in the payoff.
- Pieces that change color, bombs that count down, containers that move or rotate, conveyor feeds of
  new pieces: new state and a new `rule` part (the solver follows the rule part, so the hint stays
  honest).
- Tap a target and let the game choose the source, or tap a piece in the middle of a stack: an
  `input` part.
- More than about 6 colors in a generated level: the BFS slows (7 colors, 9 containers: 3 to 10 s at
  load). Give a fixed `board` instead (search it offline with the same rules), or raise
  `generate.optimal`'s range.
- A board that does not fit one screen (scrolling shelves, a camera): a full build.
- A board whose optimum is under about 12 moves ends the good bot's run before 33 s
  (`active_length_33_52s` fails; a 10-move board ended at 22.7 s). Put a warm-up board before it, as
  `config.example.json` does, from the same pieces and containers, and say in the brief that the
  recording shows no warm-up.
- A board whose optimum is over about 15 moves does not fit the ad: the good bot needs about 2 s a
  move and must end near 35 s, inside the cap (a 22-move, 8-color board ran into it): give the ad a
  smaller board than the recording's level and say so in the brief.
- A new container look: a still in `container.image` (plus `container.front` for a glass front over
  the pieces).

## The round cap is longer than the skill's rule

`rules.roundCap` is 60 s, above the 35 to 45 s cap SKILL.md gives. The good bot's end card still
lands at about 35 s. The longer cap lets a slower player finish, and lets the careless bot end one
move short by its own moves, not by the clock. With `"roundCap": 45` the build still passes QA, but
the careless run ends on "TIME'S UP!" at the cap. Choose with the user, and write the choice in the
brief. Unattended, keep 60 s and say so.

## What was run

Run on 11 December 2026 from this skill's copy in headless Chromium, in a fresh project with
placeholder stills, `tune.py` then `build.py --networks all --draft` and `qa.py --speed 2`:

- **Example** (LEVEL 24, optimum 11): `tune.py` converged with `spare` 9 (20 moves). QA 106 of 106.
  The good bot won with 45% of the moves left, end card at 35.6 s. The careless bot ended one move
  short (`score` 10 of `goal` 11), end card at 53.2 s. The Meta file is 338 KB.
- **`variants/nuts-bolts-hidden-moves.json`** (nuts on bolts, a generated main level, one hidden
  nut, the sparkle payoff), rerun on 13 December 2026 once a generated level drew the config's own
  colors: `spare` 9. QA 106 of 106, once long banners and callouts were fitted to the view. The good
  bot won with 41% of the moves left, end card at 39.5 s. The careless bot ended one move short at
  56.9 s, 3 s before the cap: a main level with an optimum over 13 needs a smaller board.
- Untouched, both reach the end card at 10 s.

Smoke-checked earlier without the full QA (the good bot to the end, no console errors): liquid in
tubes with drag input, a frozen layer, a locked tube and a timer ending; cards on shelves with the
single-piece rule and undo; five rows of bottles (`layout: [2, 2, 2, 2, 2]`).

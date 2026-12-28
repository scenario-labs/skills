# Variants, build stamps and packing

## Why variants

A playable in a paid campaign is judged on cost per install, and nobody can predict which cut wins.
Studios ship a grid of cuts (hook, colors, CTA timing, language, length) and let the network move
spend to the best one. Ads also wear out with the same audience, and fresh cuts keep a campaign
going without a new game.

Skip variants for a pitch, a showcase or a first concept test: one strong build is enough. Offer
them when the user says the ad will run in a paid campaign. Unattended, make none unless the task
asks for them.

## How

1. Copy the template's `variants.example.json` to the project as `variants.json`, one entry per
   cell:

   ```json
   {
     "variants": [
       { "name": "promise_en", "lang": "en", "note": "control" },
       {
         "name": "challenge_en",
         "lang": "en",
         "cfg": { "strings": { "en": { "hook": "ONLY 5% POP {goal}!" } } },
         "note": "challenge hook"
       },
       {
         "name": "nopill_en",
         "lang": "en",
         "cfg": { "ctaPolicy": { "pill": false } },
         "note": "end card CTA only"
       }
     ]
   }
   ```

   - `cfg` merges into `window.GAME_CFG` the moment the page assigns it, objects key by key, so game
     code that reads its settings at load sees the cell's values. In the template, `hook` is the
     line on the waiting screen and `promise` the end card's title: a hook test overrides `hook`.
   - `preset` merges into a preset's `config.json` before it is inlined: wave sizes, a color theme,
     the ending, the level's length.
   - `lang` picks the string table ([localization.md](localization.md)).
   - `skin` names a whole reskin of the same game ([variations.md](variations.md)).

2. Run `python3 "$SKILL/scripts/variants.py" "$P"`. Each cell is built in
   `variants/<project>-<name>/`, a mirror that links the project's files, and goes through `qa.py`.
   Read `variants/summary.md`: one row per cell with its build, its QA score and the build id of
   each network file.
3. Hand over each cell's files from `variants/<project>-<name>/dist/<network>/`. A ZIP is already
   named `<project>-<name>-<network>.zip`. An HTML file is `index.html`: rename it
   `<project>-<name>-<network>.html`, or two cells' files overwrite each other.

A cell may change the hook line, the end-card tease, colors and theme art, the language, the CTA
policy, and the level's length or difficulty. It may not change the mechanic: a cell that needs
another verb is another game.

**Tune per cell.** A preset cell that changes difficulty or length gets its own run after
`variants.py` has built it: `tune.py "$P" --variant <name>`, on the base project. It builds and
plays that cell's own folder, writes no `config.json`, and prints the tuned values as a `"preset"`
for that cell's `variants.json` entry; then rerun `variants.py`, which also rebuilds the cell's
`dist/web` that tuning replaced. Without `--variant`, `tune.py` refuses to write a cell's
`config.json`: it is the base project's, linked or copied. QA's play-length and near-fail checks run
per cell and catch one that drifted.

## Build stamp

Every file carries `window.PA_BUILD = {id, skill, game, variant, network, date}`. `id` is a hash of
the build's inputs (the game page, the cell's whole `variants.json` entry, its `cfg` included, and
the orientation), then the variant and the network: `21500440af-promise_fr-meta`. Two cells never
share a hash unless their entries are identical. The runtime adds `id` to every analytics event
([analytics.md](analytics.md)).

- `id` names the inputs, not the exact file: a rebuild of the same inputs on another day keeps the
  `id` and changes `date`.
- List the ids handed over in `notes.md`, from `summary.md`, so a live ad's events trace back to its
  inputs.
- When the exact file must be traced, also record each delivered file's SHA-256 in `notes.md`.

`qa.py` checks the stamp as `build_stamp_names_network`.

## CTA policy

`cfg.ctaPolicy` is optional, per cell:

- `pill: false`: no in-play CTA pill. The end card keeps its button.
- `storeOpenCap: n`: after `n` store opens, further CTA taps do nothing and emit `ctaCapped`, and
  the store buttons look disabled.

The first-tap rule and the wait for a first move on the strict networks hold whatever the policy
says ([networks.md](networks.md)). Redirect-after-N-moves is not offered: no network spec read for
this skill confirms it is allowed, and it takes the choice away from the viewer.

## Packing (`build.py --pack`)

Media in a playable is already compressed, so packing does not shrink it. Code is not: three.js
compresses to about a quarter. `--pack` deflates every included script into one base64 blob that
`DecompressionStream` unpacks at load.

- On the 2D template, whose code is small, it saves little. On a 3D build near Meta's 2 MB HTML cap
  it is the difference.
- It needs `DecompressionStream`: iOS 16.4 or later, Chrome 80 or later. Older devices get a console
  error and no game, so it is opt-in. Use it when a 3D build is over a cap, and say so in
  `notes.md`.
- QA runs on the packed files like any other build.

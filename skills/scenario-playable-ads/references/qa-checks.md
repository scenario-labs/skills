# QA checks, build refusals and the game contract

`qa.py` drives the built files in headless Chromium through Playwright, inside a fake container per
network. A fake container proves the wiring, not the network's own validator: test in each network's
preview tool (see [networks.md](networks.md)).

## Base checks

| Check                                        | Rule                                                                          |
| -------------------------------------------- | ----------------------------------------------------------------------------- |
| `hook_moves_without_input`                   | at least 3% of pixels change between 0 s and 1.5 s with no input              |
| `audio_off_before_first_touch`               | no `AudioContext` before the first tap                                        |
| `mute_button_toggles_without_starting`       | the mute button toggles all sound and is not the first touch                  |
| `idle_reaches_endcard`                       | an untouched viewer reaches the end card                                      |
| `idle_never_autoplays`                       | untouched, `qa().progress` exists and stays 0 until the end card              |
| `idle_timeout_endcard_by_15s`                | untouched, the end card shows within 15 s                                     |
| `touch_once_then_idle_reaches_endcard`       | one tap at 0.8 s, then nothing: the idle timeout or the cap ends it           |
| `touch_idle_line_at_most_1_5s`               | that run's `result` line holds at most 1.5 s before the end card              |
| `replay_restarts_game`                       | Replay changes at least 15% of the screen, and no end card returns within 3 s |
| `active_wins`, `active_length_33_52s`        | `qa_bot.active` wins, end card at 33 to 52 s                                  |
| `fail_path_loses`                            | `qa_bot.fail` plays badly and does not win                                    |
| `fail_path_ends_close`                       | the fail run's `result` reaches 75% of `goal`: one step short, not a wipeout  |
| `hold_path_does_not_lose`                    | `qa_bot.hold` (optional) holds one position from first touch and wins         |
| `cta_{meta,google}_{endcard,pill}_calls_...` | 4 checks: both buttons call the network's CTA                                 |
| `zero_network_requests`, `no_console_errors` | across every run                                                              |
| `meta_size_ok`, `google_size_ok`             | 2 MB HTML for Meta, 5 MB ZIP for Google                                       |

## Per-network checks

Run for every network built into `dist/`, on top of the base 19:

| Check                                     | Rule                                                                                            |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `cta_{net}_{endcard,pill}_calls_{api}`    | the exact CTA call of that network, from both buttons                                           |
| `cta_{net}_first_tap_never_opens_store`   | applovin, unity, mraid, ironsource, chartboost: the first tap opens nothing                     |
| `cta_{net}_pill_waits_for_first_move`     | the same five: the pill opens nothing until one tap on the play area                            |
| `cta_mintegral_load_calls_gameReady`      | plus `..._endcard_signals_gameEnd` and `..._replay_signals_gameRetry`                           |
| `cta_liftoff_endcard_posts_complete`      | Liftoff gets `complete` at the end card                                                         |
| `gate_{net}_nothing_runs_before_viewable` | applovin, unity, mraid, mintegral, ironsource, chartboost: no clock, no audio, no tap before go |
| `gate_{net}_runs_after_viewable`          | plus `..._pauses_when_hidden` (clock and sound) and `..._resumes`                               |
| `{net}_size_ok`                           | the deliverable is under that network's cap                                                     |
| `package_ok_{net}`                        | ZIP targets hold `index.html` at the root; pangle also `config.json`                            |

With `cfg.ctaPolicy.storeOpenCap: 1` and the pill on, the pill spends the page's only store open.
`qa.py` then does two things:

- `cta_{net}_store_cap_holds`: a tap on that page's end card button makes no second store call.
- It opens a fresh page for `cta_{net}_endcard_calls_{api}`, where the button must open the store.
  Console errors, network requests and analytics count on both pages. Every other check reads the
  first one.

## Funnel, language, text and layout checks

Run on every build, on top of the base and per-network checks. On the template with all eleven
targets the total is 120 checks.

Analytics and the build stamp:

- `analytics_funnel_active`: the active run tracks `load`, `viewable`, `first_touch`, `win` and
  `endcard`, each once, and `midway` once when the round lasts past `cfg.analytics.midwayAt` (18 s
  after the first touch by default), at most once otherwise.
- `analytics_near_fail_tracked`: the fail run tracks `near_fail` once.
- `analytics_idle_timeout_tracked`: the untouched run tracks `idle_timeout` and no `first_touch`.
- `analytics_cta_sources_tracked`: each CTA run tracks `cta` with the sources `pill` and `endcard`,
  or `endcard` alone when `cfg.ctaPolicy.pill` is `false`. The `cta_{net}_pill_calls_*` checks then
  pass with no pill to call.
- `analytics_{meta,moloco}_logs_game_load`: the fake container saw `FbPlayableAd.logGameLoad()`.
- `build_stamp_names_network`: every built file carries `PA_BUILD` with a real id and its own
  network.

Languages, only when `cfg.strings` holds tables:

- `no_missing_strings`: no run emits `missingString`.
- `lang_<code>_picked`: each language forced by QA is picked. Read `qa/lang_<code>.png` once.
- `lang_<code>_no_default_language_text`: in a non-default language, the idle, active (win), and
  fail end cards draw no word of the default table or of the runtime's English.
- `lang_<code>_text_inside_view`: no text runs past the screen edge on the opening frame or on the
  idle, active, and fail end cards.
- Both fail when any of that language's runs never reaches its end card.

Text and layout:

- `no_text_overlap_in_play`: no two texts cover each other at one place in three or more of the
  once-a-second samples of the active run. `report.json` lists them as `text_overlaps_in_play`.
- `endcard_no_text_overlap`: the same on the end card, 1 s after it opens.
- `endcard_hero_clear_of_stats_and_button`: the end card's hero image touches neither the stats
  panel nor the button.
- `text_inside_view_in_play` and `endcard_text_inside_view`: no text runs more than 4 px and 3% of
  its width past the screen edge. Fit titles with `PA.draw.text(..., {maxW})`.
- `labels_not_buried_under_sprites`: no text is more than 35% covered by sprites drawn after it, in
  three or more samples.
- `hud_numbers_move_in_play`: a number drawn in one place for most of the active run changes at
  least once before the result. Draw a number that is meant to stay (a price, a cost) with
  `{fixed: true}`.
- `tall_screen_no_seam`: the 19.5:9 view (`qa/view_tall.png`) has no full-width break in its top or
  bottom fifth. Fill the bands around a fitted world with `PA.draw.plate`.

Storyboard frames with a `"best"` trigger:

- `story_<name>_payoff_on_screen`: the best score in the frame's window beats its `"min"`. A beat
  whose trigger never fires fails it.
- `story_<name>_banner_clear_of_payoff`: `qa()` gives `payoffRect` (`payoffRects[<payoff>]` for a
  beat that names its payoff), and no banner covers more than 25% of it.
- `story_beats_score_own_payoff`: when `qa()` returns `payoffs` with two or more names, every
  `"best"` beat names its own with `"payoff": "<name>"`.

Texts are tracked only when drawn with `PA.draw.text` or a helper that uses it, and sprites only
through `drawImage`. Raw `fillText` and shapes drawn with paths are not seen. The tracking runs in
QA only; a shipped file never wraps the canvas.

## The QA bot (`qa_bot.py`)

- `active(snap, t)` plays well; `fail(snap, t)` plays carelessly and ends one step short, not far
  behind. A fail bot that returns `None` is the idle run again, so the losing path stays untested.
- Optional `hold(snap, t)` holds one position (for example the best lane) from the first touch and
  never moves again. `qa.py` records its run in `report["runs"]["hold"]` and flags any non-win
  result with `hold_path_does_not_lose`, since a one-lane strategy is what many viewers try first.
  The default run plays it when `qa_bot.py` defines it. Otherwise the check is absent, which is not
  a pass, and `qa.py` prints `NOTE hold: not tested`.
- Bots make the first touch themselves and may read any field of the `qa()` snapshot.
- `STORYBOARD` names frames of the active run; `STORYBOARD_IDLE` frames of the untouched run. Sample
  the hook at 0.6 s or later: the template tweens it in after 0.1 s.
- Triggers filter on event data: `{"event": "bench", "data": {"count": {">=": 4}}}`.
- A `"best"` trigger keeps the frame where the payoff peaks, instead of a fixed delay:
  `("3-payoff", {"event": "payoff", "best": lambda s: s.get("payoff", 0), "window": 1.2, "min": 0.2})`.
  `qa()` returns `payoff`, how big the payoff is on screen right now, 0 when there is none.
- A bot action `{"path": [(x, y), ...]}` is one press through several points, for word wheels and
  drawn lines.
- `PLAY_TAP = (fx, fy)` names a spot on the play area that counts as a real move, for the pill
  check. The default is (0.5, 0.55) of the view: keep the screen center free of buttons.
- `COMPARE` maps storyboard frames to recording frames for `storyboard_vs_real.jpg`.
- A level a good player clears faster can declare `ACTIVE_LENGTH = (lo, hi)`; the check is then
  named `active_length_<lo>_<hi>s`. Keep the ad itself 35 to 45 s, and never pad the level. QA times
  the end card, never the signature payoff.
- QA's times count from page load. Beat sheets and play caps count from the first touch: add the
  bot's wait before its first move (0.4 s in the template) to compare them. A play cap ends at the
  `result` event. The end card comes later, after the result's hold (3 s in the template).
- Count the cap with the second argument of `update(gd, rd)`. The first slows down in slow motion,
  so a cap counted with it ends late. `rd` is real time down to 20 frames a second: the runtime
  counts at most 50 ms per frame, so on a slower phone the cap ends late, and QA's clock with it. Do
  not switch to `Date.now()`, which keeps running while the container hides the ad.
- `qa.py --only ...` writes `qa/report_<only>.json` and leaves `report.json` alone. A 3D game's full
  run takes about 2.5 minutes (WebGL in software).

## What `build.py` refuses

- An inlined image whose manifest entry has no `"from"`, or whose `"from"` names something that is
  not a file in the project. `"from"` is the recording frame or the supplied file the image was made
  from. `--draft` skips this for a test build, which is never delivered; the `web` preview alone
  always builds.
- An image or sound still byte for byte the placeholder `make_placeholders.py` wrote (it records
  them in `assets/raw/.placeholders.json`). Replace it with a recording crop, a supplied file or a
  generated one, or drop its manifest entry.
- A prepared file in `assets/web/` that `prep_assets.py` did not write from the current source (it
  records each in `assets/web/.sources.json`). Run `prep_assets.py` again after replacing art.
- Two manifest entries writing one prepared file, or an image and a sheet sharing a name, which
  every build refuses.
- A hint hand with no source. The studio's hand is a manifest image named `hand`, its `"from"` the
  supplied file; a file dropped in `assets/web/` alone is refused. The runtime draws it 118 px tall
  with the fingertip at 27.6% across and 0.7% down: crop or pad the hand to match.
- External `src` or `href`, except `exitapi.js` on `google`, the playable SDK on `pangle`, and
  AppLovin's analytics script with `--applovin-analytics`.
- `fetch`, `XMLHttpRequest`, `localStorage` and `sessionStorage` in the game's own code.
- Emoji code points in the source.
- A deliverable over its network's size cap (exit code 1, `OVER LIMIT` in the log).
- An unknown network name.

Files the studio supplied get the same refusals, caps and checks as generated ones: `qa.py` cannot
tell them apart. Read the size estimate in `analysis/assets_inventory.md` before the first build,
and check by eye that compression did not damage the supplied art
([existing-assets.md](existing-assets.md), section 6).

## What the game must do

- Emit `result` with `{result: 'win' | 'close'}` when play ends, then `endcard`. Add `score` and
  `goal` (a boss: damage dealt and its full health) so `fail_path_ends_close` can run. A started
  round that times out holds its line at most 1.5 s; a played ending may hold its result longer.
- Emit `replay` on Replay. The runtime calls `PA.net.gameEnd()` and `PA.net.gameRetry()` by itself.
- Expose `qa()` with `phase`, `scale`, `progress`, client-coordinate targets and `cta`.
- Call `PA.net.cta(source)` for every store exit, and nothing else. `source` names the button for
  analytics; the runtime's own buttons pass `pill`, `endcard` and `side`.
- Draw every word through `PA.t(key, vars)` when the game has `cfg.strings`, and every text through
  `PA.draw.text`, so the language and text checks see it.
- Add nothing for analytics: the runtime derives the funnel from the events above and from its own
  buttons.

## After every check passes

All checks passing is the floor. Open these and fix anything unreadable, overlapping, too small or
off-model:

- `qa/hook_*.png`;
- every `qa/story_*.png`;
- the four `qa/view_*.png`;
- `qa/storyboard_vs_real.jpg`.

Each archetype build found 5 or 6 such bugs this way.

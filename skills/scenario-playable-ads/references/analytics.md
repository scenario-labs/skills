# Analytics: the funnel every build reports

Without a funnel a studio sees installs but not where viewers drop off. The runtime sends one, and
the game writes no analytics code.

## The funnel

One round, each step sent once. Replay starts a new round from `first_touch`.

| Step                | When                                                            |
| ------------------- | --------------------------------------------------------------- |
| `load`              | the runtime has booted                                          |
| `viewable`          | the container lets the ad run                                   |
| `first_touch`       | the viewer's first tap; the mute button does not count          |
| `midway`            | `cfg.analytics.midwayAt` s after the first touch (default 18)   |
| `win` / `near_fail` | the game's `PA.emit('result', {result})`                        |
| `endcard`           | the game's `PA.emit('endcard')`                                 |
| `idle_timeout`      | the end card shows and nobody ever touched                      |
| `cta`               | a store tap, with `source`: `pill`, `endcard`, `side`, `ingame` |
| `replay`, `mute`    | repeatable                                                      |

Every step carries `{event, t, network, build, variant, lang}`. The build id and the variant come
from `window.PA_BUILD`, which `build.py` writes, so a network report maps back to the exact file
([variants.md](variants.md)).

## Where it goes

The runtime calls a sink only when the container defines it, so the ad makes no request of its own:

- **`meta`, `moloco`:** `FbPlayableAd.logGameLoad()` at load, `logLevelComplete(step)` at the result
  (`win` or `near_fail`), `logButtonClick(source, 0, 0)` on a CTA. None of them carries the build
  id, the variant or the language: split a Meta report by the file each ad set runs.
- **`applovin`:** `ALPlayableAnalytics.trackEvent(name)` with `STARTED` (first touch),
  `CHALLENGE_SOLVED` or `CHALLENGE_FAILED` (result), `COMPLETED` (end card) and `REDIRECT` (CTA).
  The script is AppLovin-hosted and loads only with `build.py --applovin-analytics`. It is not in
  AppLovin's public playable spec: see the unconfirmed list in [networks.md](networks.md).
- **Any network:** `window.PA_ANALYTICS(event, payload)` when the page defines it, a studio's own
  hook.
- **Any network:** `parent.postMessage({source: 'playable', event, ...}, '*')` when
  `cfg.analytics.postMessage` is `true`. A CTA's own source travels as `button`. The parent is
  whatever frames the ad: the studio's page in a web embed or a test page, the network's container
  in a live placement. Say so when a studio plans to listen for it.

`cfg.analytics` is optional: `{ midwayAt: 18, postMessage: false }`.

## What the game must do

Nothing new. Emit `result` with `{result: 'win' | 'close', score, goal}` and `endcard` as the
template does, and call `PA.net.cta(source)` for any game-owned CTA, with `"ingame"` or a short name
of your own.

- The funnel reads only `result`. `score` and `goal` are for QA's `fail_path_ends_close`
  ([qa-checks.md](qa-checks.md)): measure both in one unit, like pops and the target, or moves made
  and moves needed.
- A game that emits `result` twice in a round sends one step: the first counts.

## QA

- `analytics_funnel_active`: the active run sends `load`, `viewable`, `first_touch`, `midway`, `win`
  and `endcard`, each exactly once;
- `analytics_near_fail_tracked`: the fail run sends `near_fail` once;
- `analytics_idle_timeout_tracked`: the untouched run sends `idle_timeout` and no `first_touch`;
- `analytics_cta_sources_tracked`: every CTA run tracks `cta` from the pill and the end card, or
  only the end card when the pill is off;
- `analytics_{meta,moloco}_logs_game_load`: the fake Meta container saw `logGameLoad`.

These prove the wiring in fake containers. Whether a network's dashboard shows the events is for its
own preview tool and a live test: say so when you hand a build over.

## Mistakes

- **Tracking in game code.** Call `PA.emit` and `PA.net.cta(source)`. Never call a network's logger
  directly.
- **A `midway` that lies.** It is a time mark, not a progress mark. If the genre has a real halfway
  point (the third of six waves), set `midwayAt` near the time the good bot reaches it.
- **Claiming dashboards work** when only `qa.py` ran.

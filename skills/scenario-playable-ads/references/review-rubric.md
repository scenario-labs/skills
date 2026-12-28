# The review: would a stranger play and install?

`qa.py` checks the wiring: size, containers, the store call, the mute button. This rubric checks
what makes people play and install. Run it on the built file after `qa.py` passes, and again after
every change the review asks for.

## Who reviews

A reviewer that did not make the build: a separate agent session with no memory of this one (a
subagent started with no context counts), or the user. Self-review passes everything.

- Give the reviewer each network's built file (`dist/<network>/index.html`), the last run's `qa/`
  without `review.md` and the `review-<n>/` folders, `src/` and `variants.json` when the project has
  one (T1 and T2 need them), this rubric, one line ("a stranger sees this in a feed") and any scope
  the user set, such as "the art is a placeholder".
- Ask for the verdict table only, with the frames it cites saved under `qa/review-<n>/`.
- Never give it the maker's reasoning. A reviewer told what the maker intended confirms it. Withhold
  `notes.md`, the conversation and every earlier review. Code comments may stay.
- With no second reviewer available, review it yourself and write "self-review, not independent" in
  `notes.md` and in the hand-over.

## How to play it

A screenshot of the first frame proves nothing: a build can look right and move nothing when played.

1. Drive the build to a win and to a loss with Playwright, through pointer events and the state
   `window.__qa()` exposes.
2. Check the console for errors.
3. Capture the first frame, the first touch, the middle and the end card.
4. Watch the first 3 s as a strip of frames.

`qa.py` already writes most of these: `qa/hook_*.png`, every `qa/story_*.png`, and the runs in
`qa/report.json`. It overwrites them on every run, so copy the frames a review cites into its
`qa/review-<n>/` before rerunning `qa.py`.

## The 15 checks

Score each 0 (fails), 1 (partly) or 2 (holds). A **kill** check at 0 stops the ship whatever the
total.

Hook:

- **H1, kill. The first frame is playable.** The mechanic is live with one obvious thing to tap. A
  splash, a menu, a loading bar or an unclear target scores 0.
- **H2. The first touch pays off within 1 s** with sound, motion and a number. Nothing happening
  scores 0.
- **H3. One hint, then it goes.** It leaves after the first move and returns only after 2.5 s idle
  (`PA.idle().hint`). A wall of text, or a hint that never leaves, scores 0.
- **H4. The first 3 s carry an emotion or a task:** a rescue, a race against a clock, a choice, "can
  you beat this". A neutral board scores 0.

Loop:

- **L1, kill only for "one tap, no play". The loop earns its length.** A good run plays at least 20
  s, within the play cap (35 to 45 s, or the preset's own), with something new every few seconds and
  no dead waits. One tap then the store scores 0 and kills. Many identical taps with no escalation
  score 0 without the kill. Touch count is a result, not a target.
- **L2. Every action answers** with sound, motion, a number or particles, and no sound repeats
  faster than 3 times a second. Silent or flat scores 0.
- **L3. Progress is visible:** a bar, a counter, "1/3", growth.
- **L4, kill for unwinnable. Easy start, fair rise, a near-fail for careless play.** A game that
  cannot be won, or is too easy to matter, scores 0.
- **L5. A designed wow moment,** reached in the touches available. A flat loop scores 0.

Call to action:

- **C1. The CTA is visible from the start,** clear of a network's close button (move the pill down
  about 60 px when one covers it, [networks.md](networks.md)), starts with a verb, and is the button
  the end card draws (`PA.drawEndCard` sizes it; never drop the stats to make it bigger). Hidden or
  last-second scores 0.
- **C2, kill. Honest.** No fake close button, no fake system UI, no hint that opens the store, no
  deceptive redirect, no copy of another title.
- **C3, kill at 0. Nothing opens the store before real play.**
  - 0: a gameplay element, a booster or a hint opens it. Every network treats that as a deceptive
    redirect.
  - 1: only the CTA button opens it before play, on a network that allows it.
  - 2: nothing opens it before the first real move, and the store matches the device.
  - The runtime holds the pill until the first real move only on the strict networks (`applovin`,
    `unity`, `mraid`, `ironsource`, `chartboost`). On the others, `qa.py` requires the pill's first
    tap to open the store, so 1 is the ceiling there and not a fault: never hold the pill in game
    code to reach 2. Turning the pill off never earns a 2 either: C1 then scores 0.

Testing:

- **T1. The funnel reports:** the game emits `result` and `endcard` and sends every game-owned CTA
  through `PA.net.cta(source)`, so each step in [analytics.md](analytics.md) fires and `qa.py`'s
  `analytics_*` checks pass.
- **T2. Variants are cheap:** speed, counts, lives and texts are settings, not buried in code
  ([variants.md](variants.md)).

Verdict:

- **V1, kill. A fresh reviewer says "I want to try this game",** with the reason in one line.

## C1 against C3

Draw the CTA pill from the first frame, dimmed, and hold its tap until the first real action. Hiding
the pill until then satisfies C3 and breaks C1. The runtime does this on the strict networks:
`PA.draw.ctaPill` dims the pill until `PA.net.ctaReady("pill")`, and a held tap emits `ctaHeld`, on
which a game may show a short line such as "Sort one first". There the first tap never opens the
store, so when it is also the first real move the pill lights up and the second tap opens the store.

## The verdict

The reviewer hands back one row per check:

| ID  | Score | Evidence                       | Fix                           |
| --- | ----- | ------------------------------ | ----------------------------- |
| H1  | 2     | `qa/hook_0.0s.png`             |                               |
| L1  | 1     | 14 identical taps, 9 s to 23 s | add the second jar size at 12 |

- Add the total out of 30.
- Score a check once per network when the networks differ (`C3 meta`, `C3 applovin`); the ship rule
  takes the lower score.
- **A kill check at 0, or a total under 22: not ready.** The maker picks the three fixes that move
  the score most, makes them (smaller fixes from the same table may ride along), reruns `qa.py`, and
  has another fresh reviewer review again. One fresh review per round of fixes, not per edit.
  Unattended, stop after three rounds and hand over the last verdict.
- The maker writes `qa/review.md` from the reviewer's table, one section per review, after the
  review ends.
- Two reviews of one build can differ by up to 3 points. A gain of 1 is noise.
- Say who ran the review, and what it did not cover: a real device, and each network's own preview
  tool.
- "Ready" judges the game and the ad. A `--draft` build or a placeholder store link is still not
  deliverable, whatever the score: say both in the hand-over. Swapping in real art or store links
  reruns `qa.py`; it needs a new review only when it changes what the player sees in play.

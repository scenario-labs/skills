# Checks, first paint, access, numbers

Contents: [The script](#the-script) · [What it flags](#what-it-flags) ·
[What it cannot see](#what-it-cannot-see) · [First paint](#first-paint) · [Access](#access) ·
[Search](#search) · [Measured numbers](#measured-numbers)

## The script

```bash
node scripts/web.mjs walk   dist/index.html --size 1440x900 --out checks/desktop
node scripts/web.mjs walk   dist/index.html --fine --out checks/fine
node scripts/web.mjs walk   dist/index.html --profile phone --out checks/phone
node scripts/web.mjs walk   dist/index.html --size 844x390 --every 0.6 --out checks/sideways
node scripts/web.mjs first  dist/index.html --runs 5 --out checks/first
node scripts/web.mjs access dist/index.html --out checks/access
node scripts/web.mjs stills index.html --root . --out stills --sizes 1400,700
```

It prints JSON, writes the same to the output folder with a contact sheet, and exits with 2 when
something is flagged. It refuses an output folder it did not create. It uses the toolkit of
`scenario-threejs-expert`; set `TJ_HOME` to its `scripts` folder when the skills are not side by
side, and `TJ_PLAYWRIGHT` as that skill explains. One page at a time: `walk` takes 30 to 80 s,
`access` up to two minutes.

`walk` stops every third of a screen and tries every way back. `walk --fine` reads only the text,
every tenth of a screen. Run both: on the finished page the first pass was clean at one step and
found a line under the object at another.

Two lines make a page testable: `window.STAGE = stage` and `window.__TJ_APP = { ready: true }`.
Without a stage the script waits 1.2 s after each scroll, and skips the poster and reduced-motion
comparisons. Raise `--every` when a long page takes too much time.

## What it flags

| Command  | Flag                                                                              | How it knows                                                                                     |
| -------- | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `walk`   | hidden text                                                                       | 40% of the points along a line belong to another element                                         |
| `walk`   | clipped text                                                                      | A line extends past the window or a clipping parent                                              |
| `walk`   | low contrast                                                                      | Real pixels behind each line, text hidden: under 4.5, or 3 for large text, for the worst 5%      |
| `walk`   | text over text                                                                    | Two lines share the same place                                                                   |
| `walk`   | empty screen                                                                      | Almost nothing but the page color                                                                |
| `walk`   | not the same picture                                                              | Compared after: the way up, jumps, a wheel flick, End, Home, a reload in the middle, each anchor |
| `walk`   | layout shift, page height that changes                                            | Browser entries, and the height at each stop                                                     |
| `first`  | no poster, late paint, long task, over 1% of pixels between poster and live frame | Slowed phone profile, then five sizes                                                            |
| all      | the stage never rests                                                             | `STAGE.settled()` gave no answer in 10 s. Flagged once, then a fixed wait                        |
| `access` | drawing at rest                                                                   | Frames in 3 s without touching anything                                                          |
| `access` | text missing, errors, missing stills                                              | Runs without scripts, then without WebGL                                                         |
| `access` | swipe that does not scroll                                                        | A real touch gesture on every picture that a finger can reach                                    |
| `access` | names, descriptions hidden with the still, small targets, text cut or hidden      | Page structure, then 320 px wide and 200%                                                        |

A page built wrong on purpose was flagged for text over the object (contrast 1.02), text behind the
canvas, a picture that did not come back (28% of pixels after Home), drawing at rest (180 frames in
3 s), a canvas that kept the swipe (0 of 240 px), and errors without WebGL.

## What it cannot see

Taste, and the pace of a real thumb. Safari and Firefox. The address bar of a real phone. What a
screen reader says. Try one iPhone and one mid-range Android by hand, with VoiceOver or TalkBack
once.

## First paint

1. The text and the hero still are in the HTML. Preload the font. `fetchpriority="high"` on the hero
   still, `loading="lazy"` on the others.
2. After `load`: import the module, load, build in pieces, compile, draw one frame, then set `live`.
3. The canvas is never the largest contentful paint. Chrome reports the still or the title, so the
   live picture may arrive later without harm to the metric.
4. The still matches the first frame because it comes from it, in the same light, at the same place.
   At the top of the page, swap with no fade: during a crossfade both shadows add up. Fade only
   where the page may be moving.
5. Order inside the 3D: what the first key shows, then the rest. A later section may wait behind its
   still.
6. With Save-Data, 2G, or no WebGL2, stop at step 1. The page is finished.

## Access

| Visitor            | The page gives                                                                                                                          |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------------- |
| Reduced motion     | Cuts between resting pictures. No travel, no fades. Everything still reachable                                                          |
| Keyboard           | Normal scroll keys. Focus visible. Every control is a native element. A skip link                                                       |
| Screen reader      | Canvas `aria-hidden`. The still's `alt` says what the picture shows, the text says what it means. State changes in one `aria-live` line |
| Large text, 320 px | The same content in one column, no sideways scroll                                                                                      |
| No scripts         | Same words and pictures. Controls that need a script are hidden                                                                         |
| Vestibular trouble | No page-wide zoom tied to the scroll, no camera roll. Motion that starts on its own and lasts over 5 s has a pause button               |
| Sound              | Off until asked, with a button that shows its state                                                                                     |

Hide the still with `opacity: 0` when the live picture is on. `visibility: hidden` and
`display: none` also take its description from the screen reader, and the canvas has none. Keep
essential facts in the text, never only in `alt`.

## Search

A crawler reads the HTML: title, description, headings in order, text, `alt`, links. Text drawn in
the canvas does not exist. Give each section an `id`. Give each product state that deserves a page
its own address and HTML. Add structured data for a product when price and stock are real. The
picture for sharing (`og:image`) is a still with the page color behind it, 1200 x 630.

## Measured numbers

Chrome, r188, on an M5 Max shared with other work. The phone profile slows the processor four times
and the network to a 4G line.

| Value         | What                                                                                                         | Compared with                                                                                                                                |
| ------------- | ------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 71 ms         | Longest task while the page starts, prepared in pieces, best of five                                         | 473 ms in one go                                                                                                                             |
| 216 ms        | Largest contentful paint, the hero still or the title, best of five                                          | 236 ms in one go                                                                                                                             |
| 1,582 ms      | Live picture on, best of five                                                                                | 1,589 ms in one go: no difference                                                                                                            |
| 102 KB        | Loaded before the first paint                                                                                | 1,110 KB before the live picture                                                                                                             |
| 223 KB        | Page script with three.js, gzip                                                                              | 858 KB before compression                                                                                                                    |
| 0.35 to 0.61% | Pixels that differ between still and live frame, by more than 24 of 255, five sizes                          | 1 to 4% with the picture shifted by one pixel, 33.5% at 360 x 640 before the stage moved the slot along with sections taller than the screen |
| 0             | Pixels changed after coming back by jumps, flick, End, Home, reload. At most 0.13% on the way up, on a phone | 28% on the faulty page                                                                                                                       |
| 7.29          | Lowest contrast on the finished page, 119 positions                                                          | 1.26 in its first version                                                                                                                    |
| 0             | Frames in 3 s at rest                                                                                        | 180 on the faulty page                                                                                                                       |
| 235 of 240 px | Page moved by a swipe on the picture, worst of seven                                                         | 0 of 240 with OrbitControls as it is                                                                                                         |
| 0.24%         | Largest difference between `WebGLRenderer` and `WebGPURenderer`, same stage, more than 24 of 255             | 2.9% on the metal close-up: `WebGPURenderer` ignores its `onBeforeCompile`                                                                   |

Targets for the field: largest contentful paint under 2.5 s, interaction to next paint under 200 ms,
layout shift under 0.1.

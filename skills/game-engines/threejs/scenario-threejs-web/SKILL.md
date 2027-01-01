---
name: scenario-threejs-web
description: Use when 3D goes inside a web page that sells or tells something with three.js, such as a hero section, landing page, launch page, scroll story, scrollytelling, product viewer, 3D configurator, portfolio, or a site meant to feel like a design award winner. Also when the animation is wrong after scrolling back, the canvas covers text or blocks scrolling on a phone, text over the model is hard to read, the canvas jumps when the address bar hides, the page is blank before the model loads, LCP or CLS is bad, OrbitControls traps the page, several products need one canvas, or a page looks AI-generated or like a template. Covers sticky and fixed canvas, scroll position to camera, posters and stills, page transitions, options in the URL, prefers-reduced-motion, keyboard and screen readers, no WebGL, SEO, and scripts that walk a page and flag hidden text, low contrast and layout shift.
license: MIT
---

# Three.js Web Pages

A strong 3D page is a finished HTML page first. One object behind it answers the scroll, and it
shows the same picture whichever way the visitor arrived. Text never competes with the object, and
the page still works when the 3D never starts. This skill gives the stage that does it, the design
judgment around it, and a script that walks the page like a difficult visitor.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                                   | Default                                                                                                                                                                                                                            |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| What does the 3D do that a photo cannot?   | Show how it works, turn, open, change. If you cannot finish the sentence, use a photo                                                                                                                                              |
| Which gesture ties scroll and subject?     | The scroll turns the crank, moves the sun, runs the clock. A camera that only circles means you have not found it yet                                                                                                              |
| How many screens?                          | Five to seven, one idea each. Write the sentences before any scene                                                                                                                                                                 |
| Live 3D, film or still?                    | Next table                                                                                                                                                                                                                         |
| Where may the visitor act?                 | One place, with a result they keep: a URL, an order, the rest of the page                                                                                                                                                          |
| Must it appear in the visitor's room (AR)? | Ask before building. With nobody to ask and nothing in the request, leave it out and say so in the report. The phone opens a file: meters, standard materials, no page shader ([how](references/viewer.md#8-in-the-visitors-room)) |
| Which page color?                          | From the subject's world. Dark only for a dark subject                                                                                                                                                                             |
| Which canvas?                              | Fixed behind the text for one subject. Absolute, moved with the page, for pictures glued to boxes                                                                                                                                  |

| Choose                    | When                                                                                                           |
| ------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Still picture             | One view, no change. Always for lists, for sharing, and under every live picture                               |
| Film driven by the scroll | One fixed path, and light, crowd or material too heavy to run. Export with a key frame every 10 frames         |
| Live 3D                   | The visitor changes something, or views change with the layout, or the object keeps their choice down the page |

Titles, text, prices, forms, menus and labels stay HTML in all three.

## The slot

Each section holds an empty box, the slot, placed by CSS. The camera draws the subject into the
square on the slot's short side and shifts the picture there with `setViewOffset`. Its distance
never depends on the screen.

So the picture in the slot is the same at every size. One transparent still per section then serves
as poster, fallback and shared image. Labels stand at fixed percentages, in HTML. Another layout is
only another place for the slot.

```js
import { createScrollStage } from './scroll_stage.js'; // from scripts/, no dependency
const KEYS = [{ az: -30, el: 22, dist: .95, at: [0, .04, 0], fov: 13, lid: 1 }, /* one per section */];
const stage = createScrollStage({ renderer, camera, canvas, sections: '[data-key]', keys: KEYS,
  draw(v) { pose({ lid: v.s.lid, turn: v.x * .5 }); renderer.render(scene, camera); } }); // everything comes from v
```

## Workflow

1. **Write the page.** One sentence for the whole, then one per screen with what the object does
   there. _Gate: read it aloud with no picture. It makes sense and has no slogan._
2. **Build it in HTML and CSS**, desktop and phone, with the slots empty. Text columns, sheets,
   controls, focus order. _Gate: with scripts off, every fact is there._
3. **Place the keys in gray.** Real sizes in meters, one key per section, `createScrollStage`.
   Alternate full, close and very close views. _Gate: scroll down and back twice. Each block of text
   is read over a picture that does not move._
4. **Build and light the subject**: `scenario-threejs-assets`, `scenario-threejs-modeling`,
   `scenario-threejs-look`. _Gate: it holds up beside a reference photo at the size of the closest
   key._
5. **Capture the stills** with `web.mjs stills`, and put them in the slots. _Gate: scripts off, the
   page looks finished._
6. **Load late.** After `load`, import, build in pieces, compile, then create the stage, draw, and
   swap. _Gate: `web.mjs first` reports nothing. The change from still to live cannot be seen._
7. **Add the one interaction** as a form: native inputs, a URL per state, an `aria-live` line.
   _Gate: keyboard only, then a reload of that URL._
8. **Walk it.** `walk` at 1440 x 900, with `--fine`, on a phone, and at 844 x 390. Then `access`.
   _Gate: no flag, or each one explained._
9. **Look.** Every resting screen at full size, as an art director, then as a first-time visitor.
   _Gate: a written list of defects, one or two rounds, then keep the best._

Full code for each step: [references/recipes.md](references/recipes.md). A page with Lenis or
ScrollTrigger: its last section. Viewer, points on the object, configurator, several products, page
changes and AR files: [references/viewer.md](references/viewer.md). Steps 1 and 9:
[references/design.md](references/design.md).

## Scroll rules

- **A position, never a trigger.** Everything on screen comes from where the page is. A value added
  at each event gave a different picture at 20 of 21 places on the way back.
- **Measure in sections.** Heights change with fonts, languages and screens. The stage reads them
  again by itself.
- **Rest, move, rest.** 22% of the way on each side of a section is still.
- **Native scroll.** Find in page, anchors, keys and momentum come with it. Capture the scroll wheel
  only when there is no text and the canvas is the whole product.
- **Text is shown or not.** Do not tie its opacity to the scroll: people stop anywhere. Toggle a
  class and let CSS time it.
- **Long jumps are cuts**, and reduced motion is cuts everywhere.
- **Extra motion ends where it began.** A tune plays one full turn, so the scroll finds its picture
  again.

## Text and object

- They never share a place. Beside each other on desktop. On a phone, picture first, then text on an
  opaque sheet that slides over it.
- Where the picture fills the screen, the text stands on an opaque sheet. No blur, no translucent
  overlay.
- The object crosses the page only while no text is on its path. Tall text blocks need longer gaps.
- The still is wider than its slot. Keep text above it with `z-index`, and give it
  `pointer-events: none`.
- Labels on the object belong in a pinned section, or they slide against a fixed canvas.

## Numbers

| Value                | Meaning                                                                                             |
| -------------------- | --------------------------------------------------------------------------------------------------- |
| 42lvh, 14lvh         | Gap between sections, desktop and phone. 66lvh after a tall text block                              |
| 84lvh, 50lvh         | Height of the slot, desktop and phone                                                               |
| 1.6                  | Side of the still over the slot's short side, so soft shadows are not cut                           |
| 12 per second        | Follow speed of the scroll. 6 to 8 for something heavy                                              |
| 100lvh               | Canvas height. `dvh` and `innerHeight` change with the address bar of a phone                       |
| 71 ms against 473 ms | Longest freeze at start on a slowed phone, built in pieces or in one go                             |
| 4.5, 3               | Contrast for text, and for text of 24 px and more, on the real pixels behind it                     |
| 1%                   | Pixels that may differ between still and first live frame. A one-pixel offset already gives 1 to 4% |
| 2.5 s, 200 ms, 0.1   | Largest paint, interaction delay, layout shift. The canvas is never the largest paint               |

More, with what each was compared to: [references/checks.md](references/checks.md).

## What goes wrong

| Symptom                                                | Cause                                                                                              | Fix                                                                                  |
| ------------------------------------------------------ | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Different pose after scrolling back                    | A value added per event or frame                                                                   | Derive it from `v.x`, `v.s`, `v.local`                                               |
| Phone stuck on the picture                             | OrbitControls writes `touch-action: none`                                                          | `pan-y` after the constructor, or `turntable` in `slot_views.js`                     |
| A button does not answer                               | A transparent still covers it                                                                      | `pointer-events: none` on the still, text above                                      |
| Picture description lost when live                     | `visibility: hidden` on the still                                                                  | `opacity: 0`                                                                         |
| Sideways scroll on a phone                             | `overflow-x: clip` on `body` goes to the window                                                    | Put it on `main`                                                                     |
| Slot 0 px wide, no picture                             | `align-items: center` in a column                                                                  | `stretch`, or give a width                                                           |
| Still and live differ on small screens                 | The section is taller than the screen                                                              | The stage carries the slot. Your own code must too                                   |
| Shadows darken at the swap                             | Crossfade of two identical pictures                                                                | Swap at rest. Fade only while moving                                                 |
| Freeze at the first scroll                             | The stage was created before the programs                                                          | `initTexture`, `compileAsync`, then the stage                                        |
| Reduced motion never redraws                           | The handler moves the position before comparing it                                                 | Compare with the last one drawn                                                      |
| Pictures trail behind their boxes                      | Fixed canvas, native scroll                                                                        | `createSlotViews`: canvas moved with the page                                        |
| One product cuts into another                          | Depth kept between views                                                                           | `clearDepth()` before each                                                           |
| Products vanish on a long page                         | Over 16 WebGL contexts                                                                             | One canvas                                                                           |
| Black reflections, no shadow or no picture after sleep | Lost context                                                                                       | On `webglcontextrestored`: environment, shadow map, then ask for a frame             |
| Brushed metal looks like plastic                       | Extruded shapes carry UVs in object units: the map is stretched in meters, too fine in millimeters | Set `repeat` from real sizes                                                         |
| Close-up brass blows out to cream                      | It mirrors one large bright card and the lamp                                                      | Its own `envMap`: panels under 2, a dark gap, a clear edge. Cut the lamp's highlight |

## It must not look generated

Default black page, violet glow, a thing that floats and spins, particles, three cards with icons,
small capitals above each title, glass pills, everything fading up, "crafted for the future". Two of
these and visitors stop believing the rest. Replace each with a fact, a real surface, or nothing.
The full list and its replacements are in [references/design.md](references/design.md).

## Generated assets

Text, layout, labels and machined parts stay in code. Through Scenario MCP, generate:

- **Reference photo** of the subject before modeling, to compare with. It is not shipped:
  `scenario-image`.
- **Organic parts**, such as a carved bird, food, fabric, a shoe: `scenario-3d`. Start from a single
  object on a plain background, in even light, with a flat base.
- **Surfaces**, such as a board of walnut scanned flat, at a known real size: `scenario-textures`.
- **Places** behind or around the subject: `scenario-skyboxes`.
- **Films** driven by the scroll, one camera move, no cut: `scenario-video`. Export again as in the
  recipes.

Posters come from the page itself, never from a generator: they must match the live frame.

For each: `recommend` with quality priority plus a search of the newest models, `model_schema_get`,
`dry_run`, `model_run`, then `jobs_wait` until nothing is pending. On `no_match`, stop and say so.
When nobody can approve a paid run, build with code and list the asset as missing. A generated
product that differs from the real one misleads buyers: check it against photos before it ships.

## Hand over

- Light and true color: `scenario-threejs-look`. Camera moves and finish:
  `scenario-threejs-post-cameras`.
- React, state, disposal, bundling: `scenario-threejs-architecture`. Compression and loading:
  `scenario-threejs-assets`.
- Phones that miss their budget: `scenario-threejs-performance`. Walkable places:
  `scenario-threejs-worlds`.

References: [recipes](references/recipes.md), [viewer](references/viewer.md),
[design](references/design.md), [checks](references/checks.md), [sources](references/sources.md).
Scripts: [scroll_stage.js](scripts/scroll_stage.js), [slot_views.js](scripts/slot_views.js),
[web.mjs](scripts/web.mjs).

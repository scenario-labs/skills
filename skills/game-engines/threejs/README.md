# Three.js Expert Skills

Agent skills that let Claude (Claude Code) or Codex build in three.js r188 the way experienced
creative developers do: a picture to match, measured proof in a real browser, and code that a team
can maintain. Built on 2026-12-31 with the same method as [Godot Expert Skills](../godot/README.md)
and [Blender Expert Skills](../../dcc/blender/README.md): transcripts of expert videos, cited notes,
then skills with tools and checks, graded blind against the same model without them. Start with the
lead skill, `scenario-threejs-expert`.

## When three.js is the right tool

Decide by where people will see the result.

| The result is seen                                                                                                          | Use           | Family                                 |
| --------------------------------------------------------------------------------------------------------------------------- | ------------- | -------------------------------------- |
| By opening a link: product viewer, configurator, landing page, walk-through, 3D map or data view, small game, playable demo | **three.js**  | this one                               |
| As a film whose text, prices, sizes or languages come from data                                                             | **three.js**  | this one                               |
| As a still picture or a path-traced film; or the work is sculpting, rigging or simulation                                   | Blender       | [Blender](../../dcc/blender/README.md) |
| As an installed game or simulation where realism sells, on PC or console                                                    | Unreal Engine | [Unreal Engine](../unreal/README.md)   |
| As an installed game, phones first, or on many platforms and consoles                                                       | Unity         | [Unity](../unity/README.md)            |
| As an open source 2D game, or a modest 3D game, that is installed                                                           | Godot         | [Godot](../godot/README.md)            |
| Inside Roblox                                                                                                               | Roblox Studio | [Roblox Studio](../roblox/README.md)   |

three.js wins when the 3D has to open at once, inside a page, with nothing to install, and share
that page with text, forms and a shopping cart. Its viewer code weighs about 160 KB compressed. It
has no editor, no console build and no store package, and a large realistic world is faster to make
in an engine.

Blender and three.js often work together: Blender models, unwraps, bakes and rigs; three.js shows
the GLB on the page. The lead skill holds the full guide, `references/choose-the-tool.md`.

## Skills

| Skill                                                                     | Use it when                                                                                                                          |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| [`scenario-threejs-expert`](scenario-threejs-expert/SKILL.md)             | any three.js task starts, or when choosing between three.js, Blender and a game engine for a 3D request                              |
| [`scenario-threejs-architecture`](scenario-threejs-architecture/SKILL.md) | a project needs structure, a clean life cycle, React Three Fiber, TypeScript, Next.js, an embed, or one HTML file that opens offline |
| [`scenario-threejs-assets`](scenario-threejs-assets/SKILL.md)             | a page needs models, textures or skies, loads them slowly, or receives a client's FBX, OBJ, USDZ or .blend                           |
| [`scenario-threejs-characters`](scenario-threejs-characters/SKILL.md)     | a person, an animal or a creature must move: clips, retargeting, blending, feet on the ground, held objects, faces, crowds           |
| [`scenario-threejs-film`](scenario-threejs-film/SKILL.md)                 | a video file has to come out of three.js: launch film, product shot, title sequence, trailer, or a guide for a video model           |
| [`scenario-threejs-games`](scenario-threejs-games/SKILL.md)               | building or fixing a playable game: control, physics, camera, touch and gamepad, feel, enemies, sound, automated playtests           |
| [`scenario-threejs-look`](scenario-threejs-look/SKILL.md)                 | a scene looks flat, gray, plastic or washed out, or when light, materials, shadows and color must reach photo quality                |
| [`scenario-threejs-modeling`](scenario-threejs-modeling/SKILL.md)         | an object, a machine, a building or a room has to be modeled in code from a picture, a drawing or a plan                             |
| [`scenario-threejs-performance`](scenario-threejs-performance/SKILL.md)   | a page is slow, hot, freezes, or runs out of memory, on desktop or on a phone                                                        |
| [`scenario-threejs-post-cameras`](scenario-threejs-post-cameras/SKILL.md) | a scene needs post-processing, or a camera that frames and moves like a photographer's                                               |
| [`scenario-threejs-vfx`](scenario-threejs-vfx/SKILL.md)                   | a game, a film or a page needs fire, smoke, magic, impacts, trails, distortion or dissolves, or when they look cheap                 |
| [`scenario-threejs-web`](scenario-threejs-web/SKILL.md)                   | 3D goes inside a page that sells or tells something: hero section, scroll story, product viewer, configurator                        |
| [`scenario-threejs-webgpu`](scenario-threejs-webgpu/SKILL.md)             | a page uses or should move to WebGPURenderer, TSL, node materials or compute shaders                                                 |
| [`scenario-threejs-worlds`](scenario-threejs-worlds/SKILL.md)             | a page needs an outdoor place or a scanned one: terrain, forest, water, sky, weather, Gaussian splats                                |

## Status

- 14 skills: the lead `scenario-threejs-expert`, with the Chrome toolkit `tj.mjs` that captures,
  measures, compares and lints pages, and 13 specialists. Written from 373 sources: 87 videos, and
  286 articles, documentation pages, source files and posts. Each skill has references, and most
  ship modules to copy into a project.
- Run live: the procedures were run in Chrome 159 on macOS (Apple Silicon) with three.js 0.188.0, in
  WebGPU and WebGL 2, on desktop and in phone emulation. Captures were checked by eye, and values
  were measured from the pixels.
- Every skill was then read by an agent that had not written it. It checked the text against the
  three.js source and the measurements, and the problems it found were fixed.
- Blind-graded written tasks, same model with and without the skills. Round 1, 15 tasks: 72%
  without, 92% with. Round 2, 15 new questions: 78% and 92%. Round 3, new questions on the four
  weakest subjects after a correction: 60% and 90%. One answer and one grader for each task, so one
  point is noise.
- Two real builds from one picture each (a mechanical octopus, a living room), judged blind on
  captures. At first the versions made without the skills were preferred. After corrections to
  light, materials, cloth and mechanisms, new builds with the skills were preferred for both (65 to
  70% sure on the final versions). The corrections came from these same two pictures, so this is not
  a test on an unseen subject.
- Not tested: real phones, Safari and Firefox, Windows and Linux graphics drivers, headsets (WebXR),
  publishing to a store or an ad network. Frame times come from one laptop that was also doing other
  work: read them as orders of magnitude.

## Requirements

- Node 22 or later, and Google Chrome.
- `three` 0.188.0 in the project. Most of the text also applies to other versions: the lead skill
  lists what changed up to r188.
- Playwright for the toolkit (`npm i -D playwright`), and ffmpeg for films. Python 3 and Blender
  only for some scripts in the assets and modeling skills.

## Install

```bash
npx skills add scenario-labs/skills --skill scenario-threejs-expert scenario-threejs-architecture scenario-threejs-assets scenario-threejs-characters scenario-threejs-film scenario-threejs-games scenario-threejs-look scenario-threejs-modeling scenario-threejs-performance scenario-threejs-post-cameras scenario-threejs-vfx scenario-threejs-web scenario-threejs-webgpu scenario-threejs-worlds
```

The installer puts the skills side by side, which the specialists need: they use the lead skill's
`scripts/`. In the installer picker (`npx skills add scenario-labs/skills`), the family is the
"Expert tools: Three.js" group. Update with `npx skills update`.

Generated models, pictures, sounds and videos come from the Scenario skills in this repository
(`scenario-3d`, `scenario-image`, `scenario-textures`, `scenario-skyboxes`, `scenario-audio`,
`scenario-video`). Each three.js skill says at which step to call them.

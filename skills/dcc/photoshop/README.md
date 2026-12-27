# Photoshop Expert Skills

Agent skills that let Claude (Claude Code) or Codex drive Adobe Photoshop the way the experts in the
best recent tutorials do, with Scenario models for the generative steps. Built on 2026-10-19 with
the same method as [Blender Expert Skills](../blender/README.md): transcripts of top-rated videos,
cited expert notes, then skills with toolkits, review rubrics and live test suites. Start with the
lead skill, `scenario-photoshop-expert`.

## Skills

| Skill                                | Use it when                                                                                                                                              |
| ------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scenario-photoshop-compositing`     | placing a person, product or generated element into a new scene in Photoshop, or when a composite looks pasted on: hard, white or dark fringed cutout... |
| `scenario-photoshop-expert`          | an agent drives Adobe Photoshop on macOS for any task: running ExtendScript or Action Manager code in a live Photoshop 2026 (27.x), sending a...         |
| `scenario-photoshop-game-art`        | making or finishing game art in Photoshop with Scenario: a seamless or tileable texture that shows a seam, a grid or repeating blotches when tiled, a... |
| `scenario-photoshop-generative-edit` | changing only part of an image open in Photoshop with a Scenario model: inpainting or replacing an object inside a selection, removing a person...       |
| `scenario-photoshop-key-art`         | building key art, ads, YouTube thumbnails, Steam store capsules, social posts, posters or campaign files in Adobe Photoshop around a Scenario image...   |
| `scenario-photoshop-mockups`         | putting a design, logo, label, pattern or Scenario result onto a product photo in Photoshop: a print, packaging or merchandise mockup on a tote...       |
| `scenario-photoshop-upscale-restore` | enlarging or repairing an image open in Photoshop with a Scenario model: upscaling a small photo, crop, scan or generated image for print or a larger... |

## Status

- 7 skills written from 208 transcribed videos (80.8% from 2025 to 2026) and Adobe documentation,
  each with cited references and a Python toolkit.
- Every toolkit has a live suite run against Photoshop 27.11 on macOS: 98 tests across 12 suites,
  several on real Scenario outputs (inpaint, upscale, restore, seamless texture repair), one that
  fills History to its limit. All passed on 2026-10-19 and again on 2026-10-23, after the last
  toolkit change of that date. Steps no script reaches are listed as GUI paths and marked not
  tested.
- The Scenario for Photoshop route: the skill `scenario-photoshop`, in the
  [plugin's repository](https://github.com/scenario-labs/photoshop-plugin), teaches the plugin's
  local Scenario MCP tools, the lead's Live channel maps the toolkit calls to them, and each
  specialist points there.
- Verified live through the plugin: a paid selection edit in a Claude Code session on 2026-10-20, on
  a development build (installed as plugin 0.6.1; its layers and server report 0.6.0). It ran one
  take with Agents may modify the document on, the approval card answered through the plugin's
  development tools, and landed masked with nothing changed outside. The free steps ran on
  2026-10-23 (status, document read, model list, ranking and schema, an upscale capture and its
  price check, a script-made document seen at once).
- Three clean-room agents then ran the route on plugin 0.9.1 on 2026-12-27, for 114.75 CU: an edit
  with every step on a card, an edit under a spending allowance, and an expand plus a cutout. All
  results landed as editable layers and no file on disk changed. They found that the plugin's soft
  mask edge reaches past the user's selection, and that an expand fades over the original's edge.
  `outside_check` reports neither. The lead's plugin-route now says so, with a mask trim checked
  live.
- Not run live: an upscale landing through the agent tools, the plugin's `DocumentClosed` refusal
  and apply retry after `PhotoshopBusy`, and the key-art, mockups and game-art pipelines through the
  plugin.
- Blind grading on seven briefs, one per skill: the same model answered with the skills and from
  memory alone, and a separate grader scored the shuffled pairs without knowing which was which. On
  the final skills: 103 of 105 with the skills (four briefs won, three ties), 95 without. The gain
  is mostly Photoshop traps and runnable code, with no wrong claim against one. A first run on the
  draft gave 102 against 91 from the same memory-only answers, so a few points are grader variance.
  Seven briefs and one grader are a small sample.

- On 2026-12-27 a review changed every toolkit: a document pin and file guards in the runner, edits
  that hold the user's selection, gates that fail on an unmeasured or empty reading, and
  command-line exit codes that follow the gates. The same day a new live suite of 30 cases, covering
  every toolkit on throwaway documents, passed on Photoshop 2027 (28.1.0) on macOS. It is kept
  outside this repository, like the others. Its first run found that `shadows`, `match_grain` and
  `subject_mask` dropped the user's selection; they now hold it. The 98 tests above have not been
  rerun since the review.
- Also on 2026-12-27, seven fresh agents each ran one task with one skill on 28.1.0, with no
  Scenario job. They found defects the suites had passed, each now fixed and held by a live case:
  - `shadows` cast toward the light, and its contact shadow outlined the whole object;
  - `displace` moved the whole print on a light or dark product, since the map's mean was not 128;
  - `place_edit` and a masked `placeholder` dropped the user's selection;
  - a job that closed the front document failed and left the ruler and type units changed.
- Later that day, six fresh agents ran the paid Scenario steps on 28.1.0, one task per specialist.
  All six delivered, and found three more defects, each now fixed:
  - the layer-split recipe stretched a cropped piece over the canvas: `locate_piece` finds its
    place;
  - the colorway check failed a correct shirt on the background under the mask's edge;
  - the upscale baseline had a translucent 1 px border when the source was a normal layer. Photoshop
    crashed once, during a job the agent wrote itself. Four reruns of that job did not repeat it.
- A code review then closed gaps no run had met. The live suite, now 35 cases, passed again on
  28.1.0:
  - files Python writes itself could replace a user's file;
  - a file edited while its job ran stayed listed as the toolkit's own;
  - an edit could land in another document of the same name;
  - the swatch check read every layer sharing the product's name.
- A second code review corrected the written procedures: the subject check now runs per channel, a
  no-text variant fails on any text left, exports must be sRGB, and the restore route finds the
  original's layer instead of assuming `Background`. A third one keeps the print step and the merged
  comparison off the user's document, locks both takes, and rejects an upscale whose input was
  capped. The live suite has 45 cases; the changed ones passed on 28.1.0.

## Requirements

Adobe Photoshop 2026 (27.x) or 2027 (28.x) on macOS, Python 3 with Pillow, and for the generative
steps the Scenario MCP server or the Scenario for Photoshop plugin's local server
(`scenario-photoshop`). Placing a vector logo in a mockup needs an SVG renderer, such as librsvg's
`rsvg-convert`. The lead skill explains the execution channel: ExtendScript jobs sent through
AppleScript `do javascript`, each wrapped in one named History state, with Photoshop left in the
background.

## Install

```bash
npx skills add scenario-labs/skills --skill scenario-photoshop-expert scenario-photoshop-compositing scenario-photoshop-game-art scenario-photoshop-generative-edit scenario-photoshop-key-art scenario-photoshop-mockups scenario-photoshop-upscale-restore
```

With the Scenario for Photoshop plugin, also install its skill:
`npx skills add scenario-labs/photoshop-plugin --skill scenario-photoshop`. Its setup was run live
with Claude Code; Codex's setup is tested headless only, and the Claude Desktop and Cursor routes
are not tested. The installer puts the skills side by side, which the specialists need: they import
the lead skill's `scripts/`. In the installer picker (`npx skills add scenario-labs/skills`), the
family is the "Expert tools: Photoshop" group. Update with `npx skills update`.

## Provenance

- **Research:** 208 videos with transcripts and frame sheets, analyzed into cited notes by theme,
  plus Adobe's Photoshop and UXP documentation. Use cases were ranked by how often experts do them,
  how painful they are, and where Scenario adds something Photoshop's built-in generative features
  do not. A specialist exists only where at least 10 notes back it, so retouching folded into
  compositing.
- **Split by Scenario use case:** the specialists follow the steps where a Scenario model does the
  work (local edits, upscale and restore, compositing, key art, mockups, game art), not Photoshop's
  domains as the other expert families do. Batch runs and the user's Actions stay in the lead: the
  sources teach them too thinly for a specialist, unlike the five families with an automation or
  pipeline specialist (Blender has none).
- **One skeleton for the family:** the lead uses the specialists' sections (Stance, Establish first,
  Workflow, Numbers, gates) rather than the numbered sections of the Maya, Blender and ZBrush leads,
  so every skill in the family reads the same way.
- **Toolkits first:** each specialist's script was written and run live before its skill body, so
  the skill teaches calls that work on 27.11. Traps found that way (a layer mask ignored by Load
  Transparency, histograms on hidden channels, warp quirks) are in the lead's
  `references/photoshop-2026-traps.md`.
- **Reviews:** fresh reviewer agents (skeptic, QA, consistency, product) score each phase on a
  rubric; a phase passes when no blocking issue remains and every criterion scores 4 of 5 or more.

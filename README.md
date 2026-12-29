<p align="center">
  <a href="https://scenario.com" target="_blank" rel="noopener noreferrer">
    <img src="./resources/scenario-logo.png" height="84" alt="Scenario" />
  </a>
  <br />
</p>
<div align="center">
  <h1>
    Scenario Agent Skills
  </h1>
  <a href="https://skills.sh/scenario-labs/skills">
    <img alt="skills.sh" src="https://skills.sh/b/scenario-labs/skills" />
  </a>
  <a href="https://github.com/scenario-labs/skills/releases">
    <img alt="Latest release" src="https://img.shields.io/github/v/release/scenario-labs/skills" />
  </a>
  <a href="https://github.com/scenario-labs/skills/actions/workflows/ci.yml">
    <img alt="CI" src="https://github.com/scenario-labs/skills/actions/workflows/ci.yml/badge.svg?branch=main" />
  </a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/scenario-labs/skills">
    <img alt="OpenSSF Scorecard" src="https://img.shields.io/ossf-scorecard/github.com/scenario-labs/skills?label=openssf+scorecard&style=flat" />
  </a>
  <a href="LICENSE">
    <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-blue" />
  </a>
  <a href="https://mcp.scenario.com/docs">
    <img alt="MCP documentation" src="https://img.shields.io/badge/documentation-mcp-black.svg" />
  </a>
  <a href="https://docs.scenario.com">
    <img alt="API documentation" src="https://img.shields.io/badge/documentation-api-black.svg" />
  </a>
  <a href="https://help.scenario.com">
    <img alt="App documentation" src="https://img.shields.io/badge/documentation-app-black.svg" />
  </a>
  <a href="https://x.com/scenario_gg">
    <img alt="Follow on X" src="https://img.shields.io/twitter/url.svg?label=%40scenario_gg&style=social&url=https%3A%2F%2Fx.com%2Fscenario_gg" />
  </a>
  <br />
  <br />
</div>

<p align="center">
  <img src="./resources/readme/banner.webp" alt="Five results: a lake turning from day to dusk, a ruined stone chapel, a pixel art knight, paper-craft mountains and a kite logo" />
</p>

Skills that teach AI coding agents (Claude Code, Cursor, Codex, Copilot, and 70+ others) to create
production-ready content with [Scenario](https://scenario.com) through the
[Scenario MCP server](https://mcp.scenario.com): images, video, audio, textures, skyboxes, 3D
assets, and custom-trained models. The [expert tools](#expert-tools) work differently: they drive
creative software and game engines installed on your machine.

[Install](#install) · [Install by role or goal](INSTALL.md) · [All skills](#skills) ·
[Example prompts](#example-prompts) · [Contributing](#contributing)

## Made with these skills

<table>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/foxrun.webp" alt="A fox in a blue scarf running and jumping through a painted autumn level" /><br />
      <a href="skills/scenario-blender-2d-animation/SKILL.md"><b>Side-scroller animation</b></a><br />
      <sub>A fox runs a painted level, animated in Blender ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/248">PR</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/moonwood.webp" alt="A moonlit forest whose layers slide at different speeds" /><br />
      <a href="skills/scenario-game-assets/SKILL.md"><b>Parallax backgrounds</b></a><br />
      <sub>A forest in four planes that scroll ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/146">PR</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/map.jpg" alt="An illustrated map of a volcanic game region with a town, roads and rivers" /><br />
      <a href="skills/game-engines/unreal/scenario-unreal-cartography/SKILL.md"><b>Game maps</b></a><br />
      <sub>A region map that matches its level ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/576/artifacts/2">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/ruins.jpg" alt="Inside a roofless stone chapel with ivy and fallen blocks" /><br />
      <a href="skills/game-engines/unreal/scenario-unreal-ruins/SKILL.md"><b>Unreal ruins</b></a><br />
      <sub>A stone chapel, aged 160 years ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/581/artifacts/2">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/wellturn.webp" alt="A stone well with a wooden roof and a bucket, turning" /><br />
      <a href="skills/scenario-3d/SKILL.md"><b>3D props</b></a><br />
      <sub>A stone well, generated as a mesh ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/627/artifacts/31">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/fan.webp" alt="A white desk fan with green blades, turning" /><br />
      <a href="skills/scenario-3d-builder/SKILL.md"><b>Editable 3D parts</b></a><br />
      <sub>A desk fan built from five named parts ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/637/artifacts/4">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/knight.webp" alt="A pixel art knight in a red cape beside four small walking versions" /><br />
      <a href="skills/scenario-retro-diffusion/SKILL.md"><b>Pixel art</b></a><br />
      <sub>A knight and its four-direction walk sheet ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/628/artifacts/6">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/sort.jpg" alt="Three screens of a mobile game that sorts colored balls into tubes" /><br />
      <a href="skills/scenario-playable-ads/SKILL.md"><b>Playable ads</b></a><br />
      <sub>A sorting game built from a written idea ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/605/artifacts/2">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/walk.webp" alt="A 3D man in a blue sweater walking in place, turning" /><br />
      <a href="skills/scenario-cartwheel/SKILL.md"><b>Character animation</b></a><br />
      <sub>A walk loop on a rigged character ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/637/artifacts/11">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/arena.jpg" alt="A painted stone arena at dusk with lit braziers" /><br />
      <a href="skills/scenario-model-training/SKILL.md"><b>Custom models</b></a><br />
      <sub>A stone arena in a trained style ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/561/artifacts/2">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/lamplit.jpg" alt="A living room at night, lit by two lamps" /><br />
      <a href="skills/scenario-z-image/SKILL.md"><b>Relighting</b></a><br />
      <sub>A daytime room, repainted at night ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/628/artifacts/15">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/lake.webp" alt="A rowing boat at a jetty while the light turns from day to dusk" /><br />
      <a href="skills/scenario-mischief/SKILL.md"><b>Day to dusk</b></a><br />
      <sub>Two stills of one lake, joined into a clip ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/573/artifacts/2">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/harbor.jpg" alt="A dropper bottle labeled Harbor, Sea Salt Oil" /><br />
      <a href="skills/scenario-riverflow/SKILL.md"><b>Label design</b></a><br />
      <sub>A product label in the brand's own lettering ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/628/artifacts/9">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/cup.webp" alt="A hand placing a cup next to a green teapot on a workbench" /><br />
      <a href="skills/scenario-heygen-video/SKILL.md"><b>Directed video</b></a><br />
      <sub>A hand sets a cup beside the teapot ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/629/artifacts/8">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/cafe.webp" alt="The camera moving toward a coffee cup on a terrace table" /><br />
      <a href="skills/scenario-video/SKILL.md"><b>Slow push-in</b></a><br />
      <sub>A terrace photo, turned into a camera move ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/627/artifacts/33">report</a></sub>
    </td>
  </tr>
</table>

<details>
<summary><b>More results</b></summary>
<br />

<table>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/gate.jpg" alt="A rubble stone gate with a pointed arch and a small statue in a niche" /><br />
      <a href="skills/game-engines/unreal/scenario-unreal-stone/SKILL.md"><b>Unreal stonework</b></a><br />
      <sub>A gate laid stone by stone in Unreal ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/579/artifacts/2">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/cabin.jpg" alt="A log hut on a stone footing with a plank roof" /><br />
      <a href="skills/game-engines/unreal/scenario-unreal-timber/SKILL.md"><b>Unreal timber</b></a><br />
      <sub>A log hut with a real board roof ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/580/artifacts/2">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/tollhouse.jpg" alt="A lamplit stone room with roof trusses, a table and bunk beds" /><br />
      <a href="skills/game-engines/unreal/scenario-unreal-buildings/SKILL.md"><b>Unreal buildings</b></a><br />
      <sub>A toll house at night, built piece by piece ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/578/artifacts/2">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/temple.jpg" alt="A ruined temple in a jungle, crossed by sunbeams" /><br />
      <a href="skills/scenario-image/SKILL.md"><b>Images</b></a><br />
      <sub>A store page header from one prompt ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/621/artifacts/7">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/fisher.jpg" alt="A bearded fisherman in yellow overalls rowing a wooden boat" /><br />
      <a href="skills/scenario-wan-image/SKILL.md"><b>Image sets</b></a><br />
      <sub>The same fisherman in two scenes ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/628/artifacts/12">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/papercraft.jpg" alt="Layered paper mountains under a pink sunrise" /><br />
      <a href="skills/scenario-image/SKILL.md"><b>Exact-size banner</b></a><br />
      <sub>Paper-craft mountains at 1200 by 628 ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/627/artifacts/30">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/thermos.webp" alt="The camera moving toward a steaming red thermos on a terrace table" /><br />
      <a href="skills/scenario-kling/SKILL.md"><b>Product video</b></a><br />
      <sub>A thermos, from two reference pictures ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/627/artifacts/32">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/teapot.webp" alt="The camera moving around a green teapot in a workshop" /><br />
      <a href="skills/scenario-flux-video/SKILL.md"><b>Orbit shot</b></a><br />
      <sub>The camera moves around a product ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/629/artifacts/5">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/stillhot.jpg" alt="Three posters of a red thermos under the words Still Hot" /><br />
      <a href="skills/scenario-gpt-image/SKILL.md"><b>Product posters</b></a><br />
      <sub>One poster, then two art-director changes ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/627/artifacts/28">report</a></sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="./resources/readme/brand.jpg" alt="The Lumen Kite logo on white and on dark blue" /><br />
      <a href="skills/scenario-brand-kit/SKILL.md"><b>Brand kits</b></a><br />
      <sub>One vector logo and its variants ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/575/artifacts/4">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/potions.jpg" alt="A red and a blue potion bottle on a green background" /><br />
      <a href="skills/scenario-game-assets/SKILL.md"><b>Game icons</b></a><br />
      <sub>Two potions, cut out for a game engine ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/559/artifacts/2">report</a></sub>
    </td>
    <td width="33%" valign="top">
      <img src="./resources/readme/lantern.webp" alt="A dark green ship's lantern with silver trim, turning" /><br />
      <a href="skills/scenario-trellis/SKILL.md"><b>3D retexture</b></a><br />
      <sub>A ship's lantern, repainted green and silver ·&nbsp;<a href="https://github.com/scenario-labs/skills/pull/637/artifacts/7">report</a></sub>
    </td>
  </tr>
</table>

</details>

Most of these come from the live tests we run before merging a change. Each report shows the task,
the steps, and what went wrong.

> [!TIP]
>
> **A report link opens the pull request instead of the report?** Reports are GitHub pull request
> artifacts, a public preview you turn on once per account:
>
> 1. Sign in to GitHub, click your profile picture, then **Feature preview**.
> 2. Select **Pull Request Artifacts**, then **Enable**.
> 3. Open the **Artifacts** tab of any pull request.
>
> More in
> [GitHub's reference](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts).

## Install

Skills follow the [Agent Skills](https://agentskills.io) format.

**Everything for Scenario.** Every Scenario skill, without the expert tools: the default for working
through the Scenario MCP.

```bash
# Every Scenario skill, without the expert tools
npx skills add scenario-labs/skills --skill scenario scenario-inspiration scenario-image scenario-multi-reference scenario-product-shots scenario-brand-kit scenario-image-editing scenario-image-segmentation scenario-text-overlay scenario-storyboards scenario-comic-creator scenario-mangaka scenario-game-assets scenario-sprite-animation scenario-side-view-game-kit scenario-blender-2d-animation scenario-textures scenario-skyboxes scenario-3d scenario-video-to-motion scenario-patina-retexture scenario-orbit-views scenario-walkable-room scenario-playable-ads scenario-video scenario-video-editing scenario-video-segmentation scenario-video-color-grade scenario-seedance-music-video scenario-kinetic-music-video scenario-chatgpt-pet-create scenario-chatgpt-pet-update scenario-seedance-storyboard scenario-seedance-drafts scenario-happywan-films scenario-video-ads scenario-game-ua-ads scenario-ugc scenario-fan-cam scenario-reel-recast scenario-audio scenario-video-assembly scenario-motion-loops scenario-kinetic-film scenario-caption-studio scenario-consistency scenario-identity-library scenario-model-training scenario-asset-analysis scenario-quality-gate scenario-refine-loop scenario-model-comparison scenario-delete-restore scenario-formats scenario-workflows scenario-workflow-authoring scenario-moderation scenario-report scenario-team-admin scenario-admin-analytics scenario-task-tracking scenario-gpt-image scenario-mai-image scenario-seedream scenario-gemini-image scenario-reve scenario-ideogram scenario-grok-imagine-image scenario-luma-image scenario-minimax-video scenario-gemini-omni scenario-grok-imagine-video scenario-veo scenario-seedance scenario-kling scenario-vidu scenario-wan scenario-runway scenario-luma-video scenario-mischief scenario-magi scenario-minimax-music scenario-elevenlabs scenario-ace-step scenario-sonilo scenario-meshy scenario-rodin scenario-sparc3d scenario-3d-worlds scenario-ad-variants scenario-thumbnails scenario-audio-studio scenario-gemini-tts scenario-heygen-voice scenario-lyria scenario-minimax-speech scenario-qwen-tts scenario-seed-audio scenario-flux-video scenario-ltx scenario-ltx-editing scenario-pixverse scenario-pruna-video scenario-heygen-video scenario-sync-labs scenario-veed scenario-viggle-video scenario-muse-video scenario-flux-image scenario-bria scenario-kling-image scenario-krea scenario-minimax-image scenario-muse-image scenario-phota scenario-pruna-image scenario-qwen-image scenario-recraft scenario-retro-diffusion scenario-riverflow scenario-wan-image scenario-z-image scenario-patina scenario-rigging scenario-lipsync-avatars scenario-descript scenario-3d-builder scenario-hunyuan-3d scenario-tripo scenario-trellis scenario-sam-3d scenario-sperid scenario-cartwheel scenario-uthana scenario-viggle-3d
```

**By role or goal.** [INSTALL.md](INSTALL.md) groups the skills by job, from 2D artist to producer,
and by outcome, from game art to ChatGPT pets, with one command each.

**claude.ai.** Add this repository as a plugin marketplace, then add the groups you need:

1. Open **Plugins** (under **Customize** in some layouts), then **Add > Add marketplace**.
2. Enter `https://github.com/scenario-labs/skills` and select **Sync**.
3. Open a group, such as `06-socials`, and select **Add**. Start with one: every added skill loads
   its description at startup.
4. To get updates, open **Add > Manage marketplaces** and turn on **Sync automatically** in the
   marketplace's menu.

Each group but the expert tools brings the `scenario` skill and the Scenario connector. On a Team or
Enterprise plan, an Owner adds the connector for the organization. Skip the expert tools there: they
drive software on your computer.

<a id="expert-tools"></a>**Expert tools.** Teams of skills that drive DCC (digital content creation)
software and game engines installed on your machine, distilled from expert tutorials, conference
talks, and official documentation. Most need only the application; the Photoshop family and the
Blender blockout skill also use the Scenario MCP server for their generative steps. Each family
folder's README records how it was built and how far it was verified.

A family installs as one set, since its specialists import the lead skill's scripts: select its
"Expert tools" group in the installer menu, or run the command in its family README
([ZBrush](skills/dcc/zbrush/README.md), [Blender](skills/dcc/blender/README.md),
[Maya](skills/dcc/maya/README.md), [Unreal Engine](skills/game-engines/unreal/README.md),
[Unity](skills/game-engines/unity/README.md), [Godot](skills/game-engines/godot/README.md),
[Roblox Studio](skills/game-engines/roblox/README.md), [3ds Max](skills/dcc/3dsmax/README.md),
[After Effects](skills/dcc/after-effects/README.md), [Photoshop](skills/dcc/photoshop/README.md)).

**Scenario for Blender.** The `scenario-blender` skill, for the extension's local MCP server,
installs from the [extension's repository](https://github.com/scenario-labs/blender-plugin).

**Scenario for Photoshop.** The `scenario-photoshop` skill, for the plugin's local MCP server,
installs from the [plugin's repository](https://github.com/scenario-labs/photoshop-plugin).

**Scenario for After Effects.** The `scenario-after-effects` skill, for the plugin's local MCP
server, installs from the
[plugin's repository](https://github.com/scenario-labs/after-effects-plugin).

**Pick, or install one skill.**

```bash
# Pick from the installer menu, grouped by topic (it opens with nothing preselected: select before pressing enter)
npx skills add scenario-labs/skills

# A single skill
npx skills add scenario-labs/skills --skill scenario
```

**Pin a reviewed release.** The commands above fetch the latest copy of each skill from `main`. To
install a reviewed state instead, pin both the installer and the commit, taken from a release's tag.
Run it again with a newer commit to move.

```bash
npx skills@1.7.4 add scenario-labs/skills#<commit> --skill <name>
```

The menu's topic groups cannot be selected from the command line: the CLI matches `--skill` against
exact skill names only, and a group flag is an open request upstream
([vercel-labs/skills#992](https://github.com/vercel-labs/skills/issues/992)). From a script or CI,
run the default command above or a role command from INSTALL.md with `-y`, which skips every prompt.

The Scenario skills need the Scenario MCP server connected:

```bash
claude mcp add --transport http scenario https://mcp.scenario.com/mcp
```

Or add `https://mcp.scenario.com/mcp` to any MCP client and sign in with a Scenario account (OAuth),
or use an [API key](https://app.scenario.com/settings/api). Full setup lives in the `scenario`
skill.

## Staying up to date

Releases are how changes become visible: every feature, fix, and documentation change merged to
`main` lands in the next release, staged by release-please as an open release PR. Merging that PR
tags a version, updates `CHANGELOG.md` in this repository, publishes a
[GitHub release](https://github.com/scenario-labs/skills/releases), and posts the notes to the
[Scenario changelog](https://www.scenario.com/changelog).

- To learn that a skill changed, watch this repository's releases (Watch, then Custom, then Releases
  on GitHub) or check any of the changelog pages above. An entry scoped to a single skill carries
  that skill's name; changes spanning several skills appear under broader scopes such as `skills`.
- To pull the changes, run `npx skills update` where you installed, or re-run your original
  `npx skills add` command.
- To stay on a reviewed state, pin the install (see [Install](#install)).

## Skills

### Getting started

Connect the Scenario MCP server and learn the core generation loop every other skill builds on.

| Skill                                | Use it for                                                                                                  |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| [scenario](skills/scenario/SKILL.md) | Connecting to the Scenario MCP and the core generation loop: discover, schema, run, wait, display, download |

### Finding a direction

Turn a blank brief into references, options someone can choose between, and a moodboard the next
batch runs from.

| Skill                                                        | Use it for                                                                                                            |
| ------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| [scenario-inspiration](skills/scenario-inspiration/SKILL.md) | Finding a direction before generating: serendipity, reference hunting, A/B/C/D concept options, moodboard collections |

### Images

Generate and edit images: model choice, sizing, references, masked edits, post-processing tools, and
letter-perfect text overlay cards.

| Skill                                                                      | Use it for                                                                                                                        |
| -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-image](skills/scenario-image/SKILL.md)                           | Text-to-image and image editing: model choice, sizing fields, prompt limits, reference images, masked inpainting                  |
| [scenario-multi-reference](skills/scenario-multi-reference/SKILL.md)       | One image composed from several references, each with one job (subject, place, pose, style, palette), leaks checked               |
| [scenario-product-shots](skills/scenario-product-shots/SKILL.md)           | Product photography from a real photo: packshots, lifestyle scenes, relighting, label-fidelity gates                              |
| [scenario-brand-kit](skills/scenario-brand-kit/SKILL.md)                   | Visual identities: SVG logos and wordmarks, palette and type specs, gated variants and applications, the filed kit                |
| [scenario-image-editing](skills/scenario-image-editing/SKILL.md)           | Tool-model image edits: 3D LUT grades, effects, expand and reframe, resize, slicing, layers, background removal                   |
| [scenario-image-segmentation](skills/scenario-image-segmentation/SKILL.md) | Images cut apart: masks from a name, box or click, cutouts with alpha, background removal, one PNG per object, transparent layers |
| [scenario-text-overlay](skills/scenario-text-overlay/SKILL.md)             | Letter-perfect text overlays: templated transparent PNG cards (taglines, CTAs, legal supers, rich cards) to composite             |
| [scenario-storyboards](skills/scenario-storyboards/SKILL.md)               | Comic pages, storybooks, and pre-viz storyboards: script first, one run per panel, a locked cast, lettering in post               |
| [scenario-comic-creator](skills/scenario-comic-creator/SKILL.md)           | Comics and graphic novels from a gift story to a book: guided intake, style round, cast sheets, whole pages, tiered review, PDF   |
| [scenario-mangaka](skills/scenario-mangaka/SKILL.md)                       | Manga on top of the comic skill: right-to-left pages, screentone, effect lines, 4-koma, manga lettering and SFX                   |
| [scenario-thumbnails](skills/scenario-thumbnails/SKILL.md)                 | Finished video covers with character fidelity, exact copy and small-preview readability                                           |

### Game art and 3D

Sprites, icons, tilesets, textures, skyboxes, 3D models, and walkable spaces for games, the web, and
interactive scenes.

| Skill                                                                          | Use it for                                                                                                                                                                                                                                                                                        |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-game-assets](skills/scenario-game-assets/SKILL.md)                   | Sprites, icons, props, tilesets, pixel art, concept art, transparent backgrounds, style-consistent batches                                                                                                                                                                                        |
| [scenario-sprite-animation](skills/scenario-sprite-animation/SKILL.md)         | Walk cycles, idle loops, VFX sprites, and animation sheets from one prompt: GIF vs sprite sheet output, frame slicing, pixel cleanup                                                                                                                                                              |
| [scenario-side-view-game-kit](skills/scenario-side-view-game-kit/SKILL.md)     | Side-scroller and platformer art: side-view pixel sprite strips for a hero and enemies (run, walk, attack, hurt, poses), parallax layers, seamless wall texture, platform strip, props                                                                                                            |
| [scenario-blender-2d-animation](skills/scenario-blender-2d-animation/SKILL.md) | A side-scroller shot animated in Blender from Scenario pictures: a concept frame that locks the look, parallax layers, props and a hero run cycle on its reference, flat image cards with an orthographic camera, keyed jumps and rigid-body props, and a whole new look by swapping the pictures |
| [scenario-textures](skills/scenario-textures/SKILL.md)                         | Seamless and tileable textures, PBR materials, tiling-safe upscaling, engine-ready sizing                                                                                                                                                                                                         |
| [scenario-skyboxes](skills/scenario-skyboxes/SKILL.md)                         | 360 equirectangular panoramas and skyboxes, seam-safe upscaling, engine export                                                                                                                                                                                                                    |
| [scenario-3d](skills/scenario-3d/SKILL.md)                                     | Text or image to 3D meshes, multi-view reconstruction, retexture and remesh, inline 3D preview, GLB/FBX download                                                                                                                                                                                  |
| [scenario-video-to-motion](skills/scenario-video-to-motion/SKILL.md)           | Motion capture from a reference or generated video, or motion from a text prompt: an uploaded character auto-rigged and animated, or motion alone on a Mixamo or MetaHuman skeleton, with in-place, looping, and engine-ready exports                                                             |
| [scenario-patina-retexture](skills/scenario-patina-retexture/SKILL.md)         | PATINA PBR retexture of a finished mesh: material families, one map set per family, Blender apply with geometry untouched, matched before/after comparison film                                                                                                                                   |
| [scenario-orbit-views](skills/scenario-orbit-views/SKILL.md)                   | New camera angles of one picture through a 3D intermediary: clay layouts in a grounded panorama, repaint per camera, matched transparent set                                                                                                                                                      |
| [scenario-walkable-room](skills/scenario-walkable-room/SKILL.md)               | A room from one interior photo to walk into: clean plate, splat world, PBR props with impact sounds, splat-based calibration, physics viewer with grab and throw                                                                                                                                  |
| [scenario-playable-ads](skills/scenario-playable-ads/SKILL.md)                 | Playable ads from a gameplay recording, screenshots or only an idea: a one-verb HTML5 game with a hint hand, mute button and end card, packaged for nine ad networks, QA in fake containers                                                                                                       |
| [scenario-rigging](skills/scenario-rigging/SKILL.md)                           | Rigging and animating 3D characters, creatures and objects: rigger choice, skeletons, stock clips, new clips on a rigged file, motion, engine export                                                                                                                                              |

### Video and audio

Video generation, editing, and color grading, kinetic-type launch films, seamless motion loops,
music, sound effects, voice, and speech.

| Skill                                                                          | Use it for                                                                                                                                   |
| ------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-video](skills/scenario-video/SKILL.md)                               | Text-to-video and image-to-video, motion prompting, lipsync, video editing, upscaling, cut/split/concat utilities                            |
| [scenario-video-editing](skills/scenario-video-editing/SKILL.md)               | Tool-model footage edits: LUT grades and effects, trim, split, resize, reverse, frames, masks, layers                                        |
| [scenario-video-segmentation](skills/scenario-video-segmentation/SKILL.md)     | Clips cut apart: mask videos of a named object, subjects on transparency, chroma key, alpha mattes, layers                                   |
| [scenario-video-color-grade](skills/scenario-video-color-grade/SKILL.md)       | Code-written grades on existing footage: looks, relight, log to Rec.709, reference match, one kept color with masks, .cube LUTs, a showreel  |
| [scenario-seedance-music-video](skills/scenario-seedance-music-video/SKILL.md) | Turning a song into a music video: beat-aligned shots, lyric transcription, shot sound under the master, assembly                            |
| [scenario-seedance-storyboard](skills/scenario-seedance-storyboard/SKILL.md)   | Movement that holds across cuts: timecoded shot scripts, character sheets and boards, pose-chained shots that play as one performance        |
| [scenario-seedance-drafts](skills/scenario-seedance-drafts/SKILL.md)           | Cheap 480p Seedance takes reviewed and ranked, only the picks finalized to 1080p, with the draft-versus-final cost math                      |
| [scenario-happywan-films](skills/scenario-happywan-films/SKILL.md)             | Long single-pass films, animation and music videos on HappyWan: timed shot scripts, many references, edits, and its limits                   |
| [scenario-video-ads](skills/scenario-video-ads/SKILL.md)                       | Producing a video ad from a product shot: brief, storyboard, cinematic grammar, fidelity gates, budget, delivery                             |
| [scenario-game-ua-ads](skills/scenario-game-ua-ads/SKILL.md)                   | Mobile game UA video ads from a one-line concept: staged gameplay, composited game UI, fail tease, end card                                  |
| [scenario-ad-variants](skills/scenario-ad-variants/SKILL.md)                   | Ordered independent campaign edits from existing footage, preserving original gameplay and audio                                             |
| [scenario-audio](skills/scenario-audio/SKILL.md)                               | Music, sound effects, voice and speech generation, video scoring, audio utilities                                                            |
| [scenario-video-assembly](skills/scenario-video-assembly/SKILL.md)             | Assembling clips into a finished video: timeline composition, concat with transitions, overlays, music, captions                             |
| [scenario-motion-loops](skills/scenario-motion-loops/SKILL.md)                 | Seamless brand-color motion loops in code (backgrounds, bumpers, shape animations) rendered to MP4, with a Scenario cut-out over them        |
| [scenario-kinetic-film](skills/scenario-kinetic-film/SKILL.md)                 | Kinetic-type launch films and teasers from a brief, in code: tempo-set music, sound kit and key art from Scenario, 4K with motion blur       |
| [scenario-caption-studio](skills/scenario-caption-studio/SKILL.md)             | Captioning a finished video per destination: styled burn-in or SRT, transcription hints, translation, per-platform placement                 |
| [scenario-lipsync-avatars](skills/scenario-lipsync-avatars/SKILL.md)           | Talking and singing avatars from a portrait and a voice track or script, new speech on footage, translated talking video, per-provider depth |
| [scenario-descript](skills/scenario-descript/SKILL.md)                         | Descript Lipsync: redraw the mouth of an existing talking clip to a finished voice track, dubs, rewritten lines, sync modes for length gaps  |

### Socials

Made for social feeds and chat apps: UGC-style creator videos, fan-cam reactions from a photo, trend
reels recast with your own character, kinetic-typography lyric videos, and animated ChatGPT and
Codex pets, new or updated.

| Skill                                                                        | Use it for                                                                                                                                                               |
| ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [scenario-ugc](skills/scenario-ugc/SKILL.md)                                 | UGC-style creator video: talking-head and avatar ads, demos, faceless voiceover, spoken-register scripts, claim safety                                                   |
| [scenario-fan-cam](skills/scenario-fan-cam/SKILL.md)                         | Personalized fan-cam clips: identity edit into a broadcast still, reaction beats to video, graphics composited in post                                                   |
| [scenario-reel-recast](skills/scenario-reel-recast/SKILL.md)                 | A trending reel performed again by your character: same moves, camera and song, outfit swaps, a redecorated room                                                         |
| [scenario-kinetic-music-video](skills/scenario-kinetic-music-video/SKILL.md) | Kinetic-typography music video, landscape or 9:16: style frames and footage from Scenario, a JavaScript engine for lyric type on sung onsets, mattes, per-section agents |
| [scenario-chatgpt-pet-create](skills/scenario-chatgpt-pet-create/SKILL.md)   | ChatGPT or Codex pet from an idea or photos: a v2 sprite sheet with sixteen look directions, a v1 copy for web upload, pixel-perfect mode, GIFs, a Codex package         |
| [scenario-chatgpt-pet-update](skills/scenario-chatgpt-pet-update/SKILL.md)   | Change an existing pet sheet: fix or redo a row, add look directions to a v1 sheet, a new outfit or color, a rename, a check and GIF preview                             |

### Consistency and custom models

Hold one character, product, or style across a whole set, and train custom models on your own art.

| Skill                                                                  | Use it for                                                                                                                  |
| ---------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| [scenario-consistency](skills/scenario-consistency/SKILL.md)           | Holding one character, product, or style across a set: baseline-plus-delta prompts, reference images, control maps          |
| [scenario-identity-library](skills/scenario-identity-library/SKILL.md) | Creating named characters and props as reusable identities: interview to brief, gated collections, Grid Maker sheets, reuse |
| [scenario-model-training](skills/scenario-model-training/SKILL.md)     | Training custom models for style, character, or product consistency, and generating with them                               |

### Reviewing and organizing output

Read finished assets back: caption them, extract a style or a control map, check a batch against a
brief or the Quality Gate, compare candidate models on one brief, file the keepers, and delete or
restore what goes.

| Skill                                                                  | Use it for                                                                                                                                                  |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-asset-analysis](skills/scenario-asset-analysis/SKILL.md)     | Reading assets back: captions, style descriptions, batch review against a brief, control maps, collections, tags                                            |
| [scenario-quality-gate](skills/scenario-quality-gate/SKILL.md)         | Pass/warn/fail image verdicts from the Quality Gate: free stored reads, dry-run pricing, feeding suggestions back into the next run                         |
| [scenario-refine-loop](skills/scenario-refine-loop/SKILL.md)           | Iterating until output matches the brief: rubric first, batched critique verdicts, cheapest targeted fix, round caps                                        |
| [scenario-model-comparison](skills/scenario-model-comparison/SKILL.md) | Bake-offs between candidate models on one brief: normalized inputs, a dry-run cost matrix, billed cost and latency, contact sheets, pre-registered criteria |
| [scenario-delete-restore](skills/scenario-delete-restore/SKILL.md)     | Deleting assets, models, and collections safely, and restoring deleted assets and models within 30 days                                                     |

### Formats and placements

Ship one approved master, image or video, to every placement: ratios, safe zones, and platform specs
from social feeds to shops, storefronts, and print.

| Skill                                                | Use it for                                                                                                                   |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| [scenario-formats](skills/scenario-formats/SKILL.md) | Deriving every placement from one master, image or video: crop vs resize vs expand vs reframe, platform specs and safe areas |

### Workflows and apps

Discover, run, build, and publish Scenario workflows (apps), and migrate graphs from Weavy, ComfyUI,
or other node editors.

| Skill                                                                      | Use it for                                                                                                                                               |
| -------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-workflows](skills/scenario-workflows/SKILL.md)                   | Running saved workflows (apps): building the run inputs, dry-run pricing, unsticking approval gates                                                      |
| [scenario-workflow-authoring](skills/scenario-workflow-authoring/SKILL.md) | Creating and editing workflow graphs: editor_info grammar, node wiring, publishing apps, and migrating graphs from Weavy, ComfyUI, or other node editors |

### Troubleshooting

Get past a blocked generation, and turn a stuck session into a reproducible public issue.

| Skill                                                      | Use it for                                                                                                       |
| ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| [scenario-moderation](skills/scenario-moderation/SKILL.md) | Recovering a blocked generation: provider-side filters, model switching, proportional wording, look-alike errors |
| [scenario-report](skills/scenario-report/SKILL.md)         | Reporting a bug or change request as a reproducible, redacted issue on this repository's public tracker          |

### Team administration

Govern a team from the agent: which models it can run, who is on it and in which projects,
per-member spend caps, API key roles, and who spent what.

| Skill                                                                | Use it for                                                                                                             |
| -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| [scenario-team-admin](skills/scenario-team-admin/SKILL.md)           | Model access control, team and project membership, per-member Creative Unit caps, API key roles, and spend attribution |
| [scenario-admin-analytics](skills/scenario-admin-analytics/SKILL.md) | Cached MCP usage analytics, model and user rankings, CSV exports, adoption PDFs, and a local dashboard                 |
| [scenario-task-tracking](skills/scenario-task-tracking/SKILL.md)     | Bill each piece of work to the right task of the team's task tracker, and ask again when the work changes              |

### Image model families

The top image families in depth: generation and editing modes, reference rules, and the caps that
differ per member.

| Skill                                                                      | Use it for                                                                                                                                                                                                                                           |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-gpt-image](skills/scenario-gpt-image/SKILL.md)                   | GPT Image 2.6 and 2.5 Flare and Sunburst, plus 1.5: member routing, multi-turn edit chains, the quality tiers up to max and their price ladder, masks and markup, cutouts, GIF and SVG, pixel sizing                                                 |
| [scenario-mai-image](skills/scenario-mai-image/SKILL.md)                   | MAI Image: in-image typography, quoted copy prompts, instruction editing (preserve first, one change), per-editor source input shapes, edit cost split                                                                                               |
| [scenario-seedream](skills/scenario-seedream/SKILL.md)                     | Seedream images: member selection (5.5, Pro, Lite, Layerize), retired-member successors, per-member sizing contracts, in-image text, sequence sets, layer splits, cost                                                                               |
| [scenario-gemini-image](skills/scenario-gemini-image/SKILL.md)             | Gemini image (Nano Banana): member choice (Nano Banana 3, Pro, Lite, tools), instruction and masked editing, reference roles, video stills, Search grounding, cost                                                                                   |
| [scenario-reve](skills/scenario-reve/SKILL.md)                             | Reve image: v2.1 vs Remix selection, frame-tag reference wiring, maskless instruction edits, per-member caps and cost                                                                                                                                |
| [scenario-ideogram](skills/scenario-ideogram/SKILL.md)                     | Ideogram images: member selection (4.5 typography and edits, Precise Edit, native transparency, layerize text, character, remove background), the 4.5 quality price ladder and sizes, edits that keep the exact canvas, expansion off for exact copy |
| [scenario-grok-imagine-image](skills/scenario-grok-imagine-image/SKILL.md) | Grok Imagine images: text-to-image and instruction editing, exact in-image typography, quoted copy rules, aspect ratio traps, quality and cost tiers                                                                                                 |
| [scenario-luma-image](skills/scenario-luma-image/SKILL.md)                 | Luma Uni-1 images: create vs edit mode, role-labeled references, web search grounding, rendered text, cost                                                                                                                                           |
| [scenario-flux-image](skills/scenario-flux-image/SKILL.md)                 | FLUX images: member routing, instruction edits, up to 10 numbered references, bounding-box placement, LoRA hosts, replaced members                                                                                                                   |
| [scenario-bria](skills/scenario-bria/SKILL.md)                             | Bria images: structured prompts for repeatable series, style presets, instruction and masked edits, background removal with alpha, exact upscale                                                                                                     |
| [scenario-kling-image](skills/scenario-kling-image/SKILL.md)               | Kling images: text-to-image up to 8K, ordered series, tagged reference edits and composites, elements, start frames for Kling video                                                                                                                  |
| [scenario-krea](skills/scenario-krea/SKILL.md)                             | Krea images: long prompts, per-image style reference strength, style-consistent series, widescreen frames, maskless edits, tagged composites                                                                                                         |
| [scenario-minimax-image](skills/scenario-minimax-image/SKILL.md)           | MiniMax images: text-to-image, instruction edits, up to 16 cited references, subject or style guidance, 1K to 4K sizing and ratios                                                                                                                   |
| [scenario-muse-image](skills/scenario-muse-image/SKILL.md)                 | Meta Muse images: in-image text, instruction edits, add or remove objects, relight and restyle, 1 to 10 references, character sheets                                                                                                                 |
| [scenario-phota](skills/scenario-phota/SKILL.md)                           | Phota photos: photoreal people from text, instruction edits with up to ten images, identity-keeping enhancement, 1K or 4K output                                                                                                                     |
| [scenario-pruna-image](skills/scenario-pruna-image/SKILL.md)               | Pruna P-Image: fast drafts at a free pixel size, edits and composites from up to 10 images, exact in-image text, try-on                                                                                                                              |
| [scenario-qwen-image](skills/scenario-qwen-image/SKILL.md)                 | Qwen images: numbered reference edits, add, remove, recolor, relight, restyle, in-image text, camera angles set by numbers, layer splits                                                                                                             |
| [scenario-recraft](skills/scenario-recraft/SKILL.md)                       | Recraft images and vectors: editable SVG logos and icons, exact in-image text, RGB palette steering, seeded drafts, raster tracing                                                                                                                   |
| [scenario-retro-diffusion](skills/scenario-retro-diffusion/SKILL.md)       | Retro Diffusion pixel art: sprites, icons, tilesets and backgrounds at real pixel size, transparency, palettes, walk and VFX animations                                                                                                              |
| [scenario-riverflow](skills/scenario-riverflow/SKILL.md)                   | Riverflow images: brand and packaging labels in your own typeface, up to ten references, transparent backgrounds, thinking levels                                                                                                                    |
| [scenario-wan-image](skills/scenario-wan-image/SKILL.md)                   | Wan images: text-to-image, instruction edits, style transfer, up to 9 references, consistent sets, quoted in-image text, 4K on Pro                                                                                                                   |
| [scenario-z-image](skills/scenario-z-image/SKILL.md)                       | Z-Image: fast drafts, photoreal stills, strength redraws, edge, depth and pose control maps, LoRAs, steps and guidance                                                                                                                               |
| [scenario-patina](skills/scenario-patina/SKILL.md)                         | PATINA materials: seamless PBR materials from text, map sets, texture variations and masked inpaint, photo extraction, map upscale                                                                                                                   |

### Video model families

The top video families in depth: conditioning modes, native audio, editing and extension, and
per-member caps and costs.

| Skill                                                                      | Use it for                                                                                                                                                                   |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-minimax-video](skills/scenario-minimax-video/SKILL.md)           | MiniMax Hailuo video: H3 keyframe vs reference modes, bracketed camera commands, native audio prompting, 2.3 duration coupling, cost                                         |
| [scenario-gemini-omni](skills/scenario-gemini-omni/SKILL.md)               | Gemini Omni video: 1.2 Flash member selection (frames, references, edit, extend, upscale), retired-member successors, tier pricing, prompted native audio                    |
| [scenario-grok-imagine-video](skills/scenario-grok-imagine-video/SKILL.md) | Grok Imagine video: one member per mode (first frame, @image references, edit, extend), prompted audio and dialogue, resolution and preprocessing caps                       |
| [scenario-veo](skills/scenario-veo/SKILL.md)                               | Veo video: mode selection (first frame, transitions, references, extend), asset or style references, prompt-directed native audio, tier costs                                |
| [scenario-seedance](skills/scenario-seedance/SKILL.md)                     | Seedance video: mode selection (first frame, references, edit, extend), conditioning traps, native sound, cost                                                               |
| [scenario-kling](skills/scenario-kling/SKILL.md)                           | Kling video: V4.5, V4, or V3 members over deprecated ones (480p drafts, multi-shot, references, editing, motion control, lipsync, avatar), audio, cost                       |
| [scenario-vidu](skills/scenario-vidu/SKILL.md)                             | Vidu video: tier and mode selection (text, image, start/end frames, references), per-tier caps, two prompt shapes, music toggle traps                                        |
| [scenario-wan](skills/scenario-wan/SKILL.md)                               | Wan video: routing to Wan 3.0 over deprecated members (text, first/last frames, references, documents), Video Edit and Animate specialists, audio settings                   |
| [scenario-runway](skills/scenario-runway/SKILL.md)                         | Runway video: Gen4.5 generation (text, first frame), Aleph 2 footage edits (swap, remove, restyle), keyframe pinning, aspect ratio traps, cost                               |
| [scenario-luma-video](skills/scenario-luma-video/SKILL.md)                 | Luma Ray video: member routing (generate, edit, reframe, modify), option vetoes (10s, loop, HDR, anchors), twin editor ladders, cost                                         |
| [scenario-mischief](skills/scenario-mischief/SKILL.md)                     | Mischief video: when a low-cost model fits (close-ups, flat 2D, slow scenes) and when to route elsewhere, member choice, crop and motion traps                               |
| [scenario-magi](skills/scenario-magi/SKILL.md)                             | MAGI video: timed shot scripts up to 30 seconds, cuts and text on cue, first and last frames, tagged references, blockouts, and its sound limits                             |
| [scenario-flux-video](skills/scenario-flux-video/SKILL.md)                 | FLUX video: text, first frame or references with native sound, first and last frame, pinned keyframes, extension, instruction edits, upscale                                 |
| [scenario-ltx](skills/scenario-ltx/SKILL.md)                               | LTX video: text, first and last frame, multi-shot prompts, native sound, audio-driven motion and lip sync, camera presets, loops                                             |
| [scenario-ltx-editing](skills/scenario-ltx-editing/SKILL.md)               | LTX edits: retake a time range, replace a line or the sound, extend either way, layout or playblast to final render, reframe, upscale                                        |
| [scenario-pixverse](skills/scenario-pixverse/SKILL.md)                     | PixVerse video: text, first frame or references, up to 60 s, multi-shot cuts, native sound, extension, person or background swaps in footage                                 |
| [scenario-muse-video](skills/scenario-muse-video/SKILL.md)                 | Meta Muse video: dialogue, narration and song with the picture, multi-shot scenes to 30 s, @Image and @Audio references, clip edits that swap a character, season or weather |
| [scenario-pruna-video](skills/scenario-pruna-video/SKILL.md)               | Pruna P-Video: text and first frame with native sound, first and last frame, loops, image, clip and audio references, edits, motion transfer                                 |
| [scenario-heygen-video](skills/scenario-heygen-video/SKILL.md)             | HeyGen prompt-driven video: shots with sound from text, a first frame or references, b-roll, quoted dialogue, presenter videos                                               |
| [scenario-sync-labs](skills/scenario-sync-labs/SKILL.md)                   | Sync Labs lip sync: new speech on footage, re-voiced lines, the sync step after dubbing, talking stills, emotion and head motion edits                                       |
| [scenario-veed](skills/scenario-veed/SKILL.md)                             | VEED: talking portraits from a speech file, re-synced mouths on existing video, translated video with synced lips                                                            |
| [scenario-viggle-video](skills/scenario-viggle-video/SKILL.md)             | Viggle video: motion transfer from a clip onto one character image, character replacement in footage, alpha mattes for compositing                                           |

### Audio model families

The top audio families in depth: music, covers and stems, sound effects, speech, dubbing, and video
scoring.

| Skill                                                              | Use it for                                                                                                                                       |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| [scenario-minimax-music](skills/scenario-minimax-music/SKILL.md)   | MiniMax music: vocal songs from a tagged lyric sheet, auto lyrics, instrumental mode, melody-keeping covers, character-count cost                |
| [scenario-elevenlabs](skills/scenario-elevenlabs/SKILL.md)         | ElevenLabs audio: picking the member (TTS, music, SFX, dubbing, re-voicing, isolation), voice and tag rules, song section grammar, cost          |
| [scenario-ace-step](skills/scenario-ace-step/SKILL.md)             | ACE-Step music: one member per mode, Turbo vs Quality lanes, lyric sheet tags, cover strength, repaint windows, stem edits                       |
| [scenario-sonilo](skills/scenario-sonilo/SKILL.md)                 | Sonilo audio: SFX and music from text or video, standalone track vs muxed clip, segment prompts, keep-speech scoring, cost                       |
| [scenario-audio-studio](skills/scenario-audio-studio/SKILL.md)     | Scenario Audio Studio: instrumental music and synthesized SFX, music from an image, scores with hits on cuts, accompaniments, re-instrumentation |
| [scenario-gemini-tts](skills/scenario-gemini-tts/SKILL.md)         | Gemini TTS: narration with preset voices, two-speaker dialogue in one file, inline delivery tags, languages, voice auditions                     |
| [scenario-heygen-voice](skills/scenario-heygen-voice/SKILL.md)     | HeyGen voice: scripts in library or cloned voices, re-voicing a take with its words and timing, speech files for avatar runs                     |
| [scenario-lyria](skills/scenario-lyria/SKILL.md)                   | Lyria music: songs with vocals from a brief and lyrics, instrumental beds, section tags or timestamp ranges, music from images                   |
| [scenario-minimax-speech](skills/scenario-minimax-speech/SKILL.md) | MiniMax Speech: preset-voice narration, timed pauses in the script, inline laughs and sighs, emotion, speed and pitch, language boost            |
| [scenario-qwen-tts](skills/scenario-qwen-tts/SKILL.md)             | Qwen TTS: preset voices directed by tags or a plain-words instruction, many languages and dialects, speed, pitch and volume, SSML                |
| [scenario-seed-audio](skills/scenario-seed-audio/SKILL.md)         | Seed Audio: multi-speaker dialogue with ambience and music, designed or cloned voices, sound for silent video, re-voicing and dubbing            |

### 3D model families

The top 3D families in depth: mesh generation, retexture and rigging toolchains, portraits, and
explorable worlds and splats.

| Skill                                                      | Use it for                                                                                                                                                                              |
| ---------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-meshy](skills/scenario-meshy/SKILL.md)           | Meshy 3D: generate from image, multi-view, or text, then retexture, remesh, UV unwrap, rig, or animate bipeds and quadrupeds; texture precedence, polycount traps                       |
| [scenario-rodin](skills/scenario-rodin/SKILL.md)           | Rodin 3D: member selection (image-to-3D, text-to-3D, Fast lanes, Bang! mesh splitting, rigging, PolyGen retopology), full versus Fast parameter dialects, topology and tier traps, cost |
| [scenario-sparc3d](skills/scenario-sparc3d/SKILL.md)       | Sparc3D image-to-3D: ordered multi-view input, mesh vs textured output, per-member resolution spellings, face budgets, long-job waits                                                   |
| [scenario-3d-worlds](skills/scenario-3d-worlds/SKILL.md)   | 3D worlds and splats: member choice by input (text, image, pano, multi-view, video, object), Marble draft-then-upgrade seed reuse, HY World skybox-to-splat pipeline, long-job patience |
| [scenario-3d-builder](skills/scenario-3d-builder/SKILL.md) | Scenario 3D builders: models with named parts, bones and clips from text or images, edits of a GLB or FBX by instruction, rigging by instruction                                        |
| [scenario-hunyuan-3d](skills/scenario-hunyuan-3d/SKILL.md) | Hunyuan 3D: image or multi-view to textured mesh, low poly to a triangle budget, retopology, UV unwrap, part splits, texture from a reference image                                     |
| [scenario-tripo](skills/scenario-tripo/SKILL.md)           | Tripo 3D: image, multi-view or text to 3D, low poly to a face budget, quads, retexture, retopology, UV unwrap, part splits                                                              |
| [scenario-trellis](skills/scenario-trellis/SKILL.md)       | Trellis 3D: single-image to textured mesh, dense geometry, sampler settings, face and texture budgets, retexture from a reference                                                       |
| [scenario-sam-3d](skills/scenario-sam-3d/SKILL.md)         | SAM 3D: separate meshes of chosen objects in one photo, selection by phrase, mask, points or boxes, posed full-body humans                                                              |
| [scenario-sperid](skills/scenario-sperid/SKILL.md)         | Sperid Idol: one image to a splat or textured mesh, PBR maps, rigged characters with built-in walk, run, jump and idle loops                                                            |
| [scenario-cartwheel](skills/scenario-cartwheel/SKILL.md)   | Cartwheel motion: text to motion, video and facial capture, up to four performers, auto-rigging, rigged characters from one image                                                       |
| [scenario-uthana](skills/scenario-uthana/SKILL.md)         | Uthana motion: body-directed text to motion, Full, Lite and Mini tiers, video capture of one person, auto-rig of an uploaded mesh                                                       |
| [scenario-viggle-3d](skills/scenario-viggle-3d/SKILL.md)   | Viggle 3D: text to motion, video capture, GLB or FBX on a standard skeleton for retargeting, rigged splat characters                                                                    |

### Expert tools: ZBrush

DCC software. A lead and eight specialists that drive Maxon ZBrush 2026 through its agent bridge:
sculpting, characters and creatures, stylized work, hard surface, polypaint and renders, posing and
3D print, retopology and export, automation. The bridge was proven live; full live tests of every
skill are still pending.

| Skill                                                                                               | Use it for                                                                                                                                                       |
| --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-zbrush-expert](skills/dcc/zbrush/scenario-zbrush-expert/SKILL.md)                         | ZBrush lead: the agent bridge (launch, scripted strokes, dialog-free export), ZBrush Python and ZScript, review renders, 2026 traps, handoffs to the specialists |
| [scenario-zbrush-automation](skills/dcc/zbrush/scenario-zbrush-automation/SKILL.md)                 | ZBrush automation: batch jobs over OBJ or ZTL folders, ZBrush Python and ZScript, macros, UV Master, Decimation Master, Multi Map Exporter, GoZ round trips      |
| [scenario-zbrush-character-creature](skills/dcc/zbrush/scenario-zbrush-character-creature/SKILL.md) | Realistic heads, bodies, and creatures in ZBrush: anatomy and landmarks, skin, pores, wrinkles and scales, subdivision and HD Geometry planning                  |
| [scenario-zbrush-hard-surface](skills/dcc/zbrush/scenario-zbrush-hard-surface/SKILL.md)             | Hard surface in ZBrush: ZModeler, Dynamic Subdivision and creasing, Live Boolean, Knife and Slice curves, IMM, ArrayMesh, NanoMesh, Panel Loops                  |
| [scenario-zbrush-paint-render](skills/dcc/zbrush/scenario-zbrush-paint-render/SKILL.md)             | Polypaint and renders in ZBrush: color zones, cavity and AO passes, Spotlight, baking to texture or vertex color, BPR or Redshift, turntables                    |
| [scenario-zbrush-pose-print](skills/dcc/zbrush/scenario-zbrush-pose-print/SKILL.md)                 | Posing and 3D print in ZBrush: Transpose Master, Gizmo posing with masks, ZSphere rigs, print scale, hollowing, wall thickness, drain holes                      |
| [scenario-zbrush-retopology-export](skills/dcc/zbrush/scenario-zbrush-retopology-export/SKILL.md)   | Sculpt, scan, or AI mesh to production topology and files in ZBrush: ZRemesher and guides, Retopo brush, Project All, UVs, normal and displacement maps, export  |
| [scenario-zbrush-sculpting](skills/dcc/zbrush/scenario-zbrush-sculpting/SKILL.md)                   | Organic sculpting in ZBrush: primary and secondary forms, DynaMesh, Sculptris Pro or subdivision levels, core brushes, masks and polygroups                      |
| [scenario-zbrush-stylized](skills/dcc/zbrush/scenario-zbrush-stylized/SKILL.md)                     | Stylized characters, collectibles, and toys in ZBrush: shape language, deliberate exaggeration, crisp planes through subdivision, silhouette reads               |

### Expert tools: Blender

DCC software. A lead and fourteen specialists that drive Blender 5.2 through Python, headless or in
a live session: sculpting, retopology, UVs and baking, shading, hair, rigging, animation, previs,
blockouts for render-to-real video, Geometry Nodes, lighting, Grease Pencil, hard surface, export to
game engines. Twelve test suites pass headless on Blender 5.2.1.

| Skill                                                                                                  | Use it for                                                                                                                                                     |
| ------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-blender-expert](skills/dcc/blender/scenario-blender-expert/SKILL.md)                         | Blender lead: Python headless or through a live MCP bridge, the expert review loop, the shared review and mesh-audit toolkit, Blender 5.2 API traps            |
| [scenario-blender-animation](skills/dcc/blender/scenario-blender-animation/SKILL.md)                   | Blender animation: cycles, jumps, acting and lip sync, stepped blocking to spline and polish, timing and spacing, graph editor, slotted actions and NLA        |
| [scenario-blender-blockout](skills/dcc/blender/scenario-blender-blockout/SKILL.md)                     | Blockouts that guide render-to-real video: color-coded proxies at metric scale, cameras locked to the timeline, framing audits, playblast and hand-off sheet   |
| [scenario-blender-export](skills/dcc/blender/scenario-blender-export/SKILL.md)                         | Exports for game engines: FBX, GLB, USDZ and STL presets for Unity, Unreal, Godot, Roblox, three.js, round-trip checks, LODs, collision, batch                 |
| [scenario-blender-geometry-nodes](skills/dcc/blender/scenario-blender-geometry-nodes/SKILL.md)         | Geometry Nodes: procedural modeling, scattering, curves and loops, simulation zones, 5.2 physics, closures and bundles, node-group assets                      |
| [scenario-blender-grease-pencil](skills/dcc/blender/scenario-blender-grease-pencil/SKILL.md)           | Grease Pencil in Blender 5.x: 2D and 2.5D illustration, frame-by-frame and cutout animation, fills, interpolation, Line Art, strokes on meshes                 |
| [scenario-blender-hair](skills/dcc/blender/scenario-blender-hair/SKILL.md)                             | Hair and fur with hair curves: hairstyles, animal fur, Essentials hair nodes, density masks and partings, hair cards and mesh hair for games                   |
| [scenario-blender-hard-surface](skills/dcc/blender/scenario-blender-hard-surface/SKILL.md)             | Hard surface in Blender: booleans and cutters, bevels, weighted normals, support loops and creases, fixing smeared or pinched shading                          |
| [scenario-blender-lighting-rendering](skills/dcc/blender/scenario-blender-lighting-rendering/SKILL.md) | Blender lighting and rendering: motivated and three-point setups, HDRI and sun, EEVEE vs Cycles, noise and leaks, AgX color management, passes and compositing |
| [scenario-blender-previs-storyboard](skills/dcc/blender/scenario-blender-previs-storyboard/SKILL.md)   | Script to previs in Blender: beats to shot list, cameras and lenses, staging and screen direction, cuts and camera moves, storyboards and animatics            |
| [scenario-blender-retopology](skills/dcc/blender/scenario-blender-retopology/SKILL.md)                 | Retopology in Blender: dense sculpt, scan, or AI mesh to clean topology for animation, subdivision, or a game low poly, loop and pole placement                |
| [scenario-blender-rigging](skills/dcc/blender/scenario-blender-rigging/SKILL.md)                       | Rigging in Blender: Rigify metarigs, automatic weights and weight fixes, IK/FK, foot roll, twist bones, drivers and custom properties                          |
| [scenario-blender-sculpting](skills/dcc/blender/scenario-blender-sculpting/SKILL.md)                   | Sculpting heads and characters in Blender: blockout from primitives, planes and landmarks, stylized and realistic faces, remesh or multires resolution         |
| [scenario-blender-texturing-shading](skills/dcc/blender/scenario-blender-texturing-shading/SKILL.md)   | Texturing and shading in Blender: PBR from texture sets, procedural materials, wear and grime, triplanar mapping, skin and eyes, stylized looks                |
| [scenario-blender-uv-baking](skills/dcc/blender/scenario-blender-uv-baking/SKILL.md)                   | UVs and baking in Blender: seams, packing, texel density, UDIMs, normal, AO, curvature, and ID bakes from high poly or Multires, fixing bad bakes              |

### Expert tools: Maya

DCC software. A lead and ten specialists that drive Autodesk Maya 2027 through Python, batch or
live: modeling, retopology and UVs, rigging, skinning, animation, groom, FX, look dev, Arnold
lighting and rendering, pipeline scripting.

| Skill                                                                                         | Use it for                                                                                                                                                   |
| --------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [scenario-maya-expert](skills/dcc/maya/scenario-maya-expert/SKILL.md)                         | Maya lead: maya.cmds and OpenMaya 2.0, mayapy batch jobs, a commandPort or MCP bridge into a live Maya, scene validation, Maya 2027 traps                    |
| [scenario-maya-animation](skills/dcc/maya/scenario-maya-animation/SKILL.md)                   | Maya animation: cycles, jumps, heavy lifts, acting and lip sync, stepped blocking to spline and polish, Graph Editor, layers, mocap cleanup, game clips      |
| [scenario-maya-deformation](skills/dcc/maya/scenario-maya-deformation/SKILL.md)               | Skinning in Maya: binding and weight painting, Skin Tools or ngSkinTools layers, fixing pinching and volume loss, weights for Unreal or Unity                |
| [scenario-maya-fx](skills/dcc/maya/scenario-maya-fx/SKILL.md)                                 | Maya FX: nCloth and Nucleus, nParticles, Bifrost smoke, fire, liquids, and MPM, MASH scattering                                                              |
| [scenario-maya-groom](skills/dcc/maya/scenario-maya-groom/SKILL.md)                           | Grooming with XGen: scalp hair, brows, lashes, and fur, guides, clumps, and density maps, aiStandardHair, hair that moves                                    |
| [scenario-maya-lighting-rendering](skills/dcc/maya/scenario-maya-lighting-rendering/SKILL.md) | Maya lighting and rendering with Arnold: hero, character, and sequence lighting, noise and fireflies, AOVs and light groups, denoising, color management     |
| [scenario-maya-lookdev](skills/dcc/maya/scenario-maya-lookdev/SKILL.md)                       | Look dev in Maya with Arnold: OpenPBR or aiStandardSurface, Substance and UDIM texture sets, color spaces, normal and displacement fixes, skin, metal, glass |
| [scenario-maya-modeling](skills/dcc/maya/scenario-maya-modeling/SKILL.md)                     | Maya modeling: hard-surface props and vehicles, game-ready or SubD models, base meshes, support loops vs bevels vs creases, scene cleanup                    |
| [scenario-maya-pipeline-scripting](skills/dcc/maya/scenario-maya-pipeline-scripting/SKILL.md) | Maya pipeline code: mayapy batch jobs, scene validation and fixes, FBX for Unreal or Unity, Alembic, USD, references, PySide6 tools                          |
| [scenario-maya-retopology-uv](skills/dcc/maya/scenario-maya-retopology-uv/SKILL.md)           | Retopology and UVs in Maya: sculpt, scan, or AI mesh to animation-ready or game-ready topology, Quad Draw, deformation tests, UV layout                      |
| [scenario-maya-rigging](skills/dcc/maya/scenario-maya-rigging/SKILL.md)                       | Rigging in Maya: joint placement and orientation, IK/FK switching and matching, space switching, foot roll, spline spines, matrix rigging, controls          |

### Expert tools: Unreal Engine

Game engine. A lead and nine specialists that drive Unreal Engine 5.8 on macOS through Editor
Python, headless jobs, and Epic's Unreal MCP server: world building, materials, lighting and
rendering, gameplay, animation, cinematics, VFX, pipeline automation, performance.

| Skill                                                                                                          | Use it for                                                                                                                                                   |
| -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [scenario-unreal-expert](skills/game-engines/unreal/scenario-unreal-expert/SKILL.md)                           | Unreal lead: Editor Python, headless UnrealEditor-Cmd jobs, Epic's Unreal MCP server, the Remote Control API, console commands, 5.8 traps                    |
| [scenario-unreal-animation](skills/game-engines/unreal/scenario-unreal-animation/SKILL.md)                     | Unreal animation: skeletal import, IK Rig and Retargeter, Motion Matching and Pose Search, root motion, foot IK, Control Rig                                 |
| [scenario-unreal-buildings](skills/game-engines/unreal/scenario-unreal-buildings/SKILL.md)                     | Unreal buildings from data in any style: profile and style sheet, plan and rooms, bearing, checks, stairs, light, furniture, keyed laying                    |
| [scenario-unreal-cartography](skills/game-engines/unreal/scenario-unreal-cartography/SKILL.md)                 | Unreal maps from a brief: relief, water, ways and places as data, with checks, frozen regions, joined borders, multilingual pictures and layer exports       |
| [scenario-unreal-cinematics](skills/game-engines/unreal/scenario-unreal-cinematics/SKILL.md)                   | Unreal cinematics with Sequencer: shot lists, master and shot sequences, cameras and lenses, per-shot lighting, Movie Render Graph output                    |
| [scenario-unreal-gameplay](skills/game-engines/unreal/scenario-unreal-gameplay/SKILL.md)                       | Unreal gameplay: characters and abilities, enemy AI, HUD, Blueprint vs C++, GAS, StateTree vs Behavior Tree, Enhanced Input, replication                     |
| [scenario-unreal-lighting-rendering](skills/game-engines/unreal/scenario-unreal-lighting-rendering/SKILL.md)   | Unreal lighting and rendering: physical units and exposure, Lumen, MegaLights, virtual shadow maps, sky and fog, post process, path tracer                   |
| [scenario-unreal-materials](skills/game-engines/unreal/scenario-unreal-materials/SKILL.md)                     | Unreal materials: master materials and instances, Substrate, glass and emissives, decals, landscape layers and RVT, toon shading, shader permutations        |
| [scenario-unreal-performance](skills/game-engines/unreal/scenario-unreal-performance/SKILL.md)                 | Unreal performance: frame budgets, CPU vs GPU bound, hitches and PSO stutter, GC spikes, Lumen, Nanite, VSM, and Niagara cost, profiling                     |
| [scenario-unreal-pipeline-automation](skills/game-engines/unreal/scenario-unreal-pipeline-automation/SKILL.md) | Unreal pipeline: bulk FBX, USD, OBJ, or glTF import from Maya, ZBrush, or Blender, Editor Python tools, Interchange, naming and validation, cook and package |
| [scenario-unreal-ruins](skills/game-engines/unreal/scenario-unreal-ruins/SKILL.md)                             | Age and ruin on Unreal buildings: wear as one dial, broken walls and vaults, falls and heaps, aged roofs, moss, ivy and trees with a cause                   |
| [scenario-unreal-sites](skills/game-engines/unreal/scenario-unreal-sites/SKILL.md)                             | Places of several buildings: reason and history, composition, ways and views, streets and plots, a walk in gray volumes before anything is built             |
| [scenario-unreal-stone](skills/game-engines/unreal/scenario-unreal-stone/SKILL.md)                             | Stone as real pieces for Unreal: rubble and squared walls, arches, vaults, tracery, stained glass, statues, rock-cut halls, quays and sea walls              |
| [scenario-unreal-timber](skills/game-engines/unreal/scenario-unreal-timber/SKILL.md)                           | Timber and roofs as real pieces for Unreal: log, frame and board walls, trusses, slate to thatch, doors and windows, hearths, ships, a house from a sentence |
| [scenario-unreal-vfx](skills/game-engines/unreal/scenario-unreal-vfx/SKILL.md)                                 | Unreal VFX: Niagara systems (fireballs, trails, impacts, smoke, sparks), Niagara fluids, scalability and pooling, Chaos destruction                          |
| [scenario-unreal-world-building](skills/game-engines/unreal/scenario-unreal-world-building/SKILL.md)           | Unreal levels and open worlds: World Partition, Data Layers, Level Instances, HLOD, landscape, foliage, PCG scatter, Nanite                                  |

### Expert tools: Unity

Game engine. A lead and thirteen specialists that drive Unity 6.3 LTS on macOS through batch mode, a
live editor, and command-line builds: architecture, gameplay, 2D, animation, UI, VFX, shaders,
rendering and lighting, world building, performance, mobile, Web, pipeline automation. Every
procedure was run live in Unity 6.3.

| Skill                                                                                                       | Use it for                                                                                                                                                      |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-unity-expert](skills/game-engines/unity/scenario-unity-expert/SKILL.md)                           | Unity lead: batch mode and -executeMethod jobs, a live editor over the Unity CLI, MCP servers, the Test Framework, command-line builds, proof by capture        |
| [scenario-unity-2d](skills/game-engines/unity/scenario-unity-2d/SKILL.md)                                   | Unity 2D in URP: sprite import and PPU, atlases, Tilemaps and Rule Tiles, 2D lights, 2D animation, platformer and top-down controllers                          |
| [scenario-unity-animation](skills/game-engines/unity/scenario-unity-animation/SKILL.md)                     | Unity animation and cameras: humanoid import and retargeting, Animator Controllers and blend trees, root motion, Animation Rigging, Timeline, Cinemachine 3     |
| [scenario-unity-architecture](skills/game-engines/unity/scenario-unity-architecture/SKILL.md)               | Unity C# architecture: ScriptableObject data, events and services, inventory, health, save and load, Input System, Awaitable, assembly definitions, Git and LFS |
| [scenario-unity-gameplay](skills/game-engines/unity/scenario-unity-gameplay/SKILL.md)                       | Unity gameplay: enemy AI, NavMesh and agents, state machines and behavior trees, projectile physics, collision layers, CharacterController vs Rigidbody         |
| [scenario-unity-mobile](skills/game-engines/unity/scenario-unity-mobile/SKILL.md)                           | Unity on Android and iOS: frame and thermal budgets, texture compression, touch controls and safe areas, startup time, AAB and signing                          |
| [scenario-unity-performance](skills/game-engines/unity/scenario-unity-performance/SKILL.md)                 | Unity performance: frame spikes and hitches, GC, draw and SetPass calls, CPU vs GPU bound, Profiler, Memory Profiler, Frame Debugger, GPU Resident Drawer       |
| [scenario-unity-pipeline-automation](skills/game-engines/unity/scenario-unity-pipeline-automation/SKILL.md) | Unity content pipeline: AssetPostprocessor import rules, prefab and scene generation from script, Addressables, content-validation tests, CI builds             |
| [scenario-unity-rendering-lighting](skills/game-engines/unity/scenario-unity-rendering-lighting/SKILL.md)   | Unity rendering and lighting: URP setup and quality tiers, sun and sky, lightmaps and Adaptive Probe Volumes, reflection probes, shadow and bake fixes          |
| [scenario-unity-shaders](skills/game-engines/unity/scenario-unity-shaders/SKILL.md)                         | Unity shaders in URP: HLSL, Shader Graph water, toon, dissolve, and outline, renderer features on Render Graph, compute shaders, variants and stripping         |
| [scenario-unity-ui](skills/game-engines/unity/scenario-unity-ui/SKILL.md)                                   | Unity game UI: menus, settings, HUD and health bars, uGUI vs UI Toolkit, scaling from phone to 4K, layout groups, UXML and USS                                  |
| [scenario-unity-vfx](skills/game-engines/unity/scenario-unity-vfx/SKILL.md)                                 | Unity VFX: explosions, projectiles, spells, and smoke with the Particle System or VFX Graph, overdraw and mobile cost                                           |
| [scenario-unity-web](skills/game-engines/unity/scenario-unity-web/SKILL.md)                                 | Unity on the Web: WebGL and Web build settings, compression and server headers, build size and load time, portal limits, Addressables on the Web                |
| [scenario-unity-world-building](skills/game-engines/unity/scenario-unity-world-building/SKILL.md)           | Unity levels and open worlds: terrain from code or heightmaps, procedural islands, foliage rules, ProBuilder graybox, modular kits, landmarks, spline roads     |

### Expert tools: Godot

Game engine. A lead and thirteen specialists that drive Godot 4.7 on macOS through headless jobs,
windowed captures, GUT and gdUnit4 tests, and command-line exports: architecture, gameplay, 2D, 3D
worlds, animation, UI, VFX, shaders, rendering and lighting, audio, multiplayer, performance and
export, pipeline automation. Every procedure was run live in Godot 4.7.2.

| Skill                                                                                                       | Use it for                                                                                                                                                     |
| ----------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-godot-expert](skills/game-engines/godot/scenario-godot-expert/SKILL.md)                           | Godot lead: headless --script jobs, --import and --check-only, windowed captures, GUT tests, command-line exports, MCP into an editor, proof by capture        |
| [scenario-godot-2d](skills/game-engines/godot/scenario-godot-2d/SKILL.md)                                   | Godot 2D: platformer and top-down controllers, TileMapLayer and terrains, pixel-perfect stretch and cameras, 2D lights, y-sort, parallax, AI-generated sprites |
| [scenario-godot-3d-world](skills/game-engines/godot/scenario-godot-3d-world/SKILL.md)                       | Godot 3D levels: third-person and FPS controllers, CSG blockout, GridMap, terrain, MultiMesh scatter, streaming, Jolt physics, GLB imports                     |
| [scenario-godot-animation](skills/game-engines/godot/scenario-godot-animation/SKILL.md)                     | Godot animation: AnimationPlayer and RESET, AnimationTree state machines and blend spaces in code, Mixamo retargeting, root motion, IK, cutscenes              |
| [scenario-godot-architecture](skills/game-engines/godot/scenario-godot-architecture/SKILL.md)               | Godot code structure: scenes and nodes, signals and event bus autoloads, custom Resources, components, save and load, InputMap rebinding, typed GDScript       |
| [scenario-godot-audio](skills/game-engines/godot/scenario-godot-audio/SKILL.md)                             | Godot audio: buses and effects, volume sliders, combat with hundreds of enemies, 3D sound and reverb zones, adaptive and interactive music, SFX variation      |
| [scenario-godot-gameplay](skills/game-engines/godot/scenario-godot-gameplay/SKILL.md)                       | Godot gameplay: enemy AI that patrols, chases, and attacks, state machines, behavior trees, NavigationAgent3D, hitbox combat, dialogue, procedural dungeons    |
| [scenario-godot-multiplayer](skills/game-engines/godot/scenario-godot-multiplayer/SKILL.md)                 | Godot multiplayer: ENet and WebSocket host and join, RPCs, MultiplayerSpawner and Synchronizer, authority, lag, lobbies, dedicated servers                     |
| [scenario-godot-performance-export](skills/game-engines/godot/scenario-godot-performance-export/SKILL.md)   | Godot performance and shipping: profiling and monitors, CPU vs GPU bound, hitches, phones overheating, macOS, Web, Android, and iOS exports                    |
| [scenario-godot-pipeline-automation](skills/game-engines/godot/scenario-godot-pipeline-automation/SKILL.md) | Godot pipeline: batch GLB import and naming rules, import presets and post-import scripts, editor plugins, @tool, gdUnit4 and GitHub Actions CI                |
| [scenario-godot-rendering-lighting](skills/game-engines/godot/scenario-godot-rendering-lighting/SKILL.md)   | Godot rendering: Forward+, Mobile, or Compatibility, SDFGI, VoxelGI, and lightmaps, environment and fog, shadows, light leaks, quality tiers                   |
| [scenario-godot-shaders](skills/game-engines/godot/scenario-godot-shaders/SKILL.md)                         | Godot shaders: .gdshader spatial, canvas_item, particles, and sky code, VisualShader in code, toon water, dissolve, outlines, stencil, post-processing         |
| [scenario-godot-ui](skills/game-engines/godot/scenario-godot-ui/SKILL.md)                                   | Godot game UI: main menu, settings, HUD and health bars, Control layout, containers and anchors, themes, scaling to any screen, gamepad focus, localization    |
| [scenario-godot-vfx](skills/game-engines/godot/scenario-godot-vfx/SKILL.md)                                 | Godot VFX and game feel: GPUParticles explosions, fireballs with trails, impacts, sparks and smoke, hit stop, screen shake, particle cost on phones            |

### Expert tools: Roblox Studio

Game engine. A lead and thirteen specialists that drive Roblox Studio on macOS through its built-in
MCP server, playtests driven by code, offline Luau checks, and Rojo builds: architecture, Luau,
networking and security, data, tooling, environment, VFX and audio, UI, animation, gameplay, assets
and avatar items, performance, monetization. Procedures were run live in Roblox Studio 0.743.

| Skill                                                                                            | Use it for                                                                                                                                                                               |
| ------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-roblox-expert](skills/game-engines/roblox/scenario-roblox-expert/SKILL.md)             | Roblox lead: Studio's built-in MCP server, Luau run in Edit and in playtests, simulated input and captures, two-solver type checks, Rojo, RunScript, Open Cloud                          |
| [scenario-roblox-animation](skills/game-engines/roblox/scenario-roblox-animation/SKILL.md)       | Roblox animation: priorities and blending, events and markers, Blender and FBX imports, custom and creature rigs, IKControl, FaceControls, Animate replacements, NPC animators           |
| [scenario-roblox-architecture](skills/game-engines/roblox/scenario-roblox-architecture/SKILL.md) | Roblox code structure: where scripts go, RunContext, module loaders, services and controllers, signals and attributes, CollectionService tags, cleanup, Rojo layout                      |
| [scenario-roblox-assets](skills/game-engines/roblox/scenario-roblox-assets/SKILL.md)             | Roblox 3D assets and avatar items: Blender, GLB, and FBX imports, AI-generated meshes, scale in studs, triangle and texture budgets, PBR SurfaceAppearance, UGC validation               |
| [scenario-roblox-data](skills/game-engines/roblox/scenario-roblox-data/SKILL.md)                 | Roblox player data: DataStores and UpdateAsync, session locking with ProfileStore, schema migration, receipts granted once, trading, leaderboards, MemoryStore, teleports                |
| [scenario-roblox-environment](skills/game-engines/roblox/scenario-roblox-environment/SKILL.md)   | Roblox maps and lighting: graybox, terrain, parts vs unions, collision fidelity, MaterialVariants, Lighting and Atmosphere moods, foliage scatter, streaming, level of detail            |
| [scenario-roblox-gameplay](skills/game-engines/roblox/scenario-roblox-gameplay/SKILL.md)         | Roblox gameplay: NPC AI and pathfinding, hundreds of enemies, hitboxes and melee combos, raycasts and projectiles, knockback, physics movers, vehicles, round loops                      |
| [scenario-roblox-luau](skills/game-engines/roblox/scenario-roblox-luau/SKILL.md)                 | Roblox Luau: task library and deferred events, --!strict and the new type solver, typed classes, memory leaks, Parallel Luau with Actors, --!native, buffers                             |
| [scenario-roblox-monetization](skills/game-engines/roblox/scenario-roblox-monetization/SKILL.md) | Roblox monetization and live ops: Developer Products and passes, subscriptions, receipts granted once, loot odds and PolicyService, rewarded video, analytics funnels, A/B tests         |
| [scenario-roblox-networking](skills/game-engines/roblox/scenario-roblox-networking/SKILL.md)     | Roblox networking and security: remote design and server validation, rate limits, speed, fly, and hitbox exploits, network ownership, Server Authority, bandwidth                        |
| [scenario-roblox-performance](skills/game-engines/roblox/scenario-roblox-performance/SKILL.md)   | Roblox performance: mobile FPS and frame spikes, server heartbeat, physics and network load, memory leaks, MicroProfiler and Script Profiler, streaming, budgets, releases and rollbacks |
| [scenario-roblox-tooling](skills/game-engines/roblox/scenario-roblox-tooling/SKILL.md)           | Roblox team tooling: Rojo and Script Sync, Wally, Rokit, luau-lsp, Selene, StyLua, Lune and in-engine tests, GitHub Actions CI, Open Cloud publishing and Luau Execution                 |
| [scenario-roblox-ui](skills/game-engines/roblox/scenario-roblox-ui/SKILL.md)                     | Roblox game UI and input: HUD, menus, shop grids, scaling from phone to TV, safe areas, layouts and StyleSheets, gamepad navigation, the Input Action System, localization               |
| [scenario-roblox-vfx-audio](skills/game-engines/roblox/scenario-roblox-vfx-audio/SKILL.md)       | Roblox VFX and audio: particles, beams, trails, flipbooks, hit and explosion effects, the Audio API with wires and emitters, 3D sound, music and ducking, footsteps                      |

### Expert tools: 3ds Max

DCC software. A lead and eleven specialists that drive Autodesk 3ds Max 2027 on Windows through
pymxs and MAXScript, Autodesk's 3ds Max MCP server, community bridges, or 3dsmaxbatch: scenes,
modeling, game assets, UVs and baking, materials, lighting and rendering with Arnold, V-Ray, and
Corona, archviz, animation and rigging, FX, scripting, generated assets from Scenario.

| Skill                                                                                               | Use it for                                                                                                                                   |
| --------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-3dsmax-expert](skills/dcc/3dsmax/scenario-3dsmax-expert/SKILL.md)                         | 3ds Max lead: pymxs and MAXScript, Autodesk's MCP server, community bridges, 3dsmaxbatch, the review loop, scene audits, 2027 traps, routing |
| [scenario-3dsmax-animation-rigging](skills/dcc/3dsmax/scenario-3dsmax-animation-rigging/SKILL.md)   | 3ds Max animation and rigging: keys by script, Curve Editor, camera paths, constraint flips, CAT and Biped, Skin, FBX clips for engines      |
| [scenario-3dsmax-archviz](skills/dcc/3dsmax/scenario-3dsmax-archviz/SKILL.md)                       | Archviz in 3ds Max: Revit, SketchUp, or DWG intake, camera sign-off, dressing and scatter, stills and animation budgets, batch delivery      |
| [scenario-3dsmax-fx](skills/dcc/3dsmax/scenario-3dsmax-fx/SKILL.md)                                 | 3ds Max FX: tyFlow destruction and particles, PhysX rigid bodies, cloth drapes and reveals, scatter, caches, simulation budgets              |
| [scenario-3dsmax-game-assets](skills/dcc/3dsmax/scenario-3dsmax-game-assets/SKILL.md)               | 3ds Max models for game engines: high to low poly, smoothing groups, weighted normals, LODs, UCX collision, sockets, pivots, FBX export      |
| [scenario-3dsmax-generation](skills/dcc/3dsmax/scenario-3dsmax-generation/SKILL.md)                 | Generated assets in 3ds Max: Scenario GLB, FBX, textures, HDRIs, and splats landed at the right scale, renders sent out for enhancement      |
| [scenario-3dsmax-lighting-rendering](skills/dcc/3dsmax/scenario-3dsmax-lighting-rendering/SKILL.md) | 3ds Max lighting and rendering with Arnold, V-Ray 7, or Corona: noise and fireflies, exposure, ACES and OCIO, light mixes, render times      |
| [scenario-3dsmax-materials](skills/dcc/3dsmax/scenario-3dsmax-materials/SKILL.md)                   | 3ds Max materials: OpenPBR, Physical, VRayMtl, Corona Physical, PBR texture sets, color spaces, OCIO, layered wear, material audits          |
| [scenario-3dsmax-modeling](skills/dcc/3dsmax/scenario-3dsmax-modeling/SKILL.md)                     | 3ds Max modeling: Editable Poly, the modifier stack, Boolean cuts, chamfer and Smart Bevel, OpenSubdiv and creases, splines, cleanup         |
| [scenario-3dsmax-scene](skills/dcc/3dsmax/scenario-3dsmax-scene/SKILL.md)                           | 3ds Max scenes: system units and scale, import and merge, far-origin objects, layers and naming, XRefs, CAD cleanup, file hygiene            |
| [scenario-3dsmax-scripting](skills/dcc/3dsmax/scenario-3dsmax-scripting/SKILL.md)                   | pymxs and MAXScript code: translation traps, undo and performance, batch jobs, tool packaging, plugin packages, porting old scripts          |
| [scenario-3dsmax-uv-baking](skills/dcc/3dsmax/scenario-3dsmax-uv-baking/SKILL.md)                   | UVs and baking in 3ds Max: Unwrap UVW, Peel, packing, texel density, lightmap channels, Bake to Texture, normal map checks                   |

### Expert tools: After Effects

Motion design software. A lead and thirteen specialists that drive Adobe After Effects 27.0 and 2026
through ExtendScript, a mailbox bridge in the open session, osascript, AfterFX.exe, or aerender:
project hygiene, keyframe animation, shape layers, typography, expressions, scripting and batch
versions, character rigging, compositing, tracking, 3D, effects, color and delivery, ads and
variants.

| Skill                                                                                                                  | Use it for                                                                                                                                |
| ---------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-after-effects-expert](skills/dcc/after-effects/scenario-after-effects-expert/SKILL.md)                       | After Effects lead: the mailbox bridge, osascript, AfterFX.exe, aerender, the inspect-change-verify loop, audits, contact sheets, routing |
| [scenario-after-effects-3d](skills/dcc/after-effects/scenario-after-effects-3d/SKILL.md)                               | 3D in After Effects: GLB and FBX models, Advanced 3D, environment lights, shadow catchers, cameras, depth of field, 2.5D parallax         |
| [scenario-after-effects-animation](skills/dcc/after-effects/scenario-after-effects-animation/SKILL.md)                 | Keyframe animation in After Effects: easing, overshoot, anticipation, overlap and stagger, arcs, nulls, motion blur, retiming             |
| [scenario-after-effects-character-rigging](skills/dcc/after-effects/scenario-after-effects-character-rigging/SKILL.md) | 2D cut-out characters in After Effects: art prep, joints and parenting, IK, walk and run cycles, Puppet pins, lip sync                    |
| [scenario-after-effects-color-delivery](skills/dcc/after-effects/scenario-after-effects-color-delivery/SKILL.md)       | Color and delivery in After Effects: color management, OCIO and ACES, banding, render settings, ProRes 4444 alpha, platform specs         |
| [scenario-after-effects-compositing](skills/dcc/after-effects/scenario-after-effects-compositing/SKILL.md)             | Compositing in After Effects: keying green and blue screens, mattes, roto, object removal, clean plates, light wrap, grain match          |
| [scenario-after-effects-expressions](skills/dcc/after-effects/scenario-after-effects-expressions/SKILL.md)             | After Effects expressions: sourceRectAtTime boxes, controllers, delays, loops, inertial bounce, counters, rigs that stay fast             |
| [scenario-after-effects-motion-production](skills/dcc/after-effects/scenario-after-effects-motion-production/SKILL.md) | Ads and commercial motion in After Effects: briefs, hooks, pacing to music, end cards, safe zones, variants for A/B tests                 |
| [scenario-after-effects-project](skills/dcc/after-effects/scenario-after-effects-project/SKILL.md)                     | After Effects projects: inherited or messy projects, naming, missing footage and fonts, frame rates, precomps, proxies, handover          |
| [scenario-after-effects-scripting](skills/dcc/after-effects/scenario-after-effects-scripting/SKILL.md)                 | After Effects scripting: versions from CSV or JSON, localized end cards, batch renders, aerender, templates, ExtendScript tools           |
| [scenario-after-effects-shape-layers](skills/dcc/after-effects/scenario-after-effects-shape-layers/SKILL.md)           | Shape layers in After Effects: line icons, logo reveals from SVG, Trim Paths, Repeater bursts, stroke taper, morphs, Lottie               |
| [scenario-after-effects-tracking](skills/dcc/after-effects/scenario-after-effects-tracking/SKILL.md)                   | Tracking in After Effects: point and planar tracks, screen replacement, corner pins, Warp Stabilizer, 3D Camera Tracker                   |
| [scenario-after-effects-typography](skills/dcc/after-effects/scenario-after-effects-typography/SKILL.md)               | Typography in After Effects: kinetic type, text animators and selectors, captions synced to audio, text that must fit                     |
| [scenario-after-effects-vfx](skills/dcc/after-effects/scenario-after-effects-vfx/SKILL.md)                             | Effects in After Effects with built-in tools: glow, sparks, shockwaves, light rays, lightning, heat haze, smoke and flame                 |

### Expert tools: Photoshop

DCC software. A lead and six specialists that drive Adobe Photoshop 2026 on macOS through
ExtendScript and Action Manager jobs, with Scenario models for the generative steps: selection edits
and expand, upscale and restore, compositing and skin, key art and store capsules, product mockups,
game textures and UI. Each toolkit has a live test suite run in Photoshop 27.11.

| Skill                                                                                                  | Use it for                                                                                                                                    |
| ------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------- |
| [scenario-photoshop-expert](skills/dcc/photoshop/scenario-photoshop-expert/SKILL.md)                   | Photoshop lead: ExtendScript and Action Manager jobs, one History state per edit, Scenario round trip as layers, pixel gates, PSD audits      |
| [scenario-photoshop-compositing](skills/dcc/photoshop/scenario-photoshop-compositing/SKILL.md)         | Photoshop compositing: cutouts and halos, Blend If and channel masks, contact and cast shadows, tone and grain match, skin after AI edits     |
| [scenario-photoshop-game-art](skills/dcc/photoshop/scenario-photoshop-game-art/SKILL.md)               | Photoshop game art: seamless textures with tile checks, seam repair, PBR maps, channel packing to TGA, power-of-two export, 9-slice UI        |
| [scenario-photoshop-generative-edit](skills/dcc/photoshop/scenario-photoshop-generative-edit/SKILL.md) | Photoshop selection edits with Scenario: inpaint, replace, remove, expand, tiles, masked placement with nothing changed outside               |
| [scenario-photoshop-key-art](skills/dcc/photoshop/scenario-photoshop-key-art/SKILL.md)                 | Photoshop key art: thumbnails, store capsules, ads and posters at channel sizes, live type that fits, unsafe zones, size-capped export        |
| [scenario-photoshop-mockups](skills/dcc/photoshop/scenario-photoshop-mockups/SKILL.md)                 | Photoshop mockups: smart-object placeholders fitted to four corners, design swaps, lighting and Displace from the product photo, batch export |
| [scenario-photoshop-upscale-restore](skills/dcc/photoshop/scenario-photoshop-upscale-restore/SKILL.md) | Photoshop upscale and restore: candidate stacks against Preserve Details, identity and detail gates, aligned restores and colorize            |

## Example prompts

Once the skills are installed and the MCP server is connected, ask your agent things like:

- "Generate four style-matched potion icons with transparent backgrounds for my RPG inventory"
- "Make a seamless brick texture, then upscale it to 2048 without breaking the tiling"
- "Turn this concept sketch into a 3D prop and let me preview it before I export the GLB"

## What is an Agent Skill?

A skill is a `SKILL.md` file with procedural knowledge an agent loads on demand, defined by the open
[Agent Skills specification](https://agentskills.io/specification). The `skills` CLI installs these
files into 70+ agents, and the ecosystem directory lives at [skills.sh](https://www.skills.sh).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution workflow, and [AGENTS.md](AGENTS.md) for
the authoring contract, the public-content policy, validation, and the application-testing bar.
One-time setup after cloning: install the [prerequisites](CONTRIBUTING.md#setup), uv included, then
run `pnpm install` (installs commitlint, cspell, prettier, and the husky git hooks).
`pnpm run validate` runs the same content checks CI runs; commit messages and the PR title are
linted separately with commitlint. PRs welcome; PR titles follow Conventional Commits since they
become the squash commit header on `main`.

Every script shipped with a core skill has a test suite in `tests/<name>/`; expert tools have one
suite per family instead. `pnpm test` runs them all (CI does too). Suites need Python 3.11+, plus
ffmpeg on PATH where a suite uses it. With uv installed, `pnpm test` gives each suite the
dependencies in its `tests/<name>/requirements.txt`; without uv, install them into `python3` first.
Python suites use stdlib `unittest`, TypeScript suites use vitest.

## License

[MIT](LICENSE)

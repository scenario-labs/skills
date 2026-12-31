# Install by role or goal

Pick your role, or the outcome you are after. Each command installs the lead skills for those
outcomes plus the sibling skills they hand work to, on top of `scenario` (connection and the core
loop); role commands also add the troubleshooting skills (`scenario-moderation`, `scenario-report`).
Commands can overlap, and installing two is fine. To install every Scenario skill at once, see the
[README](README.md#install). The Scenario skills need the Scenario MCP server connected (setup in
the README).

## By role

### 2D Artist

Concept art, sprites, and effects in one consistent style. 39 skills.

- **Concept Sketches** (`scenario-inspiration`, `scenario-image`). Try: "Give me four directions for
  a desert outpost, then a moodboard for the one I pick."
- **Sprites and VFX** (`scenario-sprite-animation`, `scenario-game-assets`). Try: "Make an 8-frame
  run cycle sprite sheet for this knight, and a matching slash effect."
- **Side-Scroller Kit** (`scenario-side-view-game-kit`). Try: "Make the sprites for my platformer's
  fox knight and a mole miner enemy, plus the layers for a mushroom forest level."
- **Side-Scroller Shots in Blender** (`scenario-blender-2d-animation`). Try: "Make a 10-second
  platformer shot of a red panda running through a jungle, animated in Blender, then the same shot
  in a snowy look."
- **One Image From Many References** (`scenario-multi-reference`). Try: "Put the knight from this
  sheet in the tavern from this painting, lit like this third image."
- **ChatGPT and Codex Pets** (`scenario-chatgpt-pet-create`, `scenario-chatgpt-pet-update`). Try:
  "Hatch a pet from our mascot, then give it a winter scarf."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-inspiration scenario-image scenario-sprite-animation scenario-side-view-game-kit scenario-blender-2d-animation scenario-game-assets scenario-image-editing scenario-image-segmentation scenario-text-overlay scenario-3d scenario-video scenario-consistency scenario-model-training scenario-refine-loop scenario-gpt-image scenario-mai-image scenario-seedream scenario-gemini-image scenario-reve scenario-ideogram scenario-grok-imagine-image scenario-luma-image scenario-multi-reference scenario-chatgpt-pet-create scenario-chatgpt-pet-update scenario-flux-image scenario-krea scenario-qwen-image scenario-recraft scenario-retro-diffusion scenario-z-image scenario-wan-image scenario-minimax-image scenario-muse-image scenario-kling-image scenario-pruna-image
```

Working in Photoshop? Add the expert tools for it: [Photoshop](skills/dcc/photoshop/README.md).

### 3D Artist

Meshes from a picture, rigged and ready to animate. 25 skills.

- **Image to 3D** (`scenario-3d`, `scenario-orbit-views`). Try: "Turn this prop concept into a
  textured GLB, then show it from the back and from above."
- **Rigging and Retargeting** (`scenario-rigging`, `scenario-meshy`). Try: "Rig this character mesh
  and give me a walk and an idle."
- **Motion From a Video** (`scenario-video-to-motion`). Try: "Put the dance in this phone clip on my
  character and export it for Unreal."
- **Scenario for Blender** (`scenario-blender`). Try: "Turn what I see in the viewport into a 3D
  prop and put it at my 3D cursor." This skill installs from the
  [extension's repository](https://github.com/scenario-labs/blender-plugin), not with the command
  below.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-3d scenario-orbit-views scenario-meshy scenario-skyboxes scenario-patina-retexture scenario-video scenario-rodin scenario-sparc3d scenario-3d-worlds scenario-video-to-motion scenario-video-editing scenario-patina scenario-rigging scenario-3d-builder scenario-hunyuan-3d scenario-tripo scenario-trellis scenario-sam-3d scenario-sperid scenario-cartwheel scenario-uthana scenario-viggle-3d
```

Working in ZBrush, Blender, Maya, 3ds Max or Photoshop? Add the expert tools for it:
[ZBrush](skills/dcc/zbrush/README.md), [Blender](skills/dcc/blender/README.md),
[Maya](skills/dcc/maya/README.md), [3ds Max](skills/dcc/3dsmax/README.md),
[Photoshop](skills/dcc/photoshop/README.md).

### Environment Artist

Surfaces, skies, and worlds a player can walk through. 14 skills.

- **Textures and Skyboxes** (`scenario-textures`, `scenario-skyboxes`). Try: "Make a seamless mossy
  cobblestone texture set with normal and roughness maps, and a matching overcast skybox."
- **Walkable 3D Worlds** (`scenario-3d-worlds`). Try: "Turn this concept painting into an explorable
  3D world."
- **A Room to Walk Into** (`scenario-walkable-room`). Try: "Turn this photo of my living room into a
  room I can walk around in the browser and throw the cushions."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-textures scenario-skyboxes scenario-3d-worlds scenario-walkable-room scenario-3d scenario-meshy scenario-image scenario-gemini-image scenario-audio scenario-sonilo scenario-patina
```

Working in Unreal Engine, Unity, Godot, or three.js? Add the expert tools for it:
[Unreal Engine](skills/game-engines/unreal/README.md), [Unity](skills/game-engines/unity/README.md),
[Godot](skills/game-engines/godot/README.md), [Three.js](skills/game-engines/threejs/README.md).

### Art Director

One look held across every asset, checked before it ships. 20 skills.

- **One Character, Every Shot** (`scenario-consistency`, `scenario-identity-library`). Try: "Keep
  this heroine identical across these twelve shots, poses and outfits included."
- **Quality Check Before It Ships** (`scenario-quality-gate`, `scenario-asset-analysis`). Try:
  "Check this batch against the brief and flag anything off-model."
- **Our Style, Trained** (`scenario-model-training`). Try: "Train a model on our 40 approved
  illustrations and generate new props in that style."
- **Comics and Graphic Novels** (`scenario-comic-creator`, `scenario-mangaka`,
  `scenario-storyboards`). Try: "Turn this photo and idea into a six-page watercolor comic, then a
  PDF."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-consistency scenario-identity-library scenario-quality-gate scenario-asset-analysis scenario-model-training scenario-image scenario-image-editing scenario-sprite-animation scenario-video scenario-refine-loop scenario-seedream scenario-gemini-image scenario-comic-creator scenario-mangaka scenario-multi-reference scenario-text-overlay scenario-storyboards
```

### Sound Designer

Music, voice, and effects that fit the picture. 16 skills.

- **Music and Score** (`scenario-audio`). Try: "Compose a 90-second tense exploration loop and a
  victory sting."
- **Sound Effects for Every Action** (`scenario-sonilo`). Try: "Score this gameplay clip with
  footsteps, a sword clash, and an explosion."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-audio scenario-sonilo scenario-video-assembly scenario-minimax-music scenario-elevenlabs scenario-ace-step scenario-audio-studio scenario-gemini-tts scenario-heygen-voice scenario-lyria scenario-minimax-speech scenario-qwen-tts scenario-seed-audio
```

### Video Producer

Trailers and clips, storyboarded, generated, cut, graded, and captioned. 54 skills.

- **Cinematic Trailers** (`scenario-video`, `scenario-storyboards`, `scenario-video-assembly`). Try:
  "Storyboard a 30-second trailer from this script, generate the shots, and cut them to music."
- **Captions for Every Platform** (`scenario-caption-studio`, `scenario-formats`). Try: "Add
  word-by-word captions to this video and export 9:16, 1:1, and 16:9 versions."
- **Lyric Videos** (`scenario-kinetic-music-video`). Try: "Turn this song into a vertical
  kinetic-typography lyric video."
- **Launch Films and Teasers** (`scenario-kinetic-film`). Try: "Make a 20-second kinetic-type teaser
  for our game from this brief, with generated music on the beat and our key art."
- **Brand Motion Loops** (`scenario-motion-loops`). Try: "Make a seamless 12-second background loop
  in our brand blue with our mascot floating over it."
- **Long Single-Pass Films** (`scenario-happywan-films`). Try: "Make a 20-second animated scene with
  dialogue from these three character images, as one timed shot script."
- **Takes Before Finals** (`scenario-seedance-drafts`). Try: "Draft five takes of this shot cheaply,
  review them, and finish only the best one at 1080p."
- **Trend Reel Recasts** (`scenario-reel-recast`). Try: "Recreate this trending dance reel with our
  character from her sheet, same moves and song, in a redecorated room."
- **Color Grades and LUTs** (`scenario-video-color-grade`). Try: "Grade this clip in six looks, keep
  only the red jacket in color on the noir one, export the .cube LUTs, and cut a showreel comparing
  them."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-video scenario-storyboards scenario-video-assembly scenario-caption-studio scenario-formats scenario-image scenario-image-editing scenario-text-overlay scenario-video-editing scenario-video-segmentation scenario-video-color-grade scenario-audio scenario-seedance-music-video scenario-seedance-storyboard scenario-seedance-drafts scenario-happywan-films scenario-reel-recast scenario-video-ads scenario-consistency scenario-asset-analysis scenario-minimax-video scenario-gemini-omni scenario-grok-imagine-video scenario-veo scenario-seedance scenario-kling scenario-vidu scenario-wan scenario-runway scenario-luma-video scenario-mischief scenario-magi scenario-ad-variants scenario-thumbnails scenario-kinetic-music-video scenario-ace-step scenario-motion-loops scenario-kinetic-film scenario-flux-video scenario-ltx scenario-ltx-editing scenario-pixverse scenario-muse-video scenario-pruna-video scenario-heygen-video scenario-sync-labs scenario-veed scenario-viggle-video scenario-video-to-motion scenario-lipsync-avatars scenario-descript
```

Working in After Effects? Add the expert tools for it:
[After Effects](skills/dcc/after-effects/README.md).

### Marketing Artist

Store art and ads that stay on brand at every size. 37 skills.

- **Store Art for Every Platform** (`scenario-formats`, `scenario-brand-kit`,
  `scenario-text-overlay`). Try: "Turn this key art into every storefront size, with our logo and
  the game's title."
- **Ads From One Shot** (`scenario-product-shots`, `scenario-video-ads`, `scenario-ugc`). Try: "From
  this product shot, make a 15-second video ad and three UGC-style variants."
- **Mobile Game UA Ads** (`scenario-game-ua-ads`). Try: "Make a 10-second vertical UA ad with a fail
  tease for a pin-pull rescue puzzle, with hook text, win bursts, and an end card."
- **Campaign Variants** (`scenario-ad-variants`). Try: "Make three hook-copy variants from this
  gameplay clip, preserving its action and audio."
- **Video Thumbnails** (`scenario-thumbnails`). Try: "Make a readable boss-fight thumbnail with this
  character reference and the exact headline ONE HIT LEFT."
- **Brand Films and Promos** (`scenario-kinetic-film`). Try: "Turn this product brief into a
  30-second kinetic-type promo, scored with generated music and sound effects, delivered in 4K and
  9:16."
- **Fan-Cam Moments** (`scenario-fan-cam`). Try: "Put the person in this photo on the stadium
  jumbotron, cheering, then animate it."
- **Playable Ads** (`scenario-playable-ads`). Try: "Turn this gameplay recording into a playable ad
  for Meta, Google and AppLovin."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-formats scenario-brand-kit scenario-text-overlay scenario-product-shots scenario-video-ads scenario-game-ua-ads scenario-ugc scenario-inspiration scenario-image scenario-image-editing scenario-video scenario-video-editing scenario-audio scenario-video-assembly scenario-consistency scenario-asset-analysis scenario-veo scenario-seedance scenario-kling scenario-elevenlabs scenario-ad-variants scenario-thumbnails scenario-fan-cam scenario-playable-ads scenario-game-assets scenario-3d scenario-kinetic-film scenario-kinetic-music-video scenario-bria scenario-phota scenario-riverflow scenario-recraft scenario-lipsync-avatars scenario-descript
```

Working in Photoshop? Add the expert tools for it: [Photoshop](skills/dcc/photoshop/README.md).

### Technical Director

Repeatable pipelines the whole team can run. 5 skills.

- **Workflows Rebuilt From ComfyUI** (`scenario-workflow-authoring`). Try: "Rebuild this ComfyUI
  graph as a Scenario workflow and publish it as an app."
- **Custom Pipelines** (`scenario-workflows`). Try: "Run our sketch-to-final workflow on these 20
  sketches and collect the results."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-workflow-authoring scenario-workflows
```

Working in Unreal Engine, Unity, Godot, or three.js? Add the expert tools for it:
[Unreal Engine](skills/game-engines/unreal/README.md), [Unity](skills/game-engines/unity/README.md),
[Godot](skills/game-engines/godot/README.md), [Three.js](skills/game-engines/threejs/README.md).

### Producer

The right model at the right cost, and spend under control. 11 skills.

- **Model Bake-Offs With Cost** (`scenario-model-comparison`). Try: "Compare three image models on
  this brief, with quality and credit cost side by side."
- **Team Budgets** (`scenario-admin-analytics`, `scenario-team-admin`, `scenario-task-tracking`).
  Try: "Show last month's credit use by project, and cap each freelancer's spend."
- **Cleanup and Undo** (`scenario-delete-restore`). Try: "Delete last sprint's rejected drafts, then
  bring back the LoRA I deleted by mistake."

```bash
npx skills add scenario-labs/skills --skill scenario scenario-moderation scenario-report scenario-model-comparison scenario-admin-analytics scenario-team-admin scenario-task-tracking scenario-video-editing scenario-refine-loop scenario-delete-restore scenario-asset-analysis
```

### Game Developer

Gameplay, UI, animation, performance, and mobile or Web builds, driven inside the engine. These are
expert tools: each family installs as one set, with its command in the family README:
[Unreal Engine](skills/game-engines/unreal/README.md), [Unity](skills/game-engines/unity/README.md),
[Godot](skills/game-engines/godot/README.md), [Three.js](skills/game-engines/threejs/README.md).

## By goal

### Game art and 3D

Sprites, tilesets, textures, skyboxes, 3D props, and walkable spaces in one consistent style. 36
skills.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-game-assets scenario-sprite-animation scenario-side-view-game-kit scenario-blender-2d-animation scenario-textures scenario-skyboxes scenario-3d scenario-image scenario-patina-retexture scenario-walkable-room scenario-playable-ads scenario-video scenario-consistency scenario-model-training scenario-refine-loop scenario-moderation scenario-meshy scenario-rodin scenario-sparc3d scenario-3d-worlds scenario-gemini-image scenario-audio scenario-sonilo scenario-patina scenario-rigging scenario-3d-builder scenario-hunyuan-3d scenario-tripo scenario-trellis scenario-sam-3d scenario-sperid scenario-cartwheel scenario-uthana scenario-viggle-3d scenario-video-to-motion
```

### Marketing and brand visuals

One product shot and a brief turned into on-brand stills, ads, UGC videos, kinetic-type promo films,
and every placement size. 24 skills.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-product-shots scenario-brand-kit scenario-video-ads scenario-ugc scenario-formats scenario-inspiration scenario-image scenario-image-editing scenario-text-overlay scenario-video scenario-video-editing scenario-audio scenario-video-assembly scenario-consistency scenario-asset-analysis scenario-veo scenario-seedance scenario-kling scenario-elevenlabs scenario-ad-variants scenario-thumbnails scenario-kinetic-film scenario-kinetic-music-video
```

### Video, music video, and audio

Video made, edited, and scored, from a single clip to a whole-song music video, with voice, music,
and sound effects. 54 skills.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-video scenario-video-editing scenario-video-segmentation scenario-video-color-grade scenario-audio scenario-video-assembly scenario-image-editing scenario-text-overlay scenario-seedance-music-video scenario-seedance-drafts scenario-happywan-films scenario-consistency scenario-reel-recast scenario-image scenario-kinetic-music-video scenario-minimax-video scenario-gemini-omni scenario-grok-imagine-video scenario-veo scenario-seedance scenario-kling scenario-vidu scenario-wan scenario-runway scenario-luma-video scenario-mischief scenario-magi scenario-minimax-music scenario-elevenlabs scenario-ace-step scenario-sonilo scenario-motion-loops scenario-kinetic-film scenario-audio-studio scenario-gemini-tts scenario-heygen-voice scenario-lyria scenario-minimax-speech scenario-qwen-tts scenario-seed-audio scenario-flux-video scenario-ltx scenario-ltx-editing scenario-pixverse scenario-muse-video scenario-pruna-video scenario-heygen-video scenario-sync-labs scenario-veed scenario-viggle-video scenario-video-to-motion scenario-lipsync-avatars scenario-descript
```

### Consistent characters and custom models

One character, product, or style held across a whole set, and a model trained on your own art. 11
skills.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-consistency scenario-identity-library scenario-model-training scenario-image-editing scenario-sprite-animation scenario-video scenario-asset-analysis scenario-quality-gate scenario-seedream scenario-gemini-image
```

### Images and editing

Images generated and edited, exact text overlays, and a sequence storyboarded. 43 skills.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-image scenario-multi-reference scenario-image-editing scenario-image-segmentation scenario-text-overlay scenario-storyboards scenario-comic-creator scenario-mangaka scenario-game-assets scenario-textures scenario-skyboxes scenario-video scenario-video-editing scenario-seedance-storyboard scenario-video-ads scenario-video-assembly scenario-consistency scenario-asset-analysis scenario-gpt-image scenario-mai-image scenario-seedream scenario-gemini-image scenario-reve scenario-ideogram scenario-grok-imagine-image scenario-luma-image scenario-ad-variants scenario-thumbnails scenario-flux-image scenario-bria scenario-kling-image scenario-krea scenario-minimax-image scenario-muse-image scenario-phota scenario-pruna-image scenario-qwen-image scenario-recraft scenario-retro-diffusion scenario-riverflow scenario-wan-image scenario-z-image
```

### ChatGPT and Codex pets

An animated pet hatched from an idea or a photo, or an existing one fixed or restyled, delivered as
a sprite sheet, a GIF, and a Codex package. 3 skills.

```bash
npx skills add scenario-labs/skills --skill scenario scenario-chatgpt-pet-create scenario-chatgpt-pet-update
```

## Expert tools

Teams of skills that drive DCC software and game engines installed on your machine. They need the
application. The Photoshop family and the Blender blockout skill also call the Scenario MCP server;
a few other skills take assets made through it by the Scenario skills. Each family installs as one
set: [ZBrush](skills/dcc/zbrush/README.md), [Blender](skills/dcc/blender/README.md),
[Maya](skills/dcc/maya/README.md), [Unreal Engine](skills/game-engines/unreal/README.md),
[Unity](skills/game-engines/unity/README.md), [Godot](skills/game-engines/godot/README.md),
[After Effects](skills/dcc/after-effects/README.md), [Photoshop](skills/dcc/photoshop/README.md),
[Three.js](skills/game-engines/threejs/README.md).

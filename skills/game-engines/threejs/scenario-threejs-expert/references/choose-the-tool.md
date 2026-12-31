# Three.js, or another tool?

Load this when the request does not name a tool, when two tools could do it, or when a three.js
project meets a limit that no setting will move. One question decides most cases: **where will
people see the result?**

## By destination

| People see it                                                                                                       | Use                               | Lead skill                      |
| ------------------------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------------------- |
| By opening a link: viewer, configurator, landing page, walk-through, 3D map or data view, small game, playable demo | three.js                          | this one                        |
| Inside an existing site or web app, beside text, forms and a cart                                                   | three.js                          | this one                        |
| As a picture or a film with path-traced light, hair, cloth, fluids or a hand-animated character                     | Blender                           | `scenario-blender-expert`       |
| As a film made from data, in many versions, languages or formats                                                    | three.js, rendered frame by frame | `scenario-threejs-film`         |
| As an installed game or simulation where realism is the selling point, on PC or console                             | Unreal Engine                     | `scenario-unreal-expert`        |
| As an installed game, first on phones, or on many platforms and consoles without photoreal graphics                 | Unity                             | `scenario-unity-expert`         |
| As an installed game, 2D or modest 3D, with an open source engine                                                   | Godot                             | `scenario-godot-expert`         |
| Inside Roblox, by its players                                                                                       | Roblox Studio                     | `scenario-roblox-expert`        |
| As titles, compositing or graphics over footage                                                                     | After Effects                     | `scenario-after-effects-expert` |

## What three.js does better

- **It opens at once.** A built viewer with a GLB loader weighs about 160 KB compressed, 250 KB with
  `WebGPURenderer` and bloom. Small 3D scenes exported to the web weighed 7.8 MB from Godot and 12.2
  MB from Unity in the tests of those skill families.
- **It is part of the page.** Text, forms, prices, translations, analytics and screen readers stay
  HTML. The address can carry the state: a color, a room, a customer name.
- **An agent can finish it alone.** All of it is text, a browser runs it without a window, and each
  frame can be captured and measured. No editor has to be open.
- **It ships in a minute.** A new version is a file on a server. There is no store review.

## What it does not do

| Need                                                                                | Why three.js is the wrong base                                     | Go to                                                     |
| ----------------------------------------------------------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------------- |
| Consoles                                                                            | It runs in a browser, and consoles do not accept a page as a game  | Unreal, Unity                                             |
| Artists who place and tune by hand, every day                                       | There is no level editor of that class, only code and small panels | Unreal, Unity, Godot                                      |
| Large photoreal worlds in real time, with streaming and dynamic global illumination | You would write what an engine already has                         | Unreal                                                    |
| Sculpting, retopology, UVs, weights, hair, simulation                               | It shows meshes, it does not author them                           | Blender, `scenario-zbrush-expert`, `scenario-maya-expert` |
| Online play with accounts, matchmaking and a trusted server                         | It draws. The network and the server are yours to build            | Unity, Unreal, Godot, Roblox                              |
| One perfect still                                                                   | A path tracer gets there with less work                            | Blender, or `scenario-image`                              |

A store app is possible with a web view around the page. When the store is the main target, start
with an engine.

## Reaching a browser from the other tools

- **Unreal:** Epic documents Pixel Streaming. The game runs on a remote machine with a graphics card
  and the browser receives video, so each session costs a machine. The HTML5 export was removed from
  the engine in 4.24.
- **Unity:** the Web platform works on iOS Safari 15 and later, and on Chrome 58 and later on
  Android. No threads from C#, and several megabytes before the first image. Use it when the game
  already exists in Unity: `scenario-unity-web`.
- **Godot:** web export runs on the Compatibility renderer, in WebGL 2. Projects in C# cannot be
  exported to the web. Use it when the game already exists in Godot:
  `scenario-godot-performance-export`.
- **Blender:** it exports a GLB, and three.js shows it.

## Working together

Most good three.js work uses a second tool. Say who does what before you start.

| Pair                             | Who does what                                                                                                                                                                                        |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Blender and three.js             | Blender models, unwraps, rigs, bakes light, and separates the parts that must open or turn, each with its pivot. The GLB goes to the page. `scenario-blender-export`, then `scenario-threejs-assets` |
| Scenario MCP and three.js        | Pictures, meshes, textures, skies and sound are generated. The page is code                                                                                                                          |
| An engine and three.js           | The game stays in the engine. The site, the character viewer and the playable teaser are three.js, from the same GLB files                                                                           |
| three.js and Blender, for a film | A blockout in the page settles cameras and rhythm in minutes. The final frames come from Blender when they need path-traced light                                                                    |

## When it is not clear

1. The user names a tool: use it. If the destination contradicts it, say so once, in one sentence,
   before the work.
2. The project already lives in an engine: stay there for the game itself. A page about the game,
   such as a character viewer, is still three.js.
3. The request names no tool and nobody answers. For something to open and try, use three.js. For a
   picture or a film, use Blender. For a game to sell, choose an engine, write down the platform you
   assume, and say why.
4. A prototype in three.js for a game that will move to an engine is a fair plan. The design, the
   numbers and the GLB files move. The code does not. To tune how a jump or a car feels, prototype
   in the engine that will ship.
5. A film of an exact product: Blender. A film where a likeness is enough: `scenario-video`. Many
   versions of a film that already exists: lay the changing text and prices over it, do not rebuild
   it.
6. A sculpt or a rig with no package named: Blender. A team that works in Maya, 3ds Max or ZBrush:
   their own package.

## Sources

Read on 2026-12-31. Sizes: measured in the tests of each skill family, on small scenes; a real
project weighs more.

- Epic, Pixel Streaming overview:
  https://dev.epicgames.com/documentation/unreal-engine/overview-of-pixel-streaming-in-unreal-engine
- The New Stack, on the end of the HTML5 export:
  https://thenewstack.io/a-new-tool-for-unreal-engine-developers-to-export-to-the-web/
- Unity 6.3 manual, browsers:
  https://docs.unity3d.com/6000.3/Documentation/Manual/webgl-browsercompatibility.html, limits:
  https://docs.unity3d.com/6000.3/Documentation/Manual/webgl-technical-overview.html
- Godot manual, web export:
  https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html
- Roblox, where experiences run: https://create.roblox.com/docs/platform

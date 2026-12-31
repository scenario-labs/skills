# The skeleton: what each file owns

[assets/skeleton/](../assets/skeleton/) is a complete small project, "The Wave Box": a wooden box
with a paper sea, a boat and a wheel that winds it up. Copy the folder, then:

```bash
npm install
npm run dev            # panel and hot reload
npm run build          # static site in dist/
npm run build:single   # one offline HTML in dist-single/
npm run build:embed    # a module for another site in dist-embed/
npm run build:webgpu   # the same site on WebGPURenderer
```

## Files

```
vite.config.js         one config, all deliveries. The words of --mode add up: webgpu, single, embed, panel
cameras.json           fixed views for every picture test
budget.json            limits for every measurement
src/
  main.js              the page: starts, hot reload, test hook
  embed.js             the component: show(element, changes, { signal })
  world.js             list of systems, what they share
  files.js             the manifest, made from the folder
  params.js            every number a person may turn
  state.js             what changes while it runs. Plain numbers, no three.js
  materials.js         one set for all systems
  shapes.js            helpers that several systems use
  ui.js                words and buttons, inside the host
  systems/*.js         one visible thing per file
  core/                never edited for a new scene
  dev/panel.js         absent from deliveries
```

| core file                                         | Owns                                                                                       | Never does                            |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------- |
| `stage.js`                                        | renderer, canvas, camera, controls, the only loop, the clock, size, pixel ratio            | know a mesh                           |
| `app.js`                                          | `mount()`: the one entry for the page, the component, React and the tests                  | draw                                  |
| `system.js`                                       | a root per system, order of updates, release                                               | know what a system shows              |
| `assets.js`                                       | loaders, decoders, files by name                                                           | place anything in the scene           |
| `renderer.webgl.js`, `renderer.webgpu.js`         | the only files that name a renderer class. An alias picks one, so the other is not shipped | anything else                         |
| `quality.js`                                      | the only place that decides what a weak machine gives up                                   | read by nothing but systems and stage |
| `dispose.js`, `input.js`, `address.js`, `math.js` | release, pointer to object, `?wind=2&light.key=20`, small functions                        |                                       |

## The contract of a system

```js
export function createCrank({ root, state, params, assets, materials, quality, scene }) {
  // fill root. Everything under it is released together, later, without a list to keep
  return {
    picks: { crank: { objects: wheel.children, hint: 'press: wind it up', press: () => wind(state) } },
    update({ angle }, dt) { wheel.rotation.x = angle; },
  };
}
```

- `update` reads the state and moves objects. It creates nothing, allocates nothing, and never
  decides.
- A system never imports another system. What two of them need goes in `state.js`, `materials.js` or
  `shapes.js`.
- A system that never moves returns nothing.
- `dispose()` is optional, for what is not in the scene: a render target, a listener, a sound.
- Only `state.js` writes the state. `advance(dt)` says whether anything still moves, and that answer
  is what lets the page stop drawing.
- `seek(t)` sets every value of the state, the slow ones too. One forgotten value, a curtain,
  changed 35% of the pixels of a test.
- Read `params` inside `update`. The panel, the address bar and the site around the page then need
  no wiring.

## Make it yours

1. Keep `core/`, `main.js`, `embed.js`, `vite.config.js`. Empty `systems/`, `assets/`,
   `materials.js`.
2. Write `params.js` and `state.js` first, then one system, then its picture test.
3. Put files in `assets/models`, `assets/textures`, `assets/env`. The manifest finds them. A name
   without a file stops the page, because three.js would only draw a darker picture.
4. Freeze new reference pictures ([take-apart.md](take-apart.md)) and rewrite the numbers of
   `budget.json`.

## TypeScript

`three` ships no types. They are a separate package, and its minor number is the three.js revision:

```bash
npm install -D typescript @types/three@0.188.0
```

- Update both together. The types of r187 refuse `GPUTimer`, which exists, and accept `GTAOPass`,
  which is gone.
- An error on a three.js name is information. Look for the name in `node_modules/three/src` before
  you write `any`.
- React Three Fiber takes its JSX elements from these types and does not install them. Without
  `strict`, everything becomes `any` and nothing says so.
- The skeleton is JavaScript and checks as it is with `"allowJs": true`,
  `"moduleResolution": "Bundler"` and `"types": ["vite/client"]`. Rename one file at a time, from
  `params.js` and `state.js` up. Imports keep their `.js` ending, and the build finds the `.ts`
  file.

## When it is too much, when it is not enough

- One picture, used for one day: a single HTML file with an import map and one exact version is
  enough.
- More than about 15 systems: group them by folder. The contract does not change.
- Several scenes: one `world.js` per scene, `app.open(nextWorld)` to go from one to the next. The
  stage and the camera stay.
- Physics or a fixed step: see `scenario-threejs-games`. The step belongs in `state.js`, never in a
  system.

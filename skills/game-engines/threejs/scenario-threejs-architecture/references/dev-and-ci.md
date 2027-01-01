# Conveniences while working, tests in the pipeline

## A panel that is not in the delivery

A query string hides the panel, it does not remove it: with `?panel`, the panel ships to every
visitor, 34 KB. A build constant removes it:

```js
// vite.config.js
define: { __PANEL__: JSON.stringify(command === 'serve' || has('panel')) },
// main.js
if (__PANEL__) panel = await (await import('./dev/panel.js')).createPanel(app); // panel?.dispose() when the page stops
```

`vite build` sees `if (false)` and drops the file with all it imports. For an art director who needs
the panel on a link, `vite build --mode panel` writes another folder, `dist-panel/`.

Prove it. Search the build for a word of the tool:

```bash
grep -rlE "lil-gui|profiler-" dist && echo "a tool is in the delivery"
node "$E/scripts/tj.mjs" offline dist-single/index.html --absent "lil-gui,profiler-" --out out/offline
```

What `dev/panel.js` gives:

- One slider for each number of `params.js`, one folder for each group. The view is left out: the
  stage reads it once, at the start. No wiring: systems read `params` in `update`.
- "copy values" copies the whole object to the clipboard, ready for `params.js`. A look tuned on
  screen and lost at the next page load is the usual accident.
- Add two or three named looks, and one key that swaps before and after: a change is judged on the
  same frame.
- WebGL: frames per second. WebGPU: the inspector of three.js, with the time of each pass on both
  processors.
- In r188, `inspector.show()` throws. Open it with its button, or
  `inspector.profiler.togglePanel()`. It weighs 190 KB.
- Frames per second say nothing under the limit of the screen. For a decision use `tj.mjs measure`,
  field `frame.sustainedMs`.

`?wind=2&light.key=20` sets the same values from the address. It is in the delivery on purpose:
tests and shared links use it.

- In `npm run dev`, an unknown name stops the page and says which one.
- In a build, an unknown name is ignored with a warning. Mail tools, ads and social sites add their
  own (`utm_source`, `fbclid`), and a visitor from a newsletter must still see the scene.
- So in a test of a build, read `console.warnings` of `capture`: a misspelled value is there, not in
  the errors.

## Checks that run without anybody

Put this in `check.sh`. Each line can stop the pipeline: 0 is good, 2 is a failed gate, 1 is a tool
that could not run. `measure` can also end with 3: only timings failed, on a busy machine. Run it
again before you change the page. With the budget file below, 3 does not happen.

```bash
set -e
node "$E/scripts/tj.mjs" lint src
npx vite build && npx vite build --mode single
node "$E/scripts/tj.mjs" capture dist/index.html --root . --cameras cameras.json --at 3 --out out/stills
node "$E/scripts/tj.mjs" measure dist/index.html --root . --profiles desktop,phone --budget budget.ci.json --cycles 5
node "$W/scripts/same_picture.mjs" check ref/software dist/index.html --root . --cameras cameras.json --at 3 --software --out out/same
node "$E/scripts/tj.mjs" offline dist-single/index.html --absent "lil-gui,profiler-" --out out/offline
```

### Pictures on a machine without a graphics card

`--software` makes Chrome draw on the processor. Slow, about 40 seconds for four stills of the Wave
Box, but exact: two runs gave the same picture, 0 levels of difference.

- Make the reference with the same flag, cameras and times:
  `same_picture.mjs freeze dist/index.html --root . --cameras cameras.json --at 3 --software --out ref/software`.
  Against pictures from a graphics card, 2.4% of the pixels differ, all on edges.
- Keep the reference in the repository, and make it again on purpose, in its own commit, when the
  look changes.
- This covers WebGL only. Compare WebGPU on a machine with a card before each release.

### Budgets that do not lie

| Judge in the pipeline                                                  | Judge by hand, on a quiet machine                    |
| ---------------------------------------------------------------------- | ---------------------------------------------------- |
| `drawCalls`, `triangles`, `transferMB`, `external: 0`, leaks, pictures | `sustainedMs`, `hitchMs`, everything in milliseconds |

`measure` marks a busy machine as "not judged" and does not pass. A build server that is always slow
is not marked, and its times fail. Leaving them out is not enough: `measure` has its own limits for
the first turn and for hidden objects. Give those three a value that never fails, in
`budget.ci.json`:

```json
{ "all": { "drawCalls": 160, "triangles": 380000, "transferMB": 1.6, "external": 0,
           "hitchMs": 60000, "turnExtraMs": 60000, "revealMs": 60000 } }
```

Set every other limit about 10% above today's value: a budget far above never triggers.

`textureMB` counts differently on the two renderers: the Wave Box reads 17 on WebGL and 56 on
WebGPU. One budget file for each.

### GitHub Actions `[verify]`

```yaml
jobs:
  scene:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22 }
      - run: npm ci && npm install --no-save playwright && npx playwright install --with-deps chrome
      - run: bash check.sh
        env: { E: tools/scenario-threejs-expert, W: tools/scenario-threejs-architecture }
      - uses: actions/upload-artifact@v4
        if: failure()
        with: { name: pictures, path: out }
```

Keep the two skill folders in `tools/`. The difference maps in the artifact show what changed: most
reviews end there.

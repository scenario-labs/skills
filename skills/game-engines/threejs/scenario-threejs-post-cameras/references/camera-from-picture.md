# A camera recovered from one picture

Use it to put 3D in a photo, to rebuild a place from a reference, or to prove that a rebuild has the
right perspective. For a machine or an object whose own sizes are unknown too, use `model.mjs fit`
in `scenario-threejs-modeling`: it solves both. Here the real sizes are known.

`scripts/solve_camera.mjs` runs in Node and in the browser, with no dependency.

## Steps

1. **Is the picture cropped?** Its center is then not the center of the lens. Look for the original
   first.
2. **Fix the axes.** Put 0, 0, 0 on a corner on the ground. y goes up. Know one real length: a door
   is 2.0 to 2.1 m, a brick course 75 mm, a table 0.74 m.
3. **Pick 8 to 12 points** whose real position you know. Spread them in depth and in height. Points
   on one wall only give a bad lens.
4. **Read each point in a crop enlarged ten times.** This matters more than the method: 24 cm of
   error at 11 m became 5 cm.
5. **Write `points.json`** and solve.
6. **Prove it.** Overlay a wireframe. Then check one object that was not used in the solve.

```json points.json
{ "width": 1920, "height": 1080,
  "points": [ { "world": [ 0, 0, 4 ], "px": [ 928.6, 799.4 ] }, { "world": [ 3, 0, 4 ], "px": [ 1285.9, 723.1 ] } ],
  "linesX": [ [ [ 928.6, 799.4 ], [ 1285.9, 723.1 ] ] ] }
```

`points`: 6 or more, world in meters, pixels from the top left. `linesX` and `linesZ` are optional:
edges parallel to the world axes, 2 or more of each, as long as possible. They help with a corner
view.

```bash
node "$W/scripts/solve_camera.mjs" points.json      # exit code 2: do not trust it
```

```js apply
export function applyCamera( camera, s, width, height ) {
	camera.position.fromArray( s.position ); camera.up.fromArray( s.up ); camera.lookAt( ...s.target );
	camera.fov = s.fov; camera.aspect = width / height;
	if ( s.viewOffset ) { const v = s.viewOffset; camera.setViewOffset( v.fullWidth, v.fullHeight, v.x, v.y, v.width, v.height ); }   // cropped picture
	camera.updateProjectionMatrix(); camera.updateMatrixWorld();
}
```

## How far to trust it

Against a hidden camera, points read by eye on the picture: lens within 0.2 degrees, position within
5 cm at 11 m. Then in trials with 10 points:

| Case                               | Position, share of the distance | Lens |
| ---------------------------------- | ------------------------------- | ---- |
| Points read within 0.3 px          | 0.25%                           | 0.3% |
| Points read within 1 px            | 0.9%, worst tenth 2.3%          | 0.8% |
| Cropped, center assumed            | **13%**                         | 11%  |
| Cropped, `"center": "solve"`, 1 px | 0.7%, worst tenth 1.5%          | 0.7% |
| Nearly frontal view, edges only    | 3.8%, worst tenth 9%            | poor |
| Long lens, 14 degrees tall         | 1.4%, worst tenth 3.9%          |      |

## When it fails

| Sign                                                              | Cause                                                                  | Do                                                                                                                                                                       |
| ----------------------------------------------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `missPx` above 0.1% of the picture width: 2 px on 1920, 4 on 4032 | Crop, lens distortion, or one wrong point. The message names the worst | Read that point again. Then try `"center": "solve"` with 8 points or more                                                                                                |
| Small `missPx`, but the test object is off                        | Too few points, or all on one plane                                    | Add points at another depth and height                                                                                                                                   |
| "the edges give no lens"                                          | The view is nearly frontal                                             | Use points                                                                                                                                                               |
| Straight lines are curved in the photo                            | Phone or action camera                                                 | This solver has no term for it. `model.mjs fit` with `lens`, in `scenario-threejs-modeling`, solves the distortion, and `model.mjs flatten` writes the corrected picture |
| Size is wrong everywhere by one factor                            | The real length you assumed                                            | Measure another object of known size                                                                                                                                     |

Every crop in the trials was caught: 80 of 80, with a miss near 7.7 px. A crop around the center of
the lens is harmless and gives no sign.

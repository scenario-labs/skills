# A film as data, and the visitor

Five shots, their player, the checks, then the visitor takes the camera and gives it back. Scripts:
`sequence.js`, `shots.js`, `framing.js`, `mirror.js`. Everything here ran on WebGPU and on the
fallback.

## Contents

- A shot
- The film
- The set
- The checks
- To the visitor and back

## A shot

| Field                                          | Meaning                                                                             |
| ---------------------------------------------- | ----------------------------------------------------------------------------------- |
| `name`, `why`                                  | What the shot says. A shot without a reason gets cut                                |
| `position`, `target`, `mm`, `focus`, `stop`    | Meters, millimeters on a 36 mm film, meters, f-number                               |
| `to: { position, target, mm, focus }`          | The end of the move. Omitted fields keep their value                                |
| `seconds`, `hold`, `ramp`, `arc`, `handheld`   | As in `createShot()`: [camera.md](camera.md)                                        |
| `subject: { at, height }`                      | For the 30-degree rule                                                              |
| `line: [ [ x, z ], [ x, z ] ]`                 | The direction of a walk or a gaze, to check the side of the camera                  |
| `frame: { points, win: ( aspect ) => window }` | A subject that must stay in a window: `fitShots()` moves the camera for each format |

## The film

The table reads as a story: a warm light in an empty town, nobody at the counter, the tea is ready,
what the owner sees, we leave.

| Shot    | Lens  | Height       | Move                          | Seconds |
| ------- | ----- | ------------ | ----------------------------- | ------- |
| square  | 30 mm | 0.55 m       | push in, 0.33 m/s             | 5       |
| counter | 40 mm | 1.25 m       | side track, 0.28 m/s          | 5       |
| pot     | 85 mm | 1.30 m       | still, focus comes to the pot | 4       |
| behind  | 28 mm | 1.6 m        | slow track, handheld          | 4.5     |
| leaving | 32 mm | 0.9 to 2.3 m | crane back, 0.75 m/s          | 6       |

Files beside this block: the four scripts, `chain_webgpu.js` from
[chain-webgpu.md](chain-webgpu.md), your set (here `set.js`, below), `look.js` from
[effects.md](effects.md), `thin.js` from [antialiasing.md](antialiasing.md).

```js film.js
// Five shots, then the visitor. One set, one table of numbers.
import * as THREE from 'three/webgpu';
import { createChain, createLut } from './chain_webgpu.js';
import { createSequence, createDirector, createOrbit, checkSequence, fitShots } from './sequence.js';
import { createHandheld } from './shots.js';
import { hull } from './framing.js';
import { createMirror, puddles } from './mirror.js';
import { neverThinner } from './thin.js';
import { look } from './look.js';
import { createSet } from './set.js';

const renderer = new THREE.WebGPURenderer( { antialias: false } );               // no antialias: the chain has its own
renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.25; renderer.shadowMap.enabled = true;
renderer.setPixelRatio( Math.min( devicePixelRatio, 2 ) ); renderer.setSize( innerWidth, innerHeight ); document.body.append( renderer.domElement ); await renderer.init();
const set = createSet( renderer ); neverThinner( set.cable, 0.006 );              // the wires in the sky: at least 1.6 pixels
const camera = new THREE.PerspectiveCamera( 40, innerWidth / innerHeight, 0.1, 120 ), stand = set.stand, pot = { at: [ 0.35, 1.12, 0.42 ], height: 0.26 };

export const shots = [
	{ name: 'square', why: 'one warm light in an empty town', position: [ 4.6, 0.55, 10.4 ], target: [ 0.6, 1.75, 0 ], mm: 30, focus: 10.5, stop: 2.8, to: { position: [ 4.0, 0.6, 9.2 ], focus: 9.4 }, seconds: 5, subject: stand },
	{ name: 'counter', why: 'it is open, and nobody sits there', position: [ - 3.3, 1.25, 4.1 ], target: [ - 0.1, 1.15, 0.5 ], mm: 40, focus: 4.6, stop: 2, to: { position: [ - 2.2, 1.25, 4.4 ], target: [ 0.1, 1.15, 0.5 ], focus: 4.4 }, seconds: 5, subject: stand },
	{ name: 'pot', why: 'the tea is ready', position: [ 1.35, 1.3, 1.95 ], target: [ 0.36, 1.12, 0.42 ], mm: 85, focus: 2.9, stop: 2, to: { focus: 1.83 }, seconds: 4, hold: [ 1, 1.2 ], subject: pot, frame: { points: hull( set.pot, Infinity ), win: ( a ) => a < 1 ? { l: - 0.62, r: 0.62, b: - 0.5, t: 0.3 } : { l: - 0.62, r: 0.3, b: - 0.5, t: 0.3 } } },
	{ name: 'behind', why: 'what the owner looks at all night', position: [ - 0.75, 1.62, - 0.85 ], target: [ 1.3, 0.88, 3.4 ], mm: 28, focus: 1.8, stop: 2.8, to: { position: [ - 0.45, 1.6, - 0.85 ] }, seconds: 4.5, subject: pot, handheld: createHandheld( { amount: 0.3 } ) },
	{ name: 'leaving', why: 'the light stays on', position: [ - 1.6, 0.9, 5.4 ], target: [ 0.2, 1.3, 0 ], mm: 32, focus: 5.4, stop: 4, to: { position: [ - 3.4, 2.3, 8.2 ], target: [ 0.3, 1.5, 0 ], focus: 8.6 }, seconds: 6, hold: [ 0.4, 0.8 ], subject: stand },
];
export const faults = checkSequence( shots, camera.aspect ); if ( faults.length ) console.warn( faults.join( '\n' ) );

const dof = { focus: 9, stop: 2.8, max: 14 }, mirror = createMirror( set.floor, { wet: puddles() } );
const chain = createChain( renderer, set.scene, camera, { dof, mirrors: [ mirror ], lut: createLut( look ), motion: { shutter: 180, fps: 24, samples: 16, max: 0.05 } } );
const seat = new THREE.PerspectiveCamera(), dom = renderer.domElement; dom.style.touchAction = 'none';
const visitor = createOrbit( seat, dom, { center: [ 0, 1.2, 0.2 ], distance: [ 3.4, 9 ], polar: [ 0.95, 1.5 ], azimuth: [ - 1.2, 1.2 ] } );
export const director = createDirector( { camera, chain, dof, dom, seat, visitor, solids: set.solids, sequence: createSequence( fitShots( shots, camera.aspect ) ), mm: 32, idle: 12 } );
director.update( 0 ); await chain.compile(); chain.render( 0, 0 );                 // the mirror and the effects compile here, not on the first frame of the film

const timer = new THREE.Timer(); timer.connect( document );
export const frame = ( dt, t ) => { director.update( dt ); chain.render( dt, t ); };
renderer.setAnimationLoop( () => { timer.update(); frame( Math.min( timer.getDelta(), 0.1 ), timer.getElapsed() ); } );
addEventListener( 'resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize( innerWidth, innerHeight ); director.sequence = createSequence( fitShots( shots, camera.aspect ) ); } );
export { renderer, set, camera, chain, seat, visitor, mirror };
```

- `director.update( dt )` places the camera, sets the focus and the f-number, and calls
  `chain.cut()` on the first frame of each shot. For a film without a visitor:
  `const f = sequence.play( camera, t ); if ( f.cut ) chain.cut();`.
- After a resize, the framed shots are solved again for the new shape, by the last line of the
  block.
- The mean speed of a move is its length divided by the seconds without the two holds.

## The set

```js set.js
// set.js: a tea stand on a wet square at night. Meters, y up. The counter faces +z. createSet( renderer ) after renderer.init().
import * as THREE from 'three/webgpu';
import { TeapotGeometry } from 'three/addons/geometries/TeapotGeometry.js';

export function createSet( renderer ) {
	const scene = new THREE.Scene(), solids = [], night = new THREE.Color( 0x101a2e ); scene.background = night; scene.fog = new THREE.Fog( night, 12, 60 );
	const M = ( color, roughness = 0.8, more = {} ) => new THREE.MeshStandardNodeMaterial( { color, roughness, ...more } ), lamp = ( color, level ) => M( 0x000000, 1, { emissive: color, emissiveIntensity: level } );
	const put = ( geometry, material, x, y, z, solid ) => { const m = new THREE.Mesh( geometry, material ); m.position.set( x, y, z ); m.castShadow = m.receiveShadow = true; scene.add( m ); if ( solid ) solids.push( m ); return m; }, box = ( w, h, d ) => new THREE.BoxGeometry( w, h, d );
	const teal = M( 0x2f7d76, 0.5 ), wood = M( 0x7a4a26, 0.6 ), dark = M( 0x1a1d22, 0.6 ), cream = M( 0xd9c7a0, 0.8 ), cable = M( 0xb8c2d4, 0.5 );
	// the stand: counter, back wall, posts, roof, striped awning
	put( box( 3.2, 0.95, 0.7 ), teal, 0, 0.475, 0.3, true ); put( box( 3.4, 0.06, 0.86 ), wood, 0, 0.98, 0.32 ); put( box( 3.2, 2.6, 0.08 ), teal, 0, 1.3, - 1.3, true ); put( box( 0.08, 2.6, 1.3 ), teal, - 1.56, 1.3, - 0.65, true );
	for ( const x of [ - 1.55, 1.55 ] ) put( box( 0.09, 2.6, 0.09 ), wood, x, 1.3, 0.6 ); put( box( 3.6, 0.1, 2.3 ), dark, 0, 2.65, - 0.25 );
	for ( let i = 0; i < 12; i ++ ) { const a = put( box( 0.3, 0.02, 0.95 ), i % 2 ? cream : M( 0xa8321f, 0.8 ), - 1.65 + i * 0.3, 2.45, 1.3 ); a.rotation.x = 0.42; }
	for ( let i = 0; i < 14; i ++ ) put( new THREE.CylinderGeometry( 0.07, 0.07, 0.2, 20 ), M( [ 0xb8862b, 0x2f6b4a, 0x9c3b2a, 0xc9b68c ][ i % 4 ], 0.3 ), - 1.25 + i % 7 * 0.4, i < 7 ? 1.48 : 2.0, - 1.12 ); for ( const y of [ 1.36, 1.88 ] ) put( box( 3, 0.03, 0.26 ), wood, 0, y, - 1.13 );
	const pot = put( new TeapotGeometry( 0.13, 12 ), M( 0xd07a45, 0.22, { metalness: 1 } ), 0.35, 1.14, 0.42 ); pot.rotation.y = - 0.5;
	for ( const x of [ - 0.1, 0.85, 1.05 ] ) put( new THREE.CylinderGeometry( 0.045, 0.032, 0.075, 24 ), cream, x, 1.048, 0.5 );
	for ( const x of [ - 0.9, 0.2, 1.1 ] ) { put( new THREE.CylinderGeometry( 0.17, 0.17, 0.05, 28 ), wood, x, 0.66, 1.25 ); put( new THREE.CylinderGeometry( 0.025, 0.13, 0.64, 12 ), dark, x, 0.32, 1.25 ); }
	put( box( 2.8, 0.03, 0.05 ), lamp( 0xffb469, 9 ), 0, 2.55, 0.62 ).castShadow = false; put( new THREE.TorusGeometry( 0.27, 0.022, 12, 64 ), lamp( 0xff4a26, 7 ), - 1.05, 3.05, 0.86 ).castShadow = false;
	// a lamp post, a string of lanterns, two thin wires across the sky
	put( new THREE.CylinderGeometry( 0.045, 0.07, 4.2, 14 ), dark, 4.3, 2.1, 2.2, true ); put( new THREE.SphereGeometry( 0.17, 24, 16 ), lamp( 0xffd9a0, 10 ), 4.3, 4.3, 2.2 ).castShadow = false;
	const wire = ( a, b, sag, r ) => { const A = new THREE.Vector3( ...a ), B = new THREE.Vector3( ...b ), at = ( k ) => A.clone().lerp( B, k ).add( new THREE.Vector3( 0, - sag * 4 * k * ( 1 - k ), 0 ) ); put( new THREE.TubeGeometry( new THREE.CatmullRomCurve3( Array.from( { length: 17 }, ( _, i ) => at( i / 16 ) ) ), 64, r, 6 ), cable, 0, 0, 0 ); return at; };
	const string = wire( [ 1.7, 2.7, 0.85 ], [ 4.3, 4.1, 2.2 ], 0.45, 0.006 ); for ( let i = 1; i < 7; i ++ ) { const p = string( i / 7 ); put( new THREE.SphereGeometry( 0.085, 20, 14 ), lamp( i % 2 ? 0xff6a2e : 0xffb050, 6 ), p.x, p.y - 0.12, p.z ).castShadow = false; }
	wire( [ 4.3, 4.0, 2.2 ], [ - 9, 6.4, - 11 ], 0.6, 0.006 ); wire( [ 4.3, 4.15, 2.2 ], [ 13, 6.2, - 8 ], 0.6, 0.006 );
	// houses around the square, some windows lit
	const lit = [], random = ( i ) => ( Math.sin( i * 127.1 ) * 43758.5453 % 1 + 1 ) % 1; let n = 0;
	for ( const [ x, z, turn ] of [ ...[ - 12.5, - 7.5, - 2.5, 2.5, 7.5, 12.5 ].map( ( x ) => [ x, - 13, 0 ] ), ...[ - 12.5, - 7.5, - 2.5, 2.5, 7.5, 12.5 ].map( ( x ) => [ x, 17, Math.PI ] ), ...[ - 8, - 3, 2, 7, 12 ].flatMap( ( z ) => [ [ - 16, z, Math.PI / 2 ], [ 16, z, - Math.PI / 2 ] ] ) ] ) { const h = 7 + random( ++ n ) * 4, g = put( box( 4.96, h, 4 ), M( [ 0x3a3d48, 0x4a3f3c, 0x343f45 ][ n % 3 ], 0.95 ), x, h / 2, z, true ); g.rotation.y = turn; g.updateMatrixWorld();
		for ( let i = - 1; i < 2; i ++ ) for ( let y = 1.6; y < h - 1.2; y += 2.2 ) if ( random( n * 31 + i * 7 + y * 13 ) > 0.5 ) lit.push( g.matrixWorld.clone().multiply( new THREE.Matrix4().makeTranslation( i * 1.5, y - h / 2, 2.01 ) ) ); }
	const windows = new THREE.InstancedMesh( new THREE.PlaneGeometry( 0.8, 1.25 ), lamp( 0xffa860, 0.55 ), lit.length ); lit.forEach( ( m, i ) => windows.setMatrixAt( i, m ) ); scene.add( windows );
	// light: the moon, the tube of the stand, the string
	const moon = new THREE.DirectionalLight( 0x9db8e8, 0.9 ); moon.position.set( - 9, 14, 8 ); moon.castShadow = true; moon.shadow.mapSize.set( 2048, 2048 ); Object.assign( moon.shadow.camera, { left: - 9, right: 9, top: 9, bottom: - 9, far: 40 } ); moon.shadow.normalBias = 0.03;
	const tube = new THREE.SpotLight( 0xffb469, 60, 9, 1.25, 0.6 ); tube.position.set( 0, 2.5, 0.55 ); tube.target.position.set( 0, 0, 0.75 ); tube.castShadow = true; tube.shadow.mapSize.set( 1024, 1024 ); tube.shadow.normalBias = 0.004; tube.shadow.bias = - 0.0004;
	const inside = new THREE.PointLight( 0xffb469, 5, 5 ); inside.position.set( 0, 2.2, - 0.3 ); const post = new THREE.PointLight( 0xffd9a0, 26, 12 ); post.position.set( 4.3, 4.0, 2.4 ); scene.add( moon, tube, tube.target, inside, post, new THREE.HemisphereLight( 0x5a78b0, 0x2a2018, 0.8 ) );
	const floor = put( new THREE.PlaneGeometry( 60, 60 ), M( 0x2c2e33, 0.9 ), 0, 0, 0 ); floor.rotation.x = - Math.PI / 2; floor.castShadow = false;
	scene.environment = new THREE.PMREMGenerator( renderer ).fromScene( scene, 0.02, 0.1, 80, { position: new THREE.Vector3( 0.4, 1.4, 1.6 ) } ).texture; scene.environmentIntensity = 0.7;
	return { scene, solids, floor, pot, string, cable, stand: { at: [ 0, 1.3, 0.2 ], height: 2.9 } };
}
```

## The checks

```js checks
import { checkSequence, checkFrames } from './sequence.js';
export const read = ( shots ) => [ ...checkSequence( shots, 16 / 9 ), ...checkFrames( shots, [ 9 / 16, 16 / 9, 21 / 9 ] ) ];   // sentences. An empty list: the film holds
```

- `checkSequence()` checks the list and the loop back to the first shot: side of the line, 30
  degrees or 1.6 times the size, speed of a pan, rest at both ends.
- `checkFrames()` plays each framed shot in each format, every 0.1 s.
- See them fail once. Move the second shot beside the first (`position: [ 3.4, 0.7, 8.4 ]`): "square
  to counter: 1 degrees and x1.18 in size, it reads as a jump: turn 30 or change the size by 1.6".
  Let the aim of the pot start at `[ 1, 1.12, 0.42 ]`: "pot, 1.78: the subject is cut at 0.0 s".
- A separate command proves that a cut leaves no trace in the picture: [proof.md](proof.md).

## To the visitor and back

`createDirector()` keeps two cameras. The controls drive `seat`, which nobody sees. At the handover,
the gap between the two starts at its full size and shrinks to zero. It also starts with the speed
of the film. So the visitor's first frame is the next frame of the film.

| Moment                                           | Largest step between two frames       | Change of step                    |
| ------------------------------------------------ | ------------------------------------- | --------------------------------- |
| The film, crane at full speed                    | 18.6 mm, 0.06 degrees                 | 0 mm                              |
| The visitor touches the picture during that move | 17.4 mm on the first frame, then less | 2.2 mm. A hard stop would be 18.6 |
| Taken over in a still close-up, 85 to 32 mm      | 4.3 mm, 1.3 mm of lens                | 0.7 mm                            |
| Left alone for 12 s, back to the same shot       | 25 mm, the pace of 1.5 m/s            | 1.8 mm                            |

- **A slide never passes through a wall.** Pass `solids`. In the shot from behind the counter, the
  visitor's seat is outside: the director cuts instead, and calls `chain.cut()`.
- **Back to the film:** near the start of the interrupted shot, the camera slides there and the shot
  starts again. Farther than `near` (4 m), or with something in between, it cuts to the next shot.
- The same touch that stops the film also turns the view.
- When the page drops the film, or builds it again: `director.dispose(); visitor.dispose();`.
  Without it, the old listeners go on.
- `idle: 0` keeps the visitor's camera for good. `director.take()` and `director.giveBack()` are for
  a button.
- For the visitor, the lens stops down to f/11, because visitors choose what they look at. Pass
  `dof`, the object given to `createChain()`.
- Orbit limits come from the framing: `orbitFrame()` in [camera.md](camera.md) gives the center, the
  distance and the angles.

On foot, with a drag to look around and the arrow keys or WASD:

```js walk
import * as THREE from 'three';
import { createDirector, createSequence, createWalk } from './sequence.js';
export function filmThenWalk( { camera, chain, dof, dom, shots, solids } ) {
	const seat = new THREE.PerspectiveCamera(), visitor = createWalk( seat, dom, { solids, eye: 1.6, speed: 1.4 } ); dom.style.touchAction = 'none';
	return createDirector( { camera, chain, dof, dom, seat, visitor, solids, sequence: createSequence( shots ), mm: 28, idle: 20 } );   // every frame: director.update( dt ), then chain.render( dt, t )
}
```

The visitor slides along walls, and the eye height rises or falls to 1.6 m in about a second.
Stairs, gravity and touch sticks belong to `scenario-threejs-games`.

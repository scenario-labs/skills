# From the page to a file

## Choose the export route

| Situation                                                 | Route                                                                                               |
| --------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| A finished film, any length                               | Frame by frame: `film.mjs render`, then `join`                                                      |
| A visitor or a client presses "Download" on the page      | Encoding in the browser, last section                                                               |
| A person plays or steers, and the take cannot be repeated | Real-time capture. Record the inputs with their times too, then render the same take frame by frame |
| HTML or CSS is part of the picture                        | Page screenshots, two animation frames after `seek()`. Or draw the text in the scene                |

## Render, join, check

`$F` is this skill's `scripts/film.mjs`. It needs ffmpeg, ffprobe, and `scenario-threejs-expert`
beside this skill. Set `TJ_PLAYWRIGHT` to the folder that has Playwright.

```bash
node $F stills film/index.html --per-shot 2                             # one sheet, low resolution, one moment: look first
node $F same   film/index.html                                          # the same frame whatever the order
node $F text   film/index.html --sizes 1920x1080,1080x1920              # margins, reading time, contrast, hero covered
node $F render film/index.html --out out/wide --size 960x540 --samples 3 --crf 18    # the draft: judge rhythm
node $F render film/index.html --out out/w --size 1920x1080 --samples film           # again until "done": true
node $F render film/index.html --out out/t --size 1080x1920 --samples film
node $F join out/w --to out/film_16x9.mp4 --sound out/mix.wav
node $F join out/t --to out/film_9x16.mp4 --sound out/mix.wav
node $F check out/film_16x9.mp4 out/film_9x16.mp4 --film out/w/film.json --fx out/fx.wav
node $F deliver out/film_16x9.mp4 --to out/film_16x9_web.mp4
```

- `render` works in pieces of 60 frames at most, cut at the shots. It stops after `--budget`
  seconds, in the middle of a piece when the page is slow, and resumes at the next call.
  `framesLeft` goes down each time.
- One folder holds one look. Another size, `--samples`, `--params` or `--backend` needs another
  `--out`.
- `--redo plunge` renders one shot again. Pieces from different versions of the page are reported.
- A page error stops the render. A missing texture would otherwise give a clean file with a wrong
  picture.
- `join` copies the picture without a second encode. A new mix takes one second.

## How fast each route is

Milliseconds per picture at 1920 x 1080, best of five, all routes in one run on a fast desktop card.
The first line is the drawing alone. The other lines each include one drawing of 1 moment. Compare
the lines, not the absolute values.

| Route                                                                  | ms        |
| ---------------------------------------------------------------------- | --------- |
| Drawing only, 1 moment, 8 moments, 24 moments                          | 6, 39, 78 |
| `readPixels`, four workers, each sending a `Blob` (what `render` does) | 11        |
| `readPixels`, `fetch` of a `Blob` from the page                        | 18        |
| `canvas.toBlob` as PNG, then `fetch`                                   | 89        |
| Screenshot of the page                                                 | 393       |
| `readPixels`, `fetch` of the typed array itself                        | 467       |

A typed array given to `fetch` is copied through another process. Wrap it: `new Blob( [ pixels ] )`.

**The Blob route dies after about 2.1 GB**, near frame 250 at 1080p, with `Failed to fetch`. Chrome
keeps the Blobs of a live worker. End each worker after 40 frames, and all of them at the end of
each piece.

With `WebGPURenderer`, a copy through a 2D canvas and `readRenderTargetPixelsAsync()` give the same
picture on every call: 11 and 7 ms with 8 moments. The second returns the top row first on WebGPU
and the bottom row first on the fallback.

Read the canvas in the same task that drew it. After the task its content may be gone, and the file
is black.

## The encoder

```bash
ffmpeg -f rawvideo -pix_fmt rgba -s 1920x1080 -framerate 30 -i - \
  -vf "vflip,scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709" \
  -c:v libx264 -crf 14 -preset medium -movflags +faststart silent.mp4
```

- `vflip` only for `readPixels`, which starts at the bottom row.
- **The transfer label is sRGB**, because the pixels of a canvas are sRGB. Worst error of eight flat
  patches, in Chrome and in a desktop viewer: sRGB label 1 and 1. A `bt709` transfer label, or
  matrix and range without a transfer, 12 and 1. No label at all, 26 and 15.
- **Put the labels in `setparams`.** With raw input, ffmpeg 8 ignored `-color_trc` and
  `-color_primaries` on the output, and `ffprobe` said `unknown`.
- `yuv420p`, even width and height, `+faststart`, AAC at 48 kHz: this file opens in browsers, phones
  and editors.
- Write to the pipe in frame order, and wait for `drain` before `stdin.end()`. Closing while the
  last frame drains hung the next piece.

Grain decides the size of the file. The 36 s test film at 1080p30:

| Encode                             | Size   | Grain                  |
| ---------------------------------- | ------ | ---------------------- |
| Master, `-crf 14`                  | 278 MB | Kept                   |
| `-crf 17 -preset slow`             | 145 MB | Kept                   |
| `-crf 20 -preset slow` (`deliver`) | 29 MB  | Mostly gone, no bands  |
| `-crf 23 -preset slow`             | 12 MB  | Gone, soft in the dark |

Upload the master or the CRF 17 file to a platform, because it encodes again. Embed the CRF 20 file
on a page.

## A film with a transparent background

Words, prices and logos that go over another film. H.264 drops the alpha without a message.
`--alpha` adds `alpha=1` to the page address and writes ProRes 4444, which editors open. The page
then needs three changes:

```js
const CLEAR = new URLSearchParams( location.search ).has( 'alpha' );
const canvas = document.querySelector( 'canvas' ), renderer = new THREE.WebGLRenderer( { canvas, antialias: false, alpha: true, premultipliedAlpha: false } );
if ( CLEAR ) { set.scene.background = null; renderer.setClearColor( 0, 0 ); }       // after createSet(). Hide the floor too
```

```glsl
void main(){                                                       // the last shader, without grain
	vec4 s = texture2D( map, vUv ), a = texture2D( title, vUv ) * on; // both premultiplied
	gl_FragColor = vec4( s.rgb / max( s.a, .0001 ), 1. );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	float all = a.a + s.a * ( 1. - a.a );
	gl_FragColor = vec4( ( gl_FragColor.rgb * s.a * ( 1. - a.a ) + a.rgb ) / max( all, .0001 ), all ); // straight alpha, as the file wants it
}
```

With `WebGPURenderer`: no background, `setClearColor( 0, 0 )` and
`createShutterGPU( THREE, TSL, renderer, W, H, { alpha: true } )`. Its last pass divides and
multiplies by alpha itself.

```bash
node $F render film/index.html --out out/a --size 1920x1080 --samples film --alpha
node $F join out/a --to out/titles.mov && node $F check out/titles.mov --film out/a/film.json
ffmpeg -i result.mp4 -i out/titles.mov -filter_complex "[0:v][1:v]overlay=format=yuv420:alpha=straight" -c:v libx264 -crf 14 -c:a copy -movflags +faststart final.mp4
node $F deliver out/titles.mov --to out/titles.webm                # VP9 with alpha, for a page in Chrome
```

Both films need the same size and rate. Keep a shadow on a hidden floor with `ShadowMaterial`.

## Encoding in the browser

mediabunny (MPL-2.0) wraps WebCodecs and writes the MP4. It labels the transfer sRGB by itself. This
ran on `WebGLRenderer`, on WebGPU and on the fallback, with every frame present.

```js
import { Output, Mp4OutputFormat, BufferTarget, CanvasSource } from 'mediabunny';
export async function exportFilm( FILM, { from = 0, to = FILM.frames, bitrate = 16e6, samples = 8, progress = () => {} } = {} ) {
	const output = new Output( { format: new Mp4OutputFormat( { fastStart: 'in-memory' } ), target: new BufferTarget() } );
	const video = new CanvasSource( FILM.canvas, { codec: 'avc', bitrate, keyFrameInterval: 2 } );
	output.addVideoTrack( video, { frameRate: FILM.fps } );
	await output.start();
	for ( let i = from; i < to; i ++ ) {
		await FILM.seek( i / FILM.fps, { samples } );
		await video.add( ( i - from ) / FILM.fps, 1 / FILM.fps );      // waits when the encoder is behind
		progress( ( i - from + 1 ) / ( to - from ) );
	}
	await output.finalize();
	return new Blob( [ output.target.buffer ], { type: 'video/mp4' } );
}
```

Check support first with `canEncodeVideo( 'avc', { width, height, bitrate } )`. It says no to an odd
width or height. Keep the canvas in the same document as the code. A long film needs a streaming
target instead of `BufferTarget`.

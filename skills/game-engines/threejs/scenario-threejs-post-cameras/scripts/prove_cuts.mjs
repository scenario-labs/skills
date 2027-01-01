#!/usr/bin/env node
// prove_cuts.mjs: two proofs on your own page. A cut leaves no trace of the shot before it. A thin line stays calm in a slow move.
//   node prove_cuts.mjs page.html [--size 1280x720] [--backend webgl] [--root DIR] [--param k=v] [--out cuts]
// The page calls exposeFilm() of references/proof.md. Each test runs three times: as you ship it, against a reference, and once broken on purpose. If the broken run passes too, the test is blind and says so.
// Exit code 0: both hold. 2: a limit is broken or a test is blind. Uses the toolkit of scenario-threejs-expert (TJ_LIB=/path/tj_lib.mjs if it is elsewhere).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname( fileURLToPath( import.meta.url ) ), L = await import( pathToFileURL( process.env.TJ_LIB || path.join( here, '../../scenario-threejs-expert/scripts/tj_lib.mjs' ) ).href );
const args = process.argv.slice( 2 ), what = args.find( ( a, i ) => ! a.startsWith( '--' ) && ! ( args[ i - 1 ] || '' ).startsWith( '--' ) ), opt = ( k, d ) => { const i = args.indexOf( '--' + k ); return i < 0 ? d : args[ i + 1 ]; }, params = {}; args.forEach( ( a, i ) => { if ( a === '--param' ) { const [ k, ...v ] = args[ i + 1 ].split( '=' ); params[ k ] = v.join( '=' ); } } );
if ( ! what ) { console.error( 'usage: node prove_cuts.mjs page.html [--size 1280x720] [--backend webgl] [--out cuts]' ); process.exit( 1 ); }
const LIMITS = { trace: 0.002, blind: 0.01, line: 0.1 };                        // share of pixels that differ by more than 6 levels of 255, the least the broken run must show, wobble of the line
const [ width, height ] = opt( 'size', '1280x720' ).split( 'x' ).map( Number ), out = path.resolve( opt( 'out', 'cuts' ) ), bad = [], sheet = []; fs.mkdirSync( out, { recursive: true } );
const t = await L.target( what, { root: opt( 'root' ) } ), b = await L.browser(), pg = await L.openPage( b, t.url, { size: { width, height }, dpr: 1, backend: opt( 'backend', 'auto' ), params } ), page = pg.page, pc = ( v ) => ( v * 100 ).toFixed( 2 ) + '%';
const quit = async ( code ) => { await b.close(); t.close?.(); process.exit( code ); };
await page.waitForFunction( 'window.__TJ_FILM', null, { timeout: 90000 } ).catch( async () => { console.error( 'the page has no window.__TJ_FILM: call exposeFilm()', pg.log.errors.slice( 0, 3 ) ); await quit( 1 ); } );
const info = await page.evaluate( () => ( { renderer: __TJ_FILM.renderer, cuts: __TJ_FILM.cuts || [], thin: __TJ_FILM.thin || [] } ) ); console.log( 'renderer:', info.renderer );
if ( ! info.cuts.length && ! info.thin.length ) { console.error( 'window.__TJ_FILM lists no cuts and no thin lines: nothing to prove. Give exposeFilm() cuts, thin, or both' ); await quit( 1 ); }
const shot = async ( name, label ) => { const file = path.join( out, name + '.png' ); await page.screenshot( { path: file } ); sheet.push( { file, label } ); return file; };
for ( const c of info.cuts ) {
	const n = 'cut_' + String( c ).replace( '.', '_' ); await page.evaluate( ( c ) => __TJ_FILM.cold( c ), c ); const cold = await shot( n + '_cold', `${ c } s: cold start` );
	await page.evaluate( ( c ) => __TJ_FILM.play( c, true ), c ); const played = await shot( n + '_played', `${ c } s: first frame after the played cut` ); await page.evaluate( ( c ) => __TJ_FILM.play( c, false ), c ); const broken = await shot( n + '_broken', `${ c } s: the same without cut()` );
	const good = ( await L.difference( b, cold, played, 6 ) ).changedShare, wrong = ( await L.difference( b, cold, broken, 6 ) ).changedShare; console.log( `cut at ${ c } s: played against cold start ${ pc( good ) } of the pixels differ, without cut() ${ pc( wrong ) }` );
	if ( good > LIMITS.trace ) bad.push( `cut at ${ c } s: ${ pc( good ) } of the pixels keep a trace of the shot before` ); if ( wrong < LIMITS.blind ) bad.push( `cut at ${ c } s: the broken run shows only ${ pc( wrong ) }, so this cut proves nothing. Is there a temporal pass, and does play( c, false ) really leave cut() out?` );
}
// A line crosses the box from left to right (or from top to bottom with across: 'x'). Its light, summed across the line, must stay the same in every frame and in every column, wherever the line stands.
const wobble = ( i, aa ) => page.evaluate( async ( [ i, aa ] ) => {
	const { at, box: [ X, Y, W, H ], frames = 40, across = 'y' } = __TJ_FILM.thin[ i ], sums = []; let mean = 0, count = 0;
	await __TJ_FILM.drift( at, frames, aa, ( data, w ) => { const row = [], n = across === 'y' ? W : H, m = across === 'y' ? H : W; for ( let a = 0; a < n; a ++ ) { const v = []; for ( let c = 0; c < m; c ++ ) { const k = ( ( across === 'y' ? Y + c : Y + a ) * w + ( across === 'y' ? X + a : X + c ) ) * 4; v.push( 0.2126 * data[ k ] + 0.7152 * data[ k + 1 ] + 0.0722 * data[ k + 2 ] ); } const e = ( v[ 0 ] + v[ 1 ] + v[ m - 1 ] + v[ m - 2 ] ) / 4; let s = 0; v.forEach( ( x, c ) => { s += x - e; } ); row.push( s ); } sums.push( row ); } );
	let varied = 0; const n = sums[ 0 ].length; for ( let a = 0; a < n; a ++ ) { const c = sums.map( ( r ) => r[ a ] ), u = c.reduce( ( x, y ) => x + y, 0 ) / c.length; let s = 0; for ( let f = 1; f < c.length; f ++ ) s += Math.abs( c[ f ] - c[ f - 1 ] ); varied += s / ( c.length - 1 ); mean += u; count ++; } return { wobble: varied / Math.max( 1e-6, Math.abs( mean ) ), contrast: Math.abs( mean / count ) };
}, [ i, aa ] );
for ( const [ i, l ] of info.thin.entries() ) {
	const a = await wobble( i, true ); await shot( `line_${ i }`, `line ${ i }, at ${ l.at } s` ); const z = await wobble( i, false ); await shot( `line_${ i }_broken`, `line ${ i }, no antialiasing` ); console.log( `line ${ i } at ${ l.at } s: its light changes by ${ pc( a.wobble ) } from frame to frame, without antialiasing ${ pc( z.wobble ) }, contrast ${ a.contrast.toFixed( 0 ) }` );
	if ( a.contrast < 4 ) bad.push( `line ${ i }: no line found in the box ${ l.box }` ); else { if ( a.wobble > LIMITS.line ) bad.push( `line ${ i }: ${ pc( a.wobble ) }, it shimmers` ); if ( z.wobble < 1.5 * a.wobble ) bad.push( `line ${ i }: it is just as calm without antialiasing. Choose a thinner line or a slower move` ); }
}
await L.sheet( b, path.join( out, 'cuts.png' ), sheet, { cols: 3, tile: 520 } ); fs.writeFileSync( path.join( out, 'cuts.json' ), JSON.stringify( { page: what, ...info, limits: LIMITS, failed: bad, errors: pg.log.errors }, null, 1 ) );
console.log( bad.length ? 'FAILED\n  ' + bad.join( '\n  ' ) : 'both hold', '\n' + path.join( out, 'cuts.png' ) ); if ( pg.log.errors.length ) console.log( 'page errors', pg.log.errors.slice( 0, 3 ) ); await quit( bad.length || pg.log.errors.length ? 2 : 0 );

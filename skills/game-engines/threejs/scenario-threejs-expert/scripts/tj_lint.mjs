// tj_lint.mjs: finds three.js API that is gone, renamed or silently ignored in r188. Text only, no browser.
// "silent" rows are the ones worth the most: nothing throws, the picture is just wrong.
import fs from 'node:fs';
import path from 'node:path';

const W = (s) => new RegExp(`\\b(?:${s})\\b`);
export const RULES = [
  // [id, severity, pattern, effect on r188, fix]
  ['encoding', 'error', W('outputEncoding|sRGBEncoding|LinearEncoding|gammaOutput|gammaFactor'), 'silent: ignored, colors wrong', 'renderer.outputColorSpace; texture.colorSpace = THREE.SRGBColorSpace'],
  ['output-fragment', 'error', /#include\s*<output_fragment>/, 'silent: the patch never applies', '#include <opaque_fragment>, or a node material'],
  ['cube-uv', 'error', W('CubeUVReflectionMapping|CubeUVRefractionMapping|textureCubeUV'), 'silent or shader error: the environment is a cube render target now', 'test scene.environment itself; pmremTexture() in TSL'],
  ['ibl-irradiance', 'error', W('iblIrradiance'), 'shader error', 'irradiance (the environment is part of it now): retune'],
  ['removed-passes', 'error', /addons\/postprocessing\/(?:GTAOPass|SAOPass|SSAOPass|SSRPass|TAARenderPass|SavePass)|jsm\/postprocessing\/(?:GTAOPass|SAOPass|SSAOPass|SSRPass|TAARenderPass|SavePass)/, 'module missing', 'WebGPURenderer nodes (GTAONode, SSRNode, TRAANode); on WebGLRenderer a baked aoMap, or the n8ao package with postprocessing 6.39.7 or later'],
  ['pcf-soft', 'warn', W('PCFSoftShadowMap'), 'warning, becomes PCFShadowMap', 'PCFShadowMap with light.shadow.radius, or VSMShadowMap'],
  ['clock', 'warn', /\bTHREE\.Clock\b|\bnew Clock\(/, 'deprecated', 'THREE.Timer with timer.update() once per frame'],
  ['timestamps', 'error', W('resolveTimestampsAsync'), 'gone: nothing is measured', 'GPUTimer from three/webgpu: begin(), then await end() while frames keep running'],
  ['render-async', 'warn', W('renderAsync'), 'deprecated', 'await renderer.init() once, then render()'],
  ['legacy-lights', 'error', W('physicallyCorrectLights|useLegacyLights'), 'silent: ignored', 'remove it and set intensities in physical units'],
  ['buffer-geometry-names', 'error', W('(?:Box|Sphere|Plane|Cylinder|Cone|Torus|Circle|Ring|Tube|Extrude|Shape|Lathe)BufferGeometry'), 'undefined: throws', 'the same name without Buffer'],
  ['examples-js', 'error', /three\/examples\/js\//, 'folder gone', "import from 'three/addons/...'"],
  ['removed-addons', 'error', /addons\/(?:objects\/(?:Refractor|Water2|ReflectorForSSRPass|GroundProjectedSkybox)|misc\/(?:Timer|ProgressiveLightMap)|loaders\/(?:MMDLoader|LottieLoader|RGBMLoader|LogLuvLoader|HDRJPGLoader)|tsl\/display\/AnamorphicNode|lighting\/TiledLighting|shaders\/(?:GammaCorrectionShader|SubsurfaceScatteringShader))\.js/, 'module missing', 'see the version table: Water2Mesh, GroundedSkybox, THREE.Timer, ProgressiveLightMapGPU, lottie-web, UltraHDRLoader, ClusteredLighting, OutputPass'],
  ['usdz-loader', 'warn', W('USDZLoader'), 'deprecated in r179: a shim that warns', 'USDLoader from three/addons/loaders/USDLoader.js'],
  ['global-build', 'error', /build\/three(?:\.webgpu|\.module)?\.min\.js|build\/three\.js\b/, 'not in the package any more', 'an import map to build/three.module.js, or a bundler'],
  ['rgbe-loader', 'warn', W('RGBELoader'), 'a shim that warns', 'HDRLoader from three/addons/loaders/HDRLoader.js'],
  ['post-processing-class', 'warn', /new (?:THREE\.)?PostProcessing\(/, 'renamed, warns', 'new THREE.RenderPipeline(renderer)'],
  ['transform-controls', 'error', /\.add\(\s*transformControls?\s*\)/, 'nothing is added', 'scene.add(controls.getHelper())'],
  ['merge-buffer', 'error', W('mergeBufferGeometries|mergeBufferAttributes'), 'undefined: throws', 'mergeGeometries, mergeAttributes'],
  ['tsl-renames', 'error', W('timerLocal|timerGlobal|timerDelta|tslFn|viewportTopLeft|viewportBottomLeft|transformedNormalView|transformedNormalWorld|storageObject|materialAOMap'), 'import error or undefined', 'time, deltaTime, Fn, viewportUV, normalView, normalWorld, storage().setPBO(true), rangeFogFactor, densityFogFactor, materialAO'],
  ['tsl-direction-color', 'warn', W('directionToColor|colorToDirection'), 'renamed in r185: works, with one warning', 'packNormalToRGB, unpackRGBToNormal'],
  ['reverse-depth', 'error', W('reverseDepthBuffer'), 'silent: ignored', 'reversedDepthBuffer: true'],
  ['fog-nodes', 'error', /\b(?:rangeFog|densityFog)\(/, 'import error', 'fog(color, rangeFogFactor(near, far)), fog(color, densityFogFactor(d))'],
  ['light-probe', 'warn', /import\b.*LightProbeGenerator|new THREE\.LightProbe\(/, 'one warning, then it lights nothing', 'scene.environment, or LightProbeGrid'],
  ['iridescence-range', 'warn', W('iridescenceThicknessRange'), 'deprecated', 'iridescenceThicknessMinimum and iridescenceThicknessMaximum'],
  ['track-timestamp', 'warn', W('trackTimestamp'), 'removed: one warning, then nothing is measured', 'GPUTimer from three/webgpu'],
  ['draco-config', 'warn', W('setDecoderConfig'), 'deprecated, removed in r194', 'drop the call: the WebAssembly decoder is the default'],
  ['remote-decoder', 'warn', /setDecoderPath\(\s*['"`]https?:/, 'fails offline and under a strict content policy', 'copy the decoder files into the project'],
  ['hot-accept-bare', 'warn', /import\.meta\.hot\??\.accept\(\s*\)/, 'each edit leaves a renderer behind unless dispose() runs', 'import.meta.hot.dispose(() => world.dispose())'],
  ['cdn-latest', 'warn', /(?:unpkg\.com|cdn\.jsdelivr\.net\/npm|esm\.sh)\/three(?:@latest)?\//, 'an unpinned version changes under you', 'pin it: three@0.188.0, or bundle it'],
];

// Text patches of three's own shaders stop matching when the shader text changes, and nothing throws.
const PATCH = /\.replace\(\s*(['"`])((?:#include\s*<[\w]+>|[^'"`]*(?:gl_FragColor|outgoingLight|diffuseColor|transformed|shadowMap)[^'"`]*))\1/g;
const EXT = new Set(['.js', '.mjs', '.cjs', '.jsx', '.ts', '.tsx', '.html', '.vue', '.svelte', '.glsl', '.vert', '.frag']);
const SKIP = new Set(['node_modules', '.git', 'dist', 'build', 'vendor', '.next', 'coverage', 'archive', 'versions']);

const walk = (p, out = []) => { const s = fs.statSync(p); if (s.isFile()) out.push(p); else for (const n of fs.readdirSync(p)) { if (SKIP.has(n) || n.startsWith('.')) continue; const f = path.join(p, n), t = fs.statSync(f); if (t.isDirectory()) walk(f, out); else if (EXT.has(path.extname(n)) && t.size < 1.5e6 && !/\.min\./.test(n)) out.push(f); } return out; };
// blank out comments, keep line numbers. Strings are matched first and stay: './models/*.glb' opens no comment. A template keeps its shader and loses the comments inside it
const blank = (m) => m.replace(/[^\n]/g, ' '), bare = (s) => s.replace(/\/\*[\s\S]*?\*\//g, blank).replace(/(?<![:'"`\\])\/\/[^\n]*/g, blank);
const strip = (s) => s.replace(/('(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*")|`(?:\\[\s\S]|[^`\\])*`|\/\*[\s\S]*?\*\/|(?<![:\\])\/\/[^\n]*/g, (m, text) => text || (m[0] === '`' ? bare(m) : blank(m)));

// anchors kept in a variable, or searched with indexOf: const read = 'float depth = ...'; chunk.indexOf(read)
function anchors(src) {
  const out = [], glsl = (t) => /#include|[;(]/.test(t) && !/[{}$]/.test(t) && t.length > 8;
  for (const m of src.matchAll(/(?:const|let|var)\s+(\w+)\s*=\s*(['"`])((?:(?!\2)[^\n])*)\2\s*;/g)) if (glsl(m[3]) && new RegExp(`(?:indexOf|includes|replace|split)\\(\\s*${m[1]}\\b`).test(src)) out.push({ index: m.index, 2: m[3] });
  for (const m of src.matchAll(/(?:lastIndexOf|indexOf|includes)\(\s*(['"`])((?:(?!\1)[^\n])*)\1/g)) if (glsl(m[2])) out.push({ index: m.index, 2: m[2] });
  return out;
}

export function lint(root, { three } = {}) {
  const files = walk(root), findings = []; let chunks = null, scanned = 0; const base = fs.statSync(root).isDirectory() ? root : path.dirname(root);
  const shaderText = () => { if (chunks !== null) return chunks; chunks = ''; const read = (f) => fs.readFileSync(f, 'utf8').replace(/\\n/g, '\n').replace(/\\t/g, '\t'); if (three) return (chunks = read(path.join(three, 'build/three.module.js'))); for (let d = base; ; d = path.dirname(d)) { const f = path.join(d, 'node_modules/three/build/three.module.js'); if (fs.existsSync(f)) { chunks = read(f); break; } if (path.dirname(d) === d) break; } return chunks; };
  for (const f of files) {
    const raw = fs.readFileSync(f, 'utf8'); if (!/three|THREE|gl_FragColor|tsl/.test(raw)) continue; scanned++; const src = strip(raw), lines = src.split('\n'), rel = path.relative(base, f) || path.basename(f);
    lines.forEach((l, i) => { for (const [rule, severity, re, effect, fix] of RULES) if (re.test(l)) findings.push({ severity, rule, where: `${rel}:${i + 1}`, effect, fix }); });
    if (/onBeforeCompile|ShaderChunk/.test(src)) for (const m of [...src.matchAll(PATCH), ...anchors(src)]) {
      const at = `${rel}:${src.slice(0, m.index).split('\n').length}`, lib = shaderText(), anchor = m[2].replace(/\\n/g, '\n').replace(/\\t/g, '\t');
      const inc = /#include\s*<(\w+)>/.exec(anchor), known = lib && (inc ? new RegExp(`\\b${inc[1]}\\b`).test(lib) : lib.includes(anchor));
      if (lib && !known) findings.push({ severity: inc || /shadowMap|gl_FragColor|outgoingLight/.test(anchor) ? 'error' : 'warn', rule: 'dead-shader-anchor', where: at, effect: `silent: "${anchor.slice(0, 60)}" is not in the installed three, so this patch does nothing`, fix: 'find the new anchor, and throw at start-up when replace() changes nothing' });
      else findings.push({ severity: 'info', rule: 'shader-text-patch', where: at, effect: 'depends on the exact text of three\'s shaders', fix: 'throw at start-up when replace() changes nothing; WebGPURenderer ignores onBeforeCompile' });
    }
    if (/WebGPURenderer/.test(src)) { const k = lines.findIndex((l) => /new (?:THREE\.)?(?:Raw)?ShaderMaterial\(|onBeforeCompile\s*=|new EffectComposer\(/.test(l)); if (k >= 0) findings.push({ severity: 'error', rule: 'webgl-only-with-webgpu', where: `${rel}:${k + 1}`, effect: 'ShaderMaterial, onBeforeCompile and EffectComposer do not run on WebGPURenderer, on either backend', fix: 'node materials (TSL) and RenderPipeline' }); }
  }
  const e = findings.filter((x) => x.severity === 'error'); const rank = { error: 0, warn: 1, info: 2 }; findings.sort((a, b) => rank[a.severity] - rank[b.severity]);
  return { files: files.length, scanned, three: three || 'node_modules next to or above the source', anchorsChecked: !!chunks, findings: findings.slice(0, 200), total: findings.length, gate: scanned ? { pass: e.length === 0, failed: [...new Set(e.map((x) => x.rule))] } : { pass: false, failed: ['no-files-scanned'], why: `${files.length} source files found, none of them uses three.js: check the path` } };
}

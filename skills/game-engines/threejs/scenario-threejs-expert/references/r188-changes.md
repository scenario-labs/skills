# What changed up to r188

Checked on three 0.188.0 (r188, 2026-12-21) against its source, its migration guide and small test
pages in Chrome 159. The release is the one where the change arrived. Numbers with # are pull
requests in the three.js repository. `jsm/` means `three/addons/`.

Read the first two tables before writing code from memory. Use the rest as a lookup.

**Contents:** the ten most frequent breaks, renames by area (core, TSL, post, materials, lights and
shadows, color, loaders, geometry, animation, physics, moved files), WebGLRenderer against
WebGPURenderer, changes that raise no error, what will be removed next.

## The ten that break remembered code most often

| #   | Release                 | From memory (wrong or dated)                                                                                  | r188                                                                                                                                                                    | What happens with the old line                                                                                                                                                       |
| --- | ----------------------- | ------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1   | r183                    | `const post = new THREE.PostProcessing( renderer )`                                                           | `const pipeline = new THREE.RenderPipeline( renderer )`                                                                                                                 | Works, with a warning. `RenderPipeline` is exported by `three/webgpu` only                                                                                                           |
| 2   | r181                    | `await renderer.renderAsync( scene, camera )`                                                                 | `await renderer.init()` once, then `renderer.render( scene, camera )`, `renderer.compute( node )`                                                                       | `renderAsync()` warns. Sync `render()` before `init()` throws. `setAnimationLoop()` calls `init()` itself. `computeAsync()` stays valid: it awaits `init()`, not the work on the GPU |
| 3   | r182 WebGL, r186 WebGPU | `renderer.shadowMap.type = THREE.PCFSoftShadowMap`                                                            | `renderer.shadowMap.type = THREE.PCFShadowMap` (the default) and `light.shadow.radius = 2` (dots appear above 2)                                                        | Warning, replaced by `PCFShadowMap`, which is soft now                                                                                                                               |
| 4   | r188                    | `GTAOPass`, `SAOPass`, `SSAOPass`, `SSRPass`, `TAARenderPass`                                                 | WebGPURenderer: `ao()` or `ssao()` with `scenePass.contextNode = builtinAOContext( aoNode )`, `ssr()`, `traa()`. WebGLRenderer: `SSAARenderPass` for stills             | 404. WebGLRenderer has no AO or SSR pass left in the addons                                                                                                                          |
| 5   | r183                    | `const clock = new THREE.Clock(); clock.getDelta()`                                                           | `const timer = new THREE.Timer();` then per frame `timer.update( time ); timer.getDelta()`                                                                              | `Clock` warns. `Timer.getDelta()` is 0 until `update()` runs, and is stable within a frame                                                                                           |
| 6   | r180                    | `import { RGBELoader } from 'three/addons/loaders/RGBELoader.js'`                                             | `import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'`                                                                                                         | A shim still loads and warns; due to be removed around r190                                                                                                                          |
| 7   | r161, r171, r186        | `<script src=".../three.min.js">`, or `import { WebGPURenderer } from 'three'`                                | Import map to `build/three.module.js`; WebGPU from `three/webgpu`, TSL from `three/tsl`                                                                                 | Global builds are gone since r161. The npm package has no `.min.js` since r186 (unpkg 404; jsDelivr minifies on its own). `three` does not export `WebGPURenderer`                   |
| 8   | r152, r155, r188        | `composer.addPass( new ShaderPass( GammaCorrectionShader ) )`, `renderer.outputEncoding = THREE.sRGBEncoding` | Last pass `new OutputPass()`, or `renderer.setEffects( [ ... ] )` with `outputBufferType: THREE.HalfFloatType`. Color space: `renderer.outputColorSpace` (already sRGB) | `GammaCorrectionShader.js` is 404. Without `OutputPass`, a composer shows no tone mapping and no sRGB conversion                                                                     |
| 9   | r169                    | `scene.add( transformControls )`                                                                              | `scene.add( transformControls.getHelper() )`                                                                                                                            | Console error, nothing added                                                                                                                                                         |
| 10  | r168 to r181            | TSL: `tex.uv( uvNode )`, `pass.fxaa()`, `node.label( 'x' )`, `timerLocal()`, `viewportTopLeft`                | `tex.sample( uvNode )`, `fxaa( node )`, `node.setName( 'x' )`, `time`, `viewportUV` or `screenUV`                                                                       | Import error, undefined method, or warning                                                                                                                                           |

### Next in line

| Release    | Remembered                                                                    | r188                                                                                                                  |
| ---------- | ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| all        | `ShaderMaterial`, `RawShaderMaterial`, `EffectComposer` on WebGPURenderer     | Not supported: console error `Material "X" is not compatible`, renders black. Use node materials and `RenderPipeline` |
| all        | `material.onBeforeCompile` on WebGPURenderer                                  | Never called, no message                                                                                              |
| r188       | `new THREE.LightProbe()` with `LightProbeGenerator`                           | Lights nothing. Use `scene.environment` or `LightProbeGrid`                                                           |
| r186       | `new SunLight()` (cascaded sun, addon) on WebGPURenderer                      | First `SunLight.registerNode( SunLightNode )`, both from `three/addons/lights/`. Without it, the scene has no sun     |
| r188       | `Water2.js`, `Refractor.js`                                                   | Removed. WebGPU: `Water2Mesh.js`. WebGL: `Water.js` is the only water left                                            |
| r183       | `WebGLCubeRenderTarget` with WebGPURenderer                                   | `CubeRenderTarget` from `three/webgpu`                                                                                |
| r188       | `new WebGPURenderer( { trackTimestamp: true } )` + `resolveTimestampsAsync()` | `new GPUTimer( renderer )`, `begin()`, `await end()`                                                                  |
| r151, r152 | `mergeBufferGeometries`, `uv2`, `texture.encoding`                            | `mergeGeometries`, `uv1` with `texture.channel`, `texture.colorSpace`                                                 |

## Renames and removals by area

### Core, packaging, renderers

| Release      | Before                                               | r188                                                                                                                    |
| ------------ | ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| r161         | `build/three.js`, `build/three.min.js`               | Removed. ES modules only                                                                                                |
| r163         | WebGL 1, `WebGL1Renderer`                            | Removed. WebGL 2 required                                                                                               |
| r171         | WebGPU imports from addons or `three`                | `three/webgpu`, `three/tsl`                                                                                             |
| r185         | `examples/fonts` inside the npm package              | Excluded; ship your own font files                                                                                      |
| r186         | `three.module.min.js`, `three.webgpu.min.js`         | Removed from the package                                                                                                |
| r186         | `require( 'three' )`                                 | CommonJS build deprecated                                                                                               |
| r188         | `three.webgpu.nodes.js`                              | Removed; `three.nodes.js` added                                                                                         |
| r173 to r174 | `Timer` hides tab-switch deltas by itself            | Call `timer.connect( document )`                                                                                        |
| r179         | `three/addons/misc/Timer.js`                         | `THREE.Timer` (addon path is 404)                                                                                       |
| r179         | `reverseDepthBuffer: true`                           | `reversedDepthBuffer: true`                                                                                             |
| r181         | `clearAsync`, `initTextureAsync`, `hasFeatureAsync`  | Sync versions after `init()`                                                                                            |
| r181         | `renderer.waitForGPU()`                              | Removed                                                                                                                 |
| r182         | `colorBufferType`, `getColorBufferType()`            | `outputBufferType`, `getOutputBufferType()`                                                                             |
| r165         | `copyTextureToTexture( position, src, dst )`         | `copyTextureToTexture( src, dst, srcRegion, dstPosition, srcLevel, dstLevel )`; the 3D variant is deprecated since r170 |
| r162         | `WebGLMultipleRenderTargets`                         | `new WebGLRenderTarget( w, h, { count: n } )`, read `rt.textures[ i ]`                                                  |
| r186         | Custom `dispose()` on Object3D subclasses            | Call `super.dispose()`                                                                                                  |
| r187         | `renderer.library.addLight( NodeClass, LightClass )` | `LightClass.registerNode( NodeClass )`                                                                                  |
| r188         | `Object3D.DEFAULT_MATRIX_AUTO_UPDATE = false`        | Deprecated. Set `matrixAutoUpdate` per object                                                                           |
| r188 to r189 | `compileAsync( scene, camera, target, onProgress )`  | Valid in r188. In r189 `onProgress` moves into an `options` object                                                      |

### TSL and node system

| Release    | Before                                                     | r188                                                                                                                            |
| ---------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| r168       | `uniforms( [...] )`                                        | `uniformArray( [...] )`                                                                                                         |
| r168       | `viewportTopLeft`, `viewportBottomLeft`                    | `viewportUV`, `viewportUV.flipY()`                                                                                              |
| r168       | Chained effects `node.bloom()`, `node.fxaa()`              | Functions: `bloom( node )`, `fxaa( node )`                                                                                      |
| r170       | Effects from `three/tsl`                                   | Effects from `three/addons/tsl/display/*.js`. `three/tsl` does not export `ao` or `bloom`                                       |
| r171       | `burn`, `dodge`, `screen`, `overlay`                       | `blendBurn`, `blendDodge`, `blendScreen`, `blendOverlay`                                                                        |
| r171       | `storageObject()`                                          | `storage().setPBO( true )`                                                                                                      |
| r172       | `rangeFog( color, near, far )`, `densityFog( color, d )`   | `fog( color, rangeFogFactor( near, far ) )`, `fog( color, densityFogFactor( d ) )`                                              |
| r172       | `materialAOMap`, `shadowWorldPosition`                     | `materialAO`, `shadowPositionWorld`                                                                                             |
| r173       | `node.varying()`, `node.vertexStage()`                     | `node.toVarying()`, `node.toVertexStage()`. The standalone functions keep the names `varying( node )` and `vertexStage( node )` |
| r173       | `InstancedPointsNodeMaterial`                              | `PointsNodeMaterial` on a `Sprite`                                                                                              |
| r178       | `premult()`                                                | `premultiplyAlpha()`                                                                                                            |
| r178, r187 | `transformedNormalView`, `transformedNormalWorld`          | `normalView`, `normalWorld`                                                                                                     |
| r181       | `cache( node )`                                            | `isolate( node )`                                                                                                               |
| r185       | `directionToColor`, `colorToDirection`                     | `packNormalToRGB`, `unpackRGBToNormal`                                                                                          |
| r185       | `positionLocal` inside `positionNode` of a skinned mesh    | Use `positionGeometry` for the original vertices. A `positionNode` built from it replaces the skinning                          |
| r187       | `storage( buffer, StructType ).get( 'm' )`                 | `storage( ... ).element( 0 ).get( 'm' )`                                                                                        |
| r187       | `extends TempNode`                                         | `extends Node`                                                                                                                  |
| r187       | `VarIntent()`, `.toVarIntent()`                            | Removed                                                                                                                         |
| r187       | Manual casts between mixed types                           | Operands are promoted to the broader type                                                                                       |
| r188       | `builtinGIContext()`                                       | `builtinIndirectDiffuseContext()`                                                                                               |
| r188       | `storage( attr, type, count )`                             | `count` argument removed                                                                                                        |
| not traced | `timerLocal`, `timerGlobal`, `timerDelta`, `tslFn`, `temp` | `time`, `deltaTime`, `Fn`, `.toVar()`. The old names are absent from r188                                                       |

Trap: `texture( map )` applies `map.repeat` and `map.offset`. `texture( map, uv() )` and
`.sample( uv() )` do not. Use `textureMatrix( map ).mul( vec3( uv(), 1 ) ).xy` (r188, #35669).

### Post-processing on WebGLRenderer

| Release | Change                                                                                                                                             |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| r153    | `EffectComposer` targets are HalfFloat                                                                                                             |
| r155    | Inline tone mapping applies to the screen only: end the chain with `new OutputPass()`                                                              |
| r175    | `new SMAAPass()`, `new HalftonePass( params )`: no width or height                                                                                 |
| r182    | `renderer.setEffects( effects )` added. Needs `outputBufferType` HalfFloat or Float. Do not add `OutputPass` to it                                 |
| r188    | Removed: `SSRPass`, `GTAOPass`, `SAOPass`, `SSAOPass`, `TAARenderPass`, `SavePass`, `AdaptiveToneMappingPass` (r153), `HBAOPass` (r160)            |
| r188    | Removed shaders: `GammaCorrection`, `ACESFilmicToneMapping`, `Basic`, `Blend`, `DOFMipMap`, `Exposure`, `FreiChen`, `NormalMap`, `UnpackDepthRGBA` |
| r188    | Also removed: the shaders of SSS, SSR, SAO, SSAO and GTAO, `DepthLimitedBlur`, `PoissonDenoise`                                                    |

Pass files present in r188 (`jsm/postprocessing/`): Afterimage, Bloom, Bokeh, Clear, CubeTexture,
DotScreen, EffectComposer, Film, FXAA, Glitch, Halftone, LUT, Mask, Outline, Output, Pass, Render,
RenderPixelated, RenderTransition, Shader, SMAA, SSAARender, Texture, UnrealBloom.

### Post-processing on WebGPURenderer: current names

| Purpose             | Function and file (`three/addons/tsl/display/`)                                                                                                                                     | Notes                                                                                                                                                      |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Pipeline            | `new THREE.RenderPipeline( renderer, outputNode )`                                                                                                                                  | `.outputNode`, `.render()`, set `.needsUpdate = true` after changing `outputNode`. Applies tone mapping and color space at the end                         |
| Own output step     | `pipeline.outputColorTransform = false` + `renderOutput( node )`                                                                                                                    | For FXAA and other effects that need display-ready color                                                                                                   |
| Scene pass          | `pass( scene, camera, options )` from `three/tsl`                                                                                                                                   | `.getTextureNode( 'name' )`, `.getLinearDepthNode()`, `.getViewZNode()`, `.setMRT( mrt( {...} ) )`, `.setResolutionScale( s )` (was `setResolution`, r181) |
| AO                  | `ao( depth, normal, camera )` in `GTAONode.js`; `ssao( depth, normal, camera )` in `SSAONode.js` (r186 #33921)                                                                      | Result in the red channel since r181. `distanceExponent` and `distanceFallOff` have no effect since r186                                                   |
| Bloom               | `bloom( node, strength = 1, radius = 0, threshold = 0 )` in `BloomNode.js`                                                                                                          | `AnamorphicNode` removed r185: use bloom                                                                                                                   |
| Antialiasing        | `fxaa( node )`, `smaa( node )`, `traa( beauty, depth, velocity, camera )`, `ssaaPass( scene, camera )`                                                                              | `TRAAPassNode` became `TRAANode` in r179                                                                                                                   |
| Upscaling           | `taau( beauty, depth, velocity, camera )`, `fsr1( node, sharpness, denoise )`, `sharpen( node, ... )`                                                                               | r184                                                                                                                                                       |
| Global illumination | `ssgi( beauty, depth, normal, camera )` in `SSGINode.js`                                                                                                                            | r181 #31839; new wiring in r188                                                                                                                            |
| Reflections         | `ssr( color, depth, normal, { camera, metalnessNode, roughnessNode, ... } )` in `SSRNode.js`                                                                                        | r188: feed it through `builtinIndirectSpecularContext()`, not by addition (#35767)                                                                         |
| Contact shadows     | `sss( depth, camera, mainLight )` in `SSSNode.js`                                                                                                                                   | r181 #32050                                                                                                                                                |
| Depth of field      | `dof( node, viewZ, focusDistance, focalLength, bokehScale )`                                                                                                                        | New API in r180                                                                                                                                            |
| Denoise             | `denoise( node, options )`, `temporalDenoise( node, options )` in `DenoiseNode.js`                                                                                                  | SVGF since r188 #35318                                                                                                                                     |
| God rays            | `godrays( depth, camera, light )` in `GodraysNode.js`                                                                                                                               | r183. Point or directional light with shadows                                                                                                              |
| Motion blur         | `motionBlur( node, velocity, numSamples )`                                                                                                                                          |                                                                                                                                                            |
| Blur                | `gaussianBlur( node, dir, sigma, { resolutionScale } )`, `boxBlur`, `hashBlur`, `bilateralBlur`                                                                                     | `premultipliedGaussianBlur` deprecated r180                                                                                                                |
| Look                | `film`, `lut3D`, `chromaticAberration`, `rgbShift`, `dotScreen`, `sepia`, `bleach`, `afterImage`, `lensflare`, `outline`, `pixelationPass`, `retroPass`, `radialBlur`, `transition` | `pixelationPass` takes a plain number since r187                                                                                                           |
| Transparency        | `oitPass( scene, camera )` in `OITPassNode.js`                                                                                                                                      | r186 #34253. MSAA on the WebGPU backend only                                                                                                               |

Signatures: file headers in `jsm/tsl/display/`. The r188 AO, GI and reflection wiring injects the
effect into lighting before the opaque pass; the built-in contexts skip transparent materials. Copy
from `examples/webgpu_postprocessing_ao.html`, `webgpu_postprocessing_ssgi.html`,
`webgpu_postprocessing_ssr_mirror.html`.

### Materials

| Release | Before                                          | r188                                                                              |
| ------- | ----------------------------------------------- | --------------------------------------------------------------------------------- |
| r158    | `bumpScale` depends on UV scale                 | Invariant to the scale of texture coordinates; retune old values                  |
| r163    | `envMapIntensity` dims `scene.environment`      | `scene.environmentIntensity`. `envMapIntensity` acts only on `material.envMap`    |
| r170    | Assign `material.type`                          | Static, cannot be changed                                                         |
| r173    | `MeshGouraudMaterial`                           | Deprecated in r173, file gone in r188. Use `MeshLambertMaterial`                  |
| r178    | `MultiplyBlending`, `SubtractiveBlending` alone | Also set `premultipliedAlpha: true`                                               |
| r183    | `MeshPostProcessingMaterial`                    | Removed                                                                           |
| r187    | `iridescenceThicknessRange = [ a, b ]`          | `iridescenceThicknessMinimum`, `iridescenceThicknessMaximum`                      |
| r154    | Chunks `encodings_fragment`, `output_fragment`  | `colorspace_fragment`, `opaque_fragment`                                          |
| r157    | `GeometricContext` in GLSL                      | Removed                                                                           |
| r180    | `USE_LOGDEPTHBUF`, `USE_REVERSEDEPTHBUF`        | `USE_LOGARITHMIC_DEPTH_BUFFER`, `USE_REVERSED_DEPTH_BUFFER`                       |
| r185    | GLSL `inverseTransformDirection()`              | `transformNormalByInverseViewMatrix()`, `transformDirectionByInverseViewMatrix()` |
| r188    | GLSL `iblIrradiance`                            | Removed; added to `irradiance`                                                    |

### Lights and shadows

| Release    | Before                                       | r188                                                                                         |
| ---------- | -------------------------------------------- | -------------------------------------------------------------------------------------------- |
| r155       | `physicallyCorrectLights`, `useLegacyLights` | Neither exists in the r188 source. Physical units always: old scenes need higher intensities |
| r157       | `AmbientLightProbe`, `HemisphereLightProbe`  | `AmbientLight`, `HemisphereLight`                                                            |
| r185       | `TiledLighting`                              | `ClusteredLighting`                                                                          |
| r186       | `LightProbeGrid` for WebGLRenderer           | `LightProbeGridWebGL`. The plain name is now the WebGPURenderer version                      |
| r188       | `XREstimatedLight.lightProbe.sh`             | `lightProbe` is a 1x1x1 `LightProbeGridWebGL`                                                |
| r182, r183 | `renderer.shadowMap.color` (WebGPURenderer)  | `renderer.shadowMap.transmitted = true` for `castShadowNode`                                 |

Shadow behavior in r188:

| Topic                | Behavior                                                                                                                                                                       |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Default              | `PCFShadowMap` on both renderers. `shadowMap.enabled` still defaults to false                                                                                                  |
| PCF                  | Hardware depth compare, 5 Vogel disk samples rotated by noise, 4 taps each. Large radii show grain, best hidden by TRAA                                                        |
| `shadow.radius`      | Now works with PCF (penumbra 2 pixels at radius 1, 10 at radius 6 in the test) and with VSM. No effect on Basic                                                                |
| `shadow.blurSamples` | VSM only, default 8                                                                                                                                                            |
| VSM                  | Two-channel half float with bleed reduction. Objects with `receiveShadow` are drawn in the map too                                                                             |
| VSM and point lights | WebGLRenderer: warning, no shadow. WebGPURenderer: PCF is used, no message                                                                                                     |
| Point lights         | Cube depth target replaces the old 4x2 atlas                                                                                                                                   |
| Bias                 | `bias` 0, `normalBias` 0 by default. On WebGPURenderer, remove or lower the old bias after r183: the casting side was wrong before. Keep the sign with a reversed depth buffer |
| Custom shaders       | `shadow.map.texture` with `unpackRGBAToDepth` no longer works. Read `shadow.map.depthTexture`                                                                                  |
| Other defaults       | `mapSize` 512, `intensity` 1                                                                                                                                                   |

### Color and tone mapping

| Release | Before                                                         | r188                                                                                                                                           |
| ------- | -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| r152    | `sRGBEncoding`, `LinearEncoding`, `outputEncoding`             | `SRGBColorSpace`, `LinearSRGBColorSpace`, `outputColorSpace`                                                                                   |
| r152    | `ColorManagement` off                                          | On: hex and CSS colors are read as sRGB. Set `texture.colorSpace = SRGBColorSpace` on color maps you load yourself (default is `NoColorSpace`) |
| r177    | `ColorManagement.fromWorkingColorSpace`, `toWorkingColorSpace` | `workingToColorSpace`, `colorSpaceToWorking`                                                                                                   |
| r155    | Tone mapping inside render targets                             | Screen only. `OutputPass`, `setEffects()` or `RenderPipeline` for post                                                                         |

Both renderers default to `NoToneMapping`. Available: Linear, Reinhard, Cineon, ACESFilmic, AgX,
Neutral, Custom.

### Textures and loaders

| Release | Before                                                       | r188                                                                                               |
| ------- | ------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| r150    | `BasisTextureLoader`                                         | `KTX2Loader`                                                                                       |
| r167    | `HDRJPGLoader`                                               | `UltraHDRLoader`                                                                                   |
| r168    | `LogLuvLoader`                                               | Removed                                                                                            |
| r169    | `TiltLoader`; sync `EXRExporter.parse`, `KTX2Exporter.parse` | Loader removed; exporters are async                                                                |
| r170    | `MMDLoader` and MMD modules                                  | Deprecated in r170, removal announced for r172, gone in r188. Community package `three-mmd-loader` |
| r175    | `new LUTImageLoader( flip )`                                 | Manager only; set `loader.flip`                                                                    |
| r176    | `LottieLoader`                                               | Deprecated in r176, gone in r188 (404). Use `lottie-web` and a canvas texture                      |
| r179    | `USDZLoader`                                                 | `USDLoader`                                                                                        |
| r180    | `RGBMLoader`                                                 | Removed                                                                                            |
| r181    | `ktx2.detectSupportAsync( renderer )`                        | `await renderer.init(); ktx2.detectSupport( renderer )`                                            |
| r182    | `VOXLoader` returns chunks                                   | Returns an object with a `scene`                                                                   |
| r184    | Rotate Z-up FBX by hand                                      | `FBXLoader` converts to Y-up: remove the rotation or it applies twice                              |
| r184    | `const f = fileLoader.load( url )`                           | No return value; use `onLoad`                                                                      |
| r185    | `DRACOLoader.setDecoderPath()` required                      | Optional: decoder files resolve next to the addon. `setDecoderConfig` deprecated                   |
| r185    | `KTX2Loader.setTranscoderPath()` required                    | Optional, `detectSupport()` still required                                                         |
| r185    | `SVGLoader.createShapes( path )`                             | `path.toShapes()`                                                                                  |
| r185    | `PLYLoader` always Float32                                   | Honors the file types; `double` data must be converted before rendering                            |
| r186    | `THREE.Source`                                               | `THREE.TextureSource`                                                                              |
| r187    | `CubeUVReflectionMapping`, PMREM as a 2D atlas               | Removed; PMREM output is a cube texture                                                            |

With Vite, the Draco and KTX2 decoders are copied into the build automatically, because the loaders
name them with `new URL( ..., import.meta.url )`. With another bundler, look for
`draco_decoder.wasm` and `basis_transcoder.wasm` in its output. Details: `delivery.md` in
`scenario-threejs-architecture`.

### Geometry and instancing

| Release | Before                                           | r188                                                                                              |
| ------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| r151    | `mergeBufferGeometries`, `mergeBufferAttributes` | `mergeGeometries`, `mergeAttributes`                                                              |
| r151    | `InstancedMesh` never culled                     | Culled by default. Call `computeBoundingSphere()` after moving instances                          |
| r159    | `attribute.updateRange`                          | `addUpdateRange()`, `clearUpdateRanges()`                                                         |
| r163    | `TextGeometry( { height } )`                     | `depth`                                                                                           |
| r166    | `BatchedMesh.addGeometry()` draws                | `const g = batch.addGeometry( geo ); const i = batch.addInstance( g ); batch.setMatrixAt( i, m )` |
| r176    | `CapsuleGeometry( radius, length )`              | `CapsuleGeometry( radius, height, capSegments, radialSegments, heightSegments )`                  |
| r177    | n/a                                              | `Mesh.count`, `Sprite.count`: node-driven instancing without `InstancedMesh`                      |
| r183    | n/a                                              | Per-instance opacity in `BatchedMesh`                                                             |
| r186    | `toTrianglesDrawMode()` returns a clone          | Changes the geometry in place                                                                     |
| r186    | `simplify.modify( geo, n )`                      | Async, based on meshoptimizer, different result                                                   |
| r188    | `Float16BufferAttribute` over Uint16             | Uses `Float16Array`                                                                               |

### Animation and controls

| Release | Before                                                  | r188                                                                     |
| ------- | ------------------------------------------------------- | ------------------------------------------------------------------------ |
| r151    | `skinnedMesh.boneTransform()`                           | `applyBoneTransform()`                                                   |
| r175    | `AnimationClip.parseAnimation()`                        | Gone in r188: an old call throws. Load clips with `GLTFLoader`           |
| r151    | `MapControls` from `OrbitControls.js`                   | `three/addons/controls/MapControls.js`                                   |
| r168    | `DragControls.activate()`, `getObjects()`               | `connect()`, `controls.objects`                                          |
| r168    | `PointerLockControls.getObject()`                       | `controls.object`                                                        |
| r169    | `scene.add( transformControls )`                        | `scene.add( controls.getHelper() )`                                      |
| r175    | `controls.connect()`                                    | `controls.connect( domElement )`                                         |
| r183    | n/a                                                     | `OrbitControls` gains `pan`, `rotate`, `dolly` methods and `cursorStyle` |
| r184    | `FirstPersonControls.handleResize()` and old look model | New interaction model; `handleResize` only warns                         |

### Physics addons

| Release    | Change                                                                                                                                                              |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| r185       | `RapierPhysics`: `applyImpulse()` added; Ammo examples replaced                                                                                                     |
| r187, r188 | Rapier updated; friction and damping arguments                                                                                                                      |
| r188       | `const physics = await RapierPhysics()`; `addScene( scene )` reads `mesh.userData.physics = { mass, restitution }`                                                  |
| r188       | `addMesh( mesh, mass, restitution, friction, linearDamping, angularDamping )`, `removeMesh`, `setMeshPosition`, `setMeshVelocity`, `addHeightfield`, `applyImpulse` |
| r188       | The Rapier, Jolt and Ammo addons load their engine from a CDN at run time. For offline or production use, install the engine yourself                               |

### Other files moved, renamed or deleted in `examples/jsm`

| Release | Before                                                                                                       | r188                                                          |
| ------- | ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| r161    | `objects/GroundProjectedSkybox.js`                                                                           | `objects/GroundedSkybox.js`                                   |
| r169    | `GPUStatsPanel`, `SDFGeometryGenerator`, `PackedPhongMaterial`                                               | Removed                                                       |
| r170    | `cameras/CinematicCamera.js`                                                                                 | Removed                                                       |
| r172    | `PostProcessingUtils`                                                                                        | `RendererUtils`                                               |
| r175    | `geometries/ParametricGeometries.js`                                                                         | `ParametricFunctions.js`                                      |
| r177    | `effects/PeppersGhostEffect.js`                                                                              | Removed                                                       |
| r185    | `tsl/display/AnamorphicNode.js`, `lighting/TiledLighting.js`                                                 | Removed                                                       |
| r188    | `objects/Refractor.js`, `objects/Water2.js`, `objects/ReflectorForSSRPass.js`, `misc/ProgressiveLightMap.js` | Removed. WebGPU: `Water2Mesh.js`, `ProgressiveLightMapGPU.js` |

## WebGLRenderer against WebGPURenderer

The official documentation calls WebGLRenderer the default and mature choice, and points to
WebGPURenderer for TSL, compute and modern post-processing.

### Only on WebGLRenderer

| Feature                                                                                        | On WebGPURenderer                                                                                                                                          |
| ---------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ShaderMaterial`, `RawShaderMaterial`, GLSL chunks (`ShaderChunk`, `ShaderLib`, `UniformsLib`) | Black mesh and console error. Use TSL: `Fn` runs on both backends. `wgslFn` runs on WebGPU only, `glslFn` on the WebGL 2 fallback only                     |
| `onBeforeCompile`                                                                              | Silently ignored                                                                                                                                           |
| `EffectComposer` and every `*Pass`                                                             | Black screen and console error                                                                                                                             |
| `setEffects()`                                                                                 | Absent. `RenderPipeline`                                                                                                                                   |
| `MeshDepthMaterial`, `MeshDistanceMaterial`                                                    | Not in the node library: error, black                                                                                                                      |
| `renderer.clippingPlanes`, `material.clippingPlanes`, `localClippingEnabled`                   | Silently ignored. Use `ClippingGroup`                                                                                                                      |
| `Points` with a size above 1                                                                   | Always 1 pixel, silent, on both backends. Use `Sprite` + `PointsNodeMaterial` + `sprite.count`                                                             |
| `material.toneMapped = false`                                                                  | Not supported: the output step tone maps the whole image, background included. Mask with MRT, use a second pass, or HTML                                   |
| `readRenderTargetPixels()` (sync)                                                              | `await readRenderTargetPixelsAsync( rt, x, y, w, h )`, returns the array. Row order differs: top first on the WebGPU backend, bottom first on the fallback |
| `WebGLCubeRenderTarget`                                                                        | `CubeRenderTarget`                                                                                                                                         |
| `forceContextLoss()`, `transmissionResolutionScale`, `getContextAttributes()`                  | Absent                                                                                                                                                     |
| `debug.onShaderError`                                                                          | Called on the WebGL 2 fallback only, never on the WebGPU backend                                                                                           |
| `OutlineEffect`, `AnaglyphEffect`, `StereoEffect`, `ParallaxBarrierEffect`                     | `toonOutlinePass`, `anaglyphPass`, `stereoPass`, `parallaxBarrierPass`                                                                                     |

### Only on WebGPURenderer

| Feature                                                                                          |
| ------------------------------------------------------------------------------------------------ |
| `compute()`, storage buffers, `instancedArray()`, `attributeArray()`                             |
| `RenderPipeline`, all TSL display nodes, `setMRT()`                                              |
| AO, SSR, SSGI, VXGI, TRAA, TAAU and FSR from the addons                                          |
| `renderer.lighting`, `drawingPipeline`, `inspector`, `contextNode`, `dithering`, `updateFrame()` |
| `onDeviceLost`, `onError`                                                                        |
| `ClippingGroup`, `BundleGroup`, `StorageTexture`, `GaussianSplat`                                |

### Only on the WebGPU backend, not the fallback

`StorageTexture`, `Storage3DTexture`, `StorageArrayTexture`; full `BundleGroup` support; indirect
dispatch; VXGI; `RayTracedRadiosity`; meshlet pipelines; `.toInspector()`; MSAA in `oitPass`. Force
the fallback with `forceWebGL: true` to test a page.

### Same idea, two files

| WebGLRenderer                                        | WebGPURenderer                                  |
| ---------------------------------------------------- | ----------------------------------------------- |
| `objects/Water.js`                                   | `objects/WaterMesh.js`, `objects/Water2Mesh.js` |
| `objects/Sky.js`                                     | `objects/SkyMesh.js`                            |
| `objects/Lensflare.js`                               | `objects/LensflareMesh.js`                      |
| `objects/Reflector.js`                               | `reflector()` from `three/tsl`                  |
| `lines/Line2.js`, `LineSegments2.js`, `Wireframe.js` | `lines/webgpu/` same names                      |
| `csm/CSM.js`                                         | `csm/CSMShadowNode.js`                          |
| `modifiers/CurveModifier.js`                         | `modifiers/CurveModifierGPU.js`                 |
| `lighting/LightProbeGridWebGL.js`                    | `lighting/LightProbeGrid.js`                    |
| `helpers/TextureHelper.js`                           | `helpers/TextureHelperGPU.js`                   |
| `utils/WebGLTextureUtils.js`                         | `utils/WebGPUTextureUtils.js`                   |

With the official WebGPU import map (`three` mapped to `three.webgpu.js`), most of the left column
fails at import with "does not provide an export named UniformsUtils" (or `ShaderLib`,
`ShaderChunk`, `WebGLRenderer`, `WebGLCubeRenderTarget`). The same goes for
`three/addons/Addons.js`. Three files import without an error and fail later:

- `CurveModifier.js`: no message at all, the mesh stays straight.
- `TextureHelper.js`: black shape, console error "not compatible".
- `Lensflare.js`: the first `render()` throws "getCurrentViewport is not a function".

`OrbitControls`, `GLTFLoader` and `RoomEnvironment` load fine.

## Behavior changes that raise no error

### Look

| Release | Change                                                                                                                                                | What to do                                                                     |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| r155    | Physical light units                                                                                                                                  | Point and spot lights in candela with inverse-square decay: raise intensities  |
| r163    | `envMapIntensity` ignores `scene.environment`                                                                                                         | `scene.environmentIntensity`                                                   |
| r181    | Rough PBR materials a bit brighter, reflections resampled                                                                                             | Re-check exposure                                                              |
| r183    | `RoomEnvironment` lighting differs; `Sky` lost its gamma step                                                                                         | Re-tune; the old sky look cannot be restored                                   |
| r183    | Lambert and Phong react to `scene.environment` (Toon does not)                                                                                        | Lower the environment or switch material                                       |
| r184    | Environment and background rotation now turn the same way as an object with the same rotation                                                         | Re-check `environmentRotation` and `backgroundRotation` values set before r184 |
| r185    | GTAO darker and wider                                                                                                                                 | Lower `radius` and `scale`                                                     |
| r187    | PMREM on cube targets: high roughness less bright                                                                                                     | Re-check rough metals                                                          |
| r188    | `AmbientLight` and `HemisphereLight` add specular on Standard and Physical. A metal lit only by ambient light now reads gray 153. It was black before | With an environment map, lower the fill light                                  |
| r188    | Multi-bounce AO: weaker on bright and metallic surfaces                                                                                               | Raise `scale` (GTAO) or `intensity` (SSAO). Never `aoMapIntensity` above 1     |
| r188    | `LightProbe` contributes nothing, after one warning                                                                                                   | `scene.environment`, or `LightProbeGrid`                                       |
| r188    | `USDLoader` roughness fallback                                                                                                                        | Re-check USD assets                                                            |

### Color, alpha, output

| Topic                | Fact                                                                                                                                                          |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Background           | WebGLRenderer in its default 8-bit mode does not tone map a color `scene.background`                                                                          |
| Background with post | With HalfFloat output, a composer or WebGPURenderer, it is tone mapped (AgX turns `#8899aa` into 144,155,165). The same page changes color when post is added |
| Canvas alpha         | WebGLRenderer is opaque. WebGPURenderer has `alpha: true`: an empty background shows the page. Set `scene.background` or `setClearColor( 0x000000, 1 )`       |
| Premultiplied alpha  | WebGPURenderer changed in r185: use an opaque clear color unless you blend with HTML                                                                          |
| Bloom strength       | `UnrealBloomPass` multiplies its strength by 3 inside, `bloom()` does not. When porting, `bloom( node, 3 * strength, radius, threshold )`                     |
| Output precision     | WebGPURenderer renders to HalfFloat, then an output pass. WebGLRenderer is 8-bit and inline unless `outputBufferType` is set                                  |

### Buffers, antialiasing, filtering

| Topic                                  | Fact                                                                                                                                                       |
| -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Stencil                                | False by default since r163 on both. Enable it for stencil effects                                                                                         |
| `antialias: true` and `EffectComposer` | No effect on the composer. With `RenderPass` and `OutputPass` only, pass a `WebGLRenderTarget` with `{ type: HalfFloatType, samples: 4 }`                  |
| The same with more passes              | Each pass is resolved in 4 samples for nothing. Draw the scene into its own 4-sample target and give its texture to a `TexturePass`, or use `setEffects()` |
| `antialias: true` and `setEffects()`   | Gives 4x MSAA on the internal target                                                                                                                       |
| `antialias: true` and `pass()`         | The pass inherits 4 samples. Turn off for `traa()` and `taau()`                                                                                            |
| WebGPU MSAA                            | 4 samples only; off in compatibility mode                                                                                                                  |
| Mipmaps                                | Generated whenever `generateMipmaps` is true, whatever the filter (r170). Set false on data textures                                                       |
| Log depth                              | Ignored when a reversed depth buffer is active (r187)                                                                                                      |
| Viewport on render targets             | `setViewport()` and `setScissor()` no longer scale by pixel ratio (r187)                                                                                   |
| Raycast on points and lines            | Threshold follows world scale (r188): scaled clouds pick differently                                                                                       |
| Matrices                               | With `matrixAutoUpdate = false`, set `matrixWorldNeedsUpdate = true` after editing `matrix` (r185)                                                         |

### `renderer.info`

|            | WebGLRenderer                                                                                                                      | WebGPURenderer                                                                   |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Draw calls | `info.render.calls`                                                                                                                | `info.render.drawCalls`. `info.render.calls` counts `render()` calls since start |
| Reset      | At each `render()`. Shadow draws are included since r185 (#33688)                                                                  | Once per animation frame, so passes add up                                       |
| With post  | Shows only the last pass (1 with bloom). Set `info.autoReset = false` and call `info.reset()` once per frame (16 in the same test) | Correct as is                                                                    |
| Memory     | `memory.geometries`, `memory.textures`, `programs.length`                                                                          | `memory` also has byte sizes                                                     |

### Performance

| Release      | Change                                                                                          |
| ------------ | ----------------------------------------------------------------------------------------------- |
| r151         | Culled `InstancedMesh` disappears when its bounding sphere is stale                             |
| r182         | PCF costs 5 hardware samples per light and pixel                                                |
| r184, r188   | `compileAsync()` no longer blocks; rewritten in r188                                            |
| r185 to r188 | Bloom faster (r186 #33923), TSL build faster (r184 #33120), dead code elimination (r188 #35640) |

## Deprecated as of r188, will break next

The migration guide states that deprecation warnings last for 10 releases; the "removed in" column
applies that rule except where the source names a release.

| Deprecated in    | Item                                                                                                                                                                             | Use instead                                                                                                                   | Removed in    |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------- |
| r179             | `label()`, `USDZLoader`                                                                                                                                                          | `setName()`, `USDLoader`                                                                                                      | r189          |
| r180             | `RGBELoader`, `ReflectorNode.resolution`, `GaussianBlurNode.resolution`, `premultipliedGaussianBlur()`                                                                           | `HDRLoader`, `resolutionScale`, `gaussianBlur( ..., { premultipliedAlpha: true } )`                                           | r190          |
| r181             | `renderAsync`, `clearAsync`, `hasFeatureAsync`, `initTextureAsync`, `PMREMGenerator.*Async`, `detectSupportAsync`, `cache()`, `PI2`, `PassNode.setResolution()`                  | Sync forms after `init()`, `isolate()`, `TWO_PI`, `setResolutionScale()`                                                      | r191          |
| r182             | `PCFSoftShadowMap` (already replaced), `getColorBufferType()`, old `VOXLoader` result                                                                                            | `PCFShadowMap`, `getOutputBufferType()`, `result.scene`                                                                       | r192          |
| r183             | `PostProcessing`, `Clock`                                                                                                                                                        | `RenderPipeline`, `Timer`                                                                                                     | r193          |
| r184             | `VTKLoader`                                                                                                                                                                      | Convert to glTF or PLY                                                                                                        | r194 (stated) |
| r185             | `LWOLoader`, `SVGLoader.createShapes()`, `DRACOExporter.parse()`, `directionToColor()`, `colorToDirection()`, `Matrix3.scale/rotate/translate`, GLSL `inverseTransformDirection` | glTF, `path.toShapes()`, `parseAsync()`, `packNormalToRGB()`, `unpackRGBToNormal()`, `makeScale/makeRotation/makeTranslation` | r195          |
| r185             | `DRACOLoader.setDecoderConfig()`                                                                                                                                                 | Nothing to set, WASM is used                                                                                                  | r194 (stated) |
| r186             | `Source`, `GTAONode.distanceExponent`, `distanceFallOff`, CommonJS build                                                                                                         | `TextureSource`, `radius` and `scale`, ES modules                                                                             | r196          |
| r187             | `renderer.library.addLight()`, `iridescenceThicknessRange`, `TempNode`                                                                                                           | `registerNode()`, `iridescenceThicknessMinimum/Maximum`, `Node`                                                               | r197          |
| r188             | `trackTimestamp`, `LightProbe`, `LightProbeGenerator`, `LightProbeHelper`, `DEFAULT_MATRIX_*`, `TextureNode.setUpdateMatrix()`, `turbidity` of `Sky` and `SkyMesh`               | `GPUTimer`, `LightProbeGrid`, per-object flags, `textureMatrix()`, multiply `mieCoefficient` by `turbidity / 2`               | r198          |
| r189 (announced) | `onProgress` as a positional argument of the compile methods                                                                                                                     | `options.onProgress`                                                                                                          | r189          |

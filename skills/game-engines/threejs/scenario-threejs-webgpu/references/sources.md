# Sources

Read on 2026-12-31. Ideas and facts are credited here. No text or code was copied: the recipes were
written and run for this skill. License "n/a" means the page was read for facts only.

| Source                                                                                                                             | Used for                                                           | License                |
| ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ---------------------- |
| three.js r188 source and the `webgpu_*` examples, https://github.com/mrdoob/three.js                                               | Every name and behavior. The examples also tested the static check | MIT                    |
| TSL specification, https://github.com/mrdoob/three.js/wiki/Three.js-Shading-Language                                               | Language reference                                                 | MIT project, wiki page |
| Render bundles, Brandon Jones, https://toji.dev/webgpu-best-practices/render-bundles                                               | When a bundle helps                                                | n/a                    |
| Indirect draws, Brandon Jones, https://toji.dev/webgpu-best-practices/indirect-draws                                               | Cost of indirect buffers in Chrome on Direct3D 12                  | n/a                    |
| Compatibility mode, https://webgpufundamentals.org/webgpu/lessons/webgpu-compatibility-mode.html                                   | Limits of older Android devices, `.toAttribute()`                  | n/a                    |
| WebGPU in major browsers, https://web.dev/blog/webgpu-supported-major-browsers                                                     | Browser versions                                                   | n/a                    |
| WebGPU specification, https://www.w3.org/TR/webgpu/                                                                                | `navigator.gpu` needs a secure context                             | W3C document license   |
| three.js issue 35903, https://github.com/mrdoob/three.js/issues/35903                                                              | Lost GPU on iPhone, not reported                                   | n/a                    |
| three.js issue 33797, https://github.com/mrdoob/three.js/issues/33797                                                              | Where the processor time of separate objects goes                  | n/a                    |
| three.js issue 32360, https://github.com/mrdoob/three.js/issues/32360                                                              | Variables inside `If` and `Loop`                                   | n/a                    |
| Forum, porting dual quaternion skinning, https://discourse.threejs.org/t/84845                                                     | Port from the bottom up, normals after a displacement              | n/a                    |
| Forum, TSL considered harmful, https://discourse.threejs.org/t/tsl-considered-harmful/89497                                        | The case against TSL, answered by its author                       | n/a                    |
| Forum, many meshes slower, https://discourse.threejs.org/t/91904                                                                   | Separate objects on WebGPU                                         | n/a                    |
| Forum, the dawn of inadequacy, https://discourse.threejs.org/t/95624                                                               | Cost of one material per object                                    | n/a                    |
| Codrops, fluid simulations, https://tympanus.net/codrops/2025/02/26/webgpu-fluid-simulations-high-performance-real-time-rendering/ | Grids and fixed point sums as a pattern                            | n/a                    |
| Yuri Artiukh, disco ball with compute, https://www.youtube.com/watch?v=KPP2wQbNUpE                                                 | Move points, let the geometry read them                            | n/a                    |
| Bruno Simon, performance devlog, https://www.youtube.com/watch?v=EhZwt9P4GP4                                                       | Both backends shipped in production                                | n/a                    |

# Sources

Read on 2026-12-31. Ideas and facts are credited here. No text or code was copied: the modules and
scripts were written and run for this skill. License "n/a" means the page was read for facts only.

| Source                                                                                                                   | Used for                                                               | License     |
| ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- | ----------- |
| three.js r188 source and examples, https://github.com/mrdoob/three.js                                                    | Names, order, defaults of every pass                                   | MIT         |
| three.js manual, https://threejs.org/manual/en/webgpu-postprocessing                                                     | Pre-pass, occlusion in the lighting                                    | MIT project |
| n8ao, https://github.com/N8python/n8ao                                                                                   | Occlusion on WebGLRenderer                                             | CC0         |
| three.js issue 31892, https://github.com/mrdoob/three.js/issues/31892                                                    | Ghosts of the temporal pass                                            | n/a         |
| three.js issue 35978, https://github.com/mrdoob/three.js/issues/35978                                                    | Limits of `dof()`                                                      | n/a         |
| Lens blur addon, https://tympanus.net/codrops/discover/three-cinematic-dof/                                              | Another way to blur, not tested here                                   | n/a         |
| SimonDev, bloom in large games, https://www.youtube.com/watch?v=ml-5OGZC7vE                                              | Bloom without a threshold                                              | n/a         |
| Acerola, depth of field, https://www.youtube.com/watch?v=v9x_50czf-4                                                     | Near and far blur                                                      | n/a         |
| Digital Foundry, temporal antialiasing, https://www.youtube.com/watch?v=WG8w9Yg5B3g                                      | What a temporal pass can and cannot do                                 | n/a         |
| Anderson Mancini, WebGPU in production, https://www.youtube.com/watch?v=wnSozPb_KKg                                      | Balance color with the chain on                                        | n/a         |
| Bart Wronski, dithering, https://bartwronski.com/2016/10/30/dithering-part-three-real-world-2d-quantization-dithering/   | Dithering                                                              | n/a         |
| Banding, https://blog.frost.kiwi/GLSL-noise-and-radial-gradient/                                                         | Bands in dark gradients                                                | n/a         |
| John Nesky, game cameras, GDC, https://www.youtube.com/watch?v=C7307qRmlMI                                               | Yaw, pitch, distance. Swing before a wall                              | n/a         |
| Squirrel Eiserloh, cameras with math, GDC, https://www.youtube.com/watch?v=tu-Qe66AvtY                                   | Smooth noise for motion                                                | n/a         |
| Freya Holmer, https://www.youtube.com/watch?v=LSNQuFEDOyQ                                                                | Smoothing and frame rate                                               | n/a         |
| Rory Driscoll, https://www.rorydriscoll.com/2016/03/07/frame-rate-independent-damping-using-lerp/                        | Damping with time                                                      | n/a         |
| Cinemachine manual, https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineThirdPersonFollow.html | Parts of a shoulder rig                                                | n/a         |
| Godot manual, https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html                       | Vertical and horizontal angle                                          | n/a         |
| fSpy, https://github.com/stuffmatic/fSpy                                                                                 | The method with two vanishing points. Its code is GPL and was not used | GPL-3.0     |
| Previs with three.js, https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5                           | Pan speed, rests, checks on a cut list                                 | MIT         |

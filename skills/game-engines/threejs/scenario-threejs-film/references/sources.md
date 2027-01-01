# Sources

Read on 2026-12-31. Ideas and facts are credited here. No text or code was copied: scripts, page and
film were written and run for this skill. License "n/a" means the page was read for facts only.

| Source                                                                                                                                | Used for                                                                  | License  |
| ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- | -------- |
| three.js r188 source and examples, https://github.com/mrdoob/three.js                                                                 | `frameAutoUpdate`, `updateFrame`, `setViewOffset`, render targets, passes | MIT      |
| mediabunny, https://mediabunny.dev                                                                                                    | Encoding in the browser                                                   | MPL-2.0  |
| WebCodecs best practices, https://developer.chrome.com/docs/web-platform/best-practices/webcodecs                                     | Queue of the encoder                                                      | n/a      |
| Canva Engineering, color with ffmpeg, https://canva.dev/blog/engineering/a-journey-through-colour-space-with-ffmpeg                   | The question of the transfer label. The answer here was measured again    | n/a      |
| Mux, browsers and color, https://mux.com/blog/your-browser-and-my-browser-see-different-colors/                                       | Players differ when labels are missing                                    | n/a      |
| The seek interface, https://hackernoon.com/the-missing-interface-in-ai-generated-animation-is-seekt                                   | One function for any time                                                 | n/a      |
| Unity Recorder manual, https://docs.unity3d.com/Packages/com.unity.recorder@5.0/manual/RecordingAccumulationMotionBlur.html           | Accumulated sub-frames, shutter angle                                     | n/a      |
| A film written as code, https://www.youtube.com/watch?v=e4p9OwjBLRU                                                                   | Events that drive sound, grain last, nothing is static                    | n/a      |
| Where editors cut, https://arxiv.org/abs/2108.00970                                                                                   | 11 to 31% of cuts on a downbeat, 548 videos                               | arXiv    |
| Junya Motomura, GDC 2015, https://www.gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The                                         | Held poses, drawn style                                                   | n/a      |
| Remotion with three.js, https://www.remotion.dev/docs/three-canvas                                                                    | Frame number instead of a clock in React                                  | n/a      |
| MDN, OfflineAudioContext, https://developer.mozilla.org/en-US/docs/Web/API/OfflineAudioContext                                        | Sound from events                                                         | CC BY-SA |
| Camera moves in three.js for a video model, https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5                  | Pan speed, 2 s per shot, a short prompt for a guide clip                  | MIT      |
| Margins of vertical ads: figures repeated by third-party guides, found by a web search. The rules of the network itself were not read | 14, 35 and 6%                                                             | n/a      |

Tools used: ffmpeg 8 and Playwright with an installed Chrome. The loudness and color facts were
measured with them.

Models in the tests: a compass, an oil lamp, books and a table texture from Poly Haven,
https://polyhaven.com, CC0. Font of the test film: IM Fell English SC, SIL Open Font License. Music
and sound effects of the test film were generated with Scenario MCP.

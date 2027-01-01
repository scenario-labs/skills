# Characters generated with Scenario

A generated body wins on faces, cloth and hands, which code draws badly. It does not win on motion
readiness. Budget the repair below as part of the job, and never call the raw file ready.

## Make it

Load `scenario`, `scenario-image` and `scenario-3d`. For each step: `recommend` with quality
priority, a `search` of the newest models, `model_schema_get`, `dry_run`, `model_run`, `jobs_wait`
until nothing is pending. On `no_match`, stop and say so. When nobody can approve a paid run, build
on a free rig, keep the code independent of the character, and list the generation as missing.

1. **One picture**, front view, full body, plain background, A-pose with arms 30 to 45 degrees from
   the body, **fingers apart**, legs apart, no cape, no long coat, nothing in the hands. What the
   picture hides, the mesh invents. Show it before building on it.
2. **Mesh** from that picture, about 60,000 triangles, 4K textures. Judge it at eye level, then the
   hands from two sides. Two different models on the same picture are worth more than two seeds of
   one.
3. **Rig** with finger bones if it must hold anything. Ask for the exact height.
4. **Motion**: the whole scene as one take, in plain sentences, one for each beat, several takes.
   Choose on contacts and on balance. Nothing glued, nothing slowed afterward: [acting](acting.md).
5. Loose parts (scarf, bag, cape, hat) are made in code or as separate props, so springs can move
   them.

## What had to be repaired on arrival

One adult character in a jacket, 38,251 vertices, 52 bones, and one performance of 20 seconds:

| Found                             | Before                                         | After                                                                                                                                            |
| --------------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Download                          | 38 MB                                          | 4.1 MB: textures to 2048 WebP                                                                                                                    |
| Motion format                     | NPZ arrays, no loader reads them               | GLB with contact flags, `npz_to_glb.mjs`                                                                                                         |
| Rest pose of body and take differ | 25.9 degrees of error                          | 1.4                                                                                                                                              |
| Palms                             | 22.7 degrees off, 79.6 at worst                | 2.1, 3.1                                                                                                                                         |
| Feet                              | Slide 1.5 cm, sink 3.4 cm                      | 0.0, 0.0                                                                                                                                         |
| Hands and forearms in the jacket  | 364 of 615 frames                              | 1 frame, 0.5 cm                                                                                                                                  |
| Fingers in the take               | Do not move                                    | Curls written by hand                                                                                                                            |
| Supplied walk and run clips       | 104 of 156 tracks constant                     | One key each, with `slim()`. Never removed                                                                                                       |
| Face                              | One closed shell: no eyes, no mouth, no shapes | From 3 m, framed around it. For a close-up, a head with eyes, lids and 51 shapes under the same clothes: [realistic people](realistic-people.md) |

The weights were clean: `rigcheck` found no error. Shoulders and knees deformed well during a vault.
The thighs of the trousers fold into each other at the crotch on wide steps, which reads as cloth.

_Gate: every row checked on your own file. The causes repeat, the numbers do not._

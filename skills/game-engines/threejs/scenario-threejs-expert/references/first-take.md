# Right on the first take

Thirteen builds, one for each specialist skill, were reviewed from their captures while these skills
were written. This is what was pointed out first. None of it raises an error. Read it before the
first complete capture, not after: each line costs minutes in the plan and hours in a correction.

Contents: before any mesh, the picture, objects, motion, delivery, the gate.

## Before any mesh

1. **Three values.** On the reference, squint and name what is dark, what is middle, what is light.
   The subject stands against the opposite value. Write it in the contract.
2. **One light with a reason.** Choose the sun or the key for each main view. Light from the side or
   from behind gives glow, long shadows and real darks. Light from the camera gives a flat picture.
3. **Something near, something in the middle, something far,** and they overlap. A diagonal leads to
   the subject. Horizontal bands look like a stage set.
4. **The list of cameras,** close-ups included, and both ends of every orbit. A material that holds
   in the wide view often fails in the close one.
5. **What will be seen from behind and from below.** Every side that a camera can reach gets its
   parts, not only the side of the reference.

## The picture

| A stranger says                         | Do this from the start                                                                                                                                                                                                                                                                   | Check                                                                                         |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| "It is flat"                            | Keep darks under trees, roofs and objects. Haze only far away. Less ambient light                                                                                                                                                                                                        | Compare luminance with the reference: the darkest 2%, the median, the lightest 2%, the spread |
| "My eye goes elsewhere"                 | The lightest or most saturated area is the subject. Darken any large pale mass around it                                                                                                                                                                                                 | Blur the capture: the first thing seen is the subject                                         |
| "The metal is blown out"                | Give polished parts their own surroundings: panels, a dark gap, a clear edge                                                                                                                                                                                                             | Pixels above 250 stay under 1% outside lamps and sky                                          |
| "The color is all the same"             | Vary hue and value inside each color family, and place the opposite color among them                                                                                                                                                                                                     | Crop a family of objects: three tones or more                                                 |
| "That is not the color of the picture"  | A base color is not the color seen. Set it under the final light                                                                                                                                                                                                                         | Same crop in both pictures: average hue, saturation and value side by side                    |
| "I am behind the wall"                  | In a room, the orbit stops before the walls. Set the height limits and `maxDistance`, then `orbitRoom( controls, walls )`, in `scripts/framing.js` of `scenario-threejs-post-cameras`: it turns the camera outward from the opening view, keeps 30 cm from each wall, and sets both ends | `tj.mjs capture PAGE --ends` drags to every limit, zoomed out. Open those pictures            |
| "The drum is flat gray"                 | Upright round metal mirrors the band just under the horizon. On a pale page, dark flags stand there: `roundCards()` in `materials.md` of `scenario-threejs-look`                                                                                                                         | The metal goes from near black to near white across its width                                 |
| "The room looks computed"               | Where nothing moves, compute sun and bounce once: `still_light.js` of `scenario-threejs-look`. The rug takes the color of the sofa beside it                                                                                                                                             | Same view with and without it                                                                 |
| "It floats"                             | The main light casts a shadow, and each object darkens the ground where it touches it. On a page color, `contactShade()`, soft and neutral: a brown shade reads as a stain                                                                                                               | `tj.mjs audit` reports no `no-cast-shadow`. Crop the base of each object at full size         |
| "What is this gray shape on the floor?" | Walls and backdrops cast no shadow, and the shadow frustum holds everything seen                                                                                                                                                                                                         | No straight shadow edge, from the front, the back and above                                   |
| "The panel hides the model"             | Leave one side of the frame free for the interface                                                                                                                                                                                                                                       | Capture with the interface on: it covers no part of the subject                               |
| "It looks like plastic"                 | Two roughness values on each material, edges that catch light, dirt where hands and water go                                                                                                                                                                                             | One close-up for each main material                                                           |

Light and materials: `scenario-threejs-look`. Places: `scenario-threejs-worlds`.

## Objects

| A stranger says                           | Do this from the start                                                                                                          | Check                                                               |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| "What holds it?"                          | Each visible part has a support: an axle, a bracket, a foot in the ground                                                       | List the parts with no contact. The list is empty                   |
| "Those two parts pass through each other" | Measure distances over the whole movement, not in one pose                                                                      | No contact on any frame: `scenario-threejs-modeling` has the check  |
| "The background looks like clay"          | Far things keep a broken outline, gaps, several shapes and a dark side                                                          | Crop the far plane at full size beside the reference                |
| "The windows are white"                   | A dark room behind the glass, and a reflection on part of the pane                                                              | Look at each opening from two angles                                |
| "The secondary objects look cheap"        | Give the stone, the crate and the tree beside the hero the same care in materials and edges as the hero                         | Capture the second most visible object alone                        |
| "The plant is plastic"                    | Thousands of small muted leaves on thin tapered wood, with light through the crown: `potted_tree.js` of `scenario-threejs-look` | Crop it at its real size in the frame, beside the reference         |
| "The ground is a carpet"                  | Relief, small things, bare spots. Objects sink in or gather dirt at the base                                                    | Capture at eye height, looking down 2 m ahead                       |
| "Is that a real brand?"                   | Generated pictures can carry real names on plates and labels. Read each one, use an invented name                               | No name of a real company in the page, its textures or its captures |

## Motion

| A stranger says                         | Do this from the start                                                               | Check                                                           |
| --------------------------------------- | ------------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| "The feet slide"                        | Distance drives the step. Stops and half turns get their own clips                   | Speed of the planted foot near 0: `scenario-threejs-characters` |
| "I cannot see the hero"                 | An effect lights the subject and leaves its outline visible. A flash never covers it | Capture every frame around the peak: `scenario-threejs-vfx`     |
| "There are copies of it"                | A fast part needs many samples in one exposure, or a shorter exposure                | Look at one frame at full size in the fastest second            |
| "I do not understand what is happening" | One event for each shot. Show the cause, then the result                             | Someone who sees it once, without sound, can tell the story     |

## Delivery

- Capture the state between two states: the still that becomes a canvas, the lightweight model that
  becomes the full one, the loading screen that goes away. Faults live there.
- Look at the reduced version at full size too. It is what many people get.
- On `WebGPURenderer`, capture both backends for every camera. Highlights and shadows differ first.
- A phone in portrait is another composition. Choose its cameras, do not crop the wide ones.

## The gate

Before anyone sees the build, open each capture at full size beside the reference and answer in
writing:

1. What would a stranger point out first?
2. Is it in one of the tables above? Then correct it now. It is not a finishing touch.
3. What will still be weak at delivery? Put it in the report.

A first take that passes this gate needs one round with a critic, sometimes none.

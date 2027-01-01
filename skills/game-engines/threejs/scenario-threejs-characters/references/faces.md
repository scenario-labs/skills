# Faces: speech, blink, gaze

The asset decides. Without morph targets, nothing below runs. Speech needs the ARKit shapes
(`jawOpen`), or the 15 visemes (`viseme_aa`, `viseme_PP`), on the head **and** on the teeth. `Face`
takes the first set it finds and warns when there is none. Eyes must be separate nodes; any axis
orientation works. Blink, moods and gaze shapes exist only in the ARKit set. A generated character
arrives as a closed shell: no mouth cavity, no eyes, no shapes. Keep it at medium distance and act
with the head, or give the close-up to a head made for it: [realistic people](realistic-people.md)
says where to get one and how to light its skin and eyes.

```js
import { Face, visemesFromWords, loudness } from './scripts/face.js';
const face = new Face(headGltf.scene, { eyes: { left, right } }); // the whole character: { eyes, head: hero.bone.head }. Other names: { shapes: { aa: { MouthOpen: 0.6 } } }
const cues = visemesFromWords(words, { sounds: { have: 'aa FF', the: 'TH E' } }); // words: [{ word, start, end }]
face.say(cues, loudness(audioBuffer));
// each frame. The clock is the sound, never the frame counter
face.update(dt, audio.currentTime);
face.gaze(target);                          // world point. On a decision, not on every frame
face.mood = { browInnerUp: 0.25 };          // a level under everything else, 0.1 to 0.4
```

1. Get the times of the words from any speech recognizer that gives them. The spelling rules are for
   English. Correct the words that matter through `sounds`.
2. Loudness scales the opening, the cue gives the shape. Neither is enough alone.
3. ARKit shapes do not close the lips on P, B and M by themselves. `VISEMES.PP` adds the press and
   the roll.

On a 4-second line, both backends alike:

| Check           | Result                                            |
| --------------- | ------------------------------------------------- |
| Lips on P, B, M | Closed on each one, 1.3 mm tighter than at rest   |
| Open vowels     | 7 mm on average, 13 at most, on a head of 230 mm  |
| Mouth and sound | The mouth leads by 50 ms, as people do            |
| Blinks          | 3 in 4 seconds, one of them on the change of gaze |

- Keep the values small. A jaw at 1 is a scream on most files.
- A blink shuts in 0.07 s and opens in 0.16, both eyes, every 2.2 to 5.5 s, one in eight double.
  Blink on a change of gaze or thought.
- Eyes jump, then the head follows. They never glide between two points. Add a tiny jump every
  second or so: still eyes look like glass.
- _Gate: a strip of 20 frames with the sound written under each. Mute it: can you tell where the P
  and the B are?_

The scripts are simple on purpose. For long dialogue, another language or real emotion, take visemes
from the voice model or from a phoneme aligner.

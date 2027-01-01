# Directing a film that code draws

The method in short: brief, facts, beat map, one still per shot, draft, film, mix. A skill for
motion design, if the agent has one, says more about 2D type. This file is about a picture that is a
3D set.

## The story fits in five lines

1. Who or what do we follow?
2. What does it want, or what is it for?
3. What gets in the way, or what is unknown?
4. What is the turn?
5. What is different in the last picture?

Example, a 36 s film with no word but its title. A diving bell goes down at night. It finds the dark
lighthouse of a drowned town. Its own lamp dies. The great lamp takes over, then windows and street
lamps answer. The bell goes back up dark.

A launch film has the same five lines, and the product is the turn. If line 4 is missing, it is a
turntable.

## The shot list

One row per shot, one idea per row. Write it before the set.

| Column                          | Example                                           |
| ------------------------------- | ------------------------------------------------- |
| Idea, as a verb                 | "The bell finds the lantern"                      |
| Size, lens, height              | Medium wide, 36 mm, level with the lantern        |
| Move                            | Push in 1 m over 4 s, at rest at both ends        |
| Hero, place in 16:9 and in 9:16 | Lantern right, bell left; lantern low, bell above |
| Light that is on                | Bell lamp only                                    |
| Sound that belongs to it        | Bubbles, winch stops                              |
| Ends on                         | The lamp touches the glass                        |

- **Hook in frame 0.** The hero is already lit, already moving, already large. No fade from black,
  no logo first. Many players take frame 0 as the thumbnail.
- **Alternate sizes.** Wide, detail, wide. Two shots in a row at the same size and angle look like a
  fault.
- **Five to eight shots in 30 s.** A slow story holds each shot 4 to 6 s, an ad 1.2 to 2.5 s.
- **The last shot is the longest**, and it is calm. Something small keeps moving in it.

Lens, height, framing and `checkCuts()` belong to `scenario-threejs-post-cameras`.

## The beat map

1. Measure the track: `node film_sound.mjs track music.mp3 --bpm 80`. It gives beats, energy per
   half second, and the largest rise.
2. **Shift the music, not the film.** Start the track so that its peak lands on the turn:
   `from = peak in the track - turn in the film`.
3. Place the turn and two or three other hits exactly on a beat. Put the remaining cuts near a beat,
   or a few frames before. In a study of 548 music videos, only 11 to 31% of the cuts fell on a
   downbeat.
4. Write every hit in `EVENTS` with the constant that moves the picture. The sound plan and the
   check read the same list.
5. Ask for a quiet bar before the peak. Silence and darkness together make the turn.

At 80 BPM a beat is 0.75 s, which is 22.5 frames at 30 per second. Compute times in seconds, then
round each cut once: `timeline()` does it.

## Moves, holds, titles

- Moves start and end at rest: `keys()` with the default ease has no speed and no acceleration at
  both ends. A machine or a camera on a crane may use `line` when the cut hides both ends.
- One thing moves at a time, or several things obey one cause.
- A frozen picture reads as a fault after about 0.4 s. In a hold, keep one slow sign of life: smoke,
  a chain that swings, a light that breathes.
- A title stays 0.5 s plus one second per 17 letters, and the camera is nearly still.
- Compose the title with the shot. Leave dark, plain space for it, in each format. Let something in
  the picture bring it in: here a beam of light sweeps over the lens and the words remain.
- Cap height: at least 2.5% of the frame height in 16:9 and 1.8% in 9:16. The title of the test film
  has 6% and 4%.
- Margins kept free of words in 16:9: 5% on each side and above, 7% below.
- In 9:16: 14% above, 35% below, 6% on each side. These are reported from the ad rules of one large
  network. Check your network's current rules.

## Two formats

Write one timeline and two camera tables. A crop loses the hero; a tall frame has other needs:

- Stack what was side by side. The bell goes above the lantern.
- Step back, or widen the vertical angle by 1.3 to 1.6, so the hero fills 60 to 80% of the width.
- Low angles win in tall frames. They give the sky a purpose.
- Keep the hero of one shot near the place where the hero of the next one appears.

## Light and set for film

- **Every light has a visible source or a reason**: a lamp, a window, the moon. A viewer accepts
  blue moonlight, never a glow on a wall with nothing near it.
- **Choose what stays dark.** Start with light on a third of the frame. In the shots before the
  turn, take light away.
- **Give a dark hero an edge.** Haze behind it, a rim from the back, or a reflection.
- Dust, bubbles and silt come from something that moves: a foot, a propeller, a hull. Drops that
  fall from nowhere look like snow.
- **Feet and wheels need ground that reacts**: a contact shadow, sand pushed aside, weeds, a wet
  edge. See `scenario-threejs-worlds`.
- A `1 / distance` glow never ends and puts a veil on the whole frame. Multiply it by
  `exp( -k * distance )`.
- A `PointLight` without a shadow passes through floors. Limit its `distance`.
- Glass, bubbles and silt write no depth, so a fog pass that reads depth erases them. Draw them
  after the fog, in a target that shares the depth.

## Machines

- **One curve drives the machine.** The rope length is the input. The drum turns by length / radius,
  each gear by the ratio of teeth, the load goes down by the same length. Measured on the first
  version of a winch with three separate curves: the drum turned five times too fast.
- **Teeth flicker near half a pitch per frame.** A wheel of 54 teeth near half a pitch shimmered.
  With 26 larger teeth, 0.16 to 0.40 pitch per frame, it did not. Slow down, or make larger teeth.
- Wheels: angle = distance / radius. Tracks: the lower run stands still on the ground.
- Starts and stops have mass: 0.3 to 0.8 s of ramp, then a small swing with decay.
- No part goes through another, in any frame, and none hangs in the air. Each part has an axle, a
  bolt or a contact. A pawl on a ratchet gets its angle from the outline of the teeth, then falls at
  its own pace: a snap shorter than one frame shows separate copies.

## Characters

- `scenario-threejs-characters` owns rigs and motion. For film, sample clips by time with
  `poseClip()`.
- A foot is planted by construction: the step number gives a fixed place on the ground. Contact
  times are then known, and drive dust, shake and sound.
- Path speed comes from the stride of the clip, or the feet slide.
- **Drawn style on twos:** hold the pose for two frames, but move the body and the camera on every
  frame. Pick the pose once per frame, never per moment, or two transparent figures appear.
- Before an action there is an anticipation, after it a settle: 0.2 to 0.4 s each.
- A face, hands or cloth close to the lens need a generated or scanned model.

## Sound

- Place an effect by its **attack**, not by the start of the file, which holds 0 to 1.4 s of
  nothing. `mix` measures it, and `film_sound.mjs peak hit.wav` prints it.
- A whoosh or a riser leads into the event: give it `"align": "peak"`, and its loudest moment lands
  there.
- Contact and sound within one frame.
- Four or five effects are enough in 30 s. Each one tells something the picture shows.
- One long bed for the place (sea, wind, room), filtered when the place changes: `lowpass` 420 Hz
  under water.
- Duck the music by 3 to 5 dB for 0.5 to 1 s under the hit that matters.
- If a click is lost under the tail of the sound before it, shorten the tail first.
- `mix plan.json out.wav` levels to -14 LUFS with a true peak under -1 dBTP, in two passes. A new
  mix over an old one, stem included, needs `--force`.

```json
{ "duration": 36, "lufs": -14, "peak": -1, "stem": "fx.wav",
  "tracks": [ { "file": "music.mp3", "from": 0.71, "at": 0, "fadeOut": 2.2 }, { "file": "sea.wav", "at": 5.2, "gain": -4, "lowpass": 420, "loop": true, "fadeOut": 0.5 } ],
  "effects": [ { "file": "plunge.wav", "on": 6.03, "gain": 4, "duck": 5, "duckFor": 0.9 } ] }
```

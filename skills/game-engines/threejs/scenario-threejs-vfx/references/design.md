# Design the effect before the code

Contents: [the brief](#the-brief), [phases](#phases), [shape, value, color](#shape-value-color),
[layer table](#layer-table), [what separates a good one](#what-separates-a-good-one).

## The brief

Five lines, written before any shader. They decide everything below.

1. **Message.** What the player must know: "this will hurt you there", "you hit", "this door is
   open". One sentence.
2. **Rule carried by the shape.** The radius of the blast, the reach of the blade, the width of the
   beam. What is drawn is what hurts.
3. **Where the eye goes.** One point per phase: the hand, then the head of the projectile, then the
   target.
4. **What it must never hide.** The outline of the target, the next threat, the interface.
5. **Budget.** How many at once, on which device, on the darkest and on the brightest set.

## Phases

Zero is the impact. Write the schedule in milliseconds and give each layer one phase.

| Effect      | Anticipation                                 | Action                      | Impact                                    | Dissipation                                 |
| ----------- | -------------------------------------------- | --------------------------- | ----------------------------------------- | ------------------------------------------- |
| Fireball    | -1500 to -250: ring, motes toward the hand   | -250 to 0: flight           | 0 to 60: contact light, rim flash, sparks | 60 to 300 fire, 300 to 1100 smoke, mark 7 s |
| Sword cut   | -250 to -80: pose only, no trail             | -80 to 0: strip of 160 ms   | 0 to 100: star, sparks, light             | to 550: puff, sparks fall                   |
| Lightning   | -60 to 0: thin leader                        | none                        | strokes at 0, 90 and 175                  | to 360, then steam                          |
| Splash      | none                                         | 0: contact                  | 0 to 370: crown rises (up 3.7 m/s)        | falls until 750, rings 2.6 s                |
| Healing     | 0 to 150: ring                               | 150 to 1000: veil climbs    | none                                      | to 1400: motes drift up                     |
| Portal      | sparks first                                 | opens in 450, one overshoot | 180: it can be crossed                    | closes in 250                               |
| Area attack | -1200 to 0: zone on the floor, fills until 0 | none                        | 0: the blow, zone gone                    | the blow's own                              |
| Beam        | charge of the cast                           | 0 to 80: starts             | while held: contact sparks and lamp       | 120 after the release                       |

- The peak falls in the first quarter of the visible life. The rest is erosion.
- Opening is slower than closing, except for a threat that must surprise.
- A hit stop of 2 to 4 frames (light) or 8 to 12 (heavy) freezes `fxTime`. Shake and interface run
  on real time, or the hit reads as lag. In a game, `scenario-threejs-games` owns the stop: 3, 6 or
  9 ticks, with flash and sparks on real time.
- At most three flashes of a large area in any second, all effects together. One bolt has three
  strokes, so it takes the whole second. See [techniques.md](techniques.md#lightning) for the area
  and the player setting.

## Shape, value, color

1. **Shape.** Freeze the peak frame and fill the effect in black. The kind of effect must read: star
   for a hit, arc for a cut, column for healing, cauliflower for a blast. If two outlines look
   alike, change the shape and keep the color.
2. **Value.** Give the light a dark neighbor: soot in the fire, a dark core in the portal, smoke
   behind the sparks. By day additive light has no headroom, and only the dark parts carry the
   shape. Keep white for the impact. A projectile that is already white leaves the impact nowhere to
   go.
3. **Color.** Last. One hue per side or per element, and the tone curve decides what is left of it:
   with ACES a hot orange turns yellow, with AgX it turns pastel, with Neutral it turns a pinkish
   red. Choose the colors with the final curve on.

Damage has sharp ends, high speed and gravity. Help has round ends, moves slowly and goes up. Keep
that contrast and a player reads the side with no color at all.

## Layer table

Sizes are radii in meters for a hero of 1.75 m. "Cover" is the alpha next to the light: 0 is pure
light, 1 hides what is behind. Lamp values are peak candela at night; by day about four times more.
All of it ran in the test fight and in [recipes.md](recipes.md).

| Effect             | Layer                                    | Size                           | Life                        | Count            | Cover                          |
| ------------------ | ---------------------------------------- | ------------------------------ | --------------------------- | ---------------- | ------------------------------ |
| **Projectile**     | Head and tail, one field                 | 0.19, tail 0.15 s of flight    | flight                      | 1                | 0.35                           |
|                    | Muzzle sparks                            | 6 to 15 mm wide                | 0.1 to 0.35 s               | 16               | 0                              |
|                    | Lamp at the hand                         | 8 cd                           | 0.3 s                       | 1                |                                |
| **Melee trail**    | Strip hilt to tip                        | blade                          | 0.16 s                      | 1                | 0.15 night, 0.35 day           |
| **Hit**            | Star of uneven rays                      | 0.5 to 1.4 long                | 0.1 s                       | 11               | 0                              |
|                    | Sparks along the blade's path            | 6 to 15 mm wide                | 0.13 to 0.45 s              | 46               | 0                              |
|                    | Puff                                     | 0.15 to 0.55                   | 0.55 s                      | 1                | 0.55                           |
|                    | Lamp, rim flash                          | 4.5 cd                         | 0.16 s                      | 1                |                                |
| **Explosion**      | Main blast                               | 0.5 to 1.45                    | 0.82 s                      | 1                | 1                              |
|                    | Smaller blasts born inside it            | 0.2 to 1.1                     | 0.6 to 0.7 s, +35 to 60 ms  | 3                | 1                              |
|                    | Smoke                                    | 0.35 to 1.05                   | 0.7 to 1.05 s, from +200 ms | 5                | 0.5                            |
|                    | Sparks                                   | 6 to 15 mm wide                | 0.2 to 0.8 s                | 110              | 0                              |
|                    | Chips, lit, with shadow                  | 14 to 50 mm                    | 2.6 s                       | 24               | opaque                         |
|                    | Shockwave                                | 3.2                            | 0.42 s                      | 1                | bends the picture              |
|                    | Lamp                                     | 28 cd                          | 0.7 s                       | 1                |                                |
|                    | Scorch, then dust ring                   | 1.05, then 1.25                | 7 s, then 1.1 s             | 1, 9             | 0.9, 0.6                       |
| **Magic cast**     | Ring of signs                            | 1.25                           | the charge                  | 1                | 0.35                           |
|                    | Motes toward the hand                    | 6 to 12 mm wide                | 0.26 to 0.38 s              | 90               | 0                              |
|                    | Orb in the hand                          | 0.015 to 0.135                 | the charge                  | 1                | 0.35                           |
| **Warning zone**   | Circle or cone on the floor              | radius of the damage test      | time left before the blow   | 1                | 0.75                           |
| **Healing**        | Ring                                     | 0.95                           | 1.4 s                       | 1                | 0.35                           |
|                    | Veil that climbs                         | 0.55, height of the body       | 1.4 s                       | 1                | 0.12, 4 times fainter in front |
|                    | Motes going up                           | 8 to 16 mm wide                | 0.5 to 1 s                  | 46               | 0                              |
|                    | Lamp at the hips                         | 2.2 cd, held for 0.8 s         | 1.4 s                       | 1                |                                |
| **Portal**         | Rim, tongues, depth, one field           | 0.65 by 1.05                   | as long as open             | 1                | 1 inside, 0.25 rim             |
|                    | Sparks along the tangent                 | 5 to 12 mm wide                | 0.3 to 0.7 s                | 60 per second    | 0                              |
|                    | Lamp in front                            | 16 cd                          | as long as open             | 1                |                                |
| **Beam**           | Core, halo, noise that runs along        | 50 mm core, 0.25 halo          | while held                  | 1                | 0.35                           |
|                    | Contact sparks, contact lamp             | 6 to 15 mm wide, 7 cd          | 0.1 to 0.4 s                | 100 per second   | 0                              |
| **Shield**         | Rim, line on the floor, ring of each hit | 1.2                            | while held, hit 0.4 s       | 1                | 0.2                            |
| **Fire and smoke** | Flame sheet, loop at 30 fps              | 0.6 to 0.95                    | endless, fades in 0.15 s    | 1 per fire       | 0.2 night, 0.6 day             |
|                    | Smoke above                              | 0.35 to 1.05                   | 1 to 3 s                    | 3 to 5 alive     | 0.3 to 0.5                     |
|                    | Embers                                   | 6 to 15 mm wide                | 0.6 to 1.3 s                | 10 alive         | 0                              |
| **Water splash**   | Crown, one sheet of water                | 0.5 to 0.75                    | up / 4.9                    | 1                | refracts                       |
|                    | Drops                                    | 6 to 19 mm wide                | 2 up / 9.8                  | 90 to 210        | 0.5                            |
|                    | Rings in the water's normal              | travel at 1.15 m/s             | 2.6 s                       | 1, then 10 small |                                |
| **Lightning**      | Core and branches                        | 24 mm core                     | strokes of 55, 40, 50 ms    | 1 + 7            | 0                              |
|                    | Halo on the smoothed path                | 0.55                           | same                        | 1                | 0                              |
|                    | Light on the set                         | 50 cd, plus a cool directional | same schedule               | 1 + 1            |                                |
|                    | Sparks at the foot                       | 6 to 15 mm wide                | 0.14 to 0.5 s               | 60               | 0                              |
| **Dust**           | Puff under a foot                        | 0.16 to 0.62                   | 0.75 s                      | 1 per step       | 0.6                            |
|                    | Ring on the floor                        | 0.34 to 1.25                   | 0.95 to 1.25 s              | 9                | 0.6                            |

Draw order (`renderOrder`), which holds inside one scene. Main scene: floor marks 1, water 7, drops
8, portal 9, veil and trails 11 to 13, comet and shield 12, beam 13, sparks 14, bolt 16. Half-size
pass, always over the main scene: dust 8, smoke 9, flame 10, blast 12.

## What separates a good one

- The set answers: lamp on the wall, mark on the floor, dust, ripples, chips that bounce. Without it
  the effect looks pasted onto the picture.
- The volume grows on the attacker's side of the target, never over it.
- An explosion is 3 or 4 blasts of different ages that start inside each other. One alone is a ball,
  and far-off satellites read as several balls.
- Growth follows a logarithm: half of it in the first sixth of the life. An ease-in-out looks like a
  balloon.
- Things erode. A layer that fades evenly turns to gray haze.
- Speeds are spread with `r * r`: most sparks are slow and a few go far. Equal speeds draw a ring.

# How plants answer the wind

E, O, S, K, C: as in [causes](causes.md). The wind itself, its speed by hour and its gusts carried
over the land, is the page `wind` of scenario-unreal-atmosphere. This page owns what each kind does
with it. A living place is judged by this in its first second.

## What is true

| Kind                                | Light, 2 to 4 m/s                                | Fresh, 8 to 11 m/s                                                                | Strong, 14 and more                      | Its period                                                                         |
| ----------------------------------- | ------------------------------------------------ | --------------------------------------------------------------------------------- | ---------------------------------------- | ---------------------------------------------------------------------------------- |
| Great broadleaf, 15 to 20 m         | Leaves and twig ends; trunk and boughs still (S) | Boughs rise and fall, each for itself, 0.3 to 0.6 m on a crown of 14 m (O, films) | The whole crown leans and comes back (S) | Boughs 2 to 4 s, over a swell of 7 to 9 s (O, films); a sycamore's trunk 3.8 s (S) |
| Conifer, 15 to 25 m                 | The tip only                                     | The top draws an oval, boughs nod                                                 | The whole stem bows                      | 2 to 4 s; slower with height squared over trunk (S)                                |
| Birch, larch, small trees           | Hanging twigs stir                               | The whole tree sways (S), twigs stream to one side                                | The stem bows and stays bowed            | 1.5 to 3 s (K)                                                                     |
| Reeds, wheat                        | Heads nod                                        | **Waves run over the stand** (S), dark and light bands                            | It lies down, and lifts between gusts    | 2.5 s and more from band to band (O, films)                                        |
| Meadow                              | Heads stir, blades hardly                        | Waves some meters long that travel                                                | Pressed flat, flashing                   | 1.2 to 4.4 s (O, films)                                                            |
| Under 0.3 m, in the lee of the rest | Still                                            | Trembles in gusts                                                                 | Shakes                                   | Under 1 s (K)                                                                      |
| Ivy on a wall, moss                 | Still                                            | Leaves turn, the stem never                                                       | Leaves flap                              | None: it is held                                                                   |
| A bough under snow                  | Still                                            | Nods little and late                                                              | Lets its snow go                         | Slower: it weighs more (K)                                                         |

- **Neighbors move partly together, never as one and never at random**: the front gives the common
  part, each plant's own weight the rest.
- Damping: a broadleaf in leaf 8.6 % of critical, bare 3.9 %; bare it beats a fifth faster (S). It
  comes back in two or three swings, not ten.

## Why an engine's plants stand still or shake

Read in the source of Unreal 5.9's Dynamic Wind in its force mode, the default (S).

| Seen                                                                                                                      | Cause                                                                                                                                                                                                                                                                                 | Mend                                                                                                                                                    |
| ------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **The whole meadow moves as one**                                                                                         | Under the global wind the plants of a mesh share **eight** motions, one a slice of 45 degrees. The global wind has no place in it, so no front can travel                                                                                                                             | Give a velocity volume round the eye: a plant under it gets a state of its own                                                                          |
| **Small plants are frozen a few meters off**                                                                              | Bones are not updated under a share of the screen, 0.1 by default: about **25 times the plant's radius**. A tuft of 0.4 m stops at 10 m                                                                                                                                               | `r.Skinning.DefaultAnimationMinScreenSize` lower, or the component's own                                                                                |
| **Boughs flicker and never swing**                                                                                        | Frequencies far over the wood's. Without the radius of its wood in the asset, a plant takes an authored ramp: a great oak's branches came out at 1.7 to 3.4 Hz where true boughs swing in 2 to 4 s, a tuft at 4.4 (E, from the bones' dump)                                           | [Each branch its own beat](#each-branch-its-own-beat)                                                                                                   |
| **A storm bends no more than a breeze**                                                                                   | One fixed speed and an amplitude of 1 at most. That is a rule of the parametric mode, where time times speed scrolls a texture                                                                                                                                                        | Force mode takes the **air's own speed**, in m/s, and it may change freely. Amplitude stays at 1                                                        |
| A light wind looks like a strong one, smaller                                                                             | The same: a strong wind damped keeps a strong wind's rhythm                                                                                                                                                                                                                           | The same                                                                                                                                                |
| **A reed bed, a tuft tilts like a board**                                                                                 | The stand is one rigid part, or several, hung on a stem of a few centimeters: it can turn, it cannot bend                                                                                                                                                                             | [A stand on a chain](#a-stand-on-a-chain)                                                                                                               |
| **Shoots of a thicket shake, frantic, 4 times a second and more**                                                         | The wood's radius was read from the bark each bone carries. In a thicket a bone at the foot carries its neighbors' twigs: a shoot of 1.5 cm was read 6.7 thick by the middle and 36 at its foot. A stiff shoot beats fast, and the push had to be raised to 1.9 to move it at all (E) | [Thickness by the nearest wood](#each-branch-its-own-beat), and the two refusals below                                                                  |
| **An old tree's limbs wave like tentacles**                                                                               | It was grown outside the step that weighs the plants (a lab, a tree given another foot): it takes the whole push and no radius. Its twig ends went 2.2 m at 10 m/s, its limbs 0.3; its twin, weighed, 0.23 and 0.03 (E, worked out)                                                   | Weigh **where a plant is stood**, not only where it is grown: the function that stands a lone plant weighs it first                                     |
| **Boughs move, the leaves on them stand still**                                                                           | Two matters on one tree, and only the wood's knows the wind: the leaves wore the library's own, recognized by a name they never had (E)                                                                                                                                               | Sort by what is **not wood**, never by the leaf's name; then read back each slot and refuse one that takes no offset                                    |
| One spray hangs still in the air while its bough goes                                                                     | The exporter found it no bone and left it on the root. A leaf in some 3,800: seen near, never the cause of a whole still crown (E)                                                                                                                                                    | It rides the nearest bone of its branch, or of the branch that bears it; an export that leaves one unbound **fails**                                    |
| **One great tree stands still among trees that move**                                                                     | It was stood by hand or by a script on a plain skeletal actor. The wind reaches a plant only through the **transform provider of an instanced skinned component**; a skeletal actor has no such word, whatever its bones hold (E: every number of the plant's wind was sound)         | Stand every lone tree on an instanced skinned component that wears the provider, with an unseen body for its trunk. [Its check](#one-tree-stands-still) |
| **One great tree's leaves run, a wave rolls through its crown, its foliage smears, while the wood round it hardly stirs** | The tree has no skeleton, its matter moves it. How far its parts go was the bare push worked out for its neighbors, whose crowns shelter themselves; and its shader put the place and the time in one sine, which is a wave that travels (E, two films)                               | [One wood, one wind](#one-wood-one-wind)                                                                                                                |
| Leaves shiver in a storm and stand dead in a breeze                                                                       | Flutter is pushed by the square of the speed: one amplitude cannot serve both                                                                                                                                                                                                         | Two numbers: 1.5 at 2 m/s and under, 0.2 at 8 and over, its beat slower in a light air (C). It stays nothing in still air                               |

## Giving each plant its own gust

- The volume's push **adds** to the global wind's: squares add, not speeds. Give all plants the
  lull; give the volume the root of (gust squared less lull squared).
- A plant with nothing in the volume goes back to the shared motion after a few seconds. Never let
  the volume fall to zero, and lower `DynamicWind.ExternalVolume.SpeedThreshold` (3 m/s by default)
  under what it holds.
- States are counted by mesh (`DynamicWind.MaxActiveInstances`, 256). When they are all taken the
  others keep the shared motion, with no word in the log. A grass has a handful of bones and may
  have thousands of states; a great tree has thousands of bones: count bones, not plants.
- Outside the volume there is no gust. Its side is chosen by what still moves on the screen.
- Pulses and bursts of the same system travel at 10 m/s at least: too fast to be the wind.

## Each branch its own beat

- **One law for all that has no known radius: 1.45 Hz over the root of the length in meters** (K:
  slender things of one matter grow alike). A trunk of 16 m 0.36, a bough of 6 m 0.6, a twig of 0.4
  m 2.3, a cane of 2 m 1.0, a tuft of 0.3 m 2.6. Trunk and branch take the same ramp: base and tip
  frequency 1.45, length variation 0.5, limits 0.2 to 5 Hz.
- **The engine reads the radius of the wood when the asset holds it** (`AuthoredBoneStructure`: a
  length, a radius at each end) (S). An exporter that leaves it out gives no warning. It needs no
  second growth: take each vertex to the bone that carries it most, and the radius is the middle of
  their distances to the branch's line. About half the bones find one; the others keep the law (O).
- **Thickness by the nearest wood**: each triangle of bark goes to the stretch between two bones it
  lies along; a stretch of tube is as thick as its bark's area over its length and a turn (area / (2
  pi length)). A bent stretch is not read thicker, as it is by a distance to its chord. Keep the
  lesser of the two readings on a branch, the bark's distance on a trunk, and the middle of three
  stretches in a row: one read thin is a hinge, stiffness goes by the fourth power. Every stretch
  then has its radius, where half had none (E: a blackthorn 49 % to 97 %).
- **Refused, before the engine opens and again when the plant is weighed**: branches of over a meter
  that beat more than 2 times a second by the middle of their class of length (1 to 2 m, 2 to 4, 4
  to 8, over 8); a share of the push past 1. Both say the same thing: the wood is read thicker than
  it is. **Its sizes are mended, never its push.** A stand on a chain is not asked: its stem is no
  branch.
- **Limbs hardly bend; motion adds up toward the twigs.** Judge it from the foot up, not joint by
  joint: the sum of all the bends under a point. A great oak at 10 m/s held: limbs over 8 cm from
  line to bark 0.03 m, twig ends 0.23 (worked out), before the gust.
- The engine's sum is a bare beam's under its load: a trunk of 14 m came out at 1.7 Hz, a true crown
  in leaf at 0.3 to 0.5. A calibration of 0.22 brings it there; the branches' squeeze is then set so
  that both roads agree: boughs 0.5 to 0.8 Hz, twigs 1.3 to 4 (O).
- **A slower beat bends further**: the bend goes by the inverse of the frequency squared. Divided by
  four, boughs went from a tenth of their length to all of it, on paper (O). So never state a
  plant's share of the push: **state how far its end goes** in a wind of 10 m/s held, as a share of
  its length (a bough 0.18, a stand 0.22), and work the share out from the plant's own sizes. It
  holds whatever a mesh made of open cards is thought to weigh.
- Snow on a spray: eight times the leaf's weight and under half the way. Moss and climbers: a
  hundredth and less, they are held.

## A stand on a chain

- Merge the leaves into the one mesh and hang it on a **chain of four bones up its height**, each
  vertex carried by the two bones it stands between. Foot still, head free. It costs the bones the
  rigid stand had already.
- Not a bend in the material: it would be a second wind, know nothing of a body that pushes through,
  and be paid by each pixel of each blade.
- Each stand has its own state, so the front runs through them: that is the wave over the meadow.
  One stand is a step of the wave: under a meter wide for waves of some meters.
- The grower's stem must be measured before the leaves are merged over it: a bare needle is hidden
  from every later check.

## What was seen

One plot, fixed eyes, ten seconds and more to settle. How far a thing goes is read from end to end
on squares of 40 pixels of a picture 960 wide, **inside one plant's own outline** (E).

| Kind                                                              | At 10 m/s                                                                                                           | Verdict                                          |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| Reeds, rushes on a chain of bones, 5 to 10 m off                  | They bend, each clump for itself, up to 5 pixels at 18 m/s; at 3 m/s under a fifth of a pixel, in still air nothing | Bend: yes. Too still in a light air              |
| Young oaks of a wood, behind                                      | 0.3 pixel in the middle, 1.9 for the tenth that moves most; 0.1 at 3 m/s; nothing in still air                      | They move, a little; dead in a light air         |
| One broadleaf seen through a long lens                            | The whole crown swings slowly, 17 pixels                                                                            | Yes                                              |
| Short meadow at eye height                                        | Blades move in the first meters; past them the meadow is still                                                      | **No**                                           |
| The same from 15 m above                                          | 0.04 pixel: nothing                                                                                                 | **No wave is seen**                              |
| A small flower at 1 m, among stones                               | Nothing                                                                                                             | Not proven                                       |
| A giant tree made of static meshes, moved by its matter, at 6 m/s | 28 times the change a frame of the wood beside it; 1.18 once mended                                                 | Mended: [One wood, one wind](#one-wood-one-wind) |

- **A tree with no skeleton is not in the plants' wind at all.** Ask of each great tree how it is
  laid before judging its numbers. Its matter can carry it (an offset that grows from the fork), if
  the material is given the air's speed **in fair weather too**, and not by the weather alone: under
  a blue sky it would read a speed of zero (S).
- **Price**, eye turning, 131,000 instances, each state read twice: gusts off 10.0 and 10.1 ms of
  the card; a box of 384 m 10.8 and 10.9; 192 m 10.7 and 10.8; 96 m 10.5 and 10.5. Memory: 150 to
  250 MB more at 384 m (E). Most of it does not depend on the box.

## One wood, one wind

**A stranger sees the one tree that is not of the wood.** So a tree moved by its own matter goes as
its neighbors **are seen** to go. It has no beat (how often a part swings) and no way (how far it
goes) of its own.

- **The beats are the neighbors'**, from the engine's own sum on the bones of the kinds that stand
  beside it (length, radius, mass, leaf area).
- **The ways are the neighbors' in a film, never in the sum.** The sum is the bare push; a crown
  shelters itself, and what stands far has the lull alone (how much is due to each was not told
  apart). Oaks whose patches should have gone 4 to 8 cm at 6 m/s went 0.1 to 0.4 in the picture (E).
  A giant given the sum changed the picture 28 times as much as they did. So one number stands
  between the two, _how much of the sum is seen_: 0.05 here. It is measured again for another wood.

| Part             | Its beat a second                                                                           | Its way, each way at 10 m/s (oaks of 9 to 15 m, by the middle one, as seen)      |
| ---------------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Twig, 0.8 to 2 m | The neighbors', within a fifth: 1.31                                                        | Theirs, within a fifth: 0.28 cm a meter                                          |
| Leaf             | **No leaf of a skeletal tree moves by itself: it goes with its last shoot.** The same: 2.42 | Theirs: 0.14 cm                                                                  |
| Bough, 2 to 8 m  | Slower than theirs (0.83): 0.71                                                             | At most theirs (1.6 cm), at least a third: 1.1. An old tree's boughs are heavier |
| Limb over 8 m    | Slower than theirs (0.5): 0.33                                                              | The same: 0.6 for their 0.9                                                      |

- **No wave runs through a crown.** `sin(k.x + w.t)` travels, however slow it is and whatever its
  length. Write `sin(k.x) * sin(w.t)`: the pattern stands, each bough swings in its place, against
  its neighbor. Three patterns with three beats mix so that no two boughs go alike. Each leafy end
  keeps a phase of its own, drawn from its foot.
- **The blur is the movement's.** Leaves two pixels wide that cross by one or two pixels a frame
  leave a temporal upscaler no history: it shows one frame at low resolution. Look at the velocities
  once (the engine asks the offset again at the previous time, so a shader that reads the engine's
  time is right; one fed a clock of its own is wrong), then mend the movement. The movement mended,
  the smear was gone, with no setting of the upscaler touched (E).
- The push is the speed squared, as the plants'. A beat never follows the wind's speed in a shader
  that multiplies it by the time: when the wind changes, the phase leaps and the leaves run.
- Neighboring leaves share a phase over more than their own reach: 3 cm of way on a pattern of 35 cm
  tears a leaf; on 1.6 m it does not (C).

**What refuses it, offline**: a twig or a leaf over a fifth away from its neighbors as seen; a bough
or a limb faster or further than theirs, or under a third of it. Then **the shader's own text is
played in numbers**: it moves nothing when all its ways are zero (no number hidden in it), and over
lines through the crown its movement goes no more one way than the other (0.00; the wave that was
seen gave 1.00; 0.15 at most).

**What only a film judges**: the ratio itself. The eye still, at the player's place, the tree and
its neighbors at about the same distance in one picture, twenty frames at least. The mean change of
a pixel from a frame to the next, in a box inside the crown over boxes inside the neighbors:
**between 0.5 and 1.3**. Under it the tree is dead, over it one sees it first.

- **Put aside the frames where the eye moved and those that repeat.** What the eye moves it moves
  everywhere and hides the fault: the same film said 3.7 over all its frames, 28 over those where
  the wind alone moved.
- Read beside it the fine detail of the crown over its contrast: 0.79 of the neighbors' where it
  smeared, 0.93 once mended.
- **What the mended tree gave**, 120 pictures: 1.18 from a frame to the next, 1.2 to 1.4 over longer
  steps (E).
- When the ratio is out, multiply by its inverse the one number (how much of the sum is seen), never
  a part by hand.

## One tree stands still

Ask **what draws it** before asking what is wrong with it. A day went into the bones and the weights
of a sound oak that stood a few meters from the still one.

1. **Swap the mesh** of the component you believe it is, and look at the picture, not only at the
   number. The tree in the picture did not change: it was another object.
2. List every component whose bounds cross the line of sight, of **every** class, by position. A
   search by the plant's name misses the tree made under another name.
3. Read on that component the provider, then the bones.
4. **The check, on any map**: list the skinned components whose mesh was grown with wind data and
   that wear no provider: each one is refused. Then film each living plant alone, the others hidden,
   ten seconds at 10 m/s: under 0.2 pixel in the middle of its outline, at 15 m on a picture 960
   wide, it is refused too. The list finds the cause, the film finds what the list does not know.

## Filming it

- **Never a share of the whole picture**: it counts the neighbors. A great tree stood dead still in
  a film where "a third of the picture moved" (E). One number a tree, inside its outline, one a
  part: trunk, limb, bough, twigs. Clouds and water move too: leave them out.
- **Open one picture of each film before reading a number.** Eyes set by _near such a plant_ hung
  high over the land and looked at the sea, and the measure gave the sea a period like any other
  (E).

- Judge by a **slit**: one line of the picture, stacked over time. A still plant is a straight
  thread; a flicker is a hatching; a swing is a wave; a front is a slope across all threads. Put a
  true film's slit beside.
- Hold the speed, never the clock. Wait 8 to 16 s after a change: states settle.
- Three winds at the same eyes: still, light, fresh. The fault of one is hidden in another.

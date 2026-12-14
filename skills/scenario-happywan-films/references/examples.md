# Prompts that ran

Five prompts, word for word apart from spelling, each with its parameters and what came back. Copy
their structure, not their content. Reference lists are shown as counts: pass asset ids from
`upload_asset`.

## A. Reference-to-video with dialogue, 20 seconds, three shots

`taskType: "reference"`, `aspectRatio: "16:9"`, `duration: 20`, `resolution: "1080P"`, three images.
All shots came back in order with the characters on model.

```text
A 20-second scene from a live-action feature film. 35mm anamorphic wide-angle lens, fine film grain, real motion blur. The same woman throughout.

The courier is the woman in Image 1: the same face, freckles and warm brown eyes, platinum-white hair in a very long bubble braid ponytail tied with small black bands that swings and whips behind her, a long orange-red vermilion wool coat with a plain collarless neckline and no hood, black ice skates with long thin steel blades. She is joyful and fearless.

The clerk, his desk and the board world are in Image 2: a tall, thin creature with smooth moss-green skin, a long neck, a small head, dot eyes and a wide soft mouth, in a mustard cardigan and narrow tie, sitting behind a retro-futuristic 1960s desk of curved walnut and cream enamel with a rotary telephone, a brass pneumatic tube, a round green-phosphor monitor, an amber desk lamp and stacks of paper. The world around him is silent and windless: an endless checkerboard floor of polished cream and deep green stone under a soft warm gray sky, with cream stone cubes the size of houses hanging motionless in the air.

The fan bird is in Image 3: a plump bird the size of a small car with cobalt-blue and cream striped feathers, a long curved coral-red beak, a crest of three yellow feathers, long thin legs trailing behind, and a round brass-caged fan spinning where its tail should be.

SHOT 1, 0-7s, fast continuous action, the camera low and always moving.
0-3s: it opens mid-action. A mirror-flat flooded plain under a solid yellow and orange sky, the water like liquid gold. The courier speed-skates straight across it, laughing, a fan of white spray off her blades, her bubble braid whipping behind her, a fan bird gliding beside her. The camera races low behind her. Ahead a lone stone doorway stands in the water, and inside it is the checkerboard world.
3-5s: the fan bird flies through the doorway first; she crouches and leaps after it and the camera flies through with her. The yellow sky snaps to soft gray.
5-7s: she lands on the checkerboard, the spray that followed her falls as a short rain on dry stone, her blades shriek and she slides sideways only a short way, two squares, to a dead stop as the camera skids past her low on the floor. Sudden silence. She straightens and looks up at the hanging cubes.

SHOT 2, 7-10s, cut. A huge wide view of the board world like an enormous empty room. She is already walking in small, careful, clicking steps on her blades, never gliding, toward the distant desk and its amber lamp. The camera dives down from among the cubes and follows low behind her.

SHOT 3, 10-20s, one continuous take. Cut to a two-shot at the desk, eye level, shallow focus, lamp light warm on both faces, the camera pushing slowly in. She stands at the desk, dripping. The clerk keeps stamping papers, then looks up over the monitor.
The clerk says, in a dry, unhurried voice: "Oh, you are late."
The courier shrugs, a little out of breath, and answers with a small smile: "I was waiting for the model release."
15-16s: the clerk brings the stamp down hard on a letter. The thud rolls outward: square after square of the checkerboard flips over in a wave racing from the desk to the horizon.
16-20s: fast and playful again. The camera pulls back and rises. Every hanging cube unfolds like a cardboard box and flocks of fan birds in cobalt, coral and yellow pour out, whirring, and fly away past the lens in every direction. The courier spins around laughing, braid flying, as the birds stream over her and the clerk calmly goes back to his papers.

Light and grade: the water world saturated yellow and orange, soft and even. The board world cream, deep green and walnut in soft shadowless daylight, the desk lamp the one warm light, the vermilion coat the single strong accent. Gentle contrast, real photographic textures, natural skin, wool, feathers and stone.

Sound: blades hissing across water, spray, the whirr of the fan bird, her laugh. Then silence on the board: blades shrieking on stone, dripping, clicking steps, the hum of the monitor, the spoken lines clear and in sync with the lips, the thud of the stamp. Then the rolling clatter of flipping squares, cardboard unfolding, hundreds of whirring fans and her laugh. No music.
```

## B. Edit: swap one person

`taskType: "edit"`, `resolution: "720P"`, the 20 second source in `referenceVideos`, one image. No
`duration`. Only the woman changed. Note the shape: one sentence for the change, the new subject,
then three paragraphs of what must stay.

```text
Edit Video 1. Replace the woman in the red coat with the woman in Image 1, in every shot, and change nothing else.

The new woman: the same face as Image 1, with freckles and warm brown eyes, and platinum-white hair in a very long bubble braid ponytail tied with small black bands, with loose face-framing white strands. The braid hangs down her back and swings, whips and lifts with her movement like real hair. She wears the coat from Image 1: a long wool coat in a dark, deep crimson red that shades as a soft gradient into a very dark oxblood, almost black-red, at the hem and the ends of the sleeves, with a plain collarless neckline and no hood. Black ice skates with long thin steel blades.

Keep exactly the same performance, timing, body movement, positions, expressions and lip movement as the original woman: skating across the golden water and through the stone doorway, the short slide onto the checkerboard, the careful clicking walk to the desk, leaning on the desk, smiling and speaking, then looking up as the cubes unfold.

Keep everything else exactly as in Video 1: every cut, the camera moves, the framing, the lens and film grain, the yellow water world, the checkerboard floor and hanging stone cubes, the green clerk in his mustard cardigan and his desk, the fan birds, the flipping squares, the cardboard boxes, the light and the color grade.

Keep the original sound and dialogue. The clerk says, in a dry, unhurried voice: "Oh, you are late." The woman answers with a small smile: "I was waiting for the model release." Her lips stay in sync with her line. No music.
```

## C. Illustrated style from style images, one take, 20 seconds

`taskType: "reference"`, `aspectRatio: "16:9"`, `duration: 20`, three images: the scene with its
characters, and two style samples. The style held for the whole clip.

```text
A 20-second hand-painted 2D animation that looks like a children's picture book come alive. Every frame is watercolor wash mixed with grainy, rough-edged colored pencil on white paper, exactly in the hand of Image 2 and Image 3, with lots of empty white paper, soft uneven edges, a gentle boiling wobble in the pencil lines and visible paper grain. Image 1 shows the scene and the characters. Animated on twos, like traditional animation. No outlines around the washes, no 3D, no gloss.

Characters: the walking hill from Image 1, a rounded yellow-green hill with one small sleepy sketchy dot eye, standing on four very thin pencil stick legs, carrying its own little landscape on its back: two trees with a square crown and a pill-shaped crown on thin trunks, an orange trumpet mushroom, a striped cone mushroom, grass drawn as three short lines. The rider from Image 1: a tiny black creature with sketchy dot eyes, no mouth, small triangle ears, thin stick legs and a little red scarf.

0-4s: it opens on three hills asleep on the white page, breathing slowly, pencil lines wobbling. The tiny black rider is already climbing up the side of the middle hill and reaches the top. A watercolor drop falls from above and lands on the hill with a soft bloom of yellow.
4-8s: the hill's dot eye blinks open. It yawns, the trees on its back shake, and four thin stick legs unfold from underneath, drawn in by a quick pencil line. It stands up, wobbling; the rider grabs a tree trunk, scarf flapping.
8-14s: the hill walks from left to right across the page in slow, heavy, funny steps while the camera tracks sideways with it. Each footstep leaves a small wet teal watercolor puddle that spreads into the paper. Behind it a second and third hill wake and stand up too, and a tiny bird drawn in three pencil strokes lands on the pill tree.
14-18s: the hill reaches a blank white part of the page. It stops, looks, then steps forward, and wherever its feet land new landscape blooms out of the paper in wet washes: more square and diamond trees, striped mushrooms, a blue pond.
18-20s: wide view. A line of walking hills crosses the freshly painted page toward the horizon, the rider waving its scarf from the top of the first one.

Palette: yellow, lime green, teal, blue, orange and one small touch of red. No pink. No detailed flowers. No text.

Sound: soft paper and pencil scratching, wet brush sounds, small wooden footsteps, a sleepy yawn, a light playful tune on ukulele, clarinet and glockenspiel that picks up when the hill starts walking.
```

## D. Music video driven by a song, 30 seconds

`taskType: "reference"`, `aspectRatio: "1:1"`, `duration: 30`, ten images, one audio. The song was
kept as the soundtrack and seven people stayed on model. Do not copy the lip-sync parts: the prompt
asks for perfect sync and extreme close-ups of the singer's mouth, and the sync was judged poor. For
a new music video, keep the soundtrack sentence and the cast rule, and replace sung close-ups with
movement.

```text
A 30-second surreal music video, photorealistic and cinematic, shot like a feature film on 35mm anamorphic lenses with fine film grain. The whole video is cut to and driven by the song in Audio 1: every cut, camera move and dance accent lands on its beat, and the lead singer sings its words with her lips in perfect sync. Use Audio 1 as the soundtrack exactly as it is, from its first beat to its last hit, with no other music, no dialogue and no added sound effects.

CAST
The lead singer is the young woman in Image 1: early twenties, an ordinary real person with freckles, light brown hair in about forty very long thin braids with colored beads, some tied in a high knot. She wears a bulky, boxy, geometric jacket with huge padded shoulders in wide butter-yellow and purple stripes, a cream roll-neck, purple shorts, very long yellow-and-purple striped stockings with a cobalt top band, and big chunky cobalt-blue platform boots. She is the star: she is in almost every shot and she is the only one who sings.
The dancers, all deadpan and completely serious while they dance:
Image 2: the very tall thin man with a mustache in a butter-yellow gingham suit with two quilted spheres at the knees and a small cream bowler hat.
Image 3: the woman with a long black braid under a huge cream cloud hat with long striped wool rain, in a cobalt suit printed with clouds and yellow rain boots.
Image 4: the white-haired older woman in a coat made of colorful patch pockets, with striped knee socks and red clogs.
Image 5: two dancers, the red-haired young man with glasses in huge red-and-cream striped tent trousers and a cobalt jacket with giant yellow buttons, and the gray-haired woman in a scalloped felt cape shading from coral to cobalt with a striped cone hat and zigzag tights.
Image 6: the young woman with short dark curls in a dress and tall hat made of wool pom-poms in bands of color, with yellow boots.
Keep every person's face, body and outfit exactly as in their image for the whole video. Nobody appears twice in one shot, nobody swaps outfits, and no extra people appear.

WORLD
One old house with three rooms. Image 7: the great hall, a vast wood-panelled ballroom with a painted cloud ceiling, chandeliers, tall windows, a moss floor, giant felt tulips, quilted mushrooms and a coral carpet. Image 8: the sofa room, with a huge lilac velvet sofa, a quilted mushroom side table, a floor lamp, and one small ordinary Sphynx cat, a hairless pet cat of normal size. Image 9: the corridor, with striped wallpaper, doors of every size, a moss-and-tile floor, a coral runner and giant pom-pom seed heads.
The object in Image 10: a strange old walnut radio-like machine on four small legs, with a glowing amber dial, colored knobs, piano keys, a brass horn, a crank, aerials and the word scenario with its stacked-diamond mark across the front. It is where the music comes from. Keep the word scenario correctly spelled and steady whenever it is in view.

LOOK
Low-key cinematic light: warm tungsten lamps and chandeliers against cool green-teal shadows, soft dusty daylight from the windows, muted but rich color, the costumes as the bright accents. Hyper-dynamic camera throughout: fast whip pans, speed ramps, sudden crash zooms, low floor-level tracking, the camera flying through doorways from room to room. Extreme, exaggerated wide-angle perspectives: boots and hands huge in the foreground, rooms stretching away behind. Asymmetrical, off-center compositions with diagonal lines, never symmetrical, never centered. Real motion blur. It opens directly on action, never on an empty or black frame.

SHOTS
0-3s, sofa room. It opens on an extreme close-up of the scenario machine on the moss: a hand with beaded braids swinging beside it turns the coral knob, the amber dial glows and the brass horn trembles as the first beat hits. Crash zoom out and whip up to the singer's face.
3-7s, sofa room. Extreme close-up of the singer singing the first line straight into a wide-angle lens a few centimeters from her face, braids and beads swinging across the frame, her mouth and eyes sharp. The camera swings round her to a low wide shot: she drops onto the giant lilac sofa beside the small Sphynx cat, still singing, one huge cobalt boot stretched toward the lens. The cat looks at the camera, unimpressed.
7-11s, corridor. On a beat the camera flies backwards out through the door into the corridor at floor level, and she strides after it down the coral runner, singing the second line, her boots enormous in the foreground. Doors of every size fly open on both sides in time with the beat and the dancers step out one by one: the gingham man folding out of a tiny door, the cloud-hat woman, the pocket-coat woman, the tent-trousers man.
11-13s, corridor to hall. A speed-ramped whip pan follows them as they all burst through the big doors into the great hall.
13-21s, great hall, the chorus. The singer is in front on the coral carpet, off-center, singing the chorus with big confident gestures, and the six dancers behind her among the giant tulips and mushrooms perform one tight, stiff, perfectly synchronized routine with deadpan faces: sharp arm angles, knee bounces, a spin on every fourth beat. The gingham man's knee spheres bounce, the wool rain swings, the tent trousers sway like bells, the pom-poms shake, the cape flares. The camera never stops: a low orbit around the group, a rise up past a chandelier to look straight down on the formation, a dive back down between two giant tulips to her face. Every time the song sings the word Scenario, cut to an extreme close-up of her mouth and eyes singing it, with a crash zoom.
21-26s, great hall. Fast cuts on the beat, each from a strange angle: from the floor looking up past the knee spheres; through the wool rain of the cloud hat; the pocket-coat woman pulling a felt tulip from a pocket and tossing it; the Sphynx cat sitting on a quilted mushroom watching; the singer spinning so her forty braids fly out in a wide circle around the lens.
26-30s, great hall. The dancers lift the singer onto a giant quilted mushroom. The camera rushes in low from far across the moss, past the scenario machine in the foreground with its dial glowing, up to an extreme close-up of her face as she sings the last word and the final brass hit lands. She holds the look into the lens; behind her the six dancers freeze in one pose, the cat beside the machine. Hold.
```

## E. Blockout video plus voice clips, 35 seconds

`taskType: "reference"`, `duration: 35`, ten images, one video, three audio, run on Prime. The film
followed the blockout shot for shot. The voice mapping under HOW TO USE THE AUDIO did not work: the
voices were the model's own. The job ran at 4:3 although the prompt says square: the parameter won.

```text
MOTH RODEO. A 35-second live-action photoreal science-fiction comedy short, square format, shot like a real film on real sets: natural soft sunlight in open space, believable materials, gentle film grade, no glow, no lens flares, no bloom, no storm, no sea, no water.

WHO AND WHAT (match the reference images exactly, in every shot):
- Ines, the head gardener, is the woman in Image 1: mid-sixties, white braided crown, cream quilted vacuum suit with a huge pomegranate-red quilted petal ruff, rope-wrapped cork boots, clear glass bubble helmet. Her voice is Audio 1: a dry German accent.
- Teo, the junior gardener, is the man in Image 2: late twenties, cobalt blue suit covered in big cream polka dots with hugely puffed ringed sleeves, shaggy cream boots, clear glass bubble helmet. His voice is Audio 2: a very strong Irish accent.
- Bram, the old seed keeper, is the small man in Image 3: late seventies, round glasses, white beard, moss-green rope-knit cape, green and cream harlequin trousers, ochre pincushion backpack, clear glass bubble helmet. His voice is Audio 3: an American accent.
- All three wear their glass bubble helmets in every shot; faces and lips stay clearly visible through the glass. There are only these three people in the film. Nobody else ever appears.
- The small tame sail moth is Image 4: cream, furry, pony-sized, with a leather harness. Teo rides it using the wicker saddle from Image 9.
- The GIANT wild sail moth is Image 5: the size of a whale, smoke-gray fur, cream wings with soot-black bands and pale eye-spots, ragged wing edges, no harness. There is exactly one giant moth and exactly one small tame moth.
- The flower ship is Image 6: a living spaceship grown like a plant, its solar sail a kilometer-wide cream flower with six huge petals, drifting in black open space with faint stars. The whole film happens on and around one of its petals.
- The seed lantern is Image 7: an amber glass globe in a brass cage with a small crank and gears, a softly glowing seed inside, and a cream card tag on red twine that reads "DO NOT WAVE AT MOTHS." The tag text must be legible in the close shot.
- The giant sewing needle and its thread are Image 8: a steel needle as tall as Bram with a brass eye and thick cream thread. The seed striker is the brass tool on the left of Image 9. The sewing kit is Image 10.

HOW TO USE VIDEO 1: Video 1 is a rough rehearsal blockout. Copy its camera path, framing, cut points, shot lengths, speed and the position, size and path of everything in it, exactly, second by second. Its shapes are only stand-ins and must never appear: the red capsule is Ines, the blue capsule is Teo, the green capsule is Bram, the large purple shape is the giant wild moth, the small cyan shape is the tame moth, the orange ball is the seed lantern, the white rod is the giant needle, the flat gray shapes are the cream petals. Replace every stand-in with the real character, creature or object from the images, with natural human movement, real wing beats and real cloth. If the text and Video 1 disagree about motion or camera, Video 1 wins.

HOW TO USE THE AUDIO: Audio 1, Audio 2 and Audio 3 are voice references for Ines, Teo and Bram. Keep each person's voice and accent exactly, but they speak only the lines written below, each once, with precise lip sync. The voices sound slightly muffled and close, as heard over helmet radios.

THE FILM, eleven shots with hard cuts. All camera movement is smooth and eased, never shaky, never jittery:

Shot 1 [0-6s], fast, smooth, flowing camera. The camera dives in one long gliding move from high above the flower ship, down between two giant cream petals, and skims low over one petal toward three tiny figures: Ines, Teo and Bram at work, the small tame moth resting beside them. A huge shadow sweeps over them. The camera eases round to show it: the giant wild moth drops out of the black sky and lands on the petal's edge right beside them; the whole petal buckles under its weight; it bites a big round chunk out of the petal's edge. Ines, Teo and Bram are thrown off their feet and tumble onto the petal.

Shot 2 [6-8s], the camera holds still. Close-up of Ines getting up, staring at the moth, unimpressed. Ines says: "It's eating the sail."

Shot 3 [8-10s], the camera holds still. Close-up of Teo beside her, outraged. Teo says: "It's eating OUR sail."

Shot 4 [10-13s], smooth camera arcing around them. Bram lights the seed lantern with the brass striker; the seed inside starts to glow amber; in a quick close view the tag reads "DO NOT WAVE AT MOTHS." Bram hands the lantern to Teo. Teo runs to the small tame moth and jumps onto its saddle.

Shot 5 [13-20s], fast, smooth chase camera, flying just ahead of the rider and looking back, in one flowing move. Teo, riding the tame moth, flies up and waves the glowing lantern right in the giant moth's face. The giant stops chewing, turns, and follows the light. The chase: Teo and the little moth weave fast between the towering cream petals, the giant moth close behind them, its wings filling the gaps between petals, the camera drifting gently from one side of the rider to the other.

Shot 6 [20-22.5s], the camera holds steady, flying backwards just in front of Teo. Teo, holding the lantern, looks back over his shoulder: the giant moth's furry face and black eyes fill the frame right behind him. Teo says: "It's following me. Now what?"

Shot 7 [22.5-24s], the camera holds still. Close-up of Ines on the petal, looking up, calm. Ines says: "Now you let go of the lantern."

Shot 8 [24-25s], fast side view. Teo throws the glowing lantern away into the black void.

Shot 9 [25-27.5s], steady camera. The lantern streaks past the camera; the giant moth dives after it, its enormous wings sweeping right past the lens, and it shrinks away into the dark until it vanishes.

Shot 10 [27.5-32s], smooth following camera. Teo and the little moth swoop back down to the flower ship, come in too fast, and tumble onto the petal in a heap of wings and polka dots. Teo sits up beside Ines and Bram. Bram is still on his feet.

Shot 11 [32-35s], the camera holds still behind the three of them, slowly easing forward. Ines, Teo and Bram stand side by side with the little moth, looking at the big round bite hole in the petal's edge, black space and stars showing through it. Ines says: "Bram. Get the sewing kit." Bram raises the giant needle upright beside him, as tall as he is, the cream thread already through its eye, and answers: "Already threading it."

CONTINUITY: Ines, Teo and Bram are present and whole in every shot where the blockout shows them; nobody disappears, doubles, merges or changes costume. The giant moth is gone for good after shot 9. The lantern is gone after shot 9.

SOUND: no music. Only the three voices over helmet radio, the deep soft thump of giant wings, the creak and groan of the buckling petal, a wet crunch for the bite, the click of the striker, the flutter of the small moth, a rush of air as the giant passes the lens, a soft thud for the tumble, then quiet.
```

# Muse Video: tested prompts

One prompt per member from runs at authoring time, with what the result showed. Reuse the shape, not
the content. Asset ids are placeholders.

## Text to Video: felt puppet weather report

`duration` 15, `aspectRatio` "16:9".

> Handmade felt puppet stop-motion, like a vintage children's TV set. A green felt frog
> meteorologist in a tiny brown blazer stands in front of a hand-stitched weather map made of fabric
> patches, cotton-ball clouds and a button sun. He points with a stick and says in an over-serious
> newsreader voice: "Tomorrow, heavy rain across the whole pond. Excellent news for everyone." A
> felt cloud on a visible string drops in front of him and starts dripping blue yarn raindrops on
> his head. He blinks, then adds, "As predicted." Static camera, slight stop-motion jitter, cozy
> studio lighting. Bouncy synth news jingle, rain pitter-patter.

Showed: both lines verbatim by transcript, felt texture held for 15 s, the gag timed on the second
line.

## Text to Video: dialogue with an accent

`duration` 10, `aspectRatio` "16:9".

> Cinematic handheld medium shot inside a tiny, warmly lit Lisbon bakery at 6 a.m. [...] The baker
> grins and says in Portuguese-accented English: "Forty years, and they still burn my fingers every
> morning." She laughs and replies: "That's why you let me carry the tray, avo." [...] Sound:
> crackling oven fire, clinking metal trays, soft street ambience, a distant tram bell. Natural skin
> tones, shallow depth of field, 35mm film look.

Showed: both speakers verbatim, a natural accent, the camera following a character through the set.

## Image to Video: three lines on a claymation still

`image` a clay render of a walrus dentist, a pufferfish patient and a seal nurse, `duration` 15,
`aspectRatio` left empty.

> Stop-motion claymation animated on twos, with subtle frame-to-frame jitter in the plasticine. The
> walrus dentist leans in with the little mirror and says in a deep, reassuring voice: "Just a
> little pinch." The pufferfish's eyes go wide, it puffs up even bigger, spikes popping out with a
> squeaky rubber sound. The seal nurse gasps and raises the giant toothbrush like a shield, saying:
> "Doctor, he's doing the thing again!" The walrus sighs, deadpan: "Every Tuesday." Slow push-in on
> the pufferfish's trembling face. Light comedic xylophone music, dental drill whir in the
> background.

Showed: the first frame matched the still, the clay look held, two of three lines fully clear (the
middle speaker was partly heard: give a minor speaker room).

## Reference to Video: a pixel-art character with a voice clip

`referenceImages` one pixel-art render of the character, `referenceAudio` one voice clip, `duration`
12, `aspectRatio` "1:1".

> Keep the 16-bit isometric pixel art style of @Image1 with crisp pixels. The raccoon chef from
> @Image1, same white headband and purple jacket, hosts a late-night cooking show at the same rainy
> ramen stall. He turns to the camera and speaks in the voice of @Audio1: "Tonight's secret
> ingredient is patience. And also a lot of garlic." He tosses a whole garlic bulb into the pot,
> which erupts in a pixel puff of steam that fills the frame for a beat and clears to show both
> pigeons in trench coats giving a thumbs up with their wings. Slow push-in on the stall. Chiptune
> jazz music, rain, bubbling broth.

Showed: the line verbatim in the referenced voice, pixel art kept crisp through the steam effect.

Another run passed two character images, a voice clip and a music track for a 20 s 21:9 trailer: the
voice was kept and the cuts followed the track.

## Video to Video: character swap with new narration

`referenceVideos` one 16:9 clip of a cat stalking a robot vacuum, `duration` 15, `aspectRatio`
empty.

> Replace the gray tabby cat in @Video1 with a fluffy red panda wearing a tiny khaki explorer hat,
> following exactly the same stalking, hip wiggle, pounce and ride on top of the robot vacuum, with
> the same camera moves and the same Scandinavian living room. Keep the hushed British naturalist
> narration but change the words to: "Here, far from the bamboo forests, the explorer has found its
> prey. The machine suspects nothing." and at the end: "A partial success." Same soft documentary
> score and vacuum hum.

Showed: the swap in every shot, motion and camera kept, the new narration spoken.

## Video to Video: season change on a 30 s clip

`referenceVideos` one 30 s 16:9 nature clip, `duration` 30, `aspectRatio` empty.

> Change the season in @Video1 from winter to high summer while keeping the same fox, actions,
> camera moves and narration timing: the snow becomes green tundra full of purple and yellow
> wildflowers, cotton grass and small streams, the arctic fox wears its brown-gray summer coat, warm
> midnight-sun light. Keep the same narrator voice and update the words to describe the short arctic
> summer.

Showed: the season changed across the whole clip, the narration rewritten in the same voice.

Material swaps worked the same way: a sneaker in a 16:9 clip became knitted in every frame.

## Runs that did not work

- Video to Video on 21:9, 3:4 and 1:1 sources: internal error after about 15 s, every time.
- Video to Video, clay clip to 1990s cel animation: stayed clay. Watercolor: partial.
- Video to Video, a felt frog weather report turned to snow: blocked by the provider content checker
  for no clear reason.

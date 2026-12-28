# Detailed build

A playable is built in one of two settings. Write the choice in `intake.json` as
`"build_setting": "simple"` or `"detailed"`. Unattended, or when the user does not say, build
simple.

- **Simple** is the build the rest of this skill describes: the core loop, the payoff, the endings,
  the rules every playable follows, QA. It suits a first concept test, a pitch, or many genres at
  once.
- **Detailed** is the simple build plus a detail pass: every object, moment and ending is matched to
  how the recording shows it. It takes about twice the working time and is almost all code, since
  poses come from existing sheets and pieces are cut from existing images.

A detailed build never adds a mechanic the recording does not show, and never keeps one it cannot
finish.

When the checklist below and the recording disagree, the recording wins: a body the game draws
without a shadow gets none, and a game that draws round shadows gets round ones. When the
recording's timing and a QA check disagree (the end card's window), the check wins: move the moment,
keep how it looks. Write each such call in `notes.md`.

## The detail pass

Run it after the simple build passes QA, then run QA again.

1. **List the moments** in the slice you build: a unit joining, a collectible, a hit, a gate, the
   payoff, the threat's entry, both endings. For each, make a dense sheet of the recording around
   it, 4 to 6 frames a second and cropped to the action:

   ```bash
   S=31
   E=36
   NAME=boss_entry # the moment's window in seconds, and its name
   ffmpeg -ss "$S" -to "$E" -i intake/gameplay.mp4 \
     -vf "fps=6,crop=w:h:x:y,scale=270:-1,tile=6x5" -frames:v 1 "analysis/moment_$NAME.png"
   ```

   Replace `crop=w:h:x:y` with the action's box, or drop it when the action fills the frame. One
   sheet holds 5 s at 6 fps: make one per 5 s of a longer moment.

   Write one line per visible behavior in `analysis/detail-pass.md`: the time, what moves and how,
   what it looks like, and which checklist item it falls under.

2. **Build each line.** Capture the same moment from a copy of the project whose config constants
   bring it forward (the boss at 3 s, or a boss with low health for its death). Give the copy's
   `qa_bot.py` a `STORYBOARD` frame on the moment's event (add a `PA.emit("bossDeath")` where the
   game has none), build it with `--networks web`, and run `qa.py <copy> --only active,shots`. Put
   those frames beside the recording's, or, for a moment the recording does not show, beside its
   nearest frame in the same style.
3. **Say what the recording does not show.** When the game needs a moment that is missing, design it
   in the same style and write in `notes.md` that it is your design.
4. **Add a storyboard frame for each new beat** (`STORYBOARD` in `qa_bot.py`), and check that the
   existing frames still land on the moment they name.

## The checklist

Go through every item for every detailed build.

### 1. Props as the recording shows them

Draw every prop in the pose, orientation and position the recording shows. A barrel that lies on the
ground lies on the ground. Never turn a prop to face the camera because it reads better.

### 2. Every prop has a purpose, or it goes

A prop the player can hit does in the ad what it does in the game. When its purpose needs a mechanic
the slice leaves out, remove the prop. Never keep it as decoration the player wastes shots on, and
never invent a new purpose for it. Scenery the player never hits (a crate off the road, a hole units
cross unharmed) stays as the recording shows it.

### 3. Shadows cast by each body's own shape

Every body the recording shows with a shadow (units, enemies, the boss, gates, collectibles, the
player's weapon), and all flying debris, casts its own silhouette onto the ground, in the
recording's light direction and shadow color. A round blob alone is not enough.

- Draw each caster sheared and flattened from its feet into one offscreen layer at half size. Fill
  the layer with the shadow color (`source-in`) and lay it on the ground at one opacity. Overlapping
  shadows then do not get darker, and the half size softens the edges.
- Add a small dark contact patch right under each body.
- A body standing on a base (a cannon on its ring) casts in a second pass drawn after the base, or
  the base hides the shadow.
- A body in the air casts nothing, and its contact patch shrinks and fades with height. A falling
  body's patch grows where it will land.

```js
const SH = { sk: 0.72, sy: 0.3, col: "#1c2550", a: 0.38 }; // shear, flatten, color, opacity: read them off the recording
function cast(g, x, y, a, drawBody) {
  // g: the half-size layer's context, already scaled by 0.5
  g.save();
  g.globalAlpha = a;
  g.translate(x, y);
  g.transform(1, 0, -SH.sk, SH.sy, 0, 0);
  drawBody(g); // the body's sprite at (0, 0), feet on the origin
  g.restore();
}
function shadowPass(c, L, w, h, casts) {
  // L: one reusable canvas of w / 2 by h / 2; w, h: the size of the area the game draws in
  const g = L.getContext("2d");
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, L.width, L.height);
  g.setTransform(0.5, 0, 0, 0.5, 0, 0);
  casts(g); // cast(g, ...) once per body
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = "source-in";
  g.fillStyle = SH.col;
  g.fillRect(0, 0, L.width, L.height);
  g.globalCompositeOperation = "source-over";
  c.save();
  c.globalAlpha = SH.a;
  c.drawImage(L, 0, 0, w, h);
  c.restore();
}
```

### 4. Feedback on every action

Every shot, hit and catch shows on the thing that did it and the thing it hit, for 0.1 to 0.2 s:

- the weapon's barrel swells toward the muzzle and kicks back on each shot (cut the image at the
  barrel's base and scale only the top slice, so no new art is needed);
- a hit enemy flashes white;
- a caught collectible pops.

### 5. Growth as the recording shows it

When the player's side grows (another cannon, another unit, a bigger crowd), copy how the recording
does it, frame by frame: where the new one appears, how it joins the group, how the group rearranges
and rescales. Cap the group at the size the recording reaches.

### 6. Collectibles keep their form and perspective

A collectible the recording shows standing (an upright panel, a sign, a crate) is drawn standing:

- the far edge leans toward the road's vanishing point;
- it grows as it comes closer, and casts a shadow;
- a missed one fades out before it reaches the HUD or the mute button.

### 7. Both endings animated, as in the recording

The boss, or the last threat, gets an entrance, a fight, a death and a win, each animated.

- **Danger:** the screen edges pulse red while the threat closes in, stronger the nearer it is (four
  linear gradients from the edges, the middle clear). Never tint the whole screen.
- **On its way:** it breaks what it walks through.
- **The threat wins:** a wind-up, a strike and an impact (flash, screen shake, a shockwave ring,
  dust), then the player's base breaks. The result shows about 1.3 s later. Input stops and nothing
  spawns from the moment the strike starts.
- **The threat dies:** a beat of slow motion (`PA.setTimeScale(0.35)`, then
  `PA.setTimeScale(1, 0.25)`) while it trembles, swells about 12% and flashes white. It then bursts
  into pieces, and its army pops in a wave out from where it stood. The result shows about 1.2 s
  later. While it dies, nothing spawns and nothing can still lose the round.
- Reuse the poses the sheets already have (a smash animation's crouch makes the wind-up and the
  landing) before asking for new art.

### 8. Things that break, break physically

Anything that breaks (a gate, a crate, the boss, the player's base) shatters into pieces cut from
its own image, skipping the empty cells.

- The pieces fly out, fall onto the ground, bounce once, settle with a contact shadow, and fade
  after 2 to 3 s.
- Each piece keeps its ground point and its height apart (`x`, `y` on the ground, `z` above it), so
  it lands where it falls and sorts by depth with the bodies around it.
- Crushed metal turns gray (`ctx.filter = "grayscale(0.85) brightness(0.85)"`). Where a browser has
  no `filter`, the pieces keep their color.

```js
function shatter(im, src, dx, dy, dw, dh, groundY, cols, rows, o) {
  // src: the source rect in the image; dx, dy, dw, dh: where the image is drawn now
  for (let j = 0; j < rows; j++)
    for (let i = 0; i < cols; i++) {
      const px = dx + ((i + 0.5) * dw) / cols,
        py = dy + ((j + 0.5) * dh) / rows,
        out = (px - (dx + dw / 2)) / (dw / 2);
      debris.push({
        im,
        sx: src[0] + (i * src[2]) / cols,
        sy: src[1] + (j * src[3]) / rows,
        sw: src[2] / cols,
        sh: src[3] / rows,
        w: dw / cols,
        h: dh / rows,
        x: px,
        y: groundY,
        z: groundY - py,
        vx: out * o.speed,
        vy: o.vy,
        vz: o.lift,
      });
    }
}
// update: vz -= 2000 * dt; move; on z <= 0 bounce once (vz *= -0.3, slow down), then rest; fade over the last 0.5 s
```

## Done

- `analysis/detail-pass.md` lists every moment with its time in the recording and what was built for
  it.
- `qa.py --speed 2` passes every check for all networks. A detail pass can change the balance
  (removing a prop the player used to hit may need a weaker boss), so check that the good bot still
  wins.
- `notes.md` names each change, the captures it was checked on, and which moments are your design
  because the recording does not show them.

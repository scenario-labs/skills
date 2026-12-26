# The ends of a roof, and roofs that meet

Gable, hip, valley, abutment, shared wall. The roof itself: [`roofing.md`](roofing.md).

## The ends of a roof

A roof ends twice, and a street is read by its roof ends. One end repeated on every house reads as
one roof repeated. Nobody picks an end: each comes from a rule, and a choice with no rule is a
missing rule.

**Two words.** The verge is the side edge of the covering over a gable. The end is what the roof
does over an end wall.

| Word       | Id         | Is                                                                 |
| ---------- | ---------- | ------------------------------------------------------------------ |
| overhung   | `overhung` | the covering runs over the gable wall and past it: the common one  |
| coped      | `coped`    | the gable wall rises above the covering, under coping stones       |
| gable end  | `gable`    | the end wall rises to the ridge                                    |
| hipped end | `hip`      | a third slope comes down to the eaves of the end wall              |
| half hip   | `half_hip` | the wall rises half of the way, and a short slope comes down to it |

**A coped gable has its reason.** On rubble stone or cob, thatch overhangs the gable as a cut verge.
It butts under coping stones on dressed stone. Coped verges are otherwise found on houses of higher
standing. A raised gable also protects the verge where the wind is high: where the region's climate
names its wind `exposed` (page `brief` of scenario-unreal-buildings). A building with none of the
three takes the overhung verge.

**How an end is chosen**, in this order. Each rule is written in the resolved file with the choice
it made.

| Rule                               | Says                                                        |
| ---------------------------------- | ----------------------------------------------------------- |
| a covering has its ends            | a covering lists the ends it is laid over                   |
| the style has its roof forms       | a style lists gabled, hipped, half-hipped                   |
| a raised gable stands to its ridge | a coped verge goes with a gable end only                    |
| the seed draws the form            | among what is left, as often as each is met (shares, usual) |
| a flue rises in a gable            | under a hipped roof, the end with the stack stays a gable   |
| a hipped end clears the trusses    | a truss under a hip's own rafters steps the end down        |
| a roof keeps its ridge             | under 0.4 of the front's length (usual), an end steps down  |

An end steps down from hip to half hip to gable. The two ends of one roof may differ: the stack's
end is the usual cause. A half hip keeps its stack, which comes up through it.

**How each is built, on the common closed body.**

- **A roof is closed solids that overlap, never sheets that meet.** Each plane of the roof (a slope,
  a hipped end, a half hip) is one closed solid: the deck on its rafters. It is carried past the
  ridge line and the hip lines until it runs into its neighbors, down past the wall heads, and into
  the masonry of a stack or a raised gable. Two parts never meet edge to edge: one runs into the
  other. Sheets that had to share their rows along every arris let daylight through at the first
  rounding error.
- **The covering lies on that body.** Its units are closed pieces too. The body alone keeps the sky
  out: the check `sky` is run with the units taken away.
- **The wall under it** rises into the deck: the head of an eaves wall between the rafters, a gable
  under an overhung verge. A wall that pokes through the covering is a fault.
- **Overhung verge.** The deck runs past the gable wall, 0.15 to 0.30 m (usual), on an external
  rafter that the ridge piece, the purlins and the wall plates carry. A barge board closes its face.
  The covering stands a little past the board.
- **Hip.** A hip rafter runs from each corner of the walls to the end of the ridge. The ridge is set
  in from the end by the run of a common rafter. Jack rafters fill in. The hip's slope takes the
  pitch of the others (usual).
- **Half hip.** The gable rises to the eave of the hip, at half of the rise. Below it the verge is
  overhung. The hip rafters start from the gable's shoulders. Their feet and the plate stand inside
  the wall's face: nothing of the frame shows on the gable.
- **The inside is seen.** From an upper floor open to the roof, the rafters and the underside of the
  deck are the ceiling. Build the real pieces.

**The stack follows its end.**

- **On a gable**, coped or overhung: astride the ridge, a fillet on its face and up its two cheeks.
  An overhung verge stops against the stack's cheeks. The deck runs on into its masonry.
- **Through a hipped end**: fillets run up its cheeks with the slope. Behind it a saddle is built on
  the deck, a small ridge square to the stack that sheds to both sides (usual). Without it the slope
  above runs its water against the back of the stack.
- **A saddle near the ridge is the ridge.** Where the saddle would rise to the roof's own ridge, the
  ridge runs on to the stack instead.
- **At mid ridge**: `[not yet built]`. It needs a cross wall that rises to the ridge.

## Roofs of several bodies

The study of a roof over a building of several bodies (page `plan-bodies` of
scenario-unreal-buildings, "Bodies"), as a carpenter and a roofer describe it. What is seen from the
street is which roof is the higher, and the line where two roofs meet.

**Which body is higher.** The main range carries the highest ridge. A body added to it is narrower
or lower, so its ridge never rises above the main one (usual). A roof never changes its pitch from
one body to the next under one covering (usual).

**Three ways two roofs meet.**

| Meeting  | Id        | When                                                  | What is seen                         |
| -------- | --------- | ----------------------------------------------------- | ------------------------------------ |
| valley   | `valley`  | a wing whose eaves are the main eaves                 | two slopes fold inward along a line  |
| abutment | `abut`    | a lower roof ends against a higher wall               | the wall stands above the lower roof |
| lean-to  | `lean_to` | one slope with its head against a wall, under an eave | a single slope below the main eave   |

A wing meets the main roof at its eaves, by two valleys, or it stays wholly under them and abuts the
wall. A wing whose eaves stand between the two would cut the main eave: it is a fault.

**The valley.** As real pieces, lined, swept or in thatch: [`roof-water.md`](roof-water.md), 1.

- It is the wettest line of the roof: two slopes shed into it. It runs from the wing's ridge down to
  the inner corner of the eaves, where the water leaves. It is never level and nothing dams it.
- It lies flatter than the slopes it joins, as a hip does: its run is longer by the square root of
  two when the two roofs share a pitch.
- **The laid-on valley** (usual): the main roof is framed and decked whole. The wing's ridge piece
  runs on until it meets the main slope. The wing's last rafters shorten one by one and land on a
  lay board fixed on the main deck along the valley. The two roof spaces stay apart.
- **In slate.** Slaters made valleys without lead. The slates are carried round the junction in
  their courses (swept, laced), or the valley is lined with slates of the same material, open or,
  more rarely, close mitered, over slate soakers. Built here: the close mitered valley. The slates
  of each slope are cut to the valley line and meet on it. Nothing else shows.
- **Under it** (usual): the deck of both roofs runs through. On open laths a valley board is laid.
- The slates of the main slope stop at the valley lines: none lies under the wing.
- The main eave is not built across the wing: its rafter feet stay on the wall head there.

**The abutment.**

- The higher wall is built whole and the lower roof ends against it. The deck and the slates run
  into the wall, never dry against it.
- "At abutments with walls the technique is to try to direct water away from the vulnerable
  junction." The junction is covered with mortar, often with a line of slates bedded on. Built here:
  the mortar fillet of the covering, up each slope against the wall.
- A lower body in line with the main range (a byre against a farmhouse) abuts its gable. That end of
  the main roof stays a gable.
- The timbers that run along the lower roof (ridge piece, purlins, wall plates) are pocketed in the
  higher wall.

**The lean-to.**

- One slope. Its foot is a normal eave. Its head runs into the wall under the main eave, with a
  fillet along it. The main eave drips on the lean-to's slates (usual).
- Its rafters bear on a plate at the foot and are pocketed in the wall at the head (usual). No
  ridge, no truss: its depth is what one rafter spans.
- It keeps the covering's least pitch. A wall too low to take that rise under its eave takes no
  lean-to. A main slope carried down over an outshut in one plane (a catslide) is `[not yet built]`.
- Its two ends are half gables with the covering's verge.

**How it is built, on the common closed body.**

- **Each body has its own frame of reference and its own roof**: its planes, its deck solids, its
  courses, its edge works, exactly as a building of one body. Nothing is special-cased per shape.
- **A wing's planes run on.** The slope the wing meets is read as one more plane in the wing's own
  frame. The wing's deck is the solid under its own top and over that slope's underside, so it runs
  into the main deck by its whole thickness. Its slates are cut on the valley line.
- **The main roof stays whole under the wing.** Only its slates stop at the two valley lines. Where
  a wing lies on it, the main roof takes no deflection, on both slopes: the ridge they share must
  not open.
- **The wing's timbers land on the main slope**: the ridge piece and the purlins run on to it, the
  rafters shorten along the valley. The slope is a part they end in, like a wall.
- **An abutting deck runs into the wall** it meets and its slates are tucked in, as at a raised
  gable, without coping or kneeler. The fillet follows each slope.
- **A lean-to is half a roof**: one plane whose top edge runs into the wall. Its rafters and its
  verge boards end in that wall.
- **A body set against the back stands in from the gable** by a wall's thickness and the eave's
  overhang (usual). The gable keeps its verge whole, and the valley's foot falls on the main eave.

**A roof stops where it meets another** (in the engine, on a town; its first laying was refused for
it). A lower wing's timbers went through the taller body and came out on the other side: the rule
had cut slates and rafters alone, and purlins, ridge, ridge pieces and barge boards ran on.

- **One rule cuts the roof whole**, cover, battens and timber alike, wherever the higher block
  stands, with a lead valley or a fillet at the line. Never a skip that knows the cover alone.
- **No verge and no eave in a neighbor's room.** Each roof asks who stands beside it before its ends
  are drawn.
- **The check, on made pieces**: roof parts that come out of another roof, roof parts in a room of
  any neighbor, braces that end in the air or cross an opening. 74 pieces then, 0 after, over 117
  buildings in 25 s: run it on every timber building in one go.
- A gutter's lead laid inside a hall was seen as pale sheets on its wall: ask the metal too.
- **Never take off a slate because no eye meets it.** That proves nothing of the sky: it left a hole
  over a rafter.
- A check that excuses all that lies near a door by a radius hides the eave over the door.

**How water leaves.** Every slope sheds to an eave. A valley sheds to the inner corner of two eaves.
An abutment sheds along the wall to the lower eave. No roof sheds onto a wall head or into a closed
corner: a body set between two others so that its valley has no eave to reach is a fault.

## A roof at a shared wall

Two buildings share one wall (page `plan-bodies` of scenario-unreal-buildings, "Party walls"). Over
it their roofs meet one of three ways.

| Case           | Id              | When                                          | What is seen                          |
| -------------- | --------------- | --------------------------------------------- | ------------------------------------- |
| roofs in line  | `meet`          | the same eaves and the same depth             | one roof runs over the wall           |
| stepped        | `abut`, `flush` | one building is lower                         | the higher gable shows above it       |
| the wall rises | `coped`         | the higher verge is coped, or the law asks it | a coped wall stands between two roofs |

- **In line.** The wall stops under the decks. Each deck runs past the middle of the wall, each
  slating stops on its middle line, and the ridge runs through. Nothing marks the wall on the roof.
- **Stepped.** The lower roof abuts the shared wall as any abutment. The higher roof ends on the
  wall with a flush verge: a slight overhang of the slates and a mortar fillet under them, no barge
  board over the neighbor. The resolved file writes each side under `party.<side>`: `abut` on the
  lower building, `flush` on the higher. `flush` is an end at a shared wall, never one of a
  covering's verges.
- **Why a party wall rises above the roofs.** Fire. After the great town fires the law asked it:
  party walls "carried at least 18 inches above the roof" (1774), then "carried up through the roof"
  (1847). A raised party wall is coped like a raised gable, and both roofs abut it. Rows built
  before such a law, or outside it, run their roofs in line (usual).
- **Eaves in line or stepped.** A row built at once keeps its eaves in line. Houses built one by one
  differ by a course or a story, and each step shows a strip of gable (usual).
- The profile of the lower building lies wholly inside the profile of the higher one. Two roofs that
  cross over a shared wall are a fault.
- **Built so.** Each building is closed by its own parts and by the wall its neighbor builds. The
  check `sky` is cast for a building with its neighbors' shells in place. Over a wall in line each
  deck runs 0.05 m past the middle of the wall, into the other.

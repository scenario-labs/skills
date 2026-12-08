# Sources

Where the facts of this skill come from. An engine fact comes from Epic's documentation. A trade
fact comes from a public conservation guide or a trade body. Everything else was measured on the
building this skill was built with, and says so where it is stated.

A catalog entry carries each figure with its page and the page's wording, or marks it usual. A check
holds every page a catalog names to this list.

## Engine

- **Lumen lights a mesh from cards.** Lumen captures each mesh's material from several positions
  called cards, 12 by default (Max Lumen Mesh Cards in the mesh's build settings). "Walls, floors,
  and ceilings should all be separate meshes"; a whole room in one mesh "is not expected to work".
  Areas without coverage show pink in the Surface Cache view mode and bounce no light. The Lumen
  view modes are "in the Level Viewport under the View Modes menu".
  `r.Lumen.Visualize.CardPlacement 1` shows the cards, the one console command the page gives.
  [Lumen Technical Details](https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine)
- **Geometry Script builds dynamic meshes and copies them to static mesh assets.**
  [Geometry Scripting Users Guide](https://dev.epicgames.com/documentation/unreal-engine/geometry-scripting-users-guide-in-unreal-engine),
  [Geometry Scripting Reference](https://dev.epicgames.com/documentation/unreal-engine/geometry-scripting-reference-in-unreal-engine),
  [Copy Mesh to Static Mesh](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/GeometryScript/StaticMesh/CopyMeshtoStaticMesh)
- **Nanite displacement has limits.** Two features, both flagged experimental in the documentation:
  displacement baked in the Static Mesh Editor, and tessellation driven by the material at runtime.
  Scalar only, along the vertex normal, with no crack-free solution, and not compatible with Pixel
  Depth Offset.
  [Nanite Virtualized Geometry](https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine)
- **The triangles can be the collision.** With Use Complex Collision As Simple, a simple query is
  answered by the mesh's own triangles. A mesh set so cannot be simulated.
  [Simple versus Complex Collision](https://dev.epicgames.com/documentation/unreal-engine/simple-versus-complex-collision-in-unreal-engine)
- **PCG lays a mesh a point.** The Static Mesh Spawner spawns one static mesh for each point it is
  given. Load Data Table turns the rows of a data table into points.
  [PCG Node Reference](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-framework-node-reference-in-unreal-engine)
- **The lightmap has a UV channel of its own.** Destination Lightmap Index names the channel where
  the generated lightmap UV is written, and Generate Lightmap UVs switches the generation.
  [Generating Lightmap UVs](https://dev.epicgames.com/documentation/unreal-engine/generating-lightmap-uvs-in-unreal-engine)
- **A texture's sides are powers of two.** Such a texture can be mipmapped and streamed. Another
  size is never streamed and gets no mipmaps.
  [Textures](https://dev.epicgames.com/documentation/unreal-engine/textures-in-unreal-engine)
- **The player's body is read on the character.** The capsule has `capsule_radius` and
  `capsule_half_height`, the movement component `max_step_height` ("Maximum height character can
  step up"), the spring arm `target_arm_length`.
  [CapsuleComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/CapsuleComponent),
  [CharacterMovementComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/CharacterMovementComponent),
  [SpringArmComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SpringArmComponent)
- **A class's defaults are read on its default object.** `unreal.get_default_object` gets "the
  Unreal class default object (CDO) of the given type". A character holds `capsule_component`, "the
  CapsuleComponent being used for movement collision", and `character_movement`.
  [The unreal module](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/module/unreal),
  [Character](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Character)
- **A collision preset names an object type and its responses.** `BlockAll` is a "WorldStatic object
  that blocks all actors by default"; `Pawn` "can be used for capsule of any playable character or
  AI"; `NoCollision` has none. The `Camera` trace channel is "usually used when tracing from the
  camera to something". A project's own presets are made in Project Settings, Engine, Collision,
  Preset.
  [Collision Response Reference](https://dev.epicgames.com/documentation/unreal-engine/collision-response-reference-in-unreal-engine),
  [Add a Custom Object Type to Your Project](https://dev.epicgames.com/documentation/unreal-engine/add-a-custom-object-type-to-your-project-in-unreal-engine)
- **A pawn is moved by movement input, and a character jumps.** `add_movement_input` is "Add
  movement input along the given world direction vector (usually normalized) scaled by
  'ScaleValue'", and "Subclasses such as Character and DefaultPawn automatically handle this input
  and move". A character's `jump` is "Make the character jump on the next update". In the game's own
  code they are the pawn's `AddMovementInput` and the character's `Jump`.
  [Pawn](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Pawn),
  [Character](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Character)
- **A game runs from the editor's binary.** To run an uncooked game, "you must pass the name of the
  project you want to run along with the `-game` switch as arguments", and "To override the default
  map, you can pass in a map name (without the file extension) as a command line argument".
  [Running Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/running-unreal-engine)

## Roofing

In a sheet of its own: [`sources-roofing.md`](sources-roofing.md).

## Walls and floors

### Rubble stone

- **Build.** Two leaves of stonework hold a rough core of lime mortar, earth and small stones. A
  timber frame often stands on a low masonry wall that keeps it off wet ground.
  [Walls](https://cadw.gov.wales/walls) (Cadw)
- **Thickness by stories.** A stone wall is at least 16 inches thick. A table of dwelling walls
  gives 20 inches for two and three stories and 24 inches for four.
  [Thickness of Walls](https://chestofbooks.com/architecture/Building-Construction-V2/Thickness-Of-Walls.html)
- **Heads.** Lintels were single large stones or a series of timbers. Arching is very rare in this
  kind of wall.
  [Technical Note: Masonry Walls](https://www.communities-ni.gov.uk/articles/technical-note-masonry-walls)
- **Foot.** Large rough boulders were laid in shallow trenches, wider than the wall.
  [A conservation body's guide to rubble walls](https://app-hes-pubs-prod-neu-01.azurewebsites.net/api/file/88d9e21a-23c3-457d-8e1b-a6c2010d7c8f)

### Dressed stone

- **Face and backing.** An ashlar face is bonded into its rubble backing by through-stones. They
  reach about two thirds across the wall.
  [Compound Walls](https://chestofbooks.com/architecture/Building-Construction-3-2/Compound-Walls.html)
- **Courses and thickness.** Pieces are about 12 inches high and 8 to 24 inches long. An ordinary
  ashlar wall is 2 feet thick, and a faced wall 3 feet.
  [Ashlar](https://chestofbooks.com/architecture/Building-Construction-V2/Ashlar.html)
- **Joints.** Beds and joints in ashlar amount to a few millimeters at most.
  [A conservation body's guide to ashlar](https://app-hes-pubs-prod-neu-01.azurewebsites.net/api/file/c3cbd954-be09-4d7d-8963-a6c20113eb5f)

- **What ashlar is.** "Cut and dressed stone worked to achieve a specific form, typically
  rectangular", "capable of requiring only very thin joints between blocks". Coursed ashlar is "laid
  in continuous horizontal layers". [Ashlar](https://en.wikipedia.org/wiki/Ashlar)

### Joints of a frame and of a stair

- **The joint is hidden by its shoulders.** A mortise and tenon "usually has shoulders that seat
  when the joint fully enters the mortise hole". "It is good practice to proportion the tenon as one
  third the thickness of the rail." A stub tenon is "a short tenon, the depth of which depends on
  the size of the timber". [Mortise and tenon](https://en.wikipedia.org/wiki/Mortise_and_tenon)
- **King post truss.** "A king post truss has two principal rafters, a tie beam, and a central
  vertical king post", "commonly used in conjunction with two angled struts". "The king post is
  normally under tension, and requires quite sophisticated joints with the tie beam and principal
  rafters." [Timber roof truss](https://en.wikipedia.org/wiki/Timber_roof_truss)
- **Purlins.** Principal purlins "are supported by principal rafters and support common rafters".
  Common purlins are typically "trenched through" the top sides (backs) of principal rafters; butt
  purlins "tenon into the sides of the principal rafters".
  [Purlin](https://en.wikipedia.org/wiki/Purlin)
- **Rafters.** Rafters "extend from the ridge or hip to the wall plate, downslope perimeter or
  eave". A jack rafter is "a shortened rafter such as landing on a hip rafter". "The foot of a hip
  rafter lands on a dragon beam." [Rafter](https://en.wikipedia.org/wiki/Rafter)
- **Birdsmouth.** A "seat cut" rests on the top plate and a "heel cut" lies parallel to the wall;
  "no more than one third of the depth of the rafter should be removed".
  [Birdsmouth joint](https://en.wikipedia.org/wiki/Birdsmouth_joint)
- **Joists.** Joists resting on top of the supporting beams are "lodged"; they "may also be tenoned
  in ... with a soffit tenon or a tusk tenon (possibly with a housing)". "The joists forming the
  well are the heading joist (header) and trimming joist (trimmer)."
  [Joist](https://en.wikipedia.org/wiki/Joist)
- **Frames.** Timbers are "jointed together with various joints, commonly and originally with lap
  jointing, and then later pegged mortise and tenon joints". Braces are "slanting beams giving extra
  support between horizontal or vertical members of the timber frame".
  [Timber framing](https://en.wikipedia.org/wiki/Timber_framing)
- **Stairs.** "Side stringers are sometimes dadoed to receive risers and treads." A newel is "a
  large baluster or post used to anchor the handrail"; "it extends below the floor and subfloor to
  the bottom of the floor joists". "Treads often require two balusters"; where a baluster does not
  start at the treads, it goes "to a baserail". "A half-newel may be used where a railing ends in
  the wall." An apron is "a wooden fascia board used to cover up trimmers and joists exposed by
  stairwell openings". [Stairs](https://en.wikipedia.org/wiki/Stairs)

### Timber frame and daub

- **Timbers.** Timbers run from 15 to 30 cm. The wall is as thick as its timbers.
  [Timber framing](https://en.wikipedia.org/wiki/Timber_framing)
- **Panels.** Staves stand 7 to 16 inches apart.
  [Wattle and daub](https://en.wikipedia.org/wiki/Wattle_and_daub)
- **Manners and infill.** "Close studding is found in England, Spain and France." "Square paneling
  is typical of the Low German house, and is found in England." Panels are "plastered for warmth and
  appearance". [Timber framing](https://en.wikipedia.org/wiki/Timber_framing)
- **Staves and daub.** "A continuous groove is cut along the middle of each inner face of the lower
  timber." "The staves are positioned into the holes and then sprung into the grooves." Daub is
  "often then whitewashed to increase its resistance to rain".
  [Wattle and daub](https://en.wikipedia.org/wiki/Wattle_and_daub)
- **Stories.** One example, not a rule: an oak frame of three stories.
  [The New Inn, Gloucester](https://en.wikipedia.org/wiki/The_New_Inn,_Gloucester)

### Log walls

- **Logs.** Top diameters run from 10 to 12 inches. The round notch, or saddle, joins the corners.
  [A manual of log building](https://gutenberg.org/cache/epub/59380/pg59380-images.html)
- **Corners and openings.** The saddle notch: "a notch is cut into the top of one log and the bottom
  of another". "Caulking or chinking improves energy efficiency." "A vertical component ... be
  placed on both sides of each window and door."
  [Log house](https://en.wikipedia.org/wiki/Log_house)
- **Stories.** Farmstead log dwellings were most often two stories high.
  [Log houses](https://hhogman.se/loghouses.htm)
- **Footing.** Sill logs lay on stacked stone piers a foot high.
  [A one-room log house](https://shilohmuseum.org/?p=15314)

### Walls of two

- **Stone below, frame above.** A timber frame usually stands on a stone foundation, up to a couple
  of meters high. In towns the ground story was built in stone and the upper stories in timber.
  [Timber framing](https://en.wikipedia.org/wiki/Timber_framing)
- **Stone below, earth above.** Earth walls stand on footing walls of brick or rubble, 150 to 1,200
  mm high. See Earth Buildings under Earth walls.

### Earth walls

- **Cob.** Walls are about 600 mm thick. Openings are bridged with wooden lintels. Footing walls of
  brick or rubble stand 150 to 1,200 mm high. Roofs over earth walls are usually hipped, not gabled.
  Daub is pressed through the wattle to cover it by 25 mm.
  [Earth Buildings](https://www.buildingconservation.com/articles/earth/earth_buildings.htm)
- **Courses and finish.** Cob is "ladled onto a stone foundation in courses". "After drying, the
  walls would be trimmed and the next course built." Walls are "generally about 24 inches (61 cm)
  thick" and hold "provided a tall foundation and large roof overhang are present". "The exterior
  cob wall is limewashed." [Cob](<https://en.wikipedia.org/wiki/Cob_(material)>)
- **Stories.** Walls of about 60 cm. Two-story buildings are possible.
  [Cob building](https://www.designingbuildings.co.uk/wiki/Cob_building) (Designing Buildings)
- **Lifts and eave.** A lift does not usually exceed 600 mm. The roof overhangs by 400 to 700 mm.
  [Chalk and Clay Cob](https://www.newforestnpa.gov.uk/document/chalk-and-clay-cob/)

### Boards and canvas

- **Weatherboards.** Boards were standardized at 7 inches (178 mm), about 20 mm thick at the bottom
  edge and 6.5 mm at the top. The overlap is 40 to 50 mm, and 50 to 64 mm on exposed sides. Studs
  stand at about 18 inches (457 mm).
  [Weatherboarding](https://www.spab.org.uk/sites/default/files/documents/MillsSection/Advice_Download_Weatherboarding.pdf)
  (SPAB)
- **Canvas.** Wall poles stand at every seam, about every 3 feet. The cloth is a 10 oz canvas.
  [A tent maker's notes](https://www.tentsmiths.com/?p=2342)

- **Boards.** "Wooden siding of a building in the form of horizontal boards, often overlapping",
  "overlapped thick over thin to shed water". [Clapboard](https://en.wikipedia.org/wiki/Clapboard)
- **A walled tent.** It "has four straight vertical walls".
  [Wall tent](https://en.wikipedia.org/wiki/Wall_tent)

### The cut stone

- **Finishes.** Rock-faced work is left rough as it comes from the quarry, its edges pitched off to
  a line. Pointed work leaves projections of a quarter to half an inch, rough or fine as the point
  is used over every inch or every half inch. The margin is cut with a chisel on soft stones and
  with an ax on granite. Tooled work uses a chisel 3 to 4 1/2 inches wide.
  [Finish of Stonework](https://chestofbooks.com/architecture/Building-Construction-V2/Finish-Of-Stonework.html)
- **Margins and rubbed work.** Some work, especially for quoins and angle stones, is tooled on the
  margins and picked, punched or broached in the central portion. Sandstones and limestones are
  rubbed until perfectly smooth.
  [Rudimentary Masonry](https://chestofbooks.com/architecture/Modern-Buildings-Construction-V1/Rudimentary-Masonry-Part-2.html),
  [Different Kinds of Finish](https://chestofbooks.com/architecture/Construction-Superintendence/187-Different-Kinds-of-Finish.html)
- **Quoins and jambs.** Quoins are the corner stones of a wall, equal in size to the largest stone
  used in the wall. Jamb stones are the stones in the sides of an opening, and the alternate ones
  extend through the width of the wall for bond. Both are often finished with a draft.
  [Quoins and Jambs](https://chestofbooks.com/architecture/Building-Construction-V2/Quoins-And-Jambs.html)
- **What quoins are for, and how they alternate.** They give strength to a wall of inferior stone or
  rubble. Courses of large and small corner stones alternate.
  [Quoin](https://en.wikipedia.org/wiki/Quoin)
- **Rubble angles.** In a building of rubble the angles are liable to failure unless strengthened
  with dressed stone. [A survey of quoins](https://www.anglosaxonchurches.co.uk/quoins.pdf)
- **Rustication.** The visible face of each block is cut back around the edges to make its size and
  placing clear. Used on ground floors and on the quoins at corners.
  [Rustication](<https://en.wikipedia.org/wiki/Rustication_(architecture)>)
- **Decay at arrises.** Stone decay at the arrises of open, eroded joints is a very common defect.
  Severe exposures are copings and cornices.
  [Decorative Masonry Repairs](https://www.buildingconservation.com/articles/decorative-masonry-repairs/decorative-masonry-repairs.htm)
- **Frost, salt, joints.** Frost is a problem where stone is both very wet and freezing, and is not
  common in sheltered plain walls. Road salt enters stone at or close to pavement level. Ice in
  joints can force pointing away from the wall.
  [Defects in stonework](https://www.designingbuildings.co.uk/wiki/Defects_in_stonework)
- **Knocks.** A guard stone stands at the corner or foot of gates and walls to prevent damage from
  wheels. [Guard stone](https://en.wikipedia.org/wiki/Guard_stone)

### Masonry that spans

- **The arch.** A voussoir is a wedge-like block and the keystone the top block. The springing line
  is where the arch begins to curve, on an impost block. The rise is the height from the springing
  level to the crown. The thrust at the ends of an arch asks for heavy abutments, and a pointed arch
  has a lower horizontal reaction at its base than a round one. A segmental arch is less than a
  semicircle. [Arch](https://en.wikipedia.org/wiki/Arch)
- **The ribbed vault.** A framework of crossed or diagonal arched ribs, with thin stone panels
  between them, about 15 cm thick in one account. The ribs carry the load down and outward to the
  corners, where piers and heavy buttresses outside take it. A keystone closes the ribs at the apex.
  Early diagonal ribs are semicircular. Pointed arches give the same height to a short and a long
  span. [Rib vault](https://en.wikipedia.org/wiki/Rib_vault)
- **Barrel and groin vaults.** A groin vault is two barrel vaults crossing at right angles. Its
  thrust is concentrated along the groins, so it need only be abutted at its four corners. A barrel
  vault must rest on long walls. [Groin vault](https://en.wikipedia.org/wiki/Groin_vault)
- **The buttress.** Built against or projecting from a wall. At a corner: two buttresses meeting at
  the corner (angled), or set back from it (setback).
  [Buttress](https://en.wikipedia.org/wiki/Buttress)
- **Tracery.** Plate tracery is pierced from a stone slab. Bar tracery divides the lights with
  molded mullions. Mullions branched into Y-shaped designs stand in two-light windows about 1300.
  [Tracery](https://en.wikipedia.org/wiki/Tracery)
- **The gate house.** It contains the entrance and is the strongest point, the gate being the
  easiest to attack. A vaulted passageway with a guard chamber above; a small doorway from the
  passage into the guard's room. [Gatehouse](https://en.wikipedia.org/wiki/Gatehouse),
  [Westgate](https://www.canterbury-archaeology.org.uk/westgate-description),
  [Marmion Tower](https://www.english-heritage.org.uk/visit/places/marmion-tower/history)
- **The town wall.** Medieval European walls stay around 2 meters thick. One ancient wall stood 6 to
  10 meters high. The top is accessible along most of its length, behind tall parapets with
  embrasures and merlons. Towers stand on the wall and at its corners.
  [Defensive wall](https://en.wikipedia.org/wiki/Defensive_wall)
- **The parapet.** A low wall between chest height and head height. The gaps are crenels, the solid
  widths merlons. The crenel is one third of the width of the merlon. A protected walkway runs
  behind. [Battlement](https://en.wikipedia.org/wiki/Battlement)

### Floors

- **Flags.** Stone flags lie at ground or cellar level on well-rammed earth or chalk, sometimes on a
  bed of sand or lime mortar. [Floors](https://www.spab.org.uk/node/540) (SPAB)
- **Flag thickness.** A modern trade figure: flags of 25 to 60 mm suit foot traffic.
  [Stone flags](https://pavingexpert.com/york01)
- **Earth and boards.** Earth floors were commonplace in the humbler vernacular buildings.
  Floorboards came in irregular widths of 8 to 10 inches.
  [Floors and Ceilings](https://cadw.gov.wales/floors-and-ceilings) (Cadw)
- **Upper floors.** Most first floors were timber boards laid on timber joists.
  [Flooring](https://www.newforestnpa.gov.uk/document/flooring/)

### Growth and building sites

- **Growth.** "A successful building was likely to be extended to follow the fashion or to add
  needed additional accommodation". A hall was closed "with a floor being inserted which connected
  all the upper rooms". Some gained "two wings which were added later". And "in many cases whole
  outer walls have been replaced with solid brick or with solid stone".
  [Hall house](https://en.wikipedia.org/wiki/Hall_house)
- **An open front on posts.** A building of two stories "with an open front"; "the front generally
  consists of regularly-spaced pillars or columns". [Linhay](https://en.wikipedia.org/wiki/Linhay)
- **Posts in the ground.** "The posts are buried in the ground so no bracing is necessary"; "used
  for houses which are expected to last a decade or two before a better quality structure can be
  built". [Post in ground](https://en.wikipedia.org/wiki/Post_in_ground)
- **Putlogs.** "Small holes made in the walls of structures to receive the ends of poles (small
  round logs) or beams"; "supported on the outer ends by vertical poles (standards)"; "exterior
  putlog holes are typically filled in as the scaffold is removed".
  [Putlog hole](https://en.wikipedia.org/wiki/Putlog_hole)
- **A scaffold.** A putlog scaffold "consists only of a single row of standards with a single
  ledger". Its figures: "the lift height, the spacing between ledgers, is 2 m, although the base
  lift can be up to 2.7 m" and "the maximum bay length is 2.1 m". Its matter: "early scaffolding was
  made of wood and secured with rope knots".
  [Scaffolding](https://en.wikipedia.org/wiki/Scaffolding)
- **A saw pit.** "A pit over which timber is positioned to be sawed with a long two-handled saw";
  one "measuring 2 m by 1.6 m across and 0.4 m in depth".
  [Saw pit](https://en.wikipedia.org/wiki/Saw_pit)

### The foot of a wall, heights and age

- **Footings.** Old walls "sat straight into the ground" or were "supported on one or two wider
  courses in a series of steps"; later, "a shallow strip of concrete cast into the trench about
  500mm below ground". "Constructional settlement does not always stop"; "once constructional
  settlement is complete it will not recur"; "historic unframed masonry structures can accommodate
  large distortions without cracking".
  [The Philosophy of Underpinning](https://buildingconservation.com/articles/underp/underp.htm)
- **A trench in cold ground.** "A narrow trench is dug down in the ground below the frost line."
  [Rubble trench foundation](https://en.wikipedia.org/wiki/Rubble_trench_foundation)
- **A threshold.** "A threshold is the sill of a door"; thresholds "cover the gap between the floor
  and the door frame".
  [Threshold (architecture)](<https://en.wikipedia.org/wiki/Threshold_(architecture)>)
- **Sills of stone.** "A slip sill is a sill that is just the width of the opening, and is not built
  into the wall". By contrast "lug sills are those which have flat ends, built into the wall", and
  "lug sills should not be built into the jambs more than 4 inches". Of both: "all sills should be
  cut with a wash". Of cost: "slip sills are cheaper than lug sills, but they do not look as well".
  Of the word: "doorsteps or thresholds are also often called sills".
  [Sills](https://www.chestofbooks.com/architecture/Construction-Superintendence/191-Sills.html)
- **A story's height.** A story's height "is based on the ceiling height of the rooms plus the
  thickness of the floors". As a figure, "generally this is around 3.0 m (10 ft) total; however, it
  varies widely". The stories of one building "need not be all the same height".
  [Storey](https://en.wikipedia.org/wiki/Storey)
- **Masonry that has moved.** A survey looks "along the face of the wall seeking out signs of bowing
  or bulging"; "face separation, where the outer skin parts company with the core"; "historic
  problems that settled down long ago and only need some local pointing".
  [Masonry Structures](https://buildingconservation.com/articles/masonry-structures/masonry-structures.htm)
- **Roofs that have moved.** "Pitched roofs generally want to thrust out at eaves level"; "the
  rafters have deflected quite significantly"; "sometimes a roof can appear to be distressed with
  regular undulations"; they "may not require any repair work if they are at equilibrium".
  [Timber Roof Structures](https://buildingconservation.com/articles/timber-roof-structures/timber-roof-structures.html)
- **Timbers that are not regular.** A scribed frame copes with the "variable sizes and shapes of
  hewn (by adze or axe) and sawn timbers"; its sockets are "tailor-made to fit their corresponding
  timbers". [Timber framing](https://en.wikipedia.org/wiki/Timber_framing)
- **A batter.** "The receding slope of a wall, structure, or earthwork"; dry stone retaining walls
  "step back 1 foot for every 6 feet of rise".
  [Batter (walls)](<https://en.wikipedia.org/wiki/Batter_(walls)>)

## Kinds of building

What makes a kind read as itself is written as signs in the catalog of programs. A catalog's owner
may overrule a page: the entry then says so, with the owner's words and their date.

- **House.** A hall in the center, service rooms at one end and private rooms at the other.
  [A Brief Introduction to Vernacular Houses](https://heritagecalling.com/2016/09/20/a-brief-introduction-to-vernacular-houses)
- **Farm.** An open hall in the middle. Two outer doors face each other and form a cross passage.
  Pantry and buttery stand at the service end. A floor was inserted later.
  [Hall house](https://en.wikipedia.org/wiki/Hall_house)
- **One room and two rooms.** A hall plan is a simple one-room cabin. A single door opens directly
  into the living space, and a ladder or a corner stair leads to the loft. A window stands in the
  gable end opposite the chimney. A hall and parlor plan divides it into two rooms side by side,
  often with a fireplace at each gable end, its stairs in the corner of the hall or between the two
  rooms.
  [Traditional house forms](https://www.phmc.state.pa.us/Portal/Communities/Architecture/types/traditional-house-forms.html)
- **Hall and parlor.** Two rooms wide and one deep. An exterior door leads to the hall, the larger
  of the two rooms. Gable-end chimneys stand on one or both sides. Such houses are 5 to 6 m deep and
  6 to 12 m wide. [Hall and parlor house](https://en.wikipedia.org/wiki/Hall_and_parlor_house)
- **Two stories, one room deep.** At least two rooms in length, one room deep and two full stories
  in height, with gables to the side. [I-house](https://en.wikipedia.org/wiki/I-house)
- **Bays of a hall house.** One recorded house is a four-bay framed structure, its open hall taking
  the two bays in the middle. [Hall house](https://en.wikipedia.org/wiki/Hall_house)
- **Longhouse.** A long, gable-ended body with a central cross passage. People live at the higher
  end. [Dartmoor longhouse](https://en.wikipedia.org/wiki/Dartmoor_longhouse)
- **Inn.** It is entered through a carriage way. Open galleries over the courtyard lead to the
  chambers. Coaching inns were multi-story buildings with galleries over the stable yard.
  [The New Inn, Gloucester](https://en.wikipedia.org/wiki/The_New_Inn,_Gloucester),
  [Galleried coaching inns](https://www.londonmuseum.org.uk/collections/london-stories/last-galleried-coaching-inns-left-london/)
- **Town hall.** A market house holds civic rooms on its upper floor, often a lockup below, on a
  market square. The pages give it an open arcade of three to five bays, and a cupola, a clock or a
  tower. [Market house](https://en.wikipedia.org/wiki/Market_house),
  [Market houses in Northern Ireland](https://en.wikipedia.org/wiki/Market_houses_in_Northern_Ireland)
- **A small civic hall.** The upper room of one recorded market hall was used as a courtroom. It was
  reached by an outer staircase, replaced with an inner oak one in 1690. Its cupola with four clock
  faces is a later structure.
  [Public buildings, 1500 to 1750](https://htt.herefordshire.gov.uk/herefordshires-past/the-post-medieval-period/architecture/buildings-1500-1750/public-buildings/)
- **Shrine.** An aisleless plan with a rectangular chancel and a western tower. The main entrance is
  on the south side, usually under a porch. A bellcote is a small shelter for bells.
  [The Ground Plan of the English Parish Church](https://gutenberg.org/files/27102/27102-h/27102-h.htm),
  [Bellcote](https://en.wikipedia.org/wiki/Bellcote)
- **Workshop.** A smithy has a hearth with its bellows, an anvil and a water container. The hearth
  is raised to the waist. An inner wall may carry a hood or a chimney. One recorded smithy is a
  single-story stone building.
  [Iron smithing datasheet](https://historicalmetallurgy.org/media/mxiorxzr/hmsdatasheet303.pdf),
  [A smithy](https://museum.wales/stfagans/buildings/smithy/)
- **Gatehouse.** A vaulted passage with a guard chamber above. One recorded tower has three stories,
  a small door to the porter's lodge, and chambers on the upper floors.
  [A city gate](https://www.canterbury-archaeology.org.uk/westgate-description),
  [A gatehouse tower](https://www.english-heritage.org.uk/visit/places/marmion-tower/history)

- **Hunting cabin.** A one-room pen is 12 to 18 feet long, one room deep and one story high, its
  chimney on a gable end. A woodcutter's hut has an open hearth in the middle of its one room.
  Summer huts are mostly rectangular, 5.7 to 14 m long and 3 to 8.3 m wide.
  [A one-room log house](https://shilohmuseum.org/?p=15314),
  [A woodcutter's hut](https://www.museum-joanneum.at/en/open-air-museum/discover/museum-grounds/valley-of-stories/the-forest/woodcutters-hut),
  [Shieling](https://en.wikipedia.org/wiki/Shieling)
- **Cathedral.** Most have a plan in the shape of a cross. The west front holds the processional
  doors, often three, between paired towers. One is 130 m long with a nave of seven bays, 16.4 m
  wide and 37 m high. Another is 145 m long and 70 m wide at the transept.
  [Architecture of cathedrals and great churches](https://en.wikipedia.org/wiki/Architecture_of_cathedrals_and_great_churches),
  [Chartres Cathedral](https://en.wikipedia.org/wiki/Chartres_Cathedral),
  [Gothic cathedrals and churches](https://en.wikipedia.org/wiki/Gothic_cathedrals_and_churches)
- **Standing.** Local materials are used as a matter of course. Other materials are chosen and
  imported quite exceptionally. Polite building is the reserve of the wealthy and seldom regards
  local materials. [Vernacular architecture](https://en.wikipedia.org/wiki/Vernacular_architecture),
  [Polite architecture](https://www.designingbuildings.co.uk/wiki/Polite_architecture)
- **Main door.** A hinged door more than 4 feet wide is made double, in two folds. At main entrances
  and in public buildings the width is to the height as 1 to 2. Folding doors are adopted where the
  opening is 5 to 8 feet wide.
  [Doors](https://chestofbooks.com/architecture/Building-Trades-Pocketbook/Doors.html),
  [Doors, general requirements](https://chestofbooks.com/architecture/American-House-Carpenter/Section-IV-Doors-And-Windows-Doors-298-General-Requirements.html)

## Styles

- **The entrance.** The front door remains the most important element of a front and forms the basis
  of its pattern. Window and door heads are kept at one level.
  [Placing of openings](https://www.essexdesignguide.co.uk/design-details/architectural-details/placing-of-openings),
  [Windows](https://chestofbooks.com/architecture/Building-Trades-Pocketbook/Windows.html)
- **Vernacular.** Mass walls of stone, brick and mud, and timber frames. The roof line runs
  continuous over the parts of the house. Mullions divide a window into lights, under a dripstone.
  [A Brief Introduction to Vernacular Houses](https://heritagecalling.com/2016/09/20/a-brief-introduction-to-vernacular-houses),
  [A Guide to Traditional English Buildings](https://heritagecalling.com/2022/08/25/a-guide-to-traditional-english-buildings),
  [I-Spy Traditional Buildings](https://knowledge.ullswaterheritage.org/heritage-knowledge-bank/history-contents/history-by-theme/buildings/i-spy-traditional-buildings)
- **Gothic.** Pointed arches, rib vaults, flying buttresses and large traceried windows. The nave is
  divided into regular bays. Tall narrow lights under a pointed arch stand in twos or threes.
  [Gothic architecture](https://en.wikipedia.org/wiki/Gothic_architecture),
  [English Gothic architecture](https://en.wikipedia.org/wiki/English_Gothic_architecture)

## Still to source

- Thatch: the eave projection as a figure, and the least a verge overhangs.
- Roof ends: how often a roof is gabled, hipped or half hipped under each covering. The pitch of a
  hip's slope against the main slopes. How a ridge course ends on a hip. The saddle built behind a
  stack that stands through a hipped end. A flying rafter under a thatch verge: no page found.
- Bodies: the laid-on valley and its lay board, the valley board, a lean-to's bearing at its head, a
  lower range under a lower roof. Shared walls: a party wall's thickness, the rule of no opening in
  it, stacks on party walls. No page read gives them as figures.
- Growth: a shelter closed with walls under its plates, the straight joint of a lengthened range, a
  story raised on old walls, pad stones and braces of a post. Building sites: the bay of a pole
  scaffold, how a ladder and a tarpaulin are lashed, stacks, a mortar bed. No page read gives them.
- Walls other than rubble. No page read gives these as figures:
  - the height of a plinth under a frame, under boards and where the floor lies against it;
  - a timber frame: how far apart posts stand, the height of a panel before a rail cuts it, the
    spacing of square paneling, where braces run and their angle;
  - how an opening is framed in a timber frame (read as a summary only);
  - ashlar: its plinth course and how its courses turn a corner;
  - cob: its rounded corners and the bearing of its lintels;
  - logs: how far log ends stand past a corner, the half-course step between two log walls, the
    settling gap over a buck;
  - weatherboard: its corner boards and casings;
  - canvas: the rail and the lacing of a canvas wall.
- The cut stone. No page read gives these as figures:
  - how far a face is out of flat, how true an arris is and how wide a joint is by grade of work
    (but the pointed face's quarter to half inch);
  - the width of a draft;
  - a quoin's height and a stone's length against its height;
  - every figure of wear by exposure;
  - granite against soft stone;
  - how a buttress is coursed.
- Masonry that spans. No page read gives these as figures:
  - the depth of an arch ring against its span;
  - the rule of the abutment (the geometric rule known as Blondel's is given from memory of the
    trade, with no page read);
  - the rise of a segmental arch, and how sharp a pointed arch usually is;
  - the offsets and weatherings of a buttress and its width;
  - where a vault springs;
  - the rebate, pintles and bar of a gate;
  - a town wall's batter and its thickness against its height.
- The foot of a wall, heights and age. No page read gives these as figures:
  - how far a threshold runs past its jambs as met, its thickness and how proud it stands;
  - a step's size, and the floor over the ground by kind;
  - a story's height by kind and standing;
  - how far a pitch strays from its usual;
  - every lean, wave and sag as a figure by matter, and the middle third as the limit of a lean;
  - a timber's taper, bow and wane;
  - how far a front sits off its line.
- Slate and stone slate: usual pitches, stone ridge pieces, the eave course's length. One page gives
  stone slate "generally 45 degrees or more".
- Barrel tile: its pitch range. One maker gives a minimum of 5 in 12, above the usual low pitches.
- Wood shingle: pitch, sizes, the doubled eave course. Makers and older tables disagree on pitch.
- The raised gable's dimensions, and the stack's height above the ridge.
- Rubble stone: the usual most of its thickness, and the span a stone lintel bridges. Pages found
  give only "usually more than 400 mm" and lintels of about 1 m. The sheets take 1.5 m as usual.
- Timber frame: the plinth's height, a jetty's projection, its stories as a rule.
- Boards and canvas: the plinth, the stories, a tent's ridge height.
- Floors: a historic flag's thickness, a beaten earth floor's thickness, joist spacing and span.
- Roof weights as classes: what a wall of each construction carries.
- Kinds of building: a town hall's outside stair, an inn's common room, a farm's dairy.
- Styles: window proportions and roof pitches as figures, bay widths.

They are the trade's usual orders of magnitude, marked (usual) where they are stated.

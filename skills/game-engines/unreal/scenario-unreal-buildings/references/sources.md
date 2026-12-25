# Sources

Cut out of this page: walls, their foot, cut stone and spans (pages `sources-walls` and `sources` of
scenario-unreal-stone), [kinds and growth of buildings](sources-kinds.md).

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

In a sheet of its own: page `sources-roofing` of scenario-unreal-timber.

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

What a trade waits for is said in its own skill (page `sources` of scenario-unreal-timber and
scenario-unreal-stone).

- Bodies: a lower range under a lower roof. Shared walls: a party wall's thickness, the rule of no
  opening in it, stacks on party walls. No page read gives them as figures.
- Growth: a shelter closed with walls under its plates, the straight joint of a lengthened range, a
  story raised on old walls, pad stones and braces of a post. Building sites: the bay of a pole
  scaffold, how a ladder and a tarpaulin are lashed, stacks, a mortar bed. No page read gives them.
- Heights and age. No page read gives these as figures:
  - a story's height by kind and standing;
  - how far a pitch strays from its usual;
  - every lean, wave and sag as a figure by matter, and the middle third as the limit of a lean;
  - a timber's taper, bow and wane;
  - how far a front sits off its line.
- The raised gable's dimensions. A beaten earth floor's thickness.
- Roof weights as classes: what a wall of each construction carries.
- Kinds of building: a town hall's outside stair, an inn's common room, a farm's dairy.
- Styles: window proportions and roof pitches as figures, bay widths.

They are the trade's usual orders of magnitude, marked (usual) where they are stated.

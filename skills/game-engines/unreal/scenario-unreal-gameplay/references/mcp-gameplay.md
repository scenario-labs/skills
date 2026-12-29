# Gameplay through Epic's Unreal MCP toolsets on 5.9

Exact calls, read-backs and traps for Blueprints, widgets, input, data tables, tags, Gameplay
Effects, StateTrees, Behavior Trees, navigation, play-in-editor and automation tests. The recipes
below ran as written on 5.9.0 (2026-12-28, macOS on Apple silicon) in a Third Person project. On 5.8
the toolset names, the arguments and the graph language differ: use
[`mcp-gameplay-5.8.md`](mcp-gameplay-5.8.md) there.

How a call looks, references, errors and "running a slow task": scenario-unreal-expert,
`references/mcp-toolsets.md` and `references/channels.md`.

**Batch.** Four or more calls in a row go in one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call
(`ue_mcp.Mcp.python(code)`). `await call_tool("Toolset.Tool", argument=value)` returns the unwrapped
value and raises on failure, and `try` catches it. The last expression is the answer. A script that
fails keeps what it made before the failure, and `Create` refuses an existing asset: rerun with
another name, or drop the lines that passed. Every recipe is one such script. Change the first lines
only.

**Prelude** for the recipes that use `G`, the skill's `ue_gameplay.py`:

```python
import sys
sys.path.insert(0, "/path/to/scenario-unreal-gameplay/scripts")
import ue_gameplay as G
```

## Which tool for which intent

- **Blueprint class, variables, functions, compile**: `BlueprintToolsets.BlueprintToolset` (B1). It
  costs about 46,000 tokens to describe: call `describe_tools` with the names.
- **Graph logic as text**: `BlueprintToolsets.BlueprintDslToolset` (B1, B2, B3). `Docs` once per
  session, `FindNodeReferences` for a call head, `Schema` for its pins, then `Write`, or `Edit` with
  the revision of the last `Read`.
- **Components of a Blueprint**: `EditorToolset.ActorToolset.AddComponent` with `owner` = the
  Blueprint (B2).
- **Any property, Blueprint defaults included**: `EditorToolset.ObjectToolset.SetProperties`.
- **Widgets**: `UMGEditor.WidgetBlueprintEditorSubsystem` (B4).
- **Press a key or an Input Action in PIE**: `InputToolset.InputToolset.ApplyInput` (B3).
- **Data tables**: `EditorToolset.DataTableToolset` (B5). Curve tables, string tables, data assets,
  user-defined structs and enums have their own `EditorToolset` toolsets [not yet run].
- **Gameplay tags**: `GameplayTagsToolset.GameplayTagsToolset` (B5).
- **Gameplay Effects**: Python for the asset, `SetProperties` for its tags and modifiers (B6).
- **Gameplay Ability Blueprint**: `GASToolsets.GameplayAbilityToolset.CreateGameplayAbility`, then
  its graph with the DSL.
- **Ability system state in PIE**: `GASToolsets.AbilitySystemInspectorToolset` (B6).
- **StateTree**: Python builds it whole (B7). `state_tree_toolset.state_tree.StateTreeToolset` reads
  it and adds states and tasks, but has no tool that writes a transition.
- **Behavior Tree and blackboard**: `AIModuleToolset.BehaviorTreeToolset` (B8). EQS:
  `AIModuleToolset.EnvironmentQueryToolset` [not yet run].
- **Navigation questions**: `NavMeshToolset.NavMeshToolset`, read only (B9).
- **Level, PIE, players**: `EditorToolset.LevelToolset`, `EditorToolset.EditorAppToolset` (B9).
- **Automation tests**: `AutomationTestToolset.AutomationTestToolset` (B10).
- **Console, log**: `Engine.ConsoleSubsystem.RunConsoleCommand`,
  `Engine.LogSubsystem.GetLogEntries`.
- **ViewModels, CommonUI focus, gameplay cues, cheats**: `MVVMToolset`, `CommonUIToolset`,
  `GASToolsets.GameplayCueToolset`, `CheatsToolset` [not yet run].
- **Live Coding**: `LiveCodingToolset` is listed on every platform but works on Windows only. On a
  Mac `IsLiveCodingReady` is false, `EnableLiveCoding` does nothing and `CompileLiveCoding` fails
  with "Live Coding is not available in this build configuration": close the editor and build.

## Recipes

### B1. Blueprint with variables, a function and BeginPlay logic

```python
# recipe: B1
F, N = "/Game/Gameplay", "BP_Pickup"
import json
P, B = f"{F}/{N}", {"refPath": f"{F}/{N}.{N}"}
BP, DSL = "BlueprintToolsets.BlueprintToolset.", "BlueprintToolsets.BlueprintDslToolset."
await call_tool(BP + "Create", folderPath=F, assetName=N, assetType={"refPath": "/Script/Engine.Actor"})
await call_tool(BP + "AddVariable", blueprint=B, variableName="HealAmount", typeName="Float")
await call_tool(BP + "AddVariable", blueprint=B, variableName="bUsed", typeName="Boolean")
await call_tool(BP + "AddFunctionGraph", blueprint=B, graphName="ScaledHeal")
await call_tool(DSL + "Write", assetPath=P, dsl="""
(fn `ScaledHeal`
  (params (Multiplier :type "Float"))
  (returns (Result :type "Float"))
  (return (* (`self.HealAmount`) Multiplier)))
(event `self.ReceiveBeginPlay`
  (if (not (`self.bUsed`))
    (set `self.bUsed` true)
    (bind _heal (`self.ScaledHeal` 2.0))
    (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Conv_DoubleToString` _heal))))
""")
problems = await call_tool(BP + "CompileBlueprint", blueprint=B, bWarningsAsErrors=True)
await call_tool("EditorToolset.ObjectToolset.SetProperties", instance=B, values=json.dumps({"HealAmount": 25.0}))
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=P)
{"problems": problems, "graph": (await call_tool(DSL + "Read", assetPath=P))["dsl"]}
```

`problems` is an empty list. In PIE the actor prints 50.0. Set defaults after the compile: a new
variable is not on the class before it. Another parent works the same: a Blueprint parent is
`/Game/X/BP_Y.BP_Y_C`, and a gameplay ability, a StateTree task (B7) and a Behavior Tree task (B8)
are Blueprints too.

### B2. Pickup: components, overlap event with a cast, integer add, destroy

```python
# recipe: B2
F = "/Game/Gameplay"
import json
BP, DSL = "BlueprintToolsets.BlueprintToolset.", "BlueprintToolsets.BlueprintDslToolset."
SET, ADD = "EditorToolset.ObjectToolset.SetProperties", "EditorToolset.ActorToolset.AddComponent"
def ref(n): return {"refPath": f"{F}/{n}.{n}"}
def cls(p): return {"refPath": p}
await call_tool(BP + "Create", folderPath=F, assetName="BP_Collector", assetType=cls("/Script/Engine.Character"))
await call_tool(BP + "AddVariable", blueprint=ref("BP_Collector"), variableName="Coins", typeName="Integer")
await call_tool(BP + "CompileBlueprint", blueprint=ref("BP_Collector"), bWarningsAsErrors=True)
await call_tool(BP + "Create", folderPath=F, assetName="BP_Coin", assetType=cls("/Script/Engine.Actor"))
mesh = await call_tool(ADD, owner=ref("BP_Coin"), componentType=cls("/Script/Engine.StaticMeshComponent"), name="Mesh")
trig = await call_tool(ADD, owner=ref("BP_Coin"), componentType=cls("/Script/Engine.SphereComponent"), name="Trigger")
await call_tool(SET, instance=mesh, values=json.dumps({"StaticMesh": "/Engine/BasicShapes/Cylinder.Cylinder",
    "RelativeScale3D": {"X": 0.5, "Y": 0.5, "Z": 0.1}, "BodyInstance": {"CollisionProfileName": "NoCollision"}}))
await call_tool(SET, instance=trig, values=json.dumps({"SphereRadius": 120.0}))
await call_tool(DSL + "Write", assetPath=F + "/BP_Coin", dsl="""
(event `self.Trigger.OnComponentBeginOverlap`
  (params (OverlappedComponent) (OtherActor) (OtherComp) (OtherBodyIndex) (bFromSweep) (SweepResult))
  (bind _hero (cast `FOLDER/BP_Collector` OtherActor))
  (set `FOLDER/BP_Collector.Coins` _hero (+ (`FOLDER/BP_Collector.Coins` _hero) 1))
  (`self.K2_DestroyActor`))
""".replace("FOLDER", F))
problems = await call_tool(BP + "CompileBlueprint", blueprint=ref("BP_Coin"), bWarningsAsErrors=True)
for n in ("BP_Collector", "BP_Coin"):
    await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=f"{F}/{n}")
{"trigger": trig, "events": (await call_tool(BP + "ListComponentEvents", component=trig))[:3], "problems": problems}
```

A component template comes back as `/Game/X/BP.BP_C:Trigger_GEN_VARIABLE`. In PIE the collector goes
from 0 to 1 coin and the coin is gone (B9). The cast makes the coin keep the collector's class
loaded: for optional content use an interface or a C++ base.

- `AddComponent` hangs components under an automatic `DefaultSceneRoot`: add no root of your own.
- Child Blueprint with one changed component: create it with `/Game/X/BP_Coin.BP_Coin_C` as parent,
  take `G.blueprint_components(child)["Trigger"].get_path_name()`, check that the path names the
  child, then `SetProperties` on it, compile and save. The parent's file stayed identical (5.9.0).

### B3. Enhanced Input events in a Blueprint, pressed in PIE

```python
# recipe: B3
F, ACTION = "/Game/Gameplay", "/Game/Input/Actions/IA_Jump"
BP, DSL = "BlueprintToolsets.BlueprintToolset.", "BlueprintToolsets.BlueprintDslToolset."
B = {"refPath": F + "/BP_InputHero.BP_InputHero"}
await call_tool(BP + "Create", folderPath=F, assetName="BP_InputHero", assetType={"refPath": "/Script/Engine.Character"})
await call_tool(BP + "AddVariable", blueprint=B, variableName="Presses", typeName="Integer")
await call_tool(DSL + "Write", assetPath=F + "/BP_InputHero", dsl="""
(event `EnhancedInput|ACTION`
  (:`Started`
    (set `self.Presses` (+ (`self.Presses`) 1))
    (`self.Jump`))
  (:`Completed` (`self.StopJumping`)))
(event `Key|F5`
  (:`Pressed` (`KismetSystemLibrary.PrintString` "F5 pressed")))
""".replace("ACTION", ACTION))
problems = await call_tool(BP + "CompileBlueprint", blueprint=B, bWarningsAsErrors=True)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=F + "/BP_InputHero")
{"problems": problems, "graph": (await call_tool(DSL + "Read", assetPath=F + "/BP_InputHero"))["dsl"]}
```

`FindNodeReferences` does not list these entries: write `EnhancedInput|<asset path>` directly. With
this pawn in a running PIE:

```python
# recipe: B3-press
ACTION = "/Game/Input/Actions/IA_Jump"
APPLY = "InputToolset.InputToolset.ApplyInput"
pawn = unreal.GameplayStatics.get_player_pawn(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(), 0)
a = await call_tool(APPLY, request={"entries": [{"action": {"refPath": ACTION + "." + ACTION.rsplit("/", 1)[-1]},
                                                 "value": {"x": 1, "y": 0, "z": 0}}], "durationSeconds": 0.3})
k = await call_tool(APPLY, request={"entries": [{"key": {"keyName": "F5"}, "value": {"x": 1, "y": 0, "z": 0}}], "durationSeconds": 0.2})
{"action": a["entries"], "key": k["entries"], "presses": pawn.get_editor_property("Presses")}
```

- An `action` entry reaches the pawn without a mapping context. A `key` entry goes through the
  mappings: `mappedTo` names the actions that heard it. Test both, since only the key proves the
  mapping.
- `bHasHandler` false means nothing is bound. A zero `value` is refused.
- A tap jumps lower than a held key: 47.5 cm for 0.1 s on the Third Person character, 127.5 cm held.
- Movement: `IA_Move` with `{"x": 0, "y": 1, "z": 0}` for 1 s walked that character forward.
- Input Actions and mapping contexts with modifiers and triggers:
  `G.apply_input_plan(G.input_plan())`.

### B4. HUD widget with a health bar and an update function

```python
# recipe: B4
F, N = "/Game/Gameplay", "WBP_HUD"
import json
P, W = f"{F}/{N}", {"refPath": f"{F}/{N}.{N}"}
UMG, OBJ = "UMGEditor.WidgetBlueprintEditorSubsystem.", "EditorToolset.ObjectToolset."
def cls(n): return {"refPath": "/Script/UMG." + n}
await call_tool(UMG + "CreateWidgetBlueprint", folderPath=F, assetName=N, parentClass=cls("UserWidget"))
root = (await call_tool(UMG + "CreateAndAddWidget", widgetBlueprint=W, widgetClass=cls("CanvasPanel"), widgetDisplayName="Root"))["widget"]
made = {}
for kind, name in (("ProgressBar", "HealthBar"), ("TextBlock", "HealthText")):
    made[name] = (await call_tool(UMG + "CreateAndAddWidget", widgetBlueprint=W, widgetClass=cls(kind),
                                  widgetDisplayName=name, parentWidget=root))["widget"]
    await call_tool(UMG + "ToggleWidgetAsVariable", widgetBlueprint=W, widget=made[name], bIsVariable=True)
for name, top, height in (("HealthBar", 40, 32), ("HealthText", 80, 40)):
    slot = json.loads(await call_tool(OBJ + "GetProperties", instance=made[name], properties=["Slot"]))["Slot"]
    await call_tool(OBJ + "SetProperties", instance=slot, values=json.dumps({"LayoutData": {
        "offsets": {"left": 40, "top": top, "right": 400, "bottom": height}}}))
await call_tool(UMG + "CompileWidgetBlueprint", widgetBlueprint=W)
await call_tool("BlueprintToolsets.BlueprintToolset.AddFunctionGraph", blueprint=W, graphName="UpdateHealth")
await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=P, dsl="""
(fn `UpdateHealth`
  (params (Current :type "Float") (Max :type "Float"))
  (`ProgressBar.SetPercent` (`self.HealthBar`) (/ Current Max))
  (`TextBlock.SetText` (`self.HealthText`) (`KismetTextLibrary.Conv_DoubleToText` Current)))
""")
ok = await call_tool(UMG + "CompileWidgetBlueprint", widgetBlueprint=W)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=P)
{"compiled": ok, "widgets": [w["widgetName"] for w in (await call_tool(UMG + "GetWidgets", widgetBlueprint=W))["widgets"]]}
```

- `CreateAndAddWidget` returns a record: the reference is its `widget` field.
- "Widget can't have children" means a second widget without a `parentWidget`, or a parent that is
  not a panel.
- A widget is a variable of the graph only after `ToggleWidgetAsVariable` and a compile.
- In a slot of a point anchor, `right` and `bottom` are the width and the height.

**From asset to screen: mapping context, 2D move, HUD, a door that slides.** Graph text of a coin
and door loop that ran in PIE on 5.9.0. `HUDWidget` is a variable of type
`/Game/Gameplay/WBP_HUD Object Reference`, `Slab` a component of the door:

```text
(event `self.ReceiveBeginPlay`
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (`EnhancedInputSubsystemInterface.AddMappingContext` :`self` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` _pc)
    :`MappingContext` "/Game/Input/IMC_Default.IMC_Default" :`Priority` 0)
  (bind _hud (`|CreateWidget` :`Class` "/Game/Gameplay/WBP_HUD.WBP_HUD_C" :`OwningPlayer` _pc))
  (set `self.HUDWidget` _hud)
  (`UserWidget.AddToViewport` :`self` _hud))
(event `EnhancedInput|/Game/Input/IA_Move`
  (params (ActionValue))
  (:`Triggered`
    (bind (_x _y) (`KismetMathLibrary.BreakVector2D` ActionValue))
    (`self.AddMovementInput` :`WorldDirection` (`Actor.GetActorForwardVector` self) :`ScaleValue` _y)
    (`self.AddMovementInput` :`WorldDirection` (`Actor.GetActorRightVector` self) :`ScaleValue` _x)))
(event `OpenDoor`
  (`KismetSystemLibrary.MoveComponentTo` :`Component` (`self.Slab`) :`TargetRelativeLocation` (0 0 460)
    :`bEaseOut` true :`bEaseIn` true :`OverTime` 0.8))
```

- A picture of the HUD needs an editor with a window. Offscreen, `CaptureGameViewport` answered "the
  viewport has no drawable area yet" and `Shot showui` wrote no file. Read the live text instead.

### B5. Data table and gameplay tags

```python
# recipe: B5
F, TABLE, TAG = "/Game/Gameplay", "DT_Health", "Cooldown.Ability.Dash"
import json
DT, TG = "EditorToolset.DataTableToolset.", "GameplayTagsToolset.GameplayTagsToolset."
ROW = "GameplayHealthSet.MaxHealth"
table = await call_tool(DT + "Create", folderPath=F, assetName=TABLE, schema={"refPath": "/Script/GameplayAbilities.AttributeMetaData"})
await call_tool(DT + "AddRows", dataTable=table, rowNames=[ROW])
await call_tool(DT + "SetRows", dataTable=table, values=json.dumps({ROW: {"BaseValue": 150.0}}))
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=f"{F}/{TABLE}")
if TAG not in await call_tool(TG + "ListTags", parentTag=TAG.rsplit(".", 1)[0]):
    await call_tool(TG + "AddTag", tagName=TAG, devComment="dash cooldown", tagSource="DefaultGameplayTags.ini")
{"rows": await call_tool(DT + "GetRows", dataTable=table, rowNames=[ROW]), "tag": await call_tool(TG + "GetTagInfo", tagName=TAG)}
```

- Row keys come back in lower camel case (`baseValue`) and are accepted in both spellings.
- `AddTag` wants all three arguments. An existing tag or an unknown source raises, and the message
  lists the sources. `AddTagSource` makes a new one.
- `SearchRowStructs(structName="...")` finds the row struct. Rows from a CSV:
  `DataTableToolset.ImportFile` [not yet run].

### B6. Cooldown effect with tags, fixed-damage twin, and a check in PIE

Needs the prelude, the tags, and an attribute set from C++ for the twin (`G.cpp_scaffold`).

```python
# recipe: B6
F, SRC = "/Game/Gameplay", None
import json
OBJ = "EditorToolset.ObjectToolset."
rep = G.create_gameplay_effect(F, "GE_Cooldown_Dash", "HAS_DURATION", 1.5, granted_tags=["Cooldown.Ability.Dash"])
for args in rep["object_tools"]:
    await call_tool(OBJ + "SetProperties", **args)
out = {"cooldown": G.finish_gameplay_effect(rep["path"])}
if SRC:
    twin = G.make_fixed_magnitude_variant(SRC, SRC + "_Debug")
    mods = await call_tool(OBJ + "GetProperties", instance=twin["cdo"], properties=["Modifiers"])
    out["set"] = await call_tool(OBJ + "SetProperties", instance=twin["cdo"], values=G.fixed_magnitude_values(mods, 25.0))
    out["twin"] = G.compile_and_save(unreal.load_asset(SRC + "_Debug"))
out
```

`SRC` is a damage effect that uses SetByCaller. A modifier from scratch, as `Modifiers` of the
effect's default object (`/Game/X/GE.Default__GE_C`):

```json
[
  {
    "Attribute": {
      "AttributeName": "Damage",
      "Attribute": "/Script/MyGame.GameplayHealthSet:Damage",
      "AttributeOwner": "/Script/MyGame.GameplayHealthSet"
    },
    "ModifierOp": "AddBase",
    "ModifierMagnitude": {
      "MagnitudeCalculationType": "SetByCaller",
      "SetByCallerMagnitude": { "DataTag": { "TagName": "Data.Damage" } }
    }
  }
]
```

- Python still refuses modifier magnitudes ("cannot be edited on instances"), and the tag component
  classes are still not in `unreal`. `SetProperties` writes both.
- `GetProperties` can give a hidden channel as `0`, and `SetProperties` refuses it: it wants
  `"Channel0"`. Send only the fields you change. `fixed_magnitude_values` does.
- In PIE, `Engine.ConsoleSubsystem.RunConsoleCommand(command="AbilitySystem.Effect.Apply GE_X")`:
  the SetByCaller effect left health at 100 and logged "magnitude had not yet been set by caller".
  The twin took it to 75, and the bound health bar read 0.75.
- `GASToolsets.AbilitySystemInspectorToolset` (`GetAttributeValues`, `GetGrantedAbilities`,
  `GetActiveTags`, `GetActiveEffects`, each with `actor`) reads the pawn back.

### B7. StateTree from nothing: Blueprint task, states, delays, transitions, controller

```python
# recipe: B7
F, SECONDS = "/Game/Gameplay", 0.5
import json
BP, DSL = "BlueprintToolsets.BlueprintToolset.", "BlueprintToolsets.BlueprintDslToolset."
SET, SAVE = "EditorToolset.ObjectToolset.SetProperties", "EditorToolset.AssetToolset.SaveAsset"
def ref(n): return {"refPath": f"{F}/{n}.{n}"}
async def make(n, parent): await call_tool(BP + "Create", folderPath=F, assetName=n, assetType={"refPath": parent})
async def done(n):
    await call_tool(BP + "CompileBlueprint", blueprint=ref(n), bWarningsAsErrors=True)
    await call_tool(SAVE, assetPath=f"{F}/{n}")
await make("STT_Say", "/Script/StateTreeModule.StateTreeTaskBlueprintBase")
await call_tool(BP + "AddVariable", blueprint=ref("STT_Say"), variableName="Message", typeName="String")
await call_tool(BP + "SetVariableInstanceEditable", blueprint=ref("STT_Say"), variableName="Message", bInstanceEditable=True)
await call_tool(DSL + "Write", assetPath=F + "/STT_Say", dsl="""
(event `self.ReceiveLatentEnterState`
  (params (Transition))
  (`KismetSystemLibrary.PrintString` (`self.Message`)))
""")
await done("STT_Say")
factory = unreal.StateTreeFactory()
factory.set_editor_property("state_tree_schema_class", unreal.load_class(None, "/Script/GameplayStateTreeModule.StateTreeAIComponentSchema"))
tree = unreal.AssetToolsHelpers.get_asset_tools().create_asset("ST_Bot", F, unreal.StateTree, factory)
data = unreal.StateTreeEditorData.get_editor_data(tree)
edit = unreal.get_editor_subsystem(unreal.StateTreeEditingSubsystem)
STATE = unreal.StateTreeStateType.STATE
root = data.sub_trees[0] if len(data.sub_trees) else data.add_sub_tree("Root", STATE)
states = {n: root.add_child_state(n, STATE) for n in ("Patrol", "Chase")}
for name, state in states.items():
    say = state.add_blueprint_task(unreal.EditorAssetLibrary.load_blueprint_class(F + "/STT_Say"))
    edit.get_node_instance_object(tree, say).set_editor_property("Message", "ST:" + name)
    edit.set_task_considered_for_completion(tree, say, False)
    wait = state.add_task(unreal.find_object(None, "/Script/StateTreeModule.StateTreeDelayTask"))
    values = edit.get_node_instance_data(tree, wait)
    with values.edit_value() as editor:
        editor.value.set_editor_property("duration", SECONDS)
    edit.set_node_instance_data(tree, wait, values)
for a, b in (("Patrol", "Chase"), ("Chase", "Patrol")):
    states[a].add_transition(unreal.StateTreeTransitionTrigger.ON_STATE_COMPLETED, unreal.StateTreeTransitionType.GOTO_STATE,
                             states[b], unreal.GameplayTag())
edit.mark_as_modified(tree)
result = edit.compile_with_result(tree)
unreal.EditorAssetLibrary.save_loaded_asset(tree)
await make("BP_BotController", "/Script/AIModule.AIController")
comp = await call_tool("EditorToolset.ActorToolset.AddComponent", owner=ref("BP_BotController"),
                       componentType={"refPath": "/Script/GameplayStateTreeModule.StateTreeAIComponent"}, name="Tree")
await call_tool(SET, instance=comp, values=json.dumps({"StateTreeRef": {"StateTree": F + "/ST_Bot.ST_Bot"}}))
await done("BP_BotController")
await make("BP_Bot", "/Script/Engine.Character")
await call_tool(SET, instance=ref("BP_Bot"), values=json.dumps({"AIControllerClass": F + "/BP_BotController.BP_BotController_C",
                                                               "AutoPossessAI": "PlacedInWorldOrSpawned"}))
await done("BP_Bot")
str(result)
```

- In PIE the log alternates `ST:Patrol` and `ST:Chase` every 0.5 s.
- The tree needs a schema before anything else: `state_tree_schema_class` on the factory, new on
  5.9. `G.create_state_tree(folder, name, schema="ai")` does it, and `template=` duplicates a tree.
- `Message` has to be instance editable, or Python refuses to set it on the task.
- A task that never finishes blocks "On State Completed" only while it is considered for completion.
- **Parameters per enemy**:
  `G.set_state_tree_parameters(controller, {"TargetMeleeDistance": 180.0}, tree=path)`. `tree` binds
  that tree first; without it the controller keeps the tree it has. Do not send them through
  `SetProperties`: it returns true and reads the value back, but the parameter is not marked
  overridden and the engine's getter still gives the tree's default.

### B8. Behavior Tree with a blackboard, a Blueprint task and its controller

```python
# recipe: B8
F = "/Game/Gameplay"
import json
BP, DSL, BT = "BlueprintToolsets.BlueprintToolset.", "BlueprintToolsets.BlueprintDslToolset.", "AIModuleToolset.BehaviorTreeToolset."
OBJ, SAVE = "EditorToolset.ObjectToolset.", "EditorToolset.AssetToolset.SaveAsset"
def ref(n): return {"refPath": f"{F}/{n}.{n}"}
def ai(n): return {"refPath": "/Script/AIModule." + n}
async def blueprint(n, parent, dsl=None, values=None):
    await call_tool(BP + "Create", folderPath=F, assetName=n, assetType={"refPath": parent})
    if dsl: await call_tool(DSL + "Write", assetPath=f"{F}/{n}", dsl=dsl)
    if values: await call_tool(OBJ + "SetProperties", instance=ref(n), values=json.dumps(values))
    await call_tool(BP + "CompileBlueprint", blueprint=ref(n), bWarningsAsErrors=True)
await blueprint("BTT_Say", "/Script/AIModule.BTTask_BlueprintBase", """
(event `self.ReceiveExecuteAI`
  (params (OwnerController) (ControlledPawn))
  (`KismetSystemLibrary.PrintString` "BT:say")
  (`self.FinishExecute` true))
""")
board = await call_tool(BT + "CreateBlackboardData", folderPath={"path": F}, assetName="BB_Guard")
await call_tool(BT + "AddBlackboardKey", blackboard=board, keyName="TargetActor", keyType=ai("BlackboardKeyType_Object"))
key = json.loads(await call_tool(OBJ + "GetProperties", instance=board, properties=["Keys"]))["Keys"][-1]["keyType"]
await call_tool(OBJ + "SetProperties", instance=key, values=json.dumps({"BaseClass": "/Script/Engine.Actor"}))
tree = await call_tool(BT + "CreateBehaviorTree", folderPath={"path": F}, assetName="BT_Guard")
await call_tool(BT + "SetBlackboard", behaviorTree=tree, blackboard=board)
top = await call_tool(BT + "AddRootComposite", behaviorTree=tree, compositeClass=ai("BTComposite_Selector"))
chase = await call_tool(BT + "AddComposite", parent=top, compositeClass=ai("BTComposite_Sequence"))
seen = await call_tool(BT + "AddDecorator", owner=chase, decoratorClass=ai("BTDecorator_Blackboard"))
move = await call_tool(BT + "AddTask", parent=chase, taskClass=ai("BTTask_MoveTo"))
for node in (seen, move):
    inst = await call_tool(BT + "GetNodeInstance", node=node)
    await call_tool(BT + "SetNodeBlackboardKey", node=inst, selectorPropertyName="BlackboardKey", keyName="TargetActor")
idle = await call_tool(BT + "AddComposite", parent=top, compositeClass=ai("BTComposite_Sequence"))
await call_tool(BT + "AddTask", parent=idle, taskClass={"refPath": F + "/BTT_Say.BTT_Say_C"})
wait = await call_tool(BT + "GetNodeInstance", node=await call_tool(BT + "AddTask", parent=idle, taskClass=ai("BTTask_Wait")))
await call_tool(OBJ + "SetProperties", instance=wait, values=json.dumps({"WaitTime": {"defaultValue": 0.5}}))
await blueprint("BP_GuardController", "/Script/AIModule.AIController", """
(event `self.ReceivePossess`
  (params (PossessedPawn))
  (`self.RunBehaviorTree` "FOLDER/BT_Guard.BT_Guard"))
""".replace("FOLDER", F))
await blueprint("BP_Guard", "/Script/Engine.Character", None, {"AutoPossessAI": "PlacedInWorldOrSpawned",
                "AIControllerClass": F + "/BP_GuardController.BP_GuardController_C"})
for n in ("BTT_Say", "BB_Guard", "BT_Guard", "BP_GuardController", "BP_Guard"):
    await call_tool(SAVE, assetPath=f"{F}/{n}")
{"keys": await call_tool(BT + "GetBlackboardKeyNames", blackboard=board), "branches": len(await call_tool(BT + "GetChildGraphNodes", parent=top))}
```

- In PIE the log prints `BT:say` every 0.5 s: the target is empty, so the idle branch runs. The
  chase branch was built, not played.
- "key 'TargetActor' is not accepted by the 'BlackboardKey' selector": MoveTo wants an Object key
  whose base class is Actor. The `BaseClass` line above is the fix.
- `folderPath` is `{"path": "/Game/X"}` in this toolset only.
- Node properties take the shape `GetProperties` returns: `WaitTime` is
  `{"defaultValue": 0.5, "key": "None"}`, not a number.

### B9. Level, navigation check, PIE proof, two players

```python
# recipe: B9
F, LEVEL = "/Game/Gameplay", "/Game/Maps/L_Gameplay"
LV, BP = "EditorToolset.LevelToolset.", "BlueprintToolsets.BlueprintToolset."
import json
def at(x, y, z, s=1.0):
    return {"translation": {"x": x, "y": y, "z": z}, "rotation": {"pitch": 0, "yaw": 0, "roll": 0}, "scale3D": {"x": s, "y": s, "z": 1.0}}
MODE = {"refPath": F + "/BP_PlayMode.BP_PlayMode"}
await call_tool(BP + "Create", folderPath=F, assetName="BP_PlayMode", assetType={"refPath": "/Script/Engine.GameModeBase"})
await call_tool("EditorToolset.ObjectToolset.SetProperties", instance=MODE, values=json.dumps({"DefaultPawnClass": F + "/BP_Collector.BP_Collector_C"}))
await call_tool(BP + "CompileBlueprint", blueprint=MODE, bWarningsAsErrors=True)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=F + "/BP_PlayMode")
await call_tool(LV + "CreateLevel", levelPath=LEVEL)
await call_tool(LV + "AddToSceneFromAsset", assetPath="/Engine/BasicShapes/Plane", name="Floor", xform=at(0, 0, 0, 100.0))
await call_tool(LV + "AddToSceneFromClass", actorType={"refPath": "/Script/Engine.PlayerStart"}, name="Start", xform=at(0, 0, 100))
await call_tool(LV + "AddToSceneFromClass", actorType={"refPath": "/Script/NavigationSystem.NavMeshBoundsVolume"}, name="Nav", xform=at(0, 0, 0, 30.0))
for n, x, y, z in (("BP_Coin", 600, 0, 60), ("BP_Pickup", 0, 900, 60), ("BP_Bot", 0, 1500, 100), ("BP_Guard", 0, -1500, 100)):
    await call_tool(LV + "AddToSceneFromAsset", assetPath=f"{F}/{n}", name=n + "_1", xform=at(x, y, z))
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property("default_game_mode", unreal.load_class(None, F + "/BP_PlayMode.BP_PlayMode_C"))
await call_tool(LV + "SaveCurrentLevel")
world.get_path_name()
```

The navigation data registers a few ticks after the volume. Build and check it in a second script,
about five seconds later. In the same script `ListNavData` is an empty list, and a rebuild sent too
early leaves 0 tiles. Run the script again while `tiles` is 0:

```python
# recipe: B9-nav
await call_tool("Engine.ConsoleSubsystem.RunConsoleCommand", command="RebuildNavigation")
W = {"refPath": "/Game/Maps/L_Gameplay.L_Gameplay"}
nav = (await call_tool("NavMeshToolset.NavMeshToolset.ListNavData", world=W))[0]
path = await call_tool("NavMeshToolset.NavMeshToolset.FindPath", world=W, navData=nav["navData"], agentName=nav["agentName"],
    start={"x": 0, "y": 0, "z": 0}, end={"x": 1000, "y": 1000, "z": 0}, bAllowPartialPath=False,
    areaCostOverrides=[], excludedAreaClasses=[], costLimit=0.0, maxPathPoints=32)
{"tiles": nav["activeTileCount"], "path": path["result"], "length": path["pathLength"]}
```

`FindPath` and `GetNavMeshBuildStatus` want every argument, the empty lists included. Then play:

```python
# recipe: B9-play
F = "/Game/Gameplay"
APP = "EditorToolset.EditorAppToolset."
await call_tool(APP + "StartPIE", options={"warmupSeconds": 2.0})
game = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(game, 0)
coin_class = unreal.load_class(None, F + "/BP_Coin.BP_Coin_C")
coins = unreal.GameplayStatics.get_all_actors_of_class(game, coin_class)
before = (pawn.get_editor_property("Coins"), len(coins))
pawn.set_actor_location(coins[0].get_actor_location(), False, True)
after = pawn.get_editor_property("Coins")
log = await call_tool("Engine.LogSubsystem.GetLogEntries", logCategory="LogBlueprintUserMessages", maxEntries=12)
await call_tool(APP + "StopPIE")
{"before": before, "coins_after": after, "log": log}
```

- PIE runs in a headless (`-nullrhi`) editor. Judge a destroyed actor in the next call, after a
  tick.
- `StartPIE` plays the open level. `StopPIE` raises when nothing runs.
- `load_level` discards unsaved changes to the open level, and refuses to open a level that has
  unsaved changes of its own (a fresh duplicate): save both first.
- **Two players**: `G.configure_play(2, "PIE_ListenServer")` before `StartPIE`, then
  `G.configure_play(1, "PIE_Standalone")`. `unreal.EditorLevelLibrary.get_pie_worlds(False)` gave
  two worlds with two characters each, and a GameMode on the server only. On 5.9 Python writes
  `unreal.LevelEditorPlaySettings`, and `SetProperties` refuses it ("class default data").
- Timed mechanics (jump apex, dash, cooldown) need samples over many frames: `G.pie_scenario` with
  `G.start_on_tick`, read in a later call.

### B10. Automation tests

Put tests in `Content/Python/Tests/test_*.py` (plain asserts) with the PythonAutomationTest plugin
on. The name is `Editor.Python.<ProjectName>.<dotted path>`.

```python
# recipe: B10
FILTER = "test_recipe"
AT = "AutomationTestToolset.AutomationTestToolset."
await call_tool(AT + "DiscoverTests", bForceRediscover=True)
names = (await call_tool(AT + "ListTests", nameFilter=FILTER))["tests"]
run = await call_tool(AT + "RunTests", testNames=names)
{"asked": len(names), "ran": run["total"], "failed": {t["name"]: t["errors"][-1:] for t in run["tests"] if t["state"] != "Success"}}
```

- **Compare `asked` with `ran`.** An unknown name is skipped: `total` 0 and `failed` 0 is not a
  pass.
- A test file added while the editor runs was not listed after `DiscoverTests`: restart the editor.
  An edited file runs with its new content.
- A test that creates a level passed in a headless editor. The crash seen there on 5.8.3 did not
  come back.

## Graph language traps

- A call head is a reference (`KismetSystemLibrary.PrintString`, `self.ScaledHeal`,
  `/Game/X/BP_Y.Coins`), never a palette id (`Development|PrintString`). The error names the right
  one.
- Another Blueprint's member takes the target first: ``(set `/Game/X/BP_Y.Coins` _hero 3)`` with
  `_hero` from a `cast`.
- "connect-failed" on a call to another object: name the target with ``:`self` ``, as in
  ``(`UserWidget.AddToViewport` :`self` _hud)``. Passed first without the keyword, it went to the
  next pin for `AddToViewport` and `AddMappingContext`, not for `TextBlock.SetText`.
- Two Blueprints with a function of the same name keep their own: `self.Twin` stays local. The 5.8
  mix-up did not come back, and `FindNodeReferences` lists members made in the same session.
- `Write` adds or replaces. Entries you leave out stay, and `warnings` lists them, the disabled
  BeginPlay, Tick and overlap placeholders included. Delete one with ``(event `Name` :!delete)``.
- `Read` renames local binds (`_heal` becomes `_result`) and spells Float as "Float
  (double-precision)". Its text is valid input.
- `Edit` with an old revision is refused ("Stale revision"): read again.
- An unknown pin is refused with the real pin list, and nothing is written.
- A number on a string pin is accepted: the write inserts a conversion node. Read back.
- `RemoveVariable` deletes the nodes that used it, the compile stays clean and the logic is gone:
  read the graph after it.
- A variable keeps its exact name: `self.bUsed`, never `self.Used`.
- `(params ...)` and `(returns ...)` on a `fn` create the pins, but the function graph has to exist
  (`AddFunctionGraph`).

## Property traps

- An object path has two parts: `/Game/X/BP.BP`. Without `.BP` the call is refused.
- `values` is a JSON string. A JSON object is refused on 5.9 (on 5.8 it did nothing and said ok).
- A wrong property name fails with the valid names, and a wrong shape with the expected shape.
- Native class defaults are refused: pass a Blueprint, its default object or a placed actor.

## When to use Python or a commandlet instead

- **Python in the same script**: Enhanced Input assets, defaults of C++ children (`G.set_defaults`,
  `G.set_component_defaults`), Gameplay Effect assets, whole StateTrees, PIE sampling, audits.
- **Headless commandlet** (`ue_run.run_python`): bulk work and the reload check from disk after a
  session.
- **C++**: attribute sets, ability system wiring, ability logic, StateTree tasks that run hot, row
  structs. `G.cpp_scaffold()` compiles on 5.9.0 without errors or warnings.
- Epic's in-editor skills (`ToolsetRegistry.AgentSkillToolset`: `ListSkills`, `GetSkills`) cover
  Blueprint basics that these recipes do not repeat.

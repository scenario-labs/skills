# Epic Unreal MCP toolsets in 5.9.0: what exists, who owns it, what a call looks like

Source: a snapshot of `list_toolsets` and `describe_toolsets` on UE 5.9.0 (launcher build, a blank
project that names no plugin): 119 toolsets, 2,354 tools. The purpose lines are ours. On 5.8.3 the
names and arguments differ: read [`mcp-toolsets-5.8.md`](mcp-toolsets-5.8.md) there. The live
`list_toolsets` answer wins over both. Regenerate after an engine update: `ue_mcp.snapshot(m, dir)`,
then `gen_toolset_map.py <dir> [toolset ...]`.

## How to call

- **Find**: `list_toolsets`, then `describe_toolsets(toolset_names=[...])`, which leaves schemas
  out, then `describe_tools(tool_names=["EditorToolset.ActorToolset.SetLabel"])` for the few you
  call. `include_schemas: true` on a whole toolset costs the tokens in the table below.
- **Call**: `call_tool(toolset_name, tool_name, arguments)`. Tool names are PascalCase, arguments
  camelCase, booleans start with `b` (`bRecursive`). The five toolsets whose path starts in
  lowercase keep `snake_case` tools. A wrong name comes back with the closest ones.
- **References** are `{"refPath": "/Game/Maps/L.L:PersistentLevel.Actor_0"}`: use the path a
  previous call returned.
- **Results** arrive as `{"returnValue": ...}`. Errors have `isError: true` and a text reason.
- **Batch**: `execute_python` runs a script with `unreal` and
  `await call_tool("Toolset.Tool", argument=value)`. Details: `channels.md`.
- **"Running a slow task"**: the editor refuses calls while it boots or compiles. Wait, then retry
  (`ue_mcp.wait_ready`).

## All toolsets

| Toolset                                                         | Tools | Describe tokens | Owner               | For                                                            |
| --------------------------------------------------------------- | ----- | --------------- | ------------------- | -------------------------------------------------------------- |
| `AIAssistantEditor.AIAssistantToolset`                          | 2     | 0.7k            | lead                | state of the in-editor assistant                               |
| `AgentPluginToolset.AgentPluginToolset`                         | 2     | 1.4k            | lead                | reads agent plugins and skills from configured folders         |
| `EditorToolset.EditorAppToolset`                                | 43    | 13.9k           | lead                | camera, selection, PIE, show flags, asset image                |
| `EditorToolset.ObjectToolset`                                   | 7     | 3.0k            | lead                | read and write properties of any object; list them first       |
| `EditorToolset.UndoHistoryToolset`                              | 4     | 2.6k            | lead                | undo history                                                   |
| `Engine.ConsoleSubsystem`                                       | 5     | 1.0k            | lead                | read, set and search cvars, run console commands               |
| `Engine.LogSubsystem`                                           | 4     | 1.1k            | lead                | output log by category and pattern                             |
| `SceneCaptureToolset.SceneCaptureToolset`                       | 14    | 31.4k           | lead                | viewport and camera captures, diagnostic modes, recordings     |
| `SlateInspectorToolset.SlateInspectorToolset`                   | 30    | 12.9k           | lead                | drive the editor UI: last resort                               |
| `ToolsetRegistry.AgentSkillToolset`                             | 4     | 1.1k            | lead                | Epic's in-editor skills: list, read, create                    |
| `WidgetExecutor.WidgetExecutorSubsystem`                        | 24    | 41.2k           | lead                | click, type and drag on found widgets                          |
| `WidgetFinder.WidgetFinderSubsystem`                            | 8     | 5.7k            | lead                | find live Slate widgets by query                               |
| `editor_toolset.toolsets.python_scripting.PythonScriptingTools` | 4     | 2.2k            | lead                | editor Python with `unreal`, batching, API lookup              |
| `EditorToolset.ActorToolset`                                    | 22    | 8.3k            | world-building      | labels, tags, transforms, bounds, components, look-at          |
| `EditorToolset.LevelToolset`                                    | 37    | 25.7k           | world-building      | the loaded level: load, place, find, group, merge, trace, save |
| `EditorToolset.PrimitiveToolset`                                | 4     | 3.7k            | world-building      | cube, sphere, cylinder, cone components                        |
| `Engine.WorldPartitionBlueprintLibrary`                         | 2     | 0.4k            | world-building      | World Partition actor descriptors, load and pin                |
| `PCGEditor.PCGEditorSubsystem`                                  | 42    | 16.5k           | world-building      | build, inspect and execute PCG graphs (second set)             |
| `PCGToolset.PCGSpatialToolset`                                  | 1     | 0.4k            | world-building      | run a PCG graph on an area at once                             |
| `PCGToolset.PCGToolset`                                         | 32    | 13.2k           | world-building      | PCG graphs: nodes, pins, parameters, instances, execution      |
| `UnrealEd.EditorActorSubsystem`                                 | 1     | 1.7k            | world-building      | resolve actor descriptors                                      |
| `ConfigSettingsToolset.ConfigSettingsToolset`                   | 12    | 3.2k            | pipeline-automation | project and editor settings sections                           |
| `EditorToolset.AssetToolset`                                    | 24    | 5.8k            | pipeline-automation | find, load, move, save, delete assets, metadata, references    |
| `EditorToolset.SoundWaveToolset`                                | 2     | 0.7k            | pipeline-automation | audio import and WAV export                                    |
| `EditorToolset.StaticMeshToolset`                               | 22    | 7.4k            | pipeline-automation | static mesh import, LODs, collision, Nanite, slots             |
| `EditorToolset.TextureToolset`                                  | 4     | 1.8k            | pipeline-automation | texture import, size, pixels, export                           |
| `FabToolset.FabToolset`                                         | 6     | 9.1k            | pipeline-automation | search Fab, install what the user owns                         |
| `FileSystemToolset.FileSystemToolset`                           | 9     | 3.8k            | pipeline-automation | files on disk, text edits, HTTPS downloads                     |
| `GameFeaturesToolset.GameFeaturesToolset`                       | 14    | 4.2k            | pipeline-automation | game feature plugins                                           |
| `MediaToolset.MediaToolset`                                     | 4     | 3.0k            | pipeline-automation | read images, sample video files                                |
| `PluginToolset.PluginToolset`                                   | 24    | 7.9k            | pipeline-automation | list, enable, create, edit plugins                             |
| `SourceControl.SourceControlHelpers`                            | 42    | 14.5k           | pipeline-automation | check out, add, submit, status                                 |
| `EditorToolset.CurveAtlasToolset`                               | 13    | 6.3k            | materials           | curve atlases and gradients                                    |
| `EditorToolset.MaterialInstanceToolset`                         | 14    | 4.3k            | materials           | material instances and overrides                               |
| `EditorToolset.MaterialToolset`                                 | 25    | 9.5k            | materials           | material and function graphs, parameters, compile              |
| `TextureGraphToolset.TextureGraphTools`                         | 18    | 11.2k           | materials           | TextureGraph assets                                            |
| `AnimBlueprintToolset.AnimBlueprintDslToolset`                  | 5     | 2.4k            | animation           | Animation Blueprint graphs as text                             |
| `ControlRigEditor.ControlRigSequencerEditorLibrary`             | 238   | 133.7k          | animation           | Control Rig in Sequencer: keys, layers, spaces, bake           |
| `EditorToolset.SkeletalMeshToolset`                             | 22    | 8.3k            | animation           | skeletal mesh import, bones, sockets, morphs, LODs             |
| `IKRigEditor.IKRetargetEvaluationToolset`                       | 13    | 35.8k           | animation           | run a retarget and measure it                                  |
| `IKRigEditor.IKRetargetOpToolset`                               | 70    | 86.8k           | animation           | settings of retarget ops                                       |
| `IKRigEditor.IKRetargeterToolset`                               | 89    | 34.6k           | animation           | IK Retargeter assets, poses, op stack                          |
| `IKRigEditor.IKRigSolverToolset`                                | 20    | 18.8k           | animation           | IK Rig solver settings                                         |
| `IKRigEditor.IKRigToolset`                                      | 63    | 20.7k           | animation           | IK Rig: chains, goals, solvers, preview mesh                   |
| `OptimusScripting.DeformerGraphScriptingSubsystem`              | 62    | 32.1k           | animation           | Deformer Graphs                                                |
| `PhysicsToolsets.PhysicsAssetToolset`                           | 17    | 7.2k            | animation           | physics assets                                                 |
| `RewindDebuggerToolset.RewindDebuggerToolset`                   | 12    | 4.1k            | animation           | Rewind Debugger recordings                                     |
| `SequencerAnimTools.SequencerAnimToolsEditorLibrary`            | 29    | 16.7k           | animation           | motion trails, Time Posing, pivots                             |
| `SkeletalMeshEditor.SkeletalMeshEditorSubsystem`                | 40    | 21.4k           | animation           | skeletal mesh editing functions                                |
| `SkeletalMeshModelingTools.SkeletalMeshConversionSubsystem`     | 1     | 1.0k            | animation           | convert a static mesh to skeletal                              |
| `animation_toolset.toolsets.controlrig.ControlRigTools`         | 44    | 26.4k           | animation           | Control Rig hierarchy, controls, graphs                        |
| `AnimationAssistantToolset.SequencerDirectorToolset`            | 4     | 3.2k            | cinematics          | Director Blueprint endpoints                                   |
| `EaseCurveTool.EaseCurveToolSubsystem`                          | 4     | 2.0k            | cinematics          | ease curves on selected keys                                   |
| `LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary`       | 36    | 6.8k            | cinematics          | open, play, playhead, selection, lock                          |
| `LevelSequenceEditor.LevelSequenceEditorSubsystem`              | 145   | 41.1k           | cinematics          | create, bind, copy, convert in the open sequence               |
| `SequenceValidator.SequenceValidatorSubsystem`                  | 2     | 1.5k            | cinematics          | validation rules for sequences                                 |
| `SequencerScripting.MovieSceneBindingExtensions`                | 9     | 3.5k            | cinematics          | tracks, names and children of a binding                        |
| `SequencerScripting.MovieSceneBindingTagExtensions`             | 5     | 1.5k            | cinematics          | binding tags                                                   |
| `SequencerScripting.MovieSceneConditionExtensions`              | 9     | 2.5k            | cinematics          | runtime conditions                                             |
| `SequencerScripting.MovieSceneDoubleVectorTrackExtensions`      | 2     | 0.6k            | cinematics          | channel count                                                  |
| `SequencerScripting.MovieSceneEventTrackExtensions`             | 2     | 0.7k            | cinematics          | event sections                                                 |
| `SequencerScripting.MovieSceneFloatVectorTrackExtensions`       | 2     | 0.6k            | cinematics          | channel count                                                  |
| `SequencerScripting.MovieSceneFolderExtensions`                 | 15    | 5.1k            | cinematics          | outliner folders                                               |
| `SequencerScripting.MovieScenePropertyTrackExtensions`          | 4     | 1.2k            | cinematics          | property name and path of a track                              |
| `SequencerScripting.MovieSceneSectionEasingExtensions`          | 4     | 0.9k            | cinematics          | easing functions                                               |
| `SequencerScripting.MovieSceneSectionExtensions`                | 65    | 26.3k           | cinematics          | ranges, channels, keys, blend and ease settings                |
| `SequencerScripting.MovieSceneSequenceExtensions`               | 50    | 16.9k           | cinematics          | tracks, bindings, ranges, rates, marks, folders                |
| `SequencerScripting.MovieSceneTimeWarpExtensions`               | 6     | 1.6k            | cinematics          | time warp                                                      |
| `SequencerScripting.MovieSceneTrackExtensions`                  | 16    | 4.5k            | cinematics          | sections of a track                                            |
| `SequencerScriptingEditor.SequencerToolsFunctionLibrary`        | 11    | 6.4k            | cinematics          | FBX and anim sequence export and import, event endpoints       |
| `TemplateSequenceEditor.TemplateSequenceEditorSubsystem`        | 2     | 0.9k            | cinematics          | camera animation sequences                                     |
| `AIModuleToolset.BehaviorTreeToolset`                           | 25    | 8.7k            | gameplay            | Behavior Tree read and edit                                    |
| `AIModuleToolset.EnvironmentQueryToolset`                       | 14    | 4.5k            | gameplay            | EQS queries                                                    |
| `BlueprintToolsets.BlueprintDslToolset`                         | 7     | 3.1k            | gameplay            | Blueprint graphs as text                                       |
| `BlueprintToolsets.BlueprintToolset`                            | 97    | 46.1k           | gameplay            | Blueprint graphs, variables, functions, compile                |
| `CheatsToolset.CheatsToolset`                                   | 2     | 0.7k            | gameplay            | list and run cheats                                            |
| `CommonUIToolset.CommonUIToolset`                               | 15    | 8.9k            | gameplay            | CommonUI activation and focus in PIE                           |
| `DataRegistryToolset.DataRegistryTools`                         | 7     | 2.9k            | gameplay            | data registries, read only                                     |
| `EditorToolset.CurveTableToolset`                               | 10    | 3.1k            | gameplay            | curve tables                                                   |
| `EditorToolset.DataAssetToolset`                                | 2     | 0.6k            | gameplay            | data assets                                                    |
| `EditorToolset.DataTableToolset`                                | 11    | 3.1k            | gameplay            | data tables                                                    |
| `EditorToolset.StringTableToolset`                              | 9     | 2.4k            | gameplay            | string tables                                                  |
| `EditorToolset.UserDefinedEnumToolset`                          | 8     | 2.3k            | gameplay            | user-defined enums                                             |
| `EditorToolset.UserDefinedStructToolset`                        | 14    | 5.1k            | gameplay            | user-defined structs                                           |
| `GASToolsets.AbilitySystemInspectorToolset`                     | 4     | 1.7k            | gameplay            | runtime ability system state                                   |
| `GASToolsets.AttributeSetToolset`                               | 2     | 0.9k            | gameplay            | attribute sets                                                 |
| `GASToolsets.GameplayAbilityToolset`                            | 1     | 0.5k            | gameplay            | create ability Blueprints                                      |
| `GASToolsets.GameplayCueToolset`                                | 7     | 2.1k            | gameplay            | gameplay cues                                                  |
| `GameplayTagsToolset.GameplayTagsToolset`                       | 11    | 3.1k            | gameplay            | gameplay tags                                                  |
| `InputToolset.InputToolset`                                     | 2     | 3.8k            | gameplay            | press keys or input actions in PIE                             |
| `LiveCodingToolset.LiveCodingToolset`                           | 3     | 0.5k            | gameplay            | Live Coding compile (Windows feature)                          |
| `MVVMToolset.MVVMToolset`                                       | 36    | 22.4k           | gameplay            | ViewModels and bindings                                        |
| `NavMeshToolset.NavMeshToolset`                                 | 21    | 37.7k           | gameplay            | navigation mesh questions, read only                           |
| `RewindDebuggerVLogToolset.RewindDebuggerVLogToolset`           | 1     | 1.7k            | gameplay            | Visual Logger recordings                                       |
| `SlateDebugger.SlateDebuggerSubsystem`                          | 9     | 17.8k           | gameplay            | focus and navigation debugging                                 |
| `UMGEditor.UMGDebuggerSubsystem`                                | 6     | 1.8k            | gameplay            | widget lifetime at runtime                                     |
| `UMGEditor.WidgetBlueprintEditorSubsystem`                      | 47    | 28.1k           | gameplay            | Widget Blueprints                                              |
| `WidgetStaticAnalysisToolset.WidgetStaticAnalysisToolset`       | 5     | 7.6k            | gameplay            | static checks on widget trees                                  |
| `WorldConditionsToolset.WorldConditionTools`                    | 2     | 1.1k            | gameplay            | world conditions, read only                                    |
| `conversation_toolset.toolsets.conversation.ConversationTools`  | 7     | 2.7k            | gameplay            | conversation graphs, read only                                 |
| `editor_toolset.toolsets.blueprint_diff.BlueprintDiffTools`     | 3     | 1.1k            | gameplay            | Blueprint diffs as HTML                                        |
| `state_tree_toolset.state_tree.StateTreeToolset`                | 49    | 23.3k           | gameplay            | StateTree read and edit                                        |
| `ChaosClothAssetToolset.ChaosClothAssetToolset`                 | 7     | 3.0k            | vfx                 | Chaos cloth assets                                             |
| `DataflowAgent.DataflowAgentToolset`                            | 23    | 6.6k            | vfx                 | Dataflow graph editing                                         |
| `DataflowEditor.DataflowScriptingSubsystem`                     | 47    | 28.7k           | vfx                 | Dataflow graphs, second set                                    |
| `NiagaraToolsets.NiagaraToolset_Assets`                         | 4     | 2.8k            | vfx                 | find module scripts, metadata                                  |
| `NiagaraToolsets.NiagaraToolset_Blueprint`                      | 2     | 1.1k            | vfx                 | wrap a system in a Blueprint                                   |
| `NiagaraToolsets.NiagaraToolset_Component`                      | 4     | 11.6k           | vfx                 | variables of a placed system                                   |
| `NiagaraToolsets.NiagaraToolset_Info`                           | 1     | 0.3k            | vfx                 | enum information                                               |
| `NiagaraToolsets.NiagaraToolset_System`                         | 46    | 121.4k          | vfx                 | Niagara systems, emitters, modules, inputs                     |
| `AutomationTestToolset.AutomationTestToolset`                   | 7     | 3.4k            | performance         | discover, run and read automation tests                        |
| `PerfToolset.CsvProfilerToolset`                                | 5     | 3.8k            | performance         | CSV profiler captures                                          |
| `PerfToolset.GpuProfilerToolset`                                | 1     | 0.4k            | performance         | GPU time per pass of a frame                                   |
| `PerfToolset.MemoryToolset`                                     | 1     | 0.8k            | performance         | process memory                                                 |
| `PerfToolset.StatsToolset`                                      | 4     | 1.4k            | performance         | CPU stats by group                                             |
| `CustomizableObjectEditor.CustomizableObjectScriptingSubsystem` | 78    | 76.8k           | none                | Mutable Customizable Objects                                   |
| `MetaSoundToolset.MetaSoundAuthoringToolset`                    | 24    | 28.6k           | none                | MetaSound graphs: write                                        |
| `MetaSoundToolset.MetaSoundDiscoveryToolset`                    | 7     | 5.6k            | none                | MetaSound node classes                                         |
| `MetaSoundToolset.MetaSoundInspectionToolset`                   | 13    | 13.1k           | none                | MetaSound graphs: read                                         |

## Renamed since 5.8.3

A 5.8.3 name missing here is unchanged. Tools moved from `snake_case` to `PascalCase` with the
toolset (`find_actors` is `FindActors`), and several changed their arguments: read the signature.

| 5.8.3 toolset                                                                                                            | 5.9.0                                                                                                                                                                                                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `EditorToolset.EditorAppToolset (CaptureViewport)`                                                                       | `SceneCaptureToolset.SceneCaptureToolset`                                                                                                                                                                                                                                                                           |
| `EditorToolset.EditorAppToolset (SearchCVars)`                                                                           | `Engine.ConsoleSubsystem`                                                                                                                                                                                                                                                                                           |
| `EditorToolset.LogsToolset`                                                                                              | `Engine.LogSubsystem`                                                                                                                                                                                                                                                                                               |
| `SemanticSearchToolset.SemanticSearchToolset`                                                                            | no toolset: use `AssetToolset.FindAssets`                                                                                                                                                                                                                                                                           |
| `UMGToolSet.UMGToolSet`                                                                                                  | `UMGEditor.WidgetBlueprintEditorSubsystem`                                                                                                                                                                                                                                                                          |
| `aimodule_toolset.toolsets.behavior_tree.BehaviorTreeTools`                                                              | `AIModuleToolset.BehaviorTreeToolset`                                                                                                                                                                                                                                                                               |
| `animation_toolset.toolsets.conditions.SequencerConditionTools`                                                          | `SequencerScripting.MovieSceneConditionExtensions`                                                                                                                                                                                                                                                                  |
| `animation_toolset.toolsets.controlrig_sequencer.SequencerControlRigTools`                                               | `ControlRigEditor.ControlRigSequencerEditorLibrary`                                                                                                                                                                                                                                                                 |
| `animation_toolset.toolsets.custom_bindings.SequencerCustomBindingTools`                                                 | `LevelSequenceEditor.LevelSequenceEditorSubsystem`                                                                                                                                                                                                                                                                  |
| `animation_toolset.toolsets.import_export.SequencerImportExportTools`                                                    | `SequencerScriptingEditor.SequencerToolsFunctionLibrary`                                                                                                                                                                                                                                                            |
| `animation_toolset.toolsets.keyframing.SequencerKeyframingTools and animation_toolset.toolsets.sequencer.SequencerTools` | `SequencerScripting.MovieSceneSectionExtensions`                                                                                                                                                                                                                                                                    |
| `animation_toolset.toolsets.outliner.SequencerOutlinerTools`                                                             | `LevelSequenceEditor.LevelSequenceEditorSubsystem`                                                                                                                                                                                                                                                                  |
| `animation_toolset.toolsets.sequencer.SequencerTools`                                                                    | `LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary`, `LevelSequenceEditor.LevelSequenceEditorSubsystem`, `SequencerScripting.MovieSceneBindingExtensions`, `SequencerScripting.MovieSceneFolderExtensions`, `SequencerScripting.MovieSceneSequenceExtensions`, `SequencerScripting.MovieSceneTrackExtensions` |
| `editor_toolset.toolsets.actor.ActorTools`                                                                               | `EditorToolset.ActorToolset`                                                                                                                                                                                                                                                                                        |
| `editor_toolset.toolsets.asset.AssetTools`                                                                               | `EditorToolset.AssetToolset`                                                                                                                                                                                                                                                                                        |
| `editor_toolset.toolsets.blueprint.BlueprintTools`                                                                       | `BlueprintToolsets.BlueprintToolset`                                                                                                                                                                                                                                                                                |
| `editor_toolset.toolsets.blueprint.BlueprintTools (graph DSL)`                                                           | `BlueprintToolsets.BlueprintDslToolset`                                                                                                                                                                                                                                                                             |
| `editor_toolset.toolsets.curve_table.CurveTableTools`                                                                    | `EditorToolset.CurveTableToolset`                                                                                                                                                                                                                                                                                   |
| `editor_toolset.toolsets.data_asset.DataAssetTools`                                                                      | `EditorToolset.DataAssetToolset`                                                                                                                                                                                                                                                                                    |
| `editor_toolset.toolsets.data_table.DataTableTools`                                                                      | `EditorToolset.DataTableToolset`                                                                                                                                                                                                                                                                                    |
| `editor_toolset.toolsets.material.MaterialTools`                                                                         | `EditorToolset.MaterialToolset`                                                                                                                                                                                                                                                                                     |
| `editor_toolset.toolsets.material_instance.MaterialInstanceTools`                                                        | `EditorToolset.MaterialInstanceToolset`                                                                                                                                                                                                                                                                             |
| `editor_toolset.toolsets.object.ObjectTools`                                                                             | `EditorToolset.ObjectToolset`                                                                                                                                                                                                                                                                                       |
| `editor_toolset.toolsets.primitive.PrimitiveTools`                                                                       | `EditorToolset.PrimitiveToolset`                                                                                                                                                                                                                                                                                    |
| `editor_toolset.toolsets.programmatic.ProgrammaticToolset`                                                               | `editor_toolset.toolsets.python_scripting.PythonScriptingTools`                                                                                                                                                                                                                                                     |
| `editor_toolset.toolsets.scene.SceneTools`                                                                               | `EditorToolset.LevelToolset`                                                                                                                                                                                                                                                                                        |
| `editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools`                                                                | `EditorToolset.SkeletalMeshToolset`                                                                                                                                                                                                                                                                                 |
| `editor_toolset.toolsets.static_mesh.StaticMeshTools`                                                                    | `EditorToolset.StaticMeshToolset`                                                                                                                                                                                                                                                                                   |
| `editor_toolset.toolsets.string_table.StringTableTools`                                                                  | `EditorToolset.StringTableToolset`                                                                                                                                                                                                                                                                                  |
| `editor_toolset.toolsets.texture.TextureTools`                                                                           | `EditorToolset.TextureToolset`                                                                                                                                                                                                                                                                                      |
| `state_tree_toolset.toolsets.state_tree.StateTreeTools`                                                                  | `state_tree_toolset.state_tree.StateTreeToolset`                                                                                                                                                                                                                                                                    |

## Common struct shapes

- `Vector {x: float, y: float, z: float}` (used 403 times)
- `Rotator {pitch: float, roll: float, yaw: float}` (used 152 times)
- `FrameNumber {value: int}` (used 134 times)
- `Vector2D {x: float, y: float}` (used 103 times)
- `LinearColor {a: float, b: float, g: float, r: float}` (used 87 times)
- `MovieSceneBindingProxy {bindingId: str, sequence: Ref<MovieSceneSequence>}` (used 84 times)
- `WidgetExecutorInputRecipient {description: str, type: enum(None|Widget|Preprocessor|Application), value: str}`
  (used 66 times)
- `NavLogWidgetRef {className: str, debugName: str, widgetId: str}` (used 56 times)
- `BoneReference {boneName: str}` (used 51 times)
- `FInstancedStruct {_structType: str}` (used 36 times)
- `RigElementKey {name: str, type: enum(None|Bone|Null|+7)}` (used 34 times)
- `ToolsetNiagaraTypeDefinition {bIsStatic: bool, classStructOrEnum: Ref<Object>}` (used 34 times)
- `IntPoint {x: int, y: int}` (used 33 times)
- `LevelSequenceOutlinerNodeHandle {focusedSequencePath: str, focusedTemplateId: int, label: str, nodePath: str, nodeType: str, rootSequencePath: str, sessionId: str}`
  (used 32 times)
- `MetasoundFrontendVersionNumber {major: int, minor: int}` (used 31 times)
- `MovieSceneNumericChannelDescriptor {channelIndex: int, channelName: str, channelType: enum(Float|Double), section: Ref<MovieSceneSection>}`
  (used 29 times)
- `NiagaraExt_StackItemReference {emitterName: str, inputNameStack: [str], moduleName: str, rendererIndex: int, scriptName: str, simulationStage: Ref<NiagaraSimulationStageBase>, system: Ref<NiagaraSystem>}`
  (used 29 times)
- `CustomizableObjectScriptingPropertyInfo {bIsInDetailsPanel: bool, bIsModified: bool, bIsReadOnly: bool, name: str, type: str, value: str}`
  (used 27 times)
- `Box {isValid: bool, max: {Vector}, min: {Vector}}` (used 25 times)
- `MetaSoundToolsetGraphMember {bIsConstructor: bool, dataType: str, default: str, name: str}` (used
  24 times)
- `BlueprintPinID {direction: enum(EGPD_Input|EGPD_Output), indexId: int, node: Ref<EdGraphNode>}`
  (used 24 times)
- `MetasoundFrontendClassName {name: str, namespace: str, variant: str}` (used 23 times)

## Signatures of the toolsets every task touches

### `EditorToolset.ActorToolset` (22 tools, describe is about 8269 tokens)

- `AddComponent(componentType: Ref<Object>, name: str, owner: Ref<Object>) -> Ref<ActorComponent>`
- `AddTag(actor: Ref<Actor>, tag: str) -> None`
- `Diff(newActor: Ref<Actor>, oldActor: Ref<Actor>) -> str`
- `GetActorBounds(actor: Ref<Actor>) -> {Box}`
- `GetActorTransform(actor: Ref<Actor>) -> {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}`
- `GetCanonicalActorState(actor: Ref<Actor>) -> str`
- `GetComponentActor(component: Ref<ActorComponent>) -> Ref<Actor>`
- `GetComponentTransform(component: Ref<SceneComponent>) -> {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}`
- `GetComponents(actor: Ref<Actor>, bIncludeEditorOnly?: bool, componentType?: Ref<Object>) -> [Ref<ActorComponent>]`
- `GetLabel(actor: Ref<Actor>) -> str`
- `GetParentComponent(component: Ref<SceneComponent>) -> Ref<SceneComponent>`
- `GetRootComponent(actor: Ref<Actor>) -> Ref<SceneComponent>`
- `GetTags(actor: Ref<Actor>) -> [str]`
- `GetUsedMaterials(component: Ref<PrimitiveComponent>) -> [Ref<MaterialInterface>]`
- `HasTag(actor: Ref<Actor>, tag: str) -> bool`
- `LookAt(actor: Ref<Actor>, target: {Vector}) -> None`
- `RemoveComponent(component: Ref<ActorComponent>) -> None`
- `RemoveTag(actor: Ref<Actor>, tag: str) -> None`
- `SetActorTransform(actor: Ref<Actor>, bWorldSpace?: bool, rotation?: {Rotator}, scale?: {Vector}, translation?: {Vector}) -> None`
- `SetComponentTransform(bWorldSpace?: bool, component: Ref<SceneComponent>, rotation?: {Rotator}, scale?: {Vector}, translation?: {Vector}) -> None`
- `SetLabel(actor: Ref<Actor>, label: str) -> None`
- `SetParentComponent(component: Ref<SceneComponent>, parent?: Ref<SceneComponent>) -> None`

### `EditorToolset.AssetToolset` (24 tools, describe is about 5814 tokens)

- `AddUserAssetTags(assetPath: str, tags: [str]) -> None`
- `CreateFolder(path: str) -> bool`
- `Delete(path: str) -> None`
- `Duplicate(newPath: str, path: str) -> bool`
- `Exists(path: str) -> bool`
- `FindAssets(filter?: {AssetSearchFilter}) -> [str]`
- `FixUpRedirectors(bDeleteRedirectors?: bool, path: str) -> None`
- `GetAssetClass(assetPath: str) -> str`
- `GetAssetContentRoots(bWritable?: bool, contains?: str) -> [str]`
- `GetAssetTags(assetPath: str) -> {..}`
- `GetDependencies(assetPath: str) -> [str]`
- `GetMetadataTags(assetPath: str) -> {..}`
- `GetReferencers(assetPath: str) -> [str]`
- `GetUserAssetTags(assetPath: str) -> [str]`
- `GetVirtualPaths(paths: [str]) -> [str]`
- `IsDirty(assetPath: str) -> bool`
- `ListFolders(bRecursive?: bool, rootPath: str) -> [str]`
- `LoadAsset(assetPath: str) -> Ref<Object>`
- `Move(newPath: str, path: str) -> bool`
- `ReloadAsset(assetPath: str) -> Ref<Object>`
- `RemoveUserAssetTags(assetPath: str, tags: [str]) -> None`
- `SaveAsset(assetPath: str) -> None`
- `UpdateMetadataTags(assetPath: str, removeTags?: [str], setTags?: [{AssetTagFilter}]) -> None`
- `ValidateAssets(assetPaths: [str]) -> {AssetValidationResult}`

### `EditorToolset.EditorAppToolset` (43 tools, describe is about 13919 tokens)

- `AddAssetsToCollection(assetPaths: [str], collection: {ContentBrowserCollectionInfo}) -> None`
- `CaptureAssetImage(assetPath: str) -> {ToolsetImage}`
- `CaptureEditorImage() -> {ToolsetImage}`
- `CloseEditorForAsset(assetPath: str, unsavedChanges: enum(Fail|Save|Discard)) -> int`
- `CreateCollection(collectionName: str, shareType: enum(Local|Private|Shared)) -> None`
- `DestroyCollection(collection: {ContentBrowserCollectionInfo}) -> None`
- `ExitEditor(bDiscardUnsavedChanges?: bool) -> None`
- `FocusOnActors(actors: [Ref<Actor>]) -> None`
- `GetActiveEditorModes() -> [str]`
- `GetAssetEditorSelection(asset: Ref<Object>) -> {AssetEditorSelection}`
- `GetAssetThumbnails(assetPaths: [str]) -> [{ToolsetImage}]`
- `GetCameraTransform() -> {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}`
- `GetCollectionAssets(collection: {ContentBrowserCollectionInfo}) -> [str]`
- `GetContentBrowserPath() -> str`
- `GetOpenAssets() -> [str]`
- `GetPivotLocation() -> {Vector}`
- `GetSelectedActors() -> [Ref<Actor>]`
- `GetSelectedAssets() -> [str]`
- `GetSelectedOutlinerFolders() -> [str]`
- `GetShowFlag(flagName: str) -> bool`
- `GetVisibleActors() -> [Ref<Actor>]`
- `IsPIERunning() -> bool`
- `ListCollections() -> [{ContentBrowserCollectionInfo}]`
- `ListEditorModes() -> [str]`
- `ListShowFlags() -> [{ShowFlagInfo}]`
- `OpenEditorForAsset(assetPath: str) -> None`
- `RemoveAssetsFromCollection(assetPaths: [str], collection: {ContentBrowserCollectionInfo}) -> None`
- `ScreenCoordsToWorld(coords: {Vector2D}, traceDistance?: float) -> {Vector}`
- `SelectActors(actors: [Ref<Actor>], bSelectSelectionParents?: bool) -> None`
- `SelectAssetEditorObjects(asset: Ref<Object>, objects: [Ref<Object>]) -> None`
- `SelectAssets(assetPaths: [str]) -> null`
- `SelectOutlinerFolders(folderPaths: [str]) -> None`
- `SetCameraTransform(rotation?: {Rotator}, translation?: {Vector}) -> None`
- `SetContentBrowserPath(path: str) -> None`
- `SetEditorMode(modeId: str) -> None`
- `SetPivotLocation(bSnapToGrid?: bool, location: {Vector}) -> None`
- `SetShowFlag(bEnabled: bool, flagName: str) -> None`
- `SetViewportViewMode(viewMode: enum(VMI_BrushWireframe|VMI_Wireframe|VMI_Unlit|+44)) -> None`
- `ShowNotification(expireDuration?: float, message: str, state?: enum(None|Pending|Success|Fail)) -> None`
- `ShowObject(object: Ref<Object>) -> None`
- `StartPIE(options?: {PIESessionOptions}) -> null`
- `StopPIE() -> null`
- `WorldPosToScreenCoords(position: {Vector}) -> {Vector2D}`

### `EditorToolset.LevelToolset` (37 tools, describe is about 25733 tokens)

- `AddActorsToDataLayer(actors: [Ref<Actor>], assetPath: str) -> None`
- `AddToSceneFromAsset(assetPath: str, bAllowSingletonDuplicate?: bool, bSnapToGround?: bool, name: str, parent?: Ref<Actor>, xform: {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}) -> Ref<Actor>`
- `AddToSceneFromClass(actorType: Ref<Object>, bAllowSingletonDuplicate?: bool, bSnapToGround?: bool, name: str, parent?: Ref<Actor>, xform: {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}) -> Ref<Actor>`
- `CommitLevelInstance(bDiscard?: bool, levelInstance: Ref<Actor>) -> None`
- `CreateDataLayerAsset(assetPath: str, bIsRuntime?: bool) -> Ref<DataLayerAsset>`
- `CreateLevel(bWorldPartition?: bool, levelPath: str) -> None`
- `CreateLevelInstance(levelPath: str, name: str, parent?: Ref<Actor>, xform: {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}) -> Ref<LevelInstance>`
- `DeleteFolder(folderPath: str) -> int`
- `Diff(newScenePath: str, oldScenePath: str) -> str`
- `EditLevelInstance(levelInstance: Ref<Actor>) -> None`
- `FindActors(filter?: {ActorSearchFilter}) -> [{ActorDesc}]`
- `GetActorAssetPath(actor: Ref<Actor>) -> str`
- `GetActorsInDataLayer(assetPath: str) -> [{ActorDesc}]`
- `GetActorsInFolder(bRecursive?: bool, folderPath: str, levelInstance?: {ActorDesc}) -> [{ActorDesc}]`
- `GetCollisionChannels() -> [enum(ObjectTypeQuery1|ObjectTypeQuery2|ObjectTypeQuery3|+3)]`
- `GetCurrentLevel() -> str`
- `GetDataLayers() -> [Ref<DataLayerInstance>]`
- `GetFolders(name?: str) -> [{SceneFolderGroup}]`
- `GetLevelInstanceLevel(levelInstance: {ActorDesc}) -> str`
- `GetParentLevelInstance(actor: {ActorDesc}) -> {ActorDesc}`
- `IsActorHidden(actor: Ref<Actor>) -> bool`
- `IsLevelInstanceLoaded(levelInstance: Ref<Actor>) -> bool`
- `LoadLevel(levelPath: str, unsavedChangesPolicy?: enum(Fail|Save|Discard)) -> None`
- `LoadLevelInstance(levelInstance: Ref<Actor>) -> null`
- `MergeActors(actors: [Ref<StaticMeshActor>], bDestroySourceActors?: bool, name?: str, outputPath: str) -> Ref<StaticMeshActor>`
- `RemoveActorsFromDataLayer(actors: [Ref<Actor>], assetPath: str) -> None`
- `RemoveFromScene(actor: Ref<Actor>) -> bool`
- `RenameFolder(newPath: str, oldPath: str) -> int`
- `ReplaceActorsWithAsset(actors: [Ref<Actor>], assetPath: str, bCopySourceProperties?: bool) -> [Ref<Actor>]`
- `ReplaceActorsWithClass(actorType: Ref<Object>, actors: [Ref<Actor>]) -> [Ref<Actor>]`
- `SaveActor(actor: Ref<Actor>) -> None`
- `SaveCurrentLevel() -> None`
- `SetActorFolder(actor: Ref<Actor>, folderPath: str) -> None`
- `SetActorHidden(actor: Ref<Actor>, bHidden: bool) -> None`
- `SweepWorld(actorsToIgnore?: [Ref<Actor>], collisionProfile?: str, end: {Vector}, halfHeight?: float, radius: float, start: {Vector}) -> {TraceWorldHit}`
- `TraceWorld(actorsToIgnore?: [Ref<Actor>], collisionProfile?: str, end: {Vector}, start: {Vector}) -> {TraceWorldHit}`
- `UnloadLevelInstance(levelInstance: Ref<Actor>) -> null`

### `EditorToolset.ObjectToolset` (7 tools, describe is about 3020 tokens)

- `GetClass(instance: Ref<Object>) -> Ref<Object>`
- `GetProperties(instance: Ref<Object>, properties: [str]) -> str`
- `GetPropertySchema(instance: Ref<Object>, maxDepth?: int, root?: str) -> str`
- `ListProperties(instance: Ref<Object>, maxDepth?: int, nameFilter?: str, root?: str) -> [str]`
- `ResetProperties(instance: Ref<Object>, properties: [str]) -> bool`
- `SearchSubclasses(baseClass: Ref<Object>, className?: str) -> [Ref<Object>]`
- `SetProperties(bOverrideUnchangedValues?: bool, instance: Ref<Object>, values: str) -> bool`

### `Engine.ConsoleSubsystem` (5 tools, describe is about 1018 tokens)

- `GetCVarValue(name: str) -> str`
- `RunConsoleCommand(command: str) -> [str]`
- `SearchCVars(name: str) -> str`
- `SearchConsoleCommands(name: str) -> {..}`
- `SetCVarValue(name: str, value: str) -> None`

### `Engine.LogSubsystem` (4 tools, describe is about 1141 tokens)

- `GetLogCategories(filter?: str, logFilePath?: str) -> [str]`
- `GetLogEntries(logCategory?: str, logFilePath?: str, maxCharsPerEntry?: int, maxEntries?: int, pattern?: str) -> [str]`
- `GetVerbosity(logCategory: str) -> str`
- `SetVerbosity(logCategory: str, verbosity: str) -> None`

### `SceneCaptureToolset.SceneCaptureToolset` (14 tools, describe is about 31368 tokens)

- `Capture(camera: {SceneCaptureCamera}, mode: str, options: {SceneCaptureOptions}, world: Ref<World>) -> {SceneCaptureResult}`
- `CaptureActiveEditorView(mode: str, options: {SceneCaptureOptions}) -> {SceneCaptureResult}`
- `CaptureEditorViewport(annotations?: {ViewportAnnotationConfig}, bShowUI?: bool, captureTransform?: {rotation: {Rotator}, scale3D: {Vector}, translation: {Vector}}, viewportId?: str) -> {SceneCaptureResult}`
- `CaptureGameViewport(maxResolution: int, world: Ref<World>) -> {SceneCaptureResult}`
- `DescribeMode(mode: str) -> {SceneCaptureModeDetails}`
- `GetActiveEditorView(viewportId?: str) -> {SceneCaptureCameraInfo}`
- `ListEditorViewports() -> [{SceneCaptureEditorViewport}]`
- `ListModes(bIncludeUnavailable: bool) -> [{SceneCaptureMode}]`
- `ListViewportRecordings() -> [{SceneCaptureRecordingStatus}]`
- `ListViews(world: Ref<World>) -> [{SceneCaptureCameraInfo}]`
- `ListWorlds() -> [{SceneCaptureWorldInfo}]`
- `RecordViewport(durationSeconds: float, options: {SceneCaptureRecordingOptions}) -> {SceneCaptureRecordingResult}`
- `StartViewportRecording(options: {SceneCaptureRecordingOptions}) -> {SceneCaptureRecordingStatus}`
- `StopViewportRecording(recordingId: str) -> {SceneCaptureRecordingResult}`

### `ToolsetRegistry.AgentSkillToolset` (4 tools, describe is about 1148 tokens)

- `CreateSkill(assetName: str, description: str, details: {AgentSkillDetails}, folderPath: str) -> str`
- `GetSkills(skillPaths: [str]) -> {..}`
- `ListSkills() -> {..}`
- `UpdateSkill(description: str, details: {AgentSkillDetails}, skillPath: str) -> bool`

### `editor_toolset.toolsets.python_scripting.PythonScriptingTools` (4 tools, describe is about 2202 tokens)

- `execute_python(script: {CodeBlock}) -> str`
- `get_symbol(name: str) -> str`
- `read_me() -> str`
- `search_symbols(accepts?: str, kinds?: [enum(CLASS|STRUCT|ENUM|+5)], match?: enum(NAME|SIGNATURE|DOCUMENTATION), max_results?: int, pattern?: str, returns?: str) -> {ApiSymbolSearch}`

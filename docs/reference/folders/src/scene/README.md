# src/scene

Scenes, worlds and the registries that make them. A scene is a JSON file that names, by registry name, the host systems of the process, the render passes, and the worlds: independent simulations, each with its own registry, Jolt physics, clock, random stream and fixed-rate list of systems. The same scene machinery serves the viewer (`dynamical`), the headless training host (`dynamical_train`) and the tests. Design: [docs/physical-agents/scenes.md](../../../../physical-agents/scenes.md) and [simulation.md](../../../../physical-agents/simulation.md).

Part of `dynamical_sim`. This folder holds no systems. The [registries](#registered-names) map scene names to systems and components defined elsewhere.

## Files

| File | Content |
|---|---|
| [`scene_def.h`](../../../../../src/scene/scene_def.h) | `SceneError` (file + JSON pointer), `SystemEntry`, `EntityDef`, `WorldDef`, `RendererDef`, `SceneDef`, `SceneLoadOptions`, `scene_passes`, `loadScene`, `loadPrefab`, `writeResolved` |
| [`scene_loader.cpp`](../../../../../src/scene/scene_loader.cpp) | The loader: includes, variables, substitution, file references, validation, prefabs, world entries, merge, the resolved dump |
| [`system_registry.h`](../../../../../src/scene/system_registry.h) / [`.cpp`](../../../../../src/scene/system_registry.cpp) | `SystemScope` (Host, World, Both), `SystemInfo` (factory, scope, `needs_renderer`), `registerSystem`, `findSystem`, `systemInfo<T>`; `registerSimSystems()` registers the library's core systems and components and calls every `register*()` of `dynamical_sim` |
| [`component_registry.h`](../../../../../src/scene/component_registry.h) / [`.cpp`](../../../../../src/scene/component_registry.cpp) | `ComponentInfo` (emplace from JSON, save to JSON), `registerComponent`, `findComponent`, `ComponentError`, `JsonFields` (typed optional fields, unknown keys refused), `toJson` |
| [`world.h`](../../../../../src/scene/world.h) / [`world.cpp`](../../../../../src/scene/world.cpp) | `WorldClock`, `WorldRng`, `WorldInfo`, `worldSeed`, `physicsConfig`, `worldClock`, `World`, `Worlds` |
| [`scenario_runner.h`](../../../../../src/scene/scenario_runner.h) / [`.cpp`](../../../../../src/scene/scenario_runner.cpp) | `ScenarioRunner`: load, create, preinit, init, step headless, `restart(seed)` |
| [`run_args.h`](../../../../../src/scene/run_args.h) / [`.cpp`](../../../../../src/scene/run_args.cpp) | `RunArgs`: `key=value` process arguments, `parseRunArgs` |
| [`probe.h`](../../../../../src/scene/probe.h) / [`.cpp`](../../../../../src/scene/probe.cpp) | `Probe`: behaviour CSV of `dynamical` (`probe=`) |

## Context variables defined here

| Name | Registry | Made by |
|---|---|---|
| [WorldClock](../../../components/WorldClock.md) | world | `World` constructor; `tick` advanced by `World::tick` |
| [WorldRng](../../../components/WorldRng.md) | world | `World` constructor, seeded `worldSeed(base_seed, index)` |
| [WorldInfo](../../../components/WorldInfo.md) | world | `World` constructor |
| [Worlds](../../../components/Worlds.md) | host (`dynamical`) | `Game` (src/view/game.cpp) when the scene has worlds |
| [RunArgs](../../../components/RunArgs.md) | host (`dynamical`) | `Game` |

`World` also emplaces [PhysicsWorld](../../../components/PhysicsWorld.md) (from the template's `physics` block) and [Parked](../../../components/Parked.md) (`false`), which are defined in `src/physics` and `src/logic/systems`.

## A scene file

`resources/scenes/<name>.scene.json` (or any path ending in `.json`). Top-level keys, and nothing else:

| Key | Meaning |
|---|---|
| `format_version` | `1` |
| `name` | The scene's name (the last file that has one wins) |
| `include` | Files under `resources/scenes/` read first (recursively, each once, cycles refused) |
| `variables` | `{ "<name>": { "type": "int\|float\|bool\|string", "default": v, "description": "..." } }` |
| `renderer` | `{ "passes": [...], "vr": true }`: passes from `terrain`, `grass`, `vegetation`, `animals`, `model`, `ui`, each once, in draw order. A rendered scene must include `common/desktop.json`. `dynamical_train` refuses the block |
| `host` | `{ "pre": [systems], "post": [systems] }` |
| `templates` | `{ "<name>": { "physics": {...}, "clock": {...}, "fixed": [systems], "entities": [entities] } }` |
| `worlds` | `[ { "template": "<name>", "count": n, "systems": { "replace": {...}, "remove": [...] }, "variables": {...}, "variable_files": [...] } ]` |
| `resolved_from` | Only in a resolved dump: `{ "scene", "includes" }` |

Every error is a `SceneError` that names the file as written in the scene tree and the JSON pointer of the culprit (`sandbox_view.scene.json: /host/pre/5/params: ...`). Command line errors name `<command line>` and `var.<name>`.

## How a scene loads (`loadScene`)

1. **Collect.** Reads the scene file and, depth first, its includes. The files list holds the includes first and the scene last. Every file included directly or not is remembered (this is used for the `common/desktop.json` rule).
2. **Check top-level keys** of every file. Without `allow_renderer`, a `renderer` block is refused before anything else.
3. **Variables.** Read from every file in order. A later file may change a default but not a type. Floats are stored as doubles.
4. **Command line.** `var.<name>=<value>` pairs, in order, so the last one wins. The value is parsed by the variable's type: `int` and `float` via `from_chars`; `bool` from `true`, `false`, `1` or `0`; `string` as is. An unknown variable is an error.
5. **Raw templates.** Every template is kept as written, before substitution, for world entries with variables of their own.
6. **Substitute** every string of every file, except the top-level `variables`, `include` and `resolved_from`:
   - A string that is exactly `${name}` becomes the variable's typed value, so `"count": "${num_worlds}"` becomes an integer.
   - `${name}` inside a longer string is replaced by its text: a string as is, any other value as JSON.
   - Then a string of the form `<file>.json#<key>` becomes a value read from that JSON file. The key is a top-level name, or a JSON pointer when it starts with `/`. The file is looked for under `resources/`, then as a path from the working directory, then in the source tree's library resources (the generated animal bodies). Files are read once per load.
7. **Validate** every file:
   - Every system entry must name a registered system of the right scope.
   - Every entity's components must exist and build (each is emplaced into a scratch registry, so a bad field fails at load time).
   - Template blocks must be objects.
   - World entries must name a template, and `count` must be a non-negative integer.
   - `variable_files` must exist.
8. **Merge** (described below), producing the `SceneDef` and the resolved dump.

### Systems in a list

A system entry is one of:
- `"Name"`
- `"Name@act"` or `"Name@observe"`
- `{ "name": "Name@phase", "params": { ... } }`

`params` goes to the system's factory: systems made with `systemInfo<T>` ignore it, others read it (for example `Sandbox`, `ModelWatcher`, `Policies`). Phases are refused at host scope. A `World` system at host scope, or a `Host` system in a world, is refused. A `needs_renderer` system is refused when the renderer is not allowed (`dynamical_train`).

### Host lists

`host.pre` and `host.post` of all files are concatenated in file order (includes first). Then each list keeps only the **last** occurrence of each name. A system runs once, and a later file that lists it again moves it to its own place. This is how `common/desktop.json`'s `Input`, `UI`, `PlayerControl`, `DebugMenu` can be re-listed by a scene in the order it wants. In `dynamical`, `Game` adds the `pre` entries to the host `SystemSet`'s Pre list and the `post` entries to its Post list. Every frame runs `pre_tick(dt)` then `post_tick(dt)`, after `renderer->prepare()` and before the render. `ScenarioRunner` ignores the host lists.

### Templates and world entries

A template (the last file defining a name wins) holds:
- `physics`: `threads`, `max_bodies`, `max_body_pairs`, `max_contacts`, `temp_bytes`, `gravity`, `substeps`, `allow_sleeping`, `friction_combine` / `restitution_combine` (`geometric`, `max`, `min`), `velocity_steps`, `position_steps`, `speculative_distance`, `penetration_slop`. Unknown keys are refused.
- `clock`: `physics_hz` (default 60), `control_hz` (default `physics_hz`). `physics_hz` must be a positive multiple of `control_hz`. `dt = 1 / physics_hz` and `decision_period = physics_hz / control_hz`.
- `fixed`: the world's systems, in order.
- `entities`: each one an object of `"<Component>": { fields }`, optionally with `"prefab": "<name>"`.

A world entry makes `count` worlds of a template (0 is allowed). `systems.replace` maps an entry of the template (matched by name **and** phase: `"TrainerActions@act"`) to another entry. This is how eval and view scenes put `Policy@act` or `Policies@act` in the trainer's slot. `systems.remove` drops entries. A name the template does not have is an error.

An entry with `variables` (values) or `variable_files` (files under `resources/scenes/` whose `variables` blocks are read as further declarations, such as `common/wheel_body.json`) re-resolves the raw template with those values over the scene's variables. The result is a template of its own named `<template>@<entry index>` in the resolved dump. `WorldInfo::template_name` and `World::template_name` drop the `@...`.

### Prefabs

`resources/prefabs/<name>.json` is a map of component name to fields, plus an optional `"extends": "<prefab>"`. The chain is resolved parent first (cycles refused) and every level is validated. Objects are deep-merged: a child's fields override the parent's field by field. An entity's own components are deep-merged over its prefab's. For example `{ "prefab": "ground_flat_wide" }` gives a `Ground` of 1200 x 10 x 1200 m.

### The resolved dump

`SceneDef::resolved` is what ran, and it is loadable as a scene itself. It contains:
- `variables` with their final values as defaults
- `renderer`
- the deduplicated `host` lists
- every template, including the `@` ones
- the world entries pointing at them
- `resolved_from: { scene, includes }`

`writeResolved` writes it: `dynamical_train` puts `scene.resolved.json` next to its log file. Loading a dump keeps its `resolved_from`.

## Worlds

**Creation** (`Worlds::create(scene, base_seed)`): the world entries in order, `count` each. A world's index runs across all entries, and its seed is `worldSeed(base_seed, index)` (splitmix64). The `World` constructor:
1. emplaces `PhysicsWorld(physicsConfig)`, `WorldClock`, `WorldRng(seed)`, `WorldInfo` and `Parked`
2. builds the `fixed` systems through the system registry, with their params, phase and registry name

**Lifecycle.**
- `preinit()`: every system's `preinit`.
- `init()`: first creates the template's entities, emplacing each component through the component registry (a bad field is a `SceneError` at the entity's path), then every system's `init`. Entities therefore exist in `init`, not in `preinit`.
- `finish()`: runs once (also from the destructor).

**A fixed tick** (`World::tick`): with `k = tick % decision_period`, `SystemSet::fixed_tick(dt, k == 0, k == period - 1)`, then `tick++`.

**Phases** (`SystemSet::fixed_tick`, in `src/logic/systems/system_set.cpp`):
- `Every` systems run every tick.
- `@act` systems run on the first tick of a decision window: the trainer's or a policy's actions go in there.
- `@observe` systems run on its last tick: observations, rewards and episode ends come out there.
- With a decision period of 1, both run on every tick, act first in list order.
- While `Parked::value` is true (a killed agent waiting for the end of its window), only `@observe` systems run.
- `fixed_observe_only()` runs the `@observe` systems alone with `h = 0`. The training host uses it for RESET: fresh observations without stepping.

**Stepping.** `Worlds::step(ticks, executor)` advances every world `ticks` fixed ticks. With an executor and more than one world, it runs one taskflow task per world in parallel. Worlds share nothing, so systems must keep to their own registry. In `dynamical` the host system `WorldStepper` steps them from the frame clock and `WorldView` draws them. `World::hash()` hashes every `RigidBody`'s pose, for determinism tests.

**`ScenarioRunner`** (tests, `dynamical_train`) loads the scene, creates, preinits and inits the worlds, and `step(ticks, executor)` advances them, marking a profiler frame each time. `restart(seed)` finishes the worlds and rebuilds them with a new base seed: the trainer's seed arrives only after the scene was loaded and checked.

**Randomness.** Systems draw from `WorldRng`, whose `uniform`, `normal` and `unitSphere` are defined in the engine. The `std::*_distribution` classes differ between standard libraries, so a world's run depends only on its seed.

## Command line

`parseRunArgs` reads `key=value` arguments:
- **Scene:** `scene`, and `var.<name>` (kept in order).
- **Process:** `mode`, `threads`, `ticks`, `episodes`, `seed`, `profile`.
- **Capture:** `capture`, `capture_dir`, `fixed_frame_dt` (accepts `1/60`), `window_hidden`, `exit_after_capture`, `gpu_times`, `capture_window`.
- **Rendering:** `ray_tracing`, `lighting`, `probe_rays`, `far_plants`.
- **Probe:** `probe`, `probe_entities`, `probe_every`.

Unknown keys are returned to the caller: `dynamical` passes them to its `Settings`, while `dynamical_train` refuses them. With `capture` or `probe`, `fixed_frame_dt` defaults to 1/60 and the window is hidden. `deterministic()` is `fixed_frame_dt > 0`.

`Probe` (`probe=<file.csv> probe_entities=RigidBody|Transform probe_every=60`): every `probe_every` frames of `dynamical`, it writes one row per host entity with a `Transform` (and a `RigidBody` unless `Transform` is asked for), sorted by entity id. The columns are `frame,index,entity,x,y,z,qw,qx,qy,qz`, and the file is flushed after each sample. It reads only the host registry.

## Registered names

Registration happens at start-up:
- `registerSimSystems()` (`dynamical_sim`): every main and the test main.
- `registerViewSystems()` (`src/view/register_view.cpp`): `dynamical` only. These systems need the renderer.
- `registerPolicySystems()` (`src/onnx`, with ONNX Runtime): `dynamical`, `dynamical_train` and the tests.

Registering a name twice replaces it. A registry name is what scenes write, independent of `System::name()` (`VRRoller` and `DesktopRoller` are one class with different params).

### Systems

Scope: Host (the process's host lists), World (a world's fixed list) or Both. "Renderer" is `needs_renderer`.

| Name | Class | Scope | Renderer | Class defined in | Registered in |
|---|---|---|---|---|---|
| [`AgentFactory`](../../../systems/AgentFactory.md) | `AgentFactorySys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`AnimalAgentView`](../../../systems/AnimalAgentView.md) | `AnimalAgentViewSys` | Host | yes | [`src/view/animal_view.h`](../../../../../src/view/animal_view.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`AnimalAnimation`](../../../systems/AnimalAnimation.md) | `AnimalAnimationSys` | Host | no | [`src/logic/animals/animal.h`](../../../../../src/logic/animals/animal.h) | [`src/logic/animals/animal_lineup.cpp`](../../../../../src/logic/animals/animal_lineup.cpp) |
| [`AnimalBotSteer`](../../../systems/AnimalBotSteer.md) | `AnimalBotSteerSys` | Host | no | [`src/logic/animals/steer.h`](../../../../../src/logic/animals/steer.h) | [`src/logic/animals/steer.cpp`](../../../../../src/logic/animals/steer.cpp) |
| [`AnimalChecks`](../../../systems/AnimalChecks.md) | `AnimalChecksSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalDrive`](../../../systems/AnimalDrive.md) | `AnimalDriveSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalEpisode`](../../../systems/AnimalEpisode.md) | `AnimalEpisodeSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalFactory`](../../../systems/AnimalFactory.md) | `AnimalFactorySys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalGait`](../../../systems/AnimalGait.md) | `AnimalGaitSys` | Host | no | [`src/logic/animals/gait.h`](../../../../../src/logic/animals/gait.h) | [`src/logic/animals/animal_lineup.cpp`](../../../../../src/logic/animals/animal_lineup.cpp) |
| [`AnimalGaitPlayer`](../../../systems/AnimalGaitPlayer.md) | `AnimalGaitPlayerSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalLineup`](../../../systems/AnimalLineup.md) | `AnimalLineupSys` | Host | no | [`src/logic/animals/animal_lineup.h`](../../../../../src/logic/animals/animal_lineup.h) | [`src/logic/animals/animal_lineup.cpp`](../../../../../src/logic/animals/animal_lineup.cpp) |
| [`AnimalObservation`](../../../systems/AnimalObservation.md) | `AnimalObservationSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalRewards`](../../../systems/AnimalRewards.md) | `AnimalRewardsSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalSoftGround`](../../../systems/AnimalSoftGround.md) | `AnimalSoftGroundSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalSync`](../../../systems/AnimalSync.md) | `AnimalSyncSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalTask`](../../../systems/AnimalTask.md) | `AnimalTaskSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalTermination`](../../../systems/AnimalTermination.md) | `AnimalTerminationSys` | World | no | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| [`AnimalWalkers`](../../../systems/AnimalWalkers.md) | `AnimalWalkersSys` | Host | no | [`src/logic/animals/gait_scene.h`](../../../../../src/logic/animals/gait_scene.h) | [`src/logic/animals/animal_lineup.cpp`](../../../../../src/logic/animals/animal_lineup.cpp) |
| [`BodyDrives`](../../../systems/BodyDrives.md) | `BodyDrivesSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`BodySync`](../../../systems/BodySync.md) | `BodySyncSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`BoxDrop`](../../../systems/BoxDrop.md) | `BoxDropSys` | World | no | [`src/logic/systems/box_drop.h`](../../../../../src/logic/systems/box_drop.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`BoxRing`](../../../systems/BoxRing.md) | `BoxRingSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`BoxThrower`](../../../systems/BoxThrower.md) | `BoxThrowerSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`CameraWalk`](../../../systems/CameraWalk.md) | `CameraWalkSys` | Host | yes | [`src/view/camera_walk.h`](../../../../../src/view/camera_walk.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`ChunkGenerator`](../../../systems/ChunkGenerator.md) | `ChunkGeneratorSys` | Host | no | [`src/logic/systems/chunk_systems.h`](../../../../../src/logic/systems/chunk_systems.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`ChunkManager`](../../../systems/ChunkManager.md) | `ChunkManagerSys` | Host | no | [`src/logic/systems/chunk_systems.h`](../../../../../src/logic/systems/chunk_systems.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`ControllersInput`](../../../systems/ControllersInput.md) | `ControllersInputSys` | Host | yes | [`src/view/player_input.h`](../../../../../src/view/player_input.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`DebugMenu`](../../../systems/DebugMenu.md) | `DebugMenuSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`DesktopRoller`](../../../systems/DesktopRoller.md) | `RollerPlayerSys` | Host | yes | [`src/view/roller_player.h`](../../../../../src/view/roller_player.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`DeVitaStepStat`](../../../systems/DeVitaStepStat.md) | `DeVitaStepStatSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot_energy.cpp`](../../../../../src/logic/agents/humanbot_energy.cpp) |
| [`Disturbances`](../../../systems/Disturbances.md) | `DisturbancesSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`DriveTargets`](../../../systems/DriveTargets.md) | `DriveTargetsSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`Energy`](../../../systems/Energy.md) | `EnergySys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot_energy.cpp`](../../../../../src/logic/agents/humanbot_energy.cpp) |
| [`EnergyFormulas`](../../../systems/EnergyFormulas.md) | `EnergyFormulasSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot_energy.cpp`](../../../../../src/logic/agents/humanbot_energy.cpp) |
| [`Episode`](../../../systems/Episode.md) | `EpisodeSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`Fabrik`](../../../systems/Fabrik.md) | `FabrikSys` | World | no | [`src/logic/agents/ik.h`](../../../../../src/logic/agents/ik.h) | [`src/logic/agents/ik.cpp`](../../../../../src/logic/agents/ik.cpp) |
| [`FixedCamera`](../../../systems/FixedCamera.md) | `FixedCameraSys` | Host | yes | [`src/view/fixed_camera.h`](../../../../../src/view/fixed_camera.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`Forest`](../../../systems/Forest.md) | `ForestSys` | Host | no | [`src/logic/vegetation/forest.h`](../../../../../src/logic/vegetation/forest.h) | [`src/logic/vegetation/forest.cpp`](../../../../../src/logic/vegetation/forest.cpp) |
| [`GaitBalance`](../../../systems/GaitBalance.md) | `GaitBalanceSys` | World | no | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| [`GaitBase`](../../../systems/GaitBase.md) | `GaitBaseSys` | World | no | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| [`GaitChecks`](../../../systems/GaitChecks.md) | `GaitChecksSys` | World | no | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| [`GaitFootIK`](../../../systems/GaitFootIK.md) | `GaitFootIKSys` | World | no | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| [`GaitHandIK`](../../../systems/GaitHandIK.md) | `GaitHandIKSys` | World | no | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| [`GaitRoutes`](../../../systems/GaitRoutes.md) | `GaitRoutesSys` | World | no | [`src/logic/agents/walk_routes.h`](../../../../../src/logic/agents/walk_routes.h) | [`src/logic/agents/walk_routes.cpp`](../../../../../src/logic/agents/walk_routes.cpp) |
| [`GaitView`](../../../systems/GaitView.md) | `GaitViewSys` | Host | yes | [`src/view/gait_view.h`](../../../../../src/view/gait_view.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`Grab`](../../../systems/Grab.md) | `GrabSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`GroundPlane`](../../../systems/GroundPlane.md) | `GroundPlaneSys` | World | no | [`src/logic/agents/ground_field.h`](../../../../../src/logic/agents/ground_field.h) | [`src/logic/agents/ground_field.cpp`](../../../../../src/logic/agents/ground_field.cpp) |
| [`GroundTerrain`](../../../systems/GroundTerrain.md) | `GroundTerrainSys` | World | no | [`src/logic/agents/ground_field.h`](../../../../../src/logic/agents/ground_field.h) | [`src/logic/agents/ground_field.cpp`](../../../../../src/logic/agents/ground_field.cpp) |
| [`Herds`](../../../systems/Herds.md) | `HerdSys` | Host | no | [`src/logic/animals/herd.h`](../../../../../src/logic/animals/herd.h) | [`src/logic/animals/animal_lineup.cpp`](../../../../../src/logic/animals/animal_lineup.cpp) |
| [`HerdWatch`](../../../systems/HerdWatch.md) | `HerdWatchSys` | Host | no | [`src/logic/animals/herd.h`](../../../../../src/logic/animals/herd.h) | [`src/logic/animals/animal_lineup.cpp`](../../../../../src/logic/animals/animal_lineup.cpp) |
| [`Hold`](../../../systems/Hold.md) | `HoldSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`Input`](../../../systems/Input.md) | `InputSys` | Host | yes | [`src/view/systems/input.h`](../../../../../src/view/systems/input.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`LookTurn`](../../../systems/LookTurn.md) | `LookTurnSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`ModelLineup`](../../../systems/ModelLineup.md) | `ModelLineupSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`ModelWatcher`](../../../systems/ModelWatcher.md) | `ModelWatcherSys` | Host | no | [`src/onnx/policy_systems.h`](../../../../../src/onnx/policy_systems.h) | [`src/onnx/policy_systems.cpp`](../../../../../src/onnx/policy_systems.cpp) |
| [`Mountables`](../../../systems/Mountables.md) | `MountablesSys` | Host | no | [`src/logic/player/mount.h`](../../../../../src/logic/player/mount.h) | [`src/logic/player/mount.cpp`](../../../../../src/logic/player/mount.cpp) |
| [`Mounting`](../../../systems/Mounting.md) | `MountingSys` | Host | no | [`src/logic/player/mount.h`](../../../../../src/logic/player/mount.h) | [`src/logic/player/mount.cpp`](../../../../../src/logic/player/mount.cpp) |
| [`MountSpawn`](../../../systems/MountSpawn.md) | `MountSpawnSys` | Host | no | [`src/logic/player/mount.h`](../../../../../src/logic/player/mount.h) | [`src/logic/player/mount.cpp`](../../../../../src/logic/player/mount.cpp) |
| [`MountSteering`](../../../systems/MountSteering.md) | `MountSteeringSys` | Host | no | [`src/logic/player/mount.h`](../../../../../src/logic/player/mount.h) | [`src/logic/player/mount.cpp`](../../../../../src/logic/player/mount.cpp) |
| [`MouseKeyboardInput`](../../../systems/MouseKeyboardInput.md) | `MouseKeyboardInputSys` | Host | yes | [`src/view/player_input.h`](../../../../../src/view/player_input.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`Observation`](../../../systems/Observation.md) | `ObservationSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`Physics`](../../../systems/Physics.md) | `PhysicsSys` | Host | no | [`src/physics/physics_sys.h`](../../../../../src/physics/physics_sys.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`PhysicsStep`](../../../systems/PhysicsStep.md) | `PhysicsStepSys` | World | no | [`src/physics/physics_sys.h`](../../../../../src/physics/physics_sys.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`PlayerControl`](../../../systems/PlayerControl.md) | `PlayerControlSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`PlayerLegs`](../../../systems/PlayerLegs.md) | `PlayerLegsSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`PlayerModels`](../../../systems/PlayerModels.md) | `PlayerModelsSys` | Host | yes | [`src/view/player_input.h`](../../../../../src/view/player_input.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`PlayerSpawn`](../../../systems/PlayerSpawn.md) | `PlayerSpawnSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`PlayerViewpoint`](../../../systems/PlayerViewpoint.md) | `PlayerViewpointSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`Policies`](../../../systems/Policies.md) | `AgentPoliciesSys` | World | no | [`src/onnx/agent_policy.h`](../../../../../src/onnx/agent_policy.h) | [`src/onnx/agent_policy.cpp`](../../../../../src/onnx/agent_policy.cpp) |
| [`Policy`](../../../systems/Policy.md) | `PolicySys` | World | no | [`src/onnx/policy_systems.h`](../../../../../src/onnx/policy_systems.h) | [`src/onnx/policy_systems.cpp`](../../../../../src/onnx/policy_systems.cpp) |
| [`Pursuit`](../../../systems/Pursuit.md) | `PursuitSys` | World | no | [`src/logic/agents/pursuit.h`](../../../../../src/logic/agents/pursuit.h) | [`src/logic/agents/pursuit.cpp`](../../../../../src/logic/agents/pursuit.cpp) |
| [`PursuitObserve`](../../../systems/PursuitObserve.md) | `PursuitObserveSys` | World | no | [`src/logic/agents/pursuit.h`](../../../../../src/logic/agents/pursuit.h) | [`src/logic/agents/pursuit.cpp`](../../../../../src/logic/agents/pursuit.cpp) |
| [`Rewards`](../../../systems/Rewards.md) | `RewardsSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`RiderSeat`](../../../systems/RiderSeat.md) | `RiderSeatSys` | Host | no | [`src/logic/player/mount.h`](../../../../../src/logic/player/mount.h) | [`src/logic/player/mount.cpp`](../../../../../src/logic/player/mount.cpp) |
| [`RigidBody`](../../../systems/RigidBody.md) | `RigidBodySys` | Both | no | [`src/physics/physics_sys.h`](../../../../../src/physics/physics_sys.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`RigPoseApply`](../../../systems/RigPoseApply.md) | `RigPoseApplySys` | World | no | [`src/logic/agents/ik.h`](../../../../../src/logic/agents/ik.h) | [`src/logic/agents/ik.cpp`](../../../../../src/logic/agents/ik.cpp) |
| [`Sandbox`](../../../systems/Sandbox.md) | `SandboxSys` | World | no | [`src/logic/sandbox/sandbox.h`](../../../../../src/logic/sandbox/sandbox.h) | [`src/logic/sandbox/sandbox.cpp`](../../../../../src/logic/sandbox/sandbox.cpp) |
| [`SandboxHeuristic`](../../../systems/SandboxHeuristic.md) | `SandboxHeuristicSys` | World | no | [`src/logic/sandbox/sandbox.h`](../../../../../src/logic/sandbox/sandbox.h) | [`src/logic/sandbox/sandbox.cpp`](../../../../../src/logic/sandbox/sandbox.cpp) |
| [`SandboxLife`](../../../systems/SandboxLife.md) | `SandboxLifeSys` | World | no | [`src/logic/sandbox/sandbox.h`](../../../../../src/logic/sandbox/sandbox.h) | [`src/logic/sandbox/sandbox.cpp`](../../../../../src/logic/sandbox/sandbox.cpp) |
| [`SandboxObserve`](../../../systems/SandboxObserve.md) | `SandboxObserveSys` | World | no | [`src/logic/sandbox/sandbox.h`](../../../../../src/logic/sandbox/sandbox.h) | [`src/logic/sandbox/sandbox.cpp`](../../../../../src/logic/sandbox/sandbox.cpp) |
| [`SandboxWatch`](../../../systems/SandboxWatch.md) | `SandboxWatchSys` | Host | yes | [`src/view/sandbox_watch.h`](../../../../../src/view/sandbox_watch.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`Sky`](../../../systems/Sky.md) | `SkySys` | Host | no | [`src/logic/sky/sky.h`](../../../../../src/logic/sky/sky.h) | [`src/logic/sky/sky.cpp`](../../../../../src/logic/sky/sky.cpp) |
| [`SphereControl`](../../../systems/SphereControl.md) | `SphereControlSys` | World | no | [`src/logic/agents/sphere_roller.h`](../../../../../src/logic/agents/sphere_roller.h) | [`src/logic/agents/sphere_roller.cpp`](../../../../../src/logic/agents/sphere_roller.cpp) |
| [`SphereHeuristic`](../../../systems/SphereHeuristic.md) | `SphereHeuristicSys` | World | no | [`src/logic/agents/sphere_roller.h`](../../../../../src/logic/agents/sphere_roller.h) | [`src/logic/agents/sphere_roller.cpp`](../../../../../src/logic/agents/sphere_roller.cpp) |
| [`SphereObserve`](../../../systems/SphereObserve.md) | `SphereObserveSys` | World | no | [`src/logic/agents/sphere_roller.h`](../../../../../src/logic/agents/sphere_roller.h) | [`src/logic/agents/sphere_roller.cpp`](../../../../../src/logic/agents/sphere_roller.cpp) |
| [`SphereTask`](../../../systems/SphereTask.md) | `SphereTaskSys` | World | no | [`src/logic/agents/sphere_roller.h`](../../../../../src/logic/agents/sphere_roller.h) | [`src/logic/agents/sphere_roller.cpp`](../../../../../src/logic/agents/sphere_roller.cpp) |
| [`SphereView`](../../../systems/SphereView.md) | `SphereViewSys` | Host | yes | [`src/view/sphere_view.h`](../../../../../src/view/sphere_view.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`SteeredWalk`](../../../systems/SteeredWalk.md) | `SteeredWalkSys` | Host | no | [`src/logic/animals/steer.h`](../../../../../src/logic/animals/steer.h) | [`src/logic/animals/steer.cpp`](../../../../../src/logic/animals/steer.cpp) |
| [`Task`](../../../systems/Task.md) | `HumanBotTaskSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`Termination`](../../../systems/Termination.md) | `TerminationSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`Terrain`](../../../systems/Terrain.md) | `TerrainSys` | Host | yes | [`src/renderer/terrain/terrain_sys.h`](../../../../../src/renderer/terrain/terrain_sys.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`TerrainColliders`](../../../systems/TerrainColliders.md) | `TerrainCollidersSys` | Host | no | [`src/physics/physics_sys.h`](../../../../../src/physics/physics_sys.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`Time`](../../../systems/Time.md) | `TimeSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`Torch`](../../../systems/Torch.md) | `TorchSys` | Host | no | [`src/logic/sky/sky.h`](../../../../../src/logic/sky/sky.h) | [`src/logic/sky/sky.cpp`](../../../../../src/logic/sky/sky.cpp) |
| [`TrackActions`](../../../systems/TrackActions.md) | `TrackActionsSys` | World | no | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| [`TrainerActions`](../../../systems/TrainerActions.md) | `TrainerActionsSys` | World | no | [`src/logic/agents/sphere_roller.h`](../../../../../src/logic/agents/sphere_roller.h) | [`src/logic/agents/sphere_roller.cpp`](../../../../../src/logic/agents/sphere_roller.cpp) |
| [`UI`](../../../systems/UI.md) | `UISys` | Host | yes | [`src/view/systems/ui.h`](../../../../../src/view/systems/ui.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`VegetationLineup`](../../../systems/VegetationLineup.md) | `VegetationLineupSys` | Host | no | [`src/logic/vegetation/vegetation_scatter.h`](../../../../../src/logic/vegetation/vegetation_scatter.h) | [`src/logic/vegetation/vegetation_scatter.cpp`](../../../../../src/logic/vegetation/vegetation_scatter.cpp) |
| [`VegetationScatter`](../../../systems/VegetationScatter.md) | `VegetationScatterSys` | Host | no | [`src/logic/vegetation/vegetation_scatter.h`](../../../../../src/logic/vegetation/vegetation_scatter.h) | [`src/logic/vegetation/vegetation_scatter.cpp`](../../../../../src/logic/vegetation/vegetation_scatter.cpp) |
| [`VRBody`](../../../systems/VRBody.md) | `VRBodySys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`VRControl`](../../../systems/VRControl.md) | `VRControlSys` | Host | yes | [`src/view/systems/system_list.h`](../../../../../src/view/systems/system_list.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`VRHands`](../../../systems/VRHands.md) | `VRHandsSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`VRPlayerInput`](../../../systems/VRPlayerInput.md) | `VRPlayerInputSys` | Host | no | [`src/logic/player/player_systems.h`](../../../../../src/logic/player/player_systems.h) | [`src/logic/player/player_body.cpp`](../../../../../src/logic/player/player_body.cpp) |
| [`VRRoller`](../../../systems/VRRoller.md) | `RollerPlayerSys` | Host | yes | [`src/view/roller_player.h`](../../../../../src/view/roller_player.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`WalkerView`](../../../systems/WalkerView.md) | `WalkerViewSys` | Host | yes | [`src/view/walker_view.h`](../../../../../src/view/walker_view.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`WorldStepper`](../../../systems/WorldStepper.md) | `WorldStepperSys` | Host | yes | [`src/view/world_stepper.h`](../../../../../src/view/world_stepper.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |
| [`WorldTerrain`](../../../systems/WorldTerrain.md) | `WorldTerrainSys` | World | no | [`src/physics/physics_sys.h`](../../../../../src/physics/physics_sys.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| [`WorldView`](../../../systems/WorldView.md) | `WorldViewSys` | Host | yes | [`src/view/world_view.h`](../../../../../src/view/world_view.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) |

### Components a scene can declare

| Name | Struct defined in | Registered in |
|---|---|---|
| `AnimalSpawn` | [`src/logic/animals/animal_agent.h`](../../../../../src/logic/animals/animal_agent.h) | [`src/logic/animals/animal_agent.cpp`](../../../../../src/logic/animals/animal_agent.cpp) |
| `GaitCommand` | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| `GaitParams` | [`src/logic/agents/gait.h`](../../../../../src/logic/agents/gait.h) | [`src/logic/agents/gait.cpp`](../../../../../src/logic/agents/gait.cpp) |
| `Ground` | [`src/logic/components/rigid_body.h`](../../../../../src/logic/components/rigid_body.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| `HeightField` | [`src/logic/components/rigid_body.h`](../../../../../src/logic/components/rigid_body.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| `HumanBotSpawn` | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| `ModelRef` | [`src/logic/components/model_ref.h`](../../../../../src/logic/components/model_ref.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| `ModelRenderable` | [`src/view/components/model_renderable.h`](../../../../../src/view/components/model_renderable.h) | [`src/view/register_view.cpp`](../../../../../src/view/register_view.cpp) (dynamical only) |
| `PointLight` | [`src/logic/components/point_light.h`](../../../../../src/logic/components/point_light.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| `PoseTrackPlayer` | [`src/logic/agents/humanbot.h`](../../../../../src/logic/agents/humanbot.h) | [`src/logic/agents/humanbot.cpp`](../../../../../src/logic/agents/humanbot.cpp) |
| `RigidBody` | [`src/logic/components/rigid_body.h`](../../../../../src/logic/components/rigid_body.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| `SphereAgent` | [`src/logic/agents/sphere_roller.h`](../../../../../src/logic/agents/sphere_roller.h) | [`src/logic/agents/sphere_roller.cpp`](../../../../../src/logic/agents/sphere_roller.cpp) |
| `Transform` | [`src/logic/components/transform.h`](../../../../../src/logic/components/transform.h) | [`src/scene/system_registry.cpp`](../../../../../src/scene/system_registry.cpp) |
| `WalkRoutes` | [`src/logic/agents/walk_routes.h`](../../../../../src/logic/agents/walk_routes.h) | [`src/logic/agents/walk_routes.cpp`](../../../../../src/logic/agents/walk_routes.cpp) |

Fields registered in `system_registry.cpp`, for the six core components:
- `Transform`: `position`, `rotation` `[x, y, z, w]`, `scale`.
- `RigidBody`:
  - `motion`: `static`, `dynamic` or `kinematic`
  - `shape`: `box`, `sphere` or `capsule`
  - `half_extent`, `offset`, `friction`, `restitution`, `angular_damping`, `mass`, `lock_rotation`, `initial_velocity`, `initial_angular_velocity`
- `Ground`: `size` (positive), `top_y`, `friction`, `restitution`.
- `HeightField`:
  - `samples`: a power of 2, at least 8
  - `spacing`: positive
  - `waves`
  - `wavelength`: `[min, max]`
  - `wave_slope`, `friction`, `restitution`
  - `seed`: not negative
- `PointLight`: `color`, `intensity`, `radius` (positive).
- `ModelRef`: `path` (required), `color`.

## Infrastructure in the data

`World`, `Worlds`, `ScenarioRunner`, the scene loader and `Probe` are not systems. They are listed as consumers (kind `infrastructure`) in [`_data/sandbox-ml-scene.json`](../../../_data/sandbox-ml-scene.json) with what they create and read.

## Tests

- [tests/unit/scene_loader.cpp](../../../../../tests/unit/scene_loader.cpp): `T1.3` (malformed scenes fail with file and JSON path), `T1.4` (variables, command line, typed substitution, file references, resolved round trip), `T1.5` (world entries with their own variables), host order, world systems and prefabs, refusals.
- [tests/unit/world.cpp](../../../../../tests/unit/world.cpp): clock, phases, physics and seeds from the template; `WorldRng` streams.
- [tests/unit/system_set.cpp](../../../../../tests/unit/system_set.cpp): `T1.6` (Act and Observe ticks, parked worlds, `fixed_observe_only`), registry names.
- [tests/unit/run_args.cpp](../../../../../tests/unit/run_args.cpp): the `RunArgs` keys, ordering and defaults.
- [tests/unit/base_scene.cpp](../../../../../tests/unit/base_scene.cpp): `T2.4` (the base scene's system list).
- The golden probe [tests/golden/base_probe.csv](../../../../../tests/golden/base_probe.csv), compared by a CTest registered in `CMakeLists.txt` (`scene=base probe_entities=RigidBody probe_every=60 ticks=900`).

# src/scene

Scenes as data: the JSON scene loader (includes, variables, templates, prefabs), the registries of systems and
components that scenes name, the worlds (independent simulations with their own registry and Jolt physics), the
headless runner that steps them, the process arguments and the behaviour probe. Part of `dynamical_sim` (no Vulkan,
SDL or ImGui).

## Files

| File | What |
|---|---|
| `scene_def.h` | `SceneDef`, `WorldDef`, `SystemEntry`, `EntityDef`, `RendererDef`, `SceneError`, `SceneLoadOptions`, `scene_passes`; declarations of `loadScene`, `loadPrefab`, `writeResolved` |
| `scene_loader.cpp` | the loader: include tree, typed variables and `var.<name>=` overrides, `${...}` and `<file>#<key>` substitution, validation with JSON pointers, merge of host lists, templates and worlds, the resolved dump |
| `system_registry.h` | `SystemScope` (Host, World, Both), `SystemInfo` (factory, scope, needs_renderer), `registerSystem`, `findSystem`, `systemInfo<T>()`, `registerSimSystems` |
| `system_registry.cpp` | the library's systems (`ChunkManager`, `ChunkGenerator`, `RigidBody`, `TerrainColliders`, `Physics`, `PhysicsStep`, `WorldTerrain`, `BoxDrop`), the JSON forms of `Transform`, `RigidBody`, `Ground`, `HeightField`, `PointLight`, `ModelRef`, then every `register*()` of the other folders |
| `component_registry.h` | `ComponentInfo` (emplace from JSON, save to JSON), `registerComponent`, `findComponent`, `ComponentError`, `JsonFields` (typed optional fields, unknown keys refused), `toJson` |
| `component_registry.cpp` | their implementation |
| `world.h` | `World`, `Worlds`, the world context variables `WorldClock`, `WorldRng`, `WorldInfo`; `worldSeed`, `physicsConfig`, `worldClock` |
| `world.cpp` | world construction (physics, clock, RNG, info, `Parked`, fixed systems), init (template entities), tick (decision window phases), state hash, parallel stepping |
| `scenario_runner.h`, `scenario_runner.cpp` | `ScenarioRunner`: loads a scene and steps its worlds headless (tests, `dynamical_train`), `restart` with a new base seed |
| `run_args.h`, `run_args.cpp` | `RunArgs` (scene, vars, mode, threads, ticks, seed, profile, capture, probe and renderer keys) and `parseRunArgs` |
| `probe.h`, `probe.cpp` | `Probe`: every `probe_every` frames, a CSV row of position and rotation per entity holding `RigidBody` (or `Transform`), ordered by entity id |

## How a scene declares its systems

A scene file (`resources/scenes/<name>.scene.json`, format_version 1) may hold `include`, `variables`, `renderer`,
`host`, `templates` and `worlds`. Included files (`resources/scenes/common/*.json`) come first, the scene last.

- **Host lists**: `host.pre` and `host.post` are arrays of systems run once per frame on the host registry of
  `dynamical`, before and after the frame's simulation half (`Game`: `renderer->prepare()`, `pre_tick(dt)`,
  `post_tick(dt)`, `renderer->render()`). Lists of all files are concatenated in include order and deduplicated by name
  keeping the **last** occurrence (a scene listing a system of `common/desktop.json` again moves it). A host entry may
  not use a World-scope system nor carry a phase.
- **World templates**: `templates.<name>` has `physics` (the `PhysicsConfig`: `threads`, `max_bodies`,
  `max_body_pairs`, `max_contacts`, `temp_bytes`, `gravity`, `substeps`, `allow_sleeping`, `friction_combine`,
  `restitution_combine` (geometric, max, min), `velocity_steps`, `position_steps`, `speculative_distance`,
  `penetration_slop`), `clock` (`physics_hz`, 60, and `control_hz`, which must divide it; `decision_period =
  physics_hz / control_hz`), `fixed` (the world's fixed lane, in order) and `entities` (components by registered name,
  optionally from a `prefab` of `resources/prefabs/`, deep merged). A fixed entry may not use a Host-scope system.
- **Worlds**: `worlds` entries name a `template`, a `count` (default 1), and optionally `systems.replace`
  (`{ "<name[@phase]>": <system> }`) and `systems.remove` (names) applied to the template's lane, and `variables` /
  `variable_files` that resolve the template again with other values (a template of its own, `<template>@<entry>`).
- A system entry is `"Name"`, `"Name@act"`, `"Name@observe"` or `{ "name": ..., "params": { ... } }`. Params go to
  the factory registered with the name (most systems parse them in their constructor with `params.value(key,
  default)`). A system that `needs_renderer` is refused by `dynamical_train` (`allow_renderer` false), which also refuses
  any `renderer` block; a rendered scene must include `common/desktop.json`.
- **Variables**: `variables.<name> = { type: int|float|bool|string, default, description }`; `var.<name>=<value>`
  on the command line overrides them (last wins). A string that is exactly `${name}` takes the variable's typed value;
  `${name}` inside a string is replaced by its text. `"<file>.json#<key>"` is a value read from a file under
  `resources/` (a top-level key or a JSON pointer).
- Validation builds every component of every entity in a scratch registry, so errors surface at load time as
  `SceneError(file, JSON pointer, message)`. `SceneDef::resolved` is the merged, substituted scene, loadable itself
  (`writeResolved`: `scene.resolved.json` next to the trainer's log).

## How SystemSet runs them

`SystemSet` (`src/logic/systems/system_set.h`) holds three lists: Pre, Post, Fixed. `add(list, system, phase, name)`
keeps the registry name (zones in the profiler are named after it; `preinit <name>`, `init <name>`, `finish <name>`).

- `preinit()`, `init()`, `finish()` call every system of the three lists in order (Pre, Post, Fixed). Systems emplace
  their context variables in preinit so that every init can find them.
- `pre_tick(dt)` / `post_tick(dt)` run the host lists once a frame with the frame's dt.
- `fixed_tick(h, act_tick, observe_tick)`: Every systems run each tick, `Act` systems only on the first tick of a
  decision window, `Observe` systems only on its last. While the world's `Parked` flag is set, only `Observe` systems
  run (a killed agent waits for the end of its window). `fixed_observe_only()` runs the Observe systems alone with h 0
  (a trainer RESET: fresh observations without stepping).

## How worlds are stepped

- `World(index, seed, def)` makes its own `entt::registry` with the context variables `PhysicsWorld` (from `physics`),
  `WorldClock` (from `clock`), `WorldRng(seed)`, `WorldInfo`, `Parked`, and adds the template's fixed systems through
  their factories. `seed = worldSeed(base_seed, index)` (splitmix64), index counting across all world entries.
- `World::preinit()` → the systems' preinit; `World::init()` creates the template's entities (components emplaced
  through the component registry) and then runs the systems' init; `World::tick()` computes `k = tick %
  decision_period`, calls `fixed_tick(dt, k == 0, k == period - 1)` and increments `WorldClock::tick`;
  `World::hash()` hashes every `RigidBody` pose (determinism tests).
- `Worlds::step(ticks, executor)` advances every world `ticks` fixed ticks: sequentially without an executor or with
  fewer than two worlds, else one taskflow task per world, waited for.
- In `dynamical`, `Game::start` emplaces `Worlds` in the host context, creates them with `RunArgs::seed`, preinits them
  after the host set and inits them after the host's init; the host system `WorldStepper` accumulates frame time and
  calls `Worlds::step` with the ticks owed (at most a few a frame), and `WorldView` draws them.
- `ScenarioRunner` (tests, `dynamical_train`) loads the scene, creates, preinits and inits the worlds in its
  constructor, `step(ticks, executor)` steps them (a Tracy frame per call), `restart(seed)` finishes and rebuilds them,
  and the destructor finishes them. The renderer and host blocks are ignored. `TrainHost` steps one decision window
  (`decision_period` ticks) per exchange with the trainer.

## Main types and entry points

`loadScene`, `loadPrefab`, `writeResolved`; `registerSystem` / `findSystem`, `registerComponent` / `findComponent`,
`JsonFields`; `World`, `Worlds`, `WorldClock`, `WorldRng`, `WorldInfo`, `worldSeed`; `ScenarioRunner`; `RunArgs`,
`parseRunArgs`; `Probe`.

## Systems registered here

Defined in other folders, registered in `system_registry.cpp`: [ChunkManager](../systems/ChunkManager.md),
[ChunkGenerator](../systems/ChunkGenerator.md), [RigidBody](../systems/RigidBody.md),
[TerrainColliders](../systems/TerrainColliders.md), [Physics](../systems/Physics.md),
[PhysicsStep](../systems/PhysicsStep.md), [WorldTerrain](../systems/WorldTerrain.md), [BoxDrop](../systems/BoxDrop.md).

Tests: `T1.3`, `T1.4`, `T1.5` and the loader tests (`tests/unit/scene_loader.cpp`), `T1.6` (`tests/unit/system_set.cpp`),
the world tests (`tests/unit/world.cpp`), `RunArgs` tests (`tests/unit/run_args.cpp`), `T2.4`
(`tests/unit/base_scene.cpp`), golden probe `tests/golden/base_probe.csv`.

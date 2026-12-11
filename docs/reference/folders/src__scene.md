---
title: "src/scene"
kind: folder
generated: tools/gen_reference.py
---
# `src/scene/`

Scenes as data: the JSON scene loader, the system and component registries, worlds (independent registries with their own physics, clock and RNG), the headless scenario runner, run arguments and the behaviour probe.

## How it fits together

`scene_loader.cpp` reads `resources/scenes/<name>.scene.json` (includes, variables `${...}` with `var.<name>=` overrides, templates of `common/*.json`, prefabs with `extends`) into a `SceneDef`: renderer passes, host `pre`/`post` system lists, and world definitions (template, count, `physics`, `clock`, `fixed` systems with `@act`/`@observe` phases, entities); every component is test-built so errors point at the file and JSON pointer (`SceneError`).

`system_registry.*` maps registry names to factories (`SystemInfo`: factory, `SystemScope` Host/World/Both, `needs_renderer`) and `registerSimSystems()` registers the library's systems and the JSON forms of `Transform`, `RigidBody`, `Ground`, `HeightField`, `PointLight`, `ModelRef`; `component_registry.*` holds the component factories and `JsonFields` (strict field reader).

`world.*`: a `World` owns a registry with `PhysicsWorld` (from `physics`), `WorldClock` (from `clock`), `WorldRng` (`worldSeed(base, index)`), `WorldInfo`, `Parked`, and a fixed-lane `SystemSet`; `tick()` runs one fixed tick with the decision window's phases; `hash()` hashes body poses. `Worlds` steps them (in parallel on an executor). `ScenarioRunner` loads a scene and runs its worlds headless (tests, `dynamical_train`). `run_args.*` parses `RunArgs` (`deterministic()` when a fixed frame dt is set). `probe.*` writes CSV rows of entity poses every N frames (the golden `base_probe.csv`).

## Files

| File | Role |
|---|---|
| [`component_registry.cpp`](../../../src/scene/component_registry.cpp) | component factory registry, `JsonFields`, `toJson` |
| [`component_registry.h`](../../../src/scene/component_registry.h) | `ComponentInfo`, `registerComponent`, `findComponent`, `ComponentError`, `JsonFields` |
| [`probe.cpp`](../../../src/scene/probe.cpp) | behaviour probe: CSV of Transform poses of RigidBody (or Transform) entities |
| [`probe.h`](../../../src/scene/probe.h) | `Probe` |
| [`run_args.cpp`](../../../src/scene/run_args.cpp) | `parseRunArgs`: key=value parsing, capture/probe defaults |
| [`run_args.h`](../../../src/scene/run_args.h) | `RunArgs`, `RunArgsResult` |
| [`scenario_runner.cpp`](../../../src/scene/scenario_runner.cpp) | `ScenarioRunner`: load, create, init, step and restart worlds headless |
| [`scenario_runner.h`](../../../src/scene/scenario_runner.h) | `ScenarioRunner` |
| [`scene_def.h`](../../../src/scene/scene_def.h) | `SceneError`, `SystemEntry`, `EntityDef`, `WorldDef`, `RendererDef`, `SceneDef`, `SceneLoadOptions`, `loadScene`, `loadPrefab`, `writeResolved` |
| [`scene_loader.cpp`](../../../src/scene/scene_loader.cpp) | scene file loading: includes, variables, templates, prefabs, validation, resolved dump |
| [`system_registry.cpp`](../../../src/scene/system_registry.cpp) | system registry, `registerSimSystems`, JSON forms of the simulation components |
| [`system_registry.h`](../../../src/scene/system_registry.h) | `SystemScope`, `SystemInfo`, `registerSystem`, `findSystem`, `systemInfo<T>` |
| [`world.cpp`](../../../src/scene/world.cpp) | `WorldRng`, `worldSeed`, `physicsConfig`, `worldClock`, `World`, `Worlds` |
| [`world.h`](../../../src/scene/world.h) | `WorldClock`, `WorldRng`, `WorldInfo`, `World`, `Worlds` |

## Components and context types defined here

- [`RunArgs`](../components/RunArgs.md) (context): Process arguments (scene, mode, capture, probe...) parsed from key=value pairs.
- [`WorldClock`](../components/WorldClock.md) (context): A world's fixed tick and decision window.
- [`WorldInfo`](../components/WorldInfo.md) (context): Index, seed and template name of a world.
- [`WorldRng`](../components/WorldRng.md) (context): The world's random stream (mt19937_64 seeded worldSeed(base, index)) with its own portable distributions.
- [`Worlds`](../components/Worlds.md) (context): The worlds of a scene in dynamical (host context variable), stepped by WorldStepper and drawn by WorldView.


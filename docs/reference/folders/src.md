---
title: "src"
kind: folder
generated: tools/gen_reference.py
---
# `src/`

Root of the engine's sources: the two executables' entry points and the subsystem folders (logic, physics, scene, renderer, view, train, mlagents, onnx, util).

## How it fits together

Two programs share the simulation library (`dynamical_sim`: `logic/`, `physics/`, `scene/`, `util/`):

- **`dynamical`** (`main.cpp`): optionally starts the profiler (`profile=true`), moves to the closest parent folder holding `resources/`, creates the process-wide `JoltRuntime`, registers the library's systems and components (`registerSimSystems`, `scene/system_registry.cpp`), the viewer's (`registerViewSystems`, `view/register_view.cpp`, which needs the renderer) and the ONNX policy systems when built, then runs `Game` (`view/game.cpp`): settings, run args, graphics level, scene loading, host system sets (pre/post tick), worlds, renderer loop.
- **`dynamical_train`** (`train_main.cpp`, TrainingEnv.exe): headless, no Vulkan/SDL/OpenXR. Parses the trainer's and the run's arguments, starts the profiler if asked, creates the `JoltRuntime`, registers the library systems (and policies for `mode=eval`), loads the scene with `ScenarioRunner` from the resources next to the executable (renderer blocks not allowed), and hands it to `TrainHost` (the ML-Agents bridge).

Subfolders: `logic/` (components and systems of the simulation), `physics/` (Jolt integration), `scene/` (scene files, worlds, registries, run arguments), `renderer/` (Vulkan, passes, terrain meshing), `view/` (the desktop/VR application and its systems), `train/` and `mlagents/` (training host and protocol), `onnx/` (policy inference), `util/` (logging, profiling, paths, helpers).

## Files

| File | Role |
|---|---|
| [`main.cpp`](../../../src/main.cpp) | entry point of `dynamical`: profiler, resource folder lookup, JoltRuntime, system registration, `Game` |
| [`train_main.cpp`](../../../src/train_main.cpp) | entry point of `dynamical_train` (TrainingEnv.exe): headless scenario runner driven by the ML-Agents trainer |

## Subfolders

- [`logic/`](src__logic.md): The simulation's ECS layer: plain-data components, the System base class and SystemSet, and the systems of every feature (terrain, sky, vegetation, grass, lighting data, agents, animals, players, sand
- [`mlagents/`](src__mlagents.md): The engine side of the ML-Agents protocol 1.5.0 (docs/physical-agents/mlagents-bridge.md): a gRPC client of the trainer's `UnityToExternalProto.Exchange` service and the side-channel codecs. Built as 
- [`onnx/`](src__onnx.md): ONNX Runtime inference of the policies the ML-Agents trainer exports (docs/physical-agents/inference-and-replay.md), and the systems that answer agents with them outside training: `Policy` (one agent 
- [`physics/`](src__physics.md): Jolt Physics integration: the process-wide runtime, the per-registry PhysicsWorld, the RigidBody / TerrainColliders / Physics / PhysicsStep / WorldTerrain systems, marching cubes terrain colliders and
- [`renderer/`](src__renderer.md): The Vulkan renderer: `Renderer` owns the context, two render targets (desktop window, OpenXR headset) recorded in parallel every frame, the lighting helpers and the scene passes. It reads the registry
- [`scene/`](src__scene.md): Scenes as data: the JSON scene loader, the system and component registries, worlds (independent registries with their own physics, clock and RNG), the headless scenario runner, run arguments and the b
- [`train/`](src__train.md): The headless training host `dynamical_train` (output name `TrainingEnv`, `src/train_main.cpp`): connects to the ML-Agents trainer over gRPC, steps the scene's worlds as fast as the CPU allows, and exc
- [`util/`](src__util.md): Small shared utilities: logging, profiling macros (Tracy), resource paths, primitive meshes, noise, a quad tree, EnTT helpers and ThreadSafe.
- [`view/`](src__view.md): The `dynamical` executable's view layer: `Game` (window, renderer, scene, main loop, worlds, captures), the registration of the viewer-only systems and the `ModelRenderable` scene component, and the h


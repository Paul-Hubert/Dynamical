# src

All the engine's C++ sources. Two executables are built from them: `dynamical`, the viewer (window, Vulkan, OpenXR: [`main.cpp`](../../../../src/main.cpp) + [view](view/README.md) + [renderer](renderer/README.md)), and `dynamical_train` / `TrainingEnv.exe`, headless for the trainer ([`train_main.cpp`](../../../../src/train_main.cpp) + [train](train/README.md) + [mlagents](mlagents/README.md)). Both link the simulation library `dynamical_sim`: [logic](logic/README.md), [physics](physics/README.md), [scene](scene/README.md), [util](util/README.md), [onnx](onnx/README.md) when built with ONNX.

## Files at the top

| File | What it does |
|---|---|
| [`main.cpp`](../../../../src/main.cpp) | `dynamical`'s entry point: starts the profiler with `profile=true` (before anything else); when there is no `resources` folder in the working directory, moves to the nearest of the executable's folder and its three parents that has one (`SDL_GetBasePath`); creates the Jolt runtime; registers the systems (`registerSimSystems`, `registerViewSystems`, `registerPolicySystems` with ONNX); runs `Game(argc, argv).start()` and returns its code, stopping the profiler after the game is destroyed |
| [`train_main.cpp`](../../../../src/train_main.cpp) | `dynamical_train`'s entry point: installs the stop handler, parses the trainer's and the run arguments (any unknown key is an error), optional log file, profiler, Jolt runtime, `registerSimSystems` (and the policy systems), loads the scene from `resources/` next to the executable without a renderer (default `walker_train`, `null` with `mode=null`), writes `scene.resolved.json` next to the log, and runs `TrainHost`. Never changes the working directory nor touches `config.7.json` |

## Folders

```
src/
├── main.cpp, train_main.cpp
├── logic/            simulation: ECS components and systems
│   ├── agents/       physical human walker, sphere roller, IK and kinematic gait, ragdolls, agent IO
│   ├── animals/      animal library, animation, herds, procedural walk, physical animal agents, steering
│   ├── components/   shared components and context variables (Transform, Camera, RigidBody, RenderSettings, VR...)
│   ├── grass/        grass ray baking, blade models, species, height fields
│   ├── lighting/     probe volume logic (L1 light per probe, ray budget)
│   ├── player/       physical players: input interface, body, hands, grab, hold, riding
│   ├── sandbox/      action agents' world: rules of life, rewards as expressions
│   ├── settings/     Settings (config.7.json) and graphics levels
│   ├── sky/          sun, moon and sky light from the time of day
│   ├── systems/      System, SystemSet, chunk streaming and generation systems, BoxDrop
│   ├── terrain/      chunks, terrain generator, marching cubes, soil, ground curve and relief
│   └── vegetation/   SpeedTree library, plants, forests, scatter
├── mlagents/         ML-Agents gRPC protocol client and side channels
├── onnx/             policy inference (AgentPolicy, Policies systems)
├── physics/          Jolt runtime, physics world and systems, terrain colliders, height fields
├── renderer/         Vulkan renderer: frame sync, both targets, scene passes
│   ├── classic_render/  desktop swapchain target and its render pass
│   ├── context/      Vulkan / OpenXR / SDL context, device, transfer, compute, swapchain, ray context, GPU profile
│   ├── lighting/     ray scene, sun visibility, probe volume, plant volumes, lights
│   ├── model/        glTF loading, ModelManager
│   ├── passes/       sky, terrain, grass, vegetation, animal, model, UI passes
│   ├── shaders/      GLSL shaders compiled to SPIR-V
│   ├── terrain/      TerrainSys (GPU marching cubes), soil maps, chunk layers
│   ├── util/         pipelines, textures, Vulkan helpers
│   └── vr_render/    OpenXR target (one swapchain per eye), VR actions and input
├── scene/            scene files: loader, system and component registries, worlds, run arguments, probes, ScenarioRunner
├── train/            training host: environments, worlds environment, process control, env params
├── util/             logging, paths, profiling macros, primitive meshes, noise, small helpers
└── view/             dynamical's main loop, capture scripts, desktop and view systems
    ├── components/   Input, Time, ModelRenderable
    └── systems/      Input, UI, Time, PlayerControl, VRControl, DebugMenu, base scene systems
```

## Folder pages

- [logic](logic/README.md): [agents](logic/agents/README.md), [animals](logic/animals/README.md), [components](logic/components/README.md), [grass](logic/grass/README.md), [lighting](logic/lighting/README.md), [player](logic/player/README.md), [sandbox](logic/sandbox/README.md), [settings](logic/settings/README.md), [sky](logic/sky/README.md), [systems](logic/systems/README.md), [terrain](logic/terrain/README.md), [vegetation](logic/vegetation/README.md)
- [mlagents](mlagents/README.md)
- [onnx](onnx/README.md)
- [physics](physics/README.md)
- [renderer](renderer/README.md): [classic_render](renderer/classic_render/README.md), [context](renderer/context/README.md), [lighting](renderer/lighting/README.md), [model](renderer/model/README.md), [passes](renderer/passes/README.md), [shaders](renderer/shaders/README.md), [terrain](renderer/terrain/README.md), [util](renderer/util/README.md), [vr_render](renderer/vr_render/README.md)
- [scene](scene/README.md)
- [train](train/README.md)
- [util](util/README.md)
- [view](view/README.md): [components](view/components/README.md), [systems](view/systems/README.md)

## How the pieces meet

A scene file ([scene](scene/README.md)) lists the renderer's passes, the host systems and the worlds. Systems register by name (`registerSimSystems` for logic, physics and agents; `registerViewSystems` for view; `registerPolicySystems` for onnx). `dynamical` runs the host systems and steps the worlds in real time around the renderer ([view](view/README.md)); `dynamical_train` steps the worlds only, for the trainer ([train](train/README.md)). The engine's overview is `CLAUDE.md`; the design docs are in `docs/`.

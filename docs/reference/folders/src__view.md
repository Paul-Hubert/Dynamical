---
title: "src/view"
kind: folder
generated: tools/gen_reference.py
---
# `src/view/`

The `dynamical` executable's view layer: `Game` (window, renderer, scene, main loop, worlds, captures), the registration of the viewer-only systems and the `ModelRenderable` scene component, and the host systems that need a window or renderer: cameras that follow agents (SphereView, WalkerView, GaitView, AnimalAgentView, SandboxWatch, CameraWalk, FixedCamera), the world stepper and drawer (WorldStepper, WorldView), the sphere-riding players (VRRoller, DesktopRoller) and the device side of the physical players (MouseKeyboardInput, ControllersInput, PlayerModels).

## How it fits together

## Entry point

`src/main.cpp` finds the `resources` folder, starts Jolt, calls `registerSimSystems()` (the headless systems, shared with `dynamical_train`) and `registerViewSystems()` (`register_view.cpp`), then constructs `Game` and calls `Game::start()`, whose return value is the process exit code.

`registerViewSystems` (`register_view.cpp:26`) registers 24 Host-scope systems, all with `needs_renderer` true (so `dynamical_train` refuses scenes that list them): the `DEFINE_SYSTEM` ones of `systems/system_list.h`, `Input`, `UI`, `Terrain` (the renderer's marching cubes system), and the param-taking ones through lambdas (`FixedCamera`, `SandboxWatch`, `CameraWalk`, `SphereView`, `VRRoller`/`DesktopRoller` = one class with a `Player` enum, `AnimalAgentView`, `WalkerView`, `GaitView`, `WorldView`). It also registers the `ModelRenderable` scene component (`path`, `tint`; needs the renderer's `ModelManager`).

## Game (`game.h`, `game.cpp`)

**Constructor** (`game.cpp:34`): creates the host `entt::registry` and its context: `Settings` (parsed from argv and `config.7.json`), the taskflow `tf::Executor` (hardware threads, workers named for the profiler), `RunArgs` (`parseRunArgs`; unknown keys that are not Settings keys are warned about). Under `RunArgs::deterministic()` (captures/probes: a fixed frame dt) it forces a 960x540 window (unless `gpu_times` or `capture_window`), no fullscreen and `vr_mode` 0. It then emplaces `Graphics`: captures and probes ignore the config file's level unless `graphics=` is on the command line; with a level, `loadGraphicsPresets()` reads `resources/graphics.json`, and the preset's `view_distance` and `ray_tracing` apply unless given explicitly (the renderer applies the rest to `RenderSettings`). Last, `FrameClock`.

**start** (`game.cpp:97`):

1. Scene: `RunArgs::scene` (default `base`) with its `var.*` variables; a capture script names its own scene and variables (`Capture::readScene`; a contradicting `scene=` is an error). `loadScene` errors and scenes without a `renderer` block return 1.
2. `Renderer` is created from the scene's renderer block (Vulkan context, OpenXR, both render targets and the scene's passes; `vr_mode` forced to 0 when the scene says `vr: false`).
3. A `SystemSet` gets the scene's `host.pre` and `host.post` systems in order (with their phase and name).
4. **Worlds**: when the scene declares worlds, a `Worlds` context variable is emplaced and `create`d (one `World` per template count, each seeded `worldSeed(RunArgs::seed, index)`, with its own registry, Jolt physics, clock and fixed-lane system set).
5. preinit: `renderer->preinit()`, host systems, worlds. init: host systems, worlds, `renderer->init()`.
6. Optional `Capture` (`capture=`) and `Probe` (`probe=`, a CSV of entity poses every `probe_every` frames); a failed setup returns 1.
7. **Main loop** (`game.cpp:211`), each frame: `renderer->prepare()` (acquire, VR frame wait, input of the headset); stop when `Input::EXIT` is set (it is cleared); `dt` = wall time since the last frame, or `RunArgs::fixed_frame_dt` when deterministic; `FrameClock` dt/time/frame updated; `capture->beginFrame(frame)`; `set->pre_tick(dt)`; `set->post_tick(dt)`; `probe->sample`; `shoot` = a shot is due and the renderer accepted a capture request; `renderer->render()`; on `shoot`, `takeCapture` reads back the desktop image and `Capture::save` writes the PNG (a readback failure is an error). A capture error returns 1; the loop stops when all shots are done (`exit_after_capture`) or after `RunArgs::ticks` frames. `DY_FRAME()` marks the end of a frame for Tracy.

The worlds are **not** stepped by Game: the `WorldStepper` host system does it inside `pre_tick`, and `WorldView` (post) mirrors their bodies into host entities so the renderer only reads the host registry.

**Destructor** (`game.cpp:267`): worlds' finish, host systems' finish, renderer finish, then the system set is destroyed before the renderer (systems own GPU buffers).

## Capture (`capture.h`, `capture.cpp`)

`Capture` runs a JSON script: `shots` (strictly increasing `frame`, `name`, optional `camera` with `pos`, `look_at`, `offset` from the spawn, `yaw`/`pitch`, `above` = height over the meshed ground under `pos`), an optional `sequence` (`start`, `count`, `every`, `name`: video frames `<name>_00000.png`... after the shots, the camera untouched), `input` events (`key` by SDL scancode name, `button` left/right/middle, `down`, `mouse` position for ImGui, `motion` relative), and `hide_ui` (ImGui alpha 0). The constructor validates everything and creates `capture_dir`.

- `beginFrame(frame)` (before the systems): pushes the frame's scripted SDL events (so `InputSys` sees them as real), remembers the spawn camera on the first frame, and holds the camera of the next shot every frame until it is taken (a shot without a camera leaves it alone). `above` builds a `TerrainField` (the generator's densities meshed like the renderer's) on first use.
- `due(frame)` (after the systems): false before the shot's frame; while vegetation or animal species load it waits without counting; when `terrainReady` (no `ChunkC` without `ChunkGenerated`, no `ChunkMeshPending`, ignoring `ChunkDestroying`) and `lightingReady` (`LightingStats::settled()`) it is due (a late shot is logged, and a late sequence frame delays all later ones to keep the pace); after `max_wait` (1200) frames of waiting it fails.
- `save` writes `<capture_dir>/<name>.png` (RGB, stb_image_write) and moves to the next shot.

The readiness helpers `terrainReady`, `vegetationReady`, `animalsReady`, `lightingReady` are also used by CameraWalk.

## Data flow of the view systems

`Input` -> `UI` (ImGui frame) -> camera/player systems (PlayerControl owns `Camera`; later systems override it) -> simulation/physics systems -> `WorldStepper` (world ticks, `WorldStepperState::alpha`) -> host systems reading world state -> post: `Terrain`, `WorldView` -> renderer.

## Files

| File | Role |
|---|---|
| [`animal_view.cpp`](../../../src/view/animal_view.cpp) | Skins over physical animal ragdolls, scripted orders, chequer, CSV log, camera, panel. |
| [`animal_view.h`](../../../src/view/animal_view.h) | `AnimalAgentViewSys` declaration and params. |
| [`camera_walk.cpp`](../../../src/view/camera_walk.cpp) | Line planning over forests/soil/herds, routing around plants (Dijkstra), the camera walk. |
| [`camera_walk.h`](../../../src/view/camera_walk.h) | `CameraWalk` context variable and `CameraWalkSys` (params, routing state). |
| [`capture.cpp`](../../../src/view/capture.cpp) | Capture script parsing, scripted SDL input, shot cameras, readiness waits, PNG writing. |
| [`capture.h`](../../../src/view/capture.h) | `Capture` script runner and the `terrainReady`/`vegetationReady`/`animalsReady`/`lightingReady` helpers. |
| [`fixed_camera.cpp`](../../../src/view/fixed_camera.cpp) | Places the camera once at init. |
| [`fixed_camera.h`](../../../src/view/fixed_camera.h) | `FixedCameraSys` declaration and params. |
| [`gait_view.cpp`](../../../src/view/gait_view.cpp) | Camera, markers and control panel for the kinematic IK walk. |
| [`gait_view.h`](../../../src/view/gait_view.h) | `GaitViewSys` declaration and params. |
| [`game.cpp`](../../../src/view/game.cpp) | Settings/RunArgs/Graphics/FrameClock setup, scene loading, renderer and systems creation, worlds, main loop with capture and probe, shutdown order. |
| [`game.h`](../../../src/view/game.h) | `Game`: host registry, renderer, system set; constructor, `start()` (exit code), destructor. |
| [`player_input.cpp`](../../../src/view/player_input.cpp) | Device state into the players' input components; box models for hands and props. |
| [`player_input.h`](../../../src/view/player_input.h) | `MouseKeyboardInputSys`, `ControllersInputSys`, `PlayerModelsSys`. |
| [`register_view.cpp`](../../../src/view/register_view.cpp) | Registers the viewer's systems and the `ModelRenderable` scene component. |
| [`register_view.h`](../../../src/view/register_view.h) | Declares `registerViewSystems()`. |
| [`roller_player.cpp`](../../../src/view/roller_player.cpp) | Player commands (VR stick/lean, desktop WASD) to `steerSphere`; play area or camera on the sphere. |
| [`roller_player.h`](../../../src/view/roller_player.h) | `RollerPlayerSys` (VRRoller / DesktopRoller) declaration and params. |
| [`sandbox_watch.cpp`](../../../src/view/sandbox_watch.cpp) | Camera orbit/tour round the sandbox's animals. |
| [`sandbox_watch.h`](../../../src/view/sandbox_watch.h) | `SandboxWatchSys` declaration and params. |
| [`spawn.cpp`](../../../src/view/spawn.cpp) | `spawnBox`: a dynamic box entity (Transform, ModelRenderable, RigidBody) from `resources/models/box.gltf`. |
| [`spawn.h`](../../../src/view/spawn.h) | Declares `spawnBox`. |
| [`sphere_view.cpp`](../../../src/view/sphere_view.cpp) | Sphere roller follow camera, velocity bars, rotation dots, panel. |
| [`sphere_view.h`](../../../src/view/sphere_view.h) | `SphereViewSys` declaration and params. |
| [`walker_view.cpp`](../../../src/view/walker_view.cpp) | Camera and panel for the physical human walker. |
| [`walker_view.h`](../../../src/view/walker_view.h) | `WalkerViewSys` declaration and params. |
| [`world_stepper.cpp`](../../../src/view/world_stepper.cpp) | Real-time stepping of the scene's worlds, pause/step panel. |
| [`world_stepper.h`](../../../src/view/world_stepper.h) | `WorldStepperState` context variable and `WorldStepperSys`. |
| [`world_view.cpp`](../../../src/view/world_view.cpp) | Mirrors world grounds, bodies and shapes into host model entities. |
| [`world_view.h`](../../../src/view/world_view.h) | `WorldViewLink` component and `WorldViewSys` (with `gridOffset`). |
| `components/` | Viewer-side components and context types (`Input`, `Time`, `ModelRenderable`). _(not on disk any more)_ |
| `systems/` | The original desktop systems (Input, UI, Time, PlayerControl, VRControl, DebugMenu, the base scene's BoxRing/ModelLineup/BoxThrower). _(not on disk any more)_ |

## Subfolders

- [`components/`](src__view__components.md): Plain data types of the viewer: the `Input` and `Time` context variables and the `ModelRenderable` component.
- [`systems/`](src__view__systems.md): The original desktop systems of `dynamical`: input and ImGui, the in-game clock, the free-fly camera, VR locomotion, the debug menu and the base demo scene's systems.

## Systems implemented here

- [AnimalAgentView](../systems/AnimalAgentView.md): Draws the library's skinned mesh over each world's physical animal ragdoll, optionally replaces the walk command draws by scripted orders, lays a chequer on the ground, logs a CSV, follows one animal with the camera and shows an `Animal` panel.
- [CameraWalk](../systems/CameraWalk.md): Walks the desktop camera at eye height along a chosen line through forests (and past soil patches and herds), routed around trunks and low branches, once the land, plants, animals and lighting are loaded; publishes progress in `CameraWalk`.
- [ControllersInput](../systems/ControllersInput.md): Reads the first SDL gamepad into the `ControllersInput` component of the `DesktopView` player (sticks, triggers, A, X, left shoulder, d-pad edges).
- [DesktopRoller](../systems/DesktopRoller.md): The desktop player rides a world's trained sphere: WASD relative to the camera steers it, and the desktop camera sits `eye_height` above the sphere's top.
- [FixedCamera](../systems/FixedCamera.md): Places the desktop camera once at init at `pos`, looking at `look_at`.
- [GaitView](../systems/GaitView.md): Viewer and control panel of the kinematic IK walk: a camera that keeps the feet in view, markers (test plane grid, foot and palm prints, IK targets, centre of mass, support outline) as host model entities, and a `Gait` panel that edits the command, the plane tilt and the gait parameters.
- [MouseKeyboardInput](../systems/MouseKeyboardInput.md): Copies the keyboard and mouse state of `Input` into the `MouseKeyboardInput` component of the `DesktopView` player, and captures the mouse (left Alt toggles).
- [PlayerModels](../systems/PlayerModels.md): Gives a box `ModelRenderable` to every player `Hand` and `Prop` the simulation created without one.
- [SandboxWatch](../systems/SandboxWatch.md): Orbits the desktop camera round a living animal of the sandbox in world 0 (until it dies), or tours from animal to animal of alternating species.
- [SphereView](../systems/SphereView.md): Follows one world's rolling sphere agent with the desktop camera, draws target/velocity bars and rotation dots as host model entities, and shows a `Sphere roller` panel.
- [VRRoller](../systems/VRRoller.md): The VR player rides a world's trained sphere: left stick or head lean (after pressing A) steers it, and the VR play area is placed on the sphere's top.
- [WalkerView](../systems/WalkerView.md): Follows a world's physical human walker (`HumanBot`) with the desktop camera (terrain-aware on a ground field) and shows a `Walker` panel.
- [WorldStepper](../systems/WorldStepper.md): Steps the scene's simulation worlds (`Worlds`) in real time from the frame clock, at most 8 fixed ticks a frame, with pause and single-step from a `Worlds` panel; publishes the interpolation factor in `WorldStepperState`.
- [WorldView](../systems/WorldView.md): Mirrors the bodies and shapes of the scene's worlds into host entities (`Transform` + `ModelRenderable` + `WorldViewLink`) laid out on a grid, interpolated between ticks, so the renderer only reads the host registry.

## Components and context types defined here

- [`CameraWalk`](../components/CameraWalk.md) (context): Where the CameraWalk system's walk is: its line, progress and whether it has started or finished.
- [`Executor`](../components/Executor.md) (context): The Taskflow `tf::Executor` of the host registry: the worker pool for chunk generation, collider meshing, asset loading and parallel command recording.
- [`WorldStepperState`](../components/WorldStepperState.md) (context): Where the drawn worlds are between their last two ticks (`alpha`), and the state of the Worlds panel (pause, single step, tick count).
- [`WorldViewLink`](../components/WorldViewLink.md) (component): On a host entity drawn by WorldView: which world and which entity of that world it mirrors.


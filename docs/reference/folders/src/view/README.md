# src/view

The `dynamical` executable's own code, the part that needs a window: the main loop (`Game`), capture scripts, and the host systems that drive the desktop camera, read the keyboard and mouse, draw debug panels and show the scene's worlds. `dynamical_train` links none of it (it uses `ScenarioRunner` from [src/scene](../scene/README.md) instead); the simulation systems are in [src/logic](../logic/README.md), the renderer in [src/renderer](../renderer/README.md).

## Files

| File | What it holds |
|---|---|
| [`game.h`](../../../../../src/view/game.h), [`game.cpp`](../../../../../src/view/game.cpp) | `Game`: builds the host context, loads the scene, creates the renderer, systems and worlds, runs the frame loop (below) |
| [`capture.h`](../../../../../src/view/capture.h), [`capture.cpp`](../../../../../src/view/capture.cpp) | `Capture` (capture scripts) and the readiness tests `terrainReady`, `vegetationReady`, `animalsReady`, `lightingReady` |
| [`register_view.h`](../../../../../src/view/register_view.h), [`register_view.cpp`](../../../../../src/view/register_view.cpp) | `registerViewSystems()`: registers every system below (and `Terrain`, `MouseKeyboardInput`, `ControllersInput`, `PlayerModels`) and the `ModelRenderable` scene component |
| [`world_stepper.h`](../../../../../src/view/world_stepper.h), [`.cpp`](../../../../../src/view/world_stepper.cpp) | [WorldStepper](../../../systems/WorldStepper.md), [WorldStepperState](../../../components/WorldStepperState.md) |
| [`world_view.h`](../../../../../src/view/world_view.h), [`.cpp`](../../../../../src/view/world_view.cpp) | [WorldView](../../../systems/WorldView.md), [WorldViewLink](../../../components/WorldViewLink.md) |
| [`fixed_camera.h`](../../../../../src/view/fixed_camera.h), [`.cpp`](../../../../../src/view/fixed_camera.cpp) | [FixedCamera](../../../systems/FixedCamera.md) |
| [`camera_walk.h`](../../../../../src/view/camera_walk.h), [`.cpp`](../../../../../src/view/camera_walk.cpp) | [CameraWalk](../../../systems/CameraWalk.md), the [CameraWalk](../../../components/CameraWalk.md) context variable |
| [`sandbox_watch.h`](../../../../../src/view/sandbox_watch.h), [`.cpp`](../../../../../src/view/sandbox_watch.cpp) | [SandboxWatch](../../../systems/SandboxWatch.md) |
| [`sphere_view.h`](../../../../../src/view/sphere_view.h), [`.cpp`](../../../../../src/view/sphere_view.cpp) | [SphereView](../../../systems/SphereView.md) |
| [`roller_player.h`](../../../../../src/view/roller_player.h), [`.cpp`](../../../../../src/view/roller_player.cpp) | `RollerPlayerSys`: [VRRoller](../../../systems/VRRoller.md) and [DesktopRoller](../../../systems/DesktopRoller.md) |
| [`walker_view.h`](../../../../../src/view/walker_view.h), [`.cpp`](../../../../../src/view/walker_view.cpp) | [WalkerView](../../../systems/WalkerView.md) |
| [`gait_view.h`](../../../../../src/view/gait_view.h), [`.cpp`](../../../../../src/view/gait_view.cpp) | [GaitView](../../../systems/GaitView.md) |
| [`animal_view.h`](../../../../../src/view/animal_view.h), [`.cpp`](../../../../../src/view/animal_view.cpp) | [AnimalAgentView](../../../systems/AnimalAgentView.md) |
| [`player_input.h`](../../../../../src/view/player_input.h), [`.cpp`](../../../../../src/view/player_input.cpp) | the window's devices for the physical players: `MouseKeyboardInput`, `ControllersInput`, and `PlayerModels` (box models on hands and props); documented with the players (docs/players.md) |
| [`spawn.h`](../../../../../src/view/spawn.h), [`spawn.cpp`](../../../../../src/view/spawn.cpp) | `spawnBox()`: a dynamic box entity (`Transform`, `ModelRenderable` of `box.gltf`, `RigidBody`), used by BoxRing, BoxThrower, VRControl, DebugMenu |
| [systems/](systems/README.md) | the desktop and base scene systems (Input, UI, Time, PlayerControl, VRControl, DebugMenu, BoxRing, ModelLineup, BoxThrower) |
| [components/](components/README.md) | `Input`, `Time`, `ModelRenderable` |

Every system here is registered with scope Host and needs the renderer: scenes list them in their `host` block and `dynamical_train` refuses such scenes.

## Game: the main loop

`main` ([src/README.md](../README.md)) builds a `Game` and calls `start()`.

**Constructor**: emplaces `Settings` (command line + `config.7.json`), a `tf::Executor` (one worker per hardware thread, named for the profiler), `RunArgs` (warns on keys neither it nor Settings knows), `Graphics` and `FrameClock`. With a capture or probe (fixed frame clock): a 960 x 540 window unless `gpu_times` or `capture_window`, not fullscreen, no VR. The graphics level (config or `graphics=`; ignored by captures and probes unless given) loads `resources/graphics.json` and sets `view_distance` and `ray_tracing` unless the command line gave them.

**start()**:
1. Scene: `scene=` or `base`; a capture script's `scene` and `vars` win (a different `scene=` on the command line is an error). Scene errors, or a scene without a `renderer` block, return 1.
2. VR off when the scene's renderer has `vr: false`; creates the `Renderer` (Vulkan, window, OpenXR, render targets, passes).
3. `SystemSet` with the host pre and post lists (systems are constructed here: InputSys emplaces `Input` now).
4. `Worlds` from the scene's worlds, seeded with `seed=`.
5. preinit: renderer, systems, worlds. init: systems, worlds, renderer.
6. `Capture` (capture=) and `Probe` (probe=); a failure returns 1.
7. Each frame: `renderer->prepare()`; `Input::EXIT` ends the loop after this frame (and is cleared); dt from the wall clock, or `fixed_frame_dt` under a capture or probe; `FrameClock` dt, time, frame; `capture->beginFrame`; pre tick; post tick; probe sample; a shot due asks the renderer for a readback (`requestCapture`); `render()`; the PNG is saved (`takeCapture`). A capture error returns 1; the loop ends when the capture is done (with `exit_after_capture`) or after `ticks=` frames. `DY_FRAME()` closes each frame.
8. Returns 0.

**Destructor**: worlds finish, systems finish, renderer finish; then the systems are destroyed before the renderer, because some own GPU resources (terrain buffers).

## Capture

`capture=<script.json>` (format in the comment of [`capture.h`](../../../../../src/view/capture.h); scripts in `tests/capture/`). Options: `capture_dir` (default `captures`), `exit_after_capture` (default true).

- **Shots**: increasing `frame`s with a `name` and an optional `camera`: `pos` with `look_at`, or `yaw` / `pitch`, or `offset` from the spawn camera (the camera of the first frame); `above: h` puts the camera h over the marching cubes ground under it (a `TerrainField` of the scene's `TerrainGenerator`). A shot without a camera leaves the camera alone. The camera of a shot is set every frame from the frame after the previous shot.
- **Sequence**: `start`, `count`, `every`, `name`: frames `<name>_00000.png`... after the shots, camera untouched.
- **Input**: key (SDL scancode name), mouse button (left, right, middle) with an optional `mouse` position (ImGui's cursor; the OS cursor is not moved), relative `motion`: pushed into SDL's queue at their frame so `Input` sees them as real.
- `hide_ui`: ImGui drawn fully transparent.
- **Waiting**: a due shot waits while plants or animals are loading (and restarts its wait count), then until the terrain is generated and meshed (`terrainReady`: no `ChunkC` without `ChunkGenerated`, no `ChunkMeshPending`, chunks being destroyed excluded) and the lighting is settled (`LightingStats::settled()`). A late shot logs a warning; in a sequence every later frame is as late. More than 1200 frames of waiting is an error (process exit 1).
- PNGs are RGB from the desktop target, written with stb_image_write.

`CameraWalk` uses the same readiness tests.

## How it fits

`main.cpp` registers the systems of [src/logic](../logic/README.md) and the others (`registerSimSystems`), then these (`registerViewSystems`), then the ONNX policy systems ([src/onnx](../onnx/README.md)). Scenes ([src/scene](../scene/README.md)) name them; `Game` runs them around the [renderer](../renderer/README.md). Worlds are the same simulation `dynamical_train` runs ([src/train](../train/README.md)), stepped here by WorldStepper and drawn by WorldView.

Design docs: docs/physical-agents/scenes.md (worlds, WorldStepper, WorldView), docs/players.md, docs/forest.md and docs/tautavel-walk.md (CameraWalk), docs/physical-agents/sphere-roller.md, docs/physical-agents/ik-gait.md, docs/action-agents.md, docs/graphics.md, docs/profiling.md.

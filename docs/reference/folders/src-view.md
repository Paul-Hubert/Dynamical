# src/view

The desktop viewer (`dynamical.exe`): the `Game` object and its main loop, captures, the registration of the viewer's
systems, and the host systems that put the simulation worlds, the cameras and the players on screen. Everything here
needs the renderer (every system is registered with `SystemScope::Host` and needs-renderer true); the training
executable (`dynamical_train`) never links these systems.

Subfolders: [`src/view/systems`](src-view-systems.md) (the original desktop systems), [`src/view/components`](src-view-components.md)
(`Input`, `ModelRenderable`, `Time`).

## Files

| File | What it holds |
|---|---|
| `game.h`, `game.cpp` | `dy::Game`: builds the host registry, the renderer, the host system set and the worlds of a scene, runs the main loop, tears down in order |
| `capture.h`, `capture.cpp` | `dy::Capture`: capture scripts (`capture=<script.json>`): camera per shot, scripted SDL input, PNG writing; the readiness tests `terrainReady`, `vegetationReady`, `animalsReady`, `lightingReady` |
| `register_view.h`, `register_view.cpp` | `registerViewSystems()`: registers the 24 viewer systems and the `ModelRenderable` scene component factory (called once from `src/main.cpp`) |
| `spawn.h`, `spawn.cpp` | `spawnBox()`: a dynamic box entity (`Transform`, `ModelRenderable` of `resources/models/box.gltf`, `RigidBody`) |
| `world_stepper.h`, `world_stepper.cpp` | `WorldStepperSys` and the `WorldStepperState` context variable: real-time stepping of the scene's worlds |
| `world_view.h`, `world_view.cpp` | `WorldViewSys` and `WorldViewLink`: world bodies drawn as host entities on a grid |
| `fixed_camera.h`, `fixed_camera.cpp` | `FixedCameraSys`: the camera placed once at init |
| `sandbox_watch.h`, `sandbox_watch.cpp` | `SandboxWatchSys`: camera orbiting / touring the animals of the sandbox |
| `camera_walk.h`, `camera_walk.cpp` | `CameraWalkSys` and the `CameraWalk` context variable: camera walking through the forests |
| `sphere_view.h`, `sphere_view.cpp` | `SphereViewSys`: follow camera, bars and panel of the sphere roller |
| `roller_player.h`, `roller_player.cpp` | `RollerPlayerSys` (`VRRoller`, `DesktopRoller`): players riding a steered sphere |
| `animal_view.h`, `animal_view.cpp` | `AnimalAgentViewSys`: skinned meshes on the animal ragdolls, camera, orders, log |
| `walker_view.h`, `walker_view.cpp` | `WalkerViewSys`: camera and panel of the physical human walker |
| `gait_view.h`, `gait_view.cpp` | `GaitViewSys`: camera, markers and command panel of the kinematic walk |
| `player_input.h`, `player_input.cpp` | `MouseKeyboardInputSys`, `ControllersInputSys`, `PlayerModelsSys`: the devices and box models of the physical players |

## Game (`game.h`, `game.cpp`)

`src/main.cpp` starts the profiler with `profile=true`, moves to the closest parent folder holding `resources/`,
starts the Jolt runtime, registers the simulation systems, the viewer systems (`registerViewSystems`) and, with ONNX,
the policy systems, then constructs a `Game` and calls `start()`; its return value is the exit code.

**Constructor** (host registry context variables, in order):
1. `Settings` (parses `./config.7.json` and its own `key=value` arguments) and the `tf::Executor` (hardware threads,
   workers named for Tracy).
2. `parseRunArgs`: unknown keys that are not `Settings` keys are warned about; `RunArgs` is emplaced.
3. Captures and probes (`RunArgs::deterministic()`): a 960 x 540 window (unless `gpu_times` or `capture_window`),
   windowed, `vr_mode = 0`; not saved to the config.
4. `Graphics`: unless a deterministic run did not ask `graphics=`, loads `resources/graphics.json` and finds the level
   of `Settings::graphics`; the level's `view_distance` and `ray_tracing` apply unless given on the command line. The
   renderer applies the rest of the level to `RenderSettings` later.
5. `FrameClock`.

**start()**:
1. Scene name from `scene=` (default `base`); a capture script's `scene` and `vars` take part (a different `scene=` is
   an error). `loadScene()`; a `SceneError` or a scene without a `renderer` block returns 1.
2. `vr_mode = 0` when the scene's renderer has `vr: false`. Creates the `Renderer` (Vulkan context, OpenXR, both
   targets, passes; it emplaces `ModelManager`, `RenderSettings`, `VRRig`, `VRInput`, `Context*`...).
3. Creates the `SystemSet` and adds the host `pre` and `post` systems of the scene (constructors run here: `Input`
   emplaces its context variable now). With `worlds` in the scene, emplaces `Worlds` and creates them from the scene
   and `RunArgs::seed`.
4. **preinit**: `renderer->preinit()`, `set->preinit()`, `worlds->preinit()`. **init**: `set->init()`,
   `worlds->init()`, `renderer->init()` (the passes see the context variables the systems made).
5. Creates the `Capture` (capture=) and `Probe` (probe=) if asked; a script that fails to parse returns 1.
6. **Main loop**, each frame:
   1. `renderer->prepare()`: waits for the frame's fence, then each target's `prepare` (the headset's polls OpenXR
      events, `xrWaitFrame` / `xrBeginFrame`, and syncs the controller actions into `VRInput`).
   2. If `Input::on[EXIT]`: the loop ends after this frame (the bit is cleared).
   3. `dt` from the wall clock, or `RunArgs::fixed_frame_dt` in deterministic runs; `FrameClock` dt, time, frame++.
   4. `capture->beginFrame(frame)`: pushes the scripted SDL events of this frame, hides the UI with `hide_ui`, places the
      camera of the next shot.
   5. `set->pre_tick(dt)` then `set->post_tick(dt)`: the host systems in scene order (pre: input, UI, cameras, chunk
      streaming, physics, `WorldStepper`...; post: `WorldView`, `Terrain`, which records the marching cubes). The
      worlds tick inside `WorldStepper`.
   6. `probe->sample(reg, frame)`.
   7. `shoot = capture->due(frame) && renderer->requestCapture()`; `renderer->render()` records both targets in parallel
      and submits; with `shoot`, `takeCapture` reads the frame back and `Capture::save` writes the PNG ("frame readback
      failed" is an error).
   8. A failed capture returns 1; `exit_after_capture` ends the loop when all shots are done; `ticks=` ends it at that
      frame. `DY_FRAME()`.
7. Returns 0.

**Destructor**: `worlds->finish()`, `set->finish()`, `renderer->finish()`, then the system set is destroyed before the
renderer (systems such as `Terrain` own GPU resources).

So within a frame the renderer and the systems interleave as: prepare (renderer) → pre systems → post systems →
render (renderer); systems record GPU work (compute) into the frame's command buffers between prepare and render.

## Captures (`capture.h`, `capture.cpp`)

A capture script is JSON: `scene` (default `base`), `vars`, `hide_ui`, `shots` (`frame`, `name`, optional `camera`
with `pos` + `look_at`, or `yaw` / `pitch`, or `offset` from the spawn camera, and `above` = height over the ground
under `pos`), `sequence` (`start`, `count`, `every`, `name`: video frames `<name>_00000.png`... after the shots, camera
untouched) and `input` (`frame`, `key` by SDL scancode name, `button` left/right/middle, `down`, `mouse` [x, y] for
ImGui's cursor, `motion` [dx, dy]). Shot frames must increase; errors are reported through `Capture::error`.

- `readScene()` gives `Game::start` the scene and vars of the script.
- `beginFrame(frame)` (before the systems): sends the input events of this frame through `SDL_PushEvent` (so `Input`
  sees them as real input), records the spawn camera on the first frame, then writes the next shot's camera into
  `Camera` (a shot without camera leaves it alone). `above` uses a `TerrainField` (the ground the renderer meshes).
- `due(frame)` (after the systems): the next shot is due when its frame is reached, no vegetation or animal species
  is loading, the terrain is ready (`terrainReady`: no chunk without `ChunkGenerated`, no `ChunkMeshPending`) and the
  lighting has settled (`LightingStats::settled()`). A late shot logs a warning; a late frame of a sequence delays the
  rest of the sequence by as much. More than `max_wait` (1200) frames of waiting for the terrain fails the capture.
- `save()` writes `<capture_dir>/<name>.png` with stb and moves to the next shot.

Tools that drive it: `tools/visual_test.py` (goldens), `tools/forest_video.py`, `tools/grass_video.py`,
`tools/animal_video.py`, `tools/herd_video.py`, `tools/animal_orders_video.py`.

## Main types and entry points

- `dy::Game` (`Game(argc, argv)`, `start()`), `dy::Capture`, `terrainReady` / `vegetationReady` / `animalsReady` /
  `lightingReady` (also used by `CameraWalk`), `dy::registerViewSystems()`, `dy::spawnBox()`,
  `WorldViewSys::gridOffset()`.
- Context variables defined here: `WorldStepperState`, `CameraWalk`; component `WorldViewLink`.

## Systems

[WorldStepper](../systems/WorldStepper.md), [WorldView](../systems/WorldView.md), [FixedCamera](../systems/FixedCamera.md),
[SandboxWatch](../systems/SandboxWatch.md), [CameraWalk](../systems/CameraWalk.md), [SphereView](../systems/SphereView.md),
[VRRoller](../systems/VRRoller.md), [DesktopRoller](../systems/DesktopRoller.md), [AnimalAgentView](../systems/AnimalAgentView.md),
[WalkerView](../systems/WalkerView.md), [GaitView](../systems/GaitView.md), [MouseKeyboardInput](../systems/MouseKeyboardInput.md),
[ControllersInput](../systems/ControllersInput.md), [PlayerModels](../systems/PlayerModels.md).
Registered here but defined elsewhere: the systems of [src/view/systems](src-view-systems.md) and
[Terrain](../systems/Terrain.md) (`src/renderer/terrain/terrain_sys.cpp`).

# PlayerControl

| | |
|---|---|
| Class | `dy::PlayerControlSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/player_control.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `Input` and `UI`; in `common/desktop.json`, so in nearly every viewer scene. Camera owners (`FixedCamera`, `CameraWalk`, `SandboxWatch`, the `*View` systems, `DesktopRoller`) come after it and override what it wrote |

## Purpose

The free flying desktop camera, and the owner of the `Camera` context variable: WASD + Space / left Ctrl to fly,
right mouse button to look, wheel for speed, Shift to sprint; R brings the VR play area under the camera.

## Behaviour

- **preinit**: `reg.ctx().emplace<Camera>()` (defaults: position (0, 150, 0), yaw 0, pitch -0.4, fov 70°).
- **init**: camera at (0, y, 60), pitch -0.3; `y` = `TerrainGenerator::surfaceHeight(0, 60) + 20` when the
  `std::shared_ptr<TerrainGenerator>` context variable exists (made by `ChunkGenerator` in its preinit), else 0.
- **tick**:
  1. Returns at once if any entity has `DesktopView` (a physical player owns the camera and the mouse, docs/players.md).
  2. Mouse look while `Input::rightDown` (already cleared by `UI` over a window): `SDL_SetRelativeMouseMode(true)`
     (false otherwise, every tick), `yaw -= dx * 0.0025`, `pitch` -= dy * 0.0025 clamped to ±1.55 rad.
  3. Returns if ImGui wants the keyboard.
  4. The wheel (when ImGui does not want the mouse) multiplies a function-static `base_speed` (30 m/s at start) by
     1.25 or 0.8, clamped to 1..2000. The static is shared by all instances and survives scene changes.
  5. Move = sum of `forward()` / `-forward()` / `right()` / `-right()` / ±Y for FORWARD, BACKWARD, RIGHT, LEFT, UP,
     DOWN; normalised and scaled by `base_speed * (SPRINT ? 8 : 1) * dt`. Forward includes the pitch (flies where
     it looks). `camera.sprinting` = SPRINT.
  6. On `on[VR_RIG]` (R key, or the `DebugMenu` button): clears the bit, sets `VRRig::position` to the camera
     position with y on the heightfield (`surfaceHeight`) when the generator exists, and `VRRig::yaw` = camera yaw.
- **finish**: empty.

Edge cases: no collision with the terrain; `VRRig` is read with `ctx().get` only when R is pressed (the renderer
always creates it).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Camera` | context | RW | `ctx().emplace` in preinit; read and written every tick |
| `Input` | context | RW | `ctx().get`; reads the actions, mouse delta, wheel; clears VR_RIG |
| `TerrainGenerator` | context | R | `ctx().find<std::shared_ptr<TerrainGenerator>>()`: spawn and play area heights |
| `VRRig` | context | W | `ctx().get` on R: position, yaw |
| `DesktopView` | tag | R | `view` (emptiness test) |

## Side effects

- `SDL_SetRelativeMouseMode` every tick it does not return early (captures and releases the OS cursor).

## Interactions

- After `Input` / `UI`. Systems that place the camera themselves must come after it.
- `DesktopRoller` uses the yaw this system gives the camera (right mouse) as the direction of WASD, then writes the
  camera position.

## Tests and scenes

"P1 check: scripted input flies the camera, throws a box and toggles the grass" (`tests/capture/base_interactive.capture.json`,
scripted W key and mouse motion). `tests/unit/base_scene.cpp` (T2.4) checks the base list. The spawn camera is the
camera of every capture shot without its own.

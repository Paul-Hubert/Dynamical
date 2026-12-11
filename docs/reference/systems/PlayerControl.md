---
title: "PlayerControl"
kind: system
generated: tools/gen_reference.py
class: "PlayerControlSys"
scope: "Host"
---
# PlayerControl
Owns the desktop `Camera` context variable: places it at the spawn and flies it with WASD/Space/Ctrl and right-mouse look; R moves the VR play area under it.
| | |
|---|---|
| Kind | system |
| Class | `PlayerControlSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:24`](../../../src/view/systems/system_list.h#L24), [`src/view/systems/player_control.cpp:18`](../../../src/view/systems/player_control.cpp#L18), [`src/view/systems/player_control.cpp:34`](../../../src/view/systems/player_control.cpp#L34) |

## Functionality

`preinit` emplaces the `Camera` context variable (`player_control.cpp:18`); it is the system that creates the desktop camera in every desktop scene (a physical player's `PlayerBody` creates one only if it is missing).

`init` (`player_control.cpp:22`) puts the camera at (0, y, 60) with pitch -0.3 rad; `y` is 20 m above `TerrainGenerator::surfaceHeight(0, 60)` when the scene has a terrain generator (the `std::shared_ptr<TerrainGenerator>` context variable), else the `Camera` default (150).

`tick` (`player_control.cpp:34`):

1. returns at once when any entity has `DesktopView` (a physical player owns the camera and the mouse, docs/players.md);
2. while `Input::rightDown` is set (right button held and not over ImGui), turns on SDL relative mouse mode and applies mouse look: `yaw -= dx * 0.0025`, `pitch = clamp(pitch - dy * 0.0025, -1.55, 1.55)`; otherwise turns relative mode off;
3. returns if ImGui wants the keyboard;
4. the mouse wheel (when ImGui does not want the mouse) scales a function-static `base_speed` (initial 30 m/s) by 1.25 or 0.8, clamped to 1..2000. The static is shared across instances and survives scene reloads in the same process;
5. moves the camera by `normalize(move) * base_speed * (8 if SPRINT) * dt`, `move` summing `forward()`/`right()` for W/S/D/A and world up/down for Space/Ctrl; writes `camera.sprinting`;
6. on the `VR_RIG` bit (R key, or the DebugMenu button) clears it and puts the `VRRig` under the camera: same x/z, y on the terrain surface when there is a generator, same yaw.

Systems listed after it that place the camera (FixedCamera, CameraWalk, SandboxWatch, SphereView, WalkerView, GaitView, AnimalAgentView, DesktopRoller, captures) override what it did this frame.

## Lifecycle

### `preinit`

Emplaces `Camera`.

### `init`

Spawn pose of the camera (over the terrain at (0, 60) when there is a generator).

### `tick`

Free-fly camera from `Input`; R moves the `VRRig` under the camera.

## Expected behaviour

- Does nothing while an entity with `DesktopView` exists.
- Pitch is kept within +-1.55 rad.
- After R, `VRRig::position` x/z equal the camera's and `VRRig::yaw` the camera's yaw; the `VR_RIG` bit is cleared.

## Ordering

After `Input` and `UI` (uses `rightDown`, which UI filters). Any camera-driving system must come after it. In every desktop scene: `common/desktop.json` lists `Input`, `UI`, `PlayerControl`, `DebugMenu` in `host.pre`, so it is in `base`, `forest`, `forest_walk`, `forest_torch`, `tautavel_walk`, `tautavel_walk_torch`, `forest_herds`, `forest_herds_watch`, `vegetation_test`, `animals_test`, `animals_gait`, `player_fps`, `player_vr`, `player_horse`, `player_deer`, `ik_walk_slope`, `ik_walk_terrain`, the `*_view` scenes (`walker_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_view`, `animal_terrain_view`, `animal_demo_view`, `sandbox_view`, `sphere_view`, `sphere_view_heuristic`, `wheel_view`, `devita_view`, `test_boxes_view`), `rig_anim` and `vr_roller`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`DesktopView`](../components/DesktopView.md) | **R** (read) | view | Presence check: a physical player owns the camera. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Camera`](../components/Camera.md) | **RW** (readwrite) | emplace, get | Created in preinit; position/yaw/pitch/sprinting written every tick. |
| [`Input`](../components/Input.md) | **RW** (readwrite) | get | Reads movement bits, `rightDown`, `mouseDelta`, `mouseWheel`; clears `VR_RIG`. |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: surface height at the spawn and under the VR rig. |
| [`VRRig`](../components/VRRig.md) | **W** (write) | get | Position and yaw set on R. |

## Side effects

- Toggles SDL relative mouse mode (global).

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.pre |
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `devita_view` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_slope` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `rig_anim` | host.pre |
| `sandbox_view` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `test_boxes_view` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- Base system list `T2.4` (`tests/unit/base_scene.cpp`); `tests/capture/base_interactive.capture.json` (scripted W key)

## See also

- [docs/players.md](../../../docs/players.md)


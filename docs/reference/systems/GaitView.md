---
title: "GaitView"
kind: system
generated: tools/gen_reference.py
class: "GaitViewSys"
scope: "Host"
---
# GaitView

Viewer and control panel of the kinematic IK walk: a camera that keeps the feet in view, markers (test plane grid, foot and palm prints, IK targets, centre of mass, support outline) as host model entities, and a `Gait` panel that edits the command, the plane tilt and the gait parameters.

| | |
|---|---|
| Kind | system |
| Class | `GaitViewSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/gait_view.h:21`](../../../src/view/gait_view.h#L21), [`src/view/gait_view.cpp:46`](../../../src/view/gait_view.cpp#L46), [`src/view/gait_view.cpp:79`](../../../src/view/gait_view.cpp#L79), [`src/view/gait_view.cpp:301`](../../../src/view/gait_view.cpp#L301) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `world` | int | 0 | World to view. |
| `distance` | float | 3.4 | Camera distance (m). |
| `height` | float | 1.3 | Camera height (m, height - 1 above the focus plus the place's lift). |
| `azimuth` | float | 75 | Degrees from behind the walker. |
| `camera` | bool | true | Drive the desktop camera. |
| `markers` | bool | true | Draw the markers. |
| `panel` | bool | true | Show the `Gait` panel. |

## Functionality

Host system of `ik_walk_slope`, `ik_walk_terrain`, `walker_demo_terrain_view` (docs/physical-agents/ik-gait.md).

`tick` (`gait_view.cpp:79`) takes the first entity of world `world` with `GaitState` and `GaitCommand` (optional `BalanceState`, `GaitReport`, `GaitParams`) and the world's ground through `groundField(w)` (the world's `std::shared_ptr<GroundField>` context variable; emplaces a flat `PlaneField` when there is none). If there is no such entity or `state.started` is false every marker is hidden and it returns.

- **Focus**: the centre of mass (`BalanceState::com` when valid, else `GaitState::centre` + 1 m), eased at 5/s; the view heading eases toward `GaitState::heading` (1.5/s).
- **Camera** (when `camera`, `gait_view.cpp:115`): same candidate-place search as WalkerView (9 places, behind and to the `azimuth` side, then the other side, higher, more behind), clear when the lines to both feet (+0.12 m) and to the focus stay above the ground (15 samples, `GroundField::below`); eased at 2.5/s, snapping on jumps; looks 0.25 m below the focus.
- **Markers** (when `markers`, `gait_view.cpp:159`), placed by reusing host entities in order (boxes and spheres; `Transform` + `ModelRenderable` of the primitives, created on demand when `ModelManager` exists) and hiding the unused ones (scale 0): on a `PlaneField`, a 24 m tilted slab and metre grid lines (darker every 5 m) fixed to the world; each foot's current print coloured by contact (orange heel, green flat, blue toe, grey swing), its planned landing print (light grey) during swing, its `IKTarget` (yellow sphere); with scrambling, palm prints (green planted, grey reaching) and enabled hand IK targets; the centre of mass (red sphere) with a line to its ground point, the extrapolated centre of mass (magenta), and the support polygon outline (white).
- **Panel** `Gait` (when `panel`, `gait_view.cpp:227`): sliders write `GaitCommand::speed` (0..2.2 m/s) and `heading`; on a plane, pitch/roll sliders call `PlaneField::setTilt`; follow-camera/markers checkboxes and camera side/distance; read-outs of the walk (speed, slope, stride, contacts, trunk and hands), the balance (crouch, error, iterations, lead, lateral margin, capture error) and the `GaitReport` (contact error, penetration, slip, IK errors, limit use, steps, palm errors). With `GaitParams`: heel strike and toe-off angles, step width, slope slowdown, lean per slope, `yield_limits`, `scramble` and its five parameters are edited live.

`finish` (`gait_view.cpp:301`) destroys the marker entities.

## Lifecycle

### `tick`

Camera, markers and the panel (which edits the walker's command and params).

### `finish`

Destroys the marker entities.

## Expected behaviour

- Markers not placed this frame have scale 0.
- Panel edits change the walker's `GaitCommand`/`GaitParams` and the plane tilt immediately (the next world tick uses them).

## Ordering

After `WorldStepper` (this frame's ticks) and `PlayerControl`. Scenes: `ik_walk_slope`, `ik_walk_terrain`, `walker_demo_terrain_view`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`GaitState`](../components/GaitState.md) | **R** (read) | view, get | World: started, centre, heading, feet/hands state, prints, contacts, gait read-outs. |
| [`GaitCommand`](../components/GaitCommand.md) | **RW** (readwrite) | view, get | World: `speed`, `heading` edited from the panel. |
| [`BalanceState`](../components/BalanceState.md) | **R** (read) | try_get | World: com, xcom, ground, support polygon, balance read-outs. |
| [`GaitReport`](../components/GaitReport.md) | **R** (read) | try_get | World: error read-outs. |
| [`GaitParams`](../components/GaitParams.md) | **RW** (readwrite) | try_get | World: strike/toe angles, step width, slope slowdown, lean gain, yield_limits, scramble parameters edited. |
| [`IKTarget`](../components/IKTarget.md) | **R** (read) | try_get | World: positions of the feet's and hands' targets (`enabled`). |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | emplace, get, create_entity, destroy_entity | Host marker entities. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **RW** (readwrite) | emplace, get, create_entity, destroy_entity | Host marker entities: model and tint. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | The viewed world. |
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | World context `std::shared_ptr<GroundField>` via `groundField()` (a `PlaneField` emplaced if missing); `below`, `height`; `PlaneField::setTilt` from the panel. |
| [`Camera`](../components/Camera.md) | **W** (write) | get | Position, yaw, pitch when `camera`. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | find | Box and sphere primitives; `load` adds the model to its cache (and creates its model entity) on first use. |

## Side effects

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

## Scenes

| Scene | Lane |
|---|---|
| `ik_walk_slope` | host.pre |
| `ik_walk_terrain` | host.pre |
| `walker_demo_terrain_view` | host.pre |

## Tests

- `tests/capture/ik_walk.capture.json`, `ik_scramble.capture.json`; `IK.*`/`GAIT.*` (`tests/unit/ik_gait.cpp`) cover the walk itself.

## See also

- [docs/physical-agents/ik-gait.md](../../physical-agents/ik-gait.md)


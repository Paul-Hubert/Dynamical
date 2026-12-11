---
title: "WalkerView"
kind: system
generated: tools/gen_reference.py
class: "WalkerViewSys"
scope: "Host"
---
# WalkerView
Follows a world's physical human walker (`HumanBot`) with the desktop camera (terrain-aware on a ground field) and shows a `Walker` panel.
| | |
|---|---|
| Kind | system |
| Class | `WalkerViewSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/walker_view.h:16`](../../../src/view/walker_view.h#L16), [`src/view/walker_view.cpp:16`](../../../src/view/walker_view.cpp#L16), [`src/view/walker_view.cpp:25`](../../../src/view/walker_view.cpp#L25) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `world` | int | 0 | World to view. |
| `distance` | float | 4.0 | Camera distance (m). |
| `height` | float | 1.2 | Camera height (m; terrain mode: height - 1 above the focus plus the place's lift). |
| `side` | float | 1.0 | Side factor (flat: x offset multiplier; terrain: multiplies the azimuth sign). |
| `azimuth` | float | 75 | Degrees from behind the walker (terrain mode). |
| `camera` | bool | true | Drive the desktop camera. |

## Functionality

`tick` (`walker_view.cpp:25`) needs `Worlds`, the world `world`, and a built `HumanBot` in its registry context. The focus is the pelvis (`state.position[body->spine]`) eased at 6/s; the walker's heading is toward `HumanBot::target`. When the pelvis jumps more than 6 m (a new episode elsewhere) the camera snaps.

- **With a ground field** (`HumanBot::ground`, the terrain scenes): the view heading eases toward the walker's heading (1/s). Nine candidate places (behind the walker swung `side * (azimuth + turn)` degrees to one side or the other, lifted 0 to 4 m) are tried in order; a place is clear when 15 samples along the lines from the eye to each foot and to the focus stay above the ground (`GroundField::below`). The first clear place is kept while it stays clear, with a return to the first place as soon as it is clear again. The eye eases toward it (2.5/s, snapping when far), is kept 0.4 m above the ground, and looks 0.25 m below the focus.
- **Without** (flat scenes): the eye is at `focus + (distance * side, height, 0.35 distance)` looking 0.1 m above the focus.

Panel `Walker`: tick and decisions, target speed, speed (spine velocity), head height and its kill threshold (`dying_height_factor * est0`), reward (`AgentIO`, required) and episode return, and with a ground field the slope along and across the heading under the pelvis.

The header comment mentions a target marker; the code draws none.

## Lifecycle

### `tick`

Camera after the walker; panel.

## Expected behaviour

- Does nothing until the world's `HumanBot` is built.
- With `camera` false the desktop camera is untouched (panel only).

## Ordering

After `WorldStepper` and `PlayerControl`. Scenes: `walker_view`, `walker_terrain_view`, `rig_anim`, `devita_view`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | The viewed world. |
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | World context: `built`, `state` positions/velocities, `body` indices, `target`, `target_speed`, `ground`, `tick`, `decisions`, `currentHeight()`, `params.dying_height_factor`, `est0`, `cumulative_reward`. |
| [`GroundField`](../components/GroundField.md) | **R** (read) | get | Through `HumanBot::ground`: `below` for visibility and slope. |
| [`AgentIO`](../components/AgentIO.md) | **R** (read) | get | World context: `reward`. |
| [`Camera`](../components/Camera.md) | **W** (write) | get | Position, yaw, pitch when `camera`. |

## Side effects

- ImGui window `Walker`.

## Scenes

| Scene | Lane |
|---|---|
| `devita_view` | host.pre |
| `rig_anim` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |

## See also

- [docs/physical-agents/reports/terrain-walker.md](../../../docs/physical-agents/reports/terrain-walker.md)


# GaitView

| | |
|---|---|
| Class | `dy::GaitViewSys` (`src/view/gait_view.h`, `src/view/gait_view.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `world` (int, 0); `distance` (3.4 m); `height` (1.3 m); `azimuth` (75°: from behind the walker); `camera` (true); `markers` (true); `panel` (true) |
| Runs | host pre, after `WorldStepper`; scenes `ik_walk_slope`, `ik_walk_terrain`, `walker_demo_terrain_view` |

## Purpose

The viewer of the kinematic walk (docs/physical-agents/ik-gait.md): a camera that keeps the feet in view, markers
(test plane with a metre grid, sole and palm prints by contact, IK targets, centre of mass and its ground point,
extrapolated centre of mass, support outline) and a "Gait" panel that commands the walker and edits its parameters.

## Behaviour

- **tick**: marker counters reset; `hide()` scales unused markers to 0. Returns (hiding everything) without the world,
  without a `GaitState` + `GaitCommand` entity (the first is used), or before `GaitState::started`.
  1. `groundField(world)` (creates a level `PlaneField` in the world's context if none) and, if it is a `PlaneField`,
     the plane for the grid and tilt sliders.
  2. Focus = `BalanceState::com` when valid, else `GaitState::centre` + 1 m; eases at 5 /s; the view heading eases toward
     `GaitState::heading` at 1.5 /s.
  3. `camera`: nine candidate places (both sides, higher, turned 60° or 100°); a place is clear when 16 samples of the
     lines to both feet (+0.12 m) and to the focus stay above the ground (always clear before `feet_ready`); keeps the
     current one while clear, prefers the first; the eye eases (2.5 /s, snaps on jumps); writes `Camera`.
  4. `markers` (host entities from two pools, boxes and spheres of `resources/models/primitives`, created on demand
     with `Transform` + `ModelRenderable`, reused in order each frame):
     - on a plane: a 24 m tilted slab and metre lines (darker every 5 m) around the walker;
     - per foot: the sole print coloured by `FootContact` (heel orange, flat green, toe blue, swing grey), the planned
       landing in light grey while swinging, the leg's `IKTarget` as a yellow sphere;
     - with `hands_ready`: palm prints (planted green, reaching grey) and enabled arm `IKTarget`s;
     - with a valid `BalanceState`: red centre of mass, a bar to its ground point, magenta extrapolated centre of mass,
       white support polygon on the ground.
  5. `panel` "Gait": sliders writing `GaitCommand::speed` (0..2.2 m/s) and `heading`; plane pitch / roll
     (`PlaneField::setTilt`); follow camera and markers checkboxes; camera side and distance; read-outs of `GaitState`,
     `BalanceState`, `GaitReport`; and with `GaitParams`: heel strike, toe-off, step width, slope slowdown, lean per
     slope, `yield_limits`, `scramble` and its five parameters.
- **finish**: destroys every marker entity.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `GaitState` | component | R | world `view`, `get` |
| `GaitCommand` | component | RW | world `view`, `get`; speed, heading from the panel |
| `BalanceState` | component | R | world `try_get` |
| `GaitReport` | component | R | world `try_get` |
| `GaitParams` | component | RW | world `try_get`; panel sliders |
| `IKTarget` | component | R | world `try_get` on the feet's and hands' targets |
| `GroundField` | context | RW | world `ctx().find` / `emplace` through `groundField`; `setTilt` on a plane |
| `Camera` | context | W | `ctx().get` |
| `ModelManager` | context | RW | `ctx().find`: `load` |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `Transform` | component | RW | host `emplace`, `get` (markers) |
| `ModelRenderable` | component | RW | host `emplace`, `get` (tint) |

## Side effects

- Marker entities in the host (pooled, destroyed in finish); may create the world's default ground field.
- Changing the plane tilt moves the ground of the world under the walker.
- One ImGui window.

## Interactions

- After `WorldStepper`. The world's `GaitBase`, `GaitFootIK`, `GaitHandIK`, `GaitBalance`, `Fabrik` read the command
  and parameters it writes on the next tick.

## Tests and scenes

`IK.*`, `GAIT.*` (`tests/unit/ik_gait.cpp`) test the walk headless. Captures `tests/capture/ik_walk.capture.json`,
`tests/capture/ik_scramble.capture.json` show its markers.

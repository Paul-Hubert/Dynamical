---
title: "WorldStepper"
kind: system
generated: tools/gen_reference.py
class: "WorldStepperSys"
scope: "Host"
---
# WorldStepper
Steps the scene's simulation worlds (`Worlds`) in real time from the frame clock, at most 8 fixed ticks a frame, with pause and single-step from a `Worlds` panel; publishes the interpolation factor in `WorldStepperState`.
| | |
|---|---|
| Kind | system |
| Class | `WorldStepperSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/world_stepper.h:11`](../../../src/view/world_stepper.h#L11), [`src/view/world_stepper.h:21`](../../../src/view/world_stepper.h#L21), [`src/view/world_stepper.cpp:11`](../../../src/view/world_stepper.cpp#L11), [`src/view/world_stepper.cpp:15`](../../../src/view/world_stepper.cpp#L15) |

## Functionality

In `dynamical`, a scene may declare **worlds** (independent registries with their own Jolt physics, clock and fixed-lane system set, `scene/world.h`). `Game::start` creates them into the `Worlds` host context variable and runs their preinit/init; this system is what advances them.

`preinit` emplaces `WorldStepperState` (`world_stepper.cpp:11`). Every `tick` (`world_stepper.cpp:15`), when `Worlds` exists and is not empty:

1. `state.h` = the `WorldClock::dt` of world 0 (all worlds are assumed to share it);
2. not paused: an accumulator gains `min(dt, 0.25)`; `ticks = min(floor(accumulator / h), 8)`; the accumulator loses `ticks * h`, and if more than one tick is still owed (the host is too slow) it is reset to 0 instead of spiralling. Paused with `step_once` set: exactly one tick, then `step_once` is cleared;
3. `worlds->step(ticks)` runs every world `ticks` times **sequentially on this thread** (no executor is passed; each `World::tick` runs the world's fixed systems with the Act/Observe phases of its decision window);
4. `state.ticks += ticks`; `state.alpha` = `accumulator / h` (1 while paused): how far the host frame is between the last two ticks, which `WorldView`, `SphereView` and `VRRoller`/`DesktopRoller` use to interpolate `PhysicsPose`;
5. draws the `Worlds` ImGui window (at (10, 380) on first use): world count, total ticks, `h`, a **Pause** checkbox and a **Step** button (sets `paused` and `step_once`).

Under captures and probes the frame dt is fixed (`RunArgs::fixed_frame_dt`), so the number of ticks per frame and the drawn poses are reproducible.

## Lifecycle

### `preinit`

Emplaces `WorldStepperState`.

### `tick`

Accumulates frame time, steps all worlds, updates `alpha`/`ticks`, draws the `Worlds` panel.

## Expected behaviour

- At most `max_ticks` (8) world ticks per frame; frame dt is capped at 0.25 s.
- While paused no tick runs except one per press of Step; `alpha` is 1.
- `0 <= alpha < 1` (when not paused and keeping up).
- Does nothing without worlds.

## Ordering

In `host.pre`, before the host systems that read world state (SphereView, VRRoller, DesktopRoller, WalkerView, GaitView, AnimalAgentView, SandboxWatch) and before `WorldView` (in `host.post`). Systems that write commands into a world for this frame's ticks (VRRoller, DesktopRoller, AnimalAgentView's orders) run after it, so their commands take effect on the next frame's ticks. Used in `test_boxes_view`, `wheel_view`, `walker_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `rig_anim`, `devita_view`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `sandbox_view`, `ik_walk_slope`, `ik_walk_terrain`, `animal_view`, `animal_terrain_view`, `animal_demo_view`, `player_deer`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`WorldStepperState`](../components/WorldStepperState.md) | **RW** (readwrite) | emplace, get | `h`, `paused`, `step_once`, `ticks`, `alpha`. |
| [`Worlds`](../components/Worlds.md) | **RW** (readwrite) | find | `step(ticks)` advances every world registry (all their systems run inside). |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | World 0's registry context: `dt`, the fixed tick length. |

## Side effects

- Runs every world's fixed systems (physics steps, agents, policies) synchronously on the main thread.
- ImGui window `Worlds`.

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.pre |
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `devita_view` | host.pre |
| `ik_walk_slope` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_deer` | host.pre |
| `rig_anim` | host.pre |
| `sandbox_view` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `test_boxes_view` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- `tests/capture/worlds_stepper.capture.json` (Pause and Step clicked in `test_boxes_view`), `worlds_boxes.capture.json`; SR.18 (`tests/onnx/vr_roller.cpp`)

## See also

- [docs/physical-agents/scenes.md](../../../docs/physical-agents/scenes.md)
- [docs/physical-agents/simulation.md](../../../docs/physical-agents/simulation.md)


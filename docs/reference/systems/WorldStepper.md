# WorldStepper

| | |
|---|---|
| Class | `dy::WorldStepperSys` (`src/view/world_stepper.h`, `src/view/world_stepper.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `UI` and before every system that reads the worlds' poses (`SphereView`, `VRRoller`, `DesktopRoller`, `GaitView`, `WalkerView`, `AnimalAgentView`, `SandboxWatch`) and before `WorldView` (post) |

## Purpose

Steps the scene's simulation worlds (`Worlds` context variable, made by `Game::start` from the scene's `worlds`) in
real time from the frame clock, at most 8 ticks a frame, with a "Worlds" panel to pause and single step; publishes
the interpolation factor for the systems that draw the worlds.

## Behaviour

- **preinit**: `reg.ctx().emplace<WorldStepperState>()`.
- **tick** (returns without `Worlds` or with none):
  1. `state.h` = `WorldClock::dt` of world 0 (all worlds share the template's rate).
  2. Not paused: `accumulator += min(dt, 0.25)`; `ticks = min(floor(accumulator / h), 8)`; `accumulator -= ticks * h`;
     if more than one tick is still owed the accumulator is reset to 0 (drops time rather than spiralling).
     Paused with `step_once`: one tick, `step_once` cleared.
  3. `worlds->step(ticks)` without an executor: the worlds are ticked one after the other on the main thread.
  4. `state.ticks += ticks`; `state.alpha = paused ? 1 : accumulator / h`.
  5. ImGui window "Worlds" (at (10, 380) on first use): count, tick, h; "Pause" checkbox (`paused`); "Step" button sets
     `paused` and `step_once`.

Under a capture or probe `dt` is `RunArgs::fixed_frame_dt`, so the number of ticks per frame is fixed and the
captures reproducible.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `WorldStepperState` | context | RW | `ctx().emplace` in preinit, `ctx().get` |
| `Worlds` | context | RW | `ctx().find`; `step()` ticks every world |
| `WorldClock` | context | R | world 0's `reg.ctx().get` (world registry) |

## Side effects

- Runs every world's systems (`World::tick`): all of their side effects (Jolt steps, agents, sockets of the policy
  systems...) happen inside this system's tick.
- One ImGui window, collapsed on first use by `SphereView`.

## Interactions

- `WorldView` (post) and the view systems read `WorldStepperState::alpha` to draw bodies between their last two
  ticks (`PhysicsPose`).
- `ModelWatcher` comes before it in the sphere scenes (tested by SR.18).

## Tests and scenes

"P2 check: scripted clicks pause and single-step WorldStepper" (`tests/capture/worlds_stepper.capture.json`), "V2.1
test_boxes_view at frame 300 matches its golden" (`tests/capture/worlds_boxes.capture.json`), SR.18
(`tests/onnx/vr_roller.cpp`: order in `vr_roller`).

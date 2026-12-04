# WorldStepper

`WorldStepperSys` · [`src/view/world_stepper.cpp`](../../../src/view/world_stepper.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

Steps the scene's worlds (the `worlds` block of a scene, `Worlds` context variable made by `Game`) in real time from the frame clock, as `dynamical_train` steps them as fast as it can. It publishes how far the frame is between the last two ticks ([WorldStepperState](../components/WorldStepperState.md)`::alpha`) so the views draw dynamic bodies smoothly, and has a panel to pause and single-step.

## Behaviour

**preinit**: emplaces `WorldStepperState`.

**tick** (nothing without `Worlds` or with no world):
1. `h` = world 0's `WorldClock::dt` (every world is assumed to tick at the same rate).
2. Not paused: `accumulator += min(dt, 0.25)`, `ticks = min(floor(accumulator / h), 8)`, `accumulator -= ticks x h`; if more than one tick is still owed after that (too slow to keep up), the accumulator is dropped to 0 instead of spiralling. Paused with `step_once`: one tick, `step_once` cleared.
3. `Worlds::step(ticks)`: every world runs its systems `ticks` times (sequentially: no executor is passed).
4. `ticks` total += ticks; `alpha` = accumulator / h, or 1 while paused.
5. ImGui window "Worlds" (first at 10, 380): world count, tick, h; "Pause" checkbox; "Step" button (pauses and asks for one tick next frame).

Under a capture or probe the frame clock is fixed (`fixed_frame_dt`, 1/60), so the number of ticks per frame and the captures are reproducible.

## Parameters

None: the constructor ignores its params (`docs/physical-agents/scenes.md` shows a `"realtime": true` that is not read).

## Components

None in the host registry.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [WorldStepperState](../components/WorldStepperState.md) | create | preinit | |
| [WorldStepperState](../components/WorldStepperState.md) | readwrite | tick | h, ticks, alpha, pause state |
| [Worlds](../components/Worlds.md) | readwrite | tick | optional: `step(ticks)` |
| [WorldClock](../components/WorldClock.md) | read | tick | world 0's registry: tick length |

## Side effects

Runs every world's fixed-step systems (Jolt steps, agents, policies, sandbox life) from inside the host pre tick: their cost lands in this system's profile zone. ImGui window "Worlds".

## Order and dependencies

In the pre list before the systems that read this frame's world state: SphereView, VRRoller, DesktopRoller (SR.18 checks WorldStepper before both rollers), WalkerView, GaitView, AnimalAgentView, SandboxWatch, AnimalBotSteer; `ModelWatcher` (policy reload) before it. `WorldView` in the post list draws the result. Scenes: every `*_view` scene, ik_walk_slope, ik_walk_terrain, rig_anim, vr_roller, player_deer, test_boxes_view, sandbox_view.

## Tests

`tests/onnx/vr_roller.cpp` (SR.18 order). GPU checks: "P2 check: scripted clicks pause and single-step WorldStepper" (`tests/capture/worlds_stepper.capture.json`: clicks Pause, then Step) and "V2.1 test_boxes_view at frame 300 matches its golden" (`worlds_boxes.capture.json`).

# Observation

| | |
|---|---|
| Class | `dy::ObservationSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `Observation@observe`, after `Rewards@observe`, before `Episode@observe`. Also in the kinematic walk templates (`ik_world`, `ik_demo_world`) without `Rewards` |

## Purpose

Writes the walker's observation: two stacked frames of the `heidelbot_notoes_2` layout (3 header + 9 per joint = 138).

## Behaviour

Returns when not built.
1. Snapshot of the next window's command: spine position, target speed, target velocity = horizontal direction to the
   target x target speed.
2. `observeV2`: header = (speed error along the spine's heading frame x, head error = clamp(1 - height / est0, 0, 1),
   speed error along z); target velocity is zero while dying or recording, and the difference is zero when recording
   with `speed_diff_zero_recording`. Per joint, in the yaw-only heading frame of its frame segment: the child's Unity
   primary axis, secondary axis and the anchor velocity.
3. Non-finite values become 0. `observation = previous_frame ++ current`; `previous_frame = current`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | state read; snapshot and previous_frame written |
| `AgentIO` | context | W | observation (276 floats) |

## Side effects

None.

## Interactions

After `Rewards` (which rates against the previous snapshot). `GaitRoutes` clears `previous_frame` at the first recorded
decision of a route.

## Tests and scenes

`tests/unit/humanbot.cpp` (S8.1 oracle layout against Unity), `tests/unit/humanbot_rig.cpp` (T9.2, T9.4),
`tests/unit/ik_gait.cpp` (GAIT.9), `tests/unit/terrain_walker.cpp` (TW.9).

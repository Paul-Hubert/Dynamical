---
title: "Observation"
kind: system
generated: tools/gen_reference.py
class: "ObservationSys"
scope: "World"
---
# Observation
Observe phase: records the command of the next window (snapshot) and writes the stacked 2 x 138 observation (layout heidelbot_notoes_2) into AgentIO.
| | |
|---|---|
| Kind | system |
| Class | `ObservationSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:362`](../../../src/logic/agents/humanbot.h#L362), [`src/logic/agents/humanbot.cpp:871`](../../../src/logic/agents/humanbot.cpp#L871), [`src/logic/agents/humanbot.cpp:285`](../../../src/logic/agents/humanbot.cpp#L285), [`src/logic/agents/humanbot.cpp:268`](../../../src/logic/agents/humanbot.cpp#L268) |

## Functionality

Sets the decision snapshot: spine position, target speed, and target velocity `tsv` = horizontal direction to the target times the target speed. Then `observeV2` (humanbot.cpp:285) writes one 138-float frame: header `[d . x, head_error, d . z]` where `d = tsv - horizontal spine velocity` (zero when dying or recording, or the difference zeroed when recording and `speed_diff_zero_recording`), expressed in the spine's yaw-only heading frame (`headingFrame`: x forward, y up, z = x cross y), `head_error = clamp(1 - currentHeight / est0, 0, 1)`; then per joint 9 floats: the child's Unity primary axis, secondary axis and the anchor velocity, each projected into the heading frame of the joint's frame segment (its parent, or the Spine when the parent is the pelvis). Non-finite values become 0.

`AgentIO::observation` = previous frame (zeros after a reset) followed by the current one; the current frame is kept as `previous_frame`.

## Lifecycle

### `tick`

Snapshot + observation stack.

## Expected behaviour

- The observation is always 276 finite floats.
- The first observation of an episode has its older half zero.

## Ordering

Observe phase, after `Rewards@observe` and before `Episode@observe`. In `ik_world` / `ik_demo_world` it is the only observe system (the kinematic walk is recorded as demonstrations; `GaitRoutes` decides `recordable` / `done`). Used by: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`); ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | writes `snapshot`, `previous_frame`; reads state, target, body, est0, ground |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | writes `observation` |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world@observe |
| `devita_view` | world@observe |
| `ik_check` | world@observe |
| `ik_check_terrain` | world@observe |
| `ik_walk_slope` | world@observe |
| `ik_walk_terrain` | world@observe |
| `rig_anim` | world@observe |
| `rig_check` | world@observe |
| `walker_demo` | world@observe |
| `walker_demo_gait` | world@observe |
| `walker_demo_terrain` | world@observe |
| `walker_demo_terrain_view` | world@observe |
| `walker_eval` | world@observe |
| `walker_terrain_eval` | world@observe |
| `walker_terrain_train` | world@observe |
| `walker_terrain_view` | world@observe |
| `walker_train` | world@observe |
| `walker_view` | world@observe |

## Tests

- T4.*, T8.* tests/unit/humanbot.cpp
- tests/unit/humanbot_rig.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)


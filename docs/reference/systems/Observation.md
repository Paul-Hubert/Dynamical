# Observation

`ObservationSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Writes the HumanBot walker's observation (layout heidelbot_notoes_2, docs/physical-agents/agent-runtime.md) and takes the decision snapshot the next window is rewarded against.

## Behaviour

Only `tick`, as `Observation@observe`. Returns when the walker is not built.
1. Snapshot: `spine` = the spine segment's position, `target_speed`, `tsv` = horizontal unit direction to the target × target speed.
2. `observeV2` fills a 138-float frame:
   - header: the target velocity minus the spine's horizontal velocity, along the spine's heading x and z axes (indices 0 and 2), and the head error clamp(1 − height / est0, 0, 1) (index 1). The target velocity is zero while dying or recording; the difference is zero while recording when `speed_diff_zero_recording`.
   - per joint (9 floats at 3 + 9j): the child's Unity axis and secondary axis, and the anchor velocity, all in the yaw-only heading frame of the joint's frame segment (its parent, or the Spine when that is the pelvis).
3. Non-finite values become 0. `AgentIO::observation` = previous frame then current frame (276 floats); the current frame becomes `previous_frame`.

## Parameters

None. `params.speed_diff_zero_recording` (true).

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | state, target; `snapshot`, `previous_frame` written |
| [AgentIO](../components/AgentIO.md) | write | tick | `observation` |

## Side effects

Ground field look-ups for the head height on a terrain.

## Order and dependencies

After `Rewards@observe` (which rates against the old snapshot), before `Episode@observe`. In the kinematic walk worlds (`ik_world`, `ik_demo_world`) it runs alone in the Observe phase to record demonstrations; `GaitRoutes` empties `previous_frame` at the first recorded decision. Scenes: `humanbot_world`, `humanbot_terrain_world`, `rig_world`, `ik_world`, `ik_demo_world` templates.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) T8.1 (heading frames), S8.1 (oracle layout against Unity); [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) T9.2/T9.4 (recorded observations); [tests/unit/ik_gait.cpp](../../../tests/unit/ik_gait.cpp) GAIT.9; [tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp) TW.9, TW.10.

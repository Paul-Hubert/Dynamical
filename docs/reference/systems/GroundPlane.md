# GroundPlane

| | |
|---|---|
| Class | `dy::GroundPlaneSys` (`src/logic/agents/ground_field.h`, `src/logic/agents/ground_field.cpp`) |
| Registered | `src/logic/agents/ground_field.cpp` (`registerGroundField`) — scope World, needs renderer no; made with its params |
| Params | `pitch` (float, 0): degrees about +x, positive rises toward -z; `roll` (float, 0): degrees about +z, positive rises toward +x |
| Runs | world fixed lane; only preinit does anything (tick is empty). Before `AgentFactory` in the list when the walker should see it |

## Purpose

Makes a tilted plane the world's ground field: what the kinematic walk plants its feet on (no collider involved).

## Behaviour

preinit: `insert_or_assign<std::shared_ptr<GroundField>>(PlaneField(pitch, roll))`, a plane through the origin with normal
(-cos p sin r, cos p cos r, sin p). `below` returns the plane's point under a position (none above it or further than the
distance), `top` the plane's point anywhere. Without any ground system, `groundField()` makes a level plane at y = 0 on
first use.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `GroundField` | context | W | insert_or_assign (`std::shared_ptr<GroundField>`) |

## Side effects

None.

## Interactions

Read by the gait systems, `GaitRoutes`, and copied into `HumanBot::ground` by `AgentFactory`. A test can call
`PlaneField::setTilt` later, which bumps `version` so `GaitFootIK` refits the prints.

## Tests and scenes

`tests/unit/ik_gait.cpp` (IK.7, GAIT.2, GAIT.7, GAIT.10), `tests/unit/terrain_walker.cpp` (TW.1, TW.2, TW.4, TW.7); scene
`ik_walk_slope`.

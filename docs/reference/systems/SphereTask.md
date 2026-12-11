---
title: "SphereTask"
kind: system
generated: tools/gen_reference.py
class: "SphereTaskSys"
scope: "World"
---
# SphereTask
Sphere roller, after PhysicsStep: accumulates the per-tick reward against the observed target, drifts the live target toward its goal, and ends the episode off the field or after a fall.
| | |
|---|---|
| Kind | system |
| Class | `SphereTaskSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/sphere_roller.h:115`](../../../src/logic/agents/sphere_roller.h#L115), [`src/logic/agents/sphere_roller.cpp:230`](../../../src/logic/agents/sphere_roller.cpp#L230) |

## Functionality

Every fixed tick after `PhysicsStep`, on the single sphere agent (skipped while its body is not created):

1. **Reward**: when the episode has a decision, adds `sphereReward(v, decision_target, reward_scale)` = `exp(-|v_xz - target_xz| / reward_scale)` to `reward_sum`, the horizontal speed error to `error_sum` and counts `reward_ticks`. The target is the one the policy saw when it chose this window's action (`decision_target`), not the live one.
2. **Target drift**: unless `steered`, `goal_timer` counts down and a new goal is drawn when it expires (`drawGoal`: a heading within `max_goal_turn` of the current one, or back toward `home` +-45 deg when farther than `home_radius`; a speed from `speed_range` or 0 with `stop_chance`; a timer from `goal_interval`). The live heading turns toward the goal at most `turn_rate` rad/s and the speed changes at most `acceleration` m/s^2.
3. **Bounds**: when `|x|` or `|z|` exceeds `bounds` (> 0) or the sphere is `fall_depth` below `home`, sets `ended` and `out_of_bounds` and parks the world (`Parked::value = true`): the `Every`-phase systems stop until the Observe phase of the window reports the end.

## Lifecycle

### `tick`

Reward accumulation, target drift, bounds check.

## Expected behaviour

- Per-tick reward is in (0, 1], 1 when the horizontal velocity equals the observed target.
- The live target's heading and speed change at bounded rates.
- Leaving the bounds or falling parks the world until `SphereObserve` reports the terminal step.

## Ordering

After `PhysicsStep` (reads the velocity after the step), before `SphereObserve@observe`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SphereAgent`](../components/SphereAgent.md) | **RW** (readwrite) | view, get | reward sums, heading, speed, goal, ended, out_of_bounds |
| [`Transform`](../components/Transform.md) | **R** (read) | view, get | position for bounds and home distance |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, get | body id for the linear velocity |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **R** (read) | get | linear velocity of the body |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | goal draws |
| [`Parked`](../components/Parked.md) | **W** (write) | find | parked when the episode ends out of bounds |

## Side effects

- Parks the world (stops `Every`-phase systems) when the sphere leaves the field

## Scenes

| Scene | Lane |
|---|---|
| `sphere_roll` | world |
| `sphere_roll_hills` | world |
| `sphere_view` | world |
| `sphere_view_heuristic` | world |
| `vr_roller` | world |
| `wheel_roll` | world |
| `wheel_view` | world |

## Tests

- SR.* tests/unit/sphere_roller.cpp

## See also

- [docs/physical-agents/sphere-roller.md](../../../docs/physical-agents/sphere-roller.md)


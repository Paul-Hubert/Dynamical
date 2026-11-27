# SphereTask

| | |
|---|---|
| Class | `dy::SphereTaskSys` (`src/logic/agents/sphere_roller.h`, `src/logic/agents/sphere_roller.cpp`) |
| Registered | `src/logic/agents/sphere_roller.cpp` — scope World, needs renderer no |
| Params | none (`SphereAgent`) |
| Runs | world fixed lane, every tick, after `PhysicsStep`, before `SphereObserve@observe` |

## Purpose

The sphere roller's per-tick task: the reward against the target the policy saw, the drift of the live target, the bounds.

## Behaviour

Returns without the agent or before its body exists. With the velocity after the step:
1. When the window answers a decision: `reward_sum += exp(-|v_xz - decision_target| / reward_scale)`, `error_sum += |v_xz -
   decision_target|`, `reward_ticks++`. The reward is against the observed target, not the live one (SR.4).
2. Unless steered: the goal timer runs down; at 0 a new goal (`drawGoal`): beyond `home_radius` from the spawn point a heading
   back toward it +-45 degrees, else within `max_goal_turn` of the current heading; a new speed; a new interval.
3. The live heading turns toward the goal at `turn_rate`, the speed changes at `acceleration`.
4. Off the field (|x| or |z| > `bounds`, when > 0) or `fall_depth` below the spawn point: `ended`, `out_of_bounds`, and the
   world is parked until the Observe phase.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `SphereAgent` | component | RW | view, get |
| `Transform` | component | R | position |
| `RigidBody` | component | R | body id |
| `PhysicsWorld` | context | R | GetLinearVelocity |
| `WorldRng` | context | RW | goal draws |
| `Parked` | context | W | set on leaving the field |

## Side effects

Parks the world when the sphere leaves the field or falls.

## Interactions

Needs the `Transform` written by `RigidBody` / `PhysicsStep` sync. `SphereObserve` turns the sums into the window reward.

## Tests and scenes

`tests/unit/sphere_roller.cpp` (SR.2, SR.4, SR.6, SR.7, SR.17).

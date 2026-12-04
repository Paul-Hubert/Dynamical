# SphereTask

`SphereTaskSys` · [`src/logic/agents/sphere_roller.cpp`](../../../src/logic/agents/sphere_roller.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The sphere roller's task after each physics step: the reward of the tick, the drift of the live target, and the end of the episode by bounds or by a fall.

## Behaviour

Only `tick`, every physics tick after `PhysicsStep`. Returns when there is no sphere agent or its body is not created.
1. Once there is a decision: reward += exp(−|v_xz − decision target| / `reward_scale`) and error += |v_xz − decision target|, against the target the policy saw when it chose this window's action, not the live one; `reward_ticks++`.
2. Unless `steered`, the goal timer counts down; at 0 a new goal is drawn. Beyond `home_radius` from the spawn point (when > 0), the new heading points back home ± 45°. Otherwise it is the current heading ± `max_goal_turn`. The speed comes from `speed_range` (0 with `stop_chance`), and the timer from `goal_interval`.
3. The live target turns toward the goal heading at most `turn_rate` × h and changes speed at most `acceleration` × h.
4. Outside `bounds` (|x| or |z|, when > 0) or more than `fall_depth` below the spawn point: `ended`, `out_of_bounds`, and `Parked` set true until the Observe phase.

## Parameters

None (fields of `SphereAgent`).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SphereAgent](../components/SphereAgent.md) | readwrite | tick | sums, target, goal, end flags |
| [RigidBody](../components/RigidBody.md) | read | tick | body id |
| [Transform](../components/Transform.md) | read | tick | position |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [WorldRng](../components/WorldRng.md) | readwrite | tick | goal draws |
| [Parked](../components/Parked.md) | write | tick | true when the episode ends here |
| [PhysicsWorld](../components/PhysicsWorld.md) | read | tick | linear velocity |

## Side effects

Random draws.

## Order and dependencies

After `PhysicsStep` (and the physics system's Transform write-back), before `SphereObserve@observe`. A player's `steerSphere` (VRRoller, DesktopRoller) sets the goal of a steered agent. Scenes: `sphere_world`, `sphere_world_hills`.

## Tests

[tests/unit/sphere_roller.cpp](../../../tests/unit/sphere_roller.cpp) SR.2, SR.4, SR.6, SR.7, SR.17.

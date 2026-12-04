# SphereObserve

`SphereObserveSys` · [`src/logic/agents/sphere_roller.cpp`](../../../src/logic/agents/sphere_roller.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The sphere roller's Observe phase: the window's reward and end of episode, then the observation of the live target, whose velocity becomes the target of the next window.

## Behaviour

Only `tick`, as `SphereObserve@observe`. Returns when there is no sphere agent.
1. **RESET** (`AgentIO::reset_requested`): cleared; `resetSphereEpisode` (see [SphereControl](SphereControl.md#behaviour)); with `stagger`, `decisions` starts at a random point in [0, max_decisions), so that worlds do not all end (and rebuild their ground) together.
2. **Otherwise, unless a reset is pending**: reward = mean of the window's tick rewards (0 with none); stat `Sphere/Speed error` (mean error); `decisions++`; unless `steered`, the episode ends at `max_decisions`. `done` = `truncated` = ended (every end is a limit: the policy sees neither the clock nor its position). On an end: stat `Sphere/Out of bounds`, `pending_reset = true` (`SphereControl` resets at the next window), `Parked` set false. The sums are cleared.
3. **Observation**, 16 floats in the goal frame of the live target: the ground normal under the sphere, `probe_distance` ahead along the horizontal velocity (along the target when slower than 0.05 m/s), and `probe_distance` ahead along the target; velocity; angular velocity; target speed. The normals come from downward rays from radius + 2 m above (zero when nothing is hit).
4. `decision_target` = the live target velocity, `decision_heading` = its heading, `has_decision` = not ended.

## Parameters

None (fields of `SphereAgent`).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SphereAgent](../components/SphereAgent.md) | readwrite | tick | sums, decisions, end flags, decision target |
| [RigidBody](../components/RigidBody.md) | read | tick | body id, radius |
| [Transform](../components/Transform.md) | read, write | tick | position; written by a RESET |
| [PhysicsPose](../components/PhysicsPose.md) | write | tick | only on RESET |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AgentIO](../components/AgentIO.md) | readwrite | tick | `reset_requested`; reward, stats, done, truncated, observation |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | RESET draws, stagger |
| [Parked](../components/Parked.md) | write | tick | false at an end |
| [WorldInfo](../components/WorldInfo.md) | read | tick | only on RESET |
| [TerrainColliders](../components/TerrainColliders.md) | readwrite | tick | only on RESET |
| [WorldClock](../components/WorldClock.md) | read | tick | only on RESET |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | velocities, ground rays; teleport on RESET |

## Side effects

Three ground ray casts per observation; on RESET the body is teleported, terrain colliders are required and random draws are made.

## Order and dependencies

After `SphereTask`. Scenes: `sphere_world`, `sphere_world_hills`.

## Tests

[tests/unit/sphere_roller.cpp](../../../tests/unit/sphere_roller.cpp) SR.4, SR.5, SR.7, SR.12, SR.17; [tests/protocol/sphere_env.cpp](../../../tests/protocol/sphere_env.cpp) SR.9.

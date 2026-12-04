# SphereControl

`SphereControlSys` · [`src/logic/agents/sphere_roller.cpp`](../../../src/logic/agents/sphere_roller.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The sphere roller's agent setup and actuator (docs/physical-agents/sphere-roller.md). A dynamic sphere is steered by one torque vector to match a target velocity that drifts during the episode; there is one agent per world. This system makes the agent, starts episodes, and applies the policy's torque.

## Behaviour

**preinit.** `agentIO(reg)`: emplaces the world's [`AgentIO`](../components/AgentIO.md).

**init.** Looks for entities with [`SphereAgent`](../components/SphereAgent.md), `Transform` and `RigidBody`. Unless there is exactly one, it logs an error; with none it returns, and with several it uses the first. `AgentIO::configure(behavior, 16, 3)`, then `resetSphereEpisode`.

**resetSphereEpisode** (also from `SphereObserve`):
- Spawn point: uniform in a disc of `spawn_radius` around (world index × `spawn_spacing`, 0). With `TerrainColliders`, it asks for the colliders of the column around the point (`require`, ±2 m, between the surface height ± overhang amplitude + 8 m) so that there is ground to land on. A downward ray (`groundBelow`) puts the sphere on the ground (radius + 2 mm above it; y = 0 when nothing is hit).
- `home` = the point; `Transform` = the point with identity rotation; the Jolt body is teleported there at rest (when created); `PhysicsPose`, when present, is set to the point.
- Target: steered agents stay at rest facing their last goal heading (speed 0). Otherwise a random heading, a speed drawn in `speed_range` (0 with `stop_chance`), the goal equal to it, and a goal timer in `goal_interval`.
- Decision target, torque, sums, counters and flags cleared; `Parked` set false; `AgentIO` action, reward, done, truncated and stats cleared.

**tick**, every physics tick, before `PhysicsStep`:
1. On a window's first tick: a pending reset runs first. The action (3 values clamped to [-1, 1], non-finite as 0, only once there was a decision) is a torque in the goal frame of the target the last observation showed (`decision_heading`: y up, z along the target, x = up × z); torque = `max_torque` × that frame × action.
2. Every tick, a non-zero held torque is added to the sphere's body (`AddTorque`).

## Parameters

None from the system entry. Settings are fields of the `SphereAgent` component (scene variables of `sphere_world`: `max_torque`, `max_decisions`, `spawn_radius`, `spawn_spacing`, `stagger`, `steered`, `turn_rate`, `acceleration`, `fall_depth`, `behavior`).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [SphereAgent](../components/SphereAgent.md) | readwrite | init, tick | settings and episode state; held torque |
| [RigidBody](../components/RigidBody.md) | read | init, tick | body id, radius |
| [Transform](../components/Transform.md) | write | init, tick | reset: the spawn pose |
| [PhysicsPose](../components/PhysicsPose.md) | write | init, tick | reset: `try_get`, set to the spawn pose |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AgentIO](../components/AgentIO.md) | create, readwrite | preinit, init, tick | made, configured; action read; cleared by a reset |
| [WorldClock](../components/WorldClock.md) | read | init, tick | window start; time for `require` |
| [WorldRng](../components/WorldRng.md) | readwrite | init, tick | reset draws |
| [WorldInfo](../components/WorldInfo.md) | read | init, tick | world index for `spawn_spacing` |
| [TerrainColliders](../components/TerrainColliders.md) | readwrite | init, tick | `surfaceHeight`, `require` on reset |
| [Parked](../components/Parked.md) | write | init, tick | reset: false |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | init, tick | `groundBelow`, teleport, `AddTorque` |

## Side effects

A Jolt torque on the sphere every tick; the body teleported on reset; terrain colliders built under the spawn point; random draws; an error log when the scene does not have exactly one sphere agent.

## Order and dependencies

After `RigidBody` (the body must exist), `WorldTerrain` and `TrainerActions@act` (or `Policy@act` / `SphereHeuristic@act`), before `PhysicsStep`. Scenes: `sphere_world` (sphere_roll, sphere_view, sphere_view_heuristic, vr_roller, wheel_roll, wheel_view) and `sphere_world_hills` (sphere_roll_hills).

## Tests

[tests/unit/sphere_roller.cpp](../../../tests/unit/sphere_roller.cpp) SR.1, SR.4 to SR.8, SR.11, SR.12, SR.17, SR.22, SR.23; [tests/protocol/sphere_env.cpp](../../../tests/protocol/sphere_env.cpp) SR.9, SR.10; [tests/onnx/policy_runner.cpp](../../../tests/onnx/policy_runner.cpp) SR.16; [tests/onnx/vr_roller.cpp](../../../tests/onnx/vr_roller.cpp) SR.18 to SR.20.

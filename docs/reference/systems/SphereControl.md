---
title: "SphereControl"
kind: system
generated: tools/gen_reference.py
class: "SphereControlSys"
scope: "World"
---
# SphereControl
Sphere roller, before PhysicsStep: at the start of a window applies a pending episode reset and turns the agent's action into a world torque; every tick adds that torque to the sphere's Jolt body.
| | |
|---|---|
| Kind | system |
| Class | `SphereControlSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/sphere_roller.h:105`](../../../src/logic/agents/sphere_roller.h#L105), [`src/logic/agents/sphere_roller.cpp:186`](../../../src/logic/agents/sphere_roller.cpp#L186), [`src/logic/agents/sphere_roller.cpp:201`](../../../src/logic/agents/sphere_roller.cpp#L201) |

## Functionality

The sphere roller (docs/physical-agents/sphere-roller.md) is one dynamic sphere (`Transform` + `RigidBody` + `SphereAgent`) steered by one torque vector, rewarded for matching a drifting target velocity. One agent per world, the world's `AgentIO` context variable.

`init` checks there is exactly one entity with `SphereAgent`, `Transform` and `RigidBody` (logs an error otherwise, and does nothing when there is none), configures the AgentIO (behaviour from `SphereAgent::behavior`, 16 observations `SphereObs`, 3 actions) and starts an episode with `resetSphereEpisode`.

`resetSphereEpisode` (sphere_roller.cpp:110) spawns the sphere at rest: a random point within `spawn_radius` of `(WorldInfo::index * spawn_spacing, 0)`; when the world has `TerrainColliders` it asks for the colliders of a 4 m column around that point (`require` over the generator's surface height +- overhang amplitude + 8 m) so the ground exists, then ray casts down (`PhysicsWorld::groundBelow`) and puts the sphere `radius + 2 mm` above the hit. It writes `Transform`, the Jolt body's position / rotation / velocities, `PhysicsPose` when present, sets `home`, draws a fresh target (random heading, speed from `speed_range` or 0 with `stop_chance`, a goal timer; a `steered` agent keeps the last steered heading at speed 0), clears the episode counters, un-parks the world (`Parked::value = false`) and clears the AgentIO's action, reward, done, truncated and stats.

`tick`: on the first tick of a window it runs a pending reset (`SphereAgent::pending_reset`, set by `SphereObserve` after a terminal step) and converts the action: each component clamped to [-1, 1] (non finite -> 0), only if a decision exists, as a torque in the goal frame of the heading the observation was made in (`decision_heading`, `GoalFrame`: y up, z the target direction), times `max_torque`, stored in `SphereAgent::torque`. Every tick that torque is added to the body (`BodyInterface::AddTorque`) when non zero.

Used by `common/sphere_world.json` and `common/sphere_world_hills.json` (scenes `sphere_roll`, `sphere_roll_hills`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_roll`, `wheel_view`).

## Lifecycle

### `preinit`

Creates the world's `AgentIO` context variable (`agentIO(reg)`) so the host sees an agent.

### `init`

Configures the AgentIO from the single `SphereAgent` and starts the first episode (`resetSphereEpisode`).

### `tick`

Window start: pending reset, action -> world torque. Every tick: AddTorque on the body.

## Expected behaviour

- Exactly one SphereAgent entity per world is expected; with none the system is inert.
- The torque applied over a window is constant and expressed in the frame of the target the policy observed, not the live one.
- No torque before the first decision of an episode.

## Ordering

Template order: `RigidBody`, `WorldTerrain`, `TrainerActions@act` (or `Policy@act` / `SphereHeuristic@act`), `SphereControl`, `PhysicsStep`, `SphereTask`, `SphereObserve@observe`. Must run after the Act phase wrote the action and before `PhysicsStep` integrates the torque.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SphereAgent`](../components/SphereAgent.md) | **RW** (readwrite) | view, get | torque, decision_heading, has_decision, pending_reset; all episode state on reset |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, get | position and rotation set on reset |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, get | body id and half extent (radius) for spawn height and AddTorque |
| [`PhysicsPose`](../components/PhysicsPose.md) | **W** (write) | try_get | interpolation pose reset to the spawn point |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | the world's one agent (context variable, `agentIO(reg)`) |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | window start; time for the collider request |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | spawn point and targets |
| [`WorldInfo`](../components/WorldInfo.md) | **R** (read) | find | world index for `spawn_spacing` |
| [`TerrainColliders`](../components/TerrainColliders.md) | **RW** (readwrite) | find | `std::shared_ptr<TerrainColliders>`: surface height, `require` of the spawn column |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | get | `groundBelow` ray, body position / velocity reset, AddTorque |
| [`Parked`](../components/Parked.md) | **W** (write) | find | un-parked on reset |

## Side effects

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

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
- SR.9, SR.10 tests/protocol/sphere_env.cpp
- SR.13-SR.20 tests/onnx/

## See also

- [docs/physical-agents/sphere-roller.md](../../../docs/physical-agents/sphere-roller.md)


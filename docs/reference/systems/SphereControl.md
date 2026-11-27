# SphereControl

| | |
|---|---|
| Class | `dy::SphereControlSys` (`src/logic/agents/sphere_roller.h`, `src/logic/agents/sphere_roller.cpp`) |
| Registered | `src/logic/agents/sphere_roller.cpp` (`registerSphereRoller`) — scope World, needs renderer no |
| Params | none (the `SphereAgent` component) |
| Runs | world fixed lane, every tick, after `TrainerActions@act` (or a policy / `SphereHeuristic`), before `PhysicsStep` (`sphere_world`: 60 Hz physics, 15 Hz decisions) |

## Purpose

The sphere roller task (docs/physical-agents/sphere-roller.md): a dynamic sphere steered by one torque vector to match a
target velocity that drifts during the episode. One agent per world. This system creates the agent and applies its action.

## Behaviour

**preinit**: emplaces the world's `AgentIO`.

**init**: expects exactly one entity with `SphereAgent`, `Transform` and `RigidBody` (error log otherwise; returns with
none). Configures `AgentIO` (`behavior`, 16 observations, 3 actions) and calls `resetSphereEpisode`:
- spawn point within `spawn_radius` of (world index x `spawn_spacing`, 0); with terrain colliders, the column around it is
  required (colliders built synchronously) from the generator's height range there; the sphere rests on the ground found
  below (`PhysicsWorld::groundBelow`) + its radius + 2 mm; `Transform`, the Jolt body (zero velocity) and `PhysicsPose` set;
- steered: at rest facing the last steered heading; otherwise a random heading and speed (0 with `stop_chance`, else in
  `speed_range`) held for one goal interval;
- decision and window state cleared, the world un-parked, `AgentIO` action / reward / done / stats cleared.

**tick**: on the first tick of a window, a pending reset runs first; the action (3 floats clamped to [-1, 1], zero before
the first decision of an episode) is a torque in the goal frame of the last observation's target (y up, z the target
heading, x = y cross z), times `max_torque`, turned to the world. Every tick that held torque is added to the Jolt body.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AgentIO` | context | RW | emplace (preinit), configure, action read, reset |
| `SphereAgent` | component | RW | view, get |
| `Transform` | component | RW | reset |
| `RigidBody` | component | R | body id, half_extent |
| `PhysicsPose` | component | W | try_get (reset) |
| `WorldClock` | context | R | tick, decision_period, dt |
| `WorldRng` | context | RW | spawn and target draws |
| `WorldInfo` | context | R | world index |
| `TerrainColliders` | context | RW | require() around the spawn point |
| `PhysicsWorld` | context | RW | AddTorque, groundBelow, SetPositionRotationAndVelocity |
| `Parked` | context | W | un-parked on reset |

## Side effects

A torque on the sphere's Jolt body every tick; terrain colliders built on reset; error log on a wrong entity count.

## Interactions

`SphereTask` rates the window against the same decision target; `SphereObserve` sets `pending_reset` and the next decision
target.

## Tests and scenes

`tests/unit/sphere_roller.cpp` (SR.4, SR.6, SR.7, SR.8, SR.11, SR.17, SR.22, SR.23), `tests/protocol/sphere_env.cpp` (SR.9),
`tests/onnx/vr_roller.cpp` (SR.18 to SR.20); scenes `sphere_roll`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`.

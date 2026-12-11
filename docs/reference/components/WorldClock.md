---
title: "WorldClock"
kind: context
generated: tools/gen_reference.py
header: "src/scene/world.h:23"
registered_as: ""
---
# WorldClock

A world's fixed tick and decision window.

| | |
|---|---|
| Kind | context |
| Header | [`src/scene/world.h:23`](../../../src/scene/world.h#L23) |

## Description

From the template's `clock` (`physics_hz`, `control_hz`; physics_hz a multiple of control_hz).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `dt` | `double` | 1/60 | seconds per tick |
| `decision_period` | `uint32_t` | 1 | ticks per decision |
| `tick` | `uint64_t` | 0 | ticks done |

## Lifecycle

Emplaced by `World::World`; `tick` advanced by `World::tick`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [AnimalChecks](../systems/AnimalChecks.md), [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md), [AnimalRewards](../systems/AnimalRewards.md), [AnimalTermination](../systems/AnimalTermination.md), [GaitRoutes](../systems/GaitRoutes.md), [Pursuit](../systems/Pursuit.md), [Rewards](../systems/Rewards.md), [Sandbox](../systems/Sandbox.md), [SandboxLife](../systems/SandboxLife.md), [SandboxObserve](../systems/SandboxObserve.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [Task](../systems/Task.md), [Termination](../systems/Termination.md), [TrackActions](../systems/TrackActions.md), [WorldStepper](../systems/WorldStepper.md), [WorldTerrain](../systems/WorldTerrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | get | `dt` for episode and arc lengths |
| [AnimalChecks](../systems/AnimalChecks.md) | system | World | **R** | get | `tick`, `decision_period`, `dt` |
| [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md) | system | World | **R** | get | `decision_period`, `tick` |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **R** | get | `dt` for the window length and episode length |
| [AnimalTermination](../systems/AnimalTermination.md) | system | World | **R** | get | `dt` for the episode length |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **R** | get | `tick`, `dt`, `decision_period` |
| [Pursuit](../systems/Pursuit.md) | system | World | **R** | get | `tick % decision_period` marks the first tick of a window |
| [Rewards](../systems/Rewards.md) | system | World | **R** | get | `dt` for the window length; `dt` for episode and arc lengths |
| [Sandbox](../systems/Sandbox.md) | system | World | **R** | get | window start |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **R** | get | once-a-second grass growth |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **R** | get | window length, walker episode ticks |
| [SphereControl](../systems/SphereControl.md) | system | World | **R** | get | window start; time for the collider request |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **R** | get | through `resetSphereEpisode` |
| [Task](../systems/Task.md) | system | World | **R** | get | `dt` for the arc length |
| [Termination](../systems/Termination.md) | system | World | **R** | get | `dt` for the episode length |
| [TrackActions](../systems/TrackActions.md) | system | World | **R** | get | dt check |
| [WorldStepper](../systems/WorldStepper.md) | system | Host | **R** | get | World 0's registry context: `dt`, the fixed tick length. |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **R** | get | `tick * dt`: the time used for eviction |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalChecks](../systems/AnimalChecks.md)

_None._

### [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md)

- Reads the species files (`resources/animals/species/<id>.json` / `.bin`) from disk at init.
- Moves Jolt kinematic bodies.
- Logs errors when the walk cannot be set up.
- Consumes `WorldRng`.

### [AnimalRewards](../systems/AnimalRewards.md)

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

### [AnimalTermination](../systems/AnimalTermination.md)

_None._

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

### [Pursuit](../systems/Pursuit.md)

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxLife](../systems/SandboxLife.md)

- Consumes the contact events recorded by the Jolt listener

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

### [Task](../systems/Task.md)

- Draws from WorldRng.
- Samples the GroundField (marching cubes blocks may be meshed and cached in TerrainField).

### [Termination](../systems/Termination.md)

- Parks the world (SystemSet skips non-observe systems).

### [TrackActions](../systems/TrackActions.md)

- Reads `resources/agents/tracks/*.track.json` (+ binary).
- Throws AssetError on a mismatched track.

### [WorldStepper](../systems/WorldStepper.md)

- Runs every world's fixed systems (physics steps, agents, policies) synchronously on the main thread.
- ImGui window `Worlds`.

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/world.cpp:169`](../../../src/scene/world.cpp#L169) | **RW** | phases of the decision window |
| [`src/train/train_host.cpp:131`](../../../src/train/train_host.cpp#L131) | **R** |  |


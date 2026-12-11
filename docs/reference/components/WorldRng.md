---
title: "WorldRng"
kind: context
generated: tools/gen_reference.py
header: "src/scene/world.h:31"
registered_as: ""
---
# WorldRng

The world's random stream (mt19937_64 seeded worldSeed(base, index)) with its own portable distributions.

| | |
|---|---|
| Kind | context |
| Header | [`src/scene/world.h:31`](../../../src/scene/world.h#L31) |

## Description

`uniform()`, `uniform(a, b)`, `normal()`, `unitSphere()`, `engine`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `engine` | `std::mt19937_64` | seed |  |

## Lifecycle

Emplaced by `World::World`.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md), [AnimalRewards](../systems/AnimalRewards.md), [AnimalTask](../systems/AnimalTask.md), [BoxDrop](../systems/BoxDrop.md), [Disturbances](../systems/Disturbances.md), [GaitRoutes](../systems/GaitRoutes.md), [Pursuit](../systems/Pursuit.md), [PursuitObserve](../systems/PursuitObserve.md), [Rewards](../systems/Rewards.md), [RigidBody](../systems/RigidBody.md), [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [SphereTask](../systems/SphereTask.md), [Task](../systems/Task.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **RW** | get | speed draw, target/yaw draw, random init, slope sign, spawn point and direction draws (`drawStart`, `drawDirection`) |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **RW** | get | draws of the reset: yaw, soft depth, start point, command, order |
| [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md) | system | World | **RW** | get | run or walk, style, yaw, phase, warm-up, command draws |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **RW** | get | through `resetAnimalBot` |
| [AnimalTask](../systems/AnimalTask.md) | system | World | **RW** | get | draws of commands, directions and orders |
| [BoxDrop](../systems/BoxDrop.md) | system | World | **RW** | get | every random draw (sizes, jitter, heights, orientations, colours) |
| [Disturbances](../systems/Disturbances.md) | system | World | **RW** | get | chance, segment, directions, magnitudes |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | get | warm-up jitter, spawn and direction draws |
| [Pursuit](../systems/Pursuit.md) | system | World | **RW** | get | places, yaws, phases of new dots |
| [PursuitObserve](../systems/PursuitObserve.md) | system | World | **RW** | get | through `populate` on a reset |
| [Rewards](../systems/Rewards.md) | system | World | **RW** | get | speed draw, target/yaw draw, random init, slope sign, spawn point and direction draws (`drawStart`, `drawDirection`) |
| [RigidBody](../systems/RigidBody.md) | system | Both | **RW** | find | one draw of `engine` for a `HeightField` with seed 0 (worlds only) |
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | get | places, yaws, sexes, ages, mind phases, birth side |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | get | through populate on RESET |
| [SphereControl](../systems/SphereControl.md) | system | World | **RW** | get | spawn point and targets |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **RW** | get | stagger and reset draws |
| [SphereTask](../systems/SphereTask.md) | system | World | **RW** | get | goal draws |
| [Task](../systems/Task.md) | system | World | **RW** | get | direction / target / speed draws |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md)

- Reads the species files (`resources/animals/species/<id>.json` / `.bin`) from disk at init.
- Moves Jolt kinematic bodies.
- Logs errors when the walk cannot be set up.
- Consumes `WorldRng`.

### [AnimalRewards](../systems/AnimalRewards.md)

- On reset: teleports the ragdoll's bodies (Jolt `SetPositionRotationAndVelocity`), may log a warning when no route start is found.
- Consumes `WorldRng` on reset.

### [AnimalTask](../systems/AnimalTask.md)

- Consumes the world's `WorldRng` stream.

### [BoxDrop](../systems/BoxDrop.md)

- Creates `count` entities at init
- Consumes the world RNG stream

### [Disturbances](../systems/Disturbances.md)

- Applies Jolt impulses.
- Consumes WorldRng draws every tick when pushing is on.

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

### [Pursuit](../systems/Pursuit.md)

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

### [PursuitObserve](../systems/PursuitObserve.md)

- On a RESET destroys every dot and creates new ones
- Pushes trainer stats on the agents

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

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

### [SphereTask](../systems/SphereTask.md)

- Parks the world (stops `Every`-phase systems) when the sphere leaves the field

### [Task](../systems/Task.md)

- Draws from WorldRng.
- Samples the GroundField (marching cubes blocks may be meshed and cached in TerrainField).


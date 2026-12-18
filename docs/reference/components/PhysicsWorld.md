---
title: "PhysicsWorld"
kind: context
generated: tools/gen_reference.py
header: "src/physics/physics_world.h:97"
registered_as: ""
---
# PhysicsWorld

A Jolt physics system with its job system and temporary allocator.

| | |
|---|---|
| Kind | context |
| Header | [`src/physics/physics_world.h:97`](../../../src/physics/physics_world.h#L97) |

## Description

Host: created with the default `PhysicsConfig` (thread pool of hardware/2 - 1 threads) by the first physics system (`physicsWorld(reg)`). Worlds: emplaced by `World::World` from the template's `physics` block (`threads`, `max_bodies`, `max_body_pairs`, `max_contacts`, `temp_bytes`, `gravity`, `substeps`, `allow_sleeping`, `friction_combine`/`restitution_combine` geometric|max|min, solver overrides). Object layers static/moving/agent/sensor/animal with the collision table of `PhysicsLayers`. Queries outside the step: `groundBelow`, `castStatic`, `sphereContact`. Needs a `JoltRuntime` alive.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `settings` | `PhysicsConfig` | defaults | `config()` |
| `physics` | `std::unique_ptr<JPH::PhysicsSystem>` |  | `system()`, `bodies()` |

## Lifecycle

Emplaced by the World constructor or on first use in the host; destroyed with the registry.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalSync](../systems/AnimalSync.md), [BodySync](../systems/BodySync.md), [Energy](../systems/Energy.md), [SandboxLife](../systems/SandboxLife.md), [SphereTask](../systems/SphereTask.md), [SphereView](../systems/SphereView.md) |
| **RW** readwrite | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md), [AnimalRewards](../systems/AnimalRewards.md), [AnimalSoftGround](../systems/AnimalSoftGround.md), [BodyDrives](../systems/BodyDrives.md), [Disturbances](../systems/Disturbances.md), [EnergyFormulas](../systems/EnergyFormulas.md), [Grab](../systems/Grab.md), [Hold](../systems/Hold.md), [Mounting](../systems/Mounting.md), [Physics](../systems/Physics.md), [PhysicsStep](../systems/PhysicsStep.md), [PlayerLegs](../systems/PlayerLegs.md), [Rewards](../systems/Rewards.md), [RiderSeat](../systems/RiderSeat.md), [RigPoseApply](../systems/RigPoseApply.md), [RigidBody](../systems/RigidBody.md), [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [TerrainColliders](../systems/TerrainColliders.md), [TrackActions](../systems/TrackActions.md), [VRBody](../systems/VRBody.md), [VRHands](../systems/VRHands.md), [WorldTerrain](../systems/WorldTerrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **RW** | find, emplace | `physicsWorld(reg)`: bodies teleported to the spawn pose (`SetPositionRotationAndVelocity`), mass properties rewritten when `totalMass` changed, max angular velocity set, constraint warm starts reset |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **RW** | find, emplace | `physicsWorld(reg)`: bodies and constraints added, teleported to the standing pose |
| [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md) | system | World | **RW** | find, emplace | kinematic bodies moved / teleported |
| [AnimalRewards](../systems/AnimalRewards.md) | system | World | **RW** | find, emplace | through `resetAnimalBot` → `standAnimalBot`: bodies teleported, constraint warm starts reset |
| [AnimalSoftGround](../systems/AnimalSoftGround.md) | system | World | **RW** | find, emplace | `AddForce` on segment bodies |
| [AnimalSync](../systems/AnimalSync.md) | system | World | **R** | find, emplace | body positions, rotations and velocities |
| [BodyDrives](../systems/BodyDrives.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; Jolt body interface (positions, rotations, activation) and constraints are used through it |
| [BodySync](../systems/BodySync.md) | system | World | **R** | find, emplace | body positions and velocities |
| [Disturbances](../systems/Disturbances.md) | system | World | **RW** | find, emplace | `AddImpulse`, `AddAngularImpulse` |
| [Energy](../systems/Energy.md) | system | World | **R** | find, emplace | gravity from the config |
| [EnergyFormulas](../systems/EnergyFormulas.md) | system | World | **RW** | find, emplace | installs the contact impulse listener; gravity |
| [Grab](../systems/Grab.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; Jolt body interface, narrow phase shape queries and constraints are used through it |
| [Hold](../systems/Hold.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; body positions and velocities, the narrow phase ray cast |
| [Mounting](../systems/Mounting.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; narrow phase shape queries, collision groups and the hop velocity through it |
| [Physics](../systems/Physics.md) | system | Host | **RW** | find, emplace | `step()`, `MoveKinematic`, pose reads, body counts |
| [PhysicsStep](../systems/PhysicsStep.md) | system | World | **RW** | find, emplace | `config().substeps`, `step()`, `MoveKinematic`, pose reads (`physicsWorld(reg)` creates a default one if the template made none) |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; body positions, velocities and mass, forces, the narrow phase ray cast |
| [Rewards](../systems/Rewards.md) | system | World | **RW** | find, emplace | `physicsWorld(reg)`: bodies teleported to the spawn pose (`SetPositionRotationAndVelocity`), mass properties rewritten when `totalMass` changed, max angular velocity set, constraint warm starts reset |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; gravity, body position, velocity and mass, forces |
| [RigPoseApply](../systems/RigPoseApply.md) | system | World | **RW** | find, emplace | MoveKinematic / SetPositionAndRotation |
| [RigidBody](../systems/RigidBody.md) | system | Both | **RW** | find, emplace | the Jolt system bodies are added to (`physicsWorld(reg)` creates the default one when missing); `config().allow_sleeping` |
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | find, emplace | contact listener, walls, ragdoll bodies and constraints |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **R** | find, emplace | segment states; the contact listener |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | find, emplace | ragdolls rebuilt on RESET |
| [SphereControl](../systems/SphereControl.md) | system | World | **RW** | get | `groundBelow` ray, body position / velocity reset, AddTorque |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **RW** | get | velocities, ground probes; body reset on RESET |
| [SphereTask](../systems/SphereTask.md) | system | World | **R** | get | linear velocity of the body |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | get | World context: body velocity, `castStatic`, `groundBelow`. |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **RW** | find, emplace | bodies read through `GetBodyLockInterfaceNoLock`; static collider bodies added and removed |
| [TrackActions](../systems/TrackActions.md) | system | World | **RW** | find, emplace | `SetPositionAndRotation`, `MoveKinematic` |
| [VRBody](../systems/VRBody.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; the player's body is moved through its body interface |
| [VRHands](../systems/VRHands.md) | system | Host | **RW** | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; body positions, velocities, masses, collision groups, teleports and forces through its body interface |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **RW** | find, emplace | body bounds read; static collider bodies added/removed |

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

### [AnimalSoftGround](../systems/AnimalSoftGround.md)

- Adds forces to Jolt bodies.

### [AnimalSync](../systems/AnimalSync.md)

_None._

### [BodyDrives](../systems/BodyDrives.md)

- Adds and removes Jolt SixDOFConstraints; sets their motor targets and limits
- Activates bodies

### [BodySync](../systems/BodySync.md)

- Emplaces PhysicsPose on drawn shape entities.

### [Disturbances](../systems/Disturbances.md)

- Applies Jolt impulses.
- Consumes WorldRng draws every tick when pushing is on.

### [Energy](../systems/Energy.md)

- Reads Jolt constraint lambdas.

### [EnergyFormulas](../systems/EnergyFormulas.md)

- Sets the Jolt PhysicsSystem's ContactImpulseListener (once per world).

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [PhysicsStep](../systems/PhysicsStep.md)

- Steps the world's Jolt system (JobSystemSingleThreaded with `threads: 1`)
- Tracy zone `Jolt update`

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate

### [RigPoseApply](../systems/RigPoseApply.md)

- Moves Jolt bodies.
- Logs an error once per process when the bot is dynamic (static flag).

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

### [SphereTask](../systems/SphereTask.md)

- Parks the world (stops `Every`-phase systems) when the sphere leaves the field

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

### [TrackActions](../systems/TrackActions.md)

- Reads `resources/agents/tracks/*.track.json` (+ binary).
- Throws AssetError on a mismatched track.

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/world.cpp:127`](../../../src/scene/world.cpp#L127) | **W** | emplaced from the template |
| [`src/scene/world.cpp:184`](../../../src/scene/world.cpp#L184) | **R** | World::hash |
| [`src/logic/agents/ragdoll.cpp`](../../../src/logic/agents/ragdoll.cpp) | **RW** | ragdoll bodies and constraints |


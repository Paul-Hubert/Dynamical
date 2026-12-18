---
title: "RigidBody"
kind: component
generated: tools/gen_reference.py
header: "src/logic/components/rigid_body.h:15"
registered_as: "RigidBody"
---
# RigidBody

A Jolt body for the entity: shape, motion type and material; the Jolt body id once created.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/components/rigid_body.h:15`](../../../src/logic/components/rigid_body.h#L15) |
| Scene name | `RigidBody` |

## Description

Needs a `Transform`. `RigidBodySys` ("RigidBody") creates the body on its next tick; destroying the entity or removing the component removes the body. Dynamic: simulated, the Transform is written back (with a `PhysicsPose`). Kinematic: follows the Transform written by gameplay code (VR hands), pushes dynamic bodies. Static: never moves. Fields are only read when the body is made. Dynamic bodies get LinearCast motion quality and enhanced internal edge removal. Scene JSON: `motion` (static|dynamic|kinematic), `shape` (box|sphere|capsule) and the fields below.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `motion` | `RigidBody::Motion` | Dynamic | Static, Dynamic or Kinematic |
| `shape` | `RigidBody::Shape` | Box | Box, Sphere or Capsule |
| `half_extent` | `glm::vec3` | (0.5, 0.5, 0.5) | metres, scale included. Sphere radius = x; capsule radius = x, half height of the cylinder = y (local Y) |
| `offset` | `glm::vec3` | (0, 0, 0) | shape centre relative to the Transform position, local space |
| `friction` | `float` | 0.6 | Jolt friction |
| `restitution` | `float` | 0.1 | Jolt restitution |
| `angular_damping` | `float` | 0.05 | Jolt's default |
| `mass` | `float` | 0 | kg, inertia scaled to it (dynamic only); 0: Jolt's density of 1000 kg/m3 |
| `lock_rotation` | `bool` | false | dynamic body translates only (player bodies) |
| `initial_velocity` | `glm::vec3` | (0, 0, 0) | m/s at creation (dynamic only) |
| `initial_angular_velocity` | `glm::vec3` | (0, 0, 0) | rad/s at creation (dynamic only) |
| `body` | `uint32_t` | 0xffffffff | JPH::BodyID index and sequence number, written by RigidBodySys; `created()` when valid |

## Lifecycle

Added by scenes, prefabs, BoxDrop, BoxThrower, PlayerSpawn, agents; removed by RigidBodySys when Jolt refuses it; removing it or destroying the entity removes the Jolt body (RigidBodySys on_destroy).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [BodyDrives](../systems/BodyDrives.md), [DesktopRoller](../systems/DesktopRoller.md), [Grab](../systems/Grab.md), [Hold](../systems/Hold.md), [Mounting](../systems/Mounting.md), [Physics](../systems/Physics.md), [PhysicsStep](../systems/PhysicsStep.md), [PlayerLegs](../systems/PlayerLegs.md), [RiderSeat](../systems/RiderSeat.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [SphereTask](../systems/SphereTask.md), [SphereView](../systems/SphereView.md), [TerrainColliders](../systems/TerrainColliders.md), [VRBody](../systems/VRBody.md), [VRHands](../systems/VRHands.md), [VRRoller](../systems/VRRoller.md), [WorldTerrain](../systems/WorldTerrain.md), [WorldView](../systems/WorldView.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [BoxDrop](../systems/BoxDrop.md), [BoxRing](../systems/BoxRing.md), [BoxThrower](../systems/BoxThrower.md), [DebugMenu](../systems/DebugMenu.md), [ModelLineup](../systems/ModelLineup.md), [Mountables](../systems/Mountables.md), [PlayerSpawn](../systems/PlayerSpawn.md), [VRControl](../systems/VRControl.md) |
| **RW** readwrite | [RigidBody](../systems/RigidBody.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [BodyDrives](../systems/BodyDrives.md) | system | Host | **R** | view, try_get, all_of, on_destroy | body ids of the driven body and the anchor, motion type |
| [BoxDrop](../systems/BoxDrop.md) | system | World | **W** | emplace | dynamic box or capsule, friction 1, restitution 0 |
| [BoxRing](../systems/BoxRing.md) | system | Host | **W** | emplace | Dynamic box bodies through `spawnBox`. |
| [BoxThrower](../systems/BoxThrower.md) | system | Host | **W** | emplace | Dynamic body with `initial_velocity`, through `spawnBox`. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **W** | emplace | Boxes dropped through `spawnBox`. |
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **R** | view, get | World: radius. |
| [Grab](../systems/Grab.md) | system | Host | **R** | try_get, on_destroy | body ids; `bodyEntity` validates hits; on_destroy drops grips |
| [Hold](../systems/Hold.md) | system | Host | **R** | try_get, all_of | body ids, bodyEntity of the ray hit |
| [ModelLineup](../systems/ModelLineup.md) | system | Host | **W** | emplace | Dynamic body, half extent and offset from the bounds. |
| [Mountables](../systems/Mountables.md) | system | Host | **W** | emplace, destroy_entity | kinematic box of the collider |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |
| [Physics](../systems/Physics.md) | system | Host | **R** | view | `motion`, `body`: which bodies to move kinematically and read back (the body of a fallen entity goes with RigidBodySys's on_destroy hook) |
| [PhysicsStep](../systems/PhysicsStep.md) | system | World | **R** | view | `motion`, `body` |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | view, try_get | view filter; body id via playerBodyId; `bodyEntity` reads the ground entity's RigidBody to validate it |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | player capsule (70 kg, lock_rotation), hand boxes (1.5 kg), prop boxes |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **R** | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |
| [RigidBody](../systems/RigidBody.md) | system | Both | **RW** | view, get, remove, on_destroy | reads the shape/motion/material fields, writes `body`; removed when the body cannot be made; on_destroy removes the Jolt body |
| [SphereControl](../systems/SphereControl.md) | system | World | **R** | view, get | body id and half extent (radius) for spawn height and AddTorque |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **R** | view, get | body id and radius |
| [SphereTask](../systems/SphereTask.md) | system | World | **R** | view, get | body id for the linear velocity |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | view, get | World: `half_extent.x` (radius), `created()`, `body` id. |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | view | created dynamic bodies whose Jolt bounds and velocity are read |
| [VRBody](../systems/VRBody.md) | system | Host | **R** | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |
| [VRControl](../systems/VRControl.md) | system | Host | **W** | emplace | Kinematic hand bodies (half extent 0.04); dynamic thrown boxes via `spawnBox` (half extent, `initial_velocity`). |
| [VRHands](../systems/VRHands.md) | system | Host | **R** | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |
| [VRRoller](../systems/VRRoller.md) | system | Host | **R** | view, get | World: `half_extent.x` (radius). |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **R** | view | created dynamic bodies whose bounds and velocity are read from Jolt |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | view | World: `created()`, `shape`, `half_extent`, `offset`. |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | try_get | motion: Static or moving |

## Side effects of those systems

### [BodyDrives](../systems/BodyDrives.md)

- Adds and removes Jolt SixDOFConstraints; sets their motor targets and limits
- Activates bodies

### [BoxDrop](../systems/BoxDrop.md)

- Creates `count` entities at init
- Consumes the world RNG stream

### [BoxRing](../systems/BoxRing.md)

- Creates 12 entities with dynamic Jolt bodies.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [BoxThrower](../systems/BoxThrower.md)

- Creates a dynamic box entity with a Jolt body per click.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [ModelLineup](../systems/ModelLineup.md)

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).
- Logs an error (ModelManager) for each glTF that fails to load.

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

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

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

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

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/system_registry.cpp:60`](../../../src/scene/system_registry.cpp#L60) | **RW** | JSON emplace and save |
| [`src/scene/world.cpp:181`](../../../src/scene/world.cpp#L181) | **R** | `World::hash`: poses of every created body (determinism tests) |
| [`src/scene/probe.cpp:32`](../../../src/scene/probe.cpp#L32) | **R** | behaviour probe of RigidBody entities |


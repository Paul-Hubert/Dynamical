---
title: "PhysicsPose"
kind: component
generated: tools/gen_reference.py
header: "src/physics/physics_sys.h:22"
registered_as: ""
---
# PhysicsPose

Last two simulated poses of a dynamic body.

| | |
|---|---|
| Kind | component |
| Header | [`src/physics/physics_sys.h:22`](../../../src/physics/physics_sys.h#L22) |

## Description

Host: `Physics` interpolates the Transform between them; worlds: `PhysicsStep` writes the current pose into the Transform and `WorldView` draws between the two. Entities with one are destroyed by `Physics` when they fall below -1000 m.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `prev_position` | `glm::vec3` |  | pose of the step before |
| `position` | `glm::vec3` |  | pose of the last step |
| `prev_rotation` | `glm::quat` |  |  |
| `rotation` | `glm::quat` |  |  |

## Lifecycle

Emplaced by `RigidBodySys` for each new dynamic body (seeded with its Transform), by sandbox/agents for ragdoll segments; removed with the entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [DesktopRoller](../systems/DesktopRoller.md), [SphereView](../systems/SphereView.md), [VRRoller](../systems/VRRoller.md), [WorldView](../systems/WorldView.md) |
| **W** write | [RigidBody](../systems/RigidBody.md), [SphereControl](../systems/SphereControl.md), [SphereObserve](../systems/SphereObserve.md), [VRHands](../systems/VRHands.md) |
| **RW** readwrite | [AnimalSync](../systems/AnimalSync.md), [BodySync](../systems/BodySync.md), [Physics](../systems/Physics.md), [PhysicsStep](../systems/PhysicsStep.md), [SandboxLife](../systems/SandboxLife.md), [VRBody](../systems/VRBody.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalSync](../systems/AnimalSync.md) | system | World | **RW** | try_get, emplace | with `draw`: current and previous pose for interpolation |
| [BodySync](../systems/BodySync.md) | system | World | **RW** | try_get, emplace | previous/current pose for interpolation in WorldView |
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **R** | try_get | World: interpolation. |
| [Physics](../systems/Physics.md) | system | Host | **RW** | view, destroy_entity | previous/current poses shifted and refreshed after each step, read for interpolation |
| [PhysicsStep](../systems/PhysicsStep.md) | system | World | **RW** | view | shifted to `prev_*`, refreshed from Jolt |
| [RigidBody](../systems/RigidBody.md) | system | Both | **W** | emplace_or_replace | seeded with the transform for new dynamic bodies |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **RW** | try_get, emplace | draw: interpolation poses of the shapes |
| [SphereControl](../systems/SphereControl.md) | system | World | **W** | try_get | interpolation pose reset to the spawn point |
| [SphereObserve](../systems/SphereObserve.md) | system | World | **W** | try_get | through `resetSphereEpisode` |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | try_get | World: previous/current pose for interpolation. |
| [VRBody](../systems/VRBody.md) | system | Host | **RW** | try_get | prev_position and position += head delta |
| [VRHands](../systems/VRHands.md) | system | Host | **W** | try_get | reset to the target on teleport |
| [VRRoller](../systems/VRRoller.md) | system | Host | **R** | try_get | World: interpolation of the sphere position. |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | try_get | World: previous/current pose for interpolation. |

## Side effects of those systems

### [AnimalSync](../systems/AnimalSync.md)

_None._

### [BodySync](../systems/BodySync.md)

- Emplaces PhysicsPose on drawn shape entities.

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [PhysicsStep](../systems/PhysicsStep.md)

- Steps the world's Jolt system (JobSystemSingleThreaded with `threads: 1`)
- Tracy zone `Jolt update`

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

### [SandboxLife](../systems/SandboxLife.md)

- Consumes the contact events recorded by the Jolt listener

### [SphereControl](../systems/SphereControl.md)

- Sets Jolt body position, rotation and velocity on reset; adds torque every tick
- Requests terrain colliders around the spawn point
- Logs an error when the world does not hold exactly one sphere agent

### [SphereObserve](../systems/SphereObserve.md)

- Ray casts against the physics world
- Pushes trainer stats
- Resets the Jolt body on a trainer RESET

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

### [VRHands](../systems/VRHands.md)

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/world_view.cpp:98`](../../../src/view/world_view.cpp#L98) | **R** | interpolated drawing of world bodies |
| [`src/view/sphere_view.cpp:95`](../../../src/view/sphere_view.cpp#L95) | **R** |  |
| [`src/view/roller_player.cpp:119`](../../../src/view/roller_player.cpp#L119) | **R** |  |


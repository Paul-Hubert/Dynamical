---
title: "Mountable"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/mount.h:33"
registered_as: ""
---
# Mountable

On an animal that can be ridden: its saddle, the joint carrying it, its trunk box, the speeds a rider asks, its rider and collider.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/mount.h:33`](../../../src/logic/player/mount.h#L33) |

## Description

Lengths are in the animal's model space (before its Transform's scale). The saddle in world space is `saddleOf(reg, entity)` (src/logic/player/mount.h:74): through `AnimalPose::world[joint]` when the joint is set, else the Transform.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `saddle` | `glm::vec3` | (0, 1, 0) | top of the back where the rider sits, Transform frame |
| `joint` | `int` | -1 | joint of the AnimalPose carrying the saddle; -1: the Transform |
| `joint_local` | `glm::vec3` | 0 | saddle in that joint's frame |
| `centre` | `glm::vec3` | (0, 0.8, 0) | centre of the trunk box, Transform frame |
| `half_extent` | `glm::vec3` | (0.3, 0.3, 0.8) | half size of the trunk box |
| `walk_speed` | `float` | 1.5 | m/s asked when walking (x Transform scale.y) |
| `run_speed` | `float` | 5 | m/s with the run button |
| `rider` | `entt::entity` | null | written by Mounting |
| `collider` | `entt::entity` | null | written by Mountables: the entity of its kinematic body |

## Lifecycle

Added by Mountables on Animals of the listed species and on AnimalBotProxy entities (tests add it by hand); its collider entity is destroyed with it.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [MountSteering](../systems/MountSteering.md), [RiderSeat](../systems/RiderSeat.md) |
| **RW** readwrite | [Mountables](../systems/Mountables.md), [Mounting](../systems/Mounting.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | try_get | walk_speed, run_speed |
| [Mountables](../systems/Mountables.md) | system | Host | **RW** | view, emplace, get, on_destroy | emplaced; rider read; collider written |
| [Mounting](../systems/Mounting.md) | system | Host | **RW** | try_get, get, all_of | rider written; collider read; saddle via saddleOf |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **R** | all_of, get | saddleOf: saddle, joint, joint_local |

## Side effects of those systems

### [MountSteering](../systems/MountSteering.md)

_None._

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate


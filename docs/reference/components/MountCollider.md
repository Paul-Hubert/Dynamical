---
title: "MountCollider"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/mount.h:48"
registered_as: ""
---
# MountCollider

On the entity holding the kinematic box body of a Mountable.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/mount.h:48`](../../../src/logic/player/mount.h#L48) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `mount` | `entt::entity` | null | the animal |

## Lifecycle

Created and destroyed by Mountables (with Transform, Ungrabbable, kinematic RigidBody) while a rider is within range.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Mounting](../systems/Mounting.md) |
| **W** write | [Mountables](../systems/Mountables.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Mountables](../systems/Mountables.md) | system | Host | **W** | create_entity, emplace, destroy_entity | collider entities |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | mount of the touched collider |

## Side effects of those systems

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off


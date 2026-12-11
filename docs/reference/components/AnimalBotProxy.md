---
title: "AnimalBotProxy"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/steer.h:63"
registered_as: ""
---
# AnimalBotProxy

Host-side stand-in for the physical animal of a world: its Transform is the animal's model space at the trunk, with an AnimalPose of its joints.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/steer.h:63`](../../../src/logic/animals/steer.h#L63) |

## Description

The scene's worlds are other registries with their own physics; the proxy is what host systems (a rider: `Mountables`, `Mounting`, `RiderSeat`) meet. An `AnimalSteer` on it steers the world's animal.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `world` | `int` | 0 | index of the world in `Worlds` |
| `species` | `int` | -1 | index in the AnimalLibrary, -1: not in it |
| `walk_speed` | `float` | 1 | m/s: the body's walk clip speed |
| `top_speed` | `float` | 1 | m/s: fastest order its policy was trained with |

## Lifecycle

Created (with Transform, and AnimalPose when the species is in the library) by `AnimalBotSteer` per world with a dynamic built AnimalBot; moved every tick; destroyed in its finish.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Mountables](../systems/Mountables.md), [SteeredWalk](../systems/SteeredWalk.md) |
| **W** write | [AnimalBotSteer](../systems/AnimalBotSteer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **W** | create_entity, emplace, destroy_entity | one per world |
| [Mountables](../systems/Mountables.md) | system | Host | **R** | view | species, walk_speed, top_speed |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **R** | view | excluded: proxies are steered by AnimalBotSteer |

## Side effects of those systems

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.


---
title: "Ungrabbable"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/player/player.h:187"
registered_as: ""
---
# Ungrabbable

Nothing grabs or picks up this entity.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/player/player.h:187`](../../../src/logic/player/player.h#L187) |

## Description

Empty tag respected by Grab and Hold.

## Lifecycle

Put on Mountables' collider entities.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Grab](../systems/Grab.md), [Hold](../systems/Hold.md) |
| **W** write | [Mountables](../systems/Mountables.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **R** | all_of | skipped |
| [Hold](../systems/Hold.md) | system | Host | **R** | all_of | any_of filter in pick |
| [Mountables](../systems/Mountables.md) | system | Host | **W** | emplace, destroy_entity | on collider entities |

## Side effects of those systems

### [Grab](../systems/Grab.md)

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [Mountables](../systems/Mountables.md)

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure


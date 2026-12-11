---
title: "Grabbed"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:182"
registered_as: ""
---
# Grabbed

On a dynamic body held by one or two VR hands: which hands.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:182`](../../../src/logic/player/player.h#L182) |

## Description

hands[side] is the hand entity holding it, null otherwise.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `hands` | `entt::entity[2]` | null | left and right hand holding it |

## Lifecycle

Added by Grab when a hand locks onto a dynamic entity, removed when no hand holds it.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Hold](../systems/Hold.md) |
| **RW** readwrite | [Grab](../systems/Grab.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **RW** | emplace, try_get, remove, all_of | get_or_emplace on what a hand holds; hands[side] set / cleared |
| [Hold](../systems/Hold.md) | system | Host | **R** | all_of | any_of filter in pick |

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


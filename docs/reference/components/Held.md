---
title: "Held"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:210"
registered_as: ""
---
# Held

On the body a Holder holds: by whom.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:210`](../../../src/logic/player/player.h#L210) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `by` | `entt::entity` | null | the holding player |

## Lifecycle

Emplaced by Hold on pick, removed on drop (with its BodyDrive).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Grab](../systems/Grab.md) |
| **RW** readwrite | [Hold](../systems/Hold.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Grab](../systems/Grab.md) | system | Host | **R** | all_of | an object held by an FPS hold is not ungrouped |
| [Hold](../systems/Hold.md) | system | Host | **RW** | emplace, remove, all_of | on the held body |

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


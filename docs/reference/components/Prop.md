---
title: "Prop"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:215"
registered_as: ""
---
# Prop

A box to grab made by PlayerSpawn; the viewer gives it a box model of this colour.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:215`](../../../src/logic/player/player.h#L215) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `color` | `glm::vec4` | 1 | RGBA linear colour of its model |

## Lifecycle

Emplaced by PlayerSpawn on each prop box.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [PlayerModels](../systems/PlayerModels.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [PlayerModels](../systems/PlayerModels.md) | system | Host | **R** | view | `color`; exclude `ModelRenderable`. |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | create_entity, emplace | colour of each box |

## Side effects of those systems

### [PlayerModels](../systems/PlayerModels.md)

_None._

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/player_input.cpp:136`](../../../src/view/player_input.cpp#L136) | **R** | PlayerModels adds a ModelRenderable box with this colour |


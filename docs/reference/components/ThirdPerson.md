---
title: "ThirdPerson"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:52"
registered_as: ""
---
# ThirdPerson

Puts the desktop camera behind and above a DesktopView player's eyes.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:52`](../../../src/logic/player/player.h#L52) |

## Description

Camera = eyes + ((0, height, 0) - forward) x distance.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `distance` | `float` | 4 | metres back along the view |
| `height` | `float` | 0.25 | fraction of the distance above the eyes |

## Lifecycle

Emplaced by PlayerSpawn when its `third_person` param is > 0 (distance = that value).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [PlayerViewpoint](../systems/PlayerViewpoint.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player with `third_person` > 0: distance |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **R** | try_get | distance, height |

## Side effects of those systems

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._


---
title: "LookTurn"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:44"
registered_as: ""
---
# LookTurn

Marks a player whose view axis turns its PlayerView (Unity's LookTurn).

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:44`](../../../src/logic/player/player.h#L44) |

## Description

A mouse turns the view by its motion; a stick at `stick_speed` rad/s at full deflection.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `stick_speed` | `float` | 3 | rad/s at full stick deflection |

## Lifecycle

Emplaced by makeFPSPlayer.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [LookTurn](../systems/LookTurn.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [LookTurn](../systems/LookTurn.md) | system | Host | **R** | view | stick_speed |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player |

## Side effects of those systems

### [LookTurn](../systems/LookTurn.md)

_None._

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity


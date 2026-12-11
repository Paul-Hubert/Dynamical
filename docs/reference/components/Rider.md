---
title: "Rider"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/mount.h:53"
registered_as: ""
---
# Rider

On a player that can ride: gets on the animal it touches with a jump, steers it, is carried over its saddle.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/mount.h:53`](../../../src/logic/player/mount.h#L53) |

## Description

Needs PlayerLegs, an input component and a PlayerView.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `reach` | `float` | 0.3 | m: how near the body must be to the animal to get on |
| `seat` | `float` | 0.9 | m from the saddle up to the eyes |
| `stiffness` | `float` | 9 | 1/s of the seat spring |
| `max_acceleration` | `float` | 40 | m/s^2 cap of the seat's pull |
| `settle` | `float` | 0.5 | s over which the pull comes in |
| `lost` | `float` | 2 | m from the seat: fallen off |
| `hop` | `float` | 1.8 | m/s to the side when getting off |
| `mount` | `entt::entity` | null | written: the animal ridden |
| `was_jump` | `bool` | false | written: jump as last seen |
| `blend` | `float` | 0 | written: 0 getting on, 1 seated |
| `seat_position` | `glm::vec3` | 0 | written: saddle, world, this frame |
| `seat_velocity` | `glm::vec3` | 0 | written: smoothed saddle velocity |
| `seat_known` | `bool` | false | written |
| `left` | `entt::entity` | null | written: collider of the animal just left, not collided with for a moment |
| `left_timer` | `float` | 0 | written: s |

## Lifecycle

Emplaced by makeFPSPlayer (VR players do not ride).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [MountSteering](../systems/MountSteering.md), [Mountables](../systems/Mountables.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [Mounting](../systems/Mounting.md), [RiderSeat](../systems/RiderSeat.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | view | mount |
| [Mountables](../systems/Mountables.md) | system | Host | **R** | view | positions of the riders |
| [Mounting](../systems/Mounting.md) | system | Host | **RW** | view | reach, seat, lost, hop, seat_velocity, blend read; mount, was_jump, blend, seat_known, left, left_timer written |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player |
| [RiderSeat](../systems/RiderSeat.md) | system | Host | **RW** | view | mount, seat, stiffness, max_acceleration, settle read; seat_position, seat_velocity, seat_known, blend written |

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

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [RiderSeat](../systems/RiderSeat.md)

- Adds forces to and activates rider bodies at the physics rate


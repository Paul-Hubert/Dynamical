---
title: "PlayerView"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/player.h:33"
registered_as: ""
---
# PlayerView

Where a player looks, world space; the walk follows its yaw.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/player.h:33`](../../../src/logic/player/player.h#L33) |

## Description

Yaw about +Y (0 looks toward -Z, as the Camera), pitch about the local X axis. `rotation()` = yaw then pitch, `forward()` = rotation x (0, 0, -1). Written by `LookTurn` (FPS) or `VRBody` (VR, from the head); read by the legs, the hold, the mount steering and the viewpoint.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `yaw` | `float` | 0 | radians about +Y, 0 looks toward -Z |
| `pitch` | `float` | 0 | radians, positive up; LookTurn clamps it to +-1.55 |

## Lifecycle

Emplaced by makeFPSPlayer / makeVRPlayer (PlayerSpawn) with the spawn yaw; lives with the player entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Hold](../systems/Hold.md), [MountSteering](../systems/MountSteering.md), [PlayerLegs](../systems/PlayerLegs.md), [PlayerViewpoint](../systems/PlayerViewpoint.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md), [VRBody](../systems/VRBody.md) |
| **RW** readwrite | [LookTurn](../systems/LookTurn.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Hold](../systems/Hold.md) | system | Host | **R** | view, get | forward() and rotation() |
| [LookTurn](../systems/LookTurn.md) | system | Host | **RW** | view | yaw, pitch |
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | view | yaw |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | view | yaw: direction of the walk |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | yaw from the params |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **R** | view | yaw, pitch, forward() |
| [VRBody](../systems/VRBody.md) | system | Host | **W** | view | yaw and pitch from the head's gaze |

## Side effects of those systems

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [LookTurn](../systems/LookTurn.md)

_None._

### [MountSteering](../systems/MountSteering.md)

_None._

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)


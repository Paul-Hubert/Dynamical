---
title: "ScriptedInput"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/generic_input.h:111"
registered_as: ""
---
# ScriptedInput

Plain input values written by a test or a script; a player with one listens to nothing else.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/generic_input.h:111`](../../../src/logic/player/generic_input.h#L111) |

## Description

Every getter returns its field; always active.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `move` | `glm::vec2` | 0 | x right, y forward |
| `view` | `glm::vec2` | 0 | x right, y up |
| `view_is_delta` | `bool` | false | view is radians this frame rather than a stick |
| `jump` | `bool` | false |  |
| `run` | `bool` | false |  |
| `primary` | `bool` | false |  |
| `secondary` | `bool` | false |  |
| `interact` | `bool` | false |  |
| `control` | `float` | 0 | control axis |
| `last_action` | `double` | -1 | seconds of play at which the device was last used (GenericPlayerInput base): the most recent active device speaks for the player |

## Lifecycle

Added by tests (PLAYER.*, MOUNT.*); no system writes it.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Hold](../systems/Hold.md), [LookTurn](../systems/LookTurn.md), [MountSteering](../systems/MountSteering.md), [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md), [VRBody](../systems/VRBody.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Hold](../systems/Hold.md) | system | Host | **R** | try_get | interact, primary, control axis; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [LookTurn](../systems/LookTurn.md) | system | Host | **R** | try_get | view axis, viewIsDelta; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | try_get | movement axis, run; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | jump; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | try_get | movement axis, jump, run; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [VRBody](../systems/VRBody.md) | system | Host | **R** | try_get | view axis (turn); through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |

## Side effects of those systems

### [Hold](../systems/Hold.md)

- Ray casts
- Changes collision groups of held bodies
- Sets the velocity of thrown bodies

### [LookTurn](../systems/LookTurn.md)

_None._

### [MountSteering](../systems/MountSteering.md)

_None._

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/generic_input.cpp:48`](../../../src/logic/player/generic_input.cpp#L48) | **R** | `playerInput(reg, entity)`: picks the ScriptedInput, else the active device with the latest last_action |


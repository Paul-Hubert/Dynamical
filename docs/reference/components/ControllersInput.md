---
title: "ControllersInput"
kind: component
generated: tools/gen_reference.py
header: "src/logic/player/generic_input.h:67"
registered_as: ""
---
# ControllersInput

Unity's MultiControllerInput: a gamepad's sticks, triggers and buttons; a GenericPlayerInput.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/player/generic_input.h:67`](../../../src/logic/player/generic_input.h#L67) |

## Description

Left stick walks, right stick looks (a rate), A jumps, right trigger primary, left trigger secondary, X interacts, left shoulder runs, the d-pad is the control axis. Sticks have a dead zone rescaled to 0..1 (`stick()`). Active only while connected.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `connected` | `bool` | false |  |
| `left_stick` | `glm::vec2` | 0 | x right, y forward |
| `right_stick` | `glm::vec2` | 0 | x right, y up |
| `left_trigger` | `float` | 0 | 0..1 |
| `right_trigger` | `float` | 0 | 0..1 |
| `a` | `bool` | false |  |
| `x` | `bool` | false |  |
| `left_shoulder` | `bool` | false |  |
| `dpad` | `float` | 0 | +1 the frame up is pressed, -1 down |
| `deadzone` | `float` | 0.2 |  |
| `last_action` | `double` | -1 | seconds of play at which the device was last used (GenericPlayerInput base): the most recent active device speaks for the player |

## Lifecycle

Emplaced by makeFPSPlayer; written by the viewer's ControllersInput system.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Hold](../systems/Hold.md), [LookTurn](../systems/LookTurn.md), [MountSteering](../systems/MountSteering.md), [Mounting](../systems/Mounting.md), [PlayerLegs](../systems/PlayerLegs.md), [VRBody](../systems/VRBody.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [ControllersInput](../systems/ControllersInput.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ControllersInput](../systems/ControllersInput.md) | system | Host | **RW** | view | Writes `connected`, sticks, triggers, buttons, `dpad`, `last_action`; calls `getMovementAxis`/`getViewAxis` on it. |
| [Hold](../systems/Hold.md) | system | Host | **R** | try_get | interact, primary, control axis (via `playerInput`) |
| [LookTurn](../systems/LookTurn.md) | system | Host | **R** | try_get | view axis, viewIsDelta (via `playerInput`) |
| [MountSteering](../systems/MountSteering.md) | system | Host | **R** | try_get | movement axis, run (via `playerInput`) |
| [Mounting](../systems/Mounting.md) | system | Host | **R** | try_get | jump (via `playerInput`) |
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **R** | try_get | movement axis, jump, run (via `playerInput`) |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | emplace | FPS player |
| [VRBody](../systems/VRBody.md) | system | Host | **R** | try_get | view axis (turn) (via `playerInput`) |

## Side effects of those systems

### [ControllersInput](../systems/ControllersInput.md)

- SDL game controller subsystem init/quit; opens the device.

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

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [VRBody](../systems/VRBody.md)

- Moves the player's Jolt body directly (`BodyInterface::SetPosition`, activates it)

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/generic_input.cpp:48`](../../../src/logic/player/generic_input.cpp#L48) | **R** | `playerInput(reg, entity)`: picks the ScriptedInput, else the active device with the latest last_action |
| [`src/view/player_input.cpp:95`](../../../src/view/player_input.cpp#L95) | **W** | ControllersInputSys (viewer) writes it from SDL |

